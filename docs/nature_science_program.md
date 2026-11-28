# Quran × Nature & Science: world layer and exploration engine

**Mission link:** systematic, computational exploration of what the Quran says about the
universe, nature and living things, kept separate from interpretation and verified
before any claim. Status: **exploratory**. Built 2026-11-26.

## 1. Infrastructure (`src/world/`, outputs in `data/processed/world/`)

| Layer | Builder | What it gives | Sources |
|---|---|---|---|
| Semantic domains | `build_semantic_domains.py` | Every content word → WordNet synset, lexicographer file (45 standard categories), hypernym flags (animal, plant, body part, celestial body, phenomenon …), with `method` confidence | Arabic WordNet 4.0 → CILI → PWN 3.0; quran.com word-by-word English gloss; QAC lemmas |
| **Nature & Science Index** | `build_nature_index.py` | 3,316 words / 1,729 ayahs tagged with 163 concepts in 11 domains; word matches, ayah × concept, ayah × domain/subdomain, 2,032 domain passages | `data/reference/nature_science_lexicon_v1.csv` |

New raw sources: `data/raw/pwn30/` (Princeton WordNet 3.0 via NLTK), `data/raw/cili/`
(Global WordNet ILI→PWN 3.0 map, CC BY 4.0).

**Why a curated lexicon, not WordNet alone.** WordNet's automatic sense choice was audited
and is unsafe for science claims. Examples: *mūsā* → a banana plant, *ẓulumāt* →
einsteinium, *ḥarām* → aluminium, *mustaqīm* → rectum. WordNet is now the
*candidate generator*. The lexicon is the explicit, versioned decision: QAC root + lemma
+ POS, plus a per-token English-gloss check where a lemma is ambiguous:
*ʿayn* = spring vs eye, *zawj* = pairs vs spouses, *ʿaẓm* = bone vs great. Homograph
roots are separated by lemma: *raḥim* (womb) vs *raḥma* (mercy), *rīḥ* (wind) vs *rūḥ*
(spirit), *nūr* (light) vs *nār* (fire). Curated by Claude; **pending expert review**.
Tests cover the disambiguations (`tests/test_world.py`).

Domains: cosmology_astronomy, time_cycles, earth_science, meteorology, botany, zoology,
human_biology, biology_general, physics_matter_energy, materials_chemistry,
mathematics_number.

Rebuild:
```sh
P=./.venv/bin/python
$P -W ignore -m src.world.build_semantic_domains && $P -m src.world.build_nature_index \
 && $P -m src.exploratory.explore_nature && $P -m unittest tests.test_world
```

## 2. Exploration run 1 (`src/exploratory/explore_nature.py` → `results/exploratory/nature_engine/`)

**N1, concept association.** The null keeps each concept's frequency *within each surah*.
The exact p-value is a convolution of per-surah hypergeometric distributions, so surah
topic cannot create the effect. 61 concepts, 1,830 pairs; **86 pairs** at BH q < 0.05
with lift ≥ 2. Examples:

* earth~sky (222 ayahs, 7×), night~day (27×), sun~moon (41×), hearing~sight (35×)
* sky~water (7.6×), water~plant growth (29×), cloud~wind (44×), earth~firm mountains (6×)
* dust~bones (58×), blood~flesh (63×), dust~sperm-drop (41×), date palm~grape (68×)

**N2, motifs.** One connected network of 47 concepts spanning all nine natural domains,
plus a separate senses motif (ear, eye, hearing, sight, heart).

