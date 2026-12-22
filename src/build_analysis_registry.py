"""Build a provenance-first registry for result datasets and analysis scripts."""

import hashlib
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CATALOG_JSON = ROOT / "docs" / "feature_catalog.json"
REGISTRY_JSON = ROOT / "docs" / "analysis_registry.json"
REGISTRY_MARKDOWN = ROOT / "docs" / "analysis_registry.md"

CONTINUITY_FEATURES = [
    "mean_letters",
    "mean_words",
    "median_letters",
    "median_words",
    "mean_letters_per_word",
    "std_letters",
    "std_words",
]

FAMILY_DESIGNS = {
    "src/exploratory/ml_scout_style_benchmark.py": {
        "analysis_question": (
            "EXPLORATORY sanity benchmark: can style-only features (POS shares, verb aspect/voice, "
            "person/number, rhyme class, ayah length) recover the traditional surah-level "
            "Meccan/Medinan label clearly above chance? Failure would flag a data problem."
        ),
        "tested_variants": {
            "feature_sets": ["length_only", "style_no_length", "style_full"],
            "sensitivity": "style_full without the PN and INL POS shares (near-lexical), --sensitivity",
            "units": ["surah (114 rows)", "ayah rows, StratifiedGroupKFold by surah, scored per surah"],
            "classifier": "standardised L2 logistic regression, C=0.1, balanced classes",
            "cv": "5 folds x 20 repeats",
            "seed": 20261128,
        },
        "null_model": (
            "Labels shuffled across surahs (1000 shuffles for surah models, 200 for ayah models), "
            "one CV run per shuffle; criterion fixed in advance: AUC > null p95 and p < 0.01."
        ),
        "dependence_assumption": "Ayahs within a surah are dependent; folds and shuffles operate on whole surahs.",
        "effect_estimates": ["surah-level ROC AUC", "balanced accuracy", "ayah-level ROC AUC"],
        "confidence_intervals": "SD over CV repeats only.",
        "multiplicity_scope": "Six model rows plus two sensitivity rows; descriptive sanity check, no correction.",
        "selection_and_normalization": (
            "No lemma, root, LSA, trigram, nature-lexicon or Task 2 features; no mushaf position or "
            "surah size. Only aggregate metrics are written (no per-surah or per-ayah predictions)."
        ),
        "review_status": "exploratory (not pre-registered); data-quality sanity check",
    },
    "src/exploratory/closing_formulas.py": {
        "analysis_question": (
            'EXPLORATORY (A1, Q1; context for Q3/Q5): rule-based detection of verse/passage-closing formulas from QAC v0.4 tags, with a heuristic range of preceding ayahs each formula plausibly closes.'
        ),
        "tested_variants": {'rule_families': 21, 'closing_range': 'back to latest of previous formula, ruku start, rhyme-family change; cap 5 ayahs (sensitivity caps 1/3/5/7/10/none)', 'validation_seeds': [20261128, 20261129]},
        "null_model": 'None (detection, not inference).',
        "dependence_assumption": 'Not applicable.',
        "effect_estimates": ['counts by formula type and verb', 'LLM-judged precision and in-pool recall with Wilson 95% intervals'],
        "confidence_intervals": "None, except Wilson intervals where stated.",
        "multiplicity_scope": "None; descriptive, no tests.",
        "selection_and_normalization": (
            'Detection uses QAC prefixes, lemma, POS, aspect, PGN only. Atlas read with an explicit safe column list. No revelation period or order read.'
        ),
        "review_status": 'exploratory (not pre-registered); precision/recall LLM-judged, human check pending',
    },
    "src/exploratory/oath_detector.py": {
        "analysis_question": (
            "EXPLORATORY (A2, Q7; Q8): oath series detection that repairs QAC's first-waw-only w:P tagging, separates oaths in the divine voice from oaths by people, and lists every disagreement with QAC."
        ),
        "tested_variants": {'openers': 'w:P, ta-llahi, (fa-)la uqsimu, wa-rabbi, la-amru, aqsama/halafa verbs, surah-opening wa- + genitive', 'MAX_GAP': 2, 'REOPEN_WINDOW': 5},
        "null_model": 'None (detection).',
        "dependence_assumption": 'Not applicable.',
        "effect_estimates": ['series and object counts by type and speaker', 'QAC disagreement counts'],
        "confidence_intervals": "None, except Wilson intervals where stated.",
        "multiplicity_scope": "None; descriptive, no tests.",
        "selection_and_normalization": (
            'Reads QAC morphology and the strict nature lexicon only. Speaker attribution is heuristic. No revelation period or order read.'
        ),
        "review_status": 'exploratory (not pre-registered); every series AI-checked, QAC disagreements await human judgement',
    },
    "src/exploratory/passage_segmentation.py": {
        "analysis_question": (
            'EXPLORATORY BASELINE (A3, Q1/Q8; Q3/Q5/Q9): segmentation of each surah into passages from sustained rhyme changes, ruku starts (Tanzil metadata, editorial), closing-formula ends and oath-series starts.'
        ),
        "tested_variants": {'variants': ['rhyme_only', 'ruku_only', 'rhyme_plus_ruku', 'full'], 'k': [2, 3, 5], 'm': [2, 3, 5]},
        "null_model": 'None; agreement between variants only (no gold standard).',
        "dependence_assumption": 'Boundaries pooled over surahs.',
        "effect_estimates": ['boundary precision/recall/F1 exact and +-1', 'Pk', 'WindowDiff'],
        "confidence_intervals": "None, except Wilson intervals where stated.",
        "multiplicity_scope": "None; descriptive, no tests.",
        "selection_and_normalization": (
            'Atlas read with surah, ayah, rhy_rhyme_class, ruku_global_start only. No nature words, no revelation period or order.'
        ),
        "review_status": 'exploratory baseline (not pre-registered); k/m conventions need human review',
    },
    "src/exploratory/verb_class_candidates.py": {
        "analysis_question": (
            'EXPLORATORY CANDIDATES (A4, Q2/Q4; feeds Step 8): QAC verbs within a +-5-word window of strict nature-lexicon words, counted per lemma with aspect and person shares, with LLM-proposed verb classes for human approval.'
        ),
        "tested_variants": {'window_k': 5, 'min_window_count': 5, 'classes': ['create', 'send_down', 'bring_forth', 'sustain_provide', 'subjugate', 'destroy_punish', 'praise_prostrate', 'revive_give_life', 'move_flow', 'other']},
        "null_model": 'None (candidate list).',
        "dependence_assumption": 'Not applicable.',
        "effect_estimates": ['counts per lemma', 'aspect and person shares'],
        "confidence_intervals": "None, except Wilson intervals where stated.",
        "multiplicity_scope": "None; descriptive, no tests.",
        "selection_and_normalization": (
            'Strict lexicon (gloss-dependent entries excluded). Classes and glosses are LLM proposals; QAC v0.4 has no glosses. No revelation period or order read.'
        ),
        "review_status": 'candidate list awaiting human approval (not pre-registered)',
    },
    "src/exploratory/nature_discovery.py": {
        "analysis_question": (
            'EXPLORATORY (D1-D7; Q8, Q3, Q6, Q1): order of co-occurring nature concepts, cross-linguistic ordering tendencies in noun binomials (D5), semantic ordering constraints with blind lemma coding (D6), pair-level relations (earlier/cause/greater first) with blind pair coding (D7), divine person (1P/3MS) of action verbs, singular/plural tone of nature nouns, and whether nature content predicts the closing-formula verb beyond the frame.'
        ),
        "tested_variants": {'D1': 'pair binomial + surah sign test; linearity and 3-cycle null (within-ayah order shuffle); Bradley-Terry ranking; post hoc earth-first vs lakum', 'D2': 'switch-rate Fisher; within-ayah person-label permutation; lemma binomial scan with relative-clause sensitivity', 'D3': 'Task 2 cue lists (planned), +-1 ayah window, extended lists (not independent)', 'D4': 'surah-grouped 5-fold logistic regression, frame vs frame+content, content shuffled within frame type', 'D5': 'type-level exact binomial per constraint (short/frequent/masculine/singular first), BH over 4; token-level type bootstrap; GroupKFold logistic AUC with type-level label-flip null (spec committed before running)', 'D6': 'type-level exact binomial for animate/concrete/positive first, BH over 3; WordNet class plus blind LLM lemma coding (valence, vertical, class re-check added after run); types<5 sensitivity; token bootstrap; GroupKFold AUC form+semantic', 'D7': 'type-level exact binomial for earlier/cause/greater first on consensus of two blind LLM pair coders, BH over 3; kappa rule (<0.4 unreliable); Quranic-order guesser as memorisation probe; single-token, guess-unknown, single-coder, token-bootstrap sensitivities; post hoc v2 head-gloss recheck after a gloss leak was found'},
        "null_model": 'Within-ayah shuffles of concept order (D1) and of person labels (D2); content shuffled within formula type (D4); binomial/Fisher otherwise.',
        "dependence_assumption": 'Ayah instances are not independent (stock phrases repeat); D1 adds a surah-level sign test; D4 folds are whole surahs.',
        "effect_estimates": ['share in usual order', 'majority agreement', 'Bradley-Terry strength', 'Fisher odds ratios', '1P shares', 'CV log-loss and accuracy'],
        "confidence_intervals": "D5/D6/D7 token shares: type bootstrap 95 % CIs; otherwise permutation and exact p values.",
        "multiplicity_scope": "BH within each table (pairs; lemmas; nouns per cue variant; enrichment cells). No correction across tables.",
        "selection_and_normalization": (
            'Strict lexicon (gloss-dependent entries excluded). Verb classes from the A4 candidate list. 3MS referent not resolved. Post hoc tests are labelled in the outputs and in docs/nature_discovery.md. No revelation period or order read.'
        ),
        "review_status": 'exploratory (not pre-registered); several tests post hoc; 3MS referent check pending',
    },
    "src/confirmatory/natural_world_period.py": {
        "analysis_question": (
            'CONFIRMATORY (pre-registered, docs/natural_world_preregistration.md, frozen f6897f8): Madani vs Makki surahs within ayah-length deciles: C1 share of nature ayahs (OR < 1), C2 ruling frame among nature ayahs (OR > 1), C3 appeal to observation among nature ayahs (OR < 1); secondary S1-S4. The _scrambled outputs are a development run on random labels, not a result.'
        ),
        "tested_variants": {'primary': 'C1-C3, CMH OR within length deciles', 'sensitivity': 'exceptions applied, exact length, non-narrative, leave one surah out, without sky/earth-only, surah-level van Elteren, full lexicon (not run)', 'secondary': 'S1 Spearman trend in Makki surahs (Noldeke as sensitivity), S2 nature oaths, S3 D8 aspect effect by period, S4 equivalence of pair order'},
        "null_model": 'Period labels permuted across the 114 surahs (28 Madani kept); within length tertiles for the surah-level version.',
        "dependence_assumption": 'Ayahs share their surah label, so labels are permuted and resampled at surah level.',
        "effect_estimates": ['CMH odds ratio', 'difference in log OR', 'difference in share', 'Spearman rho', 'stratified AUC'],
        "confidence_intervals": "Bootstrap of surahs drawn separately within Makki and Madani (2,000): 95 % for C1-C3, 90 % for the S4 equivalence.",
        "multiplicity_scope": "Holm over C1-C3; Holm over S1-S3; S4 decided by its equivalence CI; sensitivities not decisive.",
        "selection_and_normalization": (
            'Strict lexicon only. Inputs checked against hashes frozen in the pre-registration before the real labels are read. Default run uses scrambled labels and opens no revelation file.'
        ),
        "review_status": 'pre-registered (frozen f6897f8); real run done once (d06c996): C1-C3 confirmed, S1 reversed',
    },
    "src/kg/studies/s1_displacement.py": {
        "analysis_question": "PRE-REGISTERED (S1): do modern tafsirs name early authorities relatively less at nature verses?",
        "tested_variants": {"planned": "prereg/S1_displacement.md"},
        "null_model": "Modern/older label shuffled across works.",
        "dependence_assumption": "The tafsir work is the unit.",
        "effect_estimates": ["difference in mean Poisson slope"],
        "confidence_intervals": "Bootstrap over works, 95 %.",
        "multiplicity_scope": "One main test per study; Holm over the five main tests S1-S5.",
        "selection_and_normalization": "See the pre-registration. No revelation period or order read.",
        "review_status": "pre-registered (83de009), run once: not supported",
    },
    "src/kg/studies/s4_common_ground.py": {
        "analysis_question": "PRE-REGISTERED (S4): is the Sunni-Shii wording gap smaller at nature verses?",
        "tested_variants": {"planned": "prereg/S4_common_ground.md"},
        "null_model": "School label shuffled across works.",
        "dependence_assumption": "Pairs of works share works, so whole works are shuffled and redrawn.",
        "effect_estimates": ["difference in cosine distance"],
        "confidence_intervals": "Bootstrap over works, 95 %.",
        "multiplicity_scope": "One main test per study; Holm over the five main tests S1-S5.",
        "selection_and_normalization": "See the pre-registration. No revelation period or order read.",
        "review_status": "pre-registered (83de009), run once: not supported",
    },
    "src/kg/studies/s5_urdu_retention.py": {
        "analysis_question": "PRE-REGISTERED (S5): do Urdu translators keep the Arabic root more when it has more listed senses?",
        "tested_variants": {"planned": "prereg/S5_urdu_retention.md"},
        "null_model": "Residual ranks shuffled across roots.",
        "dependence_assumption": "The root is the unit.",
        "effect_estimates": ["partial rank correlation"],
        "confidence_intervals": "Bootstrap over roots, 95 %.",
        "multiplicity_scope": "One main test per study; Holm over the five main tests S1-S5.",
        "selection_and_normalization": "See the pre-registration. No revelation period or order read.",
        "review_status": "pre-registered (83de009), run once: not supported",
    },
    "src/exploratory/open_meaning.py": {
        "analysis_question": (
            "EXPLORATORY (D10): are some ayahs more open to several readings (recorded alternatives, translator spread), and does an ayah's closest root parallel contain the words commentators add to it?"
        ),
        "tested_variants": {"planned": "H16-H20 (docs/open_meaning.md)", "corrected": "H19c, H19n, H20c, post hoc after the placebo showed the planned score is biased", "replication": "al-Jalalayn", "calibration": "commentary swapped for that of other ayahs"},
        "null_model": "Labels shuffled within surah x length decile (H16-H18, H20); whole-surah sign flips (H19); placebo commentary (corrected tests).",
        "dependence_assumption": "Ayahs cluster in surahs; sign flips and bootstrap are by surah.",
        "effect_estimates": ["stratified mean difference", "CMH odds ratio", "gain over control ayahs"],
        "confidence_intervals": "Surah bootstrap 95 % CI (2,000).",
        "multiplicity_scope": "Benjamini-Hochberg over five planned tests; Holm over three corrected tests; others not decisive.",
        "selection_and_normalization": (
            "English translations and tafsir; light stemming. No revelation period or order read. No commentary text in outputs."
        ),
        "review_status": "exploratory; planned H19 and H20 withdrawn as biased; no supported result",
    },
    "src/exploratory/citation_network.py": {
        "analysis_question": (
            "EXPLORATORY (D11): how does Ibn Kathir explain the Qur'an by the Qur'an? Verified citations between ayahs as a network."
        ),
        "tested_variants": {"planned": "N1-N5 (docs/citation_network.md)", "post_hoc": "N3 split by whether the explained passage mentions nature", "descriptive": "link recovery by three similarity methods, most cited ayahs, ayahs cited together"},
        "null_model": "Same-length ayahs (N1); length-rate redraw (N2); labels shuffled within surah x length (N3); targets shuffled across arrows (N4); citing ayahs shuffled within work (N5).",
        "dependence_assumption": "Arrows cluster in passages and surahs: N1 flips whole surahs, N3 has a surah bootstrap; N2, N4 and N5 treat arrows or references as exchangeable.",
        "effect_estimates": ["mean percentile", "share difference", "CMH odds ratio", "ratio to null"],
        "confidence_intervals": "Surah bootstrap 95 % CI (2,000) for N1 and N3.",
        "multiplicity_scope": "Holm over five planned tests; others not decisive.",
        "selection_and_normalization": (
            "Only citations whose quoted Arabic matches the cited ayah (94.7 %); own-passage citations dropped. Urdu edition with editor-added labels. No revelation period or order read."
        ),
        "review_status": "exploratory (planned in writing before running, not pre-registered)",
    },
    "src/exploratory/nature_questions.py": {
        "analysis_question": (
            'EXPLORATORY (D9; Q5): within the same surah and ayah-length decile, are ayahs with a strict nature mention more often questions (H13), more often negated "have you not" questions among questions (H14), and more often with a verb of seeing (H15)? Spec committed (27d0879) before any code ran.'
        ),
        "tested_variants": {'H13': 'question (A:INTG+ or INTG stem), strata surah x length decile', 'H14': 'negated question among question ayahs, strata surah', 'H15': "verb ra'aA / n~aZara / >aboSara, strata surah x length decile", 'confound': 'strata x narrative (Task 2 cue) for H13, H15', 'sensitivity': 'H13 exact length, without sky/earth-only, without human-biology-only, prefix only, non-narrative only; H14 surah x length', 'descriptive': 'per lexicon domain OR (2,000 permutations, uncorrected); question forms; question-before-mention share'},
        "null_model": 'Nature labels shuffled within stratum.',
        "dependence_assumption": 'Ayahs cluster in surahs; strata are within surah, and a surah-resampling bootstrap CI is reported for the planned tests and confound checks.',
        "effect_estimates": ['CMH odds ratio', 'outcome shares in nature and other ayahs'],
        "confidence_intervals": "Surah bootstrap 95 % CI (2,000 resamples) for the planned tests and confound checks.",
        "multiplicity_scope": "Benjamini-Hochberg over the three planned tests; sensitivities and domain rows reported without correction and not decisive.",
        "selection_and_normalization": (
            'Strict mention table (data/processed/natural_world_mentions.csv). Questions found by form; rhetorical vs genuine not separated. No revelation period or order read.'
        ),
        "review_status": 'exploratory (not pre-registered); planned tests specified before running',
    },
    "src/exploratory/period_second_classification.py": {
        "analysis_question": (
            'EXPLORATORY, POST HOC: do the pre-registered C1-C3 keep their direction under a second Makki/Madani classification (Noldeke via Robinson 2003; ranks 91-114 Madani)? Spec docs/paper/second_classification_check.md written before the script; not part of the pre-registration and cannot change its verdicts.'
        ),
        "tested_variants": {'C1-C3': 'frozen confirmatory code, only the surah labels changed (24 Madani)', 'surah_level': 'stratified AUC (f), length tertiles'},
        "null_model": 'Surah-label permutation (10,000), 24 Madani labels across 114 surahs.',
        "dependence_assumption": 'Labels belong to surahs; permutation and bootstrap are at surah level.',
        "effect_estimates": ['CMH odds ratio within length deciles', 'stratified surah-level AUC'],
        "confidence_intervals": "Surah bootstrap 95 % CI (2,000), stratified by period.",
        "multiplicity_scope": "Holm over C1-C3 as in the pre-registration; descriptive here.",
        "selection_and_normalization": (
            'Strict mention table; the same ayah variables as the confirmatory module. Noldeke ranks are an interim secondary transcription.'
        ),
        "review_status": 'exploratory (post hoc robustness check of a pre-registered result)',
    },
    "src/exploratory/verb_aspect.py": {
        "analysis_question": (
            'EXPLORATORY (D8; Q2): within the same verb lemma, is the imperfect (vs perfect) more frequent within 5 words of a strict nature mention than elsewhere? Spec committed (a741477) before any code ran. Per-class contrasts (A4 classes) descriptive only.'
        ),
        "tested_variants": {'H12': 'CMH odds ratio stratified by lemma, two-sided within-lemma label permutation (10,000), surah bootstrap CI', 'confound': 'strata lemma x narrative (Task 2 cue)', 'sensitivity': 'window 2 and 10, ayah level, indicative imperfects only, verbs not themselves mentions, active only, 3rd person only', 'descriptive': 'per A4 class within-lemma OR (2,000 permutations, uncorrected); lemma shifts with >= 10 tokens each side'},
        "null_model": 'Near/far labels shuffled within lemma.',
        "dependence_assumption": 'Tokens cluster in ayahs and surahs; the within-lemma permutation ignores this, so a surah-resampling bootstrap CI is reported for the primary and confound tests.',
        "effect_estimates": ['CMH odds ratio', 'imperfect shares near and far'],
        "confidence_intervals": "Surah bootstrap 95 % CI (2,000 resamples) for the primary and confound tests.",
        "multiplicity_scope": "One primary test; sensitivities and class rows reported without correction and not decisive.",
        "selection_and_normalization": (
            'Strict mention table (data/processed/natural_world_mentions.csv). Verb classes are unreviewed A4 LLM proposals. Aspect is not tense (conditional perfects not separated). No revelation period or order read.'
        ),
        "review_status": 'exploratory (not pre-registered); primary test planned before running',
    },
    "src/exploratory/data_gap_facts.py": {
        "analysis_question": (
            "EXPLORATORY inventory for docs/data_gap_report.md: counts of what existing data can and "
            "cannot support for each of the nine research questions. Not a finding."
        ),
        "tested_variants": {"unit": "counts over QAC morphology, strict nature ayahs and the hadith layer"},
        "null_model": "None (inventory counts; no inference).",
        "dependence_assumption": "Not applicable.",
        "effect_estimates": ["counts"],
        "confidence_intervals": "None.",
        "multiplicity_scope": "None; no tests.",
        "selection_and_normalization": (
            "Strict nature ayahs read from Task 2 (surah, ayah only). No revelation period or order is read."
        ),
        "review_status": "exploratory (not pre-registered); inventory",
    },
    "src/exploratory/ml_scout_categories.py": {
        "analysis_question": (
            "EXPLORATORY data-gap scouting: cluster nature ayahs by framing tokens (nature-word stems "
            "removed) and compare clusters with cue proxies for the planned rhetorical_function "
            "categories, to suggest missing or redundant annotation categories. Not a finding."
        ),
        "tested_variants": {
            "unit": "ayahs with >= 1 strict lexicon match (gloss-dependent entries excluded)",
            "features": "TF-IDF over QAC lemma/POS/aspect/PGN of non-nature words + prefixes/suffixes of all words; LSA 100",
            "clustering": "k-means, k 4..15; primary = most stable k, secondary = most stable k >= 6 (rule added after seeing k=4)",
            "seed": 20261128,
        },
        "null_model": "Diagnostic only: NMI between clusters and single-cue function vs 1000 cluster-label permutations.",
        "dependence_assumption": "Not an inferential analysis; adjacent ayahs are not independent.",
        "effect_estimates": ["cue lift per cluster", "NMI"],
        "confidence_intervals": "None.",
        "multiplicity_scope": "Not applicable (no hypothesis tests about the Quran).",
        "selection_and_normalization": (
            "No revelation period/order, restricted data, review labels or gloss text are read. "
            "Cue lists are proxies fixed in the builder, not annotations."
        ),
        "review_status": "exploratory (not pre-registered); data-gap scouting",
    },
    "src/exploratory/ml_scout_lexicon_gaps.py": {
        "analysis_question": (
            "EXPLORATORY data-gap scouting: which QAC roots sit near the nature lexicon in an "
            "in-corpus co-occurrence embedding but are missing from it? Produces a review list "
            "for lexicon Step 8; not a finding."
        ),
        "tested_variants": {
            "embedding": "PPMI (context smoothing 0.75) + truncated SVD, 100 dims, window +/-5 root-bearing words within a surah",
            "min_root_frequency": 5,
            "ranking": "mean CSLS to 5 nearest lexicon roots (raw cosine kept as a column; raw cosine was tried first and dropped for hubness)",
            "candidates": 150,
            "seed": 20261128,
        },
        "null_model": (
            "Embedding diagnostic only: leave-one-out 5-NN domain accuracy among lexicon roots vs "
            "1000 domain-label permutations; hold-out recall of lexicon roots vs random ranking."
        ),
        "dependence_assumption": "Not an inferential analysis; co-occurrences are not independent.",
        "effect_estimates": ["kNN domain accuracy", "hold-out recall at 50 and 150"],
        "confidence_intervals": "None.",
        "multiplicity_scope": "Not applicable (no hypothesis tests about the Quran).",
        "selection_and_normalization": (
            "No revelation period/order, restricted data, review labels or gloss text are read. "
            "Roots with < 5 occurrences are excluded and listed as a gap."
        ),
        "review_status": "exploratory (not pre-registered); data-gap scouting",
    },
    "src/test_continuity_detrending_robustness.py": {
        "analysis_question": "Assess lag-1 correlation in surah-level feature residuals across polynomial detrending degrees.",
        "tested_variants": {
            "features": CONTINUITY_FEATURES,
            "polynomial_degrees": [1, 2, 3, 4],
            "surahs": 114,
            "permutations_per_test": 10000,
            "seed": 42,
        },
        "null_model": (
            "For each feature and degree, randomly permute the fitted residuals "
            "over the 114 sorted surah positions and compare the absolute lag-1 "
            "correlation; the Monte Carlo p-value uses (extreme + 1)/(N + 1)."
        ),
        "dependence_assumption": (
            "Residual values are treated as exchangeable. Permuting individual "
            "residuals does not preserve serial dependence, and the script gives "
            "no justification for exchangeability."
        ),
        "effect_estimates": [
            "Pearson lag-1 correlation of detrended residuals",
            "Permutation-null mean and standard deviation",
        ],
        "confidence_intervals": "None computed or reported by the script.",
        "multiplicity_scope": (
            "Benjamini-Hochberg adjustment across all feature-by-degree rows in "
            "this output (7 x 4 = 28 tests); no project-wide adjustment."
        ),
        "selection_and_normalization": (
            "Seven named surah summaries and four polynomial degrees are fixed in "
            "the script. No preregistered selection rule or additional length "
            "normalization is recorded."
        ),
        "review_status": "static-method-review",
    },
    "src/est_block_permutation_continuity.py": {
        "analysis_question": "Assess cubic-detrended lag-1 continuity under block-permuted surah residuals.",
        "tested_variants": {
            "features": CONTINUITY_FEATURES,
            "polynomial_degree": 3,
            "block_sizes": [2, 3, 4, 5, 6],
            "surahs": 114,
            "permutations_per_test": 10000,
            "seed": 42,
        },
        "null_model": (
            "Cubic-detrended residuals are split into consecutive blocks, including "
            "a potentially shorter final block; blocks are permuted and lag-1 "
            "correlation is recomputed with a plus-one Monte Carlo p-value."
        ),
        "dependence_assumption": (
            "Assumes exchangeable blocks of each selected size. Reordering creates "
            "new block-boundary adjacencies, and the final partial block is "
            "permuted as if comparable; neither issue is resolved by the script."
        ),
        "effect_estimates": [
            "Observed Pearson lag-1 correlation of cubic-detrended residuals",
            "Permutation-null mean and standard deviation",
        ],
        "confidence_intervals": "None computed or reported by the script.",
        "multiplicity_scope": (
            "Benjamini-Hochberg adjustment across all feature-by-block-size rows "
            "in this output (7 x 5 = 35 tests); no project-wide adjustment."
        ),
        "selection_and_normalization": (
            "Seven named surah summaries and block sizes 2 through 6 are fixed in "
            "the script. No preregistration or further length normalization is recorded."
        ),
        "review_status": "static-method-review",
    },
    "src/test_detrended_surah_continuity.py": {
        "analysis_question": "Assess lag-1 correlation in cubic-detrended surah-level feature residuals.",
        "tested_variants": {
            "features": CONTINUITY_FEATURES,
            "polynomial_degree": 3,
            "surahs": 114,
            "permutations_per_test": 10000,
            "seed": 42,
        },
        "null_model": (
            "For each feature, randomly permute the fitted cubic residuals across "
            "sorted surah positions and compare absolute lag-1 correlation using "
            "a plus-one Monte Carlo p-value."
        ),
        "dependence_assumption": (
            "Treats individual residuals as exchangeable; serial dependence is "
            "not preserved and no exchangeability justification is supplied."
        ),
        "effect_estimates": [
            "Raw and detrended Pearson lag-1 correlations",
            "Permutation-null mean and standard deviation",
        ],
        "confidence_intervals": "None computed or reported by the script.",
        "multiplicity_scope": (
            "Benjamini-Hochberg adjustment across the seven feature p-values in "
            "this output; no project-wide adjustment."
        ),
        "selection_and_normalization": (
            "Seven named surah summaries are fixed in the script. No "
            "preregistration or additional length normalization is recorded."
        ),
        "review_status": "static-method-review",
    },
    "src/test_surah_sequence_continuity.py": {
        "analysis_question": "Assess lag-1 correlation in seven un-detrended surah-level summaries.",
        "tested_variants": {
            "features": CONTINUITY_FEATURES,
            "surahs": 114,
            "permutations_per_test": 10000,
            "seed": 42,
        },
        "null_model": (
            "Independently permute the 114 feature values across sorted surah "
            "positions; compare absolute lag-1 correlation using a plus-one "
            "Monte Carlo p-value."
        ),
        "dependence_assumption": (
            "Treats surah values as exchangeable under the null; permutation "
            "does not preserve sequence dependence."
        ),
        "effect_estimates": [
            "Observed Pearson lag-1 correlation",
            "Permutation-null mean and standard deviation",
        ],
        "confidence_intervals": "None computed or reported by the script.",
        "multiplicity_scope": (
            "Benjamini-Hochberg adjustment across the seven feature p-values in "
            "this output; no project-wide adjustment."
        ),
        "selection_and_normalization": (
            "Seven named summaries are fixed in the script. Mean and median "
            "features are not length-normalized by the script; no preregistration "
            "is recorded."
        ),
        "review_status": "static-method-review",
    },
    "src/analyze_sequential_ayah_trends.py": {
        "analysis_question": "Estimate within-surah monotonic associations between ayah order and letter/word counts.",
        "tested_variants": {
            "measurements": ["letter_count", "word_count"],
            "minimum_ayahs_per_surah": 5,
            "method": "Spearman rank correlation",
        },
        "null_model": "Default SciPy Spearman test for zero rank association.",
        "dependence_assumption": (
            "The per-surah rank test does not model serial dependence among "
            "adjacent ayahs; no dependence adjustment is specified."
        ),
        "effect_estimates": ["Per-surah Spearman correlation"],
        "confidence_intervals": "None computed or reported by the script.",
        "multiplicity_scope": (
            "Benjamini-Hochberg adjustment separately across analyzed surahs for "
            "letter and word correlations; no correction across both measures or "
            "other related analyses."
        ),
        "selection_and_normalization": (
            "Surahs with at least five ayahs are included. The script analyzes "
            "the stored word_count field without re-deriving its denominator."
        ),
        "review_status": "static-method-review",
    },
    "src/validate_sequential_trends.py": {
        "analysis_question": "Compare per-surah Spearman and Kendall associations between ayah order and letter/word counts.",
        "tested_variants": {
            "measurements": ["letter_count", "word_count"],
            "methods": ["Spearman", "Kendall"],
            "minimum_ayahs_per_surah": [5, 20],
        },
        "null_model": "Default SciPy rank-correlation tests for zero association.",
        "dependence_assumption": (
            "The per-surah tests do not model serial dependence among adjacent "
            "ayahs; no dependence adjustment is specified."
        ),
        "effect_estimates": [
            "Per-surah Spearman and Kendall correlation statistics",
        ],
        "confidence_intervals": "None computed or reported by the script.",
        "multiplicity_scope": (
            "Benjamini-Hochberg adjustment separately for each measurement and "
            "method across eligible surahs; no correction across the four "
            "measurement-by-method families or related scripts."
        ),
        "selection_and_normalization": (
            "Outputs use minimum-ayah thresholds of 5 and 20. The word_count "
            "denominator is inherited from the input table."
        ),
        "review_status": "static-method-review",
    },
    "src/analyze_all_surah_trend_robustness.py": {
        "analysis_question": "Compare per-surah rank correlations and linear/robust slopes for ayah-order trends.",
        "tested_variants": {
            "measurements": ["letter_count", "word_count"],
            "correlations": ["Spearman", "Kendall"],
            "slopes": ["ordinary least squares", "Theil-Sen"],
            "minimum_ayahs_per_surah": 5,
            "sensitivity_subset": "surahs with at least 20 ayahs",
        },
        "null_model": "Default SciPy Spearman and Kendall tests for zero association.",
        "dependence_assumption": (
            "No serial-dependence model is used for ayah-level tests within a "
            "surah. The script does not justify independent ayah observations."
        ),
        "effect_estimates": [
            "Spearman and Kendall correlations",
            "OLS and Theil-Sen slopes",
        ],
        "confidence_intervals": (
            "Theil-Sen lower/upper bounds are available from the library call but "
            "are not saved by this script; no other intervals are reported."
        ),
        "multiplicity_scope": (
            "Benjamini-Hochberg adjustment separately across surahs for each of "
            "four measurement-by-correlation columns. No correction spans the "
            "four families or related scripts."
        ),
        "selection_and_normalization": (
            "Surahs with fewer than five ayahs are excluded; the 20-ayah output "
            "is a post hoc subset of the full results. Word-count normalization "
            "is inherited from the input."
        ),
        "review_status": "static-method-review",
    },
    "src/test_global_sequential_trends.py": {
        "analysis_question": "Summarize signs of per-surah trend correlations across all eligible and longer-surah subsets.",
        "tested_variants": {
            "measurements": ["letter", "word"],
            "samples": ["all eligible surahs", "surahs with at least 20 ayahs"],
            "tests": ["Wilcoxon signed-rank", "binomial sign test"],
        },
        "null_model": (
            "Wilcoxon signed-rank on nonzero correlations and a two-sided binomial "
            "sign test with probability 0.5."
        ),
        "dependence_assumption": (
            "Treats the selected per-surah correlations as independent for the "
            "aggregate tests; no adjustment for neighboring-surah dependence is "
            "specified."
        ),
        "effect_estimates": [
            "Mean and median per-surah correlation",
            "Wilcoxon rank-biserial effect size",
            "Positive/negative sign counts",
        ],
        "confidence_intervals": "None computed or reported by the script.",
        "multiplicity_scope": (
            "Benjamini-Hochberg adjustment across four Wilcoxon tests and "
            "separately across four sign tests (2 measures x 2 samples); no "
            "project-wide family."
        ),
        "selection_and_normalization": (
            "The second sample uses surahs with at least 20 ayahs. Inputs are "
            "previously computed per-surah correlations, not raw observations."
        ),
        "review_status": "static-method-review",
    },
    "src/test_sequential_trend_outlier_robustness.py": {
        "analysis_question": "Compare OLS, Theil-Sen, and leave-one-out slope directions for a fixed subset of surahs.",
        "tested_variants": {
            "measurements": ["letter_count", "word_count"],
            "methods": ["OLS slope", "Theil-Sen slope", "leave-one-out OLS slopes"],
            "surahs": [2, 6, 14, 15, 20, 26, 31, 37, 38, 51, 52, 56, 68, 70, 73, 77],
        },
        "null_model": "No hypothesis test or permutation null is computed.",
        "dependence_assumption": (
            "No serial-dependence adjustment; the analysis uses ordered ayah "
            "observations within each selected surah."
        ),
        "effect_estimates": [
            "OLS and Theil-Sen slopes",
            "Leave-one-out slope range and same-direction percentage",
        ],
        "confidence_intervals": (
            "Theil-Sen interval bounds are not saved; leave-one-out slope ranges "
            "are sensitivity ranges, not confidence intervals."
        ),
        "multiplicity_scope": "No p-values or multiplicity correction are computed.",
        "selection_and_normalization": (
            "Sixteen surahs are hard-coded; the selection rule is not stated in "
            "this script. Word-count denominator is inherited from the input."
        ),
        "review_status": "static-method-review",
    },
    "src/investigate_recurring_sequential_patterns.py": {
        "analysis_question": "Describe within-surah trends and first/second-half differences for a previously selected subset.",
        "tested_variants": {
            "measurements": ["letter_count", "word_count"],
            "methods": ["OLS slope", "first-half/second-half mean difference", "moving average"],
            "minimum_ayahs_per_surah": 5,
            "moving_average_window": "max(3, floor(ayah_count/5))",
        },
        "null_model": "No permutation or resampling null is computed.",
        "dependence_assumption": (
            "No serial-dependence model is applied to within-surah observations."
        ),
        "effect_estimates": [
            "OLS slopes and R-squared values",
            "First-half minus second-half differences",
        ],
        "confidence_intervals": "None computed or reported by the script.",
        "multiplicity_scope": (
            "Regression p-values are emitted for a selected subset without "
            "multiplicity correction."
        ),
        "selection_and_normalization": (
            "The script hard-codes letter and word surah sets described as "
            "repeatedly identified by prior Spearman and Kendall results, then "
            "analyzes their union. This is outcome-based selection, not an "
            "independent replication. Word-count denominator is inherited from "
            "the input."
        ),
        "review_status": "static-method-review",
    },
}

