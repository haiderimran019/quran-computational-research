"""S3, POST HOC checks (written after the result was seen): is 'equivalent' only an effect of noise?

 1. core      only Ibn Faris' first 12 words on a root (his definition), and the 150 commonest words skipped
 2. true roots the Qur'an matched with its scholarly root annotation instead of our root finder
 3. planted   if 5 % or 10 % of Qur'an units really held a true fact on top, would the test notice?
Run:  .venv-embed/bin/python -m src.kg.studies.s3_posthoc
"""
from collections import Counter

import numpy as np
import pandas as pd

from ..common import RESULTS, ROOT, SEED, norm, root_ar, root_key, save_json
from . import root_finder as rf
from . import s3_flexible_matching as s3


def unit_hits(rooted: list[list], table: dict) -> np.ndarray:
    old = s3.roots_of
    s3.roots_of = lambda x: x                    # words are already roots here
    try:
        return s3.hits(rooted, table)
    finally:
        s3.roots_of = old


def main() -> None:
    rng = np.random.default_rng(SEED); T, W, sets = s3.pair_weights(rng)
    q, p, book = s3.quran(), s3.poetry(), rf.dictionary(); out = {}
    flex = s3.match_table(True, book)

    common = {w for w, _ in Counter([norm(w) for x in q for w in x]).most_common(150)} | \
             {w for w, _ in Counter([norm(w) for x in p for w in x]).most_common(150)}
    core = s3.match_table(True, {k: " ".join(t.split()[:12]) for k, t in book.items()})
    rooted = lambda x: [[r if norm(w) not in common or r == "موه" else None for w, r in zip(t, s3.roots_of(t))] for t in x]
    Hq, Hp = unit_hits(rooted(q), core), unit_hits(rooted(p), core)
    out["core"] = s3.compare(Hq, Hp, T, W, rng) | {"quran": s3.share_any(Hq, sets, T), "poetry": s3.share_any(Hp, sets, T)}

    w = pd.read_csv(ROOT / "data/processed/unified_morphology_word_dataset.csv", dtype=str, keep_default_na=False, usecols=["surah", "root"])
    w["surah"] = w.surah.astype(int)
    gold = [[root_key(root_ar(r)) if r else None for r in g] for _, g in w.groupby("surah").root]
    for name, t in (("flexible", flex), ("core", core)):
        H = unit_hits(gold, t)
        out[f"quran_true_roots_{name}"] = {"S": round(s3.score(H.mean(0), T, W), 3)} | s3.share_any(H, sets, T)

    H, P = s3.hits(q, flex), s3.hits(p, flex); true = np.argwhere(T > 0)
    for share in (.05, .10):
        X = H.copy()
        for u in np.flatnonzero(rng.random(len(X)) < share):
            a, b = true[rng.integers(len(true))]; X[u, a, b] = True
        out[f"planted_{int(100 * share)}pct"] = s3.compare(X, P, T, W, rng)
    save_json(out, RESULTS / "S3" / "posthoc.json")
    for k, v in out.items():
        print(k, v)


if __name__ == "__main__":
    main()
