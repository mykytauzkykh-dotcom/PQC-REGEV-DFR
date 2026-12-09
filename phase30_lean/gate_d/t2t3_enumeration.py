"""Phase 30.27 exact rational tests for T2 (thm:law), T3 (thm:mean) and prop:finite of revision 3. TEST ONLY.
Independent of the Lean sources: literal nearest-codeword decoder, exact convolution over selector masks,
multinomial key masses, Fractions everywhere. Not a proof. Exit 0 only if every check passes and every mutation is detected.
Usage: python3 -I -B t2t3_enumeration.py <out json>
"""
import json, sys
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


def dfr_counts(q, P, N, rho):
    """DFR of a key with P (+1), N (-1), any zeros: exact convolution of Bernoulli selections."""
    law = {0: F(1)}
    for x in [1] * P + [-1] * N:
        t = defaultdict(F)
        for s, w in law.items():
            t[s] += w * (1 - rho); t[s + x] += w * rho
        law = t
    return sum(w * f(q, s) for s, w in law.items())


def key_mass(m, P, N, p):
    a = p / 2
    return F(comb(m, P) * comb(m - P, N)) * a ** (P + N) * (1 - p) ** (m - P - N)


def tv(mu, nu):
    return sum(abs(mu.get(k, 0) - nu.get(k, 0)) for k in set(mu) | set(nu)) / 2


