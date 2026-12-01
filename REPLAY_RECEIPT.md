# Replay receipt (v0.1.0-candidate, 1 December 2026)

Release replay by the publisher from a fresh copy of the approved candidate's code/, macOS arm64, working directory =
package root, one CPU, about six minutes in all. Interpreter as printed inside the run (see
[ENVIRONMENT.txt](ENVIRONMENT.txt)): CPython 3.14.7 (requested with `uv run --python 3.12`, resolved by the local shim).

| Program | Flags | Exit | Output |
|---|---|---|---|
| verify.py --output-dir results | -I -B -O | 0 | "ALL CHECKS PASSED"; cone_checks.json, positive_generators.json, seed_checks.json, main_binary_family_checks.json byte-identical; summary.json equal apart from ignored fields |
| check_extensions.py --output results/extensions.json | -I -B -O | 0 | "ALL CHECKS PASSED"; 540 family triples; equal apart from ignored fields |
| search_small.py --output results/search_small.json | -I -B -O | 0 | "ALL SEARCHES PASSED"; 80498 / 142656 / 1486096 polynomial cases; equal apart from ignored fields |
| Negative control | check_extensions.py with the expected coefficient sum changed from 100 to 101, -I -B -O | 1 | "CheckFailure: smallest member coefficient sum" |

`tools/compare_results.py` passed on all seven result files (ignoring only python, platform, elapsed_seconds,
checker_sha256 and data_sha256). After the replay only the title-page DOI line of manuscript.tex, the rebuilt PDF, the
README header and the release records changed; code/ and results/ are byte-identical to the approved candidate.
GitHub CI on Linux reruns the two fast scripts with the exact comparison and the negative control; the exhaustive
search runs there on manual dispatch.
