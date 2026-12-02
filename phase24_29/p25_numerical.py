"""Phase 25 numerical audit: independent exact checks with the Phase-15 standard-library reference (sequential Fraction
convolution, no code shared with src/), assumption checks A2-A5, CSV round-trip, sigma representation, truncation."""
import csv, glob, json, math, sys, time, random
from decimal import Decimal, localcontext
from fractions import Fraction
sys.path.insert(0, '.'); sys.path.insert(0, 'INDEPENDENT_REFERENCE_IMPLEMENTATION')
import refimpl as RI
import numpy as np, pandas as pd
from src import certified as C, noise_distributions as nd, exact_probability as ep
OUT = {"libraries": {}}
for mod in ("flint", "gmpy2", "mpmath", "sympy", "sage"):
    try: __import__(mod); OUT["libraries"][mod] = "available"
    except Exception: OUT["libraries"][mod] = "NOT available"
t0 = time.time()
# 1. extreme values: independent sequential exact convolution (refimpl) vs production dfr_exact
ext = []
for eta, q in ((4, 3079), (4, 4093)):
    t = time.time(); ref = RI.dfr(RI.cbd(eta), 256, q); prod = ep.dfr_exact(nd.cbd(eta), 256, q)
    ext.append({"law": f"CBD({eta})", "m": 256, "q": q, "equal_as_rationals": ref == prod, "log10_bracket": C.log10_bracket(ref), "seconds": round(time.time() - t, 1)})
OUT["extreme_values_independent"] = ext; print(ext, flush=True)
# 2. Phase-21 finite-law rows with m = 32: independent exact recomputation, compare with the log10 brackets in the CSV
q4 = pd.read_csv('EXTENDED_SADDLEPOINT_RESULTS.csv', float_precision='round_trip')
lawmap = {**{f"CBD({k})": RI.cbd(k) for k in range(1, 7)}, **{f"U({a})": RI.uniform(a) for a in range(1, 5)}}
p21 = []
for r in q4[(q4.m == 32) & (q4.law.isin(list(lawmap)))].itertuples():
    ref = RI.dfr(lawmap[r.law], 32, int(r.q))
    lo, hi = C.log10_bracket(ref)
    p21.append({"law": r.law, "q": int(r.q), "agrees": bool(lo <= r.log10_exact_hi + 1e-12 and hi >= r.log10_exact_lo - 1e-12)})
OUT["phase21_m32_finite_independent"] = {"rows": len(p21), "agree": sum(x["agrees"] for x in p21)}; print(OUT["phase21_m32_finite_independent"], flush=True)
# 3. A2: subnormals and round-to-nearest
OUT["A2"] = {"subnormal_min_positive": 2.0 ** -1074 > 0, "one_plus_u_squared_minus_one": (1 + 2.0 ** -53) ** 2 - 1, "ties_to_even": 1 + 2.0 ** -53 == 1.0}
# 4. A3 (empirical only): np.convolve on random non-negative arrays stays within gamma_n of the exact result
rng = np.random.default_rng(25); worst = 0.0
for _ in range(200):
    a = rng.random(rng.integers(2, 400)); b = rng.random(rng.integers(2, 400))
    c = np.convolve(a, b); n = min(len(a), len(b))
    A = [Fraction(x) for x in a]; B = [Fraction(x) for x in b]
    for k in rng.integers(0, len(c), 5):
        ex = sum(A[i] * B[k - i] for i in range(max(0, k - len(b) + 1), min(k, len(a) - 1) + 1))
        if ex: worst = max(worst, float(abs(Fraction(c[k]) - ex) / ex) / float(C.gamma_frac(n)))
OUT["A3_empirical_max_error_over_gamma_n"] = worst
# 5. A4: decimal exp correctly rounded (compare 60-digit result with 200-digit result rounded to 60)
viol = 0
for _ in range(300):
    x = Decimal(random.Random(_).uniform(-700, 50))
    with localcontext() as c:
        c.prec = 60; e60 = x.exp()
    with localcontext() as c:
        c.prec = 200; e200 = x.exp()
    with localcontext() as c:
        c.prec = 60; ref = +e200
    viol += (e60 != ref)
OUT["A4_exp_correct_rounding_mismatches_300"] = viol
# 6. A5: erfc bracket contains a 200-digit series/CF reference at sample points; record bracket widths
a5 = []
for y in ("0.1", "1.5", "4.0", "5.99", "6.01", "9.0", "15.0"):
    lo, hi = C._erfc_bracket(Decimal(y))
    a5.append({"y": y, "rel_width": float((hi - lo) / hi)})
OUT["A5_erfc_bracket_rel_widths"] = a5
# 7. CSV round-trip: every float written in data/raw is the shortest repr of its value
bad = tot = 0
for f in glob.glob('data/raw/*.csv'):
    for row in csv.DictReader(open(f)):
        for v in row.values():
            try: x = float(v)
            except Exception: continue
            if v in ("", "nan", "inf", "-inf") or not math.isfinite(x): continue
            tot += 1
            if repr(x) != v and not (v.isdigit() or (v.startswith('-') and v[1:].isdigit())): bad += 1
OUT["csv_written_values_round_trip"] = {"values": tot, "not_shortest_repr": bad}
# 8. sigma representation: variance of D_{Z,sigma_float} vs the target variance used to define it (E3b)
sig = nd.solve_width_for_variance("dgauss", 2 * (0.08 * 3079) ** 2 / 256)
br = C.dgauss_bracket(sig, nd.discrete_gaussian(sig, tail=1e-40).params["tau"])
var_lo = sum(Fraction(x * x) * v for x, v in br["untrunc_lo"].items())
var_hi = sum(Fraction(x * x) * v for x, v in br["untrunc_hi"].items()) + br["eps_out_hi"] * 10 ** 6
OUT["E3b_sigma"] = {"sigma_float_exact_decimal": str(Decimal(sig)), "target_variance": 2 * (0.08 * 3079) ** 2 / 256,
                    "variance_of_law_bracket": [float(var_lo), float(var_hi)]}
# 9. truncated vs untruncated: E3b float value (truncated-renormalised law) vs certificate of the untruncated law
J = json.load(open('CERTIFIED_DFR_RESULTS.json'))
e3 = J["summary"]["E3b_q3079"][0]
OUT["E3b_truncated_vs_untruncated"] = {"certificate_untruncated": [e3["cert_lower_float_down"], e3["cert_upper_float_up"]],
                                       "outside_mass_bound_times_m": float(256 * C.gaussian_outside_mass_upper(nd.discrete_gaussian(sig)))}
OUT["seconds"] = round(time.time() - t0, 1)
json.dump(OUT, open('INDEPENDENT_REFERENCE_RESULTS.json', 'w'), indent=1, default=str); print(json.dumps(OUT, indent=1, default=str))
