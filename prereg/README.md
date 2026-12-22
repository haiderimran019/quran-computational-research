# Pre-registrations

One file per question. Each is committed **before** its analysis code is run, so the git history
proves the order. A file states: hypothesis, data, test, controls, what counts as "no", and what the
author had already seen. Files are never edited after the run; changes go in a dated
*Amendments* section at the end.

Earlier pre-registration (kept where it was frozen, because its commit hash is cited):
[docs/natural_world_preregistration.md](../docs/natural_world_preregistration.md).

## Phase 5 set (frozen before any Phase 6 code)

| File | Question | Main tests |
|---|---|---|
| [S1](S1_science_in_tafsir.md) | Is science in nature tafsir a modern invention? | H1a, H1b |
| [S2](S2_polysemy_nature.md) | Are nature words richer in meanings? | H2a, H2b |
| [S3](S3_modern_senses_old_books.md) | Are "scientific" senses in the early books? | H3a, H3b |
| [S4](S4_can_old_predict_new.md) | Are nature verses less settled? | H4 |
| [S5](S5_urdu_keeps_arabic.md) | Does Urdu keep many-sensed Arabic words? | H5 |

**Shared rules.** Eight main tests, corrected together with Holm's method at 0.05 ("adjusted p"). Seed 20261220. Everything else is labelled
exploratory. Word lists are in `lists/`, verse groups in `src/kg/study_sets.py`; both are frozen too. A bug fix is allowed only if logged under
*Amendments* with the before and after result.

## Amendments (Phase 6)

| Study | Change | Why | Before -> after |
|---|---|---|---|
| S2, S3, S4 | Qur'an words are now searched in modern as well as Uthmanic spelling (`src/kg/spelling.py`) | Tafsirs write لواقح, our word table لوقح, so uses were missed | S3 H3b 72.4% -> 86.2% (chance 36.7% -> 38.8%), p unchanged at 0.0002. S2 poetry control rho 0.284 -> 0.287. S4: fixed before any result was seen |

Choices the registrations left open, made before the results were seen:
- S1/S4: the word table keeps the basmala at the head of 112 surahs, so those first verses count four words too long.
- S2: if a root has several chapters in a wujuh book, their sense counts are averaged. Poetry has no root labels, so only word forms known from the Qur'an are counted.
- S3: the root word itself cannot count as its own explanation.
- S4: an entry covering 2-3 verses is scored on its first verse. Verses with under 20 words of early tafsir are left out. The equal-length control uses 100 query and 300 pool words.

Added **after** seeing results, so exploratory: S1 without the word الحكماء (it often means "wise men").
