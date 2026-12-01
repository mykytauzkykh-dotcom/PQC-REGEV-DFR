"""Certified interval for the E3b q=3079 configuration (P13-08). Does not modify raw data."""
import json, time, math, sys
sys.path.insert(0, '.')
from src import noise_distributions as nd, certified as C
q, m, c = 3079, 256, 0.08
sig = nd.solve_width_for_variance("dgauss", 2 * (c * q) ** 2 / m)
t = time.time()
e = nd.discrete_gaussian(sig, tail=1e-40)
fl = C.float_dfr_certified(e, m, q)
t1 = time.time() - t
t = time.time()
iv = C.interval_dfr(e, m, q, prec=128, gaussian_tail=1e-40)
t2 = time.time() - t
out = {"q": q, "m": m, "sigma": sig, "float_certified": {k: (float(v) if isinstance(v, (int, float)) else v) for k, v in fl.items()},
       "float_seconds": t1,
       "interval": {"lower": float(iv["lower"]), "upper": float(iv["upper"]), "rel_width": iv["rel_width"],
                    "lower_exact_str": str(iv["lower"].limit_denominator(10**30)), "method": iv["method"]},
       "interval_seconds": t2,
       "main_mc": {"N": 217376, "k": 473, "p_hat": 473/217376}}
json.dump(out, open("phase13_17/certified/e3b_certified.json", "w"), indent=2)
print(json.dumps(out, indent=2))
