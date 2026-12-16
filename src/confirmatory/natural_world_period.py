"""CONFIRMATORY (pre-registered): does the Qur'an's use of nature differ between Makki and Madani
surahs, and along the revelation order?

Implements docs/natural_world_preregistration.md, frozen in f6897f8 before this code was written.

Blindness: by default the code runs on SCRAMBLED labels (28 of 114 surahs drawn at random as
"Madani", a random order, no exception claims) and never opens a revelation file. Only
`--real` reads `data/validated/surah_revelation.csv`, the exception claims and the Noldeke
order, after checking every input against the hashes frozen in the pre-registration. The real
run is done once (procedure step 4).

Run (scrambled, for development):  python -m src.confirmatory.natural_world_period
Run (real, once):                  python -m src.confirmatory.natural_world_period --real
"""
from __future__ import annotations

import argparse
import hashlib
from collections import Counter, defaultdict
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from src.atlas.common import PROCESSED, RESULTS, ROOT, write_manifest
from src.exploratory.nature_questions import ayah_table
from src.exploratory.verb_aspect import cmh, verb_tokens

MORPH = PROCESSED / "morphology_word_dataset.csv"
MASTER = PROCESSED / "master_word_dataset.csv"
MENTIONS = PROCESSED / "natural_world_mentions.csv"
OATHS = RESULTS / "exploratory" / "oaths" / "oath_objects.csv"
REVELATION = ROOT / "data" / "validated" / "surah_revelation.csv"
EXCEPTIONS = ROOT / "data" / "validated" / "surah_revelation_exceptions.csv"
NOLDEKE = PROCESSED / "revelation" / "noldeke_order_interim.csv"
BUILDER = "src/confirmatory/natural_world_period.py"
PREREG = "docs/natural_world_preregistration.md"
FREEZE_COMMIT = "f6897f8"

SEED = 20261218            # frozen in the pre-registration
SCRAMBLE_SEED = 777        # development labels only
N_PERM = 10000
N_BOOT = 2000
N_MADANI = 28
ALPHA = 0.05
NEGLIGIBLE = (0.9, 1.1)
EQUIV_MARGIN = 0.10
WINDOW = 5                 # D8 window, for S3
ORDER_MIN_N = 3            # D1 pair threshold, for S4
SIGHT_EARTH = ("sky", "earth")

FROZEN_HASHES = {
    MENTIONS: "ac06fd7c27ccda69f36b125e94479e9ab8ba2f312b35cdbfbe708c31183fc8c7",
    MORPH: "e59c95f78ec771532c480f601fdd6a2fc02376838175e27cdc54cbdc50324a96",
    MASTER: "2594ad1b3add9b2ddd04ca2bff5abe670fe7280bed1f2c3477fc3645d6e6d112",
    REVELATION: "db296e9ea2628e975d220e1fba921bf915538885112e7fd310aab9c5d3f0eddf",
    EXCEPTIONS: "8ea80b65e6655efc071c0801cf5c6ce3f4a14dc1cd9426bfee54e573a2a1af2a",
    NOLDEKE: "0ee7891675d3064e20518229013ae855e0e8beeb32f0e4b4b39615734a43f846",
    OATHS: "c23d7d4f90644c926c71a5a0bc0fff5f0ba4f8acd9a821aec6e10ccc01d023b0",
}
REVELATION_FILES = (REVELATION, EXCEPTIONS, NOLDEKE)

POLICY = ("Confirmatory analysis under a frozen pre-registration (docs/natural_world_"
          "preregistration.md). Compares the text of surahs classified Makki and Madani, and "
          "along one traditional order. Observations about the text, not evidence of origin; "
          "the labels are traditional proxies for time.")


