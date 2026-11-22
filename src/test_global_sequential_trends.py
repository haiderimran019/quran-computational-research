import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

df = pd.read_csv("results/all_surah_trend_robustness.csv")

tests = []


def analyze(data, label):

    print(f"\n{label}")
    print("=" * 55)

    for measure in ["letter", "word"]:
        correlations = data[f"{measure}_spearman"].dropna()

        positive = int((correlations > 0).sum())
        negative = int((correlations < 0).sum())
        zero = int((correlations == 0).sum())

        nonzero = correlations[correlations != 0]

        # Wilcoxon signed-rank test
        wilcoxon = stats.wilcoxon(nonzero, alternative="two-sided", method="auto")

        # Exact binomial sign test
        sign_test = stats.binomtest(
            positive, n=positive + negative, p=0.5, alternative="two-sided"
        )

        # Rank-biserial effect size from Wilcoxon
        positive_rank_sum = stats.rankdata(np.abs(nonzero))[nonzero > 0].sum()

        negative_rank_sum = stats.rankdata(np.abs(nonzero))[nonzero < 0].sum()

        rank_biserial = (positive_rank_sum - negative_rank_sum) / (
            positive_rank_sum + negative_rank_sum
        )

        print(f"\n{measure.upper()} COUNTS")
        print("Positive:", positive)
        print("Negative:", negative)
        print("Zero:", zero)

        print("\nCORRELATION DISTRIBUTION")
        print("Median:", round(correlations.median(), 6))
        print("Mean:", round(correlations.mean(), 6))

        print("\nWILCOXON TEST")
        print("Statistic:", round(wilcoxon.statistic, 6))
        print("P-value:", wilcoxon.pvalue)
        print("Rank-biserial effect size:", round(rank_biserial, 6))

        print("\nBINOMIAL SIGN TEST")
        print("Statistic:", positive)
        print("P-value:", sign_test.pvalue)

        tests.append(
            {
                "sample": label,
                "measure": measure,
                "surahs": len(correlations),
                "positive": positive,
                "negative": negative,
                "median_correlation": correlations.median(),
                "mean_correlation": correlations.mean(),
                "wilcoxon_p": wilcoxon.pvalue,
                "rank_biserial": rank_biserial,
                "sign_test_p": sign_test.pvalue,
            }
        )


# All eligible surahs
analyze(df, "ALL ELIGIBLE SURAHS")

# Surahs with at least 20 ayahs
long_surahs = df[df["ayah_count"] >= 20].copy()

analyze(long_surahs, "SURAHS WITH AT LEAST 20 AYAHS")

# Correct the four Wilcoxon and four sign-test comparisons together
results = pd.DataFrame(tests)

results["wilcoxon_adjusted_p"] = multipletests(results["wilcoxon_p"], method="fdr_bh")[
    1
]

results["sign_adjusted_p"] = multipletests(results["sign_test_p"], method="fdr_bh")[1]

results.to_csv("results/global_sequential_trend_tests.csv", index=False)

print("\nMULTIPLE-TESTING CORRECTION")
print("===========================")

print(
    results[["sample", "measure", "wilcoxon_adjusted_p", "sign_adjusted_p"]]
    .round(6)
    .to_string(index=False)
)

print("\nSAVED:")
print("results/global_sequential_trend_tests.csv")

print("\nAnalysis completed.")
