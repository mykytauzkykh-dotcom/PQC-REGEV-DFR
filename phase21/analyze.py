"""Phase 21 analysis: merges Q4 parts, applies the protocol criteria, summarises Q1-Q3."""
import json, math
import numpy as np, pandas as pd
fin = pd.read_csv('phase21/q4_finite.csv'); fin['certified'] = True
gau = pd.read_csv('phase21/q4_gauss.csv')
q4 = pd.concat([fin, gau], ignore_index=True)
q4.to_csv('EXTENDED_SADDLEPOINT_RESULTS.csv', index=False)
use = q4[(~q4.dfr_zero.astype(bool)) & (q4.certified.astype(bool))].copy()
use['mid'] = (use.log10_exact_lo + use.log10_exact_hi) / 2
out = {"q4_rows": len(q4), "q4_used": len(use), "q4_not_certified": int((~q4.certified.astype(bool)).sum()),
       "q4_gauss_m512_dropped": 15}
for meth in ("normal_cc", "lr_hybrid", "lr_cc1", "lr_cc2", "spmf"):
    err = use[meth] - use.mid; ok = err.notna()
    rel = (10 ** err[ok] - 1).abs()
    out[meth] = {"n": int(ok.sum()), "failed_to_evaluate": int((~ok).sum()), "median_abs_log10": float(err[ok].abs().median()),
                 "max_abs_log10": float(err[ok].abs().max()), "share_within_10pct": float((rel <= 0.1).mean()),
                 "worst": use.loc[err[ok].abs().idxmax(), ["law", "m", "q", "rho"]].to_dict()}
for meth in ("lr_cc1", "lr_cc2"):
    o = out[meth]; o["robust_on_grid_by_protocol"] = bool(o["share_within_10pct"] >= 0.95 and o["max_abs_log10"] <= 0.1)  # protocol criterion exactly; failures reported separately
pk = pd.read_csv('PER_KEY_EXACT_DISTRIBUTIONS.csv')
pk_pos = pk[pk.get('skipped_dfr_zero', pd.Series(False, index=pk.index)).fillna(False) != True]
out["q1_configs"] = len(pk); out["q1_positive"] = len(pk_pos)
out["q1_max_rel_err_mean"] = float(pk_pos.rel_err_mean_vs_exact.max())
out["q2_max_rel_diff_variance_enum_vs_moments"] = float(pk_pos.rel_diff_var_enum_vs_moments.max())
out["q1_share_median_zero"] = float((pk_pos['median'] == 0).mean())
json.dump(out, open('phase21/analysis_summary.json', 'w'), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
