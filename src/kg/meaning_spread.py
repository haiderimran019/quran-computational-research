"""Phase 2: how much do readers disagree about each verse? (a measurement of readers, not of the text)

Three spreads per verse, each 1 minus the average similarity of every pair of readers:
  spread_en      9 English translations      (multilingual sentence embeddings)
  spread_ur      8 Urdu translations         (same model)
  spread_tafsir  up to 15 tafsirs that comment on (almost) every verse separately: overlap of the
                 uncommon words they use, after removing the verse's own words

Short verses give noisier scores, so each also gets a *_adj column: the score minus what is usual for
verses of that length. Reliability is tested by splitting the readers in two halves.
"""
from __future__ import annotations

import itertools

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from .build_tafsir import verse_table
from .common import PRIVATE, PUBLIC, RESULTS, SEED, norm, save_json

MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
# works with about one entry per verse, different authors, three or more traditions
FINE = ["jalalayn", "alusi", "haqqi", "atfayyish", "samin", "tabarani", "tabari", "qasimi", "qushayri",
        "ibn_ashur", "razi", "zamakhshari", "tusi", "qurtubi", "janabidhi"]


def pair_spread(x: np.ndarray) -> np.ndarray:
    """x: verses x readers x dims (unit vectors) -> 1 - mean pairwise cosine per verse."""
    k = x.shape[1]
    s = x.sum(1)
    return 1 - ((s * s).sum(1) - k) / (k * (k - 1))


def length_adjust(y: pd.Series, n: pd.Series) -> pd.Series:
    """Subtract the median of verses of similar length (30 equal groups by word count)."""
    group = pd.qcut(n.rank(method="first"), 30, labels=False)
    return y - y.groupby(group).transform("median")


def translation_vectors(lang: str):
    from sentence_transformers import SentenceTransformer
    t = pd.read_parquet(PRIVATE / "translations.parquet")
    t = t[t.lang == lang].sort_values(["translation", "surah", "ayah"])
    cache = PRIVATE / f"emb_{lang}.npy"
    if not cache.exists():
        m = SentenceTransformer(MODEL)
        # brackets hold the translator's own additions: keep them, they are part of the reading
        np.save(cache, m.encode(t.text.tolist(), batch_size=256, normalize_embeddings=True))
    x = np.load(cache)
    names = list(t.translation.unique())
    return x.reshape(len(names), 6236, -1).transpose(1, 0, 2), names


def tafsir_spread(v: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    from sklearn.feature_extraction.text import TfidfVectorizer
    t = pd.read_parquet(PRIVATE / "tafsir.parquet")
    t = t[t.work.isin(FINE) & (t.ayah_from == t.ayah_to)]
    own = {(s, a): set(norm(x).split()) for s, a, x in zip(v.surah, v.ayah, v.text)}
    docs = [" ".join(w for w in norm(x).split()[:400] if w not in own[(s, a)])
            for s, a, x in zip(t.surah, t.ayah_from, t.text)]
    m = TfidfVectorizer(min_df=5, max_df=0.05, sublinear_tf=True, token_pattern=r"\S{3,}").fit_transform(docs)
    t = t.assign(row=np.arange(len(t)))
    res = {}
    rng = np.random.default_rng(SEED)
    for key, rows in t.groupby(["surah", "ayah_from"]).row:
        r = rows.to_numpy()
        if len(r) < 6:
            continue
        r = rng.permutation(r)
        sim = (m[r] @ m[r].T).toarray()
        f = lambda ix: 1 - sim[np.ix_(ix, ix)][np.triu_indices(len(ix), 1)].mean()
        h = len(r) // 2
        res[key] = (f(np.arange(len(r))), len(r), f(np.arange(h)), f(np.arange(h, len(r))))
    out = np.array([res.get(k, (np.nan,) * 4) for k in zip(v.surah, v.ayah)], float)
    return tuple(out.T)


def build() -> None:
    v = verse_table()
    v["n_words"] = v.text.map(lambda x: len(norm(x).split()))
    out, rel = v[["surah", "ayah", "n_words"]].copy(), {}
    for lang in ("en", "ur"):
        x, names = translation_vectors(lang)
        out[f"spread_{lang}"] = pair_spread(x)
        # every way of splitting the readers into two halves (first reader fixed, to avoid repeats)
        k, r_raw = len(names), []
        for half in itertools.combinations(range(1, k), k // 2 - 1):
            a = [0, *half]
            b = [i for i in range(k) if i not in a]
            p, q = (length_adjust(pd.Series(pair_spread(x[:, i])), v.n_words) for i in (a, b))
            r_raw.append(spearmanr(p, q)[0])
        rel[f"split_half_{lang}_adj"] = round(float(np.mean(r_raw)), 3)
    full, n, h1, h2 = tafsir_spread(v)
    out["spread_tafsir"], out["tafsir_readers"] = full, n
    ok = ~np.isnan(full)
    rel["split_half_tafsir_adj"] = round(float(spearmanr(
        length_adjust(pd.Series(h1[ok]), v.n_words[ok].reset_index(drop=True)),
        length_adjust(pd.Series(h2[ok]), v.n_words[ok].reset_index(drop=True)))[0]), 3)
    for c in ("en", "ur", "tafsir"):
        m = out[f"spread_{c}"].notna()
        out.loc[m, f"spread_{c}_adj"] = length_adjust(out.loc[m, f"spread_{c}"], out.loc[m, "n_words"])
    for a, b in itertools.combinations(("en", "ur", "tafsir"), 2):
        d = out[[f"spread_{a}_adj", f"spread_{b}_adj"]].dropna()
        rel[f"corr_{a}_{b}_adj"] = round(float(spearmanr(d.iloc[:, 0], d.iloc[:, 1])[0]), 3)
    rel["verses_with_tafsir_spread"] = int(ok.sum())
    out.round(5).to_csv(PUBLIC / "meaning_spread.csv", index=False)
    save_json(rel, RESULTS / "meaning_spread" / "reliability.json")
    print(rel)
    tr = pd.read_parquet(PRIVATE / "translations.parquet")
    s = tr[tr.translation == "en.sahih"].set_index(["surah", "ayah"]).text
    for name, d in (("MOST", out[out.n_words > 4].nlargest(8, "spread_en_adj")), ("LEAST", out[out.n_words > 4].nsmallest(5, "spread_en_adj"))):
        for r in d.itertuples():
            print(name, f"{r.surah}:{r.ayah}", round(r.spread_en, 2), s[(r.surah, r.ayah)][:90])


if __name__ == "__main__":
    build()
