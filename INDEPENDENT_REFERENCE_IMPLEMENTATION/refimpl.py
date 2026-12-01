"""Independent reference implementation for the Regev one-bit DFR study (Phase 15).

Written from the mathematical definitions only.  It imports NOTHING from ``src/`` and uses no numpy:
standard library only (fractions, decimal, math, random).  Algorithms intentionally differ from the
production code:
  * decoder: literal definition (compare centred distances of d and d-h), evaluated per residue;
  * sum distribution: m sequential convolutions (production: binary exponentiation / FFT);
  * per-key DFR: dynamic programme over a dict keyed by the residue mod q (production: offset arrays);
  * statistics: Wilson from its closed form, Clopper-Pearson by bisection on exact rational binomial tails;
  * Gaussian pmfs: decimal arithmetic.

Scope: one-bit Regev decryption with r uniform in {0,1}^m and i.i.d. noise e_i; the failure event is
Dec(mu*h + <r,e> mod q) != mu with mu uniform in {0,1}; ties are decoded as 1 (the project convention).
Educational/research code; not for production cryptographic use.
"""
from __future__ import annotations

import math
import random
from decimal import Decimal, localcontext
from fractions import Fraction
from typing import Dict, Iterable, List, Sequence, Tuple

Pmf = Dict[int, Fraction]


# ----------------------------------------------------------------------------- decoder (literal)
def centred(x: int, q: int) -> int:
    """|x|_q : distance from x to the nearest multiple of q."""
    r = x % q
    return min(r, q - r)


def decode(d: int, q: int) -> int:
    """Regev decoder: 0 iff d is strictly closer to 0 than to h=floor(q/2); ties -> 1."""
    h = q // 2
    return 0 if centred(d, q) < centred(d - h, q) else 1


def fails(s: int, q: int) -> Fraction:
    """Failure probability over mu in {0,1} for a fixed accumulated noise s."""
    h = q // 2
    f0 = decode(s, q) != 0
    f1 = decode(h + s, q) != 1
    return Fraction(int(f0) + int(f1), 2)


# ----------------------------------------------------------------------------- distributions
def cbd(eta: int) -> Pmf:
    den = 4 ** eta
    return {x: Fraction(math.comb(2 * eta, x + eta), den) for x in range(-eta, eta + 1)}


def uniform(a: int) -> Pmf:
    return {x: Fraction(1, 2 * a + 1) for x in range(-a, a + 1)}


def dgauss_decimal(sigma: float, tau: int, digits: int = 50) -> Dict[int, Decimal]:
    """Discrete Gaussian pmf truncated to |x|<=tau and renormalised over that window (decimal)."""
    with localcontext() as ctx:
        ctx.prec = digits
        s = Decimal(repr(sigma))
        rho = {x: (-(Decimal(x) ** 2) / (2 * s * s)).exp() for x in range(-tau, tau + 1)}
        z = sum(rho.values())
        return {x: v / z for x, v in rho.items()}


def per_term(e: Pmf) -> Pmf:
    """Law of r*e with r uniform in {0,1}, independent of e."""
    out: Pmf = {}
    for x, p in e.items():
        out[x] = out.get(x, 0) + p / 2
    out[0] = out.get(0, 0) + Fraction(1, 2)
    return out


def convolve(a: Dict[int, object], b: Dict[int, object]) -> Dict[int, object]:
    out: Dict[int, object] = {}
    for x, p in a.items():
        for y, r in b.items():
            out[x + y] = out.get(x + y, 0) + p * r
    return out


def sum_law(X: Dict[int, object], m: int) -> Dict[int, object]:
    """Law of X_1+...+X_m by m sequential convolutions (deliberately not binary exponentiation)."""
    S: Dict[int, object] = {0: (Fraction(1) if isinstance(next(iter(X.values())), Fraction) else Decimal(1))}
    for _ in range(m):
        S = convolve(S, X)
    return S


def dfr(e: Pmf, m: int, q: int) -> Fraction:
    S = sum_law(per_term(e), m)
    return sum((p * fails(s, q) for s, p in S.items()), Fraction(0))


def dfr_decimal(e: Dict[int, Decimal], m: int, q: int, digits: int = 50) -> Decimal:
    with localcontext() as ctx:
        ctx.prec = digits
        X: Dict[int, Decimal] = {}
        for x, p in e.items():
            X[x] = X.get(x, Decimal(0)) + p / 2
        X[0] = X.get(0, Decimal(0)) + Decimal(1) / 2
        S = sum_law(X, m)
        total = Decimal(0)
        for s, p in S.items():
            f = fails(s, q)
            total += p * Decimal(f.numerator) / Decimal(f.denominator)
        return total


