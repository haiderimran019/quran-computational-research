"""D10 (EXPLORATORY): meaning as a spread of readings, and the Qur'an as its own commentary.

Implements docs/open_meaning.md, whose specification was written before this code was run.

Openness is measured from readers (recorded alternatives in the Tanwir al-Miqbas, distance between
five translations). The supply test asks whether words a commentary adds to an ayah occur in the
literal translation of that ayah's closest root parallel in another surah, more than in random
ayahs of the parallel's surah and length band.

Tracked outputs hold numbers and ayah references only, never commentary text (the translations are
copyrighted). No period or order is read.

Run: python -m src.exploratory.open_meaning
"""
from __future__ import annotations

import re
from collections import Counter, defaultdict

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer

from src.atlas.common import EXPLORATORY, GITHUB, PROCESSED, write_manifest
from src.exploratory.nature_questions import MASTER, MENTIONS, MORPH, SB, ayah_table, bh, run_test

TRANSLATIONS = GITHUB / "QURAN-NLP/data/canonical/translations.csv"
TAFSIR = PROCESSED / "world/tafsir_entries.csv"
OUT = EXPLORATORY / "open_meaning"
BUILDER = "src/exploratory/open_meaning.py"
SEED = 20261220
N_PERM = 10000
N_BOOT = 2000
RARE_MAX_AYAHS = 5
MIN_SIM, MIN_SHARED, MIN_ROOTS = 0.30, 2, 3
DUPLICATE_SIM = 0.80
N_CONTROLS = 20
LIFT, LIFT_MIN_AYAHS = 2.0, 2
LITERAL = ("pickthall", "arberry")
ALTERNATIVE = re.compile(r"\bit is (?:also )?said\b(?!\s+(?:un)?to\b|\s+about\b)", re.I)
ARCHAIC = frozenset("thee thou thy thine ye unto hath doth shall shalt wilt lo verily nay yea art "
                    "hast hadst upon thereof therein wherein whoso whosoever thereby said say says "
                    "saying saith means mean meaning ie".split())
STOP = ENGLISH_STOP_WORDS | ARCHAIC
POLICY = ("Exploratory. Measures of how commentators and translators read the text, not of what it "
          "means or where it came from. No commentary text in tracked outputs. No revelation period "
          "or order is read.")


