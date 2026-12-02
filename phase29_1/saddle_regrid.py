"""P29-04/P29-06: re-evaluate all 180 Phase-21 grid rows with the fixed library CGF (no monkey patch), compare with the
historical CSV, and write EXTENDED_SADDLEPOINT_RESULTS_PHASE29_1.csv (historical CSV unchanged)."""
import json, math, sys, time
sys.path.insert(0, '.')
import numpy as np, pandas as pd
from src import noise_distributions as nd, saddlepoint as SP
M = ("normal_cc", "lr_hybrid", "lr_cc1", "lr_cc2", "spmf")
old = pd.read_csv('EXTENDED_SADDLEPOINT_RESULTS.csv', float_precision='round_trip')
def law(name):
    if name.startswith('CBD'): return nd.cbd(int(name[4:-1]))
    if name.startswith('U'): return nd.uniform(int(name[2:-1]))
    return nd.discrete_gaussian(float(name[3:-1]), tail=1e-300)          # as phase21/q4_gauss.py
rows = []; t0 = time.time(); cache = {}
for r in old.itertuples():
    e = cache.setdefault(r.law, law(r.law)); x = r._asdict(); x.pop('Index')
    for m in M:
        x[m + '_old'] = getattr(r, m)
        if r.dfr_zero:
            x[m] = float('nan'); continue
        try: x[m] = SP.log_dfr_approx(m, e, int(r.m), int(r.q)) / math.log(10)
        except Exception as ex: x[m] = float('nan'); x[m + '_error_new'] = repr(ex)[:120]
    rows.append(x)
new = pd.DataFrame(rows)
cmp = {}
for m in M:
    both = new[m].notna() & new[m + '_old'].notna()
    cmp[m] = {"rows_both_evaluated": int(both.sum()), "max_abs_diff_log10": float((new[m] - new[m + '_old'])[both].abs().max()),
              "newly_evaluated": int((new[m].notna() & new[m + '_old'].isna()).sum()),
              "lost": int((new[m].isna() & new[m + '_old'].notna()).sum())}
keep = [c for c in old.columns]
out = new[keep].copy()
out.to_csv('EXTENDED_SADDLEPOINT_RESULTS_PHASE29_1.csv', index=False)
# statistics with explicit denominators
d = out.copy(); d['mid'] = (d.log10_exact_lo + d.log10_exact_hi) / 2
cert = d.certified.astype(bool); zero = d.dfr_zero.astype(bool)
den = {"rows_total": len(d), "rows_dfr_zero": int(zero.sum()), "rows_not_certified": int((~cert).sum()),
       "rows_zero_and_not_certified": int((zero & ~cert).sum()), "rows_used_positive_certified": int((~zero & cert).sum())}
use = d[(~zero) & cert]
stats = {}
for m in M:
    err = use[m] - use.mid; ok = err.notna(); rel = (10 ** err[ok] - 1).abs()
    stats[m] = {"denominator_used_rows": int(len(use)), "evaluated": int(ok.sum()), "failed": int((~ok).sum()),
                "median_abs_log10": float(err[ok].abs().median()), "max_abs_log10": float(err[ok].abs().max()),
                "within_10pct": int((rel <= 0.1).sum()), "share_within_10pct": float((rel <= 0.1).mean()),
                "worst": use.loc[err[ok].abs().idxmax(), ["law", "m", "q", "rho"]].astype(str).to_dict()}
for m in ("lr_cc1", "lr_cc2"):
    stats[m]["robust_by_protocol"] = bool(stats[m]["share_within_10pct"] >= 0.95 and stats[m]["max_abs_log10"] <= 0.1)
res = {"comparison_with_phase21_csv": cmp, "denominators": den, "stats": stats, "seconds": round(time.time() - t0, 1)}
json.dump(res, open('phase29_1/saddle_regrid_summary.json', 'w'), indent=1); print(json.dumps(res, indent=1))
