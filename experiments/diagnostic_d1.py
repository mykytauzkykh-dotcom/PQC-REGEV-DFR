"""Diagnostic D1 (post hoc, documented): E3b at q=3079 failed the Holm-corrected MC-vs-exact test.
(i) re-check the numerical DFR by the direct (non-FFT) float path with a smaller but rigorously bounded
truncation, (ii) independent MC with a NEW seed stream and 10x more trials.  Raw E3b data are not modified."""
import math, time
import numpy as np
from src import exact_probability as ep, noise_distributions as nd, monte_carlo as mc, statistics as st
from experiments.common import write_raw, rng_for

q, m, c = 3079, 256, 0.08
var_e = 2 * (c * q) ** 2 / m
sig = nd.solve_width_for_variance("dgauss", var_e)
rows = []
e_wide = nd.discrete_gaussian(sig)
fft_val, fft_err = ep.dfr_float_fft(e_wide, m, q)
e_tr = nd.discrete_gaussian(sig, tail=1e-20)
t = time.time(); dval, derr = ep.dfr_float(e_tr, m, q); dt = time.time() - t
rows.append({"check": "direct_float_path_tail1e-20", "value": dval, "err_bound": derr, "fft_value": fft_val,
             "rel_diff": abs(dval - fft_val) / fft_val, "N": "", "fail": "", "wilson_lo": "", "wilson_hi": "", "seconds": dt})
for rep in range(3):
    N = 2_000_000
    k = mc.mc_key_averaged(e_wide, m, q, N, rng_for("E3", 3079, 50 + rep))
    lo, hi = st.wilson(k, N)
    rows.append({"check": f"mc_new_stream_{rep}", "value": k / N, "err_bound": "", "fft_value": fft_val,
                 "rel_diff": abs(k / N - fft_val) / fft_val, "N": N, "fail": k, "wilson_lo": lo, "wilson_hi": hi, "seconds": ""})
    print(rows[-1], flush=True)
print(rows[0])
write_raw("D1_E3b_q3079_diagnostic", rows, {"experiment": "D1", "post_hoc": True,
          "reason": "E3b q=3079 main MC rejected by Holm-corrected binomial test (p=3.8e-4)"})
