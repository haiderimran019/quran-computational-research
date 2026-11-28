"""Surah revelation period, traditional order, and ayah-level exception claims.

Primary source (decision 2026-11-27): Tanzil "Revelation Order" page
https://tanzil.net/docs/revelation_order, which states that its details are
"extracted from 'The History of the Quran' by Allamah Abu Abd Allah al-Zanjani".
Raw copy: data/raw/tanzil_revelation_order/revelation_order.html (retrieved
2026-11-27). The page states no license.

Exception notes are recorded as SOURCE CLAIMS: the note text is kept verbatim
on every row; ayah ranges are parsed by the explicit rules below and nothing is
resolved, merged or judged here.

Secondary (kept separate from the primary table):
* Nöldeke ranks from the Wikipedia "List of chapters in the Quran" column
  "Nöldeke's Chronological Order" (revision 1385978971, 2026-11-16; the column
  cites Robinson 2003, Discovering the Qur'an, pp. 25-97). Flagged
  source_status = "interim_unverified_secondary".
* A three-way cross-check of traditional order and period: Tanzil vs Wikipedia's
  "Egyptian Standard Chronological Order" column vs WikiIslam's "Traditional
  chronological order table" (Internet Archive snapshot 2026-02-10 03:18:56;
  CC BY-NC 3.0, so the local copy lives in git-ignored data/restricted/ and the
  cross-check is skipped with a message if it is absent).
  WikiIslam has no Nöldeke column, so the Nöldeke cross-check requested in the
  decision could not be performed; this is recorded in the outputs.

Outputs:
  data/validated/surah_revelation.csv               114 rows (primary)
  data/validated/surah_revelation_exceptions.csv    one row per parsed claim
  data/processed/revelation/noldeke_order_interim.csv
  data/processed/revelation/revelation_order_crosscheck.csv
"""
from __future__ import annotations

import html
import re

import pandas as pd

from src.atlas.common import ATLAS, PROCESSED, RAW, ROOT, sha256, write_manifest

VALIDATED = ROOT / "data" / "validated"
REV = PROCESSED / "revelation"
TANZIL = RAW / "tanzil_revelation_order" / "revelation_order.html"
WIKI = RAW / "noldeke_secondary" / "wikipedia_list_of_chapters_in_the_quran.wikitext"
# CC BY-NC 3.0: kept in git-ignored data/restricted/, never committed. Optional input.
WIKIISLAM = ROOT / "data" / "restricted" / "noldeke_secondary" / "wikiislam_chronological_order_wayback_20260210031856.html"
WIKIISLAM_SHA256 = "e77650fb409897a4adac1e1cf394ea8ee5b5cca1724aebe2d0ca08a1f9ba4a11"
STRUCTURE = ATLAS / "ayah_structure.csv"
BUILDER = "src/build_surah_revelation.py"
SOURCE_ID = "tanzil_revelation_order_al_zanjani"
SOURCE_CITATION = ("Tanzil Project, 'Revelation Order', https://tanzil.net/docs/revelation_order "
                   "(retrieved 2026-11-27), citing Abu Abd Allah al-Zanjani, The History of the Quran.")
NOLDEKE_STATUS = "interim_unverified_secondary"


