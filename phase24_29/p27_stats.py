"""Phase 27 (protocol phase24_29/PHASE27_PROTOCOL.md)."""
import json, math, sys, time
sys.path.insert(0, '.'); sys.path.insert(0, 'phase21')
import numpy as np, pandas as pd
from scipy.stats import binomtest, beta
from src import noise_distributions as nd, saddlepoint as SP, analytical_bounds as AB
from src.noise_distributions import Distribution
import perkey_lib as PK
OUT = {}
# P4 Holm
d = pd.read_csv('data/processed/mc_vs_exact.csv', float_precision='round_trip')
pv = []
for r in d.itertuples():
    p_re = binomtest(int(r.fail), int(r.N), float(r.exact)).pvalue if r.exact > 0 else (1.0 if r.fail == 0 else 0.0)
    pv.append(p_re)
d['p_recomputed'] = pv
o = np.argsort(d.p_recomputed.values); n = len(d); rej = np.zeros(n, bool)
for i, k in enumerate(o):
    if d.p_recomputed.values[k] <= 0.05 / (n - i): rej[k] = True
    else: break
e3 = d[(d.source.str.startswith('E3b')) & (d.q == 3079)]
OUT["P4_holm"] = {"family": n, "rejections_recomputed": int(rej.sum()), "rejections_stored": int(d.holm_reject.sum()),
                  "max_abs_diff_p_stored_vs_recomputed": float((d.binom_pvalue - d.p_recomputed).abs().max()),
                  "smallest_p": float(d.p_recomputed.min()), "first_holm_threshold": 0.05 / n,
                  "E3b_rows": e3[['N', 'fail', 'exact', 'binom_pvalue', 'p_recomputed', 'holm_reject']].to_dict('records'),
                  "expected_false_rejections_if_all_nulls_true_upper": 0.05}
print(OUT["P4_holm"], flush=True)
# P3 saddlepoint NaN configurations
class StableCGF(AB.CGF):
    def __init__(self, X):
        super().__init__(X); keep = self.p > 0; self.x = self.x[keep]; self.p = self.p[keep]
orig = SP.CGF
SP.CGF = StableCGF
e = nd.discrete_gaussian(1.0, tail=1e-300)
p3 = []
q4 = pd.read_csv('EXTENDED_SADDLEPOINT_RESULTS.csv', float_precision='round_trip')
for q in (502, 466):
    row = q4[(q4.law == 'DG(1)') & (q4.m == 32) & (q4.q == q)].iloc[0]
    r = {"q": q, "log10_exact_lo": row.log10_exact_lo, "log10_exact_hi": row.log10_exact_hi}
    for meth in ("normal_cc", "lr_hybrid", "lr_cc1", "lr_cc2", "spmf"):
        try: r[meth] = SP.log_dfr_approx(meth, e, 32, q) / math.log(10)
        except Exception as ex: r[meth] = None; r[meth + "_error"] = repr(ex)[:100]
    mid = 0.5 * (row.log10_exact_lo + row.log10_exact_hi)
    for meth in ("normal_cc", "lr_hybrid", "lr_cc1", "lr_cc2", "spmf"):
        if r.get(meth) is not None: r[meth + "_abs_log10_err"] = abs(r[meth] - mid); r[meth + "_within_10pct"] = abs(10 ** (r[meth] - mid) - 1) <= 0.10
    p3.append(r); print(r, flush=True)
# consistency check: stable CGF on an already-evaluated configuration gives the same numbers as Phase 21
row = q4[(q4.law == 'DG(1)') & (q4.m == 32) & (q4.q == 342)].iloc[0]
OUT["P3_consistency_q342"] = {"phase21_lr_cc1": row.lr_cc1, "stable": SP.log_dfr_approx("lr_cc1", e, 32, 342) / math.log(10)}
SP.CGF = orig
OUT["P3_saddlepoint_nan_configs"] = p3
pd.DataFrame(p3).to_csv('PHASE27_SADDLEPOINT_FIX.csv', index=False)
# P1/P2 per-key zero mass
sparse = Distribution("sparse{-2,0,2}", -2, (1, 0, 1, 0, 1), 3, params={"support": "{-2,0,2}"})
laws = {"CBD(1)": nd.cbd(1), "CBD(2)": nd.cbd(2), "CBD(3)": nd.cbd(3), "U(1)": nd.uniform(1), "U(2)": nd.uniform(2), "sparse{-2,0,2}": sparse}
pk = pd.read_csv('PER_KEY_EXACT_DISTRIBUTIONS.csv', float_precision='round_trip')
rows = []
for r in pk.itertuples():
    t = time.time()
    v, w = PK.perkey_law(laws[r.law], int(r.m), int(r.q))
    R = float(w.sum()); P0 = float(w[v == 0].sum()); pos = v[v > 0]
    dropped_upper = max(0.0, 1.0 - R) + 1e-12
    x = {"law": r.law, "m": int(r.m), "q": int(r.q), "rho": r.rho, "median_phase21": r.median, "P0": P0, "retained_weight": R,
         "min_positive_atom": float(pos.min()) if len(pos) else None,
         "median_zero_exact": bool(P0 >= 0.5 + dropped_upper), "median_positive_exact": bool(P0 + dropped_upper < 0.5)}
    for K in (100, 1000, 10000):
        x[f"K{K}_exact_P_mean_zero"] = P0 ** K
        reps = 20000 if K <= 1000 else 2000
        sim = getattr(r, f"K{K}_P_mean_is_zero")
        if not (isinstance(sim, float) and math.isnan(sim)):
            k = round(sim * reps); lo = beta.ppf(0.005, k, reps - k + 1) if k > 0 else 0.0; hi = beta.ppf(0.995, k + 1, reps - k) if k < reps else 1.0
            x[f"K{K}_sim"] = sim; x[f"K{K}_exact_in_99CI"] = bool(lo - 1e-12 <= P0 ** K <= hi + 1e-12)
    x["seconds"] = round(time.time() - t, 1); rows.append(x); print(x, flush=True)
    pd.DataFrame(rows).to_csv('PHASE27_PERKEY_ZERO_MASS.csv', index=False)
X = pd.DataFrame(rows)
OUT["P1"] = {"configs": len(X), "median_zero_phase21": int((X.median_phase21 == 0).sum()), "median_zero_exact": int(X.median_zero_exact.sum()),
             "median_positive_exact": int(X.median_positive_exact.sum()),
             "undecided": int((~X.median_zero_exact & ~X.median_positive_exact).sum()),
             "min_positive_atom_overall": float(X.min_positive_atom.dropna().min())}
OUT["P2"] = {f"K{K}": {"configs_with_sim": int(X[f"K{K}_exact_in_99CI"].notna().sum()), "exact_inside_99CI": int(X[f"K{K}_exact_in_99CI"].fillna(False).sum()),
                       "configs_exact_P_gt_0.01": int((X[f"K{K}_exact_P_mean_zero"] > 0.01).sum())} for K in (100, 1000, 10000)}
json.dump(OUT, open('PHASE27_RESULTS.json', 'w'), indent=1, default=str); print(json.dumps(OUT, indent=1, default=str))
