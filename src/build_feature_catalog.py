"""Generate machine-readable and human-readable dataset catalogs."""

import csv
import hashlib
import json
import re
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
CATALOG_JSON = ROOT / "docs" / "feature_catalog.json"
CATALOG_MARKDOWN = ROOT / "docs" / "feature_catalog.md"
DATASET_ROOTS = [
    ROOT / "data" / "raw",
    ROOT / "data" / "processed",
    ROOT / "data" / "validated",
    ROOT / "results",
]
SOURCE_ROOTS = [ROOT / "src", ROOT / "tests"]

CURATED_COLUMNS = {
    "surah": "Canonical surah number (1 through 114).",
    "ayah": "Canonical ayah number within the surah.",
    "word_position_in_ayah": (
        "One-based position among whitespace tokens containing at least one "
        "Unicode letter (category Lo), within the ayah."
    ),
    "raw_whitespace_word_position": (
        "One-based position among all raw whitespace-delimited tokens, including "
        "tokens without a Unicode letter."
    ),
    "word_position": (
        "Legacy alias for raw_whitespace_word_position; use "
        "word_position_in_ayah for canonical joins."
    ),
    "word_letter_position": "One-based Unicode-letter position within the word token.",
    "ayah_letter_position": "One-based Unicode-letter position within the ayah.",
    "surah_letter_position": "One-based Unicode-letter position within the surah.",
    "letter_count": "Number of Unicode letter-category Lo occurrences in the ayah.",
    "word_count": (
        "Legacy raw whitespace-token count in master_ayah_dataset.csv; this is "
        "not the count of master_word_dataset.csv occurrences."
    ),
    "raw_whitespace_token_count": (
        "Number of raw whitespace-delimited tokens before filtering tokens with "
        "no Unicode letter."
    ),
    "letter_bearing_word_count": (
        "Number of master word occurrences containing at least one Unicode "
        "letter-category Lo character."
    ),
    "cleaned_word_count": (
        "Number of letter-bearing master word occurrences represented in the ayah."
    ),
    "morphology_annotation_coverage": (
        "Strict one-to-one morphology annotated word occurrences divided by "
        "master letter-bearing word occurrences."
    ),
    "surah_ayah_count": "Number of ayahs in this surah.",
    "ayah_position": "One-based ayah position within its surah.",
    "relative_position": (
        "Zero-based position within the surah, divided by ayah_count minus one; "
        "the first ayah is 0 and the last is 1, with a singleton surah set to 0."
    ),
    "average_letters_per_letter_bearing_word": (
        "Ayah Lo-letter count divided by letter_bearing_word_count."
    ),
    "word_letter_count": "Number of Unicode letter-category Lo characters in the word.",
    "distinct_letter_count": "Number of distinct Unicode Lo glyphs in the word.",
    "original_word": "Original whitespace-delimited source token, including marks.",
    "normalized_word": (
        "Word occurrence formed by concatenating its Unicode letter-category "
        "Lo characters, preserving their source order."
    ),
    "first_letter": "First Unicode Lo character in the word occurrence.",
    "last_letter": "Last Unicode Lo character in the word occurrence.",
    "ayah_word_count": "Number of letter-bearing word occurrences in the ayah.",
    "surah_word_position": "One-based letter-bearing word position within the surah.",
    "relative_surah_word_position": (
        "One-based surah_word_position divided by the total letter-bearing word "
        "occurrences in the surah."
    ),
    "relative_ayah_word_position": (
        "One-based word_position_in_ayah divided by ayah_word_count."
    ),
    "global_word_frequency": (
        "Number of occurrences of normalized_word in the complete master word table."
    ),
    "global_word_relative_frequency": (
        "global_word_frequency divided by the total master word occurrence count."
    ),
    "surah_word_frequency": (
        "Number of occurrences of normalized_word within this surah."
    ),
    "surah_word_relative_frequency": (
        "surah_word_frequency divided by the number of letter-bearing word "
        "occurrences in this surah."
    ),
    "unicode_codepoint": "Unicode code point of the letter glyph, formatted as U+XXXX.",
    "global_letter_frequency": (
        "Number of occurrences of this letter glyph in the complete letter table."
    ),
    "global_letter_relative_frequency": (
        "global_letter_frequency divided by the complete letter occurrence count."
    ),
    "surah_letter_frequency": (
        "Number of occurrences of this letter glyph within this surah."
    ),
    "surah_letter_relative_frequency": (
        "surah_letter_frequency divided by the total letter occurrences in this surah."
    ),
    "relative_surah_letter_position": (
        "One-based surah_letter_position divided by surah_total_letters."
    ),
    "location": "Source morphology location in (surah:ayah:word:segment) notation.",
    "segment_form": "Surface form supplied for this morphology segment; may be empty.",
    "has_surface_form": "Whether the morphology segment has a non-empty surface form.",
    "is_empty_form": "Whether the morphology segment's surface form is empty.",
    "segment_position": "One-based segment position within the source word.",
    "segment_tag": "Segment-level category supplied in the morphology source.",
    "segment_type": "PREFIX, STEM, or SUFFIX marker parsed from source features.",
    "pos": (
        "Word-level part of speech parsed from STEM POS features, with the STEM "
        "segment tag used only when no POS feature is present."
    ),
    "lemma": "Lemma label parsed from the source LEM feature when present.",
    "root": "Root label parsed from the source ROOT feature when present.",
    "morphological_features": (
        "Parsed source feature values excluding segment type, lemma, root, and POS."
    ),
    "morphological_features_text": (
        "Pipe-delimited serialization of morphological_features."
    ),
    "raw_features": "Unmodified source feature field for this morphology segment.",
    "part_of_speech": (
        "Sorted, pipe-delimited distinct word-level POS labels from morphology segments."
    ),
    "grammatical_features": (
        "Sorted, pipe-delimited distinct grammatical feature values from the word's segments."
    ),
    "morphology_alignment_status": (
        "Alignment category: exact_1_to_1, basmala_not_annotated_by_source, "
        "or source_token_combines_master_tokens."
    ),
    "morphology_source_word_position": (
        "Word position in the morphology source after the documented basmala and "
        "tokenization offsets; missing for intentionally quarantined master words."
    ),
    "has_morphology_annotation": (
        "Whether a source morphology word was joined to this master word occurrence."
    ),
    "morphology_segment_count": "Number of morphology source segments in the word.",
    "morphology_surface_segment_count": (
        "Number of morphology segments with a non-empty surface form."
    ),
    "morphology_empty_form_segment_count": (
        "Number of morphology segments with an empty surface form."
    ),
    "has_empty_form_segment": "Whether the word has one or more empty-form segments.",
    "empty_form_segment_tags": (
        "Pipe-delimited source segment tags for empty-form segments, in segment order."
    ),
    "empty_form_morphological_features": (
        "Pipe-delimited feature strings for empty-form segments, in segment order."
    ),
    "has_suffix_annotation": (
        "Whether any SUFFIX segment annotation exists, including empty-form suffixes."
    ),
    "morphology_segment_forms": (
        "Pipe-delimited morphology segment surface forms in source segment order."
    ),
    "prefix_forms": "Pipe-delimited non-empty PREFIX surface forms in segment order.",
    "stem_forms": "Pipe-delimited STEM surface forms in segment order.",
    "suffix_forms": "Pipe-delimited non-empty SUFFIX surface forms in segment order.",
    "segment_tags": "Pipe-delimited segment-level source tags in segment order.",
    "raw_morphology_analysis": (
        "Original feature strings for the word's segments joined with ' || '."
    ),
    "has_prefix": "Whether one or more non-empty PREFIX surface forms are present.",
    "has_stem": "Whether one or more STEM surface forms are present.",
    "has_suffix": "Whether one or more non-empty SUFFIX surface forms are present.",
    "has_root_annotation": "Whether one or more root labels are present.",
    "has_lemma_annotation": "Whether one or more lemma labels are present.",
    "has_pos_annotation": "Whether one or more POS labels are present.",
    "has_multiple_roots": "Whether more than one distinct root label is present.",
    "has_multiple_lemmas": "Whether more than one distinct lemma label is present.",
    "has_multiple_pos_tags": "Whether more than one distinct POS label is present.",
}

