"""L1 amendment: how far are the OLD labels from the written rules, by the provisional project reading?

Run:  .venv-embed/bin/python -m src.kg.studies.l1_old_labels
"""
import numpy as np
import pandas as pd

from ..common import RESULTS, ROOT, SEED, save_json

IN = ROOT / "docs/review/kg/L1"
SIZE = {"ruling_only": 423, "nature_only": 1543, "both": 192, "neither": 4078}      # verses per group in the whole Qur'an


def rates(d: pd.DataFrame, question: str, labelled: list[str]) -> dict:
    """Precision: labelled verses that are really grade 2. Recall: grade-2 verses that carry the label."""
    share = d.groupby("old_group")[question].apply(lambda x: (x == "2").mean())
    real = {g: share.get(g, 0) * n for g, n in SIZE.items()}         # estimated grade-2 verses in each group
    hit = sum(real[g] for g in labelled); total = sum(real.values())
    return {"precision": hit / sum(SIZE[g] for g in labelled), "recall": hit / total if total else np.nan, "grade_2_verses": total}


def main() -> None:
    d = pd.read_csv(IN / "project_reading.csv", dtype=str, keep_default_na=False, encoding="utf-8-sig")
    d = d.merge(pd.read_csv(IN / "key_do_not_open_first.csv", dtype=str, encoding="utf-8-sig"), on="id")
    rng = np.random.default_rng(SEED); out = {"status": "provisional: one project reading, not validated"}
    for name, labelled in (("ruling", ["ruling_only", "both"]), ("nature", ["nature_only", "both"])):
        q = f"{name}_0_1_2_unsure"; x = d[d[q] != "unsure"]; parts = [g for _, g in x.groupby("old_group")]
        boot = pd.DataFrame([rates(pd.concat([p.iloc[rng.integers(len(p), size=len(p))] for p in parts]), q, labelled) for _ in range(2000)])
        out[name] = {k: {"value": v, "low": boot[k].quantile(.025), "high": boot[k].quantile(.975)} for k, v in rates(x, q, labelled).items()}
        out[name]["grades_by_old_group"] = pd.crosstab(d.old_group, d[q]).to_dict("index")
    (RESULTS / "L1").mkdir(parents=True, exist_ok=True); save_json(out, RESULTS / "L1" / "old_labels.json")
    for n in ("ruling", "nature"):
        print(n, {k: v if k.startswith("grades") else {a: round(float(b), 3) for a, b in v.items()} for k, v in out[n].items()})


if __name__ == "__main__":
    main()
