"""Phase 19: re-certification with the Phase-18 rigorous code. Writes CERTIFIED_DFR_RESULTS.json and
CERTIFICATION_COMPARISON.csv in the repository root. Original data are read-only."""
import glob, json, math, os, re, sys, time
from fractions import Fraction
sys.path.insert(0, '.')
import pandas as pd
from src import noise_distributions as nd, certified as C, exact_probability as ep
t0 = time.time()
OUT = os.environ.get('MCPQC_OUTPUT_DIR', '.')   # Phase 29.1: reproduction writes elsewhere
os.makedirs(OUT, exist_ok=True)
files = [f for f in sorted(glob.glob('data/raw/E*.csv')) if re.search(r'/E[1-5][ab]?_', f) and 'per_key' not in f]
d = pd.concat([pd.read_csv(f).assign(file=f.split('/')[-1]) for f in files], ignore_index=True)
def make(r):
    if r.dist == 'cbd': return nd.cbd(int(re.findall(r'\d+', r.label)[0]))
    if r.dist == 'uniform': return nd.uniform(int(re.findall(r'\d+', r.label)[0]))
    kind = 'dgauss' if r.dist == 'dgauss' else 'rgauss'
    f = nd.discrete_gaussian if kind == 'dgauss' else nd.rounded_gaussian
    cands = [float(re.findall(r'[\d.]+', r.label)[0]), nd.solve_width_for_variance(kind, r.var_e)]
    return f(min(cands, key=lambda w: abs(f(w).variance() - r.var_e)))
cache, rows = {}, []
for _, r in d.iterrows():
    key = (r.label, round(r.var_e, 12), int(r.m), int(r.q))
    if key not in cache:
        e = make(r); m, q = int(r.m), int(r.q); t = time.time()
        if r.dfr_method == 'exact_rational':
            ex = ep.dfr_exact(e, m, q)
            lo = hi = ex
            kind = "exact_rational"
        else:
            iv = C.interval_dfr(e, m, q, prec=160)
            lo, hi = iv["lower"], iv["upper"]; kind = "interval_certificate"
        fl = C.float_dfr_certified(e, m, q)
        l10 = C.log10_bracket(lo) if lo > 0 else (float('-inf'), float('-inf'))
        l10h = C.log10_bracket(hi) if hi > 0 else (float('-inf'), float('-inf'))
        cache[key] = {"label": r.label, "m": m, "q": q, "status": kind,
                      "cert_lower_float_down": C.frac_down(lo), "cert_upper_float_up": C.frac_up(hi),
                      "log10_lower_lo": l10[0], "log10_upper_hi": l10h[1],
                      "lower_exact": str(lo) if len(str(lo)) < 400 else f"{lo.numerator.bit_length()}-bit/{lo.denominator.bit_length()}-bit rational",
                      "float_route_lower": fl["lower"], "float_route_upper": fl["upper"],
                      "float_route_brackets_cert": bool(Fraction(fl["lower"]) <= lo and hi <= Fraction(fl["upper"])),
                      "seconds": round(time.time() - t, 2)}
        print(len(cache), key, cache[key]["status"], cache[key]["log10_lower_lo"], flush=True)
    c = cache[key]
    rep = float(r.dfr)
    inside = Fraction(rep) >= Fraction(c["cert_lower_float_down"]) and Fraction(rep) <= Fraction(c["cert_upper_float_up"])
    # a reported float of an exact value may legitimately differ by the final rounding; check |rep - exact| <= reported bound
    lo_x = Fraction(c["cert_lower_float_down"]); hi_x = Fraction(c["cert_upper_float_up"])
    dev = max(Fraction(0), lo_x - Fraction(rep), Fraction(rep) - hi_x)
    rows.append(dict(c, file=r.file, experiment=r.experiment, reported=rep, reported_method=r.dfr_method,
                     reported_err_bound=r.abs_err_bound, reported_inside_certificate=bool(inside),
                     deviation_outside=float(dev), deviation_within_reported_bound=bool(dev <= Fraction(float(r.abs_err_bound)) + Fraction(abs(rep)) * Fraction(1, 2**52)),
                     reported_zero_but_positive=bool(rep == 0.0 and lo > 0)))
df = pd.DataFrame(rows)
df.to_csv(os.path.join(OUT, 'CERTIFICATION_COMPARISON.csv'), index=False)
u = pd.DataFrame(list(cache.values()))
summary = {"generated_seconds": round(time.time() - t0, 1), "rows": len(df), "distinct_configurations": len(u),
           "exact_rational_rows": int((df.reported_method == 'exact_rational').sum()),
           "float_rows": int((df.reported_method != 'exact_rational').sum()),
           "rows_reported_inside_certificate": int(df.reported_inside_certificate.sum()),
           "rows_outside_but_within_reported_bound_or_last_rounding": int(((~df.reported_inside_certificate) & df.deviation_within_reported_bound).sum()),
           "rows_reported_zero_but_positive": df[df.reported_zero_but_positive][["file", "label", "m", "q", "log10_lower_lo", "log10_upper_hi"]].to_dict("records"),
           "float_route_brackets_certificate_all": bool(u.float_route_brackets_cert.all()),
           "max_log10_width": float((u.log10_upper_hi - u.log10_lower_lo).replace([float('inf')], 0).max())}
json.dump({"summary": summary, "configurations": list(cache.values())}, open(os.path.join(OUT, 'CERTIFIED_DFR_RESULTS.json'), 'w'), indent=1, default=str)
print(json.dumps(summary, indent=1, default=str))
