"""Phase 30 -- independent exact implementation (Claude, written from the definitions; no code from
earlier phases and no ChatGPT code is used).

Everything is exact rational arithmetic (fractions.Fraction) unless a function says otherwise.

Model (Regev one-bit LWE, decryption noise identity d - mu*h = <r, e> mod q):
    e_i ~ chi i.i.d. (symmetric law on Z with finite support), r_i ~ Bernoulli(rho) i.i.d.,
    S = sum_i r_i e_i,  mu uniform on {0,1}.
    DFR(e) = Pr_{r,mu}[Dec_q(S + mu*h) != mu]  (per-key failure probability)
    DFR    = E_e DFR(e).
The decoder is implemented literally from Definition 1 (nearest of 0 and h in the cyclic metric, ties -> 1).
"""
from fractions import Fraction as F
from math import comb, factorial
from itertools import combinations_with_replacement
from functools import lru_cache

# --------------------------------------------------------------------------- decoder (definition)

def cyc(x, q):
    x %= q
    return min(x, q - x)


def dec(q, d):
    h = q // 2
    return 0 if cyc(d, q) < cyc(d - h, q) else 1


@lru_cache(maxsize=None)
def fail_weight(q, s):
    """mu-averaged failure indicator f(s) = 1/2 [Dec(s)!=0] + 1/2 [Dec(s+h)!=1]."""
    h = q // 2
    return F(int(dec(q, s) != 0) + int(dec(q, s + h) != 1), 2)


def Mstar(q):
    return (q - 2) // 4


def level(q):
    """L = M* + 1, the first failing level."""
    return Mstar(q) + 1


def alphas_from_decoder(q):
    L = level(q)
    return fail_weight(q, L), fail_weight(q, -L)


# --------------------------------------------------------------------------- noise laws

def ternary(p):
    p = F(p)
    return {-1: p / 2, 0: 1 - p, 1: p / 2}


def cbd(eta):
    n = 2 * eta
    return {k: F(comb(n, eta + k), 2 ** n) for k in range(-eta, eta + 1)}


def uniform(B):
    return {k: F(1, 2 * B + 1) for k in range(-B, B + 1)}


def bound(chi):
    return max(abs(k) for k, v in chi.items() if v > 0)


# --------------------------------------------------------------------------- polynomial helpers (dict: value -> prob)

def conv(a, b):
    out = {}
    for x, px in a.items():
        if px == 0:
            continue
        for y, py in b.items():
            if py == 0:
                continue
            out[x + y] = out.get(x + y, 0) + px * py
    return out


def binom_scaled(n, rho, v):
    """law of v * Bin(n, rho)."""
    rho = F(rho)
    return {v * k: comb(n, k) * rho ** k * (1 - rho) ** (n - k) for k in range(n + 1)}


def S_law_given_counts(counts, rho):
    """Exact law of S = sum r_i e_i for a key with counts {value: multiplicity}."""
    law = {0: F(1)}
    for v, n in counts.items():
        if n == 0 or v == 0:
            continue
        law = conv(law, binom_scaled(n, rho, v))
    return law


def dfr_of_counts(counts, rho, q):
    law = S_law_given_counts(counts, rho)
    return sum(pr * fail_weight(q, s) for s, pr in law.items())


def dfr_of_key(e, rho, q):
    counts = {}
    for x in e:
        counts[x] = counts.get(x, 0) + 1
    return dfr_of_counts(counts, rho, q)


def class_prob(counts, chi):
    m = sum(counts.values())
    pr = F(factorial(m))
    for v, n in counts.items():
        pr = pr / factorial(n) * chi.get(v, F(0)) ** n
    return pr


def total_dfr(chi, m, rho, q):
    """E_e DFR(e) by m-fold convolution of X = r e (independent of the per-key route)."""
    rho = F(rho)
    X = {}
    for v, pv in chi.items():
        X[v] = X.get(v, 0) + rho * pv
    X[0] = X.get(0, 0) + (1 - rho)
    law = {0: F(1)}
    for _ in range(m):
        law = conv(law, X)
    return sum(pr * fail_weight(q, s) for s, pr in law.items())


# --------------------------------------------------------------------------- brute force (small m)

def brute_force_perkey(chi, m, rho, q):
    """Enumerate every key e in supp^m and every r in {0,1}^m; returns list of (prob(e), DFR(e))."""
    from itertools import product
    rho = F(rho)
    supp = sorted(k for k, v in chi.items() if v > 0)
    out = []
    rs = list(product((0, 1), repeat=m))
    for e in product(supp, repeat=m):
        pe = F(1)
        for x in e:
            pe *= chi[x]
        d = F(0)
        for r in rs:
            k = sum(r)
            pr = rho ** k * (1 - rho) ** (m - k)
            s = sum(ri * ei for ri, ei in zip(r, e))
            d += pr * fail_weight(q, s)
        out.append((pe, d))
    return out


# --------------------------------------------------------------------------- class enumeration

def all_classes(chi, m):
    """All count vectors of length-m keys (exponential in support size; small m only)."""
    supp = sorted(k for k, v in chi.items() if v > 0)

    def rec(i, rem):
        if i == len(supp) - 1:
            yield {supp[i]: rem}
            return
        for n in range(rem + 1):
            for rest in rec(i + 1, rem - n):
                d = {supp[i]: n}
                d.update(rest)
                yield d
    yield from rec(0, m)


def boundary_classes(chi, m, slack_pos, slack_neg):
    """Count vectors with sum of positive parts >= mB - slack_pos, or sum of |negative parts| >= mB - slack_neg.
    Keys not listed here satisfy Sigma+ < mB - slack_pos and Sigma- < mB - slack_neg.
    Returns list of (side, counts) without duplicates."""
    B = bound(chi)
    supp = [k for k, v in chi.items() if v > 0]
    res, seen = [], set()
    for side, slack, top in (("+", slack_pos, B), ("-", slack_neg, -B)):
        if slack < 0:
            continue
        others = sorted(v for v in supp if v != top)
        for t in range(0, min(slack, m) + 1):
            for combo in combinations_with_replacement(others, t):
                if side == "+":
                    deficit = sum(B - max(v, 0) for v in combo)
                else:
                    deficit = sum(B - max(-v, 0) for v in combo)
                if deficit > slack:
                    continue
                counts = {top: m - t}
                for v in combo:
                    counts[v] = counts.get(v, 0) + 1
                key = tuple(sorted(counts.items()))
                if key in seen:
                    continue
                seen.add(key)
                res.append((side, counts))
    return res


def sigma_plus(counts):
    return sum(v * n for v, n in counts.items() if v > 0)


def sigma_minus(counts):
    return sum(-v * n for v, n in counts.items() if v < 0)
