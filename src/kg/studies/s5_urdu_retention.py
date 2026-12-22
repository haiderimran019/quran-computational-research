"""S5: do Urdu translators keep the Arabic word when its meaning is disputed?  Plan: prereg/S5_urdu_retention.md

Run:  .venv-embed/bin/python -m src.kg.studies.s5_urdu_retention sample   # 50 detected cases to read by hand
      .venv-embed/bin/python -m src.kg.studies.s5_urdu_retention          # the study
"""
from __future__ import annotations

import re
import sys
import unicodedata

import numpy as np
import pandas as pd
from scipy.stats import rankdata

from ..common import PRIVATE, PUBLIC, RESULTS, ROOT, SEED, _LETTERS, _MARKS, root_ar, save_json

EXTRA = "[اويتمنسه]"                 # letters Arabic adds around a root
N = 10_000


def urdu(text: str) -> str:
    """Like norm(), but keeps the Urdu letters (pe, che, gaf, te ...) so that words are not cut in two."""
    text = _MARKS.sub("", unicodedata.normalize("NFC", text)).translate(_LETTERS).replace("ہ", "ه").replace("ھ", "ه")
    return " ".join(re.sub("[^\u0621-\u063a\u0641-\u064a\u0671-\u06d3 ]+", " ", text).replace("ء", "").split())


def roots() -> pd.DataFrame:
    """Roots that can be spotted safely: three different strong consonants, 5+ uses, with a sense count."""
    w = pd.read_csv(ROOT / "data/processed/unified_morphology_word_dataset.csv", dtype=str, keep_default_na=False,
                    usecols=["surah", "ayah", "root", "part_of_speech"])
    w = w[w.root != ""]
    r = w.groupby("root").agg(uses=("root", "size"), noun=("part_of_speech", lambda x: x.isin(["N", "ADJ", "PN"]).mean()))
    r["ar"] = [root_ar(x) for x in r.index]
    r = r[(r.uses >= 5) & r.ar.map(lambda x: len(x) == 3 and len(set(x)) == 3 and not set(x) & set("ويىاءأإآؤئٱ"))].copy()
    j = pd.read_csv(PUBLIC / "wujuh_counts.csv").dropna(subset=["root", "n_wujuh"])
    for name, key in (("jawzi", "ibn_jawzi"), ("askari", "askari")):
        r[name] = j[j.work.str.startswith(key)].groupby("root").n_wujuh.max()
    p = pd.read_csv(PUBLIC / "root_polysemy.csv").drop_duplicates("root").set_index("root")
    r["asl"] = p.asl_ibn_faris
    where = w.groupby("root").apply(lambda g: set(zip(g.surah.astype(int), g.ayah.astype(int))), include_groups=False)
    r["verses"] = where
    return r


def pattern(ar: str) -> re.Pattern:
    """A word with the three letters in order and at most 4 added letters."""
    a, b, c = ar
    return re.compile(rf"(?<!\S)(?=\S{{3,7}}(?!\S)){EXTRA}*{a}{EXTRA}*{b}{EXTRA}*{c}{EXTRA}*(?!\S)")


def translations(prefix: str) -> dict[str, pd.Series]:
    t = pd.read_parquet(PRIVATE / "translations.parquet")
    t = t[t.translation.str.startswith(prefix)]
    return {k: g.sort_values(["surah", "ayah"]).set_index(["surah", "ayah"]).text for k, g in t.groupby("translation")}


def excess(r: pd.DataFrame, texts: dict[str, pd.Series], rng) -> tuple[pd.DataFrame, pd.Series]:
    """For each root and translator: kept rate minus chance rate; and how common the root is elsewhere."""
    out, avail = {}, {}
    for name, s in texts.items():
        text = np.array([urdu(x) for x in s]); keys = list(s.index); size = np.array([len(x.split()) for x in text])
        col, av = [], []
        for ar, vs in zip(r.ar, r.verses):
            rx = pattern(ar)
            found = np.array([rx.search(x) is not None for x in text])
            has = np.array([k in vs for k in keys])
            other = np.flatnonzero(~has)
            order = other[np.argsort(size[other], kind="stable")]
            chance = []
            for i in np.flatnonzero(has):           # 20 random verses of about the same length
                at = np.searchsorted(size[order], size[i])
                near = order[max(0, at - 100):at + 100]
                chance.append(found[rng.choice(near, 20)].mean())
            col.append(found[has].mean() - np.mean(chance)); av.append(found[other].mean())
        out[name], avail[name] = col, av
    return pd.DataFrame(out, index=r.index), pd.DataFrame(avail, index=r.index).mean(axis=1)


