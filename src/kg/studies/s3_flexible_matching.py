"""S3: does "scientific matching" work on pre-Islamic poetry too?  Plan: prereg/S3_flexible_matching.md

Run:  .venv-embed/bin/python -m src.kg.studies.s3_flexible_matching
"""
from __future__ import annotations

import re

import numpy as np

from ..common import RAW, RESULTS, ROOT, SEED, norm, root_key, save_json
from . import root_finder as rf

PLAN = (ROOT / "prereg/S3_flexible_matching.md").read_text(encoding="utf-8")   # lists are read from the frozen plan
WATER = re.compile("^(?:[وفبكل]|ال|وال|بال|فال|كال|لل)*ماء[اًٌٍ]*$")


def concepts() -> dict[str, tuple[set, set]]:
    out = {}
    for line in PLAN.split("```")[1].strip().splitlines():
        head, gloss = line.split("|")
        name, *roots = head.split()
        out[name] = ({root_key(r) for r in roots}, {norm(g) for g in gloss.split()})
    return out


def facts() -> list[tuple[str, str]]:
    block = PLAN.split("Facts:")[1].split("## Amendments")[0]
    return [tuple(x) for x in re.findall(r"([a-z]+)-([a-z]+)", block)]


def quran() -> list[list[str]]:
    """One list of words per surah."""
    import pandas as pd
    m = pd.read_csv(ROOT / "data/processed/master_ayah_dataset.csv", usecols=["surah", "ayah"])
    lines = [x.strip() for x in open(ROOT / "data/raw/quran-simple-clean.txt", encoding="utf-8") if x.strip()
             and not x.startswith("#")][:6236]
    text = [x.split("|")[-1] for x in lines]
    assert len(text) == len(m) == 6236
    # pause marks stand alone between spaces here; they are not words
    return [[w for w in " ".join(g).split() if re.search("[\u0621-\u064a]", w)] for _, g in m.assign(t=text).groupby("surah").t]


def poetry() -> list[list[str]]:
    """One list of words per poem (15 pre-Islamic diwans)."""
    out = []
    for p in sorted((RAW / "openiti").glob("*.Diwan.*")):
        t = p.read_text(encoding="utf-8").split("#META#Header#End#", 1)[-1]
        t = re.sub(r"PageV\d+P\d+|ms\d+", " ", re.sub(r"\n~~", " ", t))
        for poem in re.split(r"البحر\s*:[^%\n]*", t):     # heading "metre: ..." (the same word also means "sea")
            verses = " ".join(x for x in poem.split("\n") if "%" in x)
            words = re.findall("[\u0621-\u0652]+", verses)
            if words:
                out.append(words)
    return out


def roots_of(words: list[str]) -> list[str | None]:
    out = []
    for w in words:
        plain = re.sub("[\u064b-\u0652]", "", w)
        n = norm(w)
        out.append("موه" if WATER.match(plain) else rf.find_root(n) if len(n) > 2 else None)
    return out


def match_table(flexible: bool, book: dict[str, str]) -> dict[str, np.ndarray]:
    """root -> yes/no for every concept."""
    c = concepts()
    table = {}
    for r in set(book) | {"موه"}:
        words = set(book.get(r, "").split())
        words |= {w[1:] for w in words if w[0] in "وفبك"}
        table[r] = np.array([r in roots or (flexible and bool(words & gloss)) for roots, gloss in c.values()])
    return table


def hits(texts: list[list[str]], table: dict, size: int = 10):
    """For each unit of `size` words: does it hold concept i and concept j in two different words?"""
    k = len(concepts()); none = np.zeros(k, bool)
    H = []
    for words in texts:
        M = np.array([table.get(r, none) for r in roots_of(words)])
        for i in range(0, len(M) - size + 1, size):
            u = M[i:i + size].astype(int)
            n = u.sum(0)
            either = n[:, None] + n[None, :] - u.T @ u          # words matching i or j
            H.append((n[:, None] > 0) & (n[None, :] > 0) & (either >= 2))
    return np.array(H)


def pair_weights(rng, n: int = 1000):
    names = list(concepts()); ix = {x: i for i, x in enumerate(names)}
    true = [(ix[a], ix[b]) for a, b in facts()]
    bad = set(true) | {(b, a) for a, b in true}
    T = np.zeros((len(names),) * 2); W = T.copy(); sets = []
    for a, b in true:
        T[a, b] += 1
    left = [a for a, _ in true]
    while len(sets) < n:
        right = [b for _, b in true]
        rng.shuffle(right)
        for _ in range(500):                    # repair forbidden pairs by swapping
            wrong = [i for i, p in enumerate(zip(left, right)) if p in bad or p[0] == p[1]]
            if not wrong:
                break
            i, j = wrong[0], rng.integers(len(right))
            right[i], right[j] = right[j], right[i]
        else:
            continue
        pairs = list(zip(left, right)); sets.append(pairs)
        for a, b in pairs:
            W[a, b] += 1 / n
    return T / T.sum(), W / W.sum(), sets