def sha256(path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ----------------------------------------------------------------------------- labels
def scrambled_labels() -> dict:
    """Development labels: never touches a revelation file."""
    rng = np.random.default_rng(SCRAMBLE_SEED)
    surahs = np.arange(1, 115)
    period = pd.Series(0, index=surahs)
    period[rng.choice(surahs, N_MADANI, replace=False)] = 1
    return {"mode": "scrambled", "period": period,
            "order": pd.Series(rng.permutation(114) + 1, index=surahs),
            "noldeke": pd.Series(rng.permutation(114) + 1, index=surahs),
            "exceptions": pd.DataFrame(columns=["surah", "ayah_start", "ayah_end", "madani"])}


PERIOD_MAP = {"makki": 0, "meccan": 0, "mecca": 0, "madani": 1, "medinan": 1, "medina": 1}
PLACE_MAP = {"Medina": 1, "Mecca": 0}
PLACE_KNOWN = {"Medina", "Mecca", "other_or_journey"}


def real_labels() -> dict:
    """Read the revelation tables, after checking every input against the frozen hashes."""
    bad = [str(p.relative_to(ROOT)) for p, h in FROZEN_HASHES.items() if sha256(p) != h]
    if bad:
        raise SystemExit(f"Inputs differ from the frozen hashes: {bad}. Record a deviation first.")
    r = pd.read_csv(REVELATION, usecols=["surah", "period", "revelation_order"])
    per = r.period.astype(str).str.strip().str.lower().map(PERIOD_MAP)
    if per.isna().any() or int(per.sum()) != N_MADANI or len(r) != 114:
        raise SystemExit("Unexpected period values: expected 86 Makki and 28 Madani.")
    period = pd.Series(per.astype(int).to_numpy(), index=r.surah.to_numpy())
    order = pd.Series(r.revelation_order.astype(int).to_numpy(), index=r.surah.to_numpy())
    e = pd.read_csv(EXCEPTIONS, usecols=["surah", "ayah_start", "ayah_end", "claimed_place_class"])
    unknown = set(e.claimed_place_class.dropna()) - PLACE_KNOWN
    if unknown:
        raise SystemExit(f"Unknown exception place classes: {unknown}")
    e = e[e.claimed_place_class.isin(PLACE_MAP) & e.ayah_start.notna() & e.ayah_end.notna()]
    e = e.assign(madani=e.claimed_place_class.map(PLACE_MAP),
                 ayah_start=e.ayah_start.astype(int), ayah_end=e.ayah_end.astype(int))
    n = pd.read_csv(NOLDEKE, usecols=["surah", "noldeke_rank"])
    noldeke = pd.Series(n.noldeke_rank.to_numpy(), index=n.surah.to_numpy())
    return {"mode": "real", "period": period, "order": order, "noldeke": noldeke,
            "exceptions": e[["surah", "ayah_start", "ayah_end", "madani"]].reset_index(drop=True)}


# ----------------------------------------------------------------------------- ayah variables
def ruling_frame() -> pd.Series:
    """Per (surah, ayah): a 2MP imperative, or ya ayyuha lladhina amanu (section 3)."""
    m = pd.read_csv(MORPH, usecols=["surah", "ayah", "word_position_in_ayah", "lemma",
                                    "raw_morphology_analysis"])
    m = m[m.raw_morphology_analysis.notna()].sort_values(["surah", "ayah", "word_position_in_ayah"])
    imp = np.zeros(len(m), bool)
    is_verb_amana = np.zeros(len(m), bool)
    for i, raw in enumerate(m.raw_morphology_analysis):
        for seg in raw.split(" || "):
            t = seg.split("|")
            if t[0] == "STEM" and "POS:V" in t:
                if "IMPV" in t and "2MP" in t:
                    imp[i] = True
                if "LEM:'aAmana" in t:
                    is_verb_amana[i] = True
    m = m.assign(_imp=imp, _amana=is_verb_amana)
    g = m.groupby(["surah", "ayah"], sort=False)
    lem1 = g.lemma.shift(-1)
    am2 = g._amana.shift(-2).fillna(False).astype(bool)
    voc = (m.lemma == ">ay~uhaA") & (lem1 == "{l~a*iY") & am2
    m = m.assign(_voc=voc.to_numpy())
    out = m.groupby(["surah", "ayah"])[["_imp", "_voc"]].any()
    return out._imp | out._voc


def build_ayahs() -> pd.DataFrame:
    a, _ = ayah_table()
    a = a.merge(ruling_frame().rename("ruling").reset_index(), on=["surah", "ayah"], how="left")
    a["ruling"] = a.ruling.fillna(False).astype(bool)
    a["appeal"] = a.q_neg | a.sight
    return a.sort_values(["surah", "ayah"]).reset_index(drop=True)


# ----------------------------------------------------------------------------- statistics
def holm(p: np.ndarray) -> np.ndarray:
    p = np.asarray(p, float)
    order = np.argsort(p)
    adj = np.empty(len(p))
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(p) - rank) * p[i]))
        adj[i] = run
    return adj


