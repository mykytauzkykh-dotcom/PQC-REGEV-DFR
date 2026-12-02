"""Amendment A4: recompute the approximation columns of Gaussian rows that failed to evaluate."""
import math, sys
sys.path.insert(0, '.')
import pandas as pd
from src import noise_distributions as nd, saddlepoint as SP
g = pd.read_csv('phase21/q4_gauss.csv')
g.to_csv('phase21/q4_gauss_before_A4.csv', index=False)
for i, r in g.iterrows():
    if not isinstance(r.get('lr_cc1_error'), str): continue
    e = nd.discrete_gaussian(float(r.law[3:-1]), tail=1e-300)
    for meth in ("lr_hybrid", "lr_cc1", "lr_cc2", "spmf"):
        try:
            g.at[i, meth] = SP.log_dfr_approx(meth, e, int(r.m), int(r.q)) / math.log(10); g.at[i, meth + "_error"] = "fixed in A4"
        except Exception as ex_:
            g.at[i, meth + "_error"] = "A4 retry failed: " + repr(ex_)[:60]
    print(r.law, r.m, r.q, g.loc[i, ["log10_exact_lo", "lr_cc1", "lr_cc2"]].tolist(), flush=True)
g.to_csv('phase21/q4_gauss.csv', index=False)