**N3, order within the ayah.** Sky precedes water in 24 of 27 co-occurrences ("water sent
down from the sky"), and water precedes plant growth 8 of 8 (q = 0.06). Night precedes day
40:2, sun precedes moon 17:1, the heavens precede the earth 201:21. **Caveat:** these three
are fixed Arabic binomials (linguistic convention), not evidence about physical order.

**N4, domain rates.** No strong Meccan/Medinan difference survives BH. Human-biology rate
rises with Tanzil chronology (ρ = 0.30, q = 0.027): weak and length-sensitive.

**N5, densest ayahs.** 2:164 (6 domains/12 concepts), 10:24, 24:35, 31:10, 45:5, 2:19,
18:45, 7:54, 22:5, 22:18, 24:43. The classical *āyāt kawniyya* surfacing on their own
validates the index.

**Embryology stage order (descriptive).** In all 12 ayahs naming ≥ 2 stages, the
order is consistent with dust → sperm-drop → clinging clot → embryonic lump → bones →
flesh (22:5, 23:14, 40:67, 18:37, 35:11, …), with zero violations. Several are
resurrection formulae ("dust and bones"), so the result is partly formulaic.

### Interpretation discipline
An association is a lexical fact. "Rain~stone" (lift 82) is the punishment narrative of
Lot's people, not meteorology. Any scientific reading requires the passage, its Arabic
semantics, the classical tafsir range, and the relevant scientific literature, evaluated
separately (Avenue 4/5 of the mission).

## 3. Research programmes seeded by the index (candidate passages from `nature_passages.csv`)

| Programme | Core passages surfaced | First rigorous question |
|---|---|---|
| Embryology | 22:5, 23:12–14, 40:67, 75:37–39, 96:2 | Lexical semantics of *nuṭfa/ʿalaqa/muḍgha* in pre-Islamic Arabic vs the stage claims in embryology literature |
| Atmosphere | 24:43, 30:48, 13:12–13, 7:57, 2:164 | Order of cloud → rain → lightning/hail descriptions vs atmospheric process sequence; test against shuffled-order null |
| Water & life | 21:30, 24:45, 25:54, 2:164 | Network centrality of *water* among life concepts vs a null |
| Cosmology | 21:30, 41:11, 51:47, 36:38–40, 7:54 | Arabic semantics of *ratq/fatq*, *dukhān*, *mūsiʿūn*, *falak/yasbaḥūn*; competing classical readings |
| Mountains & earth | 78:6–7, 16:15, 31:10, 21:31 | *awtād/rawāsī* collocates and their stated function, vs geophysics claims |
| Seas | 25:53, 55:19–22, 27:61, 35:12 | *barzakh/ḥājiz* passages: textual structure vs oceanographic mixing literature |

## 4. Interpretation-history layers (built 2026-11-26)

The bridge architecture:
**Quranic words → natural concepts → interpretive history (tafsir) → transmission
(hadith) → scientific literature (not started; manual, reviewed) → testing.**
Tafsir and hadith establish what the tradition said and cited. **They are never treated as
scientific validation**, and no scientific claim is drawn from them.

### Tafsir (`src/world/build_tafsir_layer.py`)
* Four English works with an attribution registry (`tafsir_works.csv`): author, death
  date, tradition, translator/publisher (attributed, medium confidence: not stated in the
  source) and caveats. *Tanwīr al-Miqbās*'s attribution to Ibn ʿAbbās runs through
  al-Kalbī, a chain judged weak. Kāshānī was historically misattributed to Ibn ʿArabī.
* The source's three copies are one derivation, so an **independent content-based
  alignment audit** was run: TF-IDF against 5 aligned translations at offsets ±3, plus
  repeat and cross-work duplicate checks, refined after manual spot checks.
* Result: Ibn ʿAbbās usable for 6,236 ayahs, Jalālayn 6,234, Kāshānī 1,092, Qushayrī 364
  (the last two are partial and thematic). **Confirmed source defect:** "Jalālayn 1:2"
  is Kāshānī's basmala commentary, so it is excluded. Lexical offset flags proved mostly
  false (commentaries quote neighbouring ayahs), so they are kept as review markers.

### Hadith (`src/world/build_hadith_layer.py`)
* 92,740 reports: the six Sunni books (structured chains), Muwaṭṭaʾ, Musnad Aḥmad,
  Dārimī, and 27 Shia works (Thaqalayn). The registry records compiler, tradition,
  translator and **collection status** (Ṣaḥīḥayn vs mixed-grade Sunan).
* **No report grade exists in any source; none is inferred** (`grade = not_available`).
  The narrator "grade" field is a generation (*ṭabaqa*) label and is reported as such.
  78 % of six-book chains reach a Companion-tier narrator; 80 % have monotone generations.
  Chains end at the Companion (the Prophet is implicit), so `reaches_prophet` is always False.
* Quotations: 5-gram matches against Tanzil Simple, with ambiguity (repeated Quranic
  phrases), formulaic and citation-marker flags. **2,942** explicit, unambiguous
  quotation spans (Sunni 1,765; Shia 1,177). Top-cited ayahs: 3:77, 2:158, 110:1,
  3:128, 25:68 (occasion-of-revelation reports).
* Two defects were caught during verification and fixed: the source `id` column is not
  unique (pointers now use the physical row), and a loose "qāla … Allāh" marker inflated
  common Prophetic phrases (now adjacent-bigram only).

### Passage dossiers (`src/world/build_passage_dossiers.py`)
`nature_passage_dossiers.csv`: 2,032 nature passages × (concepts, usable tafsir per work,
explicit hadith pointers with tradition and collection status, empty science-literature
slots, review status). 515 passages are explicitly quoted in hadith, mostly through
**law and ritual** (dawn/night timing 2:187, 11:114, 17:78; dietary law 5:3) and
**eschatology/ethics** (44:10 *dukhān*, 99:7–8 *dharra*). That is direct evidence that
a lexical nature reference is not by itself a cosmological statement.

## 5. Next steps
1. Arabic scholarly review of the lexicon (v2 with classical lexicon citations: Lisān al-ʿArab, al-Rāghib's *Mufradāt*; a *Mufradāt* extract is in `quran-bil-quran`).
2. Arabic tafsir sources (al-Ṭabarī, Ibn Kathīr) to widen the interpretive range beyond four English works.
3. Hadith grading from a documented, attributable source (e.g. per-report grades published with a named grader), added as a separate, attributed layer.
4. ~~Pilot one programme end-to-end~~ **Done (iteration 1):** atmosphere pilot, 24:43 / 30:48. See
   `results/exploratory/atmosphere_pilot/PILOT_DOSSIER.md` (preregistration frozen in `ab71e13`).
   AP-1 met its preregistered criterion (τ̄ = 0.58, exact p = 3.2e-5, independently verified), but
   the effect is carried by the recurring "water sent down → brought forth" formula; the
   wind → cloud → rain component is not supported (p = 0.058). Science-correspondence questions
   were classified as interpretive or untestable rather than forced into a test. Next: formula- and
   syntax-aware null models; AP-2 (plural *riyāḥ* vs singular *rīḥ*), to be frozen before running;
   reuse the dossier as the template for the other five programmes.
5. Ayah-window association (±2 ayahs) and passage-level motif mining; re-run boundary-dependent tests under the seven verse-counting systems.
