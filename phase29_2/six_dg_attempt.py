"""Phase 29.2 EXPLORATORY (not pre-registered): try to certify the 6 DG rows (m = 128) of the Phase-21 grid that were not
certified because the window outside-mass term m*eps_out (~1e-345) exceeded the DFR (~1e-408 ... 1e-467).
Same mathematical object (untruncated D_{Z,sigma}); only the computational window is enlarged to outside mass < 1e-540."""
import json, math, sys, time
from fractions import Fraction
sys.path.insert(0, '.')
import numpy as np
from src import certified as C
from src.noise_distributions import Distribution
import pandas as pd
rows = []
d = pd.read_csv('EXTENDED_SADDLEPOINT_RESULTS_PHASE29_1.csv')
for r in d[~d.certified.astype(bool)].itertuples():
    s = float(r.law[3:-1]); tau = int(math.ceil(s * math.sqrt(2 * math.log(10) * 545))) + 1
    xs = np.arange(-tau, tau + 1, dtype=float); rho = np.exp(-xs * xs / (2 * s * s)); z = rho.sum()
    e = Distribution("dgauss", -tau, probs=tuple(rho / z), exact=False, params={"sigma": s, "tau": tau})
    t = time.time(); p = 640; res = None
    while True:
        try:
            iv = C.interval_dfr(e, int(r.m), int(r.q), prec=p)
        except Exception as ex:
            res = {"error": repr(ex)[:120]}; break
        lo, hi = iv["lower"], iv["upper"]
        if (lo > 0 and hi - lo <= hi * Fraction(1, 10 ** 12)) or p >= 2560 or time.time() - t > 1500: break
        p *= 2
    if res is None:
        cert = bool(lo > 0 and hi - lo <= hi * Fraction(1, 10 ** 6))
        res = {"prec_bits": p, "certified_by_phase21_rule": cert, "eps_out_hi": float(C.gaussian_outside_mass_upper(e)),
               "log10_lo": C.log10_bracket(lo)[0] if lo > 0 else None, "log10_hi": C.log10_bracket(hi)[1],
               "lr_cc1": r.lr_cc1, "lr_cc2": r.lr_cc2}
    res.update({"law": r.law, "m": int(r.m), "q": int(r.q), "rho": r.rho, "tau": tau, "seconds": round(time.time() - t, 1)})
    rows.append(res); print(res, flush=True)
    json.dump(rows, open('phase29_2/six_dg_attempt.json', 'w'), indent=1, default=str)
