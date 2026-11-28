"""Multi-edition text concordance against the project master text.

Research question
-----------------
Do independent Quran editions agree with the master text (Tanzil Uthmani)
on (a) the orthographic word-token sequence and (b) ayah boundaries, and
where they disagree, what kind of difference is it?

Method
------
1. Every edition is tokenized with ``word_tokens_v1`` and mapped to
   ``skeleton_v1`` tokens. Raw text is never modified.
2. The surah-initial basmala (4 tokens) is detected per edition and removed
   from the comparison stream of ayah 1 for surahs other than 1 and 9; its
   presence is reported separately (it is a print convention, not a
   difference in the surah text).
3. Per surah, the edition token stream is aligned to the master stream with
   ``difflib.SequenceMatcher(autojunk=False)``. Verse numbers are NOT used for
   the alignment, so editions with different numbering are handled.
4. Each non-equal opcode is classified:
     * ``orthographic_1to1``   same token count, different skeleton spelling
     * ``spacing_split_merge`` different token count, identical concatenation
     * ``insertion`` / ``deletion``
     * ``unresolved``          different counts and different letters
5. Ayah boundaries are compared by token offset within the aligned stream.

Outputs (data/processed/atlas/)
-------------------------------
* ``ayah_text_editions.csv``           long table, one row per (edition, ayah)
* ``edition_token_discrepancies.csv``  one row per non-equal opcode
* ``ayah_edition_concordance.csv``     one row per master ayah
* ``edition_concordance_summary.csv``  one row per edition
"""
from __future__ import annotations

import difflib
from collections import defaultdict

import numpy as np
import pandas as pd

from .common import (ATLAS, ROOT, leading_basmala, letters_v1, skeleton_v1,
                     word_tokens_v1, write_manifest)
from .editions import EDITIONS, load_all

MASTER = "tanzil_uthmani"
BUILDER = "src/atlas/build_edition_concordance.py"