# ------------------------------------------------------------------------------------ text
def stem(w: str) -> str:
    """Light English suffix stripper: enough to join create/creates/created/creating."""
    for suf in ("eth", "est", "ing", "ed", "es", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 4 and not w.endswith("ss"):
            w = w[:-len(suf)]
            break
    return w[:-1] if w.endswith("e") and len(w) > 4 else w


def tokens(text: str, drop_brackets: bool = False) -> list[str]:
    if drop_brackets:
        text = re.sub(r"\([^)]*\)|\[[^\]]*\]|˹[^˺]*˺", " ", text)
    words = re.findall(r"[^\W\d_]+", text.lower())
    return [stem(w) for w in words if len(w) > 2 and w not in STOP]


JALALAYN_ALT = re.compile(r"\bit is (?:also )?said(?: that)? (?:it|this|these|they) |\b(?:some|others) say\b|"
                          r"\bor (?:it|this) (?:means|is|may|could)\b|\balternatively\b", re.I)


def has_alternative(text: str) -> bool:
    return bool(ALTERNATIVE.search(text))


# -------------------------------------------------------------------------------- measures
def translation_spread(texts: pd.DataFrame) -> np.ndarray:
    """1 - mean pairwise TF-IDF cosine of the translations (rows ayahs, columns translators)."""
    vec = TfidfVectorizer(analyzer=lambda t: tokens(t, True), sublinear_tf=True)
    vec.fit(texts.to_numpy().ravel())
    mats = [vec.transform(texts[c]) for c in texts.columns]
    sims = [np.asarray(mats[i].multiply(mats[j]).sum(axis=1)).ravel()
            for i in range(len(mats)) for j in range(i + 1, len(mats))]
    return 1 - np.mean(sims, axis=0)


def parallels(roots: list[set], surah: np.ndarray) -> pd.DataFrame:
    """Best root parallel in another surah for every ayah, where one passes the thresholds."""
    vec = TfidfVectorizer(analyzer=lambda s: sorted(s))
    x = vec.fit_transform(roots)
    sim = np.asarray((x @ x.T).todense())
    sim[surah[:, None] == surah[None, :]] = -1
    size = np.array([len(r) for r in roots])
    sim[:, size < MIN_ROOTS] = -1
    rows = []
    for i in np.flatnonzero(size >= MIN_ROOTS):
        for j in np.argsort(-sim[i], kind="stable")[:50]:
            if sim[i, j] < MIN_SIM:
                break
            if len(roots[i] & roots[j]) >= MIN_SHARED:
                rows.append((i, int(j), float(sim[i, j]), len(roots[i] & roots[j])))
                break
    return pd.DataFrame(rows, columns=["i", "j", "cosine", "shared_roots"])


def root_renderings(roots: list[set], vocab: list[set]) -> dict[str, set]:
    """English stems associated with each root (lift >= LIFT in translations of its ayahs)."""
    n = len(roots)
    df = Counter(w for v in vocab for w in v)
    where = defaultdict(list)
    for i, r in enumerate(roots):
        for x in r:
            where[x].append(i)
    out = {}
    for r, ix in where.items():
        c = Counter(w for i in ix for w in vocab[i])
        out[r] = {w for w, k in c.items()
                  if k >= LIFT_MIN_AYAHS and (k / len(ix)) / (df[w] / n) >= LIFT}
    return out


def supply(added: set, vocab: set, idf: dict) -> float:
    total = sum(idf.get(w, 0.0) for w in sorted(added))
    return sum(idf.get(w, 0.0) for w in sorted(added & vocab)) / total if total else np.nan


def supply_table(a, pairs, roots, all_vocab, literal, entries, idf, rend, rng) -> pd.DataFrame:
    groups = {k: g.index.to_numpy() for k, g in a.groupby(SB)}
    rows = []
    for i, j, cos, shared in pairs.itertuples(index=False):
        raw = entries[i] - all_vocab[i]
        linked = set().union(*(rend[r] for r in roots[i] & roots[j]))
        strict = raw - linked
        pool = groups[(a.surah[j], a.length_band[j])]
        pool = pool[(pool != j) & (pool != i)]
        if not len(pool) or not any(w in idf for w in strict):
            continue
        ctrl = rng.choice(pool, min(N_CONTROLS, len(pool)), replace=False)
        row = {"i": i, "j": j, "cosine": cos, "shared_roots": shared, "added_strict": len(strict)}
        for name, words in (("strict", strict), ("raw", raw)):
            row[f"{name}_parallel"] = supply(words, literal[j], idf)
            row[f"{name}_control"] = float(np.mean([supply(words, literal[k], idf) for k in ctrl]))
            row[f"{name}_gain"] = row[f"{name}_parallel"] - row[f"{name}_control"]
        rows.append(row)
    return pd.DataFrame(rows)


def attributed_words(roots: list[set], literal: list[set], rend_lift: dict) -> list[dict]:
    """Per ayah, each literal-translation word -> the ayah's root it is most associated with."""
    return [{w: max(sorted(r), key=lambda x: rend_lift[x].get(w, 0.0)) for w in sorted(v)} if r else {}
            for r, v in zip(roots, literal)]


def lifts(roots: list[set], vocab: list[set]) -> dict[str, dict]:
    """Smoothed lift of every English stem in the translations of each root's ayahs."""
    n, df, where = len(roots), Counter(w for v in vocab for w in v), defaultdict(list)
    for i, r in enumerate(roots):
        for x in r:
            where[x].append(i)
    return {r: {w: (k / (len(ix) + 1)) / (df[w] / n) for w, k in Counter(w for i in ix for w in vocab[i]).items()}
            for r, ix in where.items()}


def hit_rate(words: set, added: set, idf: dict) -> float:
    total = sum(idf[w] for w in sorted(words))
    return sum(idf[w] for w in sorted(words & added)) / total if total else np.nan


def corrected_table(a, pairs, roots, all_vocab, entries, idf, attr, rng, n_placebo=5) -> pd.DataFrame:
    """Per-word hit rate of parallel and controls, for the real and two kinds of placebo commentary."""
    groups = {k: g.index.to_numpy() for k, g in a.groupby(SB)}
    bands = {k: g.index.to_numpy() for k, g in a.groupby("length_band")}
    su, band = a.surah.to_numpy(), a.length_band.to_numpy()
    rows = []
    for i, j, cos, _ in pairs.itertuples(index=False):
        if not entries[i]:
            continue
        pool = groups[(su[j], band[j])]
        pool = pool[(pool != j) & (pool != i)]
        novel = lambda k: {w for w, r in attr[k].items() if r not in roots[i] and w not in all_vocab[i]}
        nj = novel(j)
        ctrl = [c for c in (novel(k) for k in rng.choice(pool, min(N_CONTROLS, len(pool)), replace=False)) if c] if len(pool) else []
        if not nj or not ctrl:
            continue
        b = bands[band[i]]
        b = b[(su[b] != su[i]) & (su[b] != su[j])]
        far = rng.choice(b, n_placebo, replace=False)
        near = [k for d in range(1, 6) for k in (i - d, i + d)
                if 0 <= k < len(a) and su[k] == su[i] and entries[k]]

        def gains(k):
            add = entries[k]
            return hit_rate(nj, add, idf), float(np.mean([hit_rate(c, add, idf) for c in ctrl]))
        p, c = gains(i)
        pf = [gains(k) for k in far if entries[k]]
        pn = [gains(k) for k in near]
        g = lambda z: float(np.mean([x - y for x, y in z])) if z else np.nan
        rows.append({"i": i, "j": j, "cosine": cos, "hit_parallel": p, "hit_control": c, "gain": p - c,
                     "placebo_gain": g(pf), "neighbour_gain": g(pn), "net_gain": p - c - g(pf),
                     "net_neighbour_gain": p - c - g(pn)})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------------------ statistics
def surah_test(gain: np.ndarray, surah: np.ndarray, rng) -> dict:
    """Mean gain; p by flipping the sign of whole surahs; CI by resampling surahs."""
    _, g = np.unique(surah, return_inverse=True)
    s, n = np.bincount(g, gain), np.bincount(g).astype(float)
    obs = s.sum() / n.sum()
    flips = rng.choice([-1.0, 1.0], (N_PERM, len(s))) @ s / n.sum()
    draw = rng.integers(0, len(s), (N_BOOT, len(s)))
    boot = s[draw].sum(1) / n[draw].sum(1)
    return {"estimate": obs, "ci_low": np.quantile(boot, .025), "ci_high": np.quantile(boot, .975),
            "p": (np.sum(np.abs(flips) >= abs(obs) - 1e-12) + 1) / (N_PERM + 1)}


def holm(p: np.ndarray) -> np.ndarray:
    o, out = np.argsort(p), np.empty(len(p))
    out[o] = np.minimum(np.maximum.accumulate(p[o] * (len(p) - np.arange(len(p)))), 1)
    return out


def stratified_diff(y, x, strata, surah, rng) -> dict:
    """Within-stratum mean difference (weights n1*n0/n); labels shuffled within stratum."""
    s = pd.factorize(strata, sort=True)[0]
    n, n1 = np.bincount(s), np.bincount(s, x)
    ok = ((n1 > 0) & (n1 < n))[s]
    y, x, surah = y[ok], x[ok], surah[ok]
    s = pd.factorize(s[ok], sort=True)[0]
    _, g = np.unique(surah, return_inverse=True)

    def stat(x_, w):
        n1_, n0_ = np.bincount(s, w * x_), np.bincount(s, w * ~x_)
        m = (n1_ > 0) & (n0_ > 0)
        d = np.bincount(s, w * x_ * y)[m] / n1_[m] - np.bincount(s, w * ~x_ * y)[m] / n0_[m]
        wt = n1_[m] * n0_[m] / (n1_[m] + n0_[m])
        return float(np.sum(wt * d) / wt.sum())

    one = np.ones(len(y))
    obs = stat(x, one)
    base, hits = np.argsort(s, kind="stable"), 0
    for _ in range(N_PERM):
        px = np.empty_like(x)
        px[base] = x[np.lexsort((rng.random(len(s)), s))]
        hits += abs(stat(px, one)) >= abs(obs) - 1e-12
    k = g.max() + 1
    boot = [stat(x, np.bincount(rng.integers(0, k, k), minlength=k).astype(float)[g])
            for _ in range(N_BOOT)]
    return {"estimate": obs, "ci_low": np.quantile(boot, .025), "ci_high": np.quantile(boot, .975),
            "p": (hits + 1) / (N_PERM + 1), "ayahs": len(y)}


# ------------------------------------------------------------------------------------ main
def load():
    a, _ = ayah_table()
    a = a.sort_values(["surah", "ayah"]).reset_index(drop=True)
    key = pd.MultiIndex.from_frame(a[["surah", "ayah"]])
    t = pd.read_csv(TRANSLATIONS, keep_default_na=False)
    t = t.pivot(index=["surah_no", "ayah_no_surah"], columns="translator", values="text").loc[key]
    e = pd.read_csv(TAFSIR, keep_default_na=False)
    e = e.assign(ok=e.contamination_with.eq(""))
    taf = e.pivot(index=["surah", "ayah"], columns="work", values="text").loc[key]
    clean = e.pivot(index=["surah", "ayah"], columns="work", values="ok").loc[key].astype(bool)
    m = pd.read_csv(MORPH, usecols=["surah", "ayah", "root"], keep_default_na=False)
    m = m[m.root.ne("")]
    sets = m.groupby(["surah", "ayah"]).root.agg(lambda s: {r for x in s for r in re.split(r"\s*\|+\s*", x) if r})
    roots = [sets.get(k, set()) for k in key]
    assert len(a) == len(t) == len(taf) == 6236
    return a, t, taf, clean, roots


def analyse():
    rng = np.random.default_rng(SEED)
    a, t, taf, clean, roots = load()
    a["spread"] = translation_spread(t)
    a["alternative"] = [has_alternative(x) for x in taf.ibn_abbas]
    a["alternatives"] = [len(ALTERNATIVE.findall(x)) for x in taf.ibn_abbas]
    df_root = Counter(r for s in roots for r in s)
    a["rare_root"] = [any(df_root[r] <= RARE_MAX_AYAHS for r in s) for s in roots]

    by = {c: [set(tokens(x)) for x in t[c]] for c in t.columns}
    all_vocab = [set().union(*(by[c][i] for c in by)) for i in range(len(a))]
    literal = [set().union(*(by[c][i] for c in LITERAL)) for i in range(len(a))]
    df = Counter(w for v in literal for w in v)
    idf = {w: float(np.log(len(a) / k)) for w, k in df.items()}
    rend = root_renderings(roots, all_vocab)
    pairs = parallels(roots, a.surah.to_numpy())

    sup = {}
    for work in ("ibn_abbas", "jalalayn"):
        ent = [set(tokens(x)) if ok else set() for x, ok in zip(taf[work], clean[work])]
        s = supply_table(a, pairs, roots, all_vocab, literal, ent, idf, rend, rng)
        sup[work] = s.join(a[["surah", "ayah", "length_band", "alternative"]], on="i")
    lift = lifts(roots, all_vocab)
    attr = attributed_words(roots, literal, lift)
    cor, placebo_old = {}, {}
    for work in sup:
        ent = [set(tokens(x)) if ok else set() for x, ok in zip(taf[work], clean[work])]
        c = corrected_table(a, pairs, roots, all_vocab, ent, idf, attr, rng)
        cor[work] = c.join(a[["surah", "ayah", "length_band", "alternative"]], on="i")
        # the planned score with commentary swapped for a random other ayah's, same length band
        swap = np.empty(len(a), int)
        for _, g in a.groupby("length_band"):
            ix = g.index.to_numpy()
            swap[ix] = np.roll(rng.permutation(ix), 1)[np.argsort(np.argsort(ix))]
        o = supply_table(a, pairs, roots, all_vocab, literal, [ent[k] for k in swap], idf, rend, rng)
        placebo_old[work] = o.join(a[["surah"]], on="i")
    main_, rep = sup["ibn_abbas"], sup["jalalayn"]

    strata = lambda d, c: d[c].astype(str).agg("|".join, axis=1).to_numpy()
    sur = lambda d: d.surah.to_numpy()

    def odds(name, role, x, cols, d=a):
        r = run_test(d, "alternative", cols, name, role, rng, x=d[x].to_numpy(), n_perm=N_PERM, boot=role == "planned")
        return {"test": name, "role": role, "measure": "CMH odds ratio", "estimate": r["cmh_odds_ratio"],
                "ci_low": r["boot_ci_low"], "ci_high": r["boot_ci_high"], "p": r["perm_p_two_sided"],
                "ayahs": r["ayahs"], "group_mean": r["share_nature"], "other_mean": r["share_other"]}

    def spread(name, role, cols):
        r = stratified_diff(a.spread.to_numpy(), a.alternative.to_numpy(), strata(a, cols), sur(a), rng)
        return {"test": name, "role": role, "measure": "mean difference", **r,
                "group_mean": a.spread[a.alternative].mean(), "other_mean": a.spread[~a.alternative].mean()}

    def gain(name, role, d, kind="strict"):
        return {"test": name, "role": role, "measure": "mean gain", "ayahs": len(d),
                "group_mean": d[f"{kind}_parallel"].mean(), "other_mean": d[f"{kind}_control"].mean(),
                **surah_test(d[f"{kind}_gain"].to_numpy(), sur(d), rng)}

    op = main_.alternative.to_numpy()
    rows = [
        spread("H16_alternatives_vs_translation_spread", "planned", SB),
        odds("H17_rare_root", "planned", "rare_root", SB),
        odds("H18_nature", "planned", "nature", SB),
        gain("H19_parallel_supplies_added_words", "planned", main_),
        {"test": "H20_supply_greater_for_open", "role": "planned", "measure": "difference in gain",
         **stratified_diff(main_.strict_gain.to_numpy(), op, strata(main_, SB), sur(main_), rng),
         "group_mean": main_.strict_gain[op].mean(), "other_mean": main_.strict_gain[~op].mean()},
    ]
    exact = ["surah", "ayah_word_count"]
    far = lambda d: d[d.cosine < DUPLICATE_SIM]
    rows += [
        gain("H19_replication_jalalayn", "replication", rep),
        spread("H16_exact_length", "sensitivity", exact),
        odds("H17_exact_length", "sensitivity", "rare_root", exact),
        odds("H18_exact_length", "sensitivity", "nature", exact),
        odds("H18_without_sky_earth_only", "sensitivity", "nature", SB, a[~a.only_sky_earth].reset_index(drop=True)),
        gain("H19_without_near_duplicates", "sensitivity", far(main_)),
        gain("H19_replication_without_near_duplicates", "sensitivity", far(rep)),
        gain("H19_synonyms_kept", "descriptive", main_, "raw"),
    ]

    def net(name, role, d, col, other):
        d = d[d[col].notna()]
        return {"test": name, "role": role, "measure": "net gain in hit rate", "ayahs": len(d),
                "group_mean": d.gain.mean(), "other_mean": d[other].mean(),
                **surah_test(d[col].to_numpy(), sur(d), rng)}

    def h20c(name, role, d):
        d = d[d.net_gain.notna()]
        o = d.alternative.to_numpy()
        return {"test": name, "role": role, "measure": "difference in net gain",
                **stratified_diff(d.net_gain.to_numpy(), o, strata(d, SB), sur(d), rng),
                "group_mean": d.net_gain[o].mean(), "other_mean": d.net_gain[~o].mean()}

    for work, tag, role in (("ibn_abbas", "", "corrected"), ("jalalayn", "_jalalayn", "corrected_replication")):
        c = cor[work]
        rows += [
            net("H19c_parallel_vs_placebo" + tag, role, c, "net_gain", "placebo_gain"),
            net("H19n_parallel_vs_neighbours" + tag, role, c, "net_neighbour_gain", "neighbour_gain"),
            h20c("H20c_greater_for_open" + tag, role, c),
            net("H19c_without_near_duplicates" + tag, "corrected_sensitivity", far(c), "net_gain", "placebo_gain"),
            net("H19n_without_near_duplicates" + tag, "corrected_sensitivity", far(c), "net_neighbour_gain", "neighbour_gain"),
            gain("placebo_of_planned_strict_score" + tag, "calibration", placebo_old[work]),
            gain("placebo_of_synonyms_kept_score" + tag, "calibration", placebo_old[work], "raw"),
        ]
        d = c[c.placebo_gain.notna()]
        rows.append({"test": "placebo_of_corrected_score" + tag, "role": "calibration", "measure": "mean gain",
                     "ayahs": len(d), **surah_test(d.placebo_gain.to_numpy(), sur(d), rng)})
    a["alternative_jalalayn"] = [bool(JALALAYN_ALT.search(x)) for x in taf.jalalayn]
    rows.append(odds("alternatives_agree_jalalayn", "reliability", "alternative_jalalayn", SB))
    for x, y in ((("pickthall", "arberry"), ("yusuf_ali", "tahir_ul_qadri")),
                 (("pickthall", "yusuf_ali"), ("arberry", "quran_dataset")),
                 (("arberry", "tahir_ul_qadri"), ("pickthall", "quran_dataset"))):
        u, v = translation_spread(t[list(x)]), translation_spread(t[list(y)])
        resid = lambda z: pd.Series(z).groupby(a.ayah_word_count).rank(pct=True)
        rows.append({"test": f"spread_reliability_{'_'.join(x)}__{'_'.join(y)}", "role": "reliability",
                     "measure": "rank correlation within exact length", "estimate": resid(u).corr(resid(v)), "ayahs": len(a)})
    r = pd.DataFrame(rows)
    hc = r.role.eq("corrected")
    r.loc[hc, "holm_p"] = holm(r.p[hc].to_numpy())
    pl = r.role.eq("planned")
    r.loc[pl, "bh_q"] = bh(r.p[pl].to_numpy())
    return a, t, taf, r, sup, cor


def write(df, name, keys, desc):
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / name, index=False, float_format="%.6g")
    write_manifest(OUT / name, df, BUILDER, [MORPH, MASTER, MENTIONS, TRANSLATIONS, TAFSIR], keys, desc, POLICY,
                   {"dataset_layer": "results/exploratory", "status": "exploratory (planned, not pre-registered)",
                    "parameters": {"seed": SEED, "n_perm": N_PERM, "n_boot": N_BOOT, "min_cosine": MIN_SIM,
                                   "rare_max_ayahs": RARE_MAX_AYAHS, "controls": N_CONTROLS}})