def run_case(q, m, p, rho, mut=None):
    """Returns dict of exact quantities; raises AssertionError on a failed check (if mut is None)."""
    L, Lm = L_(q), Lm_(q); D = m - L; ap, am = alphas(q)
    a = p / 2; b = 1 - a; theta = a / b; u = rho * a
    sigma = 2 if am > 0 else 1; cq = 1 if am > 0 else 2
    lawD = defaultdict(F); lawG = defaultdict(F); massD = massG = massPL1 = F(0); EW_D = F(0)
    for P in range(m + 1):
        for N in range(m - P + 1):
            w = key_mass(m, P, N, p)
            if w == 0: continue
            d = dfr_counts(q, P, N, rho)
            inD = d > 0
            assert inD == (P >= L or N >= Lm)
            if not inD: continue
            W = d / rho ** L
            massD += w; lawD[W] += w; EW_D += w * W
            if P == L or (N == L and am > 0):
                massG += w; lawG[W] += w
            if P == L + 1: massPL1 += w
    condD = {k: v / massD for k, v in lawD.items()}
    condG = {k: v / massG for k, v in lawG.items()}
    # reference mixture W = A (1-rho)^{N_D}, branch-indexed
    ref = defaultdict(F)
    branches = [ap] + ([am] if am > 0 else [])
    if mut == 'missing_negative_branch': branches = [ap]
    Dref = D + 1 if mut == 'delta0_shift' else D
    for al in branches:
        for n in range(Dref + 1):
            al_ = F(1) if mut == 'endpoint_weight_one' else al      # misplaced endpoint: strict weight 1 at S = L
            ref[al_ * (1 - rho) ** n] += F(comb(Dref, n), len(branches)) * theta ** n * (1 - theta) ** (Dref - n)
    ref = {k: v for k, v in ref.items() if v}
    out = {}
    out['T2a'] = condG == ref
    d_tv = tv(condD, ref)
    piGc = 1 - massG / massD
    eps = D * theta / (m - D + 1)
    out['T2b_mix'] = d_tv <= piGc
    cqm = 1 if mut == 'wrong_cq' else cq
    geo = lambda e: cqm * e / (1 - e)
    out['T2b_eps'] = None if eps >= 1 else piGc <= geo(eps)
    # geometric tail itself: sum_{j<D} t_j <= t_D eps/(1-eps), from the exact ratio t_{j-1}/t_j <= eps
    tt = lambda j: comb(m, j) * a ** (m - j) * b ** j
    eg = D * theta / (m + 1) if mut == 'wrong_geometric' else eps     # wrong factor: m+1 instead of m-D+1
    out['geom_tail'] = None if eg >= 1 else sum(tt(j) for j in range(D)) <= tt(D) * eg / (1 - eg)
    out['ratio_exact'] = all(tt(j - 1) * (m - j + 1) * b == tt(j) * j * a for j in range(1, D + 1))
    hyp_c = D >= 1 and eps < 1 and ap * (L + 1) * (1 - rho) ** D > 1
    out['T2c'] = None if not hyp_c else (d_tv >= massPL1 / massD >= eps * (1 - eps) / 2)
    out['Delta0'] = None if D != 0 else (d_tv == 0 and massG == massD)
    # T3: exact conditional mean from unconditional S (independent trinomial formula and convolution)
    lawS = {0: F(1)}
    for _ in range(m):
        t = defaultdict(F)
        for s, w in lawS.items():
            for x, z in ((-1, u), (0, 1 - 2 * u), (1, u)): t[s + x] += w * z
        lawS = t
    def tri_pt(d):
        tot = F(0)
        rng = range(0, d // 2 + 1) if mut != 'trinomial_range' else range(0, d // 2)     # mutation: drops the last term
        for bb in rng:
            if d - 2 * bb < 0 or m - d + bb < 0: continue
            tot += F(factorial(m), factorial(m - d + bb) * factorial(bb) * factorial(d - 2 * bb)) * u ** (m - d + 2 * bb) * (1 - 2 * u) ** (d - 2 * bb)
        return tot
    out['trinomial'] = all(tri_pt(d) == lawS.get(m - d, 0) for d in range(0, m + 1))
    mean = EW_D / massD
    PrSL = lawS.get(L, 0); PrSgt = sum(w for s, w in lawS.items() if s > L)
    PrD = massD
    if mut == 'mean_endpoint_misplaced': out['T3_exact'] = mean == (2 * PrSL + (ap + am) * PrSgt) / (rho ** L * PrD)
    else: out['T3_exact'] = mean == ((ap + am) * PrSL + 2 * PrSgt) / (rho ** L * PrD)
    tau = lambda d: comb(m, d) * u ** (m - d) * (1 - 2 * u) ** d
    t = lambda j: comb(m, j) * a ** (m - j) * b ** j
    kappa = 2 * (1 - rho * p) / (2 - p)
    if mut == 'wrong_kappa': kappa = 1 - theta * rho
    out['kappa'] = tau(D) / (rho ** L * t(D)) == kappa ** D
    EW = sum(k * v for k, v in ref.items())
    abar = (ap + am) / sigma
    out['EW'] = EW == abar * (1 - theta * rho) ** D
    R = (2 - 2 * rho * p) / (2 - p - rho * p)
    out['R_gt_1'] = R > 1 and (R ** D > 1) == (D >= 1)
    # prop:finite
    eps2 = D * u / ((m - D + 1) * (1 - 2 * u)) if 1 - 2 * u > 0 else None
    lam = lambda d: d * d * u * u / ((m - d + 1) * (1 - 2 * u) ** 2) if 1 - 2 * u > 0 else None
    fa = []
    for d in range(0, D + 1):
        ld = lam(d)
        if ld is not None and ld < 1:
            fa.append(tau(d) <= lawS.get(m - d, 0) <= tau(d) / (1 - ld))
    out['finite_a'] = None if not fa else all(fa)
    PrPgeL = sum(t(j) for j in range(0, D + 1))
    out['finite_b'] = None if eps >= 1 else (t(D) <= PrPgeL <= t(D) / (1 - eps)
                                             and sigma * t(D) <= PrD <= sigma * t(D) * (1 + eps) / (1 - eps))
    out['_eps2_ge_1'] = eps2 is not None and eps2 >= 1
    out['_lam_ge_1'] = lam(D) is not None and lam(D) >= 1
    out['_T2c_hyp'] = hyp_c
    if eps < 1 and eps2 is not None and eps2 < 1 and lam(D) < 1:
        ratio = mean / (abar * kappa ** D)
        out['finite_c'] = (1 - eps) / (1 + eps) <= ratio <= (1 + 4 * eps2 / (1 - eps2)) / (1 - lam(D))
    else:
        out['finite_c'] = None
    return out


CASES = []
for q in range(4, 37):
    L, Lm = L_(q), Lm_(q); h = q // 2
    for m in range(L, min(h, L + Lm - 1) + 1):
        for p in (F(1, 5), F(1, 2), F(4, 5), F(1)):
            for rho in (F(1, 5), F(1, 3), F(1, 2), F(3, 5), F(4, 5)):
                CASES.append((q, m, p, rho))

counts = defaultdict(lambda: [0, 0])   # check -> [applicable, passed]
fails = []
regimes = defaultdict(int)
for (q, m, p, rho) in CASES:
    res = run_case(q, m, p, rho)
    D = m - L_(q)
    regimes['q mod 4 = %d' % (q % 4)] += 1
    regimes['Delta=0' if D == 0 else ('Delta=1' if D == 1 else 'Delta>=2')] += 1
    if p == 1: regimes['p=1'] += 1
    eps = D * (p / 2) / (1 - p / 2) / (L_(q) + 1)
    regimes['eps<1' if eps < 1 else 'eps>=1'] += 1
    for k in ('_eps2_ge_1', '_lam_ge_1', '_T2c_hyp'):
        if res.pop(k): regimes[k[1:]] += 1
    for k, v in res.items():
        if v is None: continue
        counts[k][0] += 1; counts[k][1] += int(v)
        if not v: fails.append((k, q, m, str(p), str(rho)))

MUTS = ['missing_negative_branch', 'endpoint_weight_one', 'mean_endpoint_misplaced', 'wrong_geometric', 'wrong_cq',
        'delta0_shift', 'wrong_kappa', 'trinomial_range']
mut_detect = {}
for mut in MUTS:
    det = 0
    for (q, m, p, rho) in CASES:
        res = run_case(q, m, p, rho, mut)
        if any(v is False for k, v in res.items() if not k.startswith('_')): det += 1
    mut_detect[mut] = det

res = dict(status='TEST ONLY', cases=len(CASES), regimes=dict(regimes),
           note_eps='eps >= 1 cannot occur under the standing hypotheses (Delta < L- <= L+1, theta <= 1); eps2 and lambda >= 1 do occur',
           checks={k: {'applicable': v[0], 'passed': v[1]} for k, v in counts.items()},
           failures=fails[:20], n_failures=len(fails), mutations_detected_in_cases=mut_detect,
           all_mutations_detected=all(v > 0 for v in mut_detect.values()))
json.dump(res, open(OUT, 'w'), indent=1)
print(json.dumps(res, indent=1))
sys.exit(0 if not fails and res['all_mutations_detected'] else 1)
