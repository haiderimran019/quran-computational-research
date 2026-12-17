"""Place the third-party sources the release does not ship, and verify each SHA-256.

Usage:
  python scripts/fetch_sources.py                 # download the 'http' sources, check all
  python scripts/fetch_sources.py --check         # only check files already in place
  python scripts/fetch_sources.py --from-local D  # copy from a local mirror D (same relative paths)

Exit code 0 only if every source is present with the locked hash.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "scripts" / "sources.lock.json"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--from-local", type=Path)
    a = ap.parse_args(argv)
    ok = True
    for s in json.loads(LOCK.read_text(encoding="utf-8"))["sources"]:
        dest = ROOT / s["path"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists() and not a.check:
            if a.from_local:
                src = a.from_local / s["path"]
                if src.exists():
                    shutil.copyfile(src, dest)
            elif s["fetch"] == "http":
                print(f"downloading {s['url']}")
                req = urllib.request.Request(s["url"], headers={"User-Agent": "fetch_sources/1.0"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    dest.write_bytes(r.read())
        if not dest.exists():
            ok = False
            print(f"MISSING  {s['path']}\n         {s.get('instructions', s['url'])}")
            continue
        got = sha256(dest)
        if got != s["sha256"]:
            ok = False
            print(f"MISMATCH {s['path']}\n         expected {s['sha256']}\n         got      {got}")
        else:
            print(f"OK       {s['path']}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
