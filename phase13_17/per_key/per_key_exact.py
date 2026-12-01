"""P13-14: exact distribution of the per-key DFR(e) over keys e ~ CBD(eta)^m (m=256, q=257), eta=1,2.

Lemma (elementary): with r_i = (1+eps_i)/2, eps_i Rademacher,  S = T/2 + (1/2) sum eps_i |e_i|  where
T = sum e_i, and eps_i e_i has the law of eps_i |e_i|.  Hence DFR(e) depends on e only through T and the
histogram of |e_i|.  We enumerate histograms and T exactly (multinomial / binomial weights) and evaluate
DFR(T, hist) by convolution (eta=1: exact integers; eta=2: float64, cross-checked against the exact
production per-key routine on random keys).  Output: exact law of DFR(e), its mean (must equal the
key-averaged exact DFR), quantiles, and the sampling distribution of the mean of K=1000 sampled keys."""
import json, math, sys, time
from fractions import Fraction
sys.path.insert(0, '.')
import numpy as np
from src import exact_probability as ep, noise_distributions as nd

m, q, K = 256, 257, 1000
fw2 = np.array([int(2 * x) for x in ep.failure_weights_mod_q(q)], dtype=np.int64)   # 2*fails in {0,1,2}
out = {"m": m, "q": q}

