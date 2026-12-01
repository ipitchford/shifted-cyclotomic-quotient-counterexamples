#!/usr/bin/env python3
"""Exact finite checks for common-shift positivity counterexamples.

Python standard library only.  Run:
    python3 verify.py
or:
    python3 verify.py --output-dir /absolute/path/to/results

The checker proves finite polynomial identities by integer arithmetic.
It does not formalise the unrestricted mathematical arguments in the paper.
"""

from __future__ import annotations

import argparse
from functools import lru_cache, reduce
import hashlib
import itertools
import json
from math import gcd
from pathlib import Path
import platform
import sys
import time


class CheckFailure(Exception):
    """Raised when an exact check fails (independent of python -O)."""


def check(condition, message="check failed"):
    if not condition:
        raise CheckFailure(str(message))


def trim(p):
    p = list(p)
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p


def mul(p, q):
    """Exact polynomial multiplication; ascending coefficient order."""
    if p == [0] or q == [0]:
        return [0]
    ps = [(i, a) for i, a in enumerate(p) if a]
    qs = [(j, b) for j, b in enumerate(q) if b]
    if len(ps) > len(qs):
        ps, qs = qs, ps
    out = [0] * (len(p) + len(q) - 1)
    for i, a in ps:
        for j, b in qs:
            out[i + j] += a * b
    return trim(out)


def factor_product(degrees):
    """Return product(1-q^k) without symbolic algebra dependencies."""
    p = [1]
    for k in degrees:
        check(isinstance(k, int) and k > 0, 'exact check (source line 53 of the original checker)')
        out = p + [0] * k
        for i, c in enumerate(p):
            out[i + k] -= c
        p = out
    return trim(p)


def exact_division(numerator, denominator):
    """Integer long division; assert divisibility and unit leading divisor."""
    a, b = trim(numerator), trim(denominator)
    check(b != [0] and abs(b[-1]) == 1, 'exact check (source line 64 of the original checker)')
    if len(a) < len(b):
        check(a == [0], 'exact check (source line 66 of the original checker)')
        return [0]
    quotient = [0] * (len(a) - len(b) + 1)
    remainder = a[:]
    for k in range(len(quotient) - 1, -1, -1):
        c = remainder[k + len(b) - 1] // b[-1]
        quotient[k] = c
        if c:
            for j, d in enumerate(b):
                remainder[k + j] -= c * d
    check(all(c == 0 for c in remainder), "Nonzero division remainder")
    return trim(quotient)


def divisors(n):
    return [d for d in range(1, n + 1) if n % d == 0]


@lru_cache(maxsize=None)
def cyclotomic(n):
    p = [-1] + [0] * (n - 1) + [1]
    for d in divisors(n)[:-1]:
        p = exact_division(p, cyclotomic(d))
    return tuple(p)


def phi(n):
    value, remaining = n, n
    p = 2
    while p * p <= remaining:
        if remaining % p == 0:
            value -= value // p
            while remaining % p == 0:
                remaining //= p
        p += 1
    if remaining > 1:
        value -= value // remaining
    return value


def q_integer(k, step=1):
    p = [0] * ((k - 1) * step + 1)
    for i in range(k):
        p[i * step] = 1
    return p


def plus_binomial(k):
    return [1] + [0] * (k - 1) + [1]


def dilate(p, scale):
    out = [0] * ((len(p) - 1) * scale + 1)
    for i, c in enumerate(p):
        out[i * scale] = c
    return out


def power(p, k):
    out = [1]
    for _ in range(k):
        out = mul(out, p)
    return out


def valuation_map(m, a):
    """All nonzero cyclotomic valuations, computed by divisor counts."""
    values = {}
    for i, multiplicity in a.items():
        check(i > 0 and multiplicity >= 0, 'exact check (source line 135 of the original checker)')
        if not multiplicity:
            continue
        for d in divisors(m + i):
            values[d] = values.get(d, 0) + multiplicity
        for d in divisors(i):
            values[d] = values.get(d, 0) - multiplicity
    return {d: e for d, e in sorted(values.items()) if e}


