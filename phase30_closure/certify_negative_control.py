"""Negative control for the Arb comparison: perturb the recovered width parameter (rounding to the 6 significant digits
of the label, or +/- 1e-9 relative) for the 36+30 Gaussian rows whose width was solved from the variance. A comparison
that could not detect such perturbations would carry no information."""
import json, os, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import certify_independent as C
params = json.load(open(os.path.join(HERE, 'interval_params.json')))
res = []
for p in params:
    if p.get('width_from') != 'solve_width_for_variance':
        continue
    w = float.fromhex(p['width_hex'])
    lab = float(p['label'][3:-1])
    for tag, w2 in (('label_6_digits', lab), ('plus_1e-9_rel', w * (1 + 1e-9))):
        lo, hi, T, prec = C.arb_dfr(p['kind'], float(w2).hex(), p['m'], p['q'], p['stored_lower'])
        L, H = C.frac_of_arb_endpoint(lo), C.frac_of_arb_endpoint(hi)
        inside = F(p['stored_lower']) <= L and H <= F(p['stored_upper'])
        res.append(dict(label=p['label'], m=p['m'], q=p['q'], perturbation=tag, still_inside_stored=bool(inside)))
summ = {t: dict(rows=sum(r['perturbation'] == t for r in res), still_inside=sum(r['still_inside_stored'] for r in res if r['perturbation'] == t))
        for t in ('label_6_digits', 'plus_1e-9_rel')}
json.dump(dict(summary=summ, rows=res), open(os.path.join(HERE, 'CERTIFICATE_NEGATIVE_CONTROL.json'), 'w'), indent=1)
print(json.dumps(summ, indent=1))