def _cell(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


# ---------------------------------------------------------------- Tanzil
def parse_tanzil():
    t = TANZIL.read_text(encoding="utf-8")
    rows = re.findall(
        r'<td class="col0">(\d+)</td><td class="col1">(.*?)</td><td class="col2">(\d+)</td>'
        r'<td class="col3">(.*?)</td><td class="col4">(.*?)</td>', t, re.S)
    df = pd.DataFrame(
        [(int(o), _cell(nm), int(n), _cell(ty), _cell(note)) for o, nm, n, ty, note in rows],
        columns=["revelation_order", "surah_name_tanzil", "surah", "period", "note"])
    return df.sort_values("surah").reset_index(drop=True)


def _ranges(nums: str):
    """'17-33 and 48-50' / '26, 32, 33, 57, 73-80' -> [(17,33), (48,50)] ..."""
    out = []
    for part in re.split(r"\s*,\s*|\s+and\s+", nums.strip(" ,")):
        if not part:
            continue
        a, _, b = part.partition("-")
        out.append((int(a), int(b or a)))
    return out


GENERIC = re.compile(r"Except (?P<nums>[\d][\d,\s\-]*(?:\s+and\s+[\d\-]+)?),?\s+(?P<verb>from|revealed)\s+(?P<place>.+)")


def parse_note(surah, note, n_ayahs):
    """Return claim dicts for one verbatim note. Explicit rules only."""
    base = {"surah": surah, "note_verbatim": note}
    if not note:
        return []
    if note == "Only 1-3 from Mecca; the rest from Medina":
        return [dict(base, ayah_start=1, ayah_end=3, claimed_place_verbatim="Mecca",
                     claim_scope="ayah_range", parse_status="manual_rule",
                     parse_rule="'Only 1-3 from Mecca' -> 1-3 Mecca"),
                dict(base, ayah_start=4, ayah_end=n_ayahs, claimed_place_verbatim="Medina",
                     claim_scope="ayah_range_complement", parse_status="manual_rule",
                     parse_rule=f"'the rest from Medina' -> 4-{n_ayahs} (complement of 1-3 within {n_ayahs} ayahs)")]
    if note == "Except 52-55 from Medina and 85 from Juhfa at the time of the Hijra":
        return [dict(base, ayah_start=52, ayah_end=55, claimed_place_verbatim="Medina",
                     claim_scope="ayah_range", parse_status="manual_rule",
                     parse_rule="two places in one note: first clause"),
                dict(base, ayah_start=85, ayah_end=85,
                     claimed_place_verbatim="Juhfa at the time of the Hijra",
                     claim_scope="ayah_range", parse_status="manual_rule",
                     parse_rule="two places in one note: second clause")]
    m = re.fullmatch(r"Except (?:the )?last (?P<k>three|two) verses from (?P<place>.+)", note)
    if m:
        k = {"two": 2, "three": 3}[m["k"]]
        return [dict(base, ayah_start=n_ayahs - k + 1, ayah_end=n_ayahs,
                     claimed_place_verbatim=m["place"], claim_scope="ayah_range_relative",
                     parse_status="manual_rule",
                     parse_rule=f"'last {m['k']} verses' resolved against {n_ayahs} Kufi ayahs")]
    if note.startswith("Revealed "):
        return [dict(base, ayah_start=None, ayah_end=None, claimed_place_verbatim=note,
                     claim_scope="whole_surah_note", parse_status="surah_level_note",
                     parse_rule="note about the whole surah; no ayah range")]
    m = GENERIC.fullmatch(note)
    if m:
        place = m["place"] if m["verb"] == "from" else f"revealed {m['place']}"
        return [dict(base, ayah_start=a, ayah_end=b, claimed_place_verbatim=place,
                     claim_scope="ayah_range", parse_status="parsed", parse_rule="generic 'Except X from/revealed Y'")
                for a, b in _ranges(m["nums"])]
    return [dict(base, ayah_start=None, ayah_end=None, claimed_place_verbatim="",
                 claim_scope="unparsed", parse_status="unparsed", parse_rule="no rule matched")]


def place_class(p: str):
    p0 = p.lower()
    if p0 in ("medina",):
        return "Medina"
    if p0 in ("mecca",):
        return "Mecca"
    return "other_or_journey"


# ---------------------------------------------------------------- secondary sources
def parse_wikipedia():
    w = WIKI.read_text(encoding="utf-8")
    # Split on row separators. One separator in the source is malformed ('|-">'
    # before surah 107), so anything after '|-' on the separator line is ignored.
    blocks = re.split(r"\n\|-[^\n]*", w[w.find("{|"):])
    rows = {}
    for b in blocks[1:]:
        # normalise one-cell-per-line ("\n|") and inline ("||") cell separators
        cells = [c.strip() for c in re.split(r"\|\||\n\|", "\n" + b) if c is not None]
        cells = [c for c in cells if c != ""]
        if not cells or not re.fullmatch(r"\d+", cells[0]):
            continue
        s = int(cells[0])
        for i, c in enumerate(cells):
            plain = re.sub(r"\[\[[^|\]]*\|([^\]]+)\]\]", r"\1", c).strip()
            if plain in ("Makkah", "Madinah") and i + 2 < len(cells) and \
                    re.fullmatch(r"\d+", cells[i + 1]) and re.fullmatch(r"\d+", cells[i + 2]):
                rows[s] = (plain, int(cells[i + 1]), int(cells[i + 2]))
                break
    return pd.DataFrame([(s, *v) for s, v in sorted(rows.items())],
                        columns=["surah", "wikipedia_place", "wikipedia_egyptian_order", "noldeke_rank"])


def parse_wikiislam():
    h = WIKIISLAM.read_text(encoding="utf-8")
    for tb in re.findall(r"<table.*?</table>", h, re.S):
        rows = re.findall(r"<tr.*?</tr>", tb, re.S)
        hdr = [_cell(c) for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", rows[0], re.S)]
        if hdr[:1] == ["Chronological Order"]:
            data = [[_cell(c) for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S)] for r in rows[1:]]
            return pd.DataFrame(
                [(int(r[4]), int(r[0]), r[3]) for r in data],
                columns=["surah", "wikiislam_traditional_order", "wikiislam_location"])
    raise ValueError("WikiIslam traditional-order table not found")


def main():
    VALIDATED.mkdir(parents=True, exist_ok=True)
    REV.mkdir(parents=True, exist_ok=True)
    n_ayahs = pd.read_csv(STRUCTURE, usecols=["surah", "ayah"]).groupby("surah").ayah.max()

    tz = parse_tanzil()
    claims = [c for r in tz.itertuples() for c in parse_note(r.surah, r.note, int(n_ayahs[r.surah]))]
    ex = pd.DataFrame(claims)
    ex.insert(1, "claim_index", ex.groupby("surah").cumcount() + 1)
    ex["claimed_place_class"] = ex.claimed_place_verbatim.map(place_class)
    ex["source_id"] = SOURCE_ID
    ex = ex.astype({"ayah_start": "Int64", "ayah_end": "Int64"})

    prim = tz[["surah", "surah_name_tanzil", "period", "revelation_order"]].copy()
    prim["has_exception_note"] = tz.note.ne("")
    prim["n_exception_claims"] = prim.surah.map(ex.groupby("surah").size()).fillna(0).astype(int)
    prim["source_id"] = SOURCE_ID
    prim["source_citation"] = SOURCE_CITATION

    wp = parse_wikipedia()
    wikiislam_available = WIKIISLAM.exists()
    if wikiislam_available:
        got = sha256(WIKIISLAM)
        if got != WIKIISLAM_SHA256:
            raise SystemExit(f"WikiIslam snapshot hash mismatch: {got} != {WIKIISLAM_SHA256}")
        wi = parse_wikiislam()
    else:
        print(f"NOTE: WikiIslam snapshot not found at {WIKIISLAM.relative_to(ROOT)} "
              "(restricted, git-ignored). WikiIslam cross-check columns are left empty. "
              "To restore it, fetch the Internet Archive snapshot listed in docs/revelation_sources.md.")
        wi = pd.DataFrame({"surah": range(1, 115), "wikiislam_traditional_order": pd.NA,
                           "wikiislam_location": pd.NA})
    xc = prim[["surah", "period", "revelation_order"]].rename(
        columns={"period": "tanzil_period", "revelation_order": "tanzil_order"})
    xc = xc.merge(wp[["surah", "wikipedia_place", "wikipedia_egyptian_order"]], on="surah", how="left") \
           .merge(wi, on="surah", how="left")
    to_period = {"Makkah": "Meccan", "Madinah": "Medinan", "Mecca": "Meccan", "Medina": "Medinan"}
    xc["order_agree_wikipedia"] = xc.tanzil_order.eq(xc.wikipedia_egyptian_order)
    xc["order_agree_wikiislam"] = (xc.tanzil_order.eq(xc.wikiislam_traditional_order)
                                   if wikiislam_available else pd.NA)
    xc["period_agree_wikipedia"] = xc.tanzil_period.eq(xc.wikipedia_place.map(to_period))
    xc["period_agree_wikiislam"] = (xc.tanzil_period.eq(xc.wikiislam_location.map(to_period))
                                    if wikiislam_available else pd.NA)

    nol = wp[["surah", "noldeke_rank"]].copy()
    nol["source_status"] = NOLDEKE_STATUS
    nol["source"] = ("Wikipedia 'List of chapters in the Quran', revision 1385978971 (2026-11-16), column "
                     "\"Nöldeke's Chronological Order\", citing Robinson 2003, Discovering the Qur'an, pp. 25-97")
    nol["crosscheck_status"] = ("not_performed: the WikiIslam source (snapshot 2026-02-10) has no Nöldeke column; "
                                "no second machine-readable Nöldeke source available")

    out_p = VALIDATED / "surah_revelation.csv"
    out_e = VALIDATED / "surah_revelation_exceptions.csv"
    out_n = REV / "noldeke_order_interim.csv"
    out_x = REV / "revelation_order_crosscheck.csv"
    prim.to_csv(out_p, index=False)
    ex.to_csv(out_e, index=False)
    nol.to_csv(out_n, index=False)
    xc.to_csv(out_x, index=False)

    pol = "Primary source recorded as published; exception notes are source claims, kept verbatim, never resolved."
    write_manifest(out_p, prim, BUILDER, [TANZIL, STRUCTURE], ["surah"], {
        "surah": "Surah number.", "surah_name_tanzil": "Surah name as given by the source.",
        "period": "Meccan/Medinan as given by the source (surah level).",
        "revelation_order": "Traditional revelation order 1-114 as given by the source.",
        "has_exception_note": "The source gives a note for this surah.",
        "n_exception_claims": "Claim rows in surah_revelation_exceptions.csv.",
        "source_id": "Source identifier.", "source_citation": "Full citation of the source."},
        pol, extra={"dataset_layer": "validated", "source_url": "https://tanzil.net/docs/revelation_order",
                    "source_retrieved": "2026-11-27", "source_license": "none stated on the page"})
    write_manifest(out_e, ex, BUILDER, [TANZIL, STRUCTURE], ["surah", "claim_index"], {
        "surah": "Surah number.", "claim_index": "1-based claim number within the surah.",
        "note_verbatim": "The source's full note for the surah, verbatim.",
        "ayah_start": "First ayah of the claimed range (Kufi numbering); empty for surah-level notes.",
        "ayah_end": "Last ayah of the claimed range.",
        "claimed_place_verbatim": "Place/occasion text as written in the note.",
        "claim_scope": "ayah_range | ayah_range_relative | ayah_range_complement | whole_surah_note | unparsed.",
        "parse_status": "parsed | manual_rule | surah_level_note | unparsed.",
        "parse_rule": "The rule used to turn the note into this row.",
        "claimed_place_class": "Medina | Mecca | other_or_journey (mechanical mapping of the verbatim place).",
        "source_id": "Source identifier."},
        pol, extra={"dataset_layer": "validated"})
    write_manifest(out_n, nol, BUILDER, [WIKI], ["surah"], {
        "surah": "Surah number.", "noldeke_rank": "Rank in Nöldeke's chronology as given by the secondary source.",
        "source_status": "interim_unverified_secondary: not checked against Nöldeke-Schwally.",
        "source": "Exact secondary source and revision.", "crosscheck_status": "Status of the second-source cross-check."},
        "Secondary, unverified. For sensitivity analyses only; never merged into the primary table.",
        extra={"dataset_layer": "processed/revelation", "source_license": "Wikipedia text CC BY-SA 4.0"})
    xc_inputs = [TANZIL, WIKI, STRUCTURE] + ([WIKIISLAM] if wikiislam_available else [])
    write_manifest(out_x, xc, BUILDER, xc_inputs, ["surah"], {
        "surah": "Surah number.", "tanzil_period": "Primary-source period.", "tanzil_order": "Primary-source order.",
        "wikipedia_place": "Wikipedia 'Place of Revelation'.",
        "wikipedia_egyptian_order": "Wikipedia 'Egyptian Standard Chronological Order'.",
        "wikiislam_traditional_order": "WikiIslam 'Chronological Order' for this surah (traditional table).",
        "wikiislam_location": "WikiIslam 'Location of Revelation'.",
        "order_agree_wikipedia": "Tanzil order equals Wikipedia Egyptian order.",
        "order_agree_wikiislam": "Tanzil order equals WikiIslam traditional order.",
        "period_agree_wikipedia": "Tanzil period equals Wikipedia place.",
        "period_agree_wikiislam": "Tanzil period equals WikiIslam location."},
        "Comparison only; disagreements are recorded, not resolved.",
        extra={"dataset_layer": "processed/revelation",
               "wikiislam_snapshot": "https://web.archive.org/web/20260210031856/https://wikiislam.net/wiki/Chronological_Order_of_the_Qur%27an",
               "wikiislam_license": "CC BY-NC 3.0 (page footer)",
               "wikiislam_local_path": str(WIKIISLAM.relative_to(ROOT)),
               "wikiislam_sha256": WIKIISLAM_SHA256,
               "wikiislam_available_at_build": wikiislam_available})

    print(f"primary: {len(prim)} surahs; periods {prim.period.value_counts().to_dict()}; "
          f"order 1..114 unique: {sorted(prim.revelation_order) == list(range(1, 115))}")
    print(f"exceptions: {len(ex)} claims from {int(prim.has_exception_note.sum())} notes; "
          f"status {ex.parse_status.value_counts().to_dict()}")
    print(f"noldeke interim: {len(nol)} rows; ranks 1..114 unique: {sorted(nol.noldeke_rank) == list(range(1, 115))}")
    for c in ["order_agree_wikipedia", "order_agree_wikiislam", "period_agree_wikipedia", "period_agree_wikiislam"]:
        if xc[c].isna().all():
            print(f"crosscheck {c}: not available")
            continue
        print(f"crosscheck {c}: {int(xc[c].sum())}/114; disagreeing surahs {xc.surah[~xc[c]].tolist()}")


if __name__ == "__main__":
    main()
