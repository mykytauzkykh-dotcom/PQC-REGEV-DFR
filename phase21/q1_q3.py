"""Phase 21 Q1-Q3 (protocol frozen): exact per-key laws, moments by the mod-q recursion, sampling error of K-key means."""
import json, math, sys, time
sys.path.insert(0, '.'); sys.path.insert(0, 'phase21')
import numpy as np, pandas as pd
from src import noise_distributions as nd, exact_probability as ep
from src.noise_distributions import Distribution
import perkey_lib as PK  # same code as src/perkey.py
sparse = Distribution("sparse{-2,0,2}", -2, (1, 0, 1, 0, 1), 3, params={"support": "{-2,0,2}"})
def qs(m, B):
    out = []
    for rho in (1.25, 2, 4):
        Mt = int(m * B / rho); out.append((rho, 4 * Mt + 2))
    out.append(("q257", 257)); return out
grid = []
for e, name in ((nd.cbd(1), "CBD(1)"), (nd.cbd(2), "CBD(2)")):
    for m in (64, 128, 256): grid += [(name, e, m, rho, q) for rho, q in qs(m, e.bound)]
for e, name in ((nd.cbd(3), "CBD(3)"), (nd.uniform(1), "U(1)"), (nd.uniform(2), "U(2)"), (sparse, "sparse{-2,0,2}")):
    for m in (64, 128): grid += [(name, e, m, rho, q) for rho, q in qs(m, e.bound)]
rows, laws = [], {}
for li, (name, e, m, rho, q) in enumerate(grid):
    t = time.time()
    ex = ep.dfr_exact(e, m, q)
    r = {"law": name, "m": m, "q": q, "rho": rho, "exact_dfr": float(ex)}
    if ex == 0:
        r["skipped_dfr_zero"] = True; rows.append(r); print(r, flush=True); continue
    v, w = PK.perkey_law(e, m, q)
    r.update(PK.summarise(v, w, ex))
    m1, m2 = PK.moments_modq(e, m, q)
    r["moment1_modq"] = m1; r["moment2_modq"] = m2
    r["var_from_moments"] = m2 - m1 * m1
    r["rel_diff_var_enum_vs_moments"] = abs(r["variance"] - (m2 - m1 * m1)) / max(r["variance"], 1e-300)
    rng = np.random.default_rng(20261221 + li)
    cw = np.cumsum(w / w.sum())
    for K in (100, 1000, 10000):
        reps = 20000 if K <= 1000 else 2000
        means = np.empty(reps)
        for b in range(0, reps, 500):
            k = min(500, reps - b)
            idx = np.minimum(np.searchsorted(cw, rng.random((k, K))), len(v) - 1)
            means[b:b + k] = v[idx].mean(axis=1)
        ratio = r["mean"] / np.where(means > 0, means, np.nan)
        r[f"K{K}_ratio_median"] = float(np.nanmedian(ratio)); r[f"K{K}_ratio_q05"] = float(np.nanquantile(ratio, 0.05))
        r[f"K{K}_ratio_q95"] = float(np.nanquantile(ratio, 0.95)); r[f"K{K}_P_mean_is_zero"] = float((means == 0).mean())
    r["seconds"] = round(time.time() - t, 1)
    rows.append(r); print({k: r[k] for k in ("law", "m", "q", "rho", "exact_dfr", "median", "log10_mean_over_median", "rel_err_mean_vs_exact", "rel_diff_var_enum_vs_moments", "seconds")}, flush=True)
    pd.DataFrame(rows).to_csv('PER_KEY_EXACT_DISTRIBUTIONS.csv', index=False)
# Q2 on discrete Gaussians (moments only; no enumeration possible)
g = []
for s in (1.0, 1.5, 2.0):
    e = nd.discrete_gaussian(s)
    for m in (64, 128):
        B = math.ceil(4 * s)
        for rho, q in qs(m, B)[:3]:
            m1, m2 = PK.moments_modq(e, m, q)
            dfr = ep.dfr_float(e, m, q)[0]
            g.append({"law": f"DG({s})", "m": m, "q": q, "rho": rho, "moment1": m1, "dfr_float": dfr, "moment2": m2,
                      "cv": math.sqrt(max(m2 - m1 * m1, 0)) / m1 if m1 > 0 else None,
                      "truncation_bound_on_moments": 2 * m * e.trunc_mass})
            print(g[-1], flush=True)
pd.DataFrame(g).to_csv('phase21/dgauss_moments.csv', index=False)
print("done")
