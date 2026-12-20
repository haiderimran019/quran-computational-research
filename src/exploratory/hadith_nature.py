"""D10 (exploratory): Which nature verses does the hadith quote?

Question 9 in docs/research_questions.md. Exploratory, not pre-registered.

Unit: ayah. An ayah counts as "quoted" when at least one hadith span covers it and that
span is (a) unambiguous (one candidate location in the Qur'an) and (b) not flagged as a
formula. Results are given for all collections, Sunni only and Shia only.

Comparisons are made within surah and at matched verse length, because longer verses
are easier for a 5-gram matcher to hit, and surahs differ a lot in how often they are
quoted. Revelation period is NOT joined here; surah strata absorb it.

Run:  python -m src.exploratory.hadith_nature
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "exploratory" / "hadith_nature"
SEED = 20261220
N_PERM = 2000


TIERS = {
    # unambiguous location, not flagged formulaic (catches dhikr formulas it misses: see docs)
    "loose": lambda q: q[(q["n_candidate_locations"] == 1) & (~q["formulaic"])],
    # PRIMARY: unambiguous AND introduced by a citation marker ("Allah revealed", "then he
    # recited ...") so the hadith is citing the ayah, not reusing a shared phrase
    "strict": lambda q: q[q["unambiguous_explicit"].astype(bool)],
}


def load(tier: str = "strict") -> pd.DataFrame:
    ayah = pd.read_csv(ROOT / "data/processed/master_ayah_dataset.csv",
                       usecols=["surah", "ayah", "word_count", "relative_position"])
    nat = pd.read_csv(ROOT / "data/processed/natural_world_mentions.csv")
    nat_ayah = nat.groupby(["surah", "ayah"]).agg(
        n_nature=("mention_id", "size"),
        domains=("domain", lambda s: sorted(set(s)))).reset_index()
    df = ayah.merge(nat_ayah, on=["surah", "ayah"], how="left")
    df["n_nature"] = df["n_nature"].fillna(0).astype(int)
    df["nature"] = (df["n_nature"] > 0).astype(int)
    df["domains"] = df["domains"].apply(lambda d: d if isinstance(d, list) else [])

    q = pd.read_csv(ROOT / "data/processed/world/hadith_quran_quotations.csv")
    q = TIERS[tier](q)
    rows = []
    for r in q.itertuples(index=False):
        if r.ayah_end < r.ayah_start:  # defensive: spans should not run backwards
            continue
        for a in range(int(r.ayah_start), int(r.ayah_end) + 1):
            rows.append((int(r.surah), a, r.tradition, r.collection, r.hadith_id))
    cov = pd.DataFrame(rows, columns=["surah", "ayah", "tradition", "collection", "hadith_id"])
    # one report quoting the same ayah twice counts once
    cov = cov.drop_duplicates(["surah", "ayah", "collection", "hadith_id"])
    for label, sub in [("all", cov), ("sunni", cov[cov.tradition == "Sunni"]),
                       ("shia", cov[cov.tradition.str.startswith("Shia")])]:
        c = sub.groupby(["surah", "ayah"]).size().rename(f"q_{label}")
        df = df.merge(c, on=["surah", "ayah"], how="left")
        df[f"q_{label}"] = df[f"q_{label}"].fillna(0).astype(int)
        df[f"quoted_{label}"] = (df[f"q_{label}"] > 0).astype(int)
    df["log_len"] = np.log(df["word_count"])
    df["len_q"] = df.groupby("surah")["word_count"].transform(
        lambda s: pd.qcut(s.rank(method="first"), q=min(5, len(s)), labels=False))
    return df


def stratified_perm(df: pd.DataFrame, flag: str, outcome: str, rng) -> dict:
    """Difference in quoted rate (flag=1 minus flag=0), with the flag shuffled within
    surah x length-quintile strata. Also the stratum-weighted (matched) difference."""
    obs = df.loc[df[flag] == 1, outcome].mean() - df.loc[df[flag] == 0, outcome].mean()
    groups = df.groupby(["surah", "len_q"]).indices
    y = df[outcome].to_numpy()
    f = df[flag].to_numpy()

    def matched(fl):
        num = den = 0.0
        for idx in groups.values():
            ff = fl[idx]
            k = ff.sum()
            if 0 < k < len(idx):
                yy = y[idx]
                num += k * (yy[ff == 1].mean() - yy[ff == 0].mean())
                den += k
        return num / den if den else np.nan

    obs_m = matched(f)
    perm = np.empty(N_PERM)
    fl = f.copy()
    for i in range(N_PERM):
        for idx in groups.values():
            fl[idx] = rng.permutation(f[idx])
        perm[i] = matched(fl)
    p = (np.sum(np.abs(perm) >= abs(obs_m)) + 1) / (N_PERM + 1)
    return {"raw_rate_diff": obs, "matched_rate_diff": obs_m,
            "rate_flag1": df.loc[df[flag] == 1, outcome].mean(),
            "rate_flag0": df.loc[df[flag] == 0, outcome].mean(),
            "n_flag1": int(f.sum()), "perm_p_two_sided": p}


def main() -> None:
    for tier in ["strict", "loose"]:
        run(tier)


def run(tier: str) -> None:
    out = OUT / tier
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    df = load(tier)
    print(f"===== tier: {tier} =====")

    # 1. Overall: are nature ayahs quoted more or less?
    rows = []
    for t in ["all", "sunni", "shia"]:
        r = stratified_perm(df, "nature", f"quoted_{t}", rng)
        m = smf.logit(f"quoted_{t} ~ nature + log_len + relative_position + C(surah)",
                      data=df[df.groupby("surah")[f"quoted_{t}"].transform("max") > 0]
                      ).fit(disp=0, maxiter=200)
        r.update({"tradition": t, "logit_or_nature": float(np.exp(m.params["nature"])),
                  "logit_ci_low": float(np.exp(m.conf_int().loc["nature", 0])),
                  "logit_ci_high": float(np.exp(m.conf_int().loc["nature", 1])),
                  "logit_p": float(m.pvalues["nature"])})
        rows.append(r)
    overall = pd.DataFrame(rows)
    overall.to_csv(out / "d10_overall.csv", index=False)

    # 2. By nature domain (ayah has >=1 mention in domain), vs non-nature ayahs
    doms = sorted({d for ds in df["domains"] for d in ds})
    drows = []
    for d in doms:
        flag = f"dom_{d}"
        df[flag] = df["domains"].apply(lambda ds, d=d: int(d in ds))
        sub = df[(df[flag] == 1) | (df["nature"] == 0)].copy()
        r = stratified_perm(sub, flag, "quoted_all", rng)
        r["domain"] = d
        drows.append(r)
    dom = pd.DataFrame(drows).sort_values("matched_rate_diff")
    # Holm correction across domains
    srt = dom.sort_values("perm_p_two_sided")
    k = len(srt)
    adj = (srt["perm_p_two_sided"].to_numpy() * (k - np.arange(k))).clip(max=1)
    srt["holm_p"] = np.maximum.accumulate(adj)
    dom = srt.sort_values("matched_rate_diff")
    dom.to_csv(out / "d10_by_domain.csv", index=False)

    # 2b. Among nature ayahs only: does the FRAME predict being quoted?
    #     ruling = 2MP imperative or "O you who believe"; appeal = "have you not ...?" or a
    #     verb of seeing (same definitions as the confirmatory C2/C3 tests, no period labels)
    from src.confirmatory.natural_world_period import build_ayahs
    fr = build_ayahs()[["surah", "ayah", "ruling", "appeal"]]
    nat = df[df["nature"] == 1].merge(fr, on=["surah", "ayah"], how="left")
    for c in ["ruling", "appeal"]:
        nat[c] = nat[c].fillna(False).astype(int)
    nat["len_q"] = nat.groupby("surah")["word_count"].transform(
        lambda s: pd.qcut(s.rank(method="first"), q=min(3, len(s)), labels=False))
    frows = []
    for c in ["ruling", "appeal"]:
        for t in ["all", "sunni", "shia"]:
            r = stratified_perm(nat, c, f"quoted_{t}", rng)
            r.update({"frame": c, "tradition": t})
            frows.append(r)
    pd.DataFrame(frows).to_csv(out / "d10_frame_within_nature.csv", index=False)
    print(pd.DataFrame(frows).round(4).to_string())

    # 3. Most-quoted nature ayahs (for human reading)
    top = df[df["nature"] == 1].sort_values("q_all", ascending=False).head(40)
    top[["surah", "ayah", "word_count", "n_nature", "q_all", "q_sunni", "q_shia", "domains"]] \
        .to_csv(out / "d10_top_quoted_nature_ayahs.csv", index=False)

    df.drop(columns=[c for c in df.columns if c.startswith("dom_")] + ["domains"]) \
        .to_csv(out / "d10_ayah_table.csv", index=False)
    print(overall.round(4).to_string())
    print(dom.round(4).to_string())
    print(top.head(20)[["surah", "ayah", "q_all", "q_sunni", "q_shia", "domains"]].to_string())


if __name__ == "__main__":
    main()
