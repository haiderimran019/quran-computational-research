from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
RESULTS = ROOT / "results"

OUTPUT = RESULTS / "cross_scale_feature_inventory.csv"
SUMMARY_OUTPUT = RESULTS / "cross_scale_inventory_summary.txt"

RESULTS.mkdir(parents=True, exist_ok=True)

CATEGORY_RULES = {
    "ayah": ["ayah"],
    "surah": ["surah"],
    "letter": ["letter"],
    "word": ["word"],
    "morphology": ["morphology", "root", "lemma", "pos", "grammar"],
    "relationship": ["cooccurrence", "adjacency", "relationship", "pair"],
    "sequence": ["sequence", "continuity", "trend", "position"],
    "feature_engineering": ["advanced", "feature", "master"],
    "external_science": ["astronomy", "biology", "earth", "physics", "science"],
    "hadith": ["hadith"],
    "tafsir": ["tafsir"],
    "historical": ["history", "historical", "archaeology"],
    "geography": ["geography", "geographic"],
    "other": [],
}


def categorize(filename):
    name = filename.lower()

    for category, keywords in CATEGORY_RULES.items():
        if category == "other":
            continue

        if any(keyword in name for keyword in keywords):
            return category

    return "other"


def inspect_file(path, source_type):
    try:
        df = pd.read_csv(path, low_memory=False)

        return {
            "dataset_name": path.name,
            "relative_path": str(path.relative_to(ROOT)),
            "source_type": source_type,
            "category": categorize(path.name),
            "rows": len(df),
            "columns_count": len(df.columns),
            "columns": " | ".join(map(str, df.columns)),
            "file_size_mb": round(path.stat().st_size / (1024 * 1024), 4),
            "inspection_status": "success",
            "error": "",
        }

    except Exception as exc:
        return {
            "dataset_name": path.name,
            "relative_path": str(path.relative_to(ROOT)),
            "source_type": source_type,
            "category": categorize(path.name),
            "rows": None,
            "columns_count": None,
            "columns": "",
            "file_size_mb": round(path.stat().st_size / (1024 * 1024), 4),
            "inspection_status": "failed",
            "error": str(exc),
        }


print("BUILDING CROSS-SCALE FEATURE INVENTORY")
print("=" * 75)

records = []

for folder, source_type in [
    (RAW, "raw"),
    (PROCESSED, "processed"),
]:
    if not folder.exists():
        print(f"\nMissing directory: {folder}")
        continue

    files = sorted(folder.glob("*.csv"))

    print(f"\n{source_type.upper()} DATASETS")
    print("-" * 75)
    print("CSV files found:", len(files))

    for path in files:
        record = inspect_file(path, source_type)
        records.append(record)

        print(
            f"{path.name:<45} rows={record['rows']!s:<10} category={record['category']}"
        )


inventory = pd.DataFrame(records)

if inventory.empty:
    raise ValueError("No CSV datasets were found.")

inventory.to_csv(OUTPUT, index=False)


print("\nINVENTORY SUMMARY")
print("=" * 75)

category_summary = (
    inventory.groupby(["source_type", "category"])
    .agg(
        dataset_count=("dataset_name", "count"),
        total_rows=("rows", "sum"),
    )
    .reset_index()
)

print(category_summary.to_string(index=False))


print("\nDATASET QUALITY CHECK")
print("-" * 75)

successful = (inventory["inspection_status"] == "success").sum()

failed = (inventory["inspection_status"] == "failed").sum()

print("Total datasets:", len(inventory))
print("Successfully inspected:", successful)
print("Failed inspections:", failed)


print("\nRESEARCH LAYER COVERAGE")
print("-" * 75)

for category in CATEGORY_RULES:
    subset = inventory[inventory["category"] == category]

    print(f"{category:<25} {len(subset)} datasets")


with open(SUMMARY_OUTPUT, "w", encoding="utf-8") as f:
    f.write("CROSS-SCALE FEATURE INVENTORY\n")
    f.write("=" * 75 + "\n\n")

    f.write(f"Total datasets: {len(inventory)}\n")
    f.write(f"Successful inspections: {successful}\n")
    f.write(f"Failed inspections: {failed}\n\n")

    f.write("CATEGORY SUMMARY\n")
    f.write("-" * 75 + "\n")

    f.write(category_summary.to_string(index=False))

    f.write("\n\nRESEARCH LAYER COVERAGE\n")
    f.write("-" * 75 + "\n")

    for category in CATEGORY_RULES:
        subset = inventory[inventory["category"] == category]

        f.write(f"{category}: {len(subset)} datasets\n")

    f.write("\n\nDATASET LIST\n")
    f.write("-" * 75 + "\n")

    f.writelines(
        f"{row['dataset_name']} | "
        f"{row['source_type']} | "
        f"{row['category']} | "
        f"rows={row['rows']}\n"
        for _, row in inventory.iterrows()
    )


print("\nOUTPUT FILES")
print("-" * 75)
print("Inventory:", OUTPUT)
print("Summary:", SUMMARY_OUTPUT)

print("\nINVENTORY BUILD COMPLETE")
print("=" * 75)
