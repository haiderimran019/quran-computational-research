"""Three new ayah-level angle families.

1. Rhyme / fasila  (source: master Tanzil Uthmani text)
   The ayah-final word determines the verse-end sound. We record the final
   letter, the final two skeleton letters, and run structure within the surah.
   Pure description: no phonological theory is imposed beyond skeleton_v1.

2. Qira'at variance  (source: Corpus Coranicum / ad-Dani at-Taisir CSV)
   For each ayah: how many words carry a canonical variant reading among the
   seven readers and fourteen transmitters, and per-reader difference counts.
   Variants are counted, not interpreted.

3. Lexical-semantic vectors  (source: QAC lemmas on strictly aligned words)
   Ayah x lemma TF-IDF reduced by truncated SVD (LSA, 32 dims). This is an
   unsupervised representation. Any supervised use must refit inside CV folds
   (see results/exploratory scripts) to avoid transductive leakage.

Outputs (data/processed/atlas/): ayah_rhyme_features.csv,
ayah_qiraat_features.csv, ayah_lemma_lsa.csv, surah_lemma_tfidf_similarity.csv
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .common import ATLAS, GITHUB, PROCESSED, letters_v1, skeleton_v1, word_tokens_v1, write_manifest
from .editions import load_tanzil_uthmani

BUILDER = "src/atlas/build_angles.py"
TAISIR = GITHUB / "corpus_coranicum_variants_dataset/data/taisir_variants.csv"
MORPH = PROCESSED / "morphology_word_dataset.csv"
READERS = ["1 Nāfiʿ", "2 Ibn Kaṯīr", "3 Abū ʿAmr", "4 Ibn ʿĀmir", "5 ʿĀṣim", "6 Ḥamza", "7 al-Kisāʾī"]
LONG_VOWEL_TAIL = set("اوي")


def rhyme():
    from .common import RAW
    df = load_tanzil_uthmani()
    rows = []
    for r in df.itertuples():
        toks = word_tokens_v1(r.text)
        last = toks[-1]
        lt, sk = letters_v1(last), skeleton_v1(last)
        core = sk.rstrip("ا") or sk  # drop pausal/accusative alif for the rhyme consonant
        rows.append({
            "surah": r.surah, "ayah": r.ayah,
            "final_word_skeleton": sk,
            "final_letter": lt[-1],
            "final_skeleton_letter": sk[-1],
            "final_two_skeleton": sk[-2:],
            "rhyme_consonant": core[-1],
            "rhyme_pre_vowel": core[-2] if len(core) > 1 and core[-2] in LONG_VOWEL_TAIL else "",
        })
    d = pd.DataFrame(rows)
    d["rhyme_class"] = d.rhyme_pre_vowel + d.rhyme_consonant
    g = d.groupby("surah")
    d["rhyme_change_from_previous"] = (d.rhyme_class != g.rhyme_class.shift()) & d.ayah.gt(1)
    run_id = d.rhyme_change_from_previous.astype(int).groupby(d.surah).cumsum()
    d["rhyme_run_length"] = d.groupby([d.surah, run_id]).ayah.transform("size")
    d["rhyme_run_position"] = d.groupby([d.surah, run_id]).cumcount() + 1
    share = d.groupby("surah").rhyme_class.agg(lambda x: x.value_counts(normalize=True).iloc[0])
    d["surah_dominant_rhyme_share"] = d.surah.map(share)
    d["surah_rhyme_class_count"] = d.surah.map(g.rhyme_class.nunique())
    out = ATLAS / "ayah_rhyme_features.csv"
    d.to_csv(out, index=False)
    write_manifest(out, d, BUILDER, [RAW / "quran-uthmani.txt"], ["surah", "ayah"], {
        "surah": "Surah.", "ayah": "Ayah.",
        "final_word_skeleton": "skeleton_v1 of the ayah-final word.",
        "final_letter": "Last letters_v1 letter of the final word.",
        "final_skeleton_letter": "Last skeleton_v1 letter.",
        "final_two_skeleton": "Last two skeleton_v1 letters.",
        "rhyme_consonant": "Last skeleton letter after stripping trailing alif.",
        "rhyme_pre_vowel": "Long-vowel letter (ا/و/ي) immediately before the rhyme consonant, else empty.",
        "rhyme_class": "rhyme_pre_vowel + rhyme_consonant (e.g. ين, ون, يم, ر).",
        "rhyme_change_from_previous": "rhyme_class differs from the previous ayah in the same surah.",
        "rhyme_run_length": "Length of the maximal same-rhyme run containing the ayah.",
        "rhyme_run_position": "1-based position within that run.",
        "surah_dominant_rhyme_share": "Share of the surah's ayahs with its most common rhyme_class.",
        "surah_rhyme_class_count": "Distinct rhyme classes in the surah.",
    }, "Derived from the unmodified master text; Kufi ayah boundaries. Re-run under other counting systems before claiming boundary-dependent results.")
    return d


def qiraat():
    t = pd.read_csv(TAISIR, dtype=str).fillna("")
    t[["surah", "verse", "word"]] = t[["surah", "verse", "word"]].astype(int)
    var_cols = [c for c in t.columns if c[:1].isdigit()]
    t["n_cells"] = (t[var_cols] != "").sum(axis=1)
    t["has_variant"] = t.n_cells > 0
    for i, rd in enumerate(READERS, 1):
        cols = [c for c in var_cols if c.startswith(f"{i} ")]
        t[f"r{i}"] = (t[cols] != "").any(axis=1)
    agg = t.groupby(["surah", "verse"]).agg(
        cairo_word_count=("word", "size"),
        qiraat_variant_word_count=("has_variant", "sum"),
        qiraat_variant_cell_count=("n_cells", "sum"),
        **{f"qiraat_words_differing_{i}": (f"r{i}", "sum") for i in range(1, 8)},
    ).reset_index().rename(columns={"verse": "ayah"})
    agg["qiraat_variant_word_share"] = agg.qiraat_variant_word_count / agg.cairo_word_count
    agg["qiraat_readers_differing"] = (agg[[f"qiraat_words_differing_{i}" for i in range(1, 8)]] > 0).sum(axis=1)
    out = ATLAS / "ayah_qiraat_features.csv"
    agg.to_csv(out, index=False)
    desc = {"surah": "Surah.", "ayah": "Kufi ayah.",
            "cairo_word_count": "Cairo words listed for the ayah in the Taisir table.",
            "qiraat_variant_word_count": "Words where any reader/transmitter differs from Hafs.",
            "qiraat_variant_cell_count": "Non-empty reader/transmitter variant cells.",
            "qiraat_variant_word_share": "variant words / Cairo words.",
            "qiraat_readers_differing": "Readers (of 7, incl. Asim via Shu'ba) with >=1 differing word."}
    for i, rd in enumerate(READERS, 1):
        desc[f"qiraat_words_differing_{i}"] = f"Words where {rd} (either transmitter) differs from Hafs."
    write_manifest(out, agg, BUILDER, [TAISIR], ["surah", "ayah"], desc,
                   "Empty source cell = reading identical to Hafs (source documentation). Counts only.")
    return agg


def lexical():
    m = pd.read_csv(MORPH, usecols=["surah", "ayah", "lemma", "has_morphology_annotation"])
    m = m[m.has_morphology_annotation.astype(bool) & m.lemma.notna()]
    docs = m.groupby(["surah", "ayah"]).lemma.apply(lambda x: " ".join(str(l).replace(" ", "_") for l in x))
    base = pd.read_csv(ATLAS / "ayah_structure.csv", usecols=["surah", "ayah"])
    docs = base.set_index(["surah", "ayah"]).join(docs).lemma.fillna("")
    vec = TfidfVectorizer(token_pattern=r"\S+", sublinear_tf=True, min_df=2)
    X = vec.fit_transform(docs.values)
    svd = TruncatedSVD(n_components=32, random_state=0)
    Z = svd.fit_transform(X)
    lsa = pd.DataFrame(Z, columns=[f"lsa_{i:02d}" for i in range(32)])
    lsa.insert(0, "surah", base.surah.values)
    lsa.insert(1, "ayah", base.ayah.values)
    lsa["lemma_token_count"] = [len(d.split()) for d in docs.values]
    out = ATLAS / "ayah_lemma_lsa.csv"
    lsa.to_csv(out, index=False)
    desc = {"surah": "Surah.", "ayah": "Ayah.", "lemma_token_count": "Aligned lemma tokens used."}
    desc.update({f"lsa_{i:02d}": f"LSA component {i} (TF-IDF over QAC lemmas, min_df=2, sublinear tf; SVD seed 0)." for i in range(32)})
    write_manifest(out, lsa, BUILDER, [MORPH], ["surah", "ayah"], desc,
                   "Unsupervised; fitted on the full corpus. Refit within CV folds for supervised work.",
                   extra={"svd_explained_variance_ratio_sum": float(svd.explained_variance_ratio_.sum()),
                          "vocabulary_size": int(len(vec.vocabulary_))})
    # surah-level similarity
    sdocs = docs.groupby(level=0).apply(" ".join)
    S = TfidfVectorizer(token_pattern=r"\S+", sublinear_tf=True).fit_transform(sdocs.values)
    sim = cosine_similarity(S)
    i, j = np.triu_indices(114, 1)
    sp = pd.DataFrame({"surah_a": sdocs.index[i], "surah_b": sdocs.index[j], "cosine_tfidf_lemma": sim[i, j]})
    out2 = ATLAS / "surah_lemma_tfidf_similarity.csv"
    sp.to_csv(out2, index=False)
    write_manifest(out2, sp, BUILDER, [MORPH], ["surah_a", "surah_b"], {
        "surah_a": "Surah (lower number).", "surah_b": "Surah (higher number).",
        "cosine_tfidf_lemma": "Cosine similarity of surah lemma TF-IDF vectors (sublinear tf)."},
        "Descriptive similarity; correlated with surah length.")
    return lsa


if __name__ == "__main__":
    print("rhyme", rhyme().rhyme_class.value_counts().head(8).to_dict())
    q = qiraat()
    print("qiraat ayahs with variants", int((q.qiraat_variant_word_count > 0).sum()), "variant words", int(q.qiraat_variant_word_count.sum()))
    print("lsa", lexical().shape)
