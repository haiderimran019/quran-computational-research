"""Blind review sheet for the gloss-dependent lexicon entries.

Fifteen entries of data/reference/nature_science_lexicon_v1.csv choose a sense
by matching the word-by-word English gloss (``gloss_regex``). Those glosses come
from a source with no license, so the senses must be decided another way. This
script lists EVERY occurrence of those entries' (root, lemma, POS), not only the
words the gloss rule currently accepts, so that the human label is blind and
both false positives and false negatives of the rule can be measured.

Outputs:
  docs/review/gloss_disambiguation_review.csv     what the reviewer labels
  data/restricted/review_blind_key/gloss_disambiguation_current_guess.csv
      current rule outcome (git-ignored; open only after labelling)
No period, revelation order or English gloss text appears in either file.

The script refuses to overwrite a sheet that already has any my_label or notes
cell filled in, unless --force is passed.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from src.atlas.common import PROCESSED, RAW, ROOT

LEX = ROOT / "data/reference/nature_science_lexicon_v1.csv"
MORPH = PROCESSED / "morphology_word_dataset.csv"
MATCHES = PROCESSED / "world/nature_word_matches.csv"      # current rule outcome (local only)
TEXT = RAW / "quran-uthmani.txt"
OUT = ROOT / "docs/review"
SHEET = OUT / "gloss_disambiguation_review.csv"
KEY = ROOT / "data/restricted/review_blind_key"   # git-ignored, so the guess stays out of sight
KEY_FILE = KEY / "gloss_disambiguation_current_guess.csv"
LABEL_COLUMNS = ("my_label", "notes")
SEED = 20261128

# Lettered options per lemma group, from the contrasts the lexicon intends to make.
# They are written from the lexicon design, not from the glosses, so they do not
# reveal the current guess. Every group also allows "ambiguous".
GROUPS = {
    # group: (concept_ids sharing the tokens, {concept_id: option letter}, options)
    "sbH yasobaHu|saboH": (["floating_orbit"], {"floating_orbit": "A"},
                           "A=swimming / floating (e.g. in an orbit) | B=other (e.g. occupation, activity)"),
    "wsE muwsiE": (["expander"], {"expander": "A"},
                   "A=expander / making vast | B=one with means / wealthy | C=other"),
    "Eyn Eayon": (["spring_ayn", "eye"], {"spring_ayn": "A", "eye": "B"},
                  "A=spring / fountain (water) | B=eye (organ of sight) | C=other (e.g. idiom 'before Our eyes')"),
    "wdy waAd|waAdiy|>awodiyap": (["valley"], {"valley": "A"},
                                  "A=valley (landform) | B=other"),
    "Hjz HaAjiz": (["barrier_hajiz"], {"barrier_hajiz": "A"},
                   "A=physical barrier (between waters) | B=other (shield, prevention)"),
    "Zll Zil~|Zul~ap|Zaliyl|Zal~alo": (["shade"], {"shade": "A"},
                                      "A=shade / shadow (physical) | B=covering / canopy | C=other"),
    "Zlm Zuluma`t|muZolim|>aZolama": (["darkness"], {"darkness": "A"},
                                     "A=darkness, physical | B=darkness, figurative (e.g. disbelief, ignorance) | C=other"),
    "Hbb Hab~|Hab~ap": (["grain_seed"], {"grain_seed": "A"},
                        "A=grain / seed | B=other"),
    "zwj zawoj": (["pairs"], {"pairs": "A"},
                  "A=pair / kind (of creatures, plants or things) | B=spouse / mate (human) | C=other"),
    "wrq waraq|waraqap": (["leaf"], {"leaf": "A"}, "A=leaf | B=other"),
    "Tyr Tayor|yaTiyru": (["bird"], {"bird": "A"}, "A=bird / flying | B=other"),
    "EZm EaZom|EaZiym": (["bones"], {"bones": "A"}, "A=bone | B=great / mighty | C=other"),
    "lsn lisaAn": (["tongue"], {"tongue": "A"},
                   "A=tongue (organ) | B=language / speech | C=other"),
    "Hsb HusobaAn": (["reckoning"], {"reckoning": "A"},
                     "A=precise calculation / reckoning | B=calamity / punishment | C=other"),
}


def ayah_texts():
    out = {}
    with open(TEXT, encoding="utf-8") as fh:
        for line in fh:
            p = line.rstrip("\n").split("|", 2)
            if len(p) == 3 and not line.startswith("#"):
                out[(int(p[0]), int(p[1]))] = p[2]
    return out


def filled_label_cells(path: Path) -> int:
    """Number of non-empty my_label/notes cells in an existing sheet (0 if no sheet)."""
    if not path.exists():
        return 0
    old = pd.read_csv(path, dtype=str, keep_default_na=False)
    cols = [c for c in LABEL_COLUMNS if c in old.columns]
    return int((old[cols].apply(lambda s: s.str.strip() != "")).to_numpy().sum())


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--force", action="store_true",
                    help="overwrite the sheet even if my_label/notes contain entries")
    args = ap.parse_args(argv)
    filled = filled_label_cells(SHEET)
    if filled and not args.force:
        print(f"REFUSING to overwrite {SHEET}: {filled} my_label/notes cell(s) are filled in. "
              "Copy the file elsewhere, then rerun with --force.", file=sys.stderr)
        return 1
    KEY.mkdir(parents=True, exist_ok=True)
    lex = pd.read_csv(LEX, dtype=str).fillna("")
    lex = lex[lex.gloss_regex != ""].set_index("concept_id")
    morph = pd.read_csv(MORPH, usecols=["surah", "ayah", "word_position_in_ayah", "original_word",
                                        "root", "lemma", "part_of_speech"])
    matches = pd.read_csv(MATCHES, usecols=["surah", "ayah", "word_position_in_ayah", "concept_id"])
    texts = ayah_texts()
    words_by_ayah = morph.groupby(["surah", "ayah"]).original_word.apply(list).to_dict()
    assert set(c for g in GROUPS.values() for c in g[0]) == set(lex.index), "groups must cover all gloss entries"

    rng = np.random.default_rng(SEED)
    sheet, key = [], []
    for gname in sorted(GROUPS):
        concepts, letters, options = GROUPS[gname]
        e = lex.loc[concepts[0]]
        cand = morph[morph.root.isin(e.root.split("|")) & morph.lemma.isin(e.lemma.split("|"))]
        if e.pos != "any":
            cand = cand[[e.pos in str(p).split("|") for p in cand.part_of_speech]]
        cand = cand.iloc[rng.permutation(len(cand))]
        for r in cand.itertuples():
            words = words_by_ayah[(r.surah, r.ayah)]
            i = r.word_position_in_ayah - 1
            window = words[max(0, i - 3):i] + [f"⟨{words[i]}⟩"] + words[i + 1:i + 4]
            sheet.append({
                "review_id": None, "lemma_group": gname,
                "surah": r.surah, "ayah": r.ayah, "word_position_in_ayah": r.word_position_in_ayah,
                "surface_form": r.original_word, "root": r.root, "lemma": r.lemma,
                "part_of_speech": r.part_of_speech, "options": options,
                "context": " ".join(window), "ayah_arabic": texts[(r.surah, r.ayah)],
                "my_label": "", "notes": ""})
            hit = matches[(matches.surah == r.surah) & (matches.ayah == r.ayah)
                          & (matches.word_position_in_ayah == r.word_position_in_ayah)
                          & matches.concept_id.isin(concepts)]
            guess = hit.concept_id.iloc[0] if len(hit) else "none"
            key.append({"review_id": None, "lemma_group": gname,
                        "current_guess_concept": guess,
                        "current_guess_option": letters.get(guess, "rejected_by_rule"),
                        "rule": "; ".join(f"{c}: gloss_regex '{lex.loc[c, 'gloss_regex']}'" for c in concepts)})
    for n, (s, k) in enumerate(zip(sheet, key), start=1):
        s["review_id"] = k["review_id"] = f"GD{n:03d}"
    sheet, key = pd.DataFrame(sheet), pd.DataFrame(key)
    assert not sheet.duplicated(["surah", "ayah", "word_position_in_ayah"]).any()
    sheet.to_csv(SHEET, index=False)
    key.to_csv(KEY_FILE, index=False)
    print(f"review rows: {len(sheet)} in {sheet.lemma_group.nunique()} groups; "
          f"currently accepted by a rule: {int((key.current_guess_concept != 'none').sum())}")
    print(sheet.groupby("lemma_group").size().to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
