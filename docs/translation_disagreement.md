# D13: Where do translators disagree most? A difficulty map (exploratory)

**Exploratory, not pre-registered.** Code: `src/exploratory/translation_disagreement.py`.
Output: `results/exploratory/translation_disagreement/` (per-ayah score for all 6,236 ayahs).
Texts are in `data/restricted/translations/` and not committed. Runs in about 5 seconds.

## Idea

When 24 translators render the same Arabic, how much do their word choices overlap? Low overlap
means the Arabic leaves room: rare words, ambiguity or theological choices. This gives every ayah
a **disagreement score**. As far as I know, no one has published such a map for the whole Qur'an.

* 24 English translations from 1930 on (Pickthall to Khattab). The archaic 18th–19th-century
  ones are left out so old English does not count as disagreement.
* Each rendering becomes a set of content words: lower case, bracketed additions removed, stop
  words removed, crude stemming.
* Disagreement = 1 − mean pairwise Jaccard overlap (276 pairs per ayah).
* **Difficulty** = disagreement left after removing surah and verse length (OLS residual).

## Does the score measure what it should?

The hardest ayahs overall are the ones Qur'an scholars know as lexically hard:

| Ayah | Why it is known to be hard |
|---|---|
| 106:1 *li-īlāfi Quraysh* | meaning of *īlāf* disputed since the early commentators |
| 53:6 *dhū mirra* | "strength", "soundness", "beauty"? |
| 75:27 *man rāq* | "who is the healer?" or "who will carry him up?" |
| 77:4 *fa-l-fāriqāti farqā* | who or what "separates"? |
| 109:1 *yā ayyuhā l-kāfirūn* | the theological word: disbelievers / unbelievers / deniers / rejecters of truth |

The most stable ayahs are short, concrete ones (80:35 "his mother and his father", 85:2 "the
promised day"). So the score tracks real difficulty.

## Results

**Nature verses are the most translatable layer of the Qur'an.** Within the same surah and at the same
length, nature ayahs have *lower* disagreement than other ayahs (−0.054, 95 % CI −0.062 to −0.046,
surah-clustered SE, p < 10⁻¹⁵). This holds in every one of 11 nature domains (all Holm p < 0.01).

| Domain | Effect on disagreement |
|---|---|
| Cosmology / astronomy | −0.091 (most stable) |
| Time cycles | −0.079 |
| Biology (general) | −0.077 |
| Earth science | −0.059 |
| Human biology | −0.029 |
| Zoology | −0.021 (least stable) |

Concepts (mean difficulty residual, at least 8 ayahs): **moon** (−0.14), east/west, sun, clay and
sky are the most agreed-on. **Sperm-drop (*nuṭfa*)** is the *hardest* nature concept (+0.05),
followed by crops, sight, cattle and hearing.

Hardest nature ayahs: 44:26 *wa-zurūʿin wa-maqāmin karīm*, 53:17 (the gaze "did not swerve"),
89:10 *dhī l-awtād* (Pharaoh "of the stakes": tent pegs, pyramids, armies?), 55:9 (the balance),
23:13 (*nuṭfa* in a "firm lodging").

## Link to D12 (science drift)

The 19 contested verses from D12 are a little harder than an average nature verse (mean
residual −0.010 vs −0.035; 14 % of random sets of 19 nature ayahs are as hard). The embryology
verses stand out: 23:13 (+0.16), 75:37–38 (+0.11 each), and 51:47 *mūsiʿūn* (+0.14). Where modern
science readings entered, translators also spread apart. That fits D12, but the overlap is small
and needs a planned test.

## What it means

* The Qur'an's natural world is said in **concrete, shared vocabulary**: sun, moon, sky, water.
  Translators across a century agree on it. The disagreement sits in theological and moral
  vocabulary, and in rare words.
* So when a nature verse *is* contested (*nuṭfa*, *ʿalaqa*, *mūsiʿūn*), the disagreement is an
  exception, and usually a modern one.
* For the paper: disagreement is a **cheap, reproducible ambiguity measure**. It can serve as a
  control variable ("is this effect just about hard verses?") in other tests.

## Limits

* Jaccard on short verses is noisy. Two-word ayahs swing to the extremes, which is why length is
  controlled.
* Crude stemming and a fixed stop list. Synonyms (sky/heaven) count as disagreement, so concrete
  words with one standard English equivalent are favoured. That is part of the finding and part
  of the method.
* English only. One translator's revisions are not tracked.
