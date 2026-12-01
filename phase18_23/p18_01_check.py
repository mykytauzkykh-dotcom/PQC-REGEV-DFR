"""P18-01: does the float64 evaluation of the error recurrence under-estimate the exact recurrence on real paths?"""
import json, sys
from fractions import Fraction
sys.path.insert(0, '.')
import numpy as np
from src import noise_distributions as nd, certified as C
U = 2.0 ** -53
out = {"demo": {"(1+u)*(1+u)-1 in float64": (1 + U) * (1 + U) - 1, "exact": str(Fraction(2 * 2**53 + 1, 2**106))}}
def float_rec(lengths_m, eps0):
    """Phase-13 float recurrence replayed on the same binary-exponentiation schedule; returns float eps."""
    pass
rows = []
cases = [(nd.cbd(1), m) for m in (64, 256, 1024)] + [(nd.cbd(2), m) for m in (256, 573, 2264)] + [(nd.cbd(4), 256), (nd.uniform(3), 128), (nd.discrete_gaussian(1.5), 128), (nd.discrete_gaussian(21.7718177927338), 256)]
for e, m in cases:
    pe = C.U_FRAC if e.exact else C.measured_pmf_eps(e)
    # exact rational recurrence
    A = C.per_term_array(e, pe)
    S = C.float_power_certified(A, m)
    # float replay
    def fconv(a, b):
        n = min(len(a[0]), len(b[0])); nu = n * U; g = nu / (1 - nu)
        return (np.convolve(a[0], b[0]), (1 + a[1]) * (1 + b[1]) * (1 + g) - 1)
    base = (A.values, float(A.eps)); res = None; k = m
    while k:
        if k & 1: res = base if res is None else fconv(res, base)
        k >>= 1
        if k: base = fconv(base, base)
    ratio = Fraction(res[1]) / S.eps
    rows.append({"law": e.name, "params": str(e.params.get("eta", e.params.get("sigma", e.params.get("a")))), "m": m,
                 "eps_exact_recurrence": float(S.eps), "eps_float_replay": res[1], "float_over_exact": float(ratio),
                 "float_underestimates": bool(ratio < 1)})
    print(rows[-1], flush=True)
out["rows"] = rows
out["max_shortfall"] = float(1 - min(Fraction(r["float_over_exact"]) for r in rows))
json.dump(out, open("phase18_23/p18_01_check.json", "w"), indent=1)
print(out["demo"], out["max_shortfall"])