OUTPUT_SCRIPT_RULES = [
    (
        re.compile(r"results/surah_\d+_sequential_detail\.csv"),
        "src/investigate_recurring_sequential_patterns.py",
    ),
    # Exploratory runs write dynamically named CSVs into their own directory.
    (
        re.compile(r"results/exploratory/atlas_discovery/[a-z0-9_]+\.csv"),
        "src/exploratory/discover_atlas.py",
    ),
    (
        re.compile(r"results/exploratory/nature_engine/[a-z0-9_]+\.csv"),
        "src/exploratory/explore_nature.py",
    ),
    (
        re.compile(r"results/exploratory/atmosphere_pilot/[a-z0-9_]+\.csv"),
        "src/exploratory/atmosphere_pilot.py",
    ),
    (
        re.compile(r"results/exploratory/ml_scout/(lexicon_gap|lexicon_lemma_gaps|embedding)[a-z0-9_]*\.csv"),
        "src/exploratory/ml_scout_lexicon_gaps.py",
    ),
    (
        re.compile(r"results/exploratory/ml_scout/category_[a-z0-9_]+\.csv"),
        "src/exploratory/ml_scout_categories.py",
    ),
    (
        re.compile(r"results/exploratory/ml_scout/style_benchmark_[a-z0-9_]+\.csv"),
        "src/exploratory/ml_scout_style_benchmark.py",
    ),
    (
        re.compile(r"results/exploratory/ml_scout/data_gap_facts\.csv"),
        "src/exploratory/data_gap_facts.py",
    ),
    (
        # Hand-made LLM judgement files (*_ai_judgement, *_ai_check) are inputs, not outputs.
        re.compile(r"results/exploratory/closing_formulas/closing_formula(?![a-z0-9_]*_ai_judgement)[a-z0-9_]*\.csv"),
        "src/exploratory/closing_formulas.py",
    ),
    (
        re.compile(r"results/exploratory/oaths/oath_(?![a-z0-9_]*_ai_check)[a-z0-9_]+\.csv"),
        "src/exploratory/oath_detector.py",
    ),
    (
        re.compile(r"results/exploratory/segmentation/[a-z0-9_]+\.csv"),
        "src/exploratory/passage_segmentation.py",
    ),
    (
        re.compile(r"results/exploratory/verb_classes/verb_class_[a-z0-9_]+\.csv"),
        "src/exploratory/verb_class_candidates.py",
    ),
    (
        re.compile(r"results/exploratory/nature_discovery/[a-z0-9_]+\.csv"),
        "src/exploratory/nature_discovery.py",
    ),
    (
        re.compile(r"results/exploratory/verb_aspect/[a-z0-9_]+\.csv"),
        "src/exploratory/verb_aspect.py",
    ),
    (
        re.compile(r"results/kg/S1/[a-z0-9_]+\.csv"),
        "src/kg/studies/s1_displacement.py",
    ),
    (
        re.compile(r"results/kg/S4/[a-z0-9_]+\.csv"),
        "src/kg/studies/s4_common_ground.py",
    ),
    (
        re.compile(r"results/kg/S5/[a-z0-9_]+\.csv"),
        "src/kg/studies/s5_urdu_retention.py",
    ),
    (
        re.compile(r"results/exploratory/open_meaning/[a-z0-9_]+\.csv"),
        "src/exploratory/open_meaning.py",
    ),
    (
        re.compile(r"results/exploratory/citation_network/[a-z0-9_]+\.csv"),
        "src/exploratory/citation_network.py",
    ),
    (
        re.compile(r"results/exploratory/nature_questions/[a-z0-9_]+\.csv"),
        "src/exploratory/nature_questions.py",
    ),
    (
        re.compile(r"results/exploratory/period_second_classification/[a-z0-9_]+\.csv"),
        "src/exploratory/period_second_classification.py",
    ),
    (
        re.compile(r"results/confirmatory/natural_world_period(?:_scrambled)?/[a-z0-9_]+\.csv"),
        "src/confirmatory/natural_world_period.py",
    ),
]