DATASET_COLUMN_OVERRIDES = {
    "master_ayah_dataset.csv": {
        "average_letters_per_word": (
            "Legacy ratio using the raw whitespace-token count denominator; "
            "not a letter-bearing-word average."
        ),
        "average_letters_per_letter_bearing_word": (
            "Letter count divided by letter_bearing_word_count."
        ),
    },
    "master_letter_dataset.csv": {
        "word_position_in_ayah": (
            "Canonical one-based letter-bearing token position; joins to "
            "master_word_dataset.word_position_in_ayah."
        ),
        "raw_whitespace_word_position": (
            "Original one-based whitespace-token position before letter filtering."
        ),
        "word_position": (
            "Compatibility alias of raw_whitespace_word_position; do not use "
            "as the canonical word occurrence join key."
        ),
    },
    "advanced_ayah_features.csv": {
        "word_count": (
            "Letter-bearing word occurrence count; equals cleaned_word_count. "
            "The separate raw_whitespace_token_count retains unfiltered source "
            "whitespace tokens."
        ),
        "letters_per_word": "Ayah letter_count divided by letter-bearing word_count.",
        "letter_count_per_word": "Ayah letter_count divided by letter-bearing word_count.",
        "word_count_per_letter": "Letter-bearing word_count divided by ayah letter_count.",
        "average_letters_per_word": (
            "Legacy raw whitespace-token denominator from the source ayah table; "
            "use letters_per_word for a letter-bearing-word denominator."
        ),
    },
    "master_surah_dataset.csv": {
        "total_words": "Sum of legacy raw whitespace-token counts over ayahs.",
        "mean_words": "Mean raw whitespace-token count per ayah.",
        "median_words": "Median raw whitespace-token count per ayah.",
        "std_words": "Standard deviation of raw whitespace-token counts per ayah.",
        "min_words": "Minimum raw whitespace-token count among ayahs.",
        "max_words": "Maximum raw whitespace-token count among ayahs.",
        "mean_letters_per_word": (
            "Total letters divided by total raw whitespace-token count; legacy "
            "denominator, not letter-bearing word occurrences."
        ),
    },
    "ayah_length_statistics.csv": {
        "word_count": "Raw whitespace-delimited token count per ayah.",
    },
    "long_cluster_letter_differences.csv": {
        "Unnamed: 0": "Letter glyph used as the row identifier; exported without a header.",
    },
    "surah_numeric_spearman_matrix.csv": {
        "Unnamed: 0": (
            "Feature name identifying the correlation-matrix row; exported "
            "without a header."
        ),
    },
}

