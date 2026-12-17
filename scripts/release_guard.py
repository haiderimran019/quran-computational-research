"""Release guard (docs/public_release_plan.md, section 5.4): no uncleared third-party text in a
release tree.

Checks a folder (the export, never the private repository, which still holds such files):
1. no forbidden path (the five uncleared tables, the gloss inputs, edition tokens, raw sources
   that are fetched rather than shipped, data/restricted/, data/raw/github/);
2. no file byte-identical to a forbidden file (by SHA-256, so renamed copies are caught);
3. no CSV with a column that carries uncleared text (tafsir/edition `text`, glosses);
4. no 12-word Latin-script window of tafsir text (checked against salted hash fingerprints, so this file
   ships no tafsir text itself).

Fingerprints are made once from the local, untracked tafsir table:
  python scripts/release_guard.py --make-fingerprints
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FINGERPRINTS = ROOT / "scripts" / "release_guard_fingerprints.json"

FORBIDDEN_PATHS = {
    # Section A of docs/paper/release_audit.md (in private history; never shipped)
    "data/processed/world/tafsir_entries.csv",
    "data/processed/world/tafsir_nature_passages.csv",
    "data/processed/world/word_semantic_domains.csv",
    "data/processed/world/nature_word_matches.csv",
    "data/processed/atlas/ayah_text_editions.csv",
    # Section B (tracked in the private repository; left out of any release)
    "data/reference/binomial_lemma_semantics_v1_input.csv",
    "data/reference/binomial_pair_relations_v1_input.csv",
    "data/reference/binomial_pair_relations_v2_clean_input.csv",
    "data/processed/atlas/edition_token_discrepancies.csv",
    # Section D (fetched by scripts/fetch_sources.py, not shipped)
    "data/raw/tanzil_revelation_order/revelation_order.html",
    "data/raw/noldeke_secondary/wikipedia_list_of_chapters_in_the_quran.wikitext",
    "data/raw/quranic-corpus-morphology-0.4.txt",
}
FORBIDDEN_DIRS = ("data/restricted/", "data/raw/github/")
# Columns that hold tafsir or edition text, or glosses copied from an uncleared source
FORBIDDEN_COLUMNS = {"gloss_en", "gloss", "gloss_a", "gloss_b", "edition_tokens", "skeleton_tokens"}
TEXT_COLUMN_OK = {  # 'text'-like columns allowed only where the text is Tanzil's
    "text", "ayah_text", "ayah_arabic", "context", "example_1_text", "example_2_text",
}
WINDOW = 12
STEP = 200          # fingerprint every 200th window of the tafsir text
SALT = b"release-guard-v1"


def _words(s: str) -> list[str]:
    # Latin script only: the uncleared tafsir text is English, and it quotes Qur'an verses in
    # Arabic that are identical to the (cleared) Tanzil text.
    return re.findall(r"[a-z\u00c0-\u024f\u1e00-\u1eff]+", s.lower())


def _fp(window: list[str]) -> str:
    return hashlib.sha256(SALT + " ".join(window).encode("utf-8")).hexdigest()[:16]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def make_fingerprints() -> None:
    src = ROOT / "data/processed/world/tafsir_entries.csv"
    words: list[str] = []
    with src.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            words += _words(row["text"])
    fps = sorted({_fp(words[i:i + WINDOW]) for i in range(0, len(words) - WINDOW, STEP)})
    hashes = {}
    for rel in sorted(FORBIDDEN_PATHS):
        p = ROOT / rel
        if p.exists():
            hashes[rel] = sha256(p)
    FINGERPRINTS.write_text(json.dumps({
        "window_words": WINDOW, "step": STEP, "tafsir_window_fingerprints": fps,
        "forbidden_file_sha256": hashes}, indent=1) + "\n", encoding="utf-8")
    print(f"{len(fps)} tafsir fingerprints, {len(hashes)} file hashes -> {FINGERPRINTS}")


def check_tree(tree: Path) -> list[str]:
    tree = Path(tree)
    fp = json.loads(FINGERPRINTS.read_text(encoding="utf-8"))
    tafsir = set(fp["tafsir_window_fingerprints"])
    bad_hashes = {h: rel for rel, h in fp["forbidden_file_sha256"].items()}
    problems = []
    for p in sorted(x for x in tree.rglob("*") if x.is_file()):
        rel = p.relative_to(tree).as_posix()
        if rel in FORBIDDEN_PATHS or rel.startswith(FORBIDDEN_DIRS):
            problems.append(f"forbidden path: {rel}")
            continue
        if rel == "scripts/release_guard_fingerprints.json":
            continue
        h = sha256(p)
        if h in bad_hashes:
            problems.append(f"{rel} is a copy of forbidden file {bad_hashes[h]}")
        if p.suffix == ".csv":
            with p.open(encoding="utf-8-sig", newline="") as f:
                header = next(csv.reader(f), [])
            cols = {c.strip().lower() for c in header}
            if cols & FORBIDDEN_COLUMNS:
                problems.append(f"{rel}: forbidden column(s) {sorted(cols & FORBIDDEN_COLUMNS)}")
            if "text" in cols and "work" in cols:
                problems.append(f"{rel}: looks like a tafsir table (work + text)")
            if "text" in cols and "edition" in cols:
                problems.append(f"{rel}: looks like an edition text table (edition + text)")
        if p.suffix in {".csv", ".md", ".txt", ".json", ".tex", ".py", ".bib", ".html", ".xml"}:
            w = _words(p.read_text(encoding="utf-8", errors="ignore"))
            for i in range(0, max(0, len(w) - WINDOW + 1)):
                if _fp(w[i:i + WINDOW]) in tafsir:
                    problems.append(f"{rel}: contains tafsir text (word {i})")
                    break
    return problems


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["--make-fingerprints"]:
        make_fingerprints()
        return 0
    if len(argv) != 1:
        print(__doc__)
        return 2
    problems = check_tree(Path(argv[0]))
    print("\n".join(problems) if problems else "release guard: OK")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
