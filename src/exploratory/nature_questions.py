"""D9 (EXPLORATORY, Q5): are nature ayahs put in question form, within surah and length?

Implements exactly the spec in docs/nature_discovery.md, section D9, committed (27d0879)
before this code was written or run.

Units: all 6,236 ayahs. Exposure: the ayah contains a strict nature mention
(data/processed/natural_world_mentions.csv). Outcomes: H13 a question (A:INTG+ prefix or an INTG
stem; B1's definition), H14 among question ayahs a negated question (A:INTG+ on a NEG stem or on
laysa), H15 a verb of seeing (ra'aA, n~aZara, >aboSara). Statistic: CMH common odds ratio within
surah x length-decile strata (H14: surah); p from shuffling the nature labels within stratum
(two-sided); surah-bootstrap CI; Benjamini-Hochberg over the three planned tests.

No revelation period or order, no data/restricted/, no glosses or tafsir are read. Reruns are
byte-identical (seed 20261217).

Run: python -m src.exploratory.nature_questions
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.atlas.common import EXPLORATORY, PROCESSED, write_manifest
from src.exploratory.verb_aspect import boot_ci, cmh, perm_p

MORPH = PROCESSED / "morphology_word_dataset.csv"
MASTER = PROCESSED / "master_word_dataset.csv"
MENTIONS = PROCESSED / "natural_world_mentions.csv"
OUT = EXPLORATORY / "nature_questions"
BUILDER = "src/exploratory/nature_questions.py"
SEED = 20261217
N_PERM = 10000
N_PERM_DESC = 2000
N_BOOT = 2000
N_BANDS = 10
SIGHT_LEMMAS = ("ra'aA", "n~aZara", ">aboSara")
SKY_EARTH = ("sky", "earth")
POLICY = ("Exploratory ayah-level comparison of question form and verbs of seeing in ayahs with "
          "and without strict nature mentions, within surah and length strata, QAC v0.4. No "
          "revelation period or order, no access-limited data, no glosses or tafsir. "
          "Observations about the text, not evidence of origin. Not a finding.")
STATUS = {"dataset_layer": "results/exploratory", "status": "exploratory (not pre-registered)",
          "spec_commit": "27d0879"}
PARAMS = {"seed": SEED, "n_perm": N_PERM, "n_perm_descriptive": N_PERM_DESC, "n_boot": N_BOOT,
          "length_bands": N_BANDS, "sight_lemmas": list(SIGHT_LEMMAS)}


# ----------------------------------------------------------------------------- ayah table
def _segments(raw: str):
    """Yield (kind, tags) for each QAC segment of a word."""
    for seg in str(raw).split(" || "):
        t = seg.split("|")
        yield t[0], t[1:]


def _lem(tags) -> str:
    return next((x[4:] for x in tags if x.startswith("LEM:")), "")


def word_features(raw: str) -> dict:
    """Question, negated-question and seeing features of one word."""
    prefix_intg = False
    stem_pos, stem_lem, intg_lem = "", "", None
    for kind, tags in _segments(raw):
        if kind == "PREFIX" and "A:INTG+" in tags:
            prefix_intg = True
        if kind == "STEM":
            pos = next((x[4:] for x in tags if x.startswith("POS:")), "")
            if not stem_pos:
                stem_pos, stem_lem = pos, _lem(tags)
            # Multi-stem words (fiyma, >am~an, Eam~a): the INTG particle is a later stem.
            if pos == "INTG" and intg_lem is None:
                intg_lem = _lem(tags)
    intg_particle = intg_lem is not None
    return {
        "q_prefix": prefix_intg,
        "q_any": prefix_intg or intg_particle,
        "q_neg": prefix_intg and (stem_pos == "NEG" or stem_lem == "l~ayosa"),
        "q_form": stem_lem if prefix_intg else (intg_lem if intg_particle else ""),
        "sight": stem_pos == "V" and stem_lem in SIGHT_LEMMAS,
    }


def ayah_table() -> tuple[pd.DataFrame, pd.DataFrame]:
    m = pd.read_csv(MORPH, usecols=["surah", "ayah", "word_position_in_ayah", "lemma",
                                    "part_of_speech", "raw_morphology_analysis"])
    m = m[m.raw_morphology_analysis.notna()].reset_index(drop=True)
    f = pd.DataFrame([word_features(r) for r in m.raw_morphology_analysis])
    w = pd.concat([m[["surah", "ayah", "word_position_in_ayah"]], f], axis=1)
    w["_pn"] = (m.part_of_speech == "PN") & (m.lemma != "{ll~ah")
    w["_idh"] = m.lemma == "<i*"
    g = w.groupby(["surah", "ayah"])
    a = g[["q_any", "q_prefix", "q_neg", "sight", "_pn", "_idh"]].any()
    a["narrative"] = a._pn | a._idh
    a = a.drop(columns=["_pn", "_idh"])
    a["first_q_pos"] = w[w.q_any].groupby(["surah", "ayah"]).word_position_in_ayah.min()

    lengths = (pd.read_csv(MASTER, usecols=["surah", "ayah", "ayah_word_count"])
               .drop_duplicates(["surah", "ayah"]).set_index(["surah", "ayah"]).ayah_word_count)
    a = a.join(lengths, how="outer")
    a[["q_any", "q_prefix", "q_neg", "sight", "narrative"]] = (
        a[["q_any", "q_prefix", "q_neg", "sight", "narrative"]].fillna(False).astype(bool))
    a["length_band"] = pd.qcut(a.ayah_word_count, N_BANDS, labels=False, duplicates="drop")

    men = pd.read_csv(MENTIONS, usecols=["surah", "ayah", "word_position_in_ayah",
                                         "concept_id", "domain"])
    mg = men.groupby(["surah", "ayah"])
    a["nature"] = False
    a.loc[mg.size().index, "nature"] = True
    a["first_mention_pos"] = mg.word_position_in_ayah.min()
    a["only_sky_earth"] = mg.concept_id.agg(lambda s: set(s) <= set(SKY_EARTH))
    a["only_human_biology"] = mg.domain.agg(lambda s: set(s) == {"human_biology"})
    a[["only_sky_earth", "only_human_biology"]] = (
        a[["only_sky_earth", "only_human_biology"]].fillna(False).astype(bool))
    a = a.reset_index()

    forms = w[w.q_any][["surah", "ayah", "q_form"]]
    return a, forms


# ----------------------------------------------------------------------------- statistics
def _prepare(df: pd.DataFrame, y_col: str, x: np.ndarray, stratum_cols: list[str]):
    d = df.assign(_x=x, _y=df[y_col].to_numpy())
    key = d[stratum_cols].astype(str).agg("\x1f".join, axis=1)
    g = d.assign(_k=key).groupby("_k")
    keep = ((g._x.transform("nunique") == 2) & (g._y.transform("nunique") == 2)).to_numpy()
    d = d[keep].assign(_k=key[keep])
    codes, _ = pd.factorize(d._k, sort=True)
    return d, codes.astype(np.int64), d._y.to_numpy().astype(bool), d._x.to_numpy().astype(bool)


def run_test(df, y_col, stratum_cols, name, role, rng, x=None, n_perm=N_PERM, boot=False):
    x = df.nature.to_numpy() if x is None else x
    d, s, y, nx = _prepare(df, y_col, x, stratum_cols)
    obs = cmh(s, y, nx)
    p = perm_p(s, y, nx, obs, n_perm, rng)
    lo, hi = boot_ci(s, y, nx, d.surah.to_numpy(), rng, N_BOOT) if boot else (np.nan, np.nan)
    return {"test": name, "role": role, "outcome": y_col, "strata_columns": " x ".join(stratum_cols),
            "strata": int(s.max() + 1) if len(s) else 0, "ayahs": int(len(s)),
            "ayahs_nature": int(nx.sum()), "share_nature": float(y[nx].mean()),
            "share_other": float(y[~nx].mean()), "cmh_odds_ratio": obs, "perm_p_two_sided": p,
            "n_perm": n_perm, "boot_ci_low": lo, "boot_ci_high": hi}


def bh(p: np.ndarray) -> np.ndarray:
    n = len(p)
    order = np.argsort(p)
    q = p[order] * n / np.arange(1, n + 1)
    q = np.minimum.accumulate(q[::-1])[::-1]
    out = np.empty(n)
    out[order] = np.minimum(q, 1.0)
    return out


SB = ["surah", "length_band"]


def tests(a: pd.DataFrame, rng) -> pd.DataFrame:
    qa = a[a.q_any].reset_index(drop=True)
    rows = [
        run_test(a, "q_any", SB, "H13_question", "primary", rng, boot=True),
        run_test(qa, "q_neg", ["surah"], "H14_negated_question_among_questions", "secondary", rng, boot=True),
        run_test(a, "sight", SB, "H15_verb_of_seeing", "secondary", rng, boot=True),
    ]
    planned = pd.DataFrame(rows)
    planned["bh_q"] = bh(planned.perm_p_two_sided.to_numpy())
    planned["verdict"] = np.where(planned.bh_q >= 0.05, "not supported",
                                  np.where(planned.cmh_odds_ratio > 1, "supported", "reversed"))

    more = [
        run_test(a, "q_any", SB + ["narrative"], "confound_H13_x_narrative", "planned_confound_check", rng, boot=True),
        run_test(a, "sight", SB + ["narrative"], "confound_H15_x_narrative", "planned_confound_check", rng, boot=True),
        run_test(a, "q_any", ["surah", "ayah_word_count"], "a_H13_exact_length", "planned_sensitivity", rng),
    ]
    for name, drop in (("b_H13_without_sky_earth_only", "only_sky_earth"),
                       ("c_H13_without_human_biology_only", "only_human_biology")):
        sub = a[~a[drop]].reset_index(drop=True)
        more.append(run_test(sub, "q_any", SB, name, "planned_sensitivity", rng))
    more.append(run_test(a, "q_prefix", SB, "d_H13_prefix_only", "planned_sensitivity", rng))
    nn = a[~a.narrative].reset_index(drop=True)
    more.append(run_test(nn, "q_any", SB, "e_H13_non_narrative_only", "planned_sensitivity", rng))
    more.append(run_test(qa, "q_neg", SB, "f_H14_surah_x_length", "planned_sensitivity", rng))
    more = pd.DataFrame(more).assign(bh_q=np.nan, verdict="")
    return pd.concat([planned, more], ignore_index=True)


def domain_profile(a: pd.DataFrame, rng) -> pd.DataFrame:
    men = pd.read_csv(MENTIONS, usecols=["surah", "ayah", "domain"]).drop_duplicates()
    rows = []
    for dom, g in men.groupby("domain", sort=True):
        keys = set(zip(g.surah, g.ayah))
        has = np.array([(s, y) in keys for s, y in zip(a.surah, a.ayah)])
        sub_mask = has | ~a.nature.to_numpy()
        sub = a[sub_mask].reset_index(drop=True)
        r = run_test(sub, "q_any", SB, dom, "descriptive", rng, x=has[sub_mask], n_perm=N_PERM_DESC)
        rows.append({"domain": dom, "ayahs_domain": int(has.sum()),
                     "question_share_domain": float(a.q_any.to_numpy()[has].mean()),
                     "ayahs_in_strata": r["ayahs"], "cmh_odds_ratio": r["cmh_odds_ratio"],
                     "perm_p_two_sided": r["perm_p_two_sided"], "n_perm": N_PERM_DESC,
                     "status": "descriptive only (11 domains, no correction)"})
    return pd.DataFrame(rows)


def question_forms(a: pd.DataFrame, forms: pd.DataFrame) -> pd.DataFrame:
    nat = a.set_index(["surah", "ayah"]).nature
    f = forms.assign(nature=[bool(nat[(s, y)]) for s, y in zip(forms.surah, forms.ayah)])
    f = f.drop_duplicates(["surah", "ayah", "q_form"])
    t = f.groupby(["q_form", "nature"]).size().unstack(fill_value=0)
    t = t.reindex(columns=[True, False], fill_value=0)
    t.columns = ["ayahs_nature", "ayahs_other"]
    n_nat = int(a[a.q_any & a.nature].shape[0])
    n_oth = int(a[a.q_any & ~a.nature].shape[0])
    t["share_of_nature_question_ayahs"] = t.ayahs_nature / n_nat
    t["share_of_other_question_ayahs"] = t.ayahs_other / n_oth
    t = t.reset_index().rename(columns={"q_form": "question_form_lemma"})
    t["question_form_lemma"] = t.question_form_lemma.replace("", "(no lemma)")
    return t.sort_values(["ayahs_nature", "question_form_lemma"], ascending=[False, True]).reset_index(drop=True)


def position_summary(a: pd.DataFrame) -> pd.DataFrame:
    b = a[a.q_any & a.nature]
    before = (b.first_q_pos < b.first_mention_pos)
    return pd.DataFrame([{
        "nature_question_ayahs": int(len(b)),
        "question_before_first_mention": int(before.sum()),
        "share_question_first": float(before.mean()),
        "median_words_question_to_mention": float((b.first_mention_pos - b.first_q_pos)[before].median()),
    }])


# ----------------------------------------------------------------------------- output
DESC = {
    "test": "Test name (H13 primary; H14, H15 secondary; confound checks; sensitivities a-f)",
    "role": "primary / secondary / planned_confound_check / planned_sensitivity",
    "outcome": "q_any = question (A:INTG+ or INTG stem); q_neg = negated question; q_prefix = A:INTG+ only; sight = verb ra'aA / n~aZara / >aboSara",
    "strata_columns": "Columns that define the strata",
    "strata": "Strata with both outcomes and both nature states",
    "ayahs": "Ayahs in those strata",
    "ayahs_nature": "Ayahs with a strict nature mention (in tests: within the usable strata; in forms: question ayahs using this form)",
    "share_nature": "Outcome share among nature ayahs (pooled, not stratified)",
    "share_other": "Outcome share among other ayahs (pooled, not stratified)",
    "cmh_odds_ratio": "Mantel-Haenszel common odds ratio of the outcome, nature vs other, within stratum",
    "perm_p_two_sided": "Two-sided permutation p: nature labels shuffled within stratum",
    "n_perm": "Permutations",
    "boot_ci_low": "2.5% quantile of the OR over surah bootstrap resamples (planned tests and confound checks)",
    "boot_ci_high": "97.5% quantile of the OR over surah bootstrap resamples (planned tests and confound checks)",
    "bh_q": "Benjamini-Hochberg q over the three planned tests (H13-H15 only)",
    "verdict": "Decision rule of the spec (H13-H15 only)",
    "domain": "Lexicon domain of the nature mentions",
    "ayahs_domain": "Ayahs with a mention of this domain",
    "question_share_domain": "Share of those ayahs that contain a question",
    "ayahs_in_strata": "Ayahs (domain ayahs + non-nature ayahs) in usable strata",
    "status": "Status of the row",
    "question_form_lemma": "QAC lemma of the stem carrying A:INTG+, or of the INTG particle (Buckwalter)",
    "ayahs_other": "Question ayahs with no nature mention that use this form",
    "share_of_nature_question_ayahs": "Share of nature question ayahs with this form",
    "share_of_other_question_ayahs": "Share of other question ayahs with this form",
    "nature_question_ayahs": "Ayahs with both a nature mention and a question",
    "question_before_first_mention": "Of those, ayahs whose first question marker precedes the first nature mention",
    "share_question_first": "question_before_first_mention / nature_question_ayahs",
    "median_words_question_to_mention": "Median word distance from the first question marker to the first mention, when the question comes first",
}


def write(df, name, keys, inputs):
    out = OUT / name
    df.to_csv(out, index=False, encoding="utf-8", lineterminator="\n", float_format="%.6g")
    write_manifest(out, df, BUILDER, inputs, keys, {c: DESC[c] for c in df.columns}, POLICY,
                   extra={**STATUS, "parameters": PARAMS})


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    a, forms = ayah_table()
    assert len(a) == 6236, len(a)
    assert int(a.ayah_word_count.sum()) == 77881
    t = tests(a, rng)
    d = domain_profile(a, rng)
    f = question_forms(a, forms)
    p = position_summary(a)
    base = [MORPH, MASTER, MENTIONS]
    write(t, "question_tests.csv", ["test"], base)
    write(d, "question_domain_profile.csv", ["domain"], base)
    write(f, "question_forms.csv", ["question_form_lemma"], base)
    write(p, "question_position.csv", ["nature_question_ayahs"], base)
    print(t[["test", "ayahs", "share_nature", "share_other", "cmh_odds_ratio",
             "perm_p_two_sided", "boot_ci_low", "boot_ci_high", "bh_q", "verdict"]].to_string())
    print(d[["domain", "ayahs_domain", "question_share_domain", "cmh_odds_ratio", "perm_p_two_sided"]].to_string())
    print(f.head(12).to_string())
    print(p.to_string())


if __name__ == "__main__":
    main()
