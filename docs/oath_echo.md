# D11: Do the things the Qur'an swears by come back later in the surah? (exploratory)

Question 7 (oaths). **Exploratory, not pre-registered.** Code: `src/exploratory/oath_echo.py`.
Output: `results/exploratory/oath_echo/`. Runs in about 2 seconds.

## Why ask

The two classical books on Qur'anic oaths, Ibn al-Qayyim's *al-Tibyān fī aqsām al-Qur'ān* and
al-Farāhī's *Imʿān fī aqsām al-Qur'ān*, read what is sworn by (*al-muqsam bihi*) as **evidence chosen
for the claim that follows** (*jawāb*). If that is right, the oath should be tied to its own
surah's content. The simplest trace of that tie is the oath words coming back later in the
surah. Nobody seems to have tested this with counts.

## Test

* 27 surahs with a divine oath (from the oath detector). Oaths by *Allāh* or *rabb* are dropped.
* **Echo** = the share of the root tokens in the rest of the surah (outside the oath ayahs) that
  belong to the sworn-by roots.
* **Swap permutation (20,000):** each surah keeps its text, and the sets of sworn-by roots are
  shuffled between surahs. If oaths fit their own surah, own-surah echo beats swapped echo.
  This compares oath surahs only with each other, so style and length are controlled.
* Same test on the answer ayah alone, and a **semantic version**: cosine between the oath block
  and the rest of the surah in the lemma-LSA space (32 dimensions).

## Results

| Test | Surahs | Own | Swapped | Ratio | p (one-sided) |
|---|---|---|---|---|---|
| Root echo, rest of surah | 25 | 0.65 % | 0.62 % | 1.04 | 0.43 |
| … nature oaths only | 13 | 0.72 % | 0.73 % | 0.98 | 0.49 |
| … other oaths | 12 | 0.57 % | 0.52 % | 1.10 | 0.39 |
| Root echo, answer ayah | 22 | 0 hits | 0.86 expected | – | 0.39 (lower tail) |
| Semantic (LSA cosine) | 25 | 0.187 | 0.156 | 1.20 | 0.11 |

**The sworn-by words do not come back.** In 16 of 27 surahs the rest of the surah never uses
a sworn-by root again: dawn, night, the fig and the olive, the pen, the stars. The answer ayah
never repeats the oath word (0 hits, close to the 0.9 expected by chance). The semantic version
leans toward a link (ratio 1.2) but does not reach significance with 25 surahs.

Exceptions with strong echo: 85 (al-Burūj: *shāhid* / *shahīd* recurs), 86 (al-Ṭāriq: sky and
earth return in 86:11–12, which is a second oath), 56 (*al-wāqiʿa* recurs as the event).

## What it means

* If the classical reading is right, the link between oath and answer is **conceptual, not
  verbal**. The oath is a separate witness that is used once and not repeated. That is in fact
  what al-Farāhī says: the sworn-by thing is a *dalīl*, a proof by analogy (night and day for
  differing human efforts in 92:1–4), not a keyword.
* Testing the conceptual link needs meaning labels: the answer's theme (Judgement is real /
  the Prophet is truthful / the human condition) and the kind of thing sworn by (time /
  sky / earth / angels-winds). With 27 surahs a human can label this in an hour. It could be
  pre-registered.

## Limits

27 surahs is small. Roots miss synonyms, so the LSA version is the fairer test and it is
underpowered. The detector does not mark *wa-l-ʿādiyāt*, *wa-l-mursalāt*, *wa-dh-dhāriyāt* as
nature (they are read as horses/winds/angels depending on the tafsir).
