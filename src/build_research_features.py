"""Rebuild integrated structural and validated morphology feature layers."""

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VENV_PYTHON = ROOT / ".venv" / "bin" / "python"
COMMANDS = [
    ["src/build_master_letter_dataset.py"],
    ["src/build_master_ayah_dataset.py"],
    ["src/build_master_surah_dataset.py"],
    ["src/build_advanced_ayah_features.py"],
    ["src/build_validated_ayah_morphology_features.py"],
    ["src/build_ayah_morphology_composition.py"],
    ["src/build_surah_morphology_features.py"],
    ["src/audit/audit_ayah_morphology_features.py"],
    ["src/audit/audit_ayah_morphology_composition.py"],
    ["src/audit/audit_surah_morphology.py"],
    ["src/audit/audit_feature_integration.py"],
    ["src/build_feature_catalog.py"],
    ["-m", "unittest", "discover", "-s", "tests", "-v"],
]


def main():
    python = str(VENV_PYTHON) if VENV_PYTHON.exists() else sys.executable
    print("REBUILDING INTEGRATED RESEARCH FEATURE LAYERS")
    print("=" * 72)
    for command in COMMANDS:
        full_command = [python, *command]
        print(f"\n$ {' '.join(command)}", flush=True)
        subprocess.run(full_command, cwd=ROOT, check=True)
    print("\nResearch feature build, audit, catalog, and tests passed.")


if __name__ == "__main__":
    main()
