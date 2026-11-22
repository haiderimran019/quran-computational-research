import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm

df = pd.read_csv("results/surah_length_relationships.csv")

# Prepare variables
df["log_ayah_count"] = np.log(df["ayah_count"])

X = sm.add_constant(df["log_ayah_count"])
y = df["mean_letters"]

# Weighted regression:
# Surahs with more ayahs receive greater weight because
# their average ayah length is generally estimated more precisely.
model = sm.WLS(y, X, weights=df["ayah_count"]).fit(cov_type="HC3")

df["predicted_mean_letters"] = model.predict(X)

df["residual"] = df["mean_letters"] - df["predicted_mean_letters"]

# Standardize residuals for comparison
residual_std = df["residual"].std()

df["standardized_residual"] = df["residual"] / residual_std

# Rank surahs by residual
df["residual_rank"] = df["residual"].rank(ascending=False, method="min").astype(int)

df = df.sort_values("standardized_residual", ascending=False)

# Save results
df.to_csv("results/surah_length_residual_analysis.csv", index=False)

print("SURAH LENGTH RESIDUAL ANALYSIS")
print("================================")

print("\nREGRESSION MODEL")
print("----------------")
print(model.summary())

print("\nSURahs WITH HIGHEST POSITIVE RESIDUALS")
print("--------------------------------------")

print(
    df.head(10)[
        [
            "surah",
            "ayah_count",
            "mean_letters",
            "predicted_mean_letters",
            "residual",
            "standardized_residual",
        ]
    ]
    .round(3)
    .to_string(index=False)
)

print("\nSURahs WITH HIGHEST NEGATIVE RESIDUALS")
print("--------------------------------------")

print(
    df.tail(10)
    .sort_values("standardized_residual")[
        [
            "surah",
            "ayah_count",
            "mean_letters",
            "predicted_mean_letters",
            "residual",
            "standardized_residual",
        ]
    ]
    .round(3)
    .to_string(index=False)
)

# Plot observed vs predicted
plt.figure(figsize=(10, 6))

plt.scatter(df["predicted_mean_letters"], df["mean_letters"])

minimum = min(df["predicted_mean_letters"].min(), df["mean_letters"].min())

maximum = max(df["predicted_mean_letters"].max(), df["mean_letters"].max())

plt.plot([minimum, maximum], [minimum, maximum])

plt.xlabel("Predicted Mean Letters per Ayah")
plt.ylabel("Observed Mean Letters per Ayah")
plt.title("Observed vs Predicted Surah Ayah Length")

plt.tight_layout()

plt.savefig("results/surah_length_observed_vs_predicted.png", dpi=300)

plt.close()

print("\nSAVED RESULTS")
print("-------------")
print("results/surah_length_residual_analysis.csv")
print("results/surah_length_observed_vs_predicted.png")
