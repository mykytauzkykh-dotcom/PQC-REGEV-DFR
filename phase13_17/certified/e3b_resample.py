"""P13-08 E3b q=3079 reanalysis: alternative bit generators + alternative sampler (inverse CDF),
and a goodness-of-fit check of the production sampler on the ORIGINAL main-run stream.
New seeds are fixed here (20261201 + k) and never reused elsewhere. Raw E3b data are not modified."""
import json, math, sys, time
sys.path.insert(0, '.')
import numpy as np
from scipy import stats
from src import noise_distributions as nd, lwe
q, m, c = 3079, 256, 0.08
sig = nd.solve_width_for_variance("dgauss", 2 * (c * q) ** 2 / m)
e = nd.discrete_gaussian(sig)
p = e.pmf_float(); p = p / p.sum(); cdf = np.cumsum(p); cdf[-1] = 1.0
CERT = 0.0018401315706770415
out = {"certified_dfr": CERT, "runs": []}

def inv_sample(rng, size):
    return np.searchsorted(cdf, rng.random(size), side="right") + e.lo

for name, bg in [("Philox", np.random.Philox), ("MT19937", np.random.MT19937), ("SFC64", np.random.SFC64)]:
    rng = np.random.Generator(bg(20261201 + len(out["runs"])))
    N, k, t = 2_000_000, 0, time.time()
    for _ in range(N // 20000):
        E = inv_sample(rng, (20000, m)).astype(np.int64)
        R = rng.integers(0, 2, size=(20000, m), dtype=np.int8)
        S = (E * R).sum(axis=1)
        mu = rng.integers(0, 2, size=20000)
        d = (S + mu * (q // 2)) % q
        k += int((lwe.decode_array(d, q) != mu).sum())
    pv = stats.binomtest(k, N, CERT).pvalue
    out["runs"].append({"generator": name, "sampler": "inverse-CDF searchsorted", "seed": 20261201 + len(out["runs"]),
                        "N": N, "k": k, "p_hat": k / N, "binom_p_vs_certified": pv, "seconds": time.time() - t})
    print(out["runs"][-1], flush=True)

# goodness of fit of the production sampler (rng.choice) on a fresh PCG64 stream, 1e7 draws
rng = np.random.default_rng(20261299)
x = e.sample(10_000_000, rng)
vals, cnt = np.unique(x, return_counts=True)
exp_ = 10_000_000 * p[vals - e.lo]
mask = exp_ >= 5
chi = float((((cnt[mask] - exp_[mask]) ** 2) / exp_[mask]).sum())
dof = int(mask.sum() - 1)
out["gof_production_sampler"] = {"draws": 10_000_000, "chi2": chi, "dof": dof, "p": float(stats.chi2.sf(chi, dof)),
                                  "sample_var": float(x.var()), "model_var": float((p * (np.arange(len(p)) + e.lo) ** 2).sum())}
# combined evidence of the original main run
out["original_main"] = {"N": 217376, "k": 473, "binom_p_vs_certified": stats.binomtest(473, 217376, CERT).pvalue}
json.dump(out, open("phase13_17/certified/e3b_resample.json", "w"), indent=2, default=float)
print(json.dumps(out, indent=2, default=float))
