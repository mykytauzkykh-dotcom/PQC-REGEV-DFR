"""C07: reproduce the Phase 29.1 certified per-key zero mass P0 = Pr[DFR(e) = 0] from Theorem 1 (exact rational),
for the configurations satisfying m*B <= h; for ternary laws outside that hypothesis, exact class enumeration with the
literal decoder. Conditioning object: the latent noise vector e of key generation (= full key, by the noise identity);
public-key-only conditioning is NOT computed here."""
import csv, json, os, re, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'phase30'))
import bl_exact as X, bl_theorems as T
def law(name):
    if name.startswith('CBD'): return X.cbd(int(re.findall(r'\d+', name)[0]))
    if name.startswith('U('): return X.uniform(int(re.findall(r'\d+', name)[0]))
    if name.startswith('sparse'): return {-2: F(1, 3), 0: F(1, 3), 2: F(1, 3)}  # phase29_1/perkey_certify.py: weights (1,0,1,0,1)/3
rows = []
for r in csv.DictReader(open(os.path.join(ROOT, 'PERKEY_P0_CERTIFIED.csv'))):
    chi = law(r['law']); B = X.bound(chi); m, q = int(r['m']), int(r['q'])
    lo, hi = F(r['P0_lo']), F(r['P0_hi'])
    lo_ex = F(r['P0_lo_exact_repr']) if '/' in r['P0_lo_exact_repr'] or r['P0_lo_exact_repr'].isdigit() else None
    if m * B <= q // 2:
        P0 = 1 - T.prob_nonzero_general(chi, m, q); method = 'Theorem 1 (exact)'
    elif B == 1:
        P0 = sum(X.class_prob(c, chi) for c in X.all_classes(chi, m) if X.dfr_of_counts(c, F(1, 2), q) == 0); method = 'class enumeration, literal decoder (exact)'
    else:
        rows.append(dict(law=r['law'], m=m, q=q, method='not recomputed (outside T1 hypothesis, B>=2)')); continue
    rows.append(dict(law=r['law'], m=m, q=q, method=method, P0_float=float(P0), inside_certified_interval=bool(lo <= P0 <= hi),
                     equals_archived_exact=(P0 == lo_ex) if lo_ex is not None and r['P0_exact_available'] == 'True' else None))
done = [x for x in rows if 'inside_certified_interval' in x]
summ = dict(rows=len(rows), recomputed=len(done), inside=sum(x['inside_certified_interval'] for x in done),
            exact_equal=sum(1 for x in done if x['equals_archived_exact']), exact_compared=sum(1 for x in done if x['equals_archived_exact'] is not None))
json.dump(dict(summary=summ, rows=rows), open(os.path.join(HERE, 'PERKEY_ZERO_MASS_T1.json'), 'w'), indent=1)
print(json.dumps(summ))
sys.exit(0 if summ['inside'] == summ['recomputed'] else 1)