def coefficients(m, a, through):
    """Exact formal power-series coefficients through the requested degree."""
    out = [0] * (through + 1)
    out[0] = 1
    for i, multiplicity in sorted(a.items()):
        for _ in range(multiplicity):
            for k in range(i, through + 1):
                out[k] += out[k - i]
    for i, multiplicity in sorted(a.items()):
        for _ in range(multiplicity):
            for k in range(through, m + i - 1, -1):
                out[k] -= out[k - m - i]
    return out


def cross_multiplication(m, a, quotient):
    denominator = factor_product(
        i for i, e in sorted(a.items()) for _ in range(e)
    )
    numerator = factor_product(
        m + i for i, e in sorted(a.items()) for _ in range(e)
    )
    check(mul(denominator, quotient) == numerator, "Cross multiplication failed")
    return {"numerator_degree": len(numerator) - 1,
            "denominator_degree": len(denominator) - 1,
            "identity": "denominator * quotient == numerator",
            "status": "passed"}


def cyclotomic_product(exponents):
    out = [1]
    for d, e in sorted(exponents.items()):
        check(e >= 0, 'exact check (source line 177 of the original checker)')
        for _ in range(e):
            out = mul(out, cyclotomic(d))
    return out


def verify_full(name, m, a, targets, check_cyclotomic_product=False):
    a = {i: e for i, e in sorted(a.items()) if e}
    degree = m * sum(a.values())
    valuations = valuation_map(m, a)
    check(all(e >= 0 for e in valuations.values()), name)
    check(sum(phi(d) * e for d, e in valuations.items()) == degree, 'exact check (source line 188 of the original checker)')
    c = coefficients(m, a, degree)
    check(c[0] == c[-1] == 1, 'exact check (source line 190 of the original checker)')
    check(c == c[::-1], name + ": reciprocity")
    for k, expected in targets.items():
        check(c[k] == expected, (name, k, c[k], expected))
    cross = cross_multiplication(m, a, c)
    if check_cyclotomic_product:
        check(cyclotomic_product(valuations) == c, 'exact check (source line 196 of the original checker)')
    return {
        "name": name, "m": m, "n": max(a), "exponents": a,
        "degree": degree, "gcd_support": reduce(gcd, a),
        "sum_coefficients": sum(c),
        "cyclotomic_valuations": valuations,
        "coefficient_targets": targets,
        "negative_coefficients": [[k, v] for k, v in enumerate(c) if v < 0],
        "reciprocity": "passed",
        "cross_multiplication": cross,
        "cyclotomic_product_comparison":
            "passed" if check_cyclotomic_product else "not run; valuations checked",
        "coefficients_ascending": c,
        "scope": "all coefficients and exact polynomial identity",
    }


SUPPORT = (6, 14, 18, 20, 21)
GENERATOR_VECTORS = {
    "counterexample": (1, 2, 2, 2, 1),
    "u": (1, 2, 2, 1, 0),
    "v": (1, 1, 0, 0, 0),
    "w": (1, 1, 1, 1, 0),
    "z": (0, 1, 1, 1, 0),
}


def cone_coordinates(x):
    x1, x2, x3, x4, x5 = x
    return (x5, x3 - x4, x2 - x3,
            x1 - x2 + x4 - x5, -x1 + x2 - x3 + x4 - x5)


def inverse_cone(c):
    s, u, v, w, z = c
    return (s + u + v + w, 2*s + 2*u + v + w + z,
            2*s + 2*u + w + z, 2*s + u + w + z, s)


