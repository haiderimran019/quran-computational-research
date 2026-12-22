"""S2, planned secondary check: the same test with al-Sabuni's legal passages as the ruling group.

Only the verses he quotes at the head of each chapter are used, not the ones up to his next chapter.
Run:  .venv-embed/bin/python -m src.kg.studies.s2_sabuni_check
"""
import duckdb

from ..build_tafsir import bones, locate, surah_strings, verse_table
from ..common import RAW, RESULTS, save_json
from .s2_ruling_polysemy import load, test


def main() -> None:
    strings = surah_strings(verse_table())
    raw = duckdb.sql(f"SELECT DISTINCT ayah a FROM read_parquet('{RAW}/tafsir/*.parquet') "
                     "WHERE tafsir_book LIKE '%آيات الأحكام%'").df()
    legal = set()
    for a in raw.a:
        where = [(s, r) for s in strings if (r := locate(bones(a), *strings[s]))]
        if len(where) == 1:                      # found in exactly one surah
            s, (f, l) = where[0]
            legal |= {(s, x) for x in range(f, l + 1)}
    v = load()
    v["ruling"] = [k in legal for k in zip(v.surah, v.ayah)]
    d = v[v.nature ^ v.ruling]
    out = {"legal_verses": len(legal), "sabuni_legal_vs_nature": test(d, d.ruling)}
    save_json(out, RESULTS / "S2" / "sabuni.json"); print(out)


if __name__ == "__main__":
    main()
