import numpy as np
import pandas as pd

df = pd.read_csv("results/ayah_length_statistics.csv")

results = []
all_transitions = []
all_patterns = []

print("QURAN AYAH-LENGTH SEQUENCE ANALYSIS")
print("===================================")

for surah, group in df.groupby("surah"):
    group = group.sort_values("ayah")

    lengths = group["letter_count"].to_numpy()
    words = group["word_count"].to_numpy()

    if len(lengths) < 3:
        continue

    differences = np.diff(lengths)

    # Consecutive increases and decreases
    increases = int((differences > 0).sum())
    decreases = int((differences < 0).sum())
    unchanged = int((differences == 0).sum())

    # Local peaks and valleys
    peaks = sum(
        lengths[i] > lengths[i - 1] and lengths[i] > lengths[i + 1]
        for i in range(1, len(lengths) - 1)
    )

    valleys = sum(
        lengths[i] < lengths[i - 1] and lengths[i] < lengths[i + 1]
        for i in range(1, len(lengths) - 1)
    )

    # Consecutive direction patterns
    directions = np.sign(differences)

    direction_string = "".join(
        "+" if x > 0 else "-" if x < 0 else "0" for x in directions
    )

    # Alternation between increases and decreases
    nonzero_directions = directions[directions != 0]

    alternations = sum(
        nonzero_directions[i] != nonzero_directions[i - 1]
        for i in range(1, len(nonzero_directions))
    )

    # Beginning versus ending symmetry
    half = len(lengths) // 2

    first_half = lengths[:half]
    second_half = lengths[-half:][::-1]

    symmetry_correlation = (
        np.corrcoef(first_half, second_half)[0, 1] if half >= 2 else np.nan
    )

    symmetry_difference = np.mean(np.abs(first_half - second_half))

    # Short-long transitions
    median_length = np.median(lengths)
    short_long = (lengths > median_length).astype(int)

    short_long_transitions = int(np.sum(short_long[1:] != short_long[:-1]))

    results.append(
        {
            "surah": surah,
            "ayah_count": len(lengths),
            "total_increases": increases,
            "total_decreases": decreases,
            "unchanged_transitions": unchanged,
            "increase_rate": increases / len(differences),
            "decrease_rate": decreases / len(differences),
            "local_peaks": peaks,
            "local_valleys": valleys,
            "direction_alternations": alternations,
            "direction_alternation_rate": (
                alternations / max(1, len(nonzero_directions) - 1)
            ),
            "short_long_transitions": short_long_transitions,
            "beginning_ending_correlation": symmetry_correlation,
            "beginning_ending_mean_absolute_difference": symmetry_difference,
        }
    )

    all_transitions.append({"surah": surah, "direction_sequence": direction_string})

    # Record every consecutive three-ayah letter-count sequence
    for i in range(len(lengths) - 2):
        all_patterns.append(
            {
                "surah": surah,
                "starting_ayah": i + 1,
                "length_1": lengths[i],
                "length_2": lengths[i + 1],
                "length_3": lengths[i + 2],
                "difference_1": lengths[i + 1] - lengths[i],
                "difference_2": lengths[i + 2] - lengths[i + 1],
            }
        )

results_df = pd.DataFrame(results)

results_df.to_csv("results/ayah_sequence_statistics_by_surah.csv", index=False)

pd.DataFrame(all_transitions).to_csv(
    "results/ayah_direction_sequences.csv", index=False
)

patterns_df = pd.DataFrame(all_patterns)

patterns_df.to_csv("results/ayah_three_length_sequences.csv", index=False)

print("\nQURAN-WIDE TRANSITION STATISTICS")
print("--------------------------------")

print("Surahs analyzed:", len(results_df))

print("Total increases:", results_df["total_increases"].sum())

print("Total decreases:", results_df["total_decreases"].sum())

print("Total unchanged transitions:", results_df["unchanged_transitions"].sum())

print("\nLOCAL STRUCTURES")
print("----------------")

print("Total peaks:", results_df["local_peaks"].sum())
print("Total valleys:", results_df["local_valleys"].sum())

print(
    "Mean direction alternation rate:",
    round(results_df["direction_alternation_rate"].mean(), 5),
)

print("\nBEGINNING-END SYMMETRY")
print("----------------------")

print("Mean correlation:", round(results_df["beginning_ending_correlation"].mean(), 5))

print(
    "Mean absolute difference:",
    round(results_df["beginning_ending_mean_absolute_difference"].mean(), 3),
)

print("\nSTRONGEST SYMMETRY CANDIDATES")
print("-----------------------------")

print(
    results_df.nsmallest(10, "beginning_ending_mean_absolute_difference")[
        [
            "surah",
            "ayah_count",
            "beginning_ending_correlation",
            "beginning_ending_mean_absolute_difference",
        ]
    ]
    .round(4)
    .to_string(index=False)
)

print("\nSAVED DATASETS")
print("--------------")
print("results/ayah_sequence_statistics_by_surah.csv")
print("results/ayah_direction_sequences.csv")
print("results/ayah_three_length_sequences.csv")

print("\nAnalysis completed.")
