"""ML scout, Task 3: style-only Meccan/Medinan sanity benchmark (EXPLORATORY).

Purpose: a data-quality check, not a finding. The traditional surah-level label
is known to differ in style (ayah length, rhyme, grammar). If style features
cannot recover it clearly above chance, something is wrong with the data
(labels, alignment, features). Success criterion, fixed before running:
surah-level ROC AUC above the 95th percentile of the permutation null, with a
permutation p < 0.01, for the full style model. Otherwise the output flags a
data problem.

Extends src/exploratory/discover_atlas.py Q2 (stylometric vs lexical, no
permutation baseline, period from the atlas, writes per-surah scores). Here:
  * labels from data/validated/surah_revelation.csv (surah-level period; the
    ayah-level exception notes are ignored);
  * STYLE features only: no lemma, root, LSA, word-trigram, nature-lexicon or
    Task 2 features; no mushaf position, page or surah size;
  * grouped cross-validation (no surah in both train and test), repeated;
  * a label-permutation baseline that shuffles labels across SURAHS;
  * length is separated out: length-only, style-without-length, full style;
  * only aggregate metrics are written: no per-surah or per-ayah prediction is
    saved anywhere, so nothing can be joined to nature data.

Feature sets (per ayah; surah models use surah means plus a few surah-level
rhyme/length dispersion measures):
  length_only        log letters per ayah
  style_no_length    34 QAC POS proportions; verb aspect, voice, person and
                     number shares; rhyme-class indicators
  style_full         style_no_length + log letters, log words, letters per word

Sensitivity run (`--sensitivity`): refits only the two style_full models with
the near-lexical features removed (QAC POS share of proper nouns, PN, which
includes Allah; and of Quranic initial letters, INL, which marks surah
openings) and writes the AUC change to style_benchmark_sensitivity.csv
(aggregate only). The main outputs are not touched.
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from src.atlas.common import ATLAS, PROCESSED, ROOT, write_manifest

ATLAS_CSV = ATLAS / "ayah_atlas.csv"
MORPH = PROCESSED / "morphology_word_dataset.csv"
LABELS = ROOT / "data/validated/surah_revelation.csv"
OUT = ROOT / "results/exploratory/ml_scout"
BUILDER = "src/exploratory/ml_scout_style_benchmark.py"
LAYER = {"dataset_layer": "results/exploratory", "status": "exploratory (not pre-registered)"}
POLICY = ("Exploratory sanity benchmark: style-only features vs surah-level Meccan/Medinan label. "
          "Aggregate metrics only; no per-surah or per-ayah predictions are written.")

SEED = 20261128
N_FOLDS = 5
N_REPEATS = 20
N_PERM_SURAH = 1000
N_PERM_AYAH = 200
C = 0.1
MIN_RHYME = 30
NEAR_LEXICAL = ("comp_pos_pn_proportion", "comp_pos_inl_proportion")


def ayah_grammar(morph: pd.DataFrame) -> pd.DataFrame:
    """Per ayah: shares of verb aspect/voice and person/number over QAC stems and suffix pronouns."""
    raw = morph.raw_morphology_analysis.fillna("")
    stem = raw.str.extract(r"(STEM\|\S*)")[0].fillna("")      # segments are separated by " || "
    is_v = stem.str.contains("POS:V")
    f = pd.DataFrame({"surah": morph.surah, "ayah": morph.ayah, "verb": is_v})
    for asp in ("PERF", "IMPF", "IMPV"):
        f[f"v_{asp}"] = is_v & stem.str.contains(rf"\|{asp}\b")
    f["v_PASS"] = is_v & stem.str.contains(r"\|PASS\b")
    pgn = raw.str.findall(r"(?:\||PRON:)([123])([MF]?)([SDP])\b")
    for p in "123":
        f[f"pers_{p}"] = pgn.map(lambda xs, p=p: sum(x[0] == p for x in xs))
    for n in "SDP":
        f[f"num_{n}"] = pgn.map(lambda xs, n=n: sum(x[2] == n for x in xs))
    f["pgn_total"] = pgn.map(len)
    g = f.groupby(["surah", "ayah"]).sum(numeric_only=True)
    out = pd.DataFrame(index=g.index)
    for asp in ("PERF", "IMPF", "IMPV", "PASS"):
        out[f"verb_share_{asp.lower()}"] = (g[f"v_{asp}"] / g.verb).where(g.verb > 0, 0.0)
    for c in [f"pers_{p}" for p in "123"] + [f"num_{n}" for n in "SDP"]:
        out[f"pgn_share_{c}"] = (g[c] / g.pgn_total).where(g.pgn_total > 0, 0.0)
    return out.reset_index()


def build_features():
    a = pd.read_csv(ATLAS_CSV)
    labels = pd.read_csv(LABELS, usecols=["surah", "period"])
    a = a.drop(columns=["revelation_type", "revelation_order"]).merge(labels, on="surah", validate="m:1")
    morph = pd.read_csv(MORPH, usecols=["surah", "ayah", "raw_morphology_analysis"])
    a = a.merge(ayah_grammar(morph), on=["surah", "ayah"], how="left", validate="1:1")
    pos = [c for c in a.columns if c.startswith("comp_pos_") and c.endswith("_proportion")]
    gram = [c for c in a.columns if c.startswith(("verb_share_", "pgn_share_"))]
    rh = pd.get_dummies(a.rhy_rhyme_class).loc[:, lambda x: x.sum() >= MIN_RHYME].add_prefix("rhyme_")
    a = pd.concat([a, rh.astype(float)], axis=1).copy()
    a["log_letters"] = np.log(a.len_letter_count)
    a["log_words"] = np.log(a.len_letter_bearing_word_count)
    a["letters_per_word"] = a.len_average_letters_per_letter_bearing_word
    length = ["log_letters", "log_words", "letters_per_word"]
    sets = {"length_only": ["log_letters"],
            "style_no_length": pos + gram + list(rh.columns),
            "style_full": pos + gram + list(rh.columns) + length}
    a[pos + gram] = a[pos + gram].fillna(0.0)
    # Surah level: means of ayah features + surah-level dispersion/rhyme measures.
    every = sorted(set(sum(sets.values(), [])))
    s = a.groupby("surah")[every].mean()
    s["sd_log_letters"] = a.groupby("surah").log_letters.std().fillna(0.0)
    s["dominant_rhyme_share"] = a.groupby("surah").rhy_surah_dominant_rhyme_share.first()
    s["rhyme_class_count_log"] = np.log(a.groupby("surah").rhy_surah_rhyme_class_count.first())
    s = s.join(labels.set_index("surah"))
    surah_sets = {"length_only": ["log_letters"],
                  "style_no_length": sets["style_no_length"] + ["dominant_rhyme_share", "rhyme_class_count_log"],
                  "style_full": sets["style_full"] + ["dominant_rhyme_share", "rhyme_class_count_log",
                                                      "sd_log_letters"]}
    return a, s.reset_index(), sets, surah_sets


def model():
    return make_pipeline(StandardScaler(), LogisticRegression(C=C, max_iter=5000, class_weight="balanced"))


def surah_cv(X, y, seed):
    p = np.zeros(len(y))
    for tr, te in StratifiedKFold(N_FOLDS, shuffle=True, random_state=seed).split(X, y):
        p[te] = model().fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]
    return p


def ayah_cv(X, y, groups, seed):
    p = np.zeros(len(y))
    for tr, te in StratifiedGroupKFold(N_FOLDS, shuffle=True, random_state=seed).split(X, y, groups):
        p[te] = model().fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]
    return p


def to_surah(p, groups, ys_by_surah):
    m = pd.Series(p).groupby(groups).mean()
    return m.to_numpy(), ys_by_surah.loc[m.index].to_numpy()


def main():
    rng = np.random.default_rng(SEED)
    a, s, sets, surah_sets = build_features()
    ys = (s.period == "Medinan").astype(int).to_numpy()
    y_ay = (a.period == "Medinan").astype(int).to_numpy()
    groups = a.surah.to_numpy()
    y_by_surah = pd.Series(ys, index=s.surah)
    rows, feat_rows = [], []

    def summarise(unit, fs, n_feat, aucs, baccs, null, extra=None):
        aucs, null = np.array(aucs), np.array(null)
        obs = aucs.mean()
        p = (np.sum(null >= obs) + 1) / (len(null) + 1)
        rows.append({"unit": unit, "feature_set": fs, "n_features": n_feat,
                     "surah_auc_mean": obs, "surah_auc_sd": aucs.std(),
                     "surah_balanced_accuracy_mean": float(np.mean(baccs)),
                     "perm_null_auc_mean": null.mean(), "perm_null_auc_p95": float(np.quantile(null, 0.95)),
                     "perm_p_value": p, "n_permutations": len(null),
                     "ayah_auc_mean": np.nan if extra is None else float(np.mean(extra)),
                     "beats_chance_clearly": bool(obs > np.quantile(null, 0.95) and p < 0.01)})

    # --- surah-level models (unit = surah; folds never share a surah by construction)
    for fs, cols in surah_sets.items():
        X = s[cols].to_numpy(float)
        aucs, baccs = [], []
        for r in range(N_REPEATS):
            p = surah_cv(X, ys, SEED + r)
            aucs.append(roc_auc_score(ys, p))
            baccs.append(balanced_accuracy_score(ys, p >= 0.5))
        null = [roc_auc_score(yp, surah_cv(X, yp, SEED + 10_000 + i))
                for i, yp in enumerate(rng.permutation(ys) for _ in range(N_PERM_SURAH))]
        summarise("surah", fs, len(cols), aucs, baccs, null)

    # --- ayah-level models, grouped by surah, scored at surah level (mean probability)
    for fs, cols in sets.items():
        X = a[cols].to_numpy(float)
        aucs, baccs, ay_aucs = [], [], []
        for r in range(N_REPEATS):
            p = ayah_cv(X, y_ay, groups, SEED + r)
            ps, yy = to_surah(p, groups, y_by_surah)
            aucs.append(roc_auc_score(yy, ps))
            baccs.append(balanced_accuracy_score(yy, ps >= 0.5))
            ay_aucs.append(roc_auc_score(y_ay, p))
        null = []
        for i in range(N_PERM_AYAH):
            perm = pd.Series(rng.permutation(ys), index=s.surah)   # shuffle labels across surahs
            yp_ay = perm.loc[groups].to_numpy()
            p = ayah_cv(X, yp_ay, groups, SEED + 20_000 + i)
            ps, yy = to_surah(p, groups, perm)
            null.append(roc_auc_score(yy, ps))
        summarise("ayah_grouped_by_surah", fs, len(cols), aucs, baccs, null, ay_aucs)

    metrics = pd.DataFrame(rows)

    # --- what the full surah model leans on (standardised coefficients, all surahs)
    cols = surah_sets["style_full"]
    lr = model().fit(s[cols].to_numpy(float), ys)
    coef = lr[-1].coef_[0]
    feats = pd.DataFrame({"feature": cols, "standardised_coefficient": coef,
                          "abs_rank": pd.Series(-np.abs(coef)).rank(method="first").astype(int).to_numpy()})
    feats["in_sets"] = ["|".join(k for k, v in surah_sets.items() if c in v) for c in cols]
    feats = feats.sort_values("abs_rank")

    check = pd.DataFrame([
        {"metric": "surahs", "value": len(s), "note": "unit for evaluation"},
        {"metric": "surahs_medinan", "value": int(ys.sum()), "note": "from data/validated/surah_revelation.csv"},
        {"metric": "ayahs", "value": len(a), "note": "rows in the ayah-level models"},
        {"metric": "criterion_met_style_full_surah",
         "value": int(metrics.query("unit == 'surah' and feature_set == 'style_full'").beats_chance_clearly.iloc[0]),
         "note": "1 = AUC above permutation p95 and p < 0.01; 0 = FLAG A DATA PROBLEM"},
        {"metric": "criterion_met_style_full_ayah",
         "value": int(metrics.query("unit == 'ayah_grouped_by_surah' and feature_set == 'style_full'")
                      .beats_chance_clearly.iloc[0]), "note": "same, ayah-level model"},
    ])

    desc = {
        "unit": "surah = one row per surah; ayah_grouped_by_surah = ayah rows, folds grouped by surah, "
                "scored as the mean predicted probability per surah",
        "feature_set": "length_only / style_no_length / style_full (see builder docstring)",
        "n_features": "Number of features",
        "surah_auc_mean": f"Surah-level ROC AUC, mean over {N_REPEATS} repeats of {N_FOLDS}-fold CV",
        "surah_auc_sd": "SD of the same over repeats",
        "surah_balanced_accuracy_mean": "Surah-level balanced accuracy at threshold 0.5, mean over repeats",
        "perm_null_auc_mean": "Mean surah AUC with labels shuffled across surahs (one CV run per shuffle)",
        "perm_null_auc_p95": "95th percentile of the same",
        "perm_p_value": "(null >= observed mean + 1)/(N + 1)", "n_permutations": "Shuffles run",
        "ayah_auc_mean": "Ayah-level ROC AUC (ayah models only), mean over repeats",
        "beats_chance_clearly": "True if surah_auc_mean > perm_null_auc_p95 and perm_p_value < 0.01",
        "feature": "Feature name", "standardised_coefficient": "Logistic coefficient on standardised "
        "feature, style_full surah model fit on all 114 surahs (positive = Medinan)",
        "abs_rank": "Rank by absolute coefficient", "in_sets": "Surah feature sets containing it",
        "metric": "Check name", "value": "Value", "note": "Meaning",
    }
    params = {"seed": SEED, "folds": N_FOLDS, "repeats": N_REPEATS, "perm_surah": N_PERM_SURAH,
              "perm_ayah": N_PERM_AYAH, "C": C, "min_rhyme": MIN_RHYME}
    inputs = [ATLAS_CSV, MORPH, LABELS]
    for name, df, keys in [("style_benchmark_metrics.csv", metrics, ["unit", "feature_set"]),
                           ("style_benchmark_coefficients.csv", feats, ["feature"]),
                           ("style_benchmark_checks.csv", check, ["metric"])]:
        df = df.round({c: 10 for c in df.columns if df[c].dtype.kind == "f"})
        df.to_csv(OUT / name, index=False)
        write_manifest(OUT / name, df, BUILDER, inputs, keys, {c: desc[c] for c in df.columns}, POLICY,
                       extra={**LAYER, "parameters": params})
    pd.set_option("display.width", 250)
    print(metrics.to_string(index=False))
    print(check.to_string(index=False))
    print(feats.head(15).to_string(index=False))


def sensitivity():
    """style_full with and without the near-lexical POS features; same seeds, folds and nulls as main()."""
    a, s, sets, surah_sets = build_features()
    missing = [c for c in NEAR_LEXICAL if c not in surah_sets["style_full"]]
    if missing:
        raise SystemExit(f"near-lexical features not found: {missing}")
    ys = (s.period == "Medinan").astype(int).to_numpy()
    y_ay = (a.period == "Medinan").astype(int).to_numpy()
    groups = a.surah.to_numpy()
    y_by_surah = pd.Series(ys, index=s.surah)
    rows = []
    for unit in ("surah", "ayah_grouped_by_surah"):
        for variant in ("style_full", "style_full_minus_pn_inl"):
            rng = np.random.default_rng(SEED)       # same shuffles for both variants
            base = (surah_sets if unit == "surah" else sets)["style_full"]
            cols = [c for c in base if variant == "style_full" or c not in NEAR_LEXICAL]
            aucs, null = [], []
            if unit == "surah":
                X = s[cols].to_numpy(float)
                aucs = [roc_auc_score(ys, surah_cv(X, ys, SEED + r)) for r in range(N_REPEATS)]
                null = [roc_auc_score(yp, surah_cv(X, yp, SEED + 10_000 + i))
                        for i, yp in enumerate(rng.permutation(ys) for _ in range(N_PERM_SURAH))]
            else:
                X = a[cols].to_numpy(float)
                for r in range(N_REPEATS):
                    ps, yy = to_surah(ayah_cv(X, y_ay, groups, SEED + r), groups, y_by_surah)
                    aucs.append(roc_auc_score(yy, ps))
                for i in range(N_PERM_AYAH):
                    perm = pd.Series(rng.permutation(ys), index=s.surah)
                    p = ayah_cv(X, perm.loc[groups].to_numpy(), groups, SEED + 20_000 + i)
                    ps, yy = to_surah(p, groups, perm)
                    null.append(roc_auc_score(yy, ps))
            aucs, null = np.array(aucs), np.array(null)
            obs = aucs.mean()
            pv = (np.sum(null >= obs) + 1) / (len(null) + 1)
            rows.append({"unit": unit, "variant": variant, "n_features": len(cols),
                         "surah_auc_mean": obs, "surah_auc_sd": aucs.std(),
                         "perm_null_auc_p95": float(np.quantile(null, 0.95)), "perm_p_value": pv,
                         "beats_chance_clearly": bool(obs > np.quantile(null, 0.95) and pv < 0.01)})
    out = pd.DataFrame(rows)
    full = out[out.variant == "style_full"].set_index("unit").surah_auc_mean
    out["auc_change_vs_style_full"] = out.surah_auc_mean - out.unit.map(full)
    desc = {"unit": "surah or ayah_grouped_by_surah (as in style_benchmark_metrics.csv)",
            "variant": "style_full, or style_full without " + " and ".join(NEAR_LEXICAL),
            "n_features": "Number of features", "surah_auc_mean": f"Surah-level ROC AUC, mean over {N_REPEATS} repeats",
            "surah_auc_sd": "SD over repeats", "perm_null_auc_p95": "95th percentile of the label-shuffle null",
            "perm_p_value": "(null >= observed + 1)/(N + 1)",
            "beats_chance_clearly": "surah_auc_mean > null p95 and p < 0.01",
            "auc_change_vs_style_full": "surah_auc_mean minus the style_full value for the same unit"}
    params = {"seed": SEED, "folds": N_FOLDS, "repeats": N_REPEATS, "perm_surah": N_PERM_SURAH,
              "perm_ayah": N_PERM_AYAH, "C": C, "min_rhyme": MIN_RHYME, "removed": list(NEAR_LEXICAL)}
    out = out.round({c: 10 for c in out.columns if out[c].dtype.kind == "f"})
    name = OUT / "style_benchmark_sensitivity.csv"
    out.to_csv(name, index=False)
    write_manifest(name, out, BUILDER, [ATLAS_CSV, MORPH, LABELS], ["unit", "variant"], desc, POLICY,
                   extra={**LAYER, "parameters": params})
    pd.set_option("display.width", 250)
    print(out.to_string(index=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sensitivity", action="store_true",
                    help="only rerun style_full without the PN and INL shares")
    sensitivity() if ap.parse_args().sensitivity else main()
