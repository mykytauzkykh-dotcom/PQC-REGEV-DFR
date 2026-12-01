"""P18-02 / P18-03 reproduction: (a) Phase-13 decimal bracket used repr(sigma) instead of the exact float sigma,
with a heuristic margin of 1e-52; (b) float(Fraction) conversions of certified bounds round to nearest."""
import json, sys, math
from decimal import Decimal, localcontext
from fractions import Fraction
sys.path.insert(0, '.')
from src import noise_distributions as nd, certified as C
out = {}
sig = nd.solve_width_for_variance("dgauss", 2 * (0.08 * 3079) ** 2 / 256)
out["sigma_float"] = sig
out["Decimal(repr(sigma))"] = str(Decimal(repr(sig)))
out["Decimal(sigma) exact"] = str(Decimal(sig))
out["relative_difference"] = float(abs(Decimal(repr(sig)) - Decimal(sig)) / Decimal(sig))
e = nd.discrete_gaussian(sig, tail=1e-40); tau = e.params["tau"]
# Phase-13 bracket (re-implemented verbatim in spirit): rho with repr(sigma), margin 1e-52, 60 digits
with localcontext() as ctx:
    ctx.prec = 60
    w = Decimal(repr(sig)); margin = Decimal(10) ** -52
    rho = {x: (-(Decimal(x) ** 2) / (2 * w * w)).exp() for x in range(-tau, tau + 1)}
    z = sum(rho.values()); t = Decimal(tau + 1)
    outm = 2 * (-(t * t) / (2 * w * w)).exp() / (1 - (-(t) / (w * w)).exp())
    old_lo = {x: Fraction(rho[x] / (z + outm) * (1 - margin)) for x in rho}
    old_hi = {x: Fraction(rho[x] / z * (1 + margin)) for x in rho}
br = C.dgauss_bracket(sig, tau)
viol = [x for x in range(-tau, tau + 1) if old_hi[x] < br["untrunc_lo"][x] or old_lo[x] > br["untrunc_hi"][x]]
out["tau"] = tau
out["entries_where_old_bracket_excludes_rigorous_bracket"] = len(viol)
out["example_entry"] = viol[-1] if viol else None
if viol:
    x = viol[-1]
    out["example"] = {"old_lo": float(old_lo[x]), "old_hi": float(old_hi[x]), "new_lo": float(br["untrunc_lo"][x]), "new_hi": float(br["untrunc_hi"][x])}
out["new_bracket_max_rel_width"] = float(max((br["untrunc_hi"][x] - br["untrunc_lo"][x]) / br["untrunc_hi"][x] for x in br["untrunc_hi"]))
# P18-03: nearest-rounding of a certified lower bound
lo = Fraction(1784130865467210272103375205, 969567010260452777636494911044)
f = float(lo)
out["P18_03_example_lower"] = {"fraction": str(lo), "float_nearest": f, "float_nearest_exceeds_fraction": bool(Fraction(f) > lo),
                               "frac_down": C.frac_down(lo), "frac_down_ok": bool(Fraction(C.frac_down(lo)) <= lo)}
import random
rnd = random.Random(18); bad = 0
for _ in range(100000):
    x = Fraction(rnd.getrandbits(80) + 1, rnd.getrandbits(80) + 1)
    if Fraction(float(x)) > x: bad += 1
out["P18_03_random_rationals_float_rounds_up_share"] = bad / 100000
json.dump(out, open("phase18_23/p18_02_03_check.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
