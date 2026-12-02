"""Phase 21 Q4 (protocol PHASE21_EXPERIMENT_PROTOCOL.md): CC1/CC2/hybrid/SPMF/normal_cc on a new grid."""
import json, math, sys, time
from fractions import Fraction
sys.path.insert(0, '.')
import pandas as pd
from src import noise_distributions as nd, exact_probability as ep, certified as C, saddlepoint as SP
laws = [("CBD(%d)" % k, nd.cbd(k), k) for k in range(1, 7)] + [("U(%d)" % a, nd.uniform(a), a) for a in range(1, 5)] + \
       [("DG(%g)" % s, nd.discrete_gaussian(s), math.ceil(4 * s)) for s in (1.0, 2.0, 4.0)]
rows = []
for name, e, B in laws:
    for m in (32, 128, 512):
        for rho in (1.02, 1.1, 1.5, 3, 6):
            Mt = int(m * B / rho); q = 4 * Mt + 2
            if q < 4: continue
            t = time.time()
            if e.exact:
                ex = ep.dfr_exact(e, m, q)
                if ex == 0:
                    rows.append({"law": name, "m": m, "q": q, "rho": rho, "dfr_zero": True}); continue
                lo, hi = ex, ex
            else:
                iv = C.interval_dfr(e, m, q, prec="auto"); lo, hi = iv["lower"], iv["upper"]
                if hi == 0:
                    rows.append({"law": name, "m": m, "q": q, "rho": rho, "dfr_zero": True}); continue
            l10lo, _ = C.log10_bracket(lo) if lo > 0 else (float('-inf'), 0)
            _, l10hi = C.log10_bracket(hi)
            r = {"law": name, "m": m, "q": q, "rho": rho, "dfr_zero": False, "log10_exact_lo": l10lo, "log10_exact_hi": l10hi}
            for meth in ("normal_cc", "lr_hybrid", "lr_cc1", "lr_cc2", "spmf"):
                try:
                    r[meth] = SP.log_dfr_approx(meth, e, m, q) / math.log(10)
                except Exception as ex_:
                    r[meth] = float('nan'); r[meth + "_error"] = repr(ex_)[:80]
            r["seconds"] = round(time.time() - t, 2)
            rows.append(r); print(r, flush=True)
df = pd.DataFrame(rows); df.to_csv('EXTENDED_SADDLEPOINT_RESULTS.csv', index=False)
pos = df[~df.dfr_zero.astype(bool)].copy()
mid = (pos.log10_exact_lo + pos.log10_exact_hi) / 2
summ = {"configs": len(df), "positive": len(pos), "zero": int(df.dfr_zero.sum())}
for meth in ("normal_cc", "lr_hybrid", "lr_cc1", "lr_cc2", "spmf"):
    err = pos[meth] - mid; ae = err.abs()
    within = ((10 ** err - 1).abs() <= 0.1)
    summ[meth] = {"median_abs_log10": float(ae.median()), "max_abs_log10": float(ae.max()), "share_within_10pct": float(within.mean()),
                  "nan": int(pos[meth].isna().sum())}
for meth in ("lr_cc1", "lr_cc2"):
    summ[meth]["robust_by_protocol"] = bool(summ[meth]["share_within_10pct"] >= 0.95 and summ[meth]["max_abs_log10"] <= 0.1)
json.dump(summ, open('phase21/q4_summary.json', 'w'), indent=1); print(json.dumps(summ, indent=1))
