"""Phase 29.2: rigorous log10 enclosures of the two extreme exact DFR values (no decimal ln, no float)."""
import json, sys, time
sys.path.insert(0, '.')
from fractions import Fraction
from src import noise_distributions as nd, exact_probability as ep, certified as C, rigorous_interval as RI
out = []
for q in (3079, 4093):
    t = time.time(); x = ep.dfr_exact(nd.cbd(4), 256, q)
    iv = RI.log10_interval(x, 200)
    old = C.log10_bracket(x)
    out.append({"law": "CBD(4)", "m": 256, "q": q, "rigorous_log10_lo": float(RI.rd(iv.lo, 60)), "rigorous_log10_hi": float(RI.ru(iv.hi, 60)),
                "rigorous_width": float(iv.hi - iv.lo), "phase19_log10_bracket": list(old),
                "phase19_bracket_contains_rigorous": bool(Fraction(old[0]) <= iv.lo and iv.hi <= Fraction(old[1])),
                "seconds": round(time.time() - t, 1)})
    print(out[-1], flush=True)
json.dump(out, open('phase29_2/extremes_check.json', 'w'), indent=1)
