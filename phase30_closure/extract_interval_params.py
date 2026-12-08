"""Phase 30 closure (C02): recover the exact float64 width parameter of every interval-certified configuration,
using the same selection rule as phase18_23/recertify.py (read-only use of the repository), and store it
losslessly (float.hex) next to the archived Phase 29.2 endpoints. Writes phase30_closure/interval_params.json."""
import glob, json, re, sys, os
sys.path.insert(0, '.')
import pandas as pd
from src import noise_distributions as nd
files = [f for f in sorted(glob.glob('data/raw/E*.csv')) if re.search(r'/E[1-5][ab]?_', f) and 'per_key' not in f]
d = pd.concat([pd.read_csv(f).assign(file=f.split('/')[-1]) for f in files], ignore_index=True)
arch = {(r['label'], r['m'], r['q']): r for r in json.load(open('phase29_2/recert/CERTIFIED_DFR_RESULTS.json'))['configurations']}
out, seen = [], set()
for _, r in d.iterrows():
    key = (r.label, round(r.var_e, 12), int(r.m), int(r.q))
    if key in seen or r.dfr_method == 'exact_rational':
        continue
    seen.add(key)
    a = arch[(r.label, int(r.m), int(r.q))]
    assert a['status'] == 'interval_certificate', key
    rec = dict(label=r.label, m=int(r.m), q=int(r.q), var_e=float(r.var_e), source_file=r.file,
               stored_lower=a['cert_lower_float_down'], stored_upper=a['cert_upper_float_up'],
               stored_lower_hex=float(a['cert_lower_float_down']).hex(), stored_upper_hex=float(a['cert_upper_float_up']).hex())
    if r.dist in ('cbd', 'uniform'):
        rec.update(kind=r.dist, param=int(re.findall(r'\d+', r.label)[0]))
    else:
        kind = 'dgauss' if r.dist == 'dgauss' else 'rgauss'
        f = nd.discrete_gaussian if kind == 'dgauss' else nd.rounded_gaussian
        cands = [float(re.findall(r'[\d.]+', r.label)[0]), nd.solve_width_for_variance(kind, r.var_e)]
        w = min(cands, key=lambda w: abs(f(w).variance() - r.var_e))
        rec.update(kind=kind, width=w, width_hex=float(w).hex(), width_from='label' if w == cands[0] else 'solve_width_for_variance')
    out.append(rec)
print(len(out), 'interval configurations')
json.dump(out, open('phase30_closure/interval_params.json', 'w'), indent=1)