DATASET_COLUMN_DEFINITIONS = {
    "master_ayah_dataset.csv": {
        "previous_letter_count": "letter_count of the immediately previous ayah in this surah.",
        "next_letter_count": "letter_count of the immediately next ayah in this surah.",
        "previous_word_count": "Legacy raw whitespace word_count of the previous ayah in this surah.",
        "next_word_count": "Legacy raw whitespace word_count of the next ayah in this surah.",
        "letter_direction": "1 if current letter_count exceeds the prior ayah, -1 if lower, else 0; first ayah is 0.",
        "word_direction": "1 if current raw whitespace word_count exceeds the prior ayah, -1 if lower, else 0; first ayah is 0.",
        "letter_count_difference_previous": "Current ayah letter_count minus the previous ayah's letter_count.",
        "letter_count_difference_next": "Next ayah letter_count minus the current ayah's letter_count.",
        "word_count_difference_previous": "Current raw whitespace word_count minus the previous ayah's word_count.",
        "word_count_difference_next": "Next raw whitespace word_count minus the current ayah's word_count.",
        "letter_count_ratio_previous": "Current ayah letter_count divided by previous ayah letter_count.",
        "letter_count_ratio_next": "Next ayah letter_count divided by current ayah letter_count.",
        "word_count_ratio_previous": "Current raw whitespace word_count divided by previous ayah word_count.",
        "word_count_ratio_next": "Next ayah raw whitespace word_count divided by current ayah word_count.",
        "letter_count_moving_average_3": "Trailing mean of current and up to two prior ayah letter counts within the surah.",
        "letter_count_moving_average_5": "Trailing mean of current and up to four prior ayah letter counts within the surah.",
        "word_count_moving_average_3": "Trailing mean of current and up to two prior raw whitespace word counts within the surah.",
        "word_count_moving_average_5": "Trailing mean of current and up to four prior raw whitespace word counts within the surah.",
        "is_local_peak": "1 when current letter_count is strictly greater than both adjacent ayah counts; otherwise 0.",
        "is_local_valley": "1 when current letter_count is strictly lower than both adjacent ayah counts; otherwise 0.",
        "is_first_ayah": "1 for the first ayah of its surah; otherwise 0.",
        "is_last_ayah": "1 for the last ayah of its surah; otherwise 0.",
    },
    "master_surah_dataset.csv": {
        "total_letters": "Sum of ayah letter_count within the surah.",
        "total_words": "Sum of legacy raw whitespace-token word_count within the surah.",
        "mean_letters": "Arithmetic mean of ayah letter_count within the surah.",
        "median_letters": "Median ayah letter_count within the surah.",
        "std_letters": "Population standard deviation (ddof=0) of ayah letter_count within the surah.",
        "min_letters": "Minimum ayah letter_count within the surah.",
        "max_letters": "Maximum ayah letter_count within the surah.",
        "range_letters": "Maximum minus minimum ayah letter_count within the surah.",
        "letter_skewness": "SciPy skewness of ayah letter_count values within the surah (default biased moment estimator).",
        "letter_kurtosis": "SciPy Fisher excess kurtosis of ayah letter_count values within the surah (default biased estimator).",
        "range_words": "Maximum minus minimum legacy raw whitespace-token word_count within the surah.",
        "word_skewness": "SciPy skewness of legacy raw whitespace-token word_count values within the surah (default biased moment estimator).",
        "word_kurtosis": "SciPy Fisher excess kurtosis of legacy raw whitespace-token word_count values within the surah (default biased estimator).",
        "letter_increases": "Number of within-surah adjacent ayah transitions where letter_count increases.",
        "letter_decreases": "Number of within-surah adjacent ayah transitions where letter_count decreases.",
        "letter_unchanged": "Number of within-surah adjacent ayah transitions where letter_count is unchanged.",
        "word_increases": "Number of within-surah adjacent ayah transitions where raw whitespace word_count increases.",
        "word_decreases": "Number of within-surah adjacent ayah transitions where raw whitespace word_count decreases.",
        "word_unchanged": "Number of within-surah adjacent ayah transitions where raw whitespace word_count is unchanged.",
        "mean_absolute_letter_change": "Mean absolute change in letter_count over adjacent ayah transitions in the surah.",
        "mean_absolute_word_change": "Mean absolute change in raw whitespace word_count over adjacent ayah transitions in the surah.",
        "local_peaks": "Number of ayahs marked is_local_peak in the surah.",
        "local_valleys": "Number of ayahs marked is_local_valley in the surah.",
        "first_ayah_letters": "letter_count of the first ayah in the surah.",
        "last_ayah_letters": "letter_count of the last ayah in the surah.",
        "first_ayah_words": "Legacy raw whitespace word_count of the first ayah in the surah.",
        "last_ayah_words": "Legacy raw whitespace word_count of the last ayah in the surah.",
        "first_half_mean_letters": "Mean letter_count in the first floor(n/2) ayahs in surah order.",
        "second_half_mean_letters": "Mean letter_count in the remaining ayahs, including the middle ayah for odd-length surahs.",
        "first_half_mean_words": "Mean legacy raw whitespace word_count in the first floor(n/2) ayahs in surah order.",
        "second_half_mean_words": "Mean legacy raw whitespace word_count in the remaining ayahs, including the middle ayah for odd-length surahs.",
        "letter_direction_alternation_rate": "Fraction of consecutive letter-count differences whose product is negative; zero differences do not count as direction changes.",
        "word_direction_alternation_rate": "Fraction of consecutive raw whitespace word-count differences whose product is negative; zero differences do not count as direction changes.",
        "letter_increase_proportion": "letter_increases divided by the number of within-surah adjacent ayah transitions.",
        "letter_decrease_proportion": "letter_decreases divided by the number of within-surah adjacent ayah transitions.",
        "word_increase_proportion": "word_increases divided by the number of within-surah adjacent ayah transitions.",
        "word_decrease_proportion": "word_decreases divided by the number of within-surah adjacent ayah transitions.",
    },
    "advanced_ayah_features.csv": {
        "previous_letter_count": "letter_count of the previous ayah within the same surah.",
        "next_letter_count": "letter_count of the next ayah within the same surah.",
        "previous_word_count": "Legacy raw whitespace-token word_count of the previous ayah.",
        "next_word_count": "Legacy raw whitespace-token word_count of the next ayah.",
        "letter_count_difference_previous": "Current ayah letter_count minus the previous ayah's letter_count.",
        "letter_count_difference_next": "Next ayah letter_count minus the current ayah's letter_count.",
        "letter_count_ratio_previous": "Current ayah letter_count divided by previous ayah letter_count.",
        "letter_count_ratio_next": "Next ayah letter_count divided by current ayah letter_count.",
        "word_count_difference_previous": "Difference computed from legacy raw whitespace-token counts: current ayah minus previous ayah.",
        "word_count_difference_next": "Difference computed from legacy raw whitespace-token counts: next ayah minus current ayah.",
        "word_count_ratio_previous": "Current legacy raw whitespace-token count divided by the previous ayah's raw whitespace-token count.",
        "word_count_ratio_next": "Next ayah's legacy raw whitespace-token count divided by the current ayah's raw whitespace-token count.",
        "letter_count_moving_average_3": "Trailing mean of current and up to two prior ayah letter counts within the surah.",
        "letter_count_moving_average_5": "Trailing mean of current and up to four prior ayah letter counts within the surah.",
        "word_count_moving_average_3": "Trailing mean of current and up to two prior legacy raw whitespace-token counts within the surah.",
        "word_count_moving_average_5": "Trailing mean of current and up to four prior legacy raw whitespace-token counts within the surah.",
        "letter_direction": "1 if current letter_count exceeds the previous ayah, -1 if lower, otherwise 0; the first ayah is 0.",
        "word_direction": "Direction derived from the legacy raw whitespace-token word_count difference; 1 if higher, -1 if lower, otherwise 0.",
        "letter_entropy": "Shannon entropy in bits of the within-ayah distribution over the 36 letter glyphs in the source letter table.",
        "letter_gini_simpson": "1 minus the sum of squared within-ayah proportions over the source letter glyphs.",
        "distinct_letter_forms": "Number of the source letter glyphs present at least once in the ayah.",
        "most_frequent_letter_count": "Maximum count of any one letter glyph in the ayah.",
        "least_frequent_present_letter_count": "Minimum positive count among letter glyphs present in the ayah.",
        "letter_frequency_std": "Sample standard deviation (pandas ddof=1) of 36 per-glyph counts, including zeros.",
        "letter_frequency_mean": "Mean of the 36 per-glyph counts, including zeros.",
        "letter_frequency_range": "Maximum minus minimum of the 36 per-glyph counts, including zeros.",
        "cleaned_word_count": "Number of letter-bearing master word occurrences in the ayah.",
        "unique_word_count": "Number of distinct normalized word types in the ayah.",
        "lexical_diversity": "unique_word_count divided by cleaned_word_count.",
        "repeated_word_types": "Number of distinct normalized word types occurring more than once in the ayah.",
        "hapax_word_types": "Number of distinct normalized word types occurring exactly once in the ayah.",
        "hapax_ratio": "hapax_word_types divided by unique_word_count.",
        "word_length_mean": "Mean Lo-letter count across word occurrences in the ayah.",
        "word_length_median": "Median Lo-letter count across word occurrences in the ayah.",
        "word_length_std": "Population standard deviation of word-occurrence Lo-letter counts in the ayah.",
        "word_length_min": "Minimum word-occurrence Lo-letter count in the ayah.",
        "word_length_max": "Maximum word-occurrence Lo-letter count in the ayah.",
        "word_length_range": "Maximum minus minimum word-occurrence Lo-letter count in the ayah.",
        "word_length_entropy": "Shannon entropy in bits over the frequency distribution of word lengths in the ayah.",
        "one_letter_word_count": "Number of word occurrences with one Lo letter.",
        "two_letter_word_count": "Number of word occurrences with two Lo letters.",
        "three_letter_word_count": "Number of word occurrences with three Lo letters.",
        "long_word_count": "Number of word occurrences with at least seven Lo letters.",
        "short_word_ratio": "Word occurrences with at most three Lo letters divided by cleaned_word_count.",
        "long_word_ratio": "Word occurrences with at least seven Lo letters divided by cleaned_word_count.",
        "average_word_frequency": "Mean global_word_frequency across word occurrences in the ayah.",
        "minimum_word_frequency": "Minimum global_word_frequency among word occurrences in the ayah.",
        "maximum_word_frequency": "Maximum global_word_frequency among word occurrences in the ayah.",
        "average_word_relative_frequency": "Mean global_word_relative_frequency across word occurrences in the ayah.",
        "rare_word_count": "Number of word occurrences whose global_word_frequency is at most 5.",
        "common_word_count": "Number of word occurrences whose global_word_frequency is at least 100.",
        "previous_ayah_shared_word_count": "Count of distinct normalized word types shared with the immediately previous ayah in the same surah.",
        "next_ayah_shared_word_count": "Count of distinct normalized word types shared with the immediately next ayah in the same surah.",
        "previous_ayah_word_jaccard": "Jaccard similarity between current and previous ayah sets of distinct normalized word types.",
        "next_ayah_word_jaccard": "Jaccard similarity between current and next ayah sets of distinct normalized word types.",
        "previous_ayah_overlap_ratio": "Distinct normalized word types shared with the previous ayah divided by the current ayah's distinct normalized word types.",
        "next_ayah_overlap_ratio": "Distinct normalized word types shared with the next ayah divided by the current ayah's distinct normalized word types.",
        "letters_per_word": "Ayah Lo-letter count divided by letter-bearing word_count.",
        "unique_word_ratio": "unique_word_count divided by letter-bearing word_count.",
        "letter_diversity_ratio": "distinct_letter_forms divided by ayah letter_count.",
        "word_count_per_letter": "Letter-bearing word_count divided by ayah letter_count.",
        "letter_count_per_word": "Ayah letter_count divided by letter-bearing word_count.",
    },
    "master_word_dataset.csv": {
        "word_length_difference_previous": "Current word_letter_count minus the previous word's word_letter_count within the same ayah.",
        "word_length_difference_next": "Next word's word_letter_count minus the current word_letter_count within the same ayah.",
    },
    "word_trigram_occurrences.csv": {
        "trigram_start_word_position_in_ayah": (
            "One-based canonical word position of the first token in this ordered "
            "three-word window; the next two positions are consecutive within the ayah."
        ),
        "word_1": "normalized_word at trigram_start_word_position_in_ayah.",
        "word_2": "normalized_word at trigram_start_word_position_in_ayah plus one.",
        "word_3": "normalized_word at trigram_start_word_position_in_ayah plus two.",
    },
    "word_trigram_frequencies.csv": {
        "occurrence_count": (
            "Number of within-ayah occurrences of this ordered normalized-word triple."
        ),
        "unique_ayah_count": (
            "Number of distinct canonical (surah, ayah) keys containing this triple."
        ),
        "unique_surah_count": (
            "Number of distinct surahs containing this triple."
        ),
    },
    "ayah_word_trigram_features.csv": {
        "trigram_window_count": (
            "Number of consecutive three-word windows wholly within this ayah."
        ),
        "unique_trigram_count": (
            "Number of distinct ordered normalized-word triples within this ayah."
        ),
        "trigram_entropy_bits": (
            "Shannon entropy in bits of the within-ayah trigram occurrence "
            "distribution: -sum(p * log2(p))."
        ),
        "trigram_entropy_normalized": (
            "trigram_entropy_bits / log2(unique_trigram_count) when the support "
            "has more than one type; zero for a non-empty single-type support; "
            "missing when the ayah has no trigram windows."
        ),
        "has_trigram_windows": (
            "True when the ayah contains at least one within-ayah three-word window."
        ),
    },
    "letter_bigram_occurrences.csv": {
        "bigram_start_letter_position": (
            "One-based canonical Lo-letter position of the first letter in this "
            "ordered within-word pair."
        ),
        "letter_1": "Letter at bigram_start_letter_position.",
        "letter_2": "Letter at bigram_start_letter_position plus one.",
    },
    "letter_bigram_frequencies.csv": {
        "occurrence_count": "Number of observed within-word occurrences of this ordered letter pair.",
        "unique_word_occurrence_count": (
            "Number of distinct canonical word occurrences containing this pair."
        ),
        "unique_ayah_count": (
            "Number of distinct canonical (surah, ayah) keys containing this pair."
        ),
        "unique_surah_count": "Number of distinct surahs containing this pair.",
    },
    "word_letter_bigram_features.csv": {
        "letter_bigram_window_count": (
            "Number of consecutive Lo-letter pairs wholly within this word occurrence."
        ),
        "unique_letter_bigram_count": (
            "Number of distinct ordered letter pairs within this word occurrence."
        ),
        "letter_bigram_entropy_bits": (
            "Shannon entropy in bits of the within-word letter-pair distribution: "
            "-sum(p * log2(p))."
        ),
        "letter_bigram_entropy_normalized": (
            "letter_bigram_entropy_bits / log2(unique_letter_bigram_count) when "
            "the support has more than one type; zero for a non-empty single-type "
            "support; missing when the word has no letter-pair windows."
        ),
        "has_letter_bigram_windows": (
            "True when the word occurrence contains at least one adjacent letter pair."
        ),
    },
    "morphology_segments.csv": {
        "word_position_in_ayah": (
            "One-based word coordinate from the morphology source; it is not the "
            "canonical master word position because the source tokenization and "
            "basmala conventions differ."
        ),
    },
    "morphology_by_word.csv": {
        "word_position_in_ayah": (
            "One-based word coordinate from the morphology source before "
            "master-word alignment; do not join directly to canonical master words."
        ),
    },
    "root_occurrences.csv": {
        "word_position_in_ayah": (
            "One-based morphology-source word coordinate; not a canonical master "
            "word position."
        ),
    },
    "lemma_occurrences.csv": {
        "word_position_in_ayah": (
            "One-based morphology-source word coordinate; not a canonical master "
            "word position."
        ),
    },
    "unified_root_occurrences.csv": {
        "root": (
            "Pipe-delimited root labels retained on one canonical word occurrence; "
            "the builder does not explode multiple labels into separate rows."
        ),
    },
    "unified_lemma_occurrences.csv": {
        "lemma": (
            "Pipe-delimited lemma labels retained on one canonical word occurrence; "
            "the builder does not explode multiple labels into separate rows."
        ),
    },
    "unified_root_frequencies.csv": {
        "root": (
            "Pipe-delimited root-label combination treated as one frequency group; "
            "multiple labels are not exploded into separate groups."
        ),
    },
    "unified_lemma_frequencies.csv": {
        "lemma": (
            "Pipe-delimited lemma-label combination treated as one frequency group; "
            "multiple labels are not exploded into separate groups."
        ),
    },
    "unified_pos_frequencies.csv": {
        "part_of_speech": (
            "Pipe-delimited POS-label combination treated as one frequency group; "
            "multiple labels are not exploded into separate groups."
        ),
    },
    "unified_root_by_surah.csv": {
        "root": (
            "Pipe-delimited root-label combination counted as one group within "
            "the surah; multiple labels are not exploded."
        ),
    },
    "unified_lemma_by_surah.csv": {
        "lemma": (
            "Pipe-delimited lemma-label combination counted as one group within "
            "the surah; multiple labels are not exploded."
        ),
    },
    "unified_pos_by_surah.csv": {
        "part_of_speech": (
            "Pipe-delimited POS-label combination counted as one group within "
            "the surah; multiple labels are not exploded."
        ),
    },
    "morphology_malformed_lines.csv": {
        "line_number": "One-based raw morphology source line number for a malformed non-comment record.",
        "raw_line": "Unmodified malformed morphology source record.",
    },
}