def _two_sided_hit(v: float, obs: float) -> bool:
    if not (np.isfinite(v) and v > 0):
        return True
    lo = abs(np.log(obs)) if np.isfinite(obs) and obs > 0 else np.inf
    return abs(np.log(v)) >= lo - 1e-12


class Design:
    """Rows (ayahs or tokens) with a surah index, so that labels can be permuted across surahs."""

    def __init__(self, df: pd.DataFrame, labels: dict, strata_col: str, y_col: str,
                 use_exceptions: bool = False, ayah_col: str = "ayah"):
        self.df = df.reset_index(drop=True)
        codes, _ = pd.factorize(self.df[strata_col].astype(str), sort=True)
        self.strata = codes.astype(np.int64)
        self.y = self.df[y_col].to_numpy().astype(bool)
        self.surah_ix = self.df.surah.to_numpy() - 1
        self.override = np.full(len(self.df), -1)
        if use_exceptions:
            for e in labels["exceptions"].itertuples(index=False):
                hit = ((self.df.surah == e.surah) & (self.df[ayah_col] >= e.ayah_start)
                       & (self.df[ayah_col] <= e.ayah_end)).to_numpy()
                self.override[hit] = e.madani

    def x(self, surah_labels: np.ndarray, w=None) -> np.ndarray:
        x = surah_labels[self.surah_ix]
        return np.where(self.override >= 0, self.override, x).astype(bool)

    def odds_ratio(self, surah_labels, w=None) -> float:
        return cmh(self.strata, self.y, self.x(surah_labels), w)


def perm_p(design: Design, labels: np.ndarray, obs: float, rng, n_perm=N_PERM) -> float:
    hits = 0
    for _ in range(n_perm):
        if _two_sided_hit(design.odds_ratio(rng.permutation(labels)), obs):
            hits += 1
    return (hits + 1) / (n_perm + 1)


def stratified_surah_weights(labels: np.ndarray, rng) -> np.ndarray:
    """Surah bootstrap weights, drawn separately within Makki and within Madani surahs."""
    w = np.zeros(len(labels))
    for v in (0, 1):
        idx = np.flatnonzero(labels == v)
        w += np.bincount(rng.choice(idx, len(idx), replace=True), minlength=len(labels))
    return w


def boot_ci(design: Design, labels: np.ndarray, rng, level=0.95, n_boot=N_BOOT):
    vals = np.empty(n_boot)
    for i in range(n_boot):
        w = stratified_surah_weights(labels, rng)[design.surah_ix]
        vals[i] = design.odds_ratio(labels, w)
    vals = vals[np.isfinite(vals) & (vals > 0)]
    a = (1 - level) / 2
    return float(np.quantile(vals, a)), float(np.quantile(vals, 1 - a))


def shares(design: Design, labels: np.ndarray):
    x = design.x(labels)
    return int(len(x)), int(x.sum()), float(design.y[x].mean()), float(design.y[~x].mean())


# ----------------------------------------------------------------------------- primary
PRIMARY = [
    # id, subset, outcome, predicted direction (-1: OR < 1, +1: OR > 1)
    ("C1", "all", "nature", -1),
    ("C2", "nature", "ruling", +1),
    ("C3", "nature", "appeal", -1),
]


def _subset(a: pd.DataFrame, which: str) -> pd.DataFrame:
    return a if which == "all" else a[a.nature]


def verdict(adj_p: float, est: float, direction: int) -> str:
    if adj_p >= ALPHA:
        return "not confirmed"
    right = est < 1 if direction < 0 else est > 1
    return "confirmed" if right else "reversed"


def primary(a, labels, L, rng) -> pd.DataFrame:
    rows = []
    for tid, which, y, direction in PRIMARY:
        d = Design(_subset(a, which), labels, "length_band", y)
        obs = d.odds_ratio(L)
        p = perm_p(d, L, obs, rng)
        lo, hi = boot_ci(d, L, rng)
        n, n_mad, s_mad, s_mak = shares(d, L)
        rows.append({"test": tid, "family": "primary", "units": "ayahs (" + which + ")",
                     "outcome": y, "n_units": n, "n_madani_units": n_mad,
                     "share_madani": s_mad, "share_makki": s_mak,
                     "statistic": "CMH odds ratio, Madani vs Makki, within length deciles",
                     "estimate": obs, "ci_low": lo, "ci_high": hi, "ci_level": 0.95,
                     "p_two_sided": p, "predicted": "OR < 1" if direction < 0 else "OR > 1"})
    out = pd.DataFrame(rows)
    out["p_holm"] = holm(out.p_two_sided.to_numpy())
    out["verdict"] = [verdict(q, e, d) for q, e, (_, _, _, d) in zip(out.p_holm, out.estimate, PRIMARY)]
    out["negligible"] = out.estimate.between(*NEGLIGIBLE)
    return out


