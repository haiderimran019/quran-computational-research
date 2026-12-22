"""Sheets for people to check, one per study.  Run: .venv-embed/bin/python -m src.kg.studies.human_sheets

Quotations are at most 12 words, and only from authors who died before 1350 AH (public domain).
"""
import re

import numpy as np
import pandas as pd

from src.confirmatory.natural_world_period import ruling_frame

from ..build_tafsir import verse_table
from ..common import PUBLIC, ROOT, SEED
from . import root_finder as rf
from . import s1_displacement as s1
from . import s3_flexible_matching as s3
from . import s5_urdu_retention as s5
from .tafsir_text import entries, nature_verses

OUT = ROOT / "docs/review/kg"


def save(rows, name):
    pd.DataFrame(rows).to_csv(OUT / name, index=False, encoding="utf-8-sig")     # -sig: Excel shows Arabic correctly
    print(name, len(rows))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(SEED)
    e = entries(); e = e[(e.method != "gloss") & (e.death_ah < 1350) & (e.work != "sabuni_ibnkathir")]
    rows = []
    for i in rng.permutation(len(e)):
        x = e.iloc[i]; hits = list(s1.RX["auth_shii" if x.tradition == "shii" else "auth"].finditer(x.text))
        if hits:
            m = hits[rng.integers(len(hits))]
            before, after = x.text[:m.start()].split()[-5:], x.text[m.end():].split()[:5]
            rows.append({"id": len(rows) + 1, "work": x.work, "surah": x.surah, "ayah_from": x.ayah_from, "name_found": m.group(0),
                         "context": " ".join(before + [m.group(0)] + after), "is_it_the_early_authority_yes_no": "", "note": ""})
        if len(rows) == 60:
            break
    save(rows, "S1_authority_names.csv")

    v = verse_table().set_index(["surah", "ayah"]).text; r = ruling_frame(); rul = set(r.index[r.astype(bool)]); nat = nature_verses()
    A, B = sorted(rul - nat), sorted(nat - rul)
    pick = [A[i] for i in rng.choice(len(A), 30, False)] + [B[i] for i in rng.choice(len(B), 30, False)]
    save([{"id": i + 1, "surah": pick[k][0], "ayah": pick[k][1], "text": v[pick[k]], "gives_a_ruling_yes_no": "", "speaks_of_nature_yes_no": "", "note": ""}
          for i, k in enumerate(rng.permutation(60))], "S2_ruling_or_nature.csv")

    table = s3.match_table(True, rf.dictionary()); names = list(s3.concepts()); idx = [(names.index(a), names.index(b)) for a, b in s3.facts()]
    rows, key = [], []
    for source, texts in (("quran", s3.quran()), ("poetry", s3.poetry())):
        n = 0
        while n < 40:
            t = texts[rng.integers(len(texts))]
            if len(t) < 10:
                continue
            k = 10 * rng.integers(len(t) // 10); u = t[k:k + 10]; ro = s3.roots_of(u)
            found = [(a, b, i, j) for a, b in idx for i in range(10) for j in range(10) if i != j and ro[i] and ro[j] and table[ro[i]][a] and table[ro[j]][b]]
            if found:
                a, b, i, j = found[rng.integers(len(found))]; n += 1
                rows.append({"text": " ".join(u), "claimed_fact": f"{names[a]} + {names[b]}", "word_1": u[i], "root_1": ro[i], "word_2": u[j], "root_2": ro[j],
                             "roots_right_yes_no": "", "text_really_says_this_yes_no": "", "note": ""}); key.append(source)
    order = rng.permutation(80)
    save([{"id": i + 1, **rows[k]} for i, k in enumerate(order)], "S3_flexible_matches.csv")
    save([{"id": i + 1, "source": key[k]} for i, k in enumerate(order)], "S3_key_do_not_open_first.csv")

    w = pd.read_csv(PUBLIC / "tafsir_works.csv")
    save([{"id": i + 1, "work": x.work, "author": x.author, "death_ah": x.death_ah, "tradition_we_wrote": x.tradition, "method_we_wrote": x.method,
           "tradition_right_yes_no": "", "method_right_yes_no": "", "correction": ""} for i, x in enumerate(w.itertuples())], "S4_school_and_method_tags.csv")

    ro, tx = s5.roots(), s5.translations("ur."); ro = ro[ro.jawzi.notna()]; got = {True: [], False: []}
    while min(map(len, got.values())) < 30:
        root, name = rng.choice(ro.index), rng.choice(list(tx)); vs = sorted(ro.verses[root]); k = vs[rng.integers(len(vs))]
        m = s5.pattern(ro.ar[root]).search(s5.urdu(tx[name].loc[k]))
        if len(got[bool(m)]) < 30:
            got[bool(m)].append({"translation": name, "surah": k[0], "ayah": k[1], "root": ro.ar[root], "program_found": m.group(0) if m else "nothing",
                                 "is_the_program_right_yes_no": "", "word_you_see": "", "note": ""})
    allr = got[True] + got[False]
    save([{"id": i + 1, **allr[k]} for i, k in enumerate(rng.permutation(60))], "S5_urdu_kept_words.csv")


if __name__ == "__main__":
    main()