DATASET_BUILDER_OVERRIDES = {
    "grammatical_feature_frequencies.csv": ["src/build_morphology_dataset.py"],
    "lemma_occurrences.csv": ["src/build_morphology_dataset.py"],
    "morphology_alignment_audit.csv": ["src/build_morphology_dataset.py"],
    "morphology_malformed_lines.csv": ["src/build_morphology_dataset.py"],
    "morphology_unmatched_master_words.csv": ["src/build_morphology_dataset.py"],
    "morphology_unmatched_source_words.csv": ["src/build_morphology_dataset.py"],
    "morphology_word_dataset.csv": ["src/build_morphology_dataset.py"],
    "part_of_speech_frequencies.csv": ["src/build_morphology_dataset.py"],
    "root_occurrences.csv": ["src/build_morphology_dataset.py"],
    "repeated_word_position_distances.csv": ["src/build_word_relationship_dataset.py"],
    "repeated_words_within_ayah.csv": ["src/build_word_relationship_dataset.py"],
    "unified_grammatical_feature_frequencies.csv": [
        "src/build_unified_morphology_features.py"
    ],
    "unified_grammatical_feature_occurrences.csv": [
        "src/build_unified_morphology_features.py"
    ],
    "unified_morphology_word_dataset.csv": [
        "src/build_unified_morphology_features.py"
    ],
    "word_adjacency_pairs.csv": ["src/build_word_relationship_dataset.py"],
    "word_cooccurrence_pairs.csv": ["src/build_word_relationship_dataset.py"],
    "word_trigram_occurrences.csv": ["src/build_word_trigram_features.py"],
    "word_trigram_frequencies.csv": ["src/build_word_trigram_features.py"],
    "ayah_word_trigram_features.csv": ["src/build_word_trigram_features.py"],
    "letter_bigram_occurrences.csv": ["src/build_letter_bigram_features.py"],
    "letter_bigram_frequencies.csv": ["src/build_letter_bigram_features.py"],
    "word_letter_bigram_features.csv": ["src/build_letter_bigram_features.py"],
    "word_pair_surah_distribution.csv": ["src/build_word_relationship_dataset.py"],
    "word_position_profiles.csv": ["src/build_word_relationship_dataset.py"],
    "word_surah_distribution.csv": ["src/build_word_relationship_dataset.py"],
    "ayah_direction_sequences.csv": ["src/analyze_ayah_length_sequences.py"],
    "morphology_ayah_word_count_comparison.csv": [
        "src/audit_morphology_text_alignment.py"
    ],
    "morphology_first_ayah_comparison.csv": [
        "src/audit_morphology_text_alignment.py"
    ],
    "morphology_grammatical_feature_quality.csv": [
        "src/audit_unified_morphology_quality.py"
    ],
    "morphology_missing_grammatical_features.csv": [
        "src/audit_unified_morphology_quality.py"
    ],
    "surah_clusters_k2.csv": ["src/examine_two_clusters.py"],
    "surah_length_bootstrap_confidence_intervals.csv": [
        "src/test_surah_length_differences.py"
    ],
    "surah_numeric_feature_distributions.csv": [
        "src/analyze_global_numerical_architecture.py"
    ],
    "surah_remainder_distributions.csv": [
        "src/analyze_global_numerical_architecture.py"
    ],
}

DATASET_BUILDER_PATH_OVERRIDES = [
    (
        re.compile(r"results/surah_\d+_sequential_detail\.csv"),
        ["src/investigate_recurring_sequential_patterns.py"],
    ),
]

