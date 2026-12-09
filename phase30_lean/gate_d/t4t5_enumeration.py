"""Phase 30.28 exact rational tests for T4 (thm:moments, finite parts) and T5/P5' (thm:generalB, prop:weak, finite parts).
TEST ONLY: exact Fractions, literal decoder, convolution over selector masks; independent of the Lean sources.
Tests never establish limits or polynomial degree. Exit 0 iff every check passes and every mutation is detected.
Usage: python3 -I -B t4t5_enumeration.py <out json>
"""
import json, sys, itertools
from fractions import Fraction as F
from math import comb, factorial
from collections import defaultdict

OUT = sys.argv[1]
def cyc(q, x): r = x % q; return min(r, q - r)
def dec(q, d): return 0 if cyc(q, d) < cyc(q, d - q // 2) else 1
def f(q, s): return F(int(dec(q, s) != 0) + int(dec(q, s + q // 2) != 1), 2)
def L_(q): return (q - 2) // 4 + 1
def Lm_(q): return L_(q) + (1 if q % 4 == 1 else 0)
def alphas(q): return {0: (F(1, 2), F(1, 2)), 1: (F(1, 2), F(0)), 2: (F(1), F(1)), 3: (F(1, 2), F(1))}[q % 4]

def law_S(key, rho):
    d = {0: F(1)}
    for x in key:
        t = defaultdict(F)
        for s, w in d.items(): t[s] += w * (1 - rho); t[s + x] += w * rho
        d = t
    return d
def dfr(q, key, rho): return sum(w * f(q, s) for s, w in law_S(key, rho).items())

cnt = defaultdict(lambda: [0, 0]); fails = []
def ok(name, c, info=None):
    cnt[name][0] += 1; cnt[name][1] += int(bool(c))
    if not c: fails.append((name, str(info)))

# ---------------- T4 (ternary) ----------------
RHOS = [F(1, 50), F(1, 3), F(1, 2), F(49, 50)]
PS = [F(1, 5), F(1, 2), F(1)]
def t4_case(q, m, p, rho, mut=None):
    L, Lm = L_(q), Lm_(q); D = m - L; ap, am = alphas(q); a = p / 2; theta = a / (1 - a)
    sigma = 2 if am > 0 else 1
    res = {}
    massD = F(0); momD = defaultdict(F); massG = F(0); momG = defaultdict(F); momN = defaultdict(F)
    scale = rho ** (m if mut == 'scaling_rho_m' else L)
    for P in range(m + 1):
        for N in range(m - P + 1):
            w = F(comb(m, P) * comb(m - P, N)) * a ** (P + N) * (1 - p) ** (m - P - N)
            if w == 0: continue                       # p = 1: zero-mass patterns are absent
            key = [1] * P + [-1] * N + [0] * (m - P - N)
            d = dfr(q, key, rho)
            for j in range(1, 5): momN[j] += w * d ** j
            if d == 0: continue
            W = d / scale
            massD += w
            for j in range(1, 5): momD[j] += w * W ** j
            if P == L or (N == L and am > 0):
                massG += w
                for j in range(1, 5): momG[j] += w * W ** j
            # class expansion (positive branch) and mirror alpha- = 0
            if P >= L:
                i, n = P - L, N
                lead = ap * comb(L + i, i) * (1 - rho) ** (i + n)
                if mut == 'leading_missing_alpha': lead = comb(L + i, i) * (1 - rho) ** (i + n)
                res.setdefault('class_lb', []).append(W >= lead)
                res.setdefault('class_ub', []).append(W <= (i + 1) * comb(L + i, i))
                # independent binomial-basis expansion: W = sum_x C(L+i,x) c_x with c_x free of L
                c = defaultdict(F)
                for jj in range(0, i + 1):
                    wt = ap if jj == i else F(1)
                    for y in range(0, min(jj, n) + 1):
                        xx = jj - y
                        c[xx] += wt * comb(n, y) * rho ** y * (1 - rho) ** (n - y) * (1 - rho) ** xx * rho ** (i - xx)
                rhs = sum(comb(L + i, xx) * cx for xx, cx in c.items())
                res.setdefault('class_expansion', []).append(rhs == W if mut != 'scaling_rho_m' else True)
                res.setdefault('leading_coeff', []).append(c[i] == ap * (1 - rho) ** (i + n) if mut != 'leading_missing_alpha'
                                                          else c[i] == (1 - rho) ** (i + n))
                # falling-factorial form: i! C(L+i,i) = (L+1)...(L+i)
                fac = factorial(i) if mut != 'factorial_wrong' else factorial(max(i - 1, 0))
                prod = 1
                for tt in range(1, i + 1): prod *= (L + tt)
                res.setdefault('rising', []).append(fac * comb(L + i, i) == prod)
            elif am == 0 and N >= Lm:
                i, n = N - L, P                         # i >= 1, threshold L+1, weight one
                deg = i if mut == 'mirror_degree_i' else i - 1
                lead = rho * (1 - rho) ** (deg + n) * comb(L + i, deg)
                c = defaultdict(F)
                for jj in range(0, i):
                    for y in range(0, min(jj, n) + 1):
                        xx = jj - y
                        c[xx] += comb(n, y) * rho ** y * (1 - rho) ** (n - y) * (1 - rho) ** xx * rho ** (i - xx)
                rhs = sum(comb(L + i, xx) * cx for xx, cx in c.items())
                res.setdefault('mirror_expansion', []).append(rhs == W)
                res.setdefault('mirror_leading', []).append(c[deg] == rho * (1 - rho) ** (deg + n) and W >= lead)
    for j in range(1, 5):
        refj = (ap ** j + (am ** j if am > 0 else 0)) / sigma * (1 - theta + theta * (1 - rho) ** j) ** D
        res.setdefault('G_moments', []).append(momG[j] / massG == refj)
        if D == 0: res.setdefault('Delta0_moments', []).append(momD[j] / massD == refj)
        # unconditioned scaling identity E[DFR^j] = rho^{jL} Pr[D] E[W^j | D]
        res.setdefault('scaling', []).append(momN[j] == rho ** (j * L) * massD * (momD[j] / massD))
    return res

T4CASES = []
for q in range(4, 33):
    L, Lm = L_(q), Lm_(q)
    for m in range(L, min(q // 2, L + Lm - 1) + 1):
        for p in PS:
            for rho in RHOS:
                T4CASES.append((q, m, p, rho))
reg = defaultdict(int)
for (q, m, p, rho) in T4CASES:
    reg['T4 q mod 4 = %d' % (q % 4)] += 1; reg['T4 Delta=%s' % (min(m - L_(q), 3))] += 1
    if p == 1: reg['T4 p=1'] += 1
    if rho in (F(1, 50), F(49, 50)): reg['T4 rho near endpoint'] += 1
    for k, v in t4_case(q, m, p, rho).items():
        ok('T4 ' + k, all(v), (q, m, str(p), str(rho)))

# ---------------- T5 / P5' (general bounded noise) ----------------
def deficit(B, x): return B - max(x, 0)
def kappa(B, D, delta): return (D - delta) // B
LAWS = {  # symmetric laws on [-B,B] (weights), including sparse ones
    'full2': {2: {-2: 1, -1: 2, 0: 3, 1: 2, 2: 1}},
    'sparse2': {2: {-2: 1, -1: 1, 1: 1, 2: 1}},
    'full3': {3: {-3: 1, -2: 1, -1: 2, 0: 2, 1: 2, 2: 1, 3: 1}},
    'sparse3': {3: {-3: 1, -2: 2, 2: 2, 3: 1}},
}
def t5_case(q, B, m, rho, lawname, mut=None):
    L, Lm = L_(q), Lm_(q); D = m * B - L; ap, am = alphas(q)
    law = LAWS[lawname][B]; vals = sorted(law)
    res = defaultdict(list)
    tot = sum(law.values()) ** m
    massDom = F(0); massD = F(0)
    scale_pow = L if mut == 'scaling_rho_L' else m
    for key in itertools.product(vals, repeat=m):
        w = 1
        for x in key: w *= law[x]
        pi = [x for x in key if x != B]; t = len(pi); delta = sum(deficit(B, x) for x in key)
        negpi = [-x for x in key]; delta_m = sum(deficit(B, x) for x in negpi)
        S = law_S(list(key), rho)
        dpos = sum(wt * (ap if s == L else (1 if s > L else 0)) for s, wt in S.items())
        dneg = sum(wt * (am if -s == L else (1 if -s > L else 0)) for s, wt in S.items())
        dval = sum(wt * f(q, s) for s, wt in S.items())
        res['split'].append(dval == dpos + dneg)
        budget_m = D - (Lm - L) if mut != 'mirror_budget_full' else D
        res['D_iff_budget'].append((dval > 0) == (delta <= D or delta_m <= budget_m))
        res['t_le_delta'].append(t <= delta)
        if dval > 0: massD += F(w)
        if delta <= D and not (delta_m <= D - (Lm - L)):
            # positive decomposition by the number K of unselected B coordinates
            nB = m - t
            Spi = law_S(pi, rho)
            g = []
            for K in range(nB + 1):
                gk = sum(wt * (ap if z == 0 else (1 if z > 0 else 0))
                         for y, wt in Spi.items() for z in [D - B * t - B * K + y])
                g.append(gk)
            dec = sum(comb(nB, K) * rho ** (nB - K) * (1 - rho) ** K * g[K] for K in range(nB + 1))
            res['decomposition'].append(dec == dpos)
            kap = kappa(B, D, delta)
            res['vanish'].append(all(g[K] == 0 for K in range(kap + 1, nB + 1)))
            if kap <= nB: res['top_positive'].append(g[kap] > 0)
            Wm = dval / rho ** scale_pow
            if all(x in (B - 1, B) for x in key) and t == D:
                res['dominant_exact'].append(Wm == ap)
                massDom += F(w)
            if all(x == B - 1 for x in pi) and (D - t) % B == 0:
                k = (D - t) // B
                if k <= nB:
                    coef = ap * rho ** t if mut != 'top_no_alpha' else rho ** t
                    res['top_coeff_allBm1'].append(g[k] == coef)
    # dominant mass (positive side) and sigma t_Delta lower bound
    wB = law.get(B, 0); wB1 = law.get(B - 1, 0)
    res['dominant_mass'].append(massDom == comb(m, D) * wB ** (m - D) * wB1 ** D if 0 <= D <= m else True)
    res['PrD_ge_sigma_dom'].append(massD >= (2 if am > 0 else 1) * comb(m, D) * wB ** (m - D) * wB1 ** D if 0 <= D <= m else True)
    return res

T5CASES = []
for q in range(4, 41):
    L, Lm = L_(q), Lm_(q); h = q // 2
    for B in (2, 3):
        for m in range(1, 6):
            D = m * B - L
            if D < 0 or m * B > h or m * B >= L + Lm: continue
            for lawname in LAWS:
                if B not in LAWS[lawname]: continue
                for rho in (F(1, 50), F(1, 2), F(49, 50)):
                    T5CASES.append((q, B, m, rho, lawname))
for (q, B, m, rho, lawname) in T5CASES:
    D = m * B - L_(q)
    reg['T5 q mod 4 = %d' % (q % 4)] += 1; reg['T5 B=%d' % B] += 1
    reg['T5 Delta ' + ('0' if D == 0 else '1' if D == 1 else '<B' if D < B else '=B' if D == B else '=B+1' if D == B + 1 else '>B+1')] += 1
    reg['T5 law ' + lawname] += 1
    for k, v in t5_case(q, B, m, rho, lawname).items():
        if v: ok('T5 ' + k, all(v), (q, B, m, str(rho), lawname))

# A2 arithmetic and exponent maximizers (all patterns (t, delta), t <= delta <= Delta)
for B in (2, 3, 4):
    for D in range(0, 12):
        for j in range(1, 3 * B + 1):
            pairs = [(t, dl) for dl in range(D + 1) for t in range(dl + 1)]
            E = {pr: pr[0] + j * ((D - pr[1]) // B) for pr in pairs}
            M = max(E.values())
            arg = {pr for pr, e in E.items() if e == M}
            if j < B: ok('A2 j<B maximizers', M == D and arg == {(D, D)})
            elif j == B: ok('A2 j=B maximizers', M == D and arg == {(t, t) for t in range(D + 1) if (D - t) % B == 0})
            else:
                ks = D // B
                ok('A2 j>B maximizers', M == D + (j - B) * ks and arg == {(D - ks * B, D - ks * B)})
            for (t, dl) in pairs:
                d, u = D - t, dl - t
                ok('A2 floor equality', (((d - u) // B) == (d // B)) == (u <= d % B))
            if D >= 1:
                Em = [t + j * ((D - 1 - dl) // B) for dl in range(D) for t in range(dl + 1)]
                ok('A2 mirror strictly lower', max(Em) < M)
ok('A2 counterexample B=2 Delta=2 pi=(0)', (lambda t, dl: ((2 - t) - (dl - t)) // 2 == (2 - t) // 2 and dl != t)(1, deficit(2, 0)))

# ---------------- mutations ----------------
mut_t4 = ['scaling_rho_m', 'leading_missing_alpha', 'factorial_wrong', 'mirror_degree_i']
mut_t5 = ['scaling_rho_L', 'mirror_budget_full', 'top_no_alpha']
det = {}
for mu in mut_t4:
    det[mu] = sum(1 for c in T4CASES[::3] if not all(all(v) for v in t4_case(*c, mut=mu).values()))
for mu in mut_t5:
    det[mu] = sum(1 for c in T5CASES[::2] if not all(all(v) for v in t5_case(*c, mut=mu).values() if v))
# A2 mutation: "equality iff delta = t" is refuted by the counterexample
det['A2_wrong_claim_delta_eq_t'] = int((((2 - 1) - (2 - 1)) // 2 == (2 - 1) // 2) and (deficit(2, 0) != 1))
res = dict(status='TEST ONLY', t4_cases=len(T4CASES), t5_cases=len(T5CASES), regimes=dict(reg),
           checks={k: {'groups': v[0], 'passed': v[1]} for k, v in cnt.items()},
           failures=fails[:20], n_failures=len(fails), mutations_detected=det,
           all_mutations_detected=all(v > 0 for v in det.values()))
json.dump(res, open(OUT, 'w'), indent=1)
print(json.dumps(res, indent=1))
sys.exit(0 if not fails and res['all_mutations_detected'] else 1)
