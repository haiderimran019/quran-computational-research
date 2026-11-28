# Revelation period and order: sources

**Status:** built 2026-11-28. Builder: `src/build_surah_revelation.py`. Tests:
`tests/test_surah_revelation.py`.

## 1. Primary source (decision 2026-11-27)

**Tanzil, "Revelation Order"**, https://tanzil.net/docs/revelation_order, retrieved
2026-11-27, raw copy `data/raw/tanzil_revelation_order/revelation_order.html`. The page states
that its details are "extracted from 'The History of the Quran' by Allamah Abu Abd Allah
al-Zanjani". It also notes that "the order of a sura is specified based on the revelation of
the first ayas of the sura". **No license is stated** (see `docs/public_release_plan.md`).

| Output | Rows | Content |
|---|---|---|
| `data/validated/surah_revelation.csv` | 114 | period (86 Meccan, 28 Medinan), traditional order 1–114, exception-note flag, source citation |
| `data/validated/surah_revelation_exceptions.csv` | 77 claims from 41 notes | one row per claim: verbatim note, ayah range, verbatim place, scope, parse status and rule |

**Exceptions are source claims.** Each row keeps the full note verbatim. Nothing is resolved,
merged or judged. Parsing rules:

* Generic notes "Except X[, ] from/revealed Y": X is split into ranges (69 claims). Example:
  68, "Except 17-33 and 48-50, from Medina", gives 17–33 and 48–50.
* Explicit manual rules (6 claims, each labelled in `parse_rule`):
  * 16 "Except the last three verses from Medina" → 126–128, resolved against 128 Kufi ayahs.
  * 9 "Except last two verses from Mecca" → 128–129.
  * 107 "Only 1-3 from Mecca; the rest from Medina" → 1–3 Mecca, and 4–7 Medina (the
    complement, marked `ayah_range_complement`).
  * 28: two places in one note → 52–55 Medina, and 85 "Juhfa at the time of the Hijra".
* Surah-level notes with no ayah range (2): 48 "Revealed while returning from Hudaybiyya";
  110 "Revealed at Mina on Last Hajj, but regarded as Medinan sura".
* `claimed_place_class` maps the verbatim place mechanically: Medina (67), Mecca (3),
  other_or_journey (7: Mina, Juhfa, Arafat, "between Mecca and Medina", during the Hijrah).

Exception claims use the Kufi verse numbering. Under other counting systems the ayah numbers
would shift (`data/processed/atlas/counting_system_breaks.csv`).

## 2. Cross-check of the primary table

`data/processed/revelation/revelation_order_crosscheck.csv` compares Tanzil with:

* Wikipedia, "List of chapters in the Quran", revision 1385978971 (2026-11-16): the column
  "Egyptian Standard Chronological Order" and "Place of Revelation". Raw wikitext is in
  `data/raw/noldeke_secondary/`.
* WikiIslam, "Chronological Order of the Qur'an", "Traditional chronological order table",
  via the Internet Archive snapshot 2026-02-10 03:18:56 (the live site does not resolve from this
  environment). License: **CC BY-NC 3.0**, so the local copy is **not committed**:
  * URL: https://web.archive.org/web/20260210031856/https://wikiislam.net/wiki/Chronological_Order_of_the_Qur%27an
    (fetch the original HTML with the `id_` form: `.../web/20260210031856id_/https://wikiislam.net/...`)
  * Local path (git-ignored): `data/restricted/noldeke_secondary/wikiislam_chronological_order_wayback_20260210031856.html`
  * sha256: `e77650fb409897a4adac1e1cf394ea8ee5b5cca1724aebe2d0ca08a1f9ba4a11`
  * Retrieved: 2026-11-27 23:57 (+05:00); page last edited 2025-11-04 per its footer
  * If the file is absent, the builder prints a notice and leaves the WikiIslam columns empty; the
    hash test skips with a message.

| Comparison | Agreement |
|---|---|
| Order: Tanzil vs Wikipedia Egyptian | 114 / 114 |
| Order: Tanzil vs WikiIslam traditional | 114 / 114 |
| Period: Tanzil vs Wikipedia | 114 / 114 |
| Period: Tanzil vs WikiIslam | 114 / 114 |

The three sources are probably **not independent**: Wikipedia cites Edgecomb and qran.org, and
Tanzil also cites Edgecomb. Full agreement is a consistency check of the transcription, not
independent confirmation of the tradition.

## 3. Nöldeke's chronology (secondary, interim)

`data/processed/revelation/noldeke_order_interim.csv` holds 114 ranks (unique 1–114) from
Wikipedia's column "Nöldeke's Chronological Order", which cites Robinson 2003, *Discovering the
Qur'an*, pp. 25–97. Flag: `source_status = interim_unverified_secondary`.

* **The requested cross-check against WikiIslam was not possible.** WikiIslam's table has no
  Nöldeke column; it mentions Nöldeke only in prose. No second machine-readable Nöldeke source was
  available. Recorded in `crosscheck_status`.
* Tanzil's page also mentions Nöldeke, but claims only two differences from the traditional
  order. That contradicts the Wikipedia ranks (e.g. al-Fātiḥa 48 vs traditional 5), so it was not
  used.
* Nöldeke groups surahs into periods (three Meccan, one Medinan); ranks within a period are
  tentative. Period boundaries are not in this file.
* To be replaced by a transcription from Nöldeke–Schwally, *Geschichte des Qorāns*, 2nd ed.,
  vol. 1 (1909), or the English translation (W. H. Behn, Brill 2013), with page references.
* For sensitivity analyses only; never merged into the primary table.

## 4. Future check

King Fahd (Madinah) mushaf (KFGQPC print): check its period labels, and any exceptions it
states, against the primary table and record disagreements as separate source claims. Not done:
no digital copy of its surah headers was found, and it is unconfirmed whether the print states a
revelation order or exceptions. Arabic Wikipedia (secondary) says its Meccan/Medinan attributions
come from tafsir and qirāʾāt works and from the book of ʿUmar ibn Muḥammad ibn ʿAbd al-Kāfī.

## 5. Notes from building

* The Wikipedia source has a malformed row separator before surah 107 (`|-">`); the parser
  tolerates it.
* The WikiIslam snapshot was first saved gzip-compressed and was re-fetched decompressed. The
  stored file is the decompressed HTML. It was moved from `data/raw/` to `data/restricted/` on
  2026-11-28 (CC BY-NC); its hash is unchanged.
