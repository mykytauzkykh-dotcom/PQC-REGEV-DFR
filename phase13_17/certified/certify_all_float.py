"""Certify every float-computed DFR in data/raw (E1-E5) with integer interval arithmetic (P13-01/07)."""
import glob, json, math, re, sys, time
sys.path.insert(0, '.')
import pandas as pd
from src import noise_distributions as nd, certified as C
rows = []
files = [f for f in sorted(glob.glob('data/raw/E*.csv')) if re.search(r'/E[1-5][ab]?_', f) and 'per_key' not in f]
d = pd.concat([pd.read_csv(f).assign(file=f) for f in files], ignore_index=True)
d = d[d.dfr_method != 'exact_rational']
seen = {}
def make(r):
    if r.dist == 'cbd':
        return nd.cbd(int(re.findall(r'\d+', r.label)[0]))
    if r.dist == 'uniform':
        return nd.uniform(int(re.findall(r'\d+', r.label)[0]))
    kind = 'dgauss' if r.dist == 'dgauss' else 'rgauss'
    f = nd.discrete_gaussian if kind == 'dgauss' else nd.rounded_gaussian
    cands = [float(re.findall(r'[\d.]+', r.label)[0]), nd.solve_width_for_variance(kind, r.var_e)]
    best = min(cands, key=lambda w: abs(f(w).variance() - r.var_e))
    return f(best, tail=1e-40)
for _, r in d.iterrows():
    key = (r.label, r.var_e, int(r.m), int(r.q))
    if key in seen:
        rows.append(dict(seen[key], file=r.file, experiment=r.experiment)); continue
    e = make(r)
    t = time.time()
    iv = C.interval_dfr(e, int(r.m), int(r.q), prec=128, gaussian_tail=1e-40)
    lo, hi = float(iv['lower']), float(iv['upper'])
    res = {"label": r.label, "m": int(r.m), "q": int(r.q), "reported": r.dfr, "reported_err_bound": r.abs_err_bound,
           "method": r.dfr_method, "cert_lower": lo, "cert_upper": hi,
           "reported_minus_cert_rel": (r.dfr - lo) / lo if lo > 0 else None,
           "reported_within_reported_bound": bool(abs(r.dfr - lo) <= r.abs_err_bound + (hi - lo)),
           "var_match": abs(e.variance() - r.var_e) / r.var_e, "seconds": time.time() - t}
    seen[key] = res
    rows.append(dict(res, file=r.file, experiment=r.experiment))
    print(res, flush=True)
pd.DataFrame(rows).to_csv('phase13_17/certified/float_certification.csv', index=False)
df = pd.DataFrame(rows)
summary = {"rows": len(df), "unique": len(seen),
           "all_within_reported_bound": bool(df.reported_within_reported_bound.all()),
           "max_rel_dev": float(df.reported_minus_cert_rel.abs().max()),
           "max_var_mismatch": float(df.var_match.max())}
json.dump(summary, open('phase13_17/certified/float_certification_summary.json', 'w'), indent=2)
print(summary)
