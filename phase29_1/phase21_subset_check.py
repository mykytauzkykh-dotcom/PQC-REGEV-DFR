"""Quick-mode check of a fixed Phase-21 subset (Phase 29.1, P29-03). Recomputes, without writing to tracked files:
  * per-key law summaries for 3 configurations (CBD(1) m=64 q=66, U(1) m=64 q=66, sparse{-2,0,2} m=64 q=130)
    and compares mean/median/P_gt_mean with PER_KEY_EXACT_DISTRIBUTIONS.csv;
  * the 5 approximations for 6 rows of EXTENDED_SADDLEPOINT_RESULTS_PHASE29_1.csv (incl. the two Phase-27 rows).
Exit code 0 iff every comparison is within tolerance (1e-9 relative / 1e-9 in log10)."""
import json, math, os, sys
sys.path.insert(0, '.'); sys.path.insert(0, 'phase21')
import pandas as pd
from src import noise_distributions as nd, saddlepoint as SP
from src.noise_distributions import Distribution
import perkey_lib as PK
out_dir = os.environ.get('MCPQC_OUTPUT_DIR', 'reproduction_output'); os.makedirs(out_dir, exist_ok=True)
fails = []; res = {"perkey": [], "saddle": []}
sparse = Distribution("sparse{-2,0,2}", -2, (1, 0, 1, 0, 1), 3, params={"support": "{-2,0,2}"})
pk = pd.read_csv('PER_KEY_EXACT_DISTRIBUTIONS.csv', float_precision='round_trip')
for name, e, m, q in (("CBD(1)", nd.cbd(1), 64, 66), ("U(1)", nd.uniform(1), 64, 66), ("sparse{-2,0,2}", sparse, 64, 130)):
    row = pk[(pk.law == name) & (pk.m == m) & (pk.q == q)].iloc[0]
    s = PK.summarise(*PK.perkey_law(e, m, q))
    for k in ("mean", "median", "P_gt_mean"):
        ok = abs(s[k] - row[k]) <= 1e-9 * max(abs(row[k]), 1e-300)
        res["perkey"].append({"law": name, "m": m, "q": q, "field": k, "new": s[k], "old": float(row[k]), "ok": ok})
        if not ok: fails.append(("perkey", name, m, q, k))
sp = pd.read_csv('EXTENDED_SADDLEPOINT_RESULTS_PHASE29_1.csv', float_precision='round_trip')
def law(n):
    if n.startswith('CBD'): return nd.cbd(int(n[4:-1]))
    if n.startswith('U'): return nd.uniform(int(n[2:-1]))
    return nd.discrete_gaussian(float(n[3:-1]), tail=1e-300)
for n, m, q in (("CBD(1)", 32, 126), ("U(2)", 32, 250), ("CBD(3)", 128, None), ("DG(2)", 32, None), ("DG(1)", 32, 502), ("DG(1)", 32, 466)):
    sel = sp[(sp.law == n) & (sp.m == m)] if q is None else sp[(sp.law == n) & (sp.m == m) & (sp.q == q)]
    r = sel.iloc[0]
    for meth in ("normal_cc", "lr_hybrid", "lr_cc1", "lr_cc2", "spmf"):
        v = SP.log_dfr_approx(meth, law(n), m, int(r.q)) / math.log(10)
        ok = math.isfinite(v) and abs(v - r[meth]) <= 1e-9 * max(1.0, abs(r[meth]))
        res["saddle"].append({"law": n, "m": m, "q": int(r.q), "method": meth, "new": v, "old": float(r[meth]), "ok": ok})
        if not ok: fails.append(("saddle", n, m, int(r.q), meth))
res["failures"] = fails
json.dump(res, open(os.path.join(out_dir, 'phase21_subset_check.json'), 'w'), indent=1, default=str)
print(f"phase21 subset: {len(res['perkey']) + len(res['saddle'])} comparisons, {len(fails)} failures")
sys.exit(1 if fails else 0)
