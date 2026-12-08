"""C07 (fast route): exact P0 = Pr[DFR(e) = 0] from Theorem 1, by conditioning on the numbers k, l of positive and negative
coordinates:  Pr[Sigma+ < L, Sigma- < L_-] = sum_{k+l<=m} Mult(m; k, l) * Pr[sum of k positive parts < L] * Pr[sum of l |negative parts| < L_-].
Replaces the 2-D convolution of perkey_zero_mass_T1.py, which was too slow for B >= 2, m = 256 (run cancelled; logged).
Exact rational arithmetic. Only rows with m*B <= h (Theorem 1 hypothesis) are recomputed; for B = 1 and m*B > h the
literal-decoder class enumeration of the original script is used. Public-key-only conditioning is NOT computed."""
import csv, json, os, re, sys
from fractions import Fraction as F
from math import comb
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'phase30'))
import bl_exact as X, bl_theorems as T


def law(name):
    if name.startswith('CBD'): return X.cbd(int(re.findall(r'\d+', name)[0]))
    if name.startswith('U('): return X.uniform(int(re.findall(r'\d+', name)[0]))
    if name.startswith('sparse'): return {-2: F(1, 3), 0: F(1, 3), 2: F(1, 3)}  # phase29_1/perkey_certify.py: weights (1,0,1,0,1)/3
    raise ValueError(name)


def cdf_below(cond, k, thr):
    """Pr[sum of k iid variables with law cond (positive integers) < thr], exact; truncated convolution."""
    v = [F(0)] * thr
    if thr <= 0:
        return F(0)
    v[0] = F(1)
    for _ in range(k):
        w = [F(0)] * thr
        for s, ps in enumerate(v):
            if ps:
                for x, px in cond.items():
                    if s + x < thr:
                        w[s + x] += ps * px
        v = w
    return sum(v)


def cdf_below_all(cond, m, thr):
    """[Pr[sum of k iid ~ cond < thr] for k = 0..m] in one pass (same truncated convolution as cdf_below)."""
    out = []
    v = [F(0)] * thr
    v[0] = F(1)
    out.append(sum(v))
    for _ in range(m):
        w = [F(0)] * thr
        for s, ps in enumerate(v):
            if ps:
                for x, px in cond.items():
                    if s + x < thr:
                        w[s + x] += ps * px
        v = w
        out.append(sum(v))
    return out


def P0_theorem1(chi, m, q):
    L, Lm = T.L_of(q), T.L_minus(q)
    ppos = sum(p for v, p in chi.items() if v > 0); pz = chi.get(0, F(0))
    cond = {v: p / ppos for v, p in chi.items() if v > 0}
    A = cdf_below_all(cond, m, L)
    Bm = cdf_below_all(cond, m, Lm)      # symmetric law: |negative part| has the same conditional law
    tot = F(0)
    for k in range(m + 1):
        for l in range(m + 1 - k):
            tot += F(comb(m, k) * comb(m - k, l)) * ppos ** (k + l) * pz ** (m - k - l) * A[k] * Bm[l]
    return tot


rows = []
for r in csv.DictReader(open(os.path.join(ROOT, 'PERKEY_P0_CERTIFIED.csv'))):
    chi = law(r['law']); B = X.bound(chi); m, q = int(r['m']), int(r['q'])
    lo, hi = F(r['P0_lo']), F(r['P0_hi'])
    if m * B <= q // 2:
        P0 = P0_theorem1(chi, m, q); method = 'Theorem 1 (exact, fast route)'
    elif B == 1:
        # ternary, any m: for 0 < rho < 1 the attainable values of S are exactly the integers in [-N, P]
        # (subset sums of P ones and N minus-ones), so DFR(e) = 0 iff f(s) = 0 for every s in [-N, P] (literal decoder).
        P0 = F(0)
        for c in X.all_classes(chi, m):
            Pp, Nn = c.get(1, 0), c.get(-1, 0)
            if all(X.fail_weight(q, s) == 0 for s in range(-Nn, Pp + 1)):
                P0 += X.class_prob(c, chi)
        method = 'class enumeration, support-interval test with the literal decoder (exact)'
    else:
        rows.append(dict(law=r['law'], m=m, q=q, method='not recomputed (outside the Theorem 1 hypothesis, B >= 2)')); continue
    rows.append(dict(law=r['law'], m=m, q=q, method=method, P0_float=float(P0), P0_exact=f"{P0.numerator}/{P0.denominator}" if P0.denominator.bit_length() < 4000 else 'long',
                     inside_certified_interval=bool(lo <= P0 <= hi)))
    print(r['law'], m, q, method, float(P0), rows[-1]['inside_certified_interval'], flush=True)
done = [x for x in rows if 'inside_certified_interval' in x]
summ = dict(rows=len(rows), recomputed=len(done), inside=sum(x['inside_certified_interval'] for x in done),
            note='compared with the Phase 29.1 certified interval [P0_lo, P0_hi]; the archived exact-repr columns are interval endpoints, not P0 itself')
json.dump(dict(summary=summ, rows=rows), open(os.path.join(HERE, 'PERKEY_ZERO_MASS_T1.json'), 'w'), indent=1)
print(json.dumps(summ))
sys.exit(0 if summ['inside'] == summ['recomputed'] else 1)
