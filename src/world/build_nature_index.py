"""Nature & Science Passage Index.

Applies the curated lexicon ``data/reference/nature_science_lexicon_v1.csv``
to every QAC-annotated master word. A word matches a concept when its QAC
root and lemma are listed for the concept, its POS is compatible, and (if the
entry has one) its own word-by-word English gloss matches ``gloss_regex``.
Gloss checks resolve lexically ambiguous lemmas per token (e.g. Eayon =
eye vs spring), never per verse by hand.

The lexicon is a reference artefact curated by Claude (2026-11-26) from
WordNet-generated candidates and QAC lemma listings; it is pending expert
review. Every unmatched entry is reported so curation errors surface.

Outputs (data/processed/world/)
  * nature_word_matches.csv     one row per (word, concept)
  * ayah_nature_concepts.csv    long: (surah, ayah, concept_id, n)
  * ayah_nature_domains.csv     6236 rows, counts per domain and subdomain
  * nature_lexicon_coverage.csv one row per lexicon entry with match count
  * nature_passages.csv         maximal runs of consecutive ayahs (gap<=1)
                                sharing a domain, per domain
"""
from __future__ import annotations

import re

import pandas as pd

from src.atlas.common import ATLAS, ROOT, write_manifest

WORLD = ROOT / "data/processed/world"
LEX = ROOT / "data/reference/nature_science_lexicon_v1.csv"
WORDS = WORLD / "word_semantic_domains.csv"
BUILDER = "src/world/build_nature_index.py"


