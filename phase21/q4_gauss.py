"""Phase 21 Q4, Gaussian part under Amendment A1."""
import json, math, sys, time
from fractions import Fraction
sys.path.insert(0, '.')
import pandas as pd
from src import noise_distributions as nd, certified as C, saddlepoint as SP
import os
rows = pd.read_csv('phase21/q4_gauss_run1.csv').to_dict('records')
done = {(r['law'], r['m'], r['rho']) for r in rows}
for s in (1.0, 2.0, 4.0):
    e = nd.discrete_gaussian(s, tail=1e-300); B = math.ceil(4 * s); name = "DG(%g)" % s
    for m in (32, 128):
        for rho in (1.02, 1.1, 1.5, 3, 6):
            if (name, m, rho) in done: continue
            Mt = int(m * B / rho); q = 4 * Mt + 2; t = time.time()
            p = 160
            while True:
                iv = C.interval_dfr(e, m, q, prec=p)
                lo, hi = iv["lower"], iv["upper"]
                if (lo > 0 and hi - lo <= hi * Fraction(1, 10 ** 12)) or p >= 2560: break
                p *= 2
            certified = bool(lo > 0 and (hi - lo) <= hi * Fraction(1, 10 ** 6))
            r = {"law": name, "m": m, "q": q, "rho": rho, "dfr_zero": False, "prec_bits": p, "certified": certified,
                 "log10_exact_lo": C.log10_bracket(lo)[0] if lo > 0 else float('-inf'), "log10_exact_hi": C.log10_bracket(hi)[1]}
            for meth in ("normal_cc", "lr_hybrid", "lr_cc1", "lr_cc2", "spmf"):
                try: r[meth] = SP.log_dfr_approx(meth, e, m, q) / math.log(10)
                except Exception as ex_: r[meth] = float('nan'); r[meth + "_error"] = repr(ex_)[:80]
            r["seconds"] = round(time.time() - t, 1); rows.append(r); print(r, flush=True)
            pd.DataFrame(rows).to_csv('phase21/q4_gauss.csv', index=False)
print("done")