def tokenize_edition(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for r in df.itertuples(index=False):
        toks = word_tokens_v1(r.text)
        skel = [skeleton_v1(t) for t in toks]
        has_b = leading_basmala(skel)
        strip = has_b and r.ayah == 1 and r.surah not in (1, 9)
        body = skel[4:] if strip else skel
        body_raw = toks[4:] if strip else toks
        rows.append({
            "edition": r.edition, "surah": r.surah, "ayah": r.ayah,
            "text": r.text,
            "raw_whitespace_token_count": len(r.text.split()),
            "word_token_count": len(toks),
            "leading_basmala_present": bool(strip),
            "word_token_count_ex_basmala": len(body),
            "letter_count_v1": len(letters_v1(" ".join(body_raw))),
            "skeleton_letter_count_v1": len("".join(body)),
            "skeleton_tokens": " ".join(body),
        })
    return pd.DataFrame(rows)


def classify(tag, a, b):
    if tag == "insert":
        return "insertion"
    if tag == "delete":
        return "deletion"
    if len(a) == len(b):
        return "orthographic_1to1"
    if "".join(a) == "".join(b):
        return "spacing_split_merge"
    # Uthmani omits many long-alif letters that imla'i spelling writes
    # (e.g. يٰٓأيها vs يا أيها). Equality after removing all alif letters is
    # classified separately so it is not confused with genuine differences.
    if "".join(a).replace("ا", "") == "".join(b).replace("ا", ""):
        return "split_merge_alif_spelling"
    return "unresolved"




def main():
    ATLAS.mkdir(parents=True, exist_ok=True)
    editions = load_all()
    long = pd.concat([tokenize_edition(df) for df in editions.values()],
                     ignore_index=True)

    disc_rows = []
    ayah_flags = defaultdict(dict)   # (s,a) -> {edition: n_nonequal_tokens}
    boundary_rows = []
    summary = []

    master = long[long.edition == MASTER]
    for ed in EDITIONS:
        e = long[long.edition == ed]
        tot = defaultdict(int)
        boundary_agree = boundary_total = 0
        for s in range(1, 115):
            ms = master[master.surah == s]
            es = e[e.surah == s]
            m_tok, m_ay, m_bounds = [], [], set()
            for r in ms.itertuples():
                t = r.skeleton_tokens.split()
                m_tok += t
                m_ay += [r.ayah] * len(t)
                m_bounds.add(len(m_tok))
            e_tok, e_bounds = [], set()
            for r in es.itertuples():
                e_tok += r.skeleton_tokens.split()
                e_bounds.add(len(e_tok))
            sm = difflib.SequenceMatcher(None, m_tok, e_tok, autojunk=False)
            # Map edition boundary offsets into master offsets via equal blocks.
            e2m = {}
            for tag, i1, i2, j1, j2 in sm.get_opcodes():
                if tag == "equal":
                    for k in range(j2 - j1 + 1):
                        e2m[j1 + k] = i1 + k
                else:
                    if tag == "replace" and (i2 - i1) == (j2 - j1):
                        # 1:1 spelling differences: interior offsets map
                        # one-to-one, so ayah ends inside the span are kept.
                        for k in range(j2 - j1 + 1):
                            e2m.setdefault(j1 + k, i1 + k)
                    e2m.setdefault(j1, i1)
                    e2m.setdefault(j2, i2)
                    if tag != "equal":
                        a, b = m_tok[i1:i2], e_tok[j1:j2]
                        cls = classify(tag, a, b)
                        tot[cls] += 1
                        ay = m_ay[i1] if i1 < len(m_ay) else m_ay[-1]
                        n_aff = max(i2 - i1, 1)
                        for k in range(i1, max(i2, i1 + 1)):
                            akey = (s, m_ay[min(k, len(m_ay) - 1)])
                            ayah_flags[akey][ed] = ayah_flags[akey].get(ed, 0) + 1
                        disc_rows.append({
                            "edition": ed, "surah": s, "master_ayah": ay,
                            "master_token_start": i1 + 1,
                            "class": cls,
                            "master_tokens": " ".join(a),
                            "edition_tokens": " ".join(b),
                            "master_token_span": i2 - i1,
                            "edition_token_span": j2 - j1,
                        })
            e_bounds_m = {e2m.get(b) for b in e_bounds} - {None}
            agree = m_bounds & e_bounds_m
            boundary_agree += len(agree)
            boundary_total += len(m_bounds)
            for b in sorted(m_bounds - e_bounds_m):
                boundary_rows.append({"edition": ed, "surah": s,
                                      "master_token_offset": b,
                                      "type": "master_boundary_absent_in_edition"})
            for b in sorted(e_bounds_m - m_bounds):
                boundary_rows.append({"edition": ed, "surah": s,
                                      "master_token_offset": b,
                                      "type": "edition_boundary_absent_in_master"})
            tot["master_tokens"] += len(m_tok)
            tot["edition_tokens"] += len(e_tok)
            tot["equal_tokens"] += sum(i2 - i1 for t_, i1, i2, _, _ in
                                       sm.get_opcodes() if t_ == "equal")
        loader, lineage, ortho, path, note = EDITIONS[ed]
        summary.append({
            "edition": ed, "lineage": lineage, "orthography": ortho,
            "source_path": path, "note": note,
            "ayah_rows": int((long.edition == ed).sum()),
            "word_tokens_ex_basmala": int(tot["edition_tokens"]),
            "master_word_tokens_ex_basmala": int(tot["master_tokens"]),
            "word_token_difference_vs_master": int(tot["edition_tokens"] - tot["master_tokens"]),
            "leading_basmala_ayahs": int(e.leading_basmala_present.sum()),
            "letters_v1_total_ex_basmala": int(e.letter_count_v1.sum()),
            "skeleton_letters_total_ex_basmala": int(e.skeleton_letter_count_v1.sum()),
            "skeleton_token_identity_rate": tot["equal_tokens"] / tot["master_tokens"],
            "ops_orthographic_1to1": tot["orthographic_1to1"],
            "ops_spacing_split_merge": tot["spacing_split_merge"],
            "ops_insertion": tot["insertion"],
            "ops_deletion": tot["deletion"],
            "ops_split_merge_alif_spelling": tot["split_merge_alif_spelling"],
            "ops_unresolved": tot["unresolved"],
            "ayah_boundaries_agreeing": boundary_agree,
            "ayah_boundaries_master": boundary_total,
            "identical_skeleton_ayahs_same_numbering": int(
                (e.set_index(["surah", "ayah"]).skeleton_tokens ==
                 master.set_index(["surah", "ayah"]).skeleton_tokens).sum()),
        })
        print(f"{ed:22s} identity={summary[-1]['skeleton_token_identity_rate']:.4f} "
              f"tokens={tot['edition_tokens']} diff={summary[-1]['word_token_difference_vs_master']:+d} "
              f"split/merge={tot['spacing_split_merge']} unresolved={tot['unresolved']} "
              f"bounds={boundary_agree}/{boundary_total}")

    # ----- per-ayah concordance table ----------------------------------
    piv = long.pivot_table(index=["surah", "ayah"], columns="edition",
                           values="word_token_count_ex_basmala").astype("Int64")
    piv.columns = [f"wc_{c}" for c in piv.columns]
    conc = piv.reset_index()
    wc_cols = [c for c in conc.columns if c.startswith("wc_")]
    vals = conc[wc_cols].to_numpy(dtype=float)
    mode = pd.DataFrame(vals).mode(axis=1)[0].to_numpy()
    conc["wc_modal"] = mode.astype(int)
    conc["wc_n_editions_equal_modal"] = (vals == mode[:, None]).sum(axis=1)
    conc["wc_range"] = vals.max(axis=1) - vals.min(axis=1)
    conc["master_wc_equals_modal"] = conc[f"wc_{MASTER}"].to_numpy() == mode
    for ed in EDITIONS:
        conc[f"diffops_{ed}"] = [ayah_flags.get((s, a), {}).get(ed, 0)
                                 for s, a in zip(conc.surah, conc.ayah)]
    # Non-Tanzil lineages only. quranenc_kfgqpc is Tanzil-derived (see editions.py).
    indep = ["cairo1924_cc", "kemenag", "digitalkhatt_indopak"]
    conc["n_independent_editions_token_identical"] = sum(
        (conc[f"diffops_{ed}"] == 0).astype(int) for ed in indep)

    out_long = ATLAS / "ayah_text_editions.csv"
    out_disc = ATLAS / "edition_token_discrepancies.csv"
    out_conc = ATLAS / "ayah_edition_concordance.csv"
    out_sum = ATLAS / "edition_concordance_summary.csv"
    out_bnd = ATLAS / "edition_ayah_boundary_differences.csv"
    long.to_csv(out_long, index=False)
    disc = pd.DataFrame(disc_rows)
    disc.to_csv(out_disc, index=False)
    conc.to_csv(out_conc, index=False)
    summ = pd.DataFrame(summary)
    summ.to_csv(out_sum, index=False)
    bnd = pd.DataFrame(boundary_rows, columns=["edition", "surah", "master_token_offset", "type"])
    bnd.to_csv(out_bnd, index=False)

    inputs = [ROOT / EDITIONS[e][3] for e in EDITIONS]
    policy = ("Raw edition texts are read-only. Comparison uses skeleton_v1 "
              "tokens with the surah-initial basmala removed from ayah 1 "
              "(surahs other than 1 and 9). Alignment is by token sequence "
              "within each surah, never by verse number.")
    write_manifest(out_long, long, BUILDER, inputs, ["edition", "surah", "ayah"], {
        "edition": "Edition identifier (see edition_concordance_summary.csv).",
        "surah": "Surah number in the edition's own numbering.",
        "ayah": "Ayah number in the edition's own numbering.",
        "text": "Unmodified source text of the ayah.",
        "raw_whitespace_token_count": "Whitespace-delimited tokens, any content.",
        "word_token_count": "word_tokens_v1 count including any leading basmala.",
        "leading_basmala_present": "Surah-initial basmala prefixed to ayah 1 (surahs != 1, 9) and removed from comparison.",
        "word_token_count_ex_basmala": "word_tokens_v1 count after removing a leading basmala.",
        "letter_count_v1": "letters_v1 characters, basmala excluded; orthography-dependent.",
        "skeleton_letter_count_v1": "skeleton_v1 characters, basmala excluded.",
        "skeleton_tokens": "Space-joined skeleton_v1 tokens used for alignment.",
    }, policy)
    write_manifest(out_disc, disc, BUILDER, inputs, ["edition", "surah", "master_token_start"], {
        "edition": "Edition compared with the master text.",
        "surah": "Surah number.",
        "master_ayah": "Master ayah containing the first affected master token.",
        "master_token_start": "1-based token offset in the master surah stream (basmala excluded).",
        "class": "orthographic_1to1 | spacing_split_merge | split_merge_alif_spelling | insertion | deletion | unresolved.",
        "master_tokens": "Master skeleton tokens in the opcode span.",
        "edition_tokens": "Edition skeleton tokens in the opcode span.",
        "master_token_span": "Number of master tokens in the span.",
        "edition_token_span": "Number of edition tokens in the span.",
    }, policy)
    desc = {"surah": "Master surah number.", "ayah": "Master ayah number.",
            "wc_modal": "Modal ex-basmala word-token count across editions (same verse number).",
            "wc_n_editions_equal_modal": "Editions whose count equals the modal value.",
            "wc_range": "Max minus min ex-basmala word count across editions.",
            "master_wc_equals_modal": "Master count equals the modal count.",
            "n_independent_editions_token_identical": "Of the 3 non-Tanzil lineages (Cairo 1924, Kemenag, DigitalKhatt), how many show no aligned skeleton difference in this ayah."}
    for c in wc_cols:
        desc[c] = f"Ex-basmala word tokens in {c[3:]} at the same verse number (numbering may differ)."
    for ed in EDITIONS:
        desc[f"diffops_{ed}"] = f"Aligned non-equal master tokens in this ayah vs {ed} (0 = identical skeleton tokens)."
    write_manifest(out_conc, conc, BUILDER, inputs, ["surah", "ayah"], desc, policy)
    write_manifest(out_sum, summ, BUILDER, inputs, ["edition"], {
        "edition": "Edition identifier.", "lineage": "Known upstream lineage.",
        "orthography": "Orthographic convention.", "source_path": "Raw file.",
        "note": "Loader note.", "ayah_rows": "Ayah rows in the edition.",
        "word_tokens_ex_basmala": "Total ex-basmala word tokens.",
        "master_word_tokens_ex_basmala": "Same total for the master text.",
        "word_token_difference_vs_master": "Edition minus master token total.",
        "leading_basmala_ayahs": "Ayahs with a stripped surah-initial basmala.",
        "letters_v1_total_ex_basmala": "Total letters_v1 characters (orthography-dependent).",
        "skeleton_letters_total_ex_basmala": "Total skeleton_v1 characters.",
        "skeleton_token_identity_rate": "Share of master tokens inside equal alignment blocks.",
        "ops_orthographic_1to1": "Count of 1:1 spelling-difference opcodes.",
        "ops_spacing_split_merge": "Count of word-spacing split/merge opcodes.",
        "ops_insertion": "Edition tokens absent from master.",
        "ops_deletion": "Master tokens absent from edition.",
        "ops_split_merge_alif_spelling": "Split/merge opcodes whose concatenations match after removing alif.",
        "ops_unresolved": "Opcodes with differing counts and letters.",
        "ayah_boundaries_agreeing": "Master ayah ends that coincide with an edition ayah end.",
        "ayah_boundaries_master": "Total master ayah ends (6236).",
        "identical_skeleton_ayahs_same_numbering": "Ayahs with identical skeleton tokens at the same verse number.",
    }, policy)
    write_manifest(out_bnd, bnd, BUILDER, inputs, ["edition", "surah", "master_token_offset"], {
        "edition": "Edition.", "surah": "Surah.",
        "master_token_offset": "Token offset (master stream) of the boundary.",
        "type": "Which side has a boundary the other lacks.",
    }, policy)
    print(f"\nWrote {len(long)} edition-ayah rows, {len(disc)} discrepancy opcodes.")


if __name__ == "__main__":
    main()