def verify_cone():
    polynomial_cases = []
    positive_count = 0
    for x in itertools.product(range(6), repeat=5):
        a = dict(zip(SUPPORT, x))
        valuations = valuation_map(22, a)
        is_polynomial = all(e >= 0 for e in valuations.values())
        coords = cone_coordinates(x)
        check(inverse_cone(coords) == x, 'exact check (source line 243 of the original checker)')
        check(is_polynomial == all(c >= 0 for c in coords), 'exact check (source line 244 of the original checker)')
        c = coefficients(22, a, 43)
        check(c[43] == -x[4], 'exact check (source line 246 of the original checker)')
        if is_polynomial:
            check(all(v >= 0 for v in c[:43]), 'exact check (source line 248 of the original checker)')
            degree = 22 * sum(x)
            full = coefficients(22, a, degree)
            is_positive = all(v >= 0 for v in full)
            check(is_positive == (x[4] == 0), 'exact check (source line 252 of the original checker)')
            positive_count += is_positive
            if x[4]:
                check(next(i for i, v in enumerate(full) if v < 0) == 43, 'exact check (source line 255 of the original checker)')
            polynomial_cases.append({
                "x": x, "coordinates_s_u_v_w_z": coords,
                "degree": degree, "coefficient_43": -x[4],
                "coefficientwise_nonnegative": is_positive,
            })
    return {
        "domain": "every x in {0,1,2,3,4,5}^5",
        "vectors_checked": 6**5,
        "polynomial_vectors": len(polynomial_cases),
        "positive_polynomial_vectors": positive_count,
        "negative_polynomial_vectors": len(polynomial_cases) - positive_count,
        "checks": [
            "polynomiality iff cone coordinates nonnegative",
            "inverse cone coordinate identity",
            "coefficient43 = -x5 for every vector, including nonpolynomial quotients",
            "full coefficient positivity iff x5=0 for every polynomial vector",
            "first negative degree43 when x5>0",
        ],
        "polynomial_cases": polynomial_cases,
        "status": "passed",
    }


def verify_generators():
    R = exact_division(factor_product([20, 21]), factor_product([3, 7]))
    check(all(c >= 0 for c in R), 'exact check (source line 281 of the original checker)')
    formulas = {
        "v": mul(plus_binomial(14), q_integer(6, 6)),
        "w": mul(mul(mul(plus_binomial(14), plus_binomial(18)),
                     plus_binomial(20)), q_integer(7, 6)),
        "z": mul(mul(plus_binomial(18), plus_binomial(20)), q_integer(3, 14)),
        "u": mul(mul(mul(plus_binomial(14), power(plus_binomial(18), 2)),
                     plus_binomial(20)), dilate(R, 2)),
    }
    data = {"R_coefficients_ascending": R, "generators": {}}
    for name in ("u", "v", "w", "z"):
        vector = GENERATOR_VECTORS[name]
        a = dict(zip(SUPPORT, vector))
        degree = 22 * sum(vector)
        c = coefficients(22, a, degree)
        check(c == formulas[name], 'exact check (source line 296 of the original checker)')
        check(all(v >= 0 for v in c), 'exact check (source line 297 of the original checker)')
        cross = cross_multiplication(22, a, c)
        data["generators"][name] = {
            "vector": vector, "degree": degree,
            "coefficients_ascending": c,
            "factorisation_comparison": "passed",
            "cross_multiplication": cross,
            "nonnegative": True,
        }
    return data


def main_binary_support(r):
    check(r >= 3 and r % 3 != 2, 'exact check (source line 321 of the original checker)')
    K, M = 2*r, 4**r + 1
    d, b, c = (M+1)//2, (M+3)//2, (M+9)//2
    S = {9, b, c} | {M - 2**j for j in range(K)}
    check(len(S) == K + 3, 'exact check (source line 325 of the original checker)')
    a = {2*s: 1 for s in S}
    a[2*M-1] = 1
    check(len(a) == K+4, 'exact check (source line 328 of the original checker)')
    check(reduce(gcd, a) == 1, 'exact check (source line 329 of the original checker)')
    check(max(a) == 2*M-1, 'exact check (source line 330 of the original checker)')
    return M, a