INPUT_DATASETS_BY_SCRIPT = {
    "src/test_continuity_detrending_robustness.py": [
        "data/processed/master_surah_dataset.csv"
    ],
    "src/est_block_permutation_continuity.py": [
        "data/processed/master_surah_dataset.csv"
    ],
    "src/test_detrended_surah_continuity.py": [
        "data/processed/master_surah_dataset.csv"
    ],
    "src/test_surah_sequence_continuity.py": [
        "data/processed/master_surah_dataset.csv"
    ],
    "src/analyze_sequential_ayah_trends.py": [
        "results/ayah_length_statistics.csv"
    ],
    "src/validate_sequential_trends.py": [
        "results/ayah_length_statistics.csv"
    ],
    "src/analyze_all_surah_trend_robustness.py": [
        "results/ayah_length_statistics.csv"
    ],
    "src/test_global_sequential_trends.py": [
        "results/all_surah_trend_robustness.csv"
    ],
    "src/test_sequential_trend_outlier_robustness.py": [
        "results/ayah_length_statistics.csv"
    ],
    "src/investigate_recurring_sequential_patterns.py": [
        "results/ayah_length_statistics.csv"
    ],
}


def sha256(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return digest


def _family_id(scripts, dataset_path):
    if not scripts:
        return f"unmapped::{dataset_path}"
    names = sorted(script.removesuffix(".py") for script in scripts)
    return "+".join(names)


def _producer_scripts(dataset, dataset_path):
    scripts = list(dataset.get("builder_scripts", []))
    for pattern, script in OUTPUT_SCRIPT_RULES:
        if pattern.fullmatch(dataset_path):
            scripts = sorted(set([*scripts, script]))
    return scripts


def _column_groups(dataset):
    columns = dataset["column_definitions"]
    return {
        "p_value_columns": sorted(
            name
            for name in columns
            if "p_value" in name.lower()
            or "permutation_p" in name.lower()
            or name.lower().endswith("_p")
        ),
        "adjustment_columns": sorted(
            name
            for name in columns
            if "adjust" in name.lower() or "fdr" in name.lower()
        ),
        "possible_effect_summary_columns": sorted(
            name
            for name in columns
            if re.search(
                r"(correlation|spearman|kendall|rho|tau|slope|effect|rank_biserial|r_squared)",
                name,
                flags=re.IGNORECASE,
            )
        ),
        "interval_columns": sorted(
            name
            for name in columns
            if re.search(
                r"(^|_)(ci|lower|upper|interval|confidence)(_|$)",
                name,
                flags=re.IGNORECASE,
            )
        ),
    }


def build_registry():
    catalog = json.loads(CATALOG_JSON.read_text(encoding="utf-8"))
    catalog_by_path = {
        dataset["file_path"]: dataset for dataset in catalog["datasets"]
    }
    results = [
        dataset
        for dataset in catalog["datasets"]
        if dataset["dataset_layer"] == "results"
    ]

    grouped = {}
    dataset_records = []
    for dataset in results:
        path = dataset["file_path"]
        scripts = _producer_scripts(dataset, path)
        family_id = _family_id(scripts, path)
        grouped.setdefault(family_id, {"scripts": scripts, "datasets": []})
        grouped[family_id]["datasets"].append(dataset)

        inputs = []
        input_paths = set(dataset["source_datasets"])
        for script in scripts:
            input_paths.update(INPUT_DATASETS_BY_SCRIPT.get(script, []))
        for input_path in sorted(input_paths):
            input_record = catalog_by_path.get(input_path)
            inputs.append(
                {
                    "file_path": input_path,
                    "sha256": input_record["sha256"] if input_record else None,
                }
            )
        dataset_records.append(
            {
                "dataset_name": dataset["dataset_name"],
                "file_path": path,
                "sha256": dataset["sha256"],
                "row_count": dataset["row_count"],
                "column_count": dataset["column_count"],
                "primary_key": dataset["primary_key"],
                "primary_key_unique": dataset["primary_key_unique"],
                "research_class": dataset["research_class"],
                "validation_status": dataset["validation_status"],
                "builder_scripts": scripts,
                "source_datasets": inputs,
                "analysis_family_id": family_id,
                **_column_groups(dataset),
            }
        )

    families = []
    records_by_path = dataset_records_by_path(dataset_records)
    for family_id, group in sorted(grouped.items()):
        scripts = group["scripts"]
        curated = FAMILY_DESIGNS.get(scripts[0]) if len(scripts) == 1 else None
        inputs = sorted(
            {
                source["file_path"]
                for dataset in group["datasets"]
                for source in records_by_path[dataset["file_path"]][
                    "source_datasets"
                ]
            }
        )
        input_records = [
            {
                "file_path": path,
                "sha256": (
                    catalog_by_path[path]["sha256"] if path in catalog_by_path else None
                ),
            }
            for path in inputs
        ]
        script_records = [
            {
                "file_path": script,
                "sha256": sha256(ROOT / script) if (ROOT / script).exists() else None,
            }
            for script in scripts
        ]
        output_paths = sorted(
            dataset["file_path"] for dataset in group["datasets"]
        )
        families.append(
            {
                "analysis_family_id": family_id,
                "producer_scripts": script_records,
                "output_datasets": output_paths,
                "input_datasets": input_records,
                "registration_status": (
                    "No prespecified confirmatory analysis registration is recorded; "
                    "treat result files as exploratory."
                ),
                "metadata_review_status": (
                    curated["review_status"] if curated else "catalog-only; method review needed"
                ),
                "design": curated
                or {
                    "analysis_question": "Not registered in the curated analysis metadata.",
                    "tested_variants": "Not reviewed; inspect the producer before use.",
                    "null_model": "Not reviewed; not inferred from output column names.",
                    "dependence_assumption": "Not reviewed.",
                    "effect_estimates": "Not reviewed.",
                    "confidence_intervals": "Not reviewed.",
                    "multiplicity_scope": "Not reviewed.",
                    "selection_and_normalization": "Not reviewed.",
                    "review_status": "catalog-only; method review needed",
                },
            }
        )

    return {
        "registry_version": 1,
        "generated_by": "src/build_analysis_registry.py",
        "snapshot_scope": catalog["snapshot_scope"],
        "dataset_count": len(dataset_records),
        "analysis_family_count": len(families),
        "unmapped_dataset_count": sum(
            not dataset["builder_scripts"] for dataset in dataset_records
        ),
        "analysis_families": families,
        "datasets": sorted(dataset_records, key=lambda row: row["file_path"]),
    }


def dataset_records_by_path(records):
    return {record["file_path"]: record for record in records}


def render_markdown(registry):
    lines = [
        "# Analysis and Results Registry",
        "",
        "Generated from `docs/feature_catalog.json` by "
        "`src/build_analysis_registry.py`.",
        "This registry inventories result CSVs and records reviewed methods; it "
        "does not endorse their inferential validity or assert findings.",
        "",
        f"- Result datasets: {registry['dataset_count']}",
        f"- Producer families: {registry['analysis_family_count']}",
        f"- Datasets without a mapped producer: {registry['unmapped_dataset_count']}",
        "- Confirmatory preregistration: none recorded in the reviewed project documentation.",
        "",
        "## Families",
        "",
    ]
    for family in registry["analysis_families"]:
        producer_names = ", ".join(
            f"`{row['file_path']}`" for row in family["producer_scripts"]
        ) or "Unmapped"
        input_names = ", ".join(
            f"`{row['file_path']}`" for row in family["input_datasets"]
        ) or "Not mapped"
        lines.extend(
            [
                f"### `{family['analysis_family_id']}`",
                "",
                f"- **Producer(s):** {producer_names}",
                f"- **Review:** {family['metadata_review_status']}",
                f"- **Registration:** {family['registration_status']}",
                f"- **Inputs:** {input_names}",
                "- **Outputs:**",
            ]
        )
        lines.extend(f"  - `{path}`" for path in family["output_datasets"])
        design = family["design"]
        for label, key in [
            ("Question", "analysis_question"),
            ("Tested variants", "tested_variants"),
            ("Null model", "null_model"),
            ("Dependence assumptions", "dependence_assumption"),
            ("Effect estimates", "effect_estimates"),
            ("Confidence intervals", "confidence_intervals"),
            ("Multiplicity scope", "multiplicity_scope"),
            ("Selection / normalization", "selection_and_normalization"),
        ]:
            lines.append(f"- **{label}:** {design[key]}")
        lines.append("")

    lines.extend(["## Result dataset details", ""])
    for dataset in registry["datasets"]:
        lines.extend(
            [
                f"### `{dataset['file_path']}`",
                "",
                f"- **Family:** `{dataset['analysis_family_id']}`",
                f"- **Shape:** {dataset['row_count']} rows x {dataset['column_count']} columns",
                f"- **Primary key candidate:** {dataset['primary_key']} (unique: {dataset['primary_key_unique']})",
                f"- **Research class / validation:** {dataset['research_class']} / {dataset['validation_status']}",
                f"- **Source SHA-256:** `{dataset['sha256']}`",
                f"- **p-value columns:** {dataset['p_value_columns'] or 'None detected by name'}",
                f"- **Adjustment columns:** {dataset['adjustment_columns'] or 'None detected by name'}",
                f"- **Possible effect-summary columns:** {dataset['possible_effect_summary_columns'] or 'None detected by name'}",
                f"- **Interval columns:** {dataset['interval_columns'] or 'None detected by name'}",
                "",
            ]
        )
    return "\n".join(lines)


def main():
    registry = build_registry()
    REGISTRY_JSON.write_text(
        json.dumps(registry, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    REGISTRY_MARKDOWN.write_text(render_markdown(registry), encoding="utf-8")
    print(
        f"Analysis registry generated: {registry['dataset_count']} datasets, "
        f"{registry['analysis_family_count']} families, "
        f"{registry['unmapped_dataset_count']} unmapped producers."
    )


if __name__ == "__main__":
    main()
