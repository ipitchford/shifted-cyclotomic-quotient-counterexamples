# Review summary (internal, AI-assisted)

This is a public summary of the internal checking of version 0.1.0-candidate, without scores. It is not peer review,
independent reproduction or formal verification. No human referee has assessed the paper.

## What was done (November 2026)

1. **A combined Claude review in five roles** (editor, methodology, domain, perspective, devil's advocate), with the
   reviewer's own recomputation of the claimed examples. No mathematical error was found. The review asked for the
   degree-88 binary example to become the headline, for the gap lemma to be stated on its own, for a context-first
   introduction, and for the exhaustive search to be shipped.
2. **A clean replay** of the original scripts from a fresh copy; recorded outputs reproduced apart from timing and
   interpreter fields.
3. **One revision round with extensions**: the semigroup obstruction stated as Lemma 2.1 and related to the criterion
   of Gatzweiler, Levicán-Santibáñez and Yoshida; a new infinite four-factor family (Theorem 3.1) containing the
   degree-88 example; the growth bound μ(n) > n^{3/2}/√2 − 5n (Corollary 3.3), which supersedes an earlier
   unbounded-ratio construction; the exhaustive searches of Proposition 3.4, shipped as `code/search_small.py`;
   the five-support result recast as a classification; all scripts converted to explicit checks that also fail
   under `python -O`.
4. **Re-review and proof audit of every new proof**, with independent recomputation (2632 family triples, including
   composite p, and Corollary 3.3 for 20 ≤ n ≤ 2·10^6). No correctness issue. Its required fix (one search count,
   corrected from the recorded output) and its wording items were applied before release.
5. **A second clean replay** of the revised package from a fresh copy.

No Astra/Codex second-model review took place in this batch. Not attempted or not landed: a threshold table for binary
exponents (needs compiled code), and the symmetric case.

## Main objections and how they were handled

| Objection | Disposition |
|---|---|
| A smaller binary example (degree 88) should replace the degree-176 headline | Made the headline; embedded in the family of Theorem 3.1; uniqueness up to degree 88 by exhaustive search (Proposition 3.4(a)) |
| The gap mechanism deserved its own statement | Lemma 2.1 and Remark 2.2; the family and classification proofs derive their coefficients from it |
| Relation to the GLY criterion | Stated: only the full-set case of their condition is shown necessary; no new algebraic-geometric criterion is claimed |
| Unbounded magnitude was presented as a separate result | Dropped as a headline: powers of any counterexample already give it |
| Reproducibility of the search claims | Searches shipped with recorded outputs and counts |
| Process prose in the paper | Removed; short AI-use statement added (Section 7) |
| Scripts used `assert` | Explicit checks with exit status 1, active under `-O` |

## Limits that remain

The symmetric-exponent and q-binomial versions of the conjecture, and Stanton's conjecture, are untouched. The exact
growth of the largest shift admitting a counterexample is unknown. Question 6.1 is supported only by exhaustive
computation on small cases. The general theorems rest on written proofs; the computations check stated ranges.