def law_eta1_exact():
    vals, wts = [], []           # DFR numerators/denominators exact; weights exact
    for n1 in range(m + 1):
        A = [math.comb(n1, j) for j in range(n1 + 1)]          # W = 2j - n1
        w_hist = Fraction(math.comb(m, n1), 2 ** m)          # P(|e|=1)=1/2
        for p in range(n1 + 1):                              # T = 2p - n1
            T = 2 * p - n1
            num = sum(A[j] * int(fw2[((T + 2 * j - n1) // 2) % q]) for j in range(n1 + 1))
            dfr = Fraction(num, 2 * 2 ** n1)
            vals.append(dfr); wts.append(w_hist * Fraction(math.comb(n1, p), 2 ** n1))
    return vals, wts

def law_eta2_float():
    P = {0: 6 / 16, 1: 8 / 16, 2: 2 / 16}       # law of |e| for CBD(2); sign uniform for |e|>0
    lgm = math.lgamma(m + 1)
    vals, wts = [], []
    for n2 in range(m + 1):
        for n1 in range(m - n2 + 1):
            n0 = m - n1 - n2
            lw = lgm - math.lgamma(n0 + 1) - math.lgamma(n1 + 1) - math.lgamma(n2 + 1) + n0 * math.log(P[0]) + n1 * math.log(P[1]) + n2 * math.log(P[2])
            w = math.exp(lw)
            if w < 1e-300:
                continue
            b1 = np.array([math.comb(n1, j) for j in range(n1 + 1)], dtype=float) / 2.0 ** n1   # eps-sum over class 1: 2j-n1 (step 2)
            b2 = np.array([math.comb(n2, j) for j in range(n2 + 1)], dtype=float) / 2.0 ** n2   # class 2: 4j-2n2 (step 4)
            b1s = np.zeros(2 * n1 + 1); b1s[::2] = b1
            b2s = np.zeros(4 * n2 + 1); b2s[::4] = b2
            W = np.convolve(b1s, b2s); Wlo = -n1 - 2 * n2                                      # law of W on Wlo..
            # T law given histogram: T = (2p1-n1) + 2(2p2-n2), same shape as W (sign sums)
            Tl = W; Tlo = Wlo
            idx_w = np.arange(len(W)) + Wlo
            for ti, tp in enumerate(Tl):
                if tp == 0:
                    continue
                T = ti + Tlo
                s = (T + idx_w) // 2
                dfr = float((W * fw2[s % q]).sum()) / 2
                vals.append(dfr); wts.append(w * tp)
    return vals, wts

res = {}
t = time.time()
v1, w1 = law_eta1_exact()
mean1 = sum(a * b for a, b in zip(v1, w1))
ex1 = ep.dfr_exact(nd.cbd(1), m, q)
res[1] = (np.array([float(x) for x in v1]), np.array([float(x) for x in w1]))
out["eta1"] = {"mean_equals_key_averaged_exact": mean1 == ex1, "key_averaged_exact": float(ex1),
               "total_weight_is_one": sum(w1) == 1, "seconds": time.time() - t}
print(out["eta1"], flush=True)
t = time.time()
v2, w2 = law_eta2_float()
res[2] = (np.array(v2), np.array(w2))
ex2 = float(ep.dfr_exact(nd.cbd(2), m, q))
out["eta2"] = {"mean_float": float((res[2][0] * res[2][1]).sum()), "key_averaged_exact": ex2,
               "rel_diff_mean": abs(float((res[2][0] * res[2][1]).sum()) - ex2) / ex2,
               "total_weight": float(res[2][1].sum()), "seconds": time.time() - t}
print(out["eta2"], flush=True)

# cross-check eta=2 evaluator against the exact production per-key routine on random keys
rng = np.random.default_rng(20261210)
chk = []
for _ in range(5):
    e = nd.cbd(2).sample(m, rng)
    exact = float(ep.dfr_fixed_key_exact(list(map(int, e)), q))
    T = int(e.sum()); n1 = int((np.abs(e) == 1).sum()); n2 = int((np.abs(e) == 2).sum())
    b1 = np.array([math.comb(n1, j) for j in range(n1 + 1)], float) / 2.0 ** n1
    b2 = np.array([math.comb(n2, j) for j in range(n2 + 1)], float) / 2.0 ** n2
    b1s = np.zeros(2 * n1 + 1); b1s[::2] = b1
    b2s = np.zeros(4 * n2 + 1); b2s[::4] = b2
    W = np.convolve(b1s, b2s); idx = np.arange(len(W)) - n1 - 2 * n2
    val = float((W * fw2[((T + idx) // 2) % q]).sum()) / 2
    chk.append({"exact": exact, "lemma": val, "rel": abs(val - exact) / exact if exact else abs(val)})
out["eta2_crosscheck"] = chk

import pandas as pd
samp = pd.read_csv('data/raw/E5_per_key.csv')
for eta in (1, 2):
    v, w = res[eta]
    o = np.argsort(v); v, w = v[o], w[o]; cw = np.cumsum(w); cw /= cw[-1]
    q_ = lambda p: float(v[np.searchsorted(cw, p)])
    mean = float((v * w).sum())
    s = samp[samp.eta == eta].dfr_key.values
    # KS distance between the sample and the exact law (sample is i.i.d. from this law)
    # KS on atoms with a relative tolerance: sample values were computed in float64 and differ from the
    # exact atoms by ~1e-13 relative, so evaluate both CDFs at x*(1+1e-9) for every sample point x
    ss = np.sort(s)
    pts = ss * (1 + 1e-9) + 1e-320
    F_exact = cw[np.maximum(np.searchsorted(v, pts, side='right') - 1, 0)] * (np.searchsorted(v, pts, side='right') > 0)
    F_emp = np.searchsorted(ss, pts, side='right') / len(ss)
    pts_lo = ss * (1 - 1e-9)
    F_exact_lo = np.where(np.searchsorted(v, pts_lo, side='left') > 0, cw[np.maximum(np.searchsorted(v, pts_lo, side='left') - 1, 0)], 0.0)
    F_emp_lo = np.searchsorted(ss, pts_lo, side='left') / len(ss)
    ks = float(max(np.max(np.abs(F_exact - F_emp)), np.max(np.abs(F_exact_lo - F_emp_lo))))
    # sampling distribution of the K-key sample mean, by resampling from the EXACT law
    r = np.random.default_rng(20261211 + eta)
    reps = 20000
    idx = np.searchsorted(cw, r.random((reps, K)))
    means = v[np.minimum(idx, len(v) - 1)].mean(axis=1)
    ratio = mean / means
    obs_ratio = mean / s.mean()
    out[f"eta{eta}_law"] = {"mean": mean, "median": q_(0.5), "q01": q_(0.01), "q99": q_(0.99), "q999": q_(0.999),
                           "P_dfr_gt_mean": float(w[v > mean].sum() / w.sum()),
                           "log10_mean_over_median": math.log10(mean / q_(0.5)) if q_(0.5) > 0 else None,
                           "sample_mean_K1000_observed": float(s.mean()), "observed_ratio_mean_over_samplemean": obs_ratio,
                           "ratio_median_over_resamples": float(np.median(ratio)),
                           "ratio_q05": float(np.quantile(ratio, 0.05)), "ratio_q95": float(np.quantile(ratio, 0.95)),
                           "P_ratio_ge_observed": float((ratio >= obs_ratio).mean()),
                           "KS_sample_vs_exact": ks, "KS_crit_5pct_approx": 1.358 / math.sqrt(len(s)), "support_points": int(len(v))}
    print(eta, out[f"eta{eta}_law"], flush=True)
json.dump(out, open('phase13_17/per_key/per_key_exact.json', 'w'), indent=2, default=str)