DATASET_SOURCE_OVERRIDES = {
    "letter_bigram_occurrences.csv": [
        "data/processed/master_letter_dataset.csv"
    ],
    "letter_bigram_frequencies.csv": [
        "data/processed/master_letter_dataset.csv"
    ],
    "word_letter_bigram_features.csv": [
        "data/processed/master_letter_dataset.csv",
        "data/processed/master_word_dataset.csv",
    ],
    "word_trigram_occurrences.csv": [
        "data/processed/master_word_dataset.csv"
    ],
    "word_trigram_frequencies.csv": [
        "data/processed/master_word_dataset.csv"
    ],
    "ayah_word_trigram_features.csv": [
        "data/processed/master_word_dataset.csv"
    ],
    "grammatical_feature_frequencies.csv": [
        "data/raw/quranic-corpus-morphology-0.4.txt"
    ],
    "lemma_occurrences.csv": [
        "data/raw/quranic-corpus-morphology-0.4.txt"
    ],
    "morphology_alignment_audit.csv": [
        "data/processed/master_word_dataset.csv",
        "data/raw/quranic-corpus-morphology-0.4.txt",
    ],
    "morphology_by_word.csv": [
        "data/raw/quranic-corpus-morphology-0.4.txt"
    ],
    "morphology_malformed_lines.csv": [
        "data/raw/quranic-corpus-morphology-0.4.txt"
    ],
    "morphology_segments.csv": [
        "data/raw/quranic-corpus-morphology-0.4.txt"
    ],
    "morphology_unmatched_master_words.csv": [
        "data/processed/master_word_dataset.csv",
        "data/raw/quranic-corpus-morphology-0.4.txt",
    ],
    "morphology_unmatched_source_words.csv": [
        "data/processed/master_word_dataset.csv",
        "data/raw/quranic-corpus-morphology-0.4.txt",
    ],
    "morphology_word_dataset.csv": [
        "data/processed/master_word_dataset.csv",
        "data/raw/quranic-corpus-morphology-0.4.txt",
    ],
    "part_of_speech_frequencies.csv": [
        "data/raw/quranic-corpus-morphology-0.4.txt"
    ],
    "root_occurrences.csv": [
        "data/raw/quranic-corpus-morphology-0.4.txt"
    ],
    "word_lemmas.csv": ["data/raw/quranic-corpus-morphology-0.4.txt"],
    "word_roots.csv": ["data/raw/quranic-corpus-morphology-0.4.txt"],
}

AUXILIARY_OUTPUTS_BY_BUILDER = {
    "src/build_morphology_dataset.py": [
        "data/processed/morphology_source_metadata.json"
    ],
}

DATASET_PROVENANCE_METADATA = {
    "grammatical_feature_frequencies.csv": (
        "data/processed/morphology_source_metadata.json"
    ),
    "morphology_alignment_audit.csv": (
        "data/processed/morphology_source_metadata.json"
    ),
    "morphology_by_word.csv": "data/processed/morphology_source_metadata.json",
    "morphology_malformed_lines.csv": (
        "data/processed/morphology_source_metadata.json"
    ),
    "morphology_segments.csv": "data/processed/morphology_source_metadata.json",
    "morphology_unmatched_master_words.csv": (
        "data/processed/morphology_source_metadata.json"
    ),
    "morphology_unmatched_source_words.csv": (
        "data/processed/morphology_source_metadata.json"
    ),
    "morphology_word_dataset.csv": (
        "data/processed/morphology_source_metadata.json"
    ),
    "lemma_occurrences.csv": "data/processed/morphology_source_metadata.json",
    "part_of_speech_frequencies.csv": (
        "data/processed/morphology_source_metadata.json"
    ),
    "root_occurrences.csv": "data/processed/morphology_source_metadata.json",
    "word_lemmas.csv": "data/processed/morphology_source_metadata.json",
    "word_roots.csv": "data/processed/morphology_source_metadata.json",
}

DATASET_LIMITATIONS = {
    "letter_bigram_occurrences.csv": (
        "Only consecutive Lo-letter pairs wholly within a canonical word "
        "occurrence are represented; no cross-word transition is created."
    ),
    "letter_bigram_frequencies.csv": (
        "Counts are corpus-wide descriptive frequencies. Recompute frequencies "
        "on training partitions before using them as predictive features to "
        "avoid train/test leakage."
    ),
    "word_letter_bigram_features.csv": (
        "One-letter words have no letter-pair windows; their entropy values are "
        "undefined and intentionally missing rather than zero."
    ),
    "word_trigram_occurrences.csv": (
        "Only consecutive windows wholly within an ayah are represented; no "
        "cross-ayah transition is created. Token strings inherit the master "
        "word table's normalized_word representation."
    ),
    "word_trigram_frequencies.csv": (
        "Counts are corpus-wide descriptive frequencies. Recompute frequencies "
        "on training partitions before using them as predictive features to "
        "avoid train/test leakage."
    ),
    "ayah_word_trigram_features.csv": (
        "Ayahs with fewer than three words have no trigram windows; their "
        "entropy values are undefined and intentionally missing rather than zero."
    ),
    "advanced_ayah_features.csv": (
        "word_count is replaced with the letter-bearing occurrence count, but "
        "previous_word_count, next_word_count, word_count differences and ratios, "
        "word_count moving averages, word_direction, and average_letters_per_word "
        "are inherited from the legacy raw whitespace-token table. Use explicitly "
        "named canonical-denominator fields for new analyses; do not assume these "
        "legacy neighboring features use the current word_count unit."
    ),
    "master_ayah_dataset.csv": (
        "word_count is retained as the raw whitespace-token count for compatibility; "
        "use letter_bearing_word_count for canonical word-occurrence joins."
    ),
    "master_surah_dataset.csv": (
        "Word totals and distribution statistics aggregate the legacy raw "
        "whitespace-token word_count, not letter-bearing word occurrences."
    ),
    "master_letter_dataset.csv": (
        "Legacy word_position is a raw whitespace coordinate. Use "
        "word_position_in_ayah for canonical joins to master word occurrences."
    ),
    "morphology_word_dataset.csv": (
        "Only strict one-to-one morphology annotations are joined. Source-omitted "
        "basmalah tokens and known many-to-one tokenization differences remain "
        "unannotated; coverage is 77,425/77,881 master word occurrences."
    ),
    "morphology_unmatched_master_words.csv": (
        "Contains 448 source-omitted basmalah master tokens and 8 master tokens "
        "quarantined for four source tokenization differences."
    ),
    "morphology_unmatched_source_words.csv": (
        "Contains four morphology source words that each combine two master tokens; "
        "they are retained without assigning morphology to either token."
    ),
    "morphology_malformed_lines.csv": (
        "Zero malformed records are expected for the current source. Earlier "
        "whitespace parsing misclassified 208 empty-form annotations; the current "
        "tab-delimited parser preserves them as valid records."
    ),
    "morphology_by_word.csv": (
        "Rows use morphology-source word positions before master alignment. Join "
        "to canonical master words only through morphology_word_dataset."
    ),
    "morphology_segments.csv": (
        "Word positions use the source morphology coordinate convention, not "
        "canonical master word positions."
    ),
    "root_occurrences.csv": (
        "Rows are expanded by root label and use morphology-source word positions; "
        "do not join directly to canonical master word positions."
    ),
    "lemma_occurrences.csv": (
        "Rows are expanded by lemma label and use morphology-source word positions; "
        "do not join directly to canonical master word positions."
    ),
    "unified_morphology_word_dataset.csv": (
        "Overlapping full-word view with selected morphology fields. Missing "
        "morphology strings are serialized as blanks; use "
        "has_morphology_annotation to distinguish unannotated words. Explicit "
        "empty-form segment fields are available in morphology_word_dataset."
    ),
    "unified_root_occurrences.csv": (
        "One row per canonical word occurrence with a non-empty root field; "
        "pipe-delimited multiple roots are not exploded into separate rows."
    ),
    "unified_lemma_occurrences.csv": (
        "One row per canonical word occurrence with a non-empty lemma field; "
        "pipe-delimited multiple lemmas are not exploded into separate rows."
    ),
    "unified_root_frequencies.csv": (
        "Frequency groups use the complete pipe-delimited root string, so "
        "multi-root words are counted as a combined category."
    ),
    "unified_lemma_frequencies.csv": (
        "Frequency groups use the complete pipe-delimited lemma string, so "
        "multi-lemma words are counted as a combined category."
    ),
    "unified_pos_frequencies.csv": (
        "Frequency groups use the complete pipe-delimited POS string, so "
        "multi-POS words are counted as a combined category."
    ),
}