def verify_truncated_main(r):
    M, a = main_binary_support(r)
    m, target = 2*M, 4*M-1
    valuations = valuation_map(m, a)
    check(all(e >= 0 for e in valuations.values()), 'exact check (source line 338 of the original checker)')
    degree = m * len(a)
    check(sum(phi(d) * e for d, e in valuations.items()) == degree, 'exact check (source line 340 of the original checker)')
    c = coefficients(m, a, target)
    check(c[target] == -1, 'exact check (source line 342 of the original checker)')
    return {
        "name": "main_binary_r" + str(r),
        "r": r, "M": M, "m": m, "n": max(a),
        "exponents": a, "degree": degree, "gcd_support": 1,
        "cyclotomic_valuations": valuations,
        "coefficients_checked_through": target,
        "target_coefficient": -1,
        "scope": "all cyclotomic valuations; coefficients only through first negative target",
        "not_run": ["full expansion", "full reciprocity comparison", "cross multiplication"],
        "status": "passed",
    }


def save_json(output_dir, filename, data):
    path = output_dir / filename
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n",
                    encoding="utf-8")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path,
                        default=Path(__file__).resolve().parent / "results")
    args = parser.parse_args()
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    files = []

    cone = verify_cone()
    files.append(save_json(output_dir, "cone_checks.json", cone))
    print("Cone: checked", cone["vectors_checked"], "vectors;",
          cone["polynomial_vectors"], "polynomial cases.", flush=True)

    generators = verify_generators()
    files.append(save_json(output_dir, "positive_generators.json", generators))
    print("Four positive generator identities: passed.", flush=True)

    # The degree-176 example (Corollary 5.2) (support 6,14,18,20,21; shift 22).
    seed = {6: 1, 14: 2, 18: 2, 20: 2, 21: 1}
    case = verify_full("seed_degree_176", 22, seed, {43: -1, 133: -1},
                       check_cyclotomic_product=True)
    check(case["degree"] == 176, "seed degree")
    check(case["sum_coefficients"] == 1376, "seed coefficient sum")
    check(case["negative_coefficients"] == [[43, -1], [133, -1]], "seed negative coefficients")
    check(case["cyclotomic_valuations"] == {
        4: 3, 6: 1, 8: 2, 12: 2, 14: 1, 21: 1, 28: 1, 36: 2, 40: 2, 42: 2, 43: 1},
        "seed cyclotomic factorisation")
    check(case["gcd_support"] == 1, "seed primitive")
    full_cases = [case]
    print(case["name"], "degree", case["degree"], "negative coefficients",
          len(case["negative_coefficients"]), "passed.", flush=True)
    files.append(save_json(output_dir, "seed_checks.json", full_cases))

    main_cases = []
    for r in (3,4):
        M, a = main_binary_support(r)
        targets = {}
        j = 0
        while 36*j < M+3:
            exponent = 4*M-1+18*j
            targets[exponent] = -1
            targets[2*M*len(a)-exponent] = -1
            j += 1
        case = verify_full("main_binary_r"+str(r), 2*M, a, targets)
        case.update({"r":r,"M":M,"proved_progression_count_each_side":j})
        main_cases.append(case)
        print(case["name"], "full degree", case["degree"], "passed.", flush=True)
    for r in (6,7):
        case = verify_truncated_main(r)
        main_cases.append(case)
        print(case["name"], "truncated through",
              case["coefficients_checked_through"], "passed.", flush=True)
    files.append(save_json(output_dir, "main_binary_family_checks.json", main_cases))

    manifest = {}
    for path in files:
        manifest[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    summary = {
        "status": "all listed finite checks passed",
        "python": sys.version,
        "platform": platform.platform(),
        "third_party_dependencies": [],
        "checker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "elapsed_seconds": round(time.perf_counter()-started,6),
        "cone_vectors": 6**5,
        "full_polynomial_identity_cases": len(full_cases)+2+4,  # seed, two binary cases, four generators
        "large_truncated_cases": 2,
        "data_sha256": manifest,
        "limitation": "Finite exact arithmetic checks; no proof-assistant verification and no automated novelty certification.",
    }
    save_json(output_dir, "summary.json", summary)
    print("ALL CHECKS PASSED in", summary["elapsed_seconds"], "seconds.", flush=True)
    print("Results:", output_dir, flush=True)


if __name__ == "__main__":
    main()
