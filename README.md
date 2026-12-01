# Negative coefficients in shifted cyclotomic quotients

*A semigroup obstruction and counterexamples to a positivity conjecture*

Version 0.1.0-candidate, 1 December 2026. DOI [10.5281/zenodo.24723263](https://doi.org/10.5281/zenodo.24723263)
(all versions: [10.5281/zenodo.24723262](https://doi.org/10.5281/zenodo.24723262)). Author: Anonymous. Text CC0-1.0; code MIT.
Release page: https://evidencepress.org/releases/shifted-cyclotomic-quotient-counterexamples/

**Status: unrefereed research candidate.** The results are written proofs with exact computational checks. They were
checked by internal AI-assisted review, a proof audit and replays only; see [REVIEW_SUMMARY.md](REVIEW_SUMMARY.md).
This is not peer review, independent reproduction or formal verification.

## What this is about

Many counting problems give polynomials written as a fraction: a product of factors (1 − q^c) on top divided by the same number of factors (1 − q^d) below. The q-binomial coefficients are the standard example. Two questions come up for any such fraction. Is it a polynomial at all? If it is, are all of its coefficients nonnegative, so that it can count something?

Gatzweiler and Krattenthaler (Ramanujan J. 69, 2026) looked at the fractions in which every top degree is a bottom degree shifted by the same number m. In their Conjecture 4 they proposed that, when m is at least the largest bottom degree n, being a polynomial forces every coefficient to be nonnegative. A 2026 preprint by Gatzweiler, Levicán-Santibáñez and Yoshida proved this once m exceeds about n².

## What is new

The conjecture is false, and it fails in a robust way.

- **A one-line obstruction (Lemma 2.1).** Suppose m ≥ n − 1. If some top degree m + i cannot be written as a sum of bottom degrees, then the coefficient of q^(m+i) is negative.
- **A four-factor family (Theorem 3.1).** It gives explicit counterexamples in which every exponent is 0 or 1. The smallest is
  (1−q^25)(1−q^36)(1−q^40)(1−q^42) / ((1−q^3)(1−q^14)(1−q^18)(1−q^20)).
  Its shift is m = 22, it has degree 88, and its coefficient at q^25 is −1. An exhaustive search shows that it is the only counterexample of degree at most 88.
- **No linear threshold (Corollary 3.3).** For every n ≥ 20 there are counterexamples with shift m > n^(3/2)/√2 − 5n. So no rule of the form "m ≥ C·n" restores positivity. The known sufficient condition needs m of order n².
- **Further results.**
  - Binary-exponent counterexamples with arbitrarily many coefficients equal to −1 (Theorem 4.1).
  - A complete classification of polynomiality and positivity on one five-element support (Theorem 5.1).

## What is not claimed

The symmetric-exponent conjecture and the original conjecture for quotients of q-binomial coefficients are not affected. The true largest shift with a counterexample is not determined: it lies between about n^(3/2)/√2 and about n². Whether "no top degree outside the semigroup" is also sufficient for positivity is posed as Question 6.1. This is an unrefereed candidate.

## Files

| File | What it is |
|---|---|
| `manuscript.tex`, `manuscript.pdf` | The paper (11 pages). |
| `code/verify.py` | Checks the five-support classification (all 7776 vectors in {0,…,5}^5), the generator identities, the degree-176 example and the binary family. |
| `code/check_extensions.py` | Checks four things: the obstruction formula on 3000 random cases; Theorem 3.1 on 540 parameter triples; Corollary 3.3 for 20 ≤ n ≤ 100000; and the progressions of Theorem 4.1. |
| `code/search_small.py` | Runs the three exhaustive searches of Proposition 3.4. |
| `results/*.json` | Recorded outputs. |

## Reproduce

All scripts use only the Python standard library and exact integer arithmetic. Every check raises an error on failure, so they also work under `python -O`. Run from this folder:

```bash
python3 -O code/verify.py --output-dir results
python3 -O code/check_extensions.py --output results/extensions.json
python3 -O code/search_small.py --output results/search_small.json
```

The first two scripts finish in a few seconds. The search takes about 6 minutes on one core, almost all of it in search (c). The outputs differ from the recorded ones only in their timing, platform and interpreter fields.

`tools/compare_results.py` compares regenerated outputs with the shipped ones, ignoring only the fields `python`, `platform`, `elapsed_seconds`, `checker_sha256` and `data_sha256`; everything else must match exactly. See [ENVIRONMENT.txt](ENVIRONMENT.txt) and [REPLAY_RECEIPT.md](REPLAY_RECEIPT.md).

## Records

Machine-readable index: [AI_INDEX.md](AI_INDEX.md). Review summary: [REVIEW_SUMMARY.md](REVIEW_SUMMARY.md). Prior-art and limitation record: [RESEARCH_GATES.json](RESEARCH_GATES.json). Bibliography: [refs.bib](refs.bib). Licences: [LICENSE.md](LICENSE.md). Citation: [CITATION.cff](CITATION.cff). Hashes: [MANIFEST.sha256](MANIFEST.sha256).