def partial_rank(x, y, controls, rng, n: int = N) -> dict:
    C = np.column_stack([np.ones(len(x))] + [rankdata(c) for c in controls])
    res = lambda v: (lambda k: k - C @ np.linalg.lstsq(C, k, rcond=None)[0])(rankdata(v))
    a, b = res(x), res(y)
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    obs = float(a @ b)
    null = np.array([a @ rng.permutation(b) for _ in range(n)])
    boot = []
    for _ in range(2000):
        i = rng.integers(len(x), size=len(x))
        Cb = np.column_stack([np.ones(len(x))] + [rankdata(np.asarray(c)[i]) for c in controls])
        f = lambda v: (lambda k: k - Cb @ np.linalg.lstsq(Cb, k, rcond=None)[0])(rankdata(np.asarray(v)[i]))
        p, q = f(x), f(y); boot.append(p @ q / np.sqrt((p @ p) * (q @ q)))
    return {"rho": round(obs, 3), "ci95": [round(float(z), 3) for z in np.percentile(boot, [2.5, 97.5])],
            "p": round((1 + int((np.abs(null) >= abs(obs)).sum())) / (n + 1), 5), "roots": len(x)}


def sample() -> None:
    """50 detected cases to judge by eye: is the Urdu word really from this root?"""
    r, tx = roots(), translations("ur."); rng = np.random.default_rng(SEED)
    r = r[r.jawzi.notna()]
    rows = []
    while len(rows) < 50:
        root = rng.choice(r.index); name = rng.choice(list(tx)); v = sorted(r.verses[root])
        k = v[rng.integers(len(v))]; m = pattern(r.ar[root]).search(urdu(tx[name].loc[k]))
        if m:
            t = urdu(tx[name].loc[k]); rows.append((name, k, r.ar[root], m.group(0), t[max(0, m.start() - 25):m.end() + 25]))
    for x in rows:
        print(*x, sep=" | ")


def main() -> None:
    rng = np.random.default_rng(SEED); r = roots(); out = {}
    ur, av = excess(r, translations("ur."), rng)
    fa, av_fa = excess(r, translations("fa."), rng)
    hi, _ = excess(r, translations("hi."), rng)

    def run(y, avail, measure, mask=True):
        d = r[r[measure].notna() & mask]
        return partial_rank(d[measure].to_numpy(float), y[d.index].to_numpy(), [np.log(d.uses), d.noun, avail[d.index]], rng)
    y = ur.mean(axis=1)
    out["mean_excess_urdu"] = round(float(y[r.jawzi.notna()].mean()), 3)
    out["mean_excess_hindi_control"] = round(float(hi.mean(axis=1).mean()), 4)
    out["main"] = run(y, av, "jawzi")
    out["askari"] = run(y, av, "askari"); out["ibn_faris"] = run(y, av, "asl")
    out["mostly_nouns"] = run(y, av, "jawzi", r.noun >= .5)
    out["persian"] = run(fa.mean(axis=1), av_fa, "jawzi")
    for c in ur:
        out[c] = run(ur[c], av, "jawzi")
    save_json(out, RESULTS / "S5" / "result.json")
    r.drop(columns="verses").assign(excess=y.round(4), availability=av.round(4), excess_persian=fa.mean(axis=1).round(4)
                                    ).to_csv(RESULTS / "S5" / "roots.csv")
    for k, v in out.items():
        print(k, v)


if __name__ == "__main__":
    sample() if "sample" in sys.argv else main()
