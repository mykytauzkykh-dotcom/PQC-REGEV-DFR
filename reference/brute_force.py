"""Independent reference implementations (written separately from src/, sharing no code with it).

* brute_force_dfr: exhaustive enumeration over e in supp(chi)^m and r in {0,1}^m with exact Fractions.
  Feasible only for tiny m (<= ~6).
* nearest_codeword_decode: decodes by explicitly comparing distances to all lifts of 0 and floor(q/2).
* regev_pure: pure-Python (no numpy) Regev keygen/enc/dec for end-to-end cross-checks.

Educational and research implementation. Not intended for production cryptographic use.
"""
from fractions import Fraction
from itertools import product
import random


def nearest_codeword_decode(d, q):
    h = q // 2
    def dist(x, target):
        return min(abs(x - (target + k * q)) for k in range(-2, 3))
    d = d % q
    return 0 if dist(d, 0) < dist(d, h) else 1


def brute_force_dfr(pmf, m, q):
    """pmf: dict value -> Fraction.  Returns exact key-averaged DFR."""
    h = q // 2
    total = Fraction(0)
    values = list(pmf.items())
    for es in product(values, repeat=m):
        pe = Fraction(1)
        for _, p in es:
            pe *= p
        for r in product((0, 1), repeat=m):
            S = sum(ri * ei for ri, (ei, _) in zip(r, es))
            for mu in (0, 1):
                if nearest_codeword_decode(S + mu * h, q) != mu:
                    total += pe * Fraction(1, 2 ** m) * Fraction(1, 2)
    return total


def regev_pure(n, m, q, sample_e, seed):
    rnd = random.Random(seed)
    A = [[rnd.randrange(q) for _ in range(n)] for _ in range(m)]
    s = [rnd.randrange(q) for _ in range(n)]
    e = [sample_e(rnd) for _ in range(m)]
    b = [(sum(A[i][j] * s[j] for j in range(n)) + e[i]) % q for i in range(m)]
    def enc(mu):
        r = [rnd.randrange(2) for _ in range(m)]
        u = [sum(r[i] * A[i][j] for i in range(m)) % q for j in range(n)]
        v = (sum(r[i] * b[i] for i in range(m)) + mu * (q // 2)) % q
        return u, v
    def dec(u, v):
        return nearest_codeword_decode(v - sum(u[j] * s[j] for j in range(n)), q)
    return enc, dec, e


def negacyclic_reference(a, b, q):
    """Full product then explicit reduction X^n = -1 (independent of src.polynomial_arithmetic)."""
    n = len(a)
    full = [0] * (2 * n)
    for i in range(n):
        for j in range(n):
            full[i + j] += a[i] * b[j]
    return [(full[k] - full[k + n]) % q for k in range(n)]