# ----------------------------------------------------------------------------- sensitivity
def van_elteren(values: np.ndarray, x: np.ndarray, tert: np.ndarray) -> float:
    """Weighted mean over strata of AUC(Madani > Makki); weights n1*n0/(n+1)."""
    num = den = 0.0
    for t in np.unique(tert):
        m = tert == t
        v1, v0 = values[m & x], values[m & ~x]
        if len(v1) == 0 or len(v0) == 0:
            continue
        diff = v1[:, None] - v0[None, :]
        auc = ((diff > 0).sum() + 0.5 * (diff == 0).sum()) / (len(v1) * len(v0))
        wt = len(v1) * len(v0) / (m.sum() + 1)
        num += wt * auc
        den += wt
    return num / den if den else np.nan


def surah_level(df: pd.DataFrame, y: str, L: np.ndarray, rng, n_perm=N_PERM) -> dict:
    s = df.groupby("surah").agg(share=(y, "mean"), mean_len=("ayah_word_count", "mean"))
    tert = pd.qcut(s.mean_len, 3, labels=False, duplicates="drop").to_numpy()
    x = L[s.index.to_numpy() - 1].astype(bool)
    v = s.share.to_numpy()
    obs = van_elteren(v, x, tert)
    hits = 0
    for _ in range(n_perm):
        xp = x.copy()
        for t in np.unique(tert):
            m = np.flatnonzero(tert == t)
            xp[m] = rng.permutation(x[m])
        if abs(van_elteren(v, xp, tert) - 0.5) >= abs(obs - 0.5) - 1e-12:
            hits += 1
    return {"estimate": obs, "p_two_sided": (hits + 1) / (n_perm + 1), "n_units": int(len(s))}


def sensitivity(a, labels, L, rng) -> pd.DataFrame:
    rows = []
    for tid, which, y, _ in PRIMARY:
        base = _subset(a, which)
        variants = [
            ("a_exceptions_applied", Design(base, labels, "length_band", y, use_exceptions=True)),
            ("b_exact_length", Design(base, labels, "ayah_word_count", y)),
            ("c_non_narrative", Design(base[~base.narrative], labels, "length_band", y)),
            ("e_without_sky_earth_only", Design(base[~base.only_sky_earth], labels, "length_band", y)),
        ]
        for name, d in variants:
            obs = d.odds_ratio(L)
            n, n_mad, s_mad, s_mak = shares(d, L)
            rows.append({"test": tid, "variant": name, "statistic": "CMH odds ratio",
                         "estimate": obs, "p_two_sided": perm_p(d, L, obs, rng),
                         "n_units": n, "n_madani_units": n_mad, "share_madani": s_mad,
                         "share_makki": s_mak, "detail": ""})
        d = Design(base, labels, "length_band", y)
        loso = []
        for s in np.unique(d.df.surah):
            keep = (d.df.surah != s).to_numpy()
            sub = Design(d.df[keep], labels, "length_band", y)
            loso.append((sub.odds_ratio(L), int(s)))
        lo, hi = min(loso), max(loso)
        rows.append({"test": tid, "variant": "d_leave_one_surah_out", "statistic": "CMH odds ratio",
                     "estimate": np.nan, "p_two_sided": np.nan, "n_units": len(d.df),
                     "n_madani_units": int(d.x(L).sum()), "share_madani": np.nan,
                     "share_makki": np.nan,
                     "detail": f"min {lo[0]:.4f} (without surah {lo[1]}); max {hi[0]:.4f} (without surah {hi[1]})"})
        r = surah_level(base, y, L, rng)
        rows.append({"test": tid, "variant": "f_surah_level_van_elteren",
                     "statistic": "stratified AUC (Madani > Makki), length tertiles",
                     "estimate": r["estimate"], "p_two_sided": r["p_two_sided"],
                     "n_units": r["n_units"], "n_madani_units": int(L[base.surah.unique() - 1].sum()),
                     "share_madani": np.nan, "share_makki": np.nan, "detail": "surahs as units"})
        rows.append({"test": tid, "variant": "g_full_lexicon", "statistic": "", "estimate": np.nan,
                     "p_two_sided": np.nan, "n_units": 0, "n_madani_units": 0,
                     "share_madani": np.nan, "share_makki": np.nan,
                     "detail": "not run (pre-registration section 9, decision 2)"})
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- secondary
def s1_trend(a, labels, rank: pd.Series) -> dict:
    band_rate = a.groupby("length_band").nature.transform("mean")
    s = a.assign(_exp=band_rate).groupby("surah").agg(obs=("nature", "mean"), exp=("_exp", "mean"))
    s["resid"] = s.obs - s.exp
    makki = labels["period"][labels["period"] == 0].index
    s = s.loc[s.index.isin(makki)]
    rho, p = spearmanr(s.resid, rank.reindex(s.index))
    return {"estimate": float(rho), "p_two_sided": float(p), "n_units": int(len(s))}


