"""Run the frozen SADDLEPOINT protocol (see SADDLEPOINT_PROTOCOL.md; hash in PROTOCOL_HASH.txt)."""
import json, math, re, sys, time
sys.path.insert(0, '.')
import numpy as np, pandas as pd
from src import saddlepoint as SP, noise_distributions as nd, exact_probability as ep
d = pd.read_csv('data/raw/E5_exact_vs_approx.csv')
def make(r):
    if r.dist == 'cbd': return nd.cbd(int(re.findall(r'\d+', r.label)[0]))
    if r.dist == 'uniform': return nd.uniform(int(re.findall(r'\d+', r.label)[0]))
    f = nd.discrete_gaussian
    cands = [float(re.findall(r'[\d.]+', r.label)[0]), nd.solve_width_for_variance('dgauss', r.var_e)]
    return f(min(cands, key=lambda w: abs(f(w).variance() - r.var_e)))
METHODS = ['normal', 'normal_cc', 'lr_hybrid', 'lr_cc1', 'lr_cc2', 'spmf']
rows = []
for i, r in d.iterrows():
    e = make(r); m, q = int(r.m), int(r.q)
    if r.dfr_method == 'exact_rational':
        ex = ep.dfr_exact(e, m, q)
        lex = (math.log(ex.numerator) - math.log(ex.denominator)) / math.log(10) if ex > 0 else float('-inf')
    else:
        lex = r.log10_dfr
    row = {"idx": i, "label": r.label, "m": m, "q": q, "B": int(r.B), "M_star": int(r.M_star),
           "log10_exact": lex, "near_threshold": bool(1 < r.B * m / r.M_star <= 2)}
    for meth in METHODS:
        t = time.time()
        v = SP.log_dfr_approx(meth, e, m, q) / math.log(10)
        row[meth] = v; row[meth + "_s"] = time.time() - t
    for b in ['hoeffding', 'chernoff']:
        row[b] = SP.log_dfr_bound(b, e, m, q) / math.log(10)
    rows.append(row); print(i, r.label, m, q, round(lex, 3), {k: round(row[k] - lex, 4) if np.isfinite(lex) else row[k] for k in METHODS}, flush=True)
df = pd.DataFrame(rows); df.to_csv('phase13_17/saddlepoint/variants.csv', index=False)
pos = df[np.isfinite(df.log10_exact)]
summ = {"n_positive": int(len(pos)), "n_zero": int((~np.isfinite(df.log10_exact)).sum()),
        "previously_analysed_positive": 129, "methods": {}}
for meth in METHODS + ['hoeffding', 'chernoff']:
    err = (pos[meth] - pos.log10_exact)
    ae = err.abs()
    near = pos[pos.near_threshold]
    ne = (near[meth] - near.log10_exact).abs()
    summ["methods"][meth] = {"median_abs_log10_err": float(ae.median()), "p90": float(ae.quantile(0.9)), "max": float(ae.max()),
                             "share_rel_err_le_10pct": float(((10 ** err - 1).abs() <= 0.1).mean()),
                             "near_n": int(len(near)), "near_median": float(ne.median()), "near_max": float(ne.max()),
                             "nan_count": int(pos[meth].isna().sum()), "min_signed_err": float(err.min()), "max_signed_err": float(err.max())}
best = pos[['lr_hybrid', 'lr_cc1', 'lr_cc2']].sub(pos.log10_exact, axis=0).abs().idxmin(axis=1).value_counts().to_dict()
summ["most_accurate_count"] = {k: int(v) for k, v in best.items()}
zero = df[~np.isfinite(df.log10_exact)]
summ["zero_rows_methods_return_zero"] = {meth: int((zero[meth] == float('-inf')).sum()) for meth in METHODS}
json.dump(summ, open('phase13_17/saddlepoint/variants_summary.json', 'w'), indent=2)
print(json.dumps(summ, indent=2))