def main() -> None:
    a, t, taf, r, sup, cor = analyse()
    write(r, "open_meaning_tests.csv", ["test"], {
        "test": "Test name (docs/open_meaning.md).", "role": "planned | corrected (post hoc, Amendment 1) | replication | sensitivity | calibration | reliability.",
        "measure": "What estimate is.", "estimate": "Effect estimate.", "ci_low": "Surah-bootstrap 2.5 %.",
        "ci_high": "Surah-bootstrap 97.5 %.", "p": "Two-sided permutation or sign-flip p.",
        "ayahs": "Ayahs used.", "group_mean": "Raw mean or share: exposed group, or the parallel.",
        "other_mean": "Raw mean or share: other group, or the control.",
        "holm_p": "Holm-adjusted p over the three corrected tests.", "bh_q": "Benjamini-Hochberg q over the five planned tests."})
    write(a[["surah", "ayah", "ayah_word_count", "nature", "rare_root", "alternative", "alternatives", "spread"]],
          "ayah_openness.csv", ["surah", "ayah"], {
        "surah": "Surah.", "ayah": "Ayah.", "ayah_word_count": "Words.", "nature": "Strict nature mention.",
        "rare_root": "Has a root found in at most 5 ayahs.", "alternative": "Tanwir records an alternative reading.",
        "alternatives": "Number of alternative markers.", "spread": "1 - mean pairwise cosine of five translations."})
    cols = ["surah", "ayah", "parallel_surah", "parallel_ayah", "cosine", "shared_roots", "alternative",
            "added_strict", "strict_parallel", "strict_control", "strict_gain"]
    s = pd.concat([d.assign(work=w) for w, d in sup.items()])
    s["parallel_surah"], s["parallel_ayah"] = a.surah.to_numpy()[s.j], a.ayah.to_numpy()[s.j]
    write(s[["work"] + cols], "parallel_supply.csv", ["work", "surah", "ayah"], {
        "work": "Commentary.", "surah": "Surah.", "ayah": "Ayah.", "parallel_surah": "Parallel's surah.",
        "parallel_ayah": "Parallel's ayah.", "cosine": "IDF-weighted root cosine.", "shared_roots": "Roots in both.",
        "alternative": "Tanwir records an alternative.", "added_strict": "Added words after removing synonyms of shared roots.",
        "strict_parallel": "Weighted share found in the parallel.", "strict_control": "Same for the controls.",
        "strict_gain": "Parallel minus control."})
    c = pd.concat([d.assign(work=w) for w, d in cor.items()])
    c["parallel_surah"], c["parallel_ayah"] = a.surah.to_numpy()[c.j], a.ayah.to_numpy()[c.j]
    num = ["hit_parallel", "hit_control", "gain", "placebo_gain", "neighbour_gain", "net_gain", "net_neighbour_gain"]
    write(c[["work", "surah", "ayah", "parallel_surah", "parallel_ayah", "cosine", "alternative"] + num],
          "parallel_supply_corrected.csv", ["work", "surah", "ayah"], {
        "work": "Commentary.", "surah": "Surah.", "ayah": "Ayah.", "parallel_surah": "Parallel's surah.",
        "parallel_ayah": "Parallel's ayah.", "cosine": "IDF-weighted root cosine.", "alternative": "Tanwir records an alternative.",
        "hit_parallel": "Weighted share of the parallel's novel words that the commentary added.", "hit_control": "Same, controls.",
        "gain": "Parallel minus control.", "placebo_gain": "Gain with other surahs' commentary.",
        "neighbour_gain": "Gain with neighbouring ayahs' commentary.", "net_gain": "gain - placebo_gain.",
        "net_neighbour_gain": "gain - neighbour_gain."})
    print(r.drop(columns=["measure"]).round(4).to_string())


if __name__ == "__main__":
    main()
