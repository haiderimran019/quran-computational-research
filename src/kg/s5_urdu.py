"""Study S5 (prereg/S5_urdu_keeps_arabic.md): do Urdu translators keep the Arabic word when it has many meanings?"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

from .common import PRIVATE, PUBLIC, RESULTS, ROOT, SEED, norm, save_json
from .s2_polysemy import diff_test, strata

WEAK = set("اويءأإآؤئى")
# Urdu/Persian code points for letters that Arabic also has; letters Arabic lacks stay as they are
SAME = str.maketrans({"ک": "ك", "ی": "ي", "ہ": "ه", "ۃ": "ة", "ۂ": "ه", "ۀ": "ه", "ے": "ي", "ۓ": "ي"})
DROP = re.compile("[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640\u200c-\u200f]")
VOWEL = re.compile("[اويىءأإآؤئٱ]")


def words(text: str) -> list[str]:
    return re.findall("[\u0621-\u06d3]+", DROP.sub("", str(text)).translate(SAME))


def match_matrix(texts: list[str], roots: list[str]) -> np.ndarray:
    """matrix[root, verse] = does some word hold the three consonants in order, plus at most two others?"""
    where: dict[str, set] = {}
    for i, t in enumerate(texts):
        for w in words(t):
            s = VOWEL.sub("", w)
            if 3 <= len(s) <= 5:
                where.setdefault(s, set()).add(i)
    forms = list(where)
    blob = "\n".join(forms)
    line_of = np.cumsum([0] + [len(f) + 1 for f in forms])
    m = np.zeros((len(roots), len(texts)), bool)
    for k, r in enumerate(roots):
        for h in re.finditer(rf"^[^\n]*{r[0]}[^\n]*{r[1]}[^\n]*{r[2]}[^\n]*$", blob, re.M):
            m[k, list(where[forms[np.searchsorted(line_of, h.start())]])] = True
    return m


def run(draws: int = 20) -> dict:
    r = pd.read_csv(PUBLIC / "root_polysemy.csv")
    r["stratum"] = strata(r)
    ok = np.array([isinstance(x, str) and len(x) == 3 and not set(x) & WEAK and x[1] != x[2] for x in r.root_ar])
    r = r[ok & r.asl_ibn_faris.notna()].reset_index(drop=True)
    roots = r.root_ar.tolist()
    w = pd.read_csv(ROOT / "data/processed/unified_morphology_word_dataset.csv", low_memory=False)
    v = w.groupby(["surah", "ayah"]).size().reset_index(name="n")
    v["tenth"] = pd.qcut(v.n.rank(method="first"), 10, labels=False)
    vid = {k: i for i, k in enumerate(zip(v.surah, v.ayah))}
    rid = {x: i for i, x in enumerate(r.root)}
    has = np.zeros((len(r), len(v)), bool)          # does the Arabic verse contain the root?
    for s, a, x in zip(w.surah, w.ayah, w.root):
        if x in rid:
            has[rid[x], vid[(s, a)]] = True
    tenth = v.tenth.to_numpy()
    rng = np.random.default_rng(SEED)
    # 20 random same-length verses without the root, for every root-verse pair (same for all translators)
    pairs = [(k, i) for k in range(len(r)) for i in np.flatnonzero(has[k])]
    ctrl = [rng.choice(np.flatnonzero((tenth == tenth[i]) & ~has[k]), draws) for k, i in pairs]
    pk, pi, ctrl = np.array([p[0] for p in pairs]), np.array([p[1] for p in pairs]), np.array(ctrl)

    t = pd.read_parquet(PRIVATE / "translations.parquet")
    t = t[t.lang.isin(["ur", "fa"])]
    kept, false, sample = {}, {}, []
    for name, g in t.groupby("translation"):
        d = dict(zip(zip(g.surah, g.ayah), g.text))
        texts = [d.get(k, "") for k in zip(v.surah, v.ayah)]
        m = match_matrix(texts, roots)
        kept[name] = np.bincount(pk, m[pk, pi], len(r)) / np.bincount(pk, minlength=len(r))
        false[name] = np.bincount(pk, m[pk[:, None], ctrl].mean(1), len(r)) / np.bincount(pk, minlength=len(r))
        if name.startswith("ur"):
            hit = np.flatnonzero(m[pk, pi])
            for h in rng.choice(hit, 13, replace=False):
                k, i = pk[h], pi[h]
                rx = re.compile(".*".join(roots[k]))
                ws = [x for x in words(texts[i]) if 3 <= len(VOWEL.sub("", x)) <= 5 and rx.search(VOWEL.sub("", x))]
                sample.append((name, f"{v.surah[i]}:{v.ayah[i]}", roots[k], " / ".join(ws), texts[i]))
    K, F = pd.DataFrame(kept), pd.DataFrame(false)
    ur, fa = [c for c in K if c.startswith("ur")], [c for c in K if c.startswith("fa")]
    S = K - F
    many = r.asl_ibn_faris >= 2
    res = {"roots": len(r), "roots_many": int(many.sum()), "translators": ur,
           "kept_rate_urdu": round(float(K[ur].mean().mean()), 3), "false_rate_urdu": round(float(F[ur].mean().mean()), 3),
           "kept_rate_persian": round(float(K[fa].mean().mean()), 3), "false_rate_persian": round(float(F[fa].mean().mean()), 3),
           "H5": diff_test(S[ur].mean(axis=1), many, r.stratum),
           "control_persian": diff_test(S[fa].mean(axis=1), many, r.stratum),
           "each_translator": {c: diff_test(S[c], many, r.stratum, 2000)["adjusted_difference"] for c in ur}}
    x = pd.read_csv(PUBLIC / "wujuh_counts.csv").dropna(subset=["root", "n_wujuh"])
    x = x[x.work.str.contains("jawzi")].groupby("root").n_wujuh.mean()
    j = r.root.map(x)
    q = j.notna()
    res["control_jawzi_above_median"] = diff_test(S[ur].mean(axis=1)[q], (j > j.median())[q], r.stratum[q])
    pos = next((c for c in w if "part_of_speech" in c or c == "pos"), None)
    if pos:
        names = set(w[w[pos].astype(str).str.contains("PN|proper", case=False)].root.dropna())
        q = ~r.root.isin(names)
        res["control_no_proper_names"] = diff_test(S[ur].mean(axis=1)[q], many[q], r.stratum[q])
    out = RESULTS / "S5"; out.mkdir(parents=True, exist_ok=True)
    save_json(res, out / "results.json")
    r[["root", "root_ar", "quran_tokens", "asl_ibn_faris", "stratum"]].assign(
        kept_urdu=K[ur].mean(axis=1).round(4), false_urdu=F[ur].mean(axis=1).round(4),
        score_urdu=S[ur].mean(axis=1).round(4), score_persian=S[fa].mean(axis=1).round(4)).to_csv(out / "roots.csv", index=False)
    (PRIVATE / "review").mkdir(exist_ok=True)
    pd.DataFrame(sample, columns=["translation", "verse", "arabic_root", "urdu_words", "text"]).sample(
        100, random_state=SEED).assign(is_same_root="", notes="").to_csv(PRIVATE / "review/S5_urdu_matches.csv", index=False)
    return res


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=1, ensure_ascii=False))
