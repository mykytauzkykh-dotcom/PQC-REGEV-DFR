"""Phase 30.26 focused exact enumeration for prop:bits (P2) and prop:H (P3), lem:perkey and the finite parts of thm:nonzero.
TEST ONLY: exact Fractions/integers, an implementation independent of the Lean sources (literal decoder, brute force over all
selector masks, polynomial products computed directly). This is NOT a proof.
Exit 0 only if every positive check passes AND every negative control (deliberately wrong formula) is detected.
Usage: python3 -I p2p3_enumeration.py <out json>
"""
import itertools, json, sys
from fractions import Fraction as F
from math import comb

OUT = sys.argv[1]


def cyc(q, x): r = x % q; return min(r, q - r)
def dec(q, d): return 0 if cyc(q, d) < cyc(q, d - q // 2) else 1
def fbit(q, mu, s): return int(dec(q, s + mu * (q // 2)) != mu)
def f(q, s): return F(fbit(q, 0, s) + fbit(q, 1, s), 2)
def L_(q): return (q - 2) // 4 + 1
def Lm_(q): return L_(q) + (1 if q % 4 == 1 else 0)
def alphas(q): return {0: (F(1, 2), F(1, 2)), 1: (F(1, 2), F(0)), 2: (F(1), F(1)), 3: (F(1, 2), F(1))}[q % 4]
def thresholds(q):                    # revision 3, prop:bits
    h = q // 2; c = q - h
    return {0: (L_(q), -(-c // 2)), 1: (c // 2 + 1, h // 2 + 1)}


def dfr_bits(q, e, rho):
    """Brute force over all masks: (DFR_0, DFR_1, DFR) for the fixed key e."""
    m = len(e); out = [F(0), F(0)]
    for msk in itertools.product((0, 1), repeat=m):
        w = F(1)
        for t in msk: w *= rho if t else 1 - rho
        S = sum(x for x, t in zip(e, msk) if t)
        out[0] += w * fbit(q, 0, S); out[1] += w * fbit(q, 1, S)
    return out[0], out[1], (out[0] + out[1]) / 2


def law_S(e, rho):
    d = {}
    for msk in itertools.product((0, 1), repeat=len(e)):
        w = F(1)
        for t in msk: w *= rho if t else 1 - rho
        S = sum(x for x, t in zip(e, msk) if t); d[S] = d.get(S, 0) + w
    return d


def polymul(a, b):
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b): out[i + j] += x * y
    return out


def H(P, N, rho):
    poly = [F(1)]
    for _ in range(P): poly = polymul(poly, [rho, 1 - rho])
    for _ in range(N): poly = polymul(poly, [1 - rho, rho])
    return poly


def coef(poly, j): return poly[j] if 0 <= j < len(poly) else F(0)


def propH_formula(q, e, rho, swap_alpha=False, shift=0):
    P, N = e.count(1), e.count(-1); L, Lm = L_(q), Lm_(q); ap, am = alphas(q)
    if swap_alpha: ap, am = am, ap
    if P >= L:
        T = P - L - shift; Hp = H(P, N, rho)
        return ap * coef(Hp, T) + sum(coef(Hp, j) for j in range(max(T, 0)))
    if N >= Lm:
        T = N - L - shift; Hn = H(N, P, rho)
        return am * coef(Hn, T) + sum(coef(Hn, j) for j in range(max(T, 0)))
    return F(0)


RHOS = [F(1, 3), F(2, 5), F(1, 2), F(3, 5), F(3, 4)]
cnt = {}; bad = []
def ok(name, cond, info=None):
    cnt[name] = cnt.get(name, 0) + 1
    if not cond: bad.append((name, info))

# A. prop:bits on |s| <= h, all q mod 4
for q in range(4, 401):
    h = q // 2; th = thresholds(q); L, Lm = L_(q), Lm_(q); ap, am = alphas(q)
    for s in range(-h, h + 1):
        for mu in (0, 1):
            Lp, Lmu = th[mu]
            ok('A bit threshold', fbit(q, mu, s) == int(s >= Lp or s <= -Lmu), (q, s, mu))
    ok('A minima', min(th[0][0], th[1][0]) == L and min(th[0][1], th[1][1]) == Lm, q)
    ok('A endpoints', F(fbit(q, 0, L) + fbit(q, 1, L), 2) == ap and F(fbit(q, 0, -L) + fbit(q, 1, -L), 2) == am, q)

# B. fixed key: fixed-bit criterion, zero sets, lem:perkey four-term identity; C. branch disjointness
for q in range(4, 25):
    h = q // 2; th = thresholds(q); L, Lm = L_(q), Lm_(q); ap, am = alphas(q)
    for B in (1, 2, 3):
        for m in range(0, 5):
            if m * B > h: continue
            for e in itertools.product(range(-B, B + 1), repeat=m):
                sp = sum(max(x, 0) for x in e); sn = sum(max(-x, 0) for x in e)
                for rho in (F(1, 3), F(1, 2)):
                    d0, d1, d = dfr_bits(q, e, rho)
                    ok('B fixed bit 0', (d0 > 0) == (sp >= th[0][0] or sn >= th[0][1]), (q, e))
                    ok('B fixed bit 1', (d1 > 0) == (sp >= th[1][0] or sn >= th[1][1]), (q, e))
                    ok('B message-averaged', (d > 0) == (sp >= L or sn >= Lm), (q, e))
                    ok('B zero sets', (d == 0) == (max(d0, d1) == 0), (q, e))
                    law = law_S(e, rho)
                    rhs = ap * law.get(L, 0) + sum(w for s, w in law.items() if s > L) + am * law.get(-L, 0) \
                        + sum(w for s, w in law.items() if s < -L)
                    ok('B perkey identity', d == rhs, (q, e))
                if m * B < L + Lm:
                    ok('C disjointness', not (sp >= L and sn >= Lm), (q, e))

# D. prop:H for all ternary keys (all orders, duplicates, zeros), m <= h, m < L + L-
for q in range(4, 41):
    h = q // 2; L, Lm = L_(q), Lm_(q)
    for m in range(0, 8):
        if not (m <= h and m < L + Lm): continue
        for e in itertools.product((-1, 0, 1), repeat=m):
            for rho in RHOS[:3] if m >= 6 else RHOS:
                d = dfr_bits(q, list(e), rho)[2]
                ok('D propH', d == propH_formula(q, list(e), rho), (q, e, rho))
# E. rho = 1/2, q = 2 mod 4: printed binomial formula
for q in range(6, 63, 4):
    h = q // 2; L, Lm = L_(q), Lm_(q)
    for m in range(0, 8):
        if not (m <= h and m < L + Lm): continue
        for e in itertools.product((-1, 0, 1), repeat=m):
            P, N, Z = e.count(1), e.count(-1), e.count(0)
            Y = 2 ** m * dfr_bits(q, list(e), F(1, 2))[2]
            if P >= L: ok('E printed formula (+)', Y == 2 ** Z * sum(comb(m - Z, i) for i in range(0, (m - L) - (m - P) + 1)), (q, e))
            elif N >= Lm: ok('E printed formula (-)', Y == 2 ** Z * sum(comb(m - Z, i) for i in range(0, (m - L) - (m - N) + 1)), (q, e))
            else: ok('E zero branch', Y == 0, (q, e))
# F. ternary Pr[D] = Pr[Bin >= L] + Pr[Bin >= L-] (symmetric chi_p, disjoint branches); asymmetric L- for q = 1 mod 4
for q in range(4, 30):
    L, Lm = L_(q), Lm_(q)
    for m in range(0, 7):
        if not (m < L + Lm): continue
        for p in (F(1, 2), F(1, 3), F(2, 3), F(1)):
            wpm, w0 = p / 2, 1 - p
            prD = F(0)
            for e in itertools.product((-1, 0, 1), repeat=m):
                w = F(1)
                for x in e: w *= w0 if x == 0 else wpm
                if dfr_bits(q, list(e), F(2, 5))[2] > 0: prD += w
            tail = lambda t: sum(comb(m, j) * wpm ** j * (1 - wpm) ** (m - j) for j in range(t, m + 1))
            ok('F ternary Pr[D]', prD == tail(L) + tail(Lm), (q, m, p))
            if q % 4 == 1 and prD != 2 * tail(L): cnt['F q=1 mod 4: 2Pr[Bin>=L] differs (remark ii)'] = cnt.get('F q=1 mod 4: 2Pr[Bin>=L] differs (remark ii)', 0) + 1
# G. q = 8 counterexamples
prD = sum(F(1, 16) for e in itertools.product((-1, 1), repeat=4) if dfr_bits(8, list(e), F(1, 2))[2] > 0)
pP = sum(F(1, 16) for e in itertools.product((-1, 1), repeat=4) if e.count(1) >= 2)
ok('G q=8 m=4 overlap', prD == 1 and 2 * pP == F(11, 8))
Y = 4 * dfr_bits(8, [1, 1], F(1, 2))[2]
ok('G q=8 m=2 alpha=1/2', Y == F(1, 2) and 2 ** 0 * sum(comb(2, i) for i in range(0, 1)) == 1)

# Negative controls: deliberately wrong formulas must be detected
nc = {}
def detect(name, wrong):
    nc[name] = nc.get(name, 0) + int(wrong)
for q in range(4, 41):
    h = q // 2; L, Lm = L_(q), Lm_(q); th = thresholds(q)
    for m in range(0, 7):
        if not (m <= h and m < L + Lm): continue
        for e in itertools.product((-1, 0, 1), repeat=m):
            d = dfr_bits(q, list(e), F(2, 5))[2]
            detect('NC1 swapped endpoint weights alpha+ <-> alpha-', d != propH_formula(q, list(e), F(2, 5), swap_alpha=True))
            detect('NC2 threshold shifted L -> L+1', d != propH_formula(q, list(e), F(2, 5), shift=1))
    for s in range(-h, h + 1):
        detect('NC3 bit-1 threshold shifted L1+ -> L1+ - 1', fbit(q, 1, s) != int(s >= th[1][0] - 1 or s <= -th[1][1]))
detect('NC4 unweighted printed formula at q=8', 4 * dfr_bits(8, [1, 1], F(1, 2))[2] != 1)
res = dict(status='TEST ONLY', checks=cnt, failures=[list(map(str, b)) for b in bad[:10]], n_failures=len(bad),
           negative_controls_detections=nc, all_negative_controls_detected=all(v > 0 for v in nc.values()))
json.dump(res, open(OUT, 'w'), indent=1)
print(json.dumps(res, indent=1))
sys.exit(0 if not bad and res['all_negative_controls_detected'] else 1)
