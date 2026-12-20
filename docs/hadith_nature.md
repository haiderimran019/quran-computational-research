# D10: Which nature verses does the hadith quote? (exploratory)

Question 9 in [research_questions.md](research_questions.md). **Exploratory, not pre-registered.**
Code: `src/exploratory/hadith_nature.py`. Output: `results/exploratory/hadith_nature/{strict,loose}/`.
Run: `python -m src.exploratory.hadith_nature` (about 4 minutes; fixed seed 20261220).

## Short answer

**The hadith does not quote nature verses more or less than other verses.** Once you compare
verses in the same surah and of similar length, being a nature verse makes no difference
(odds ratio 1.01, 95 % CI 0.86 to 1.17). What the hadith quotes from nature verses is the
**law, worship and the Last Day** inside them, not the cosmos: the dawn "thread" of the fasting
verse, the Hajj verse, the "atom's weight" of 99:7–8, the smoke of 44:10. Verses that tell the
listener to *look at* nature ("have you not seen …?") lean toward being quoted **less**. That is
a lead, not yet a finding.

## Data

* **Nature ayah:** at least one strict nature mention (`data/processed/natural_world_mentions.csv`,
  1,735 ayahs).
* **Quotation:** `data/processed/world/hadith_quran_quotations.csv`: 5-gram matches between
  hadith text and the Qur'an, from 36 Sunni and Shia (Imami) collections. A span is spread over every
  ayah it covers. A report that quotes an ayah twice counts once.
* **Two levels of quotation:**
  * **strict (primary):** the match has one possible location in the Qur'an **and** a citation
    marker is present before it ("then Allah revealed …", "he recited …"). This is the
    `unambiguous_explicit` flag. 18 % of all ayahs are quoted at this level.
  * **loose:** one possible location and not flagged as formulaic. 35 % of ayahs.

## Data problem found (important for anyone using the loose level)

The `formulaic` flag misses at least two everyday formulas, and they put false hits on
nature verses:

| Ayah | Loose hits | What is really matched |
|---|---|---|
| 64:1 | 49 (top of the loose list) | *lahu l-mulku wa lahu l-ḥamdu wa huwa ʿalā kulli shayʾin qadīr*, the ending of the well-known dhikr *lā ilāha illā llāh waḥdahu …*. All 90 spans are this phrase, none has a citation marker. |
| 24:37 | 27 | *wa iqāmi ṣ-ṣalāti wa ītāʾi z-zakāh*, a stock phrase in hadith on Islam's pillars (28 of 32 spans) |

The strict level removes both, so it is used for every claim below. **Fix to make in the
builder:** add these phrases to the formula list (or require a span of 8+ tokens without a
marker) in `src/world/build_hadith_layer.py`.

## Method

1. Each ayah is quoted (1) or not (0).
2. **Matched comparison:** nature vs non-nature ayahs inside the same surah and the same
   within-surah length fifth. The flag is shuffled within those cells 2,000 times for a
   two-sided p-value.
3. **Logistic regression** as a cross-check: quoted ~ nature + log(length) + relative position in
   surah + surah (surahs never quoted at a level are dropped).
4. By nature domain (each domain against non-nature ayahs), Holm-corrected over 11 domains.
5. Inside nature ayahs only: does the frame matter? *Ruling* = a 2nd-person-plural command
   or "O you who believe"; *appeal* = "have you not …?" or a verb of seeing. The definitions are
   imported unchanged from the confirmatory C2/C3 code. Strata are surah × length third.

Revelation period is **not** joined. The surah strata absorb it.

## Results (strict level)

### Overall

| Collections | Nature ayahs quoted | Other ayahs quoted | Matched difference | Perm. p | Logit OR (95 % CI) |
|---|---|---|---|---|---|
| All | 22.3 % | 18.0 % | −0.9 pts | 0.53 | 1.01 (0.86–1.17) |
| Sunni | 9.4 % | 8.0 % | −1.4 pts | 0.17 | 0.83 (0.66–1.03) |
| Shia | 16.8 % | 12.7 % | +0.5 pts | 0.66 | 1.10 (0.93–1.31) |

The raw gap (22 % vs 18 %) is fully explained by **which surahs** nature verses sit in and how long
they are.

### By domain