def main():
    lex = pd.read_csv(LEX, dtype=str).fillna("")
    w = pd.read_csv(WORDS, usecols=["surah", "ayah", "word_position_in_ayah", "lemma", "root",
                                    "part_of_speech", "gloss_en"]).fillna({"gloss_en": ""})
    w = w.dropna(subset=["lemma"])
    w["pos_set"] = w.part_of_speech.astype(str).str.split("|")
    matches, cov = [], []
    for e in lex.itertuples(index=False):
        roots, lemmas = set(e.root.split("|")), set(e.lemma.split("|"))
        # an empty root field matches lemmas that QAC leaves without a root
        rmask = w.root.isna() if e.root == "" else w.root.isin(roots)
        m = w[rmask & w.lemma.isin(lemmas)]
        if e.pos != "any" and len(m):
            m = m[[e.pos in p for p in m.pos_set]]
        if e.gloss_regex and len(m):
            rx = re.compile(e.gloss_regex, re.I)
            m = m[[bool(rx.search(g)) for g in m.gloss_en]]
        cov.append({"concept_id": e.concept_id, "domain": e.domain, "lemma": e.lemma,
                    "matched_words": len(m), "matched_ayahs": m[["surah", "ayah"]].drop_duplicates().shape[0]})
        if len(m):
            matches.append(m.assign(concept_id=e.concept_id, domain=e.domain, subdomain=e.subdomain,
                                    concept_en=e.concept_en))
    mt = pd.concat(matches).drop(columns="pos_set")
    cov = pd.DataFrame(cov)
    base = pd.read_csv(ATLAS / "ayah_structure.csv", usecols=["surah", "ayah"])

    long = mt.groupby(["surah", "ayah", "domain", "concept_id"]).size().rename("n").reset_index()
    dom = mt.pivot_table(index=["surah", "ayah"], columns="domain", values="lemma", aggfunc="size", fill_value=0)
    dom.columns = [f"nat_{c}" for c in dom.columns]
    sub = mt.pivot_table(index=["surah", "ayah"], columns="subdomain", values="lemma", aggfunc="size", fill_value=0)
    sub.columns = [f"natsub_{c}" for c in sub.columns]
    ay = base.set_index(["surah", "ayah"]).join(dom).join(sub).fillna(0).astype(int)
    natural = [c for c in dom.columns if c != "nat_mathematics_number"]
    ay["nat_concepts_distinct"] = long.groupby(["surah", "ayah"]).concept_id.nunique().reindex(ay.index).fillna(0).astype(int)
    ay["nat_domains_distinct"] = (ay[natural] > 0).sum(axis=1)
    ay = ay.reset_index()

    # passages: runs of ayahs (allowing a 1-ayah gap) mentioning a domain
    pas = []
    for d in [c for c in dom.columns]:
        hit = ay[ay[d] > 0][["surah", "ayah"]]
        for s, g in hit.groupby("surah"):
            ays = g.ayah.tolist()
            start = prev = ays[0]
            for a in ays[1:] + [None]:
                if a is not None and a - prev <= 2:
                    prev = a
                    continue
                seg = long[(long.surah == s) & long.ayah.between(start, prev) & (long.domain == d[4:])]
                pas.append({"domain": d[4:], "surah": s, "ayah_start": start, "ayah_end": prev,
                            "n_ayahs_span": prev - start + 1,
                            "n_ayahs_with_domain": int(((g.ayah >= start) & (g.ayah <= prev)).sum()),
                            "concepts": " ".join(sorted(seg.concept_id.unique()))})
                if a is not None:
                    start = prev = a
    pas = pd.DataFrame(pas)

    outs = {"nature_word_matches.csv": mt, "ayah_nature_concepts.csv": long,
            "ayah_nature_domains.csv": ay, "nature_lexicon_coverage.csv": cov, "nature_passages.csv": pas}
    for name, df in outs.items():
        df.to_csv(WORLD / name, index=False)
    pol = "Lexicon-based tagging (curated v1, pending expert review). Tags are lexical references, not interpretations."
    inp = [LEX, WORDS]
    write_manifest(WORLD / "nature_word_matches.csv", mt, BUILDER, inp, ["surah", "ayah", "word_position_in_ayah", "concept_id"], {
        "surah": "Surah.", "ayah": "Ayah.", "word_position_in_ayah": "Master word position.",
        "lemma": "QAC lemma.", "root": "QAC root.", "part_of_speech": "QAC POS.",
        "gloss_en": "Word-by-word English gloss of this token.", "concept_id": "Lexicon concept.",
        "domain": "Lexicon domain.", "subdomain": "Lexicon subdomain.", "concept_en": "English concept label."}, pol)
    write_manifest(WORLD / "ayah_nature_concepts.csv", long, BUILDER, inp, ["surah", "ayah", "concept_id"], {
        "surah": "Surah.", "ayah": "Ayah.", "domain": "Domain.", "concept_id": "Concept.", "n": "Matched words."}, pol)
    adesc = {"surah": "Surah.", "ayah": "Ayah.",
             "nat_concepts_distinct": "Distinct lexicon concepts in the ayah.",
             "nat_domains_distinct": "Distinct natural-world domains (mathematics excluded)."}
    adesc.update({c: f"Words tagged with domain {c[4:]}." for c in dom.columns})
    adesc.update({c: f"Words tagged with subdomain {c[7:]}." for c in sub.columns})
    write_manifest(WORLD / "ayah_nature_domains.csv", ay, BUILDER, inp, ["surah", "ayah"], adesc, pol)
    write_manifest(WORLD / "nature_lexicon_coverage.csv", cov, BUILDER, inp, ["concept_id"], {
        "concept_id": "Concept.", "domain": "Domain.", "lemma": "Lexicon lemma pattern.",
        "matched_words": "Words matched.", "matched_ayahs": "Ayahs matched."}, pol)
    write_manifest(WORLD / "nature_passages.csv", pas, BUILDER, inp, ["domain", "surah", "ayah_start"], {
        "domain": "Domain.", "surah": "Surah.", "ayah_start": "First ayah of the run.",
        "ayah_end": "Last ayah of the run.", "n_ayahs_span": "Ayahs spanned.",
        "n_ayahs_with_domain": "Ayahs in the span with the domain.", "concepts": "Concepts in the span."}, pol)

    print(f"matched words={len(mt):,}  ayahs with any natural concept={int((ay.nat_domains_distinct > 0).sum())}")
    print(ay[[c for c in ay.columns if c.startswith('nat_') and c not in ('nat_concepts_distinct', 'nat_domains_distinct')]]
          .astype(bool).sum().sort_values(ascending=False).rename("ayahs").to_string())
    zero = cov[cov.matched_words == 0]
    print(f"\nUNMATCHED lexicon entries ({len(zero)}):\n{zero.to_string(index=False)}")
    print(f"\npassages: {len(pas)}")


if __name__ == "__main__":
    main()
