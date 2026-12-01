# SPDX-License-Identifier: MIT
"""Compare regenerated JSON outputs with the shipped ones.

usage: python3 -I -B -O tools/compare_results.py SHIPPED_DIR REGENERATED_DIR [NAME ...]

Every file named (default: every *.json in SHIPPED_DIR) must exist in both directories and parse to equal JSON after
removing, at any depth, the keys python, platform, elapsed_seconds, checker_sha256 and data_sha256 (interpreter,
host, timing and script/data hashes). All other values, including every integer, must be identical. Exit 1 on any
difference. Does not rely on assert.
"""
import json
import sys
from pathlib import Path

IGNORED = {"python", "platform", "elapsed_seconds", "checker_sha256", "data_sha256"}


def strip(x):
    if isinstance(x, dict):
        return {k: strip(v) for k, v in x.items() if k not in IGNORED}
    if isinstance(x, list):
        return [strip(v) for v in x]
    return x


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    a, b = Path(sys.argv[1]), Path(sys.argv[2])
    names = sys.argv[3:] or sorted(p.name for p in a.glob("*.json"))
    bad = []
    for n in names:
        if not (a / n).is_file() or not (b / n).is_file():
            bad.append(f"{n}: missing")
            continue
        if strip(json.loads((a / n).read_text())) != strip(json.loads((b / n).read_text())):
            bad.append(f"{n}: differs")
    if bad or not names:
        print("FAIL", bad or "no files")
        return 1
    print(f"PASS {len(names)} files identical apart from {sorted(IGNORED)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