def s2_oaths(labels, L, rng) -> dict:
    o = pd.read_csv(OATHS, usecols=["surah", "object_in_strict_nature_lexicon", "speaker_final"])
    y = (o.object_in_strict_nature_lexicon.astype(bool) & (o.speaker_final == "divine")).to_numpy()
    ix = o.surah.to_numpy() - 1

    def diff(lab):
        x = lab[ix].astype(bool)
        if x.sum() == 0 or (~x).sum() == 0:
            return np.nan
        return y[x].mean() - y[~x].mean()

    obs = diff(L)
    if not np.isfinite(obs):
        return {"estimate": np.nan, "p_two_sided": np.nan, "n_units": len(o),
                "n_madani_units": int(L[ix].sum()), "detail": "not testable: no oath objects in one period"}
    hits = sum(1 for _ in range(N_PERM)
               if (lambda v: not np.isfinite(v) or abs(v) >= abs(obs) - 1e-12)(diff(rng.permutation(L))))
    x = L[ix].astype(bool)
    return {"estimate": float(obs), "p_two_sided": (hits + 1) / (N_PERM + 1), "n_units": len(o),
            "n_madani_units": int(x.sum()), "share_madani": float(y[x].mean()),
            "share_makki": float(y[~x].mean()), "detail": "difference in share, Madani minus Makki"}


def s3_aspect(L, rng) -> dict:
    v = verb_tokens()
    v = v[v.aspect.isin(["PERF", "IMPF"])].reset_index(drop=True)
    codes, _ = pd.factorize(v.lemma, sort=True)
    strata = codes.astype(np.int64)
    impf = (v.aspect == "IMPF").to_numpy()
    near = (v.dist <= WINDOW).to_numpy()
    ix = v.surah.to_numpy() - 1

    def stat(lab):
        x = lab[ix].astype(bool)
        o_mak = cmh(strata, impf, near, (~x).astype(float))
        o_mad = cmh(strata, impf, near, x.astype(float))
        if not all(np.isfinite(t) and t > 0 for t in (o_mak, o_mad)):
            return np.nan, o_mak, o_mad
        return np.log(o_mak) - np.log(o_mad), o_mak, o_mad

    obs, o_mak, o_mad = stat(L)
    hits = 0
    for _ in range(N_PERM):
        s, _, _ = stat(rng.permutation(L))
        if not np.isfinite(s) or abs(s) >= abs(obs) - 1e-12:
            hits += 1
    return {"estimate": float(obs), "p_two_sided": (hits + 1) / (N_PERM + 1), "n_units": int(len(v)),
            "n_madani_units": int(L[ix].sum()),
            "detail": f"log OR Makki minus log OR Madani; OR Makki {o_mak:.4f}, OR Madani {o_mad:.4f}"}


