"""Phase 19: rigorous Hoeffding and Chernoff DFR upper bounds for the E5 configurations with exact (rational) laws,
compared with the exact DFR (log10 brackets) and with the float-evaluated bounds of Phase 13."""
import json, math, os, re, sys
from decimal import Decimal, localcontext
from fractions import Fraction
sys.path.insert(0, '.')
import numpy as np, pandas as pd
from scipy.optimize import minimize_scalar
from src import certified as C, noise_distributions as nd, exact_probability as ep, lwe
from src.analytical_bounds import CGF
v = pd.read_csv('phase13_17/saddlepoint/variants.csv', float_precision='round_trip')
d = pd.read_csv('data/raw/E5_exact_vs_approx.csv', float_precision='round_trip')
P = 80
OUT = os.environ.get('MCPQC_OUTPUT_DIR', 'phase18_23')   # Phase 29.1: reproduction writes elsewhere
os.makedirs(OUT, exist_ok=True)
def dec_exp_up(x: Fraction):
    with localcontext() as ctx:
        ctx.prec = P
        e = (Decimal(x.numerator) / Decimal(x.denominator)).exp()
    return C._widen(e, P)[1]
def log_sum_up(logs):          # rigorous upper bound of ln(1/2 * sum exp(l_i)), l_i Fractions (upper bounds)
    with localcontext() as ctx:
        ctx.prec = P
        s = sum(dec_exp_up(l) for l in logs) / 2
        s = s * (1 + Decimal(10) ** (2 - P))
        ln = s.ln()
    return Fraction(ln + abs(ln) * Decimal(10) ** (2 - P))
rows = []
for i, r in d.iterrows():
    if r.dist not in ('cbd', 'uniform'):
        continue
    k = int(re.findall(r'\d+', r.label)[0]); e = nd.cbd(k) if r.dist == 'cbd' else nd.uniform(k)
    m, q = int(r.m), int(r.q)
    ex = ep.dfr_exact(e, m, q)
    if ex == 0:
        continue
    a0, b0 = lwe.correct_region_bounds(q); h, c = q // 2, q - q // 2
    pts = [b0 + 1, a0 + 1, c // 2 + 1, h // 2 + 1]
    X = nd.per_term(e); cgf = CGF(X); B = X.bound
    ch = []
    for a in pts:
        if a > m * B:
            ch.append(Fraction(-10 ** 6)); continue           # P(S >= a) = 0; any very negative log is valid
        th = minimize_scalar(lambda t: m * cgf.K(t) - t * a, bounds=(0.0, 400.0 / max(B, 1)), method='bounded',
                             options={'xatol': 1e-13}).x
        ch.append(C.log_chernoff_certified(e, m, a, max(th, 0.0)))
    ho = [Fraction(-(a * a), 2 * m * B * B) for a in pts]     # Hoeffding: exact rational exponent
    ln_ch, ln_ho = log_sum_up(ch), log_sum_up(ho)
    ln_ch = min(ln_ch, Fraction(0)); ln_ho = min(ln_ho, Fraction(0))
    lo10, hi10 = C.log10_bracket(ex)
    ln10 = Fraction(Decimal(10).ln())
    rows.append({"label": r.label, "m": m, "q": q, "log10_exact_lo": lo10, "log10_exact_hi": hi10,
                 "log10_chernoff_certified": float(ln_ch / ln10), "log10_hoeffding_certified": float(ln_ho / ln10),
                 "chernoff_valid": bool(float(ln_ch / ln10) >= hi10 - 1e-9), "hoeffding_valid": bool(float(ln_ho / ln10) >= hi10 - 1e-9)})
    print(rows[-1], flush=True)
df = pd.DataFrame(rows)
mv = v.drop_duplicates(['label', 'm', 'q']).set_index(['label', 'm', 'q'])
df['log10_chernoff_float_phase13'] = [mv.loc[(r.label, r.m, r.q)].chernoff for r in df.itertuples()]
df['log10_hoeffding_float_phase13'] = [mv.loc[(r.label, r.m, r.q)].hoeffding for r in df.itertuples()]
df.to_csv(os.path.join(OUT, 'certified_bounds.csv'), index=False)
s = {"configs": len(df), "chernoff_all_valid": bool(df.chernoff_valid.all()), "hoeffding_all_valid": bool(df.hoeffding_valid.all()),
     "max_abs_diff_chernoff_vs_float": float((df.log10_chernoff_certified - df.log10_chernoff_float_phase13).abs().max()),
     "max_abs_diff_hoeffding_vs_float": float((df.log10_hoeffding_certified - df.log10_hoeffding_float_phase13).abs().max()),
     "max_chernoff_looseness_log10": float((df.log10_chernoff_certified - df.log10_exact_hi).max()),
     "max_hoeffding_looseness_log10": float((df.log10_hoeffding_certified - df.log10_exact_hi).max())}
json.dump(s, open(os.path.join(OUT, 'certified_bounds_summary.json'), 'w'), indent=1); print(s)