DATASET_KEY_OVERRIDES = {
    "word_letter_bigram_features.csv": [
        "surah",
        "ayah",
        "word_position_in_ayah",
    ],
    "letter_bigram_occurrences.csv": [
        "surah",
        "ayah",
        "word_position_in_ayah",
        "bigram_start_letter_position",
    ],
    "letter_bigram_frequencies.csv": ["letter_1", "letter_2"],
    "ayah_word_trigram_features.csv": ["surah", "ayah"],
    "word_trigram_occurrences.csv": [
        "surah",
        "ayah",
        "trigram_start_word_position_in_ayah",
    ],
    "word_trigram_frequencies.csv": ["word_1", "word_2", "word_3"],
    "grammatical_feature_frequencies.csv": ["grammatical_feature"],
    "part_of_speech_frequencies.csv": ["part_of_speech"],
    "lemma_occurrences.csv": [
        "surah",
        "ayah",
        "word_position_in_ayah",
        "lemma",
    ],
    "root_occurrences.csv": ["surah", "ayah", "word_position_in_ayah", "root"],
    "unified_lemma_by_surah.csv": ["lemma", "surah"],
    "unified_pos_by_surah.csv": ["part_of_speech", "surah"],
    "unified_pos_frequencies.csv": ["part_of_speech"],
    "word_adjacency_pairs.csv": ["preceding_word", "following_word"],
    "word_cooccurrence_pairs.csv": ["word_a", "word_b"],
    "word_pair_surah_distribution.csv": ["word_a", "word_b", "surah"],
    "word_surah_distribution.csv": ["normalized_word", "surah"],
    "ayah_feature_arithmetic.csv": ["surah", "ayah", "feature"],
    "ayah_position_pairwise_tests.csv": ["measurement", "group_1", "group_2"],
    "ayah_position_summary.csv": ["position_group"],
    "cross_scale_feature_inventory.csv": ["dataset_name"],
    "global_numerical_totals.csv": ["metric"],
    "global_sequential_trend_tests.csv": ["sample", "measure"],
    "morphology_pos_quality_statistics.csv": ["part_of_speech"],
    "morphology_alignment_audit.csv": ["morphology_alignment_status"],
    "morphology_quality_coverage.csv": ["field"],
    "morphology_quality_summary.csv": ["metric"],
    "root_coverage_bias_tests.csv": ["test"],
    "root_coverage_by_frequency_group.csv": ["frequency_group"],
    "root_coverage_by_pos.csv": ["POS_labels"],
    "root_coverage_by_word_length.csv": ["word_length"],
    "root_coverage_word_type_categories.csv": ["coverage_category"],
    "surah_number_properties.csv": ["surah_number"],
    "surah_numeric_spearman_matrix.csv": ["Unnamed: 0"],
    "long_cluster_letter_differences.csv": ["Unnamed: 0"],
    "unified_root_by_surah.csv": ["root", "surah"],
    "surah_remainder_distributions.csv": ["feature", "divisor", "remainder"],
    "ayah_three_length_sequences.csv": ["surah", "starting_ayah"],
}


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def csv_shape(path):
    with path.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source)
        try:
            columns = next(reader)
        except StopIteration:
            return [], 0, []
        rows = sum(1 for _ in reader)
    empty_headers = [
        f"Unnamed: {index}" for index, name in enumerate(columns) if not name
    ]
    normalized_columns = [
        name if name else f"Unnamed: {index}"
        for index, name in enumerate(columns)
    ]
    return normalized_columns, rows, empty_headers


def _scripts():
    return {
        path: path.read_text(encoding="utf-8", errors="replace")
        for root in SOURCE_ROOTS
        for path in root.rglob("*.py")
        if "__pycache__" not in path.parts
    }