def pair_instances() -> pd.DataFrame:
    """D1 ordered pair instances, keeping only pairs with >= 3 instances and a strict majority."""
    men = pd.read_csv(MENTIONS, usecols=["surah", "ayah", "word_position_in_ayah", "concept_id"])
    first = men.groupby(["surah", "ayah", "concept_id"]).word_position_in_ayah.min().reset_index()
    first = first.sort_values(["surah", "ayah", "word_position_in_ayah", "concept_id"])
    seqs = {k: list(g.concept_id) for k, g in first.groupby(["surah", "ayah"], sort=True)}
    cnt, inst = Counter(), []
    for (s, a), seq in seqs.items():
        for i, j in combinations(range(len(seq)), 2):
            cnt[(seq[i], seq[j])] += 1
            inst.append((s, a, seq[i], seq[j]))
    rows = []
    for s, a, p, q in inst:
        n_pq, n_qp = cnt[(p, q)], cnt[(q, p)]
        if n_pq + n_qp < ORDER_MIN_N or n_pq == n_qp:
            continue
        rows.append({"surah": s, "ayah": a, "agrees": n_pq > n_qp})
    return pd.DataFrame(rows)


def s4_order(L, rng) -> dict:
    p = pair_instances()
    y = p.agrees.to_numpy()
    ix = p.surah.to_numpy() - 1

    def diff(lab, w=None):
        x = lab[ix].astype(bool)
        w = np.ones(len(y)) if w is None else w
        if w[x].sum() == 0 or w[~x].sum() == 0:
            return np.nan
        return np.average(y[x], weights=w[x]) - np.average(y[~x], weights=w[~x])

    obs = diff(L)
    vals = np.array([diff(L, stratified_surah_weights(L, rng)[ix]) for _ in range(N_BOOT)])
    vals = vals[np.isfinite(vals)]
    lo, hi = float(np.quantile(vals, 0.05)), float(np.quantile(vals, 0.95))
    x = L[ix].astype(bool)
    same = lo > -EQUIV_MARGIN and hi < EQUIV_MARGIN
    return {"estimate": float(obs), "ci_low": lo, "ci_high": hi, "ci_level": 0.90,
            "n_units": int(len(p)), "n_madani_units": int(x.sum()),
            "share_madani": float(y[x].mean()) if x.any() else np.nan,
            "share_makki": float(y[~x].mean()),
            "verdict": "same (equivalent within +-0.10)" if same else "not shown to be the same",
            "detail": "share of pair instances in the whole-text majority order, Madani minus Makki"}


def secondary(a, labels, L, rng) -> pd.DataFrame:
    s1 = s1_trend(a, labels, labels["order"])
    s1n = s1_trend(a, labels, labels["noldeke"])
    s2 = s2_oaths(labels, L, rng)
    s3 = s3_aspect(L, rng)
    s4 = s4_order(L, rng)
    rows = [
        {"test": "S1", "family": "secondary", "units": "Makki surahs", "outcome": "nature share (length-adjusted)",
         "statistic": "Spearman rho with revelation order", "predicted": "rho < 0", **s1, "_dir": -1, "_sign": 0.0},
        {"test": "S2", "family": "secondary", "units": "oath objects", "outcome": "nature object, divine speaker",
         "statistic": "difference in share", "predicted": "difference < 0", **s2, "_dir": -1, "_sign": 0.0},
        {"test": "S3", "family": "secondary", "units": "PERF/IMPF verb tokens", "outcome": "imperfect near nature (within lemma)",
         "statistic": "difference in log CMH OR", "predicted": "difference > 0", **s3, "_dir": +1, "_sign": 0.0},
        {"test": "S4", "family": "secondary (equivalence)", "units": "ordered nature-pair instances",
         "outcome": "follows whole-text majority order", "statistic": "difference in share",
         "predicted": "|difference| < 0.10", **s4, "_dir": 0, "_sign": 0.0},
        {"test": "S1_noldeke", "family": "secondary sensitivity", "units": "Makki surahs",
         "outcome": "nature share (length-adjusted)", "statistic": "Spearman rho with Noldeke rank",
         "predicted": "rho < 0", **s1n, "_dir": 0, "_sign": 0.0},
    ]
    out = pd.DataFrame(rows)
    fam = out.test.isin(["S1", "S2", "S3"]) & out.p_two_sided.notna()
    out["p_holm"] = np.nan
    out.loc[fam, "p_holm"] = holm(out.loc[fam, "p_two_sided"].to_numpy())
    for i, r in out.iterrows():
        if r.test in ("S1", "S2", "S3"):
            if not np.isfinite(r.p_holm):
                out.loc[i, "verdict"] = "not testable"
            elif r.p_holm >= ALPHA:
                out.loc[i, "verdict"] = "not confirmed"
            else:
                out.loc[i, "verdict"] = "confirmed" if np.sign(r.estimate) == r._dir else "reversed"
        elif r.test == "S1_noldeke":
            out.loc[i, "verdict"] = ""
    return out.drop(columns=["_dir", "_sign"])


