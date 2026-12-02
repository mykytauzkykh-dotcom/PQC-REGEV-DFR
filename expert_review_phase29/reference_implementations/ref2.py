"""Second reference implementation (Phase 24), written from the definitions in the manuscript only.
No import from src/ or from INDEPENDENT_REFERENCE_IMPLEMENTATION/.  Everything is brute force over all
(e, r, mu) or all r, with Fraction arithmetic.  Deliberately slow and simple."""
from fractions import Fraction
from itertools import product


def dist_q(x, q):
    """|x|_q = min_k |x - kq| by scanning k (literal definition)."""
    return min(abs(x - k * q) for k in range(-2 - abs(x) // q, 3 + abs(x) // q))


def dec(d, q, ties=1):
    h = q // 2
    a, b = dist_q(d, q), dist_q(d - h, q)
    if a < b:
        return 0
    if a > b:
        return 1
    return ties


def enc_fail(s, mu, q, ties=1):
    """Does decryption of mu fail when the accumulated noise is s?  d = s + mu*h."""
    return dec(s + mu * (q // 2), q, ties) != mu


def dfr_key(e, q, ties=1):
    """DFR(e): average over all r in {0,1}^m and mu in {0,1}."""
    m = len(e); bad = 0
    for r in product((0, 1), repeat=m):
        s = sum(ri * ei for ri, ei in zip(r, e))
        bad += enc_fail(s, 0, q, ties) + enc_fail(s, 1, q, ties)
    return Fraction(bad, 2 ** (m + 1))


def dfr(law, m, q, ties=1):
    """Key-averaged DFR by enumerating all keys; law = dict value -> Fraction."""
    tot = Fraction(0)
    for e in product(sorted(law), repeat=m):
        w = Fraction(1)
        for x in e:
            w *= law[x]
        if w:
            tot += w * dfr_key(e, q, ties)
    return tot


def region(q, ties=1):
    """Set of residues decoded as 0."""
    return {x for x in range(q) if dec(x, q, ties) == 0}


def moment(law, m, q, k):
    tot = Fraction(0)
    for e in product(sorted(law), repeat=m):
        w = Fraction(1)
        for x in e:
            w *= law[x]
        if w:
            tot += w * dfr_key(e, q) ** k
    return tot