def score(mean_hits, T, W) -> float:
    return float(np.log((mean_hits * T).sum() / (mean_hits * W).sum()))


def compare(Hq, Hp, T, W, rng, n: int = 4000) -> dict:
    def blocks(H):
        f = H.reshape(len(H), -1)
        t, w = f @ T.ravel(), f @ W.ravel()
        b = np.arange(len(H)) // 20
        return np.bincount(b, t), np.bincount(b, w), np.bincount(b)
    q, p = blocks(Hq), blocks(Hp)
    d = np.log(q[0].sum() / q[1].sum()) - np.log(p[0].sum() / p[1].sum())
    boot = np.empty(n)
    for i in range(n):
        iq, ip = rng.integers(len(q[0]), size=len(q[0])), rng.integers(len(p[0]), size=len(p[0]))
        boot[i] = np.log(q[0][iq].sum() / q[1][iq].sum()) - np.log(p[0][ip].sum() / p[1][ip].sum())
    m = np.log(1.25)
    ci90, ci95 = np.percentile(boot, [5, 95]), np.percentile(boot, [2.5, 97.5])
    verdict = ("equivalent" if -m < ci90[0] and ci90[1] < m else
               "different" if ci95[0] > 0 or ci95[1] < 0 else "inconclusive")
    p_eq = max((boot >= m).mean(), (boot <= -m).mean())
    return {"D": round(float(d), 3), "ratio": round(float(np.exp(d)), 3), "ci90": [round(float(x), 3) for x in ci90],
            "ci95": [round(float(x), 3) for x in ci95], "p_equivalence": round(float(max(p_eq, 1 / n)), 4), "verdict": verdict}


def share_any(H, sets, T) -> dict:
    """Share of units that 'contain' at least one true fact / one fact of a scrambled list of the same length."""
    f = H.reshape(len(H), -1); k = H.shape[1]
    true = f[:, np.flatnonzero(T.ravel())].any(1).mean()
    scr = np.mean([f[:, [a * k + b for a, b in s]].any(1).mean() for s in sets[:200]])
    return {"true_facts": round(float(true), 4), "scrambled_facts": round(float(scr), 4)}


def ayn() -> dict[str, str]:
    """al-Khalil's dictionary, cut at lines that hold nothing but a root."""
    t = next((RAW / "openiti").glob("*Cayn*")).read_text(encoding="utf-8").split("#META#Header#End#", 1)[-1]
    t = re.sub(r"PageV\d+P\d+|ms\d+", " ", re.sub(r"\n~~", " ", t))
    parts = re.split(r"(?m)^#\s*([\u0621-\u064a]{2,4})\s*$", t)
    out = {}
    for r, b in zip(parts[1::2], parts[2::2]):
        out[root_key(r)] = (out.get(root_key(r), "") + " " + norm(b)).strip()
    return out


def main() -> None:
    rng = np.random.default_rng(SEED)
    T, W, sets = pair_weights(rng)
    q, p = quran(), poetry()
    book = rf.dictionary()
    out = {"words": {"quran": sum(map(len, q)), "poetry": sum(map(len, p))}, "poems": len(p)}
    found = {n: np.mean([r is not None for w in x for r in roots_of(w)]) for n, x in (("quran", q), ("poetry", p))}
    out["share_of_words_given_a_root"] = {k: round(float(v), 3) for k, v in found.items()}
    flex, strict = match_table(True, book), match_table(False, book)
    H = {(n, m): hits(x, t) for n, x in (("quran", q), ("poetry", p)) for m, t in (("flexible", flex), ("strict", strict))}
    out["units"] = {n: len(H[n, "flexible"]) for n in ("quran", "poetry")}
    out["main"] = compare(H["quran", "flexible"], H["poetry", "flexible"], T, W, rng)
    for (n, m), h in H.items():
        mean = h.mean(0)
        out[f"{n}_{m}"] = {"true_rate": round(float((mean * T).sum()), 5), "scrambled_rate": round(float((mean * W).sum()), 5),
                           "S": round(score(mean, T, W), 3), "units_with_any": share_any(h, sets, T)}
    out["strict_matching"] = compare(H["quran", "strict"], H["poetry", "strict"], T, W, rng)
    for size in (7, 15):
        out[f"units_of_{size}"] = compare(hits(q, flex, size), hits(p, flex, size), T, W, rng)
    a = ayn(); out["ayn_articles"] = len(a)
    ta = match_table(True, {k: a.get(k, "") for k in book})
    out["al_khalil"] = compare(hits(q, ta), hits(p, ta), T, W, rng)
    save_json(out, RESULTS / "S3" / "result.json")
    for k, v in out.items():
        print(k, v)


if __name__ == "__main__":
    main()
