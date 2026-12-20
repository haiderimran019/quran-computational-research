"""Load every layer that exists so far into one SQL database (DuckDB).

Run:    .venv-embed/bin/python -m src.kg.build_graph
Query:  .venv-embed/bin/python -m src.kg.build_graph "SELECT * FROM word LIMIT 5"

Each table name starts with its layer, so layers are never mixed by accident:
  text_*     (a) the Arabic text and its grammar
  scholar_*  (b) what scholars, translators and hadith collections say
  science_*  (c) what science says now, with citations
  hypo_*     (d) our own labels and hypotheses (for example: which verses we call 'nature')
"""
from __future__ import annotations

import sys

import duckdb

from .common import DB, PRIVATE, PUBLIC, ROOT, root_ar, root_key

# table name -> file that fills it
FILES = {
    "scholar_root_meaning": PRIVATE / "lex_sense.parquet",
    "scholar_root_polysemy": PUBLIC / "root_polysemy.csv",
    "scholar_wujuh_count": PUBLIC / "wujuh_counts.csv",
    "scholar_translation": PRIVATE / "translations.parquet",
    "scholar_tafsir_work": PUBLIC / "tafsir_works.csv",
    "scholar_tafsir": PRIVATE / "tafsir.parquet",
    "scholar_meaning_spread": PUBLIC / "meaning_spread.csv",
    "scholar_hadith": PRIVATE / "hadith.parquet",
    "scholar_hadith_grade": PUBLIC / "hadith_grades.csv",
    "scholar_hadith_link": PUBLIC / "hadith_verse_links.csv",
    "science_fact": PUBLIC / "science_facts.csv",
    "hypo_nature_passage": PUBLIC / "nature_topics.csv",
    "hypo_nature_mention": ROOT / "data/processed/natural_world_mentions.csv",
}


def build() -> None:
    DB.parent.mkdir(parents=True, exist_ok=True)
    DB.unlink(missing_ok=True)
    con = duckdb.connect(str(DB))
    con.create_function("root_key_of", lambda r: root_key(root_ar(r)), ["VARCHAR"], "VARCHAR")
    src = ROOT / "data/processed/unified_morphology_word_dataset.csv"
    con.execute(f"""
        CREATE TABLE text_word AS
        SELECT CAST(surah AS INT) surah, CAST(ayah AS INT) ayah,
               CAST(word_position_in_ayah AS INT) pos, original_word AS word,
               root, lemma, part_of_speech, grammatical_features,
               CASE WHEN root IS NULL THEN NULL ELSE root_key_of(root) END AS root_key
        FROM read_csv('{src}', all_varchar=true)""")
    for table, path in FILES.items():
        if path.exists():
            reader = "read_parquet" if path.suffix == ".parquet" else "read_csv"
            con.execute(f"CREATE TABLE {table} AS SELECT * FROM {reader}('{path}')")
    # The Phase 1 goal: one row per word, with ALL attested meanings of its root as a list
    con.execute("""
        CREATE VIEW word_meanings AS
        SELECT w.surah, w.ayah, w.pos, w.word, w.lemma, w.root,
               list({dict: m.dict, death_ah: m.death_ah, no: m.sense_no, meaning: m.sense_text}
                    ORDER BY m.death_ah, m.sense_no) FILTER (m.dict IS NOT NULL) AS meanings
        FROM text_word w LEFT JOIN scholar_root_meaning m USING (root_key)
        GROUP BY ALL""")
    for (t,) in con.execute("SELECT table_name FROM information_schema.tables ORDER BY 1").fetchall():
        if t != "word_meanings":
            print(f"{t:26s}{con.execute(f'SELECT count(*) FROM {t}').fetchone()[0]:>10,}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(duckdb.connect(str(DB), read_only=True).sql(sys.argv[1]))
    else:
        build()