# ----------------------------------------------------------------------------- output
COLS_TESTS = ["test", "family", "units", "outcome", "n_units", "n_madani_units", "share_madani",
              "share_makki", "statistic", "estimate", "ci_low", "ci_high", "ci_level",
              "p_two_sided", "p_holm", "predicted", "verdict", "negligible", "detail"]
DESC = {
    "test": "C1-C3 primary, S1-S4 secondary, S1_noldeke sensitivity (pre-registration sections 4 and 6)",
    "family": "primary / secondary / secondary (equivalence) / secondary sensitivity",
    "units": "Units of the test",
    "outcome": "Outcome variable (pre-registration section 3)",
    "n_units": "Units in the test", "n_madani_units": "Of those, units labelled Madani",
    "share_madani": "Outcome share among Madani units (pooled)",
    "share_makki": "Outcome share among Makki units (pooled)",
    "statistic": "What the estimate is", "estimate": "Point estimate",
    "ci_low": "Lower CI bound (stratified surah bootstrap)", "ci_high": "Upper CI bound",
    "ci_level": "CI level (0.95 primary, 0.90 for the S4 equivalence)",
    "p_two_sided": "Two-sided p: surah-label permutation (10,000); Spearman p for S1",
    "p_holm": "Holm-adjusted p within the family (C1-C3; S1-S3)",
    "predicted": "Direction stated in the pre-registration",
    "verdict": "Decision rule of the pre-registration",
    "negligible": "True if the OR lies between 0.9 and 1.1 (described as negligible)",
    "detail": "Notes",
    "variant": "Sensitivity analysis (pre-registration section 5, a-g)",
}


def write(df, name, keys, out_dir, mode, labels_inputs):
    path = out_dir / name
    df.to_csv(path, index=False, encoding="utf-8", lineterminator="\n", float_format="%.6g")
    inputs = [MORPH, MASTER, MENTIONS, OATHS] + (list(REVELATION_FILES) if mode == "real" else [])
    write_manifest(path, df, BUILDER, inputs, keys, {c: DESC.get(c, c) for c in df.columns}, POLICY,
                   extra={"dataset_layer": "results/confirmatory",
                          "status": ("confirmatory (pre-registered), real labels" if mode == "real"
                                     else "development run on SCRAMBLED labels: not a result"),
                          "label_mode": mode, "preregistration": PREREG,
                          "freeze_commit": FREEZE_COMMIT,
                          "parameters": {"seed": SEED, "scramble_seed": SCRAMBLE_SEED,
                                         "n_perm": N_PERM, "n_boot": N_BOOT}})


def run(real: bool) -> dict:
    labels = real_labels() if real else scrambled_labels()
    mode = labels["mode"]
    out_dir = RESULTS / "confirmatory" / ("natural_world_period" if real else "natural_world_period_scrambled")
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    L = labels["period"].reindex(np.arange(1, 115)).to_numpy().astype(int)
    a = build_ayahs()
    assert len(a) == 6236 and int(a.ayah_word_count.sum()) == 77881
    p = primary(a, labels, L, rng)
    s = secondary(a, labels, L, rng)
    sens = sensitivity(a, labels, L, rng)
    tests = pd.concat([p, s], ignore_index=True).reindex(columns=COLS_TESTS)
    write(tests, "period_tests.csv", ["test"], out_dir, mode, None)
    write(sens, "period_sensitivity.csv", ["test", "variant"], out_dir, mode, None)
    return {"mode": mode, "tests": tests, "sensitivity": sens}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--real", action="store_true",
                    help="use the real revelation labels (run ONCE, after the code commit is recorded)")
    args = ap.parse_args()
    r = run(args.real)
    pd.set_option("display.width", 200)
    print(f"label mode: {r['mode']}")
    print(r["tests"][["test", "n_units", "share_madani", "share_makki", "estimate", "ci_low", "ci_high",
                      "p_two_sided", "p_holm", "verdict"]].to_string())
    print(r["sensitivity"][["test", "variant", "estimate", "p_two_sided", "detail"]].to_string())


if __name__ == "__main__":
    main()