def _manifest_for(dataset_path):
    candidates = [
        dataset_path.with_name(f"{dataset_path.stem}.manifest.json"),
        dataset_path.with_name(f"{dataset_path.stem}_manifest.json"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def _builder_candidates(dataset_path, scripts, manifest):
    declared_scripts = DATASET_BUILDER_OVERRIDES.get(dataset_path.name)
    relative_path = str(dataset_path.relative_to(ROOT))
    for pattern, scripts_for_path in DATASET_BUILDER_PATH_OVERRIDES:
        if pattern.fullmatch(relative_path):
            declared_scripts = scripts_for_path
            break
    if declared_scripts:
        paths_by_relative_name = {
            str(path.relative_to(ROOT)): path for path in scripts
        }
        missing_scripts = [
            script for script in declared_scripts if script not in paths_by_relative_name
        ]
        if missing_scripts:
            raise FileNotFoundError(
                f"Declared builder script(s) are missing: {missing_scripts}"
            )
        return [paths_by_relative_name[script] for script in declared_scripts], {}

    if manifest:
        payload = json.loads(manifest.read_text(encoding="utf-8"))
        declared = payload.get("builder")
        if declared:
            matches = [
                path for path in scripts if path.name == Path(declared).name
            ]
            return matches, payload
        else:
            return [], payload

    matches = []
    quoted_path_patterns = [
        rf"""["']{re.escape(dataset_path.name)}["']""",
        rf"""["']{re.escape(relative_path)}["']""",
    ]
    for path, text in scripts.items():
        if dataset_path.name not in text:
            continue
        is_output = any(
            any(re.search(pattern, line) for pattern in quoted_path_patterns)
            and (
                re.search(r"\b\w*OUTPUT\w*\s*=", line, flags=re.IGNORECASE)
                or re.search(r"\b\w*FREQUENCY\w*\s*=", line, flags=re.IGNORECASE)
                or ".to_csv(" in line
            )
            for line in text.splitlines()
        )
        if is_output:
            matches.append(path)
    return matches, {}


def _source_datasets(
    builder_paths,
    scripts,
    dataset_path,
    manifest_payload,
    known_sources,
    outputs_by_builder,
):
    source_override = DATASET_SOURCE_OVERRIDES.get(dataset_path.name)
    if source_override:
        missing_sources = [
            source for source in source_override if not (ROOT / source).exists()
        ]
        if missing_sources:
            raise FileNotFoundError(
                f"Declared source dataset(s) are missing: {missing_sources}"
            )
        return sorted(source_override)

    declared = manifest_payload.get("input_files", [])
    if manifest_payload.get("source_file"):
        declared = [
            *declared,
            {
                "path": manifest_payload["source_file"],
                "sha256": manifest_payload.get("source_sha256"),
            },
        ]
    sources = []
    for item in declared:
        relative = item.get("path") if isinstance(item, dict) else item
        if relative:
            sources.append(str(relative))

    if not sources:
        known_by_name = {}
        for path in known_sources:
            known_by_name.setdefault(path.name, []).append(path)
        for builder in builder_paths:
            text = scripts[builder]
            generated_paths = outputs_by_builder.get(builder, set())
            basenames = set(
                re.findall(r"""["']([^"']+\.(?:csv|txt|json))["']""", text)
            )
            for basename in sorted(basenames):
                name = Path(basename).name
                containing_lines = [
                    line
                    for line in text.splitlines()
                    if basename in line
                ]
                if containing_lines and all(
                    re.search(
                        r"\b\w*(?:OUTPUT|FREQUENCY)\w*\s*=",
                        line,
                        flags=re.IGNORECASE,
                    )
                    for line in containing_lines
                ):
                    continue
                for source in known_by_name.get(name, []):
                    if source != dataset_path and source not in generated_paths:
                        sources.append(str(source.relative_to(ROOT)))
    return sorted(set(sources))


def _related_scripts(dataset_path, scripts, kind):
    if kind == "audit":
        paths = [
            path
            for path in scripts
            if (path.parent.name == "audit" or path.name.startswith("audit_"))
            and dataset_path.name in scripts[path]
        ]
    else:
        paths = [
            path
            for path in scripts
            if path.parent.name == "tests"
            and (
                dataset_path.name in scripts[path]
                or dataset_path.stem.replace("_features", "") in path.stem
            )
        ]
    return sorted(str(path.relative_to(ROOT)) for path in paths)


def _infer_definition(column, dataset_name):
    override = DATASET_COLUMN_OVERRIDES.get(dataset_name, {}).get(column)
    if override:
        return override, "curated"
    dataset_definition = DATASET_COLUMN_DEFINITIONS.get(dataset_name, {}).get(column)
    if dataset_definition:
        return dataset_definition, "curated"
    if column in CURATED_COLUMNS:
        return CURATED_COLUMNS[column], "curated"
    if dataset_name == "advanced_ayah_features.csv":
        if column.startswith("letter_count_"):
            glyph = column.removeprefix("letter_count_")
            return f"Count of Unicode letter glyph `{glyph}` in the ayah.", "curated"
        if column.startswith("letter_relative_frequency_"):
            glyph = column.removeprefix("letter_relative_frequency_")
            return (
                f"Count of Unicode letter glyph `{glyph}` divided by the ayah's "
                "total Lo-letter count.",
                "curated",
            )
    if column.startswith("is_") or column.startswith("has_"):
        return f"Boolean indicator for {column.removeprefix('is_').removeprefix('has_').replace('_', ' ')}.", "name-inferred"
    if column.endswith("_count") or column.endswith("_frequency"):
        return f"Count or frequency of {column.removesuffix('_count').removesuffix('_frequency').replace('_', ' ')}; confirm unit and denominator in its builder.", "name-inferred"
    if column.endswith("_rate") or column.endswith("_ratio") or column.endswith("_proportion"):
        return f"Normalized measure for {column.removesuffix('_rate').removesuffix('_ratio').removesuffix('_proportion').replace('_', ' ')}; denominator must be checked in the builder.", "name-inferred"
    if column.endswith("_p") or "p_value" in column or "permutation_p" in column:
        return (
            "Statistical p-value column; test family and assumptions require "
            "review in its analysis metadata.",
            "name-inferred",
        )
    if column.endswith("_position") or "position_" in column:
        return f"Position coordinate: {column.replace('_', ' ')}; coordinate convention is dataset-specific.", "name-inferred"
    if column.startswith("Unnamed:"):
        return "Unlabeled serialized index column; likely an accidental index export.", "name-inferred"
    return (
        f"No curated definition is available for `{column}`. The column name and "
        "builder script are recorded, but this field needs a family-level definition "
        "before validated research use."
    ), "undocumented"


def _primary_key(path, columns, declared):
    if declared and all(column in columns for column in declared):
        key = declared
        data = pd.read_csv(path, usecols=key)
        verified = not data.isna().any().any() and not data.duplicated(key).any()
        return key, "manifest", bool(verified)
    if not declared:
        curated = DATASET_KEY_OVERRIDES.get(path.name, [])
        if curated and all(column in columns for column in curated):
            data = pd.read_csv(path, usecols=curated)
            verified = not data.isna().any().any() and not data.duplicated(curated).any()
            return curated, "catalog-curated-candidate", bool(verified)

    candidates = [
        ["surah", "ayah", "word_position_in_ayah", "word_letter_position"],
        ["surah", "ayah", "word_position_in_ayah", "segment_position"],
        ["surah", "ayah", "word_position_in_ayah", "feature"],
        ["surah", "ayah", "word_position_in_ayah", "grammatical_feature"],
        ["surah", "ayah", "ayah_letter_position"],
        ["feature", "detrending_degree"],
        ["feature", "block_size"],
        ["feature", "divisor"],
        ["feature", "surah"],
        ["feature", "sample"],
        ["feature", "method"],
        ["feature_1", "feature_2"],
        ["surah", "ayah", "letter"],
        ["surah", "ayah", "word_position_in_ayah", "letter"],
        ["surah", "ayah", "word", "first_position", "second_position"],
        ["surah", "ayah", "word", "first_position"],
        ["surah", "ayah", "word_position_in_ayah"],
        ["surah", "ayah", "word_position_in_ayah", "grammatical_feature"],
        ["surah", "ayah", "feature"],
        ["surah", "ayah", "letter"],
        ["surah", "ayah", "word"],
        ["surah", "ayah", "measurement"],
        ["surah", "ayah", "position_group"],
        ["surah", "ayah"],
        ["surah", "word_position_in_ayah"],
        ["surah", "letter"],
        ["surah", "measurement"],
        ["surah", "position_group"],
        ["surah", "word"],
        ["surah", "feature"],
        ["surah", "seed", "letter"],
        ["surah", "feature", "seed"],
        ["surah"],
        ["feature"],
        ["letter"],
        ["seed", "letter"],
        ["normalized_word"],
        ["root"],
        ["lemma"],
    ]
    viable = [
        candidate
        for candidate in candidates
        if all(column in columns for column in candidate)
    ]
    for candidate in viable:
        data = pd.read_csv(path, usecols=candidate)
        if not data.isna().any().any() and not data.duplicated(candidate).any():
            return candidate, "inferred-unique-candidate", True
    return (viable[0], "inferred-nonunique-candidate", False) if viable else (
        [],
        "not-declared",
        False,
    )


def _classify(
    relative_path, manifest_payload, audit_scripts, test_scripts, columns
):
    layer = relative_path.split("/", 1)[0]
    if layer == "data":
        layer = relative_path.split("/", 2)[1]
    if layer == "validated":
        status = (
            "validated-artifact"
            if manifest_payload and audit_scripts and test_scripts
            else "validation-incomplete"
        )
        research_class = "validated"
    elif layer == "results":
        status = "analysis-output; not a validated feature dataset"
        research_class = (
            "inferential"
            if any(
                "p_value" in column
                or "permutation_p" in column
                or column.endswith("_p")
                for column in columns
            )
            else "exploratory"
        )
    elif layer == "raw":
        status = "source input; immutable"
        research_class = "source"
    else:
        if manifest_payload and audit_scripts and test_scripts:
            status = "validated artifact stored in the processed layer"
            research_class = "validated"
        else:
            status = (
                "processed and audited"
                if audit_scripts
                else "processed legacy output; no matched dataset-specific audit"
            )
            research_class = "processed"
    return layer, status, research_class


# Git-ignored third-party clones are not project datasets; each file actually
# used from them is recorded with path + sha256 in the atlas/world manifests.
EXCLUDED_RAW = ROOT / "data" / "raw" / "github"


def _excluded(path):
    return EXCLUDED_RAW in path.parents


def build_catalog():
    scripts = _scripts()
    all_csvs = sorted(
        path
        for root in DATASET_ROOTS
        for path in root.rglob("*.csv")
        if path.is_file() and not _excluded(path)
    )
    known_sources = sorted(
        [
            path
            for root in [ROOT / "data", ROOT / "results"]
            for path in root.rglob("*")
            if path.is_file()
            and not _excluded(path)
            and path.suffix.lower() in {".csv", ".txt", ".json"}
            and not path.name.endswith(".manifest.json")
        ]
    )
    builder_cache = {}
    outputs_by_builder = {}
    for path in all_csvs:
        manifest_path = _manifest_for(path)
        builder_paths, manifest_payload = _builder_candidates(
            path, scripts, manifest_path
        )
        builder_cache[path] = (manifest_path, builder_paths, manifest_payload)
        for builder in builder_paths:
            outputs_by_builder.setdefault(builder, set()).add(path)
    paths_by_relative_name = {
        str(path.relative_to(ROOT)): path for path in scripts
    }
    for script, output_paths in AUXILIARY_OUTPUTS_BY_BUILDER.items():
        if script not in paths_by_relative_name:
            raise FileNotFoundError(f"Declared builder script is missing: {script}")
        builder = paths_by_relative_name[script]
        outputs_by_builder.setdefault(builder, set()).update(
            ROOT / output_path for output_path in output_paths
        )

    records = []
    for path in all_csvs:
        relative = str(path.relative_to(ROOT))
        columns, row_count, empty_header_columns = csv_shape(path)
        manifest_path, builder_paths, manifest_payload = builder_cache[path]
        declared_key = (
            manifest_payload.get("key_columns")
            or manifest_payload.get("keys")
            or []
        )
        primary_key, primary_key_source, primary_key_unique = _primary_key(
            path, columns, declared_key
        )
        audit_scripts = _related_scripts(path, scripts, "audit")
        test_scripts = _related_scripts(path, scripts, "test")
        layer, status, research_class = _classify(
            relative, manifest_payload, audit_scripts, test_scripts, columns
        )
        manifest_columns = manifest_payload.get("columns", {})
        sample = pd.read_csv(path, nrows=1000)
        column_definitions = {}
        for column in columns:
            declared = manifest_columns.get(column, {})
            if isinstance(declared, str):
                description = declared
                definition_source = "manifest"
            elif declared.get("description"):
                description = declared["description"]
                definition_source = "manifest"
            else:
                description, definition_source = _infer_definition(
                    column, path.name
                )
            dtype = str(sample[column].dtype) if column in sample else "unknown"
            column_definitions[column] = {
                "dtype": dtype,
                "definition": description,
                "definition_source": definition_source,
            }

        builders = sorted(
            str(candidate.relative_to(ROOT)) for candidate in builder_paths
        )
        audit_scripts = sorted(audit_scripts)
        test_scripts = sorted(test_scripts)
        source_datasets = _source_datasets(
            builder_paths,
            scripts,
            path,
            manifest_payload,
            known_sources,
            outputs_by_builder,
        )
        limitations = (
            manifest_payload.get("limitations")
            or manifest_payload.get("provenance_policy")
            or DATASET_LIMITATIONS.get(
                path.name,
                "No dataset-specific limitations statement was found in a manifest; "
                "inspect the builder and related documentation before use.",
            )
        )
        records.append(
            {
                "file_type": "csv",
                "dataset_name": path.name,
                "file_path": relative,
                "dataset_layer": layer,
                "primary_key": primary_key,
                "primary_key_source": primary_key_source,
                "primary_key_unique": primary_key_unique,
                "row_count": row_count,
                "column_count": len(columns),
                "empty_header_columns": empty_header_columns,
                "sha256": sha256(path),
                "column_definitions": column_definitions,
                "source_datasets": source_datasets,
                "builder_scripts": builders,
                "builder_script_hashes": [
                    {"file_path": script, "sha256": sha256(ROOT / script)}
                    for script in builders
                ],
                "audit_scripts": audit_scripts,
                "audit_script_hashes": [
                    {"file_path": script, "sha256": sha256(ROOT / script)}
                    for script in audit_scripts
                ],
                "test_coverage": test_scripts,
                "test_script_hashes": [
                    {"file_path": script, "sha256": sha256(ROOT / script)}
                    for script in test_scripts
                ],
                "validation_status": status,
                "provenance": {
                    "manifest": (
                        str(manifest_path.relative_to(ROOT)) if manifest_path else None
                    ),
                    "metadata_file": DATASET_PROVENANCE_METADATA.get(path.name),
                    "manifest_provenance": limitations,
                },
                "limitations": limitations,
                "research_class": research_class,
                "undocumented_columns": [
                    column
                    for column, definition in column_definitions.items()
                    if definition["definition_source"] == "undocumented"
                ],
            }
        )
    for path in sorted((ROOT / "data" / "raw").rglob("*")):
        if not path.is_file() or path.name == "SHA256SUMS.txt" or _excluded(path):
            continue
        records.append(
            {
                "file_type": path.suffix.lstrip(".") or "source",
                "dataset_name": path.name,
                "file_path": str(path.relative_to(ROOT)),
                "dataset_layer": "raw",
                "primary_key": [],
                "primary_key_source": "not-applicable",
                "primary_key_unique": False,
                "row_count": None,
                "column_count": None,
                "empty_header_columns": [],
                "sha256": sha256(path),
                "column_definitions": {},
                "source_datasets": [],
                "builder_scripts": [],
                "builder_script_hashes": [],
                "audit_scripts": [],
                "audit_script_hashes": [],
                "test_coverage": [],
                "test_script_hashes": [],
                "validation_status": "source input; immutable",
                "provenance": {
                    "manifest": None,
                    "manifest_provenance": (
                        "Original source input; see data/raw/SHA256SUMS.txt."
                    ),
                },
                "limitations": (
                    "Raw source preserved as provided; interpretation and "
                    "licensing details require source documentation."
                ),
                "research_class": "source",
                "undocumented_columns": [],
            }
        )
    records.sort(key=lambda record: record["file_path"])
    return records


def render_markdown(records):
    lines = [
        "# Project Feature and Dataset Catalog",
        "",
        "Generated by `src/build_feature_catalog.py`. CSV row and column counts,",
        "dtypes, checksums, and available column descriptions are collected from",
        "the current repository. A field marked `undocumented` is an explicit",
        "documentation gap, not an asserted semantic definition.",
        "Checksums describe the current working tree, including any local changes;",
        "this catalog is not a clean-release lockfile.",
        "",
        "## Summary",
        "",
        "| Layer | Datasets |",
        "| --- | ---: |",
    ]
    layers = sorted({record["dataset_layer"] for record in records})
    for layer in layers:
        lines.append(
            f"| `{layer}` | {sum(record['dataset_layer'] == layer for record in records)} |"
        )
    lines.extend(["", "## Datasets", ""])
    for record in records:
        builder_hashes = "; ".join(
            f"`{item['file_path']}`: `{item['sha256']}`"
            for item in record.get("builder_script_hashes", [])
        ) or "None mapped"
        lines.extend(
            [
                f"### `{record['dataset_name']}`",
                "",
                f"- **Path:** `{record['file_path']}`",
                f"- **Layer / class:** `{record['dataset_layer']}` / `{record['research_class']}`",
                "- **Rows × columns:** "
                + (
                    f"{record['row_count']:,} × {record['column_count']:,}"
                    if record["row_count"] is not None
                    else "Not tabular source"
                ),
                f"- **Primary key:** {', '.join(f'`{key}`' for key in record['primary_key']) or 'Not declared'}",
                f"- **Key declaration / uniqueness:** {record['primary_key_source']} / {record['primary_key_unique']}",
                f"- **Blank CSV headers:** {', '.join(f'`{name}`' for name in record['empty_header_columns']) or 'None'}",
                f"- **Validation:** {record['validation_status']}",
                f"- **Builder(s):** {', '.join(f'`{item}`' for item in record['builder_scripts']) or 'Not mapped'}",
                f"- **Builder code SHA-256:** {builder_hashes}",
                f"- **Audit(s):** {', '.join(f'`{item}`' for item in record['audit_scripts']) or 'Not mapped'}",
                f"- **Test coverage:** {', '.join(f'`{item}`' for item in record['test_coverage']) or 'Not mapped'}",
                f"- **Source datasets:** {', '.join(f'`{item}`' for item in record['source_datasets']) or 'Not discovered'}",
                f"- **Provenance metadata:** `{record['provenance'].get('metadata_file') or 'Not separate'}`",
                f"- **Provenance / limitations:** {record['limitations']}",
                f"- **SHA-256:** `{record['sha256']}`",
                "",
                "| Column | Dtype | Definition | Status |",
                "| --- | --- | --- | --- |",
            ]
        )
        for column, definition in record["column_definitions"].items():
            text = definition["definition"].replace("|", "\\|").replace("\n", " ")
            lines.append(
                f"| `{column}` | `{definition['dtype']}` | {text} | "
                f"{definition['definition_source']} |"
            )
        if record["undocumented_columns"]:
            lines.extend(
                [
                    "",
                    "**Definition gaps:** "
                    + ", ".join(f"`{column}`" for column in record["undocumented_columns"]),
                ]
            )
        lines.append("")
    return "\n".join(lines).rstrip()


def main():
    records = build_catalog()
    CATALOG_JSON.write_text(
        json.dumps(
            {
                "catalog_version": 1,
                "generated_by": "src/build_feature_catalog.py",
                "snapshot_scope": (
                    "Checksums and metadata describe the current working tree, "
                    "including pre-existing local changes; this is not a clean "
                    "release lockfile."
                ),
                "dataset_count": len(records),
                "datasets": records,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    CATALOG_MARKDOWN.write_text(render_markdown(records) + "\n", encoding="utf-8")
    print(f"Cataloged {len(records)} CSV datasets.")
    print(f"Wrote {CATALOG_JSON.relative_to(ROOT)}")
    print(f"Wrote {CATALOG_MARKDOWN.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