None survives Holm correction at the strict level. Earth science leans lower (−5 pts, raw
p = 0.01, Holm 0.11). At the loose level, "mathematics/number" looks over-quoted (Holm 0.03),
but those ayahs are legal numbers: inheritance shares (4:176), Hajj days (2:196), the tenfold
reward (6:160). It is a law effect, not a nature effect.

### Frame inside nature ayahs

| Frame | Quoted (frame) | Quoted (other nature ayahs) | Matched diff. | Perm. p |
|---|---|---|---|---|
| Ruling, all collections | 33.9 % | 20.9 % | +3.6 pts | 0.34 |
| Appeal ("look"), all | 20.4 % | 22.5 % | −3.7 pts | 0.31 |
| Appeal, Sunni | 6.3 % | 9.8 % | −4.4 pts | 0.06 |
| Appeal, Sunni (loose) | 12.0 % | 17.7 % | −7.5 pts | 0.02 |

Ruling-framed nature verses are quoted much more in raw terms, but almost all of that comes
from the legal surahs being quoted a lot. Appeal verses lean lower in every row: a lead.

### The most-quoted nature ayahs (strict), read by hand

| Ayah | Quotes | What the ayah is doing | Function |
|---|---|---|---|
| 2:187 | 15 | Fasting nights: "until the white thread of dawn …" | Law / worship |
| 2:196 | 14 | Hajj and ʿUmrah rules | Law / worship |
| 99:7–8 | 11 each | "Whoever does an atom's weight of good …" | Judgement |
| 44:10 | 11 | "The day the sky brings a clear smoke" | Last Day |
| 11:114 | 11 | Prayer at the two ends of the day and part of the night | Worship |
| 4:176 | 11 | Inheritance (*kalāla*) | Law |
| 33:53, 33:51 | 10 each | Conduct in the Prophet's houses | Law / conduct |
| 3:7 | 10 | Clear and ambiguous verses; "hearts that swerve" | Reading the Qur'an |
| 2:184 | 10 | Fasting days and those excused | Law / worship |
| 3:169 | 9 | Martyrs are alive with their Lord | Unseen / afterlife |
| 24:6 | 9 | *Liʿān*: four testimonies | Law |
| 5:3 | 9 | Forbidden meats | Law |
| 31:34 | 8 | Knowledge of the Hour, rain, wombs | Unseen |
| 2:144 | 8 | Qibla: "turning of your face toward the sky" | Worship |
| 97:1 | 8 (all Shia) | Night of Decree | Worship |

**Not one of the top 20 is a "look at the sky/rain/plants" sign verse.** The nature word in
these verses is incidental to why the hadith needs them (dawn marks a fast, the sky is where
the Prophet looked before the qibla changed, an atom measures a deed).

## What this means (interpretation, careful)

* For the people who compiled hadith, nature verses were not a separate category. They quoted a
  verse when it was needed for a **ruling, a ritual or the Last Day**, and nature verses are
  quoted at the normal rate for their surah.
* The Qur'an's own heavy use of nature as an *argument* ("look at …", C3) has **little echo** in
  quotation. A likely reason: those verses persuade a doubter, while hadith mostly teaches
  believers what to do. This is a reading, not a test. Testing it needs a function label for
  each quotation (law / worship / creed / eschatology / virtue).
* Sunni and Shia collections agree on the overall null. Shia collections quote 97:1 (Night of
  Decree) where Sunni ones do not. That fits the place this surah has in Imami
  literature, but only one ayah shows it.

## Limits

* Quotation is detected by 5-gram matching on the consonant skeleton. Paraphrases and short
  quotes (under 5 words) are missed.
* Collections are uneven: Musnad Aḥmad and al-Kāfī dominate the counts. Per-report grades are
  not available, so weak and sound reports count the same.
* Within-surah comparison is conservative. It can hide a real effect if nature verses cluster
  in surahs the hadith rarely quotes.
* Explorations run: 2 levels × 3 tradition groups × (overall + 11 domains + 2 frames). Only the
  overall null and the hand-read top list are leaned on.

## Next steps

1. Fix the formula list in the hadith builder (64:1 dhikr phrase, *iqām aṣ-ṣalāh* phrase).
2. Label each strict quotation by function (a short review sheet, about 300 rows), then test
   "nature verses are quoted for law/eschatology, not for argument".
3. Pre-register the appeal → less quoted prediction before rebuilding with the fixed
   formula list.