# ----------------------------------------------------------------------------- per key
def dfr_fixed_key(e_vec: Sequence[int], q: int) -> Fraction:
    """Failure probability for a fixed noise vector, r uniform in {0,1}^m: DP on residues mod q.
    Valid because the decoder depends on s only through s mod q."""
    dist: Dict[int, int] = {0: 1}
    for ei in e_vec:
        new: Dict[int, int] = {}
        for s, c in dist.items():
            new[s] = new.get(s, 0) + c
            t = (s + ei) % q
            new[t] = new.get(t, 0) + c
        dist = new
    total = 2 ** len(e_vec)
    return sum((Fraction(c, total) * fails(s, q) for s, c in dist.items()), Fraction(0))


def dfr_fixed_key_bruteforce(e_vec: Sequence[int], q: int) -> Fraction:
    """Enumerate all 2^m vectors r and both messages (only for tiny m)."""
    m = len(e_vec)
    bad = 0
    h = q // 2
    for mask in range(1 << m):
        s = sum(e_vec[i] for i in range(m) if mask >> i & 1)
        for mu in (0, 1):
            if decode(mu * h + s, q) != mu:
                bad += 1
    return Fraction(bad, 2 * (1 << m))


# ----------------------------------------------------------------------------- threshold
def threshold(q: int) -> int:
    """Largest M such that every |s|<=M decodes correctly for both messages (computed, not assumed)."""
    M = 0
    while fails(M + 1, q) == 0 and fails(-(M + 1), q) == 0:
        M += 1
    return M


# ----------------------------------------------------------------------------- statistics
def wilson(k: int, n: int, z: float = 1.959963984540054) -> Tuple[float, float]:
    if n <= 0:
        raise ValueError("n must be positive")
    ph = k / n
    den = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / den
    w = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / den
    return (0.0 if k == 0 else max(0.0, c - w)), (1.0 if k == n else min(1.0, c + w))


def _binom_cdf(k: int, n: int, p: Fraction) -> Fraction:
    return sum((math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1)), Fraction(0))


def clopper_pearson(k: int, n: int, alpha: float = 0.05, iters: int = 60) -> Tuple[float, float]:
    """Exact CP interval by bisection on rational binomial tails (small n only)."""
    a = Fraction(alpha).limit_denominator(10 ** 6)

    def bisect(pred):
        lo, hi = Fraction(0), Fraction(1)
        for _ in range(iters):
            mid = (lo + hi) / 2
            if pred(mid):
                hi = mid
            else:
                lo = mid
            lo = Fraction(float(lo)); hi = Fraction(float(hi))
        return float((lo + hi) / 2)

    lower = 0.0 if k == 0 else bisect(lambda p: 1 - _binom_cdf(k - 1, n, p) >= a / 2)
    upper = 1.0 if k == n else bisect(lambda p: _binom_cdf(k, n, p) <= a / 2)
    return lower, upper


def zero_failure_upper(n: int, conf: float = 0.95) -> float:
    """Exact one-sided upper bound when 0 failures are seen in n trials: 1-(1-conf)^(1/n)."""
    if not 0 < conf < 1 or n <= 0:
        raise ValueError("need 0<conf<1 and n>0")
    return -math.expm1(math.log1p(-conf) / n)


# ----------------------------------------------------------------------------- approximations (from scratch)
def normal_tail_cc(var_X: float, m: int, q: int) -> float:
    """Normal approximation with continuity correction to the exact failure set (both messages)."""
    sd = math.sqrt(m * var_X)
    M = threshold(q)
    # P(|S| > M) under N(0, m var) with CC
    return math.erfc((M + 0.5) / (sd * math.sqrt(2)))


def mc(e: Pmf, m: int, q: int, n: int, seed: int) -> int:
    """Monte Carlo failure count using Python's Mersenne Twister (production uses numpy PCG64)."""
    rng = random.Random(seed)
    xs = sorted(e)
    cum = []
    acc = Fraction(0)
    for x in xs:
        acc += e[x]
        cum.append(float(acc))
    h = q // 2
    bad = 0
    import bisect as _b
    for _ in range(n):
        s = 0
        for _i in range(m):
            if rng.getrandbits(1):
                s += xs[min(_b.bisect_left(cum, rng.random()), len(xs) - 1)]
        mu = rng.getrandbits(1)
        if decode(mu * h + s, q) != mu:
            bad += 1
    return bad
