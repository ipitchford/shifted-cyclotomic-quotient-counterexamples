#!/usr/bin/env python3
"""Exact checks for the gap lemma, the four-factor family, its growth
corollary and the full lower progression of the binary family.

Python standard library only.  Every check raises CheckFailure on failure,
so the script also works under `python -O`.  Run from the package root:

    python3 code/check_extensions.py --output results/extensions.json

The unrestricted statements are proved in the paper; these finite checks
test the formulas, identities and inequalities on explicit ranges.
"""

import argparse
import hashlib
import json
import platform
import random
import sys
import time
from collections import Counter
from functools import reduce
from math import gcd, isqrt
from pathlib import Path


class CheckFailure(Exception):
    """Raised when an exact check fails."""


def check(condition, message):
    if not condition:
        raise CheckFailure(message)


def divisors(n):
    out = []
    for d in range(1, isqrt(n) + 1):
        if n % d == 0:
            out.append(d)
            if d * d != n:
                out.append(n // d)
    return out


def valuations(m, a):
    """Exponent of Phi_d in F_{m,a}, for every d that occurs."""
    v = Counter()
    for i, e in a.items():
        for d in divisors(m + i):
            v[d] += e
        for d in divisors(i):
            v[d] -= e
    return v


def series(m, a, top):
    c = [0] * (top + 1)
    c[0] = 1
    for i, e in a.items():
        for _ in range(e):
            for k in range(i, top + 1):
                c[k] += c[k - i]
    for i, e in a.items():
        for _ in range(e):
            u = m + i
            for k in range(top, u - 1, -1):
                c[k] -= c[k - u]
    return c


def semigroup_indicator(gens, top):
    reach = [False] * (top + 1)
    reach[0] = True
    for k in range(1, top + 1):
        reach[k] = any(k >= g and reach[k - g] for g in gens)
    return reach


def partition_counts(a, top):
    """p(k): number of ways to write k as a sum of denominator parts (with multiplicity)."""
    c = [0] * (top + 1)
    c[0] = 1
    for i, e in a.items():
        for _ in range(e):
            for k in range(i, top + 1):
                c[k] += c[k - i]
    return c


# ---------------------------------------------------------------- gap lemma
def check_gap_lemma(trials=3000, seed=20261125):
    """Lemma 2.1: for m >= n-1, [q^(m+i)]F = p(m+i) - sum_j a_j p(i-j)."""
    rng = random.Random(seed)
    gap_cases = 0
    for _ in range(trials):
        n = rng.randint(2, 30)
        size = rng.randint(1, 5)
        support = set(rng.sample(range(1, n + 1), min(size, n)))
        support.add(n)
        a = {i: rng.randint(1, 3) for i in support}
        m = rng.randint(n - 1, 3 * n)
        top = m + n
        c = series(m, a, top)
        p = partition_counts(a, top)
        reach = semigroup_indicator(sorted(a), top)
        for i, e in a.items():
            predicted = p[m + i] - sum(aj * p[i - j] for j, aj in a.items() if j <= i)
            check(c[m + i] == predicted, "gap lemma formula")
            if not reach[m + i]:
                gap_cases += 1
                check(c[m + i] <= -e, "gap lemma inequality")
    return {"random_trials": trials, "seed": seed, "gap_instances_checked": gap_cases,
            "ranges": "2<=n<=30, up to 6 support points, multiplicities 1..3, n-1<=m<=3n",
            "status": "passed"}


# ------------------------------------------------------- four-factor family
def family(p, k, e):
    x = e * (k * p + 1)
    y = e * (k * p + p + 1)
    z = e * p * p
    m = e * (k * p * (p - 1) - 1)
    return m, {p: 1, x: 1, y: 1, z: 1}, (x, y, z)


def check_family(pmax=13, kmax=10, emax=10, full_degree_cap=40000):
    rows = []
    for p in range(3, pmax + 1):
        for k in range(2, kmax + 1):
            for e in range(2, emax + 1):
                if gcd(p, e) != 1:
                    continue
                m, a, (x, y, z) = family(p, k, e)
                check(len(a) == 4, "distinct indices")
                n = max(a)
                check(n == max(y, z) and m >= n, "m >= n")
                check(reduce(gcd, a) == 1, "primitive support")
                # factor identities behind F = [m+p] [p]_{q^x}/[p] [p-1]_{q^y} [k]_{q^z}
                check(m + y == p * x and m + z == (p - 1) * y and m + x == k * z, "identities")
                check(all(v >= 0 for v in valuations(m, a).values()), "polynomiality")
                target = m + p
                reach = semigroup_indicator(sorted(a), target)
                check(not reach[target], "m+p is a semigroup gap")
                check((p - 1) * x - target == p * (e - 1), "gap margin (p-1)x-(m+p)=p(e-1)")
                deg = 4 * m
                if deg <= full_degree_cap:
                    c = series(m, a, deg)
                    check(c == c[::-1], "reciprocity")
                    check(c[target] == -1, "coefficient -1")
                    negatives = [j for j, v in enumerate(c) if v < 0]
                    scope = "full expansion"
                else:
                    c = series(m, a, target)
                    check(c[target] == -1, "coefficient -1")
                    negatives = None
                    scope = "coefficients through m+p"
                rows.append({"p": p, "k": k, "epsilon": e, "m": m, "n": n,
                             "support": sorted(a), "degree": deg,
                             "ratio_m_over_n": round(m / n, 6),
                             "negative_degrees": negatives, "scope": scope})
    smallest = next(r for r in rows if (r["p"], r["k"], r["epsilon"]) == (3, 2, 2))
    check(smallest["support"] == [3, 14, 18, 20] and smallest["m"] == 22, "smallest member")
    check(smallest["negative_degrees"] == [25, 63], "smallest member negatives")
    c88 = series(22, {3: 1, 14: 1, 18: 1, 20: 1}, 88)
    check(sum(c88) == 100, "smallest member coefficient sum")
    return {"parameter_triples": len(rows),
            "ranges": "3<=p<=%d, 2<=k<=%d, 2<=epsilon<=%d, gcd(p,epsilon)=1" % (pmax, kmax, emax),
            "max_ratio_in_range": max(r["ratio_m_over_n"] for r in rows),
            "rows": rows, "status": "passed"}


def corollary_member(n):
    """Choice in Corollary 3.3: epsilon=2, p largest odd with 2p^2<=n, k maximal."""
    p = isqrt(n // 2)
    while 2 * p * p > n:
        p -= 1
    if p % 2 == 0:
        p -= 1
    k = (n // 2 - p - 1) // p
    return p, k


def check_corollary(nmax=100000):
    worst = None
    samples = []
    for n in range(20, nmax + 1):
        p, k = corollary_member(n)
        check(p >= 3 and k >= 2, "admissible parameters")
        m, a, (x, y, z) = family(p, k, 2)
        check(max(a) <= n, "support inside [1,n]")
        check(m >= (n - 4 * p - 2) * (p - 1) - 2, "first lower bound")
        # m > n^{3/2}/sqrt(2) - 5n  <=>  m + 5n > sqrt(n^3/2); compare squares exactly
        lhs = m + 5 * n
        check(lhs > 0 and 2 * lhs * lhs > n ** 3, "m > n^(3/2)/sqrt(2) - 5n")
        if n >= 72:
            check(m >= n, "m >= n for n >= 72")
        ratio = m / n ** 1.5
        if worst is None or ratio < worst[0]:
            worst = (ratio, n)
        if n in (20, 50, 100, 1000, 10000, 100000):
            samples.append({"n": n, "p": p, "k": k, "m": m, "m_over_n": round(m / n, 3),
                            "m_over_n_to_1.5": round(m / n ** 1.5, 4),
                            "GLY_bound_2n_floor_n_over_2_minus_2": 2 * n * (n // 2) - 2})
    return {"n_range": [20, nmax], "samples": samples,
            "min_m_over_n_to_1.5": round(worst[0], 4), "attained_at_n": worst[1],
            "status": "passed"}


# ----------------------------------------------------- binary family (Sec. 5)
def check_binary_progression():
    rows = []
    for r in (3, 4, 6, 7):
        M = 4 ** r + 1
        d = (M + 1) // 2
        b, c, K, N = d + 1, d + 4, 2 * r, 2 * M - 1
        S = {9, b, c} | {M - 2 ** j for j in range(K)}
        B = {2 * s for s in S} | {N}
        a, m = {s: 1 for s in B}, 2 * M
        check(len(B) == 2 * r + 4 and max(B) == N, "support size")
        check(reduce(gcd, B) == 1, "primitive")
        check(all(v >= 0 for v in valuations(m, a).values()), "polynomiality")
        count = (M + 38) // 36
        check(36 * (count - 1) < M + 3 <= 36 * count, "count")
        targets = [4 * M - 1 + 18 * j for j in range(count)]
        coeff = series(m, a, max(targets))
        check(all(coeff[t] == -1 for t in targets), "progression coefficients")
        row = {"r": r, "M": M, "m": m, "n": N, "support": sorted(B),
               "lower_progression_positions_checked": len(targets),
               "last_checked_degree": max(targets),
               "proved_lower_bound_on_negative_coefficients": 2 * count}
        if r in (3, 4, 6):
            degree = m * len(B)
            full = series(m, a, degree)
            check(full == full[::-1], "reciprocity")
            negatives = sum(1 for v in full if v < 0)
            check(negatives >= 2 * count, "count bound")
            row["full_expansion_negative_coefficients"] = negatives
        rows.append(row)
    return {"rows": rows, "status": "passed"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results/extensions.json"))
    args = parser.parse_args()
    t0 = time.perf_counter()
    out = {"gap_lemma": check_gap_lemma()}
    print("gap lemma: passed", flush=True)
    out["four_factor_family"] = check_family()
    print("four-factor family:", out["four_factor_family"]["parameter_triples"], "triples passed", flush=True)
    out["growth_corollary"] = check_corollary()
    print("growth corollary: passed for 20<=n<=100000", flush=True)
    out["binary_family_progression"] = check_binary_progression()
    print("binary family progressions: passed", flush=True)
    out["metadata"] = {"python": sys.version, "platform": platform.platform(),
                       "third_party_dependencies": [],
                       "checker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                       "elapsed_seconds": round(time.perf_counter() - t0, 3),
                       "status": "all listed checks passed"}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print("ALL CHECKS PASSED in", out["metadata"]["elapsed_seconds"], "s")


if __name__ == "__main__":
    main()
