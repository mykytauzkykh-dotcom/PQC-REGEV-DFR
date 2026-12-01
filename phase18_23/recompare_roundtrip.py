"""Re-do the comparison of CERTIFICATION_COMPARISON.csv with exact (round-trip) parsing of data/raw
(Phase-18 finding P18-N1: pandas' default CSV float parser is not round-trip and changed 7084 raw values by up to 1e-12)."""
import glob, json, re, sys
from fractions import Fraction
import pandas as pd
c = pd.read_csv('CERTIFICATION_COMPARISON.csv', float_precision='round_trip')
raw = {}
for f in glob.glob('data/raw/E*.csv'):
    raw[f.split('/')[-1]] = pd.read_csv(f, float_precision='round_trip', dtype={'dfr': str})
out = []
for i, r in c.iterrows():
    d = raw[r.file]
    cand = d[(d.label == r.label) & (d.m == r.m) & (d.q == r.q)]
    txt = cand.dfr.iloc[0]
    rep = Fraction(txt)                                       # exact decimal value written in the CSV
    lo, hi = Fraction(float(r.cert_lower_float_down)), Fraction(float(r.cert_upper_float_up))
    dev = max(Fraction(0), lo - rep, rep - hi)
    ulp = Fraction(abs(float(txt))) * Fraction(1, 2 ** 52)
    out.append({"inside": rep >= lo and rep <= hi, "dev": float(dev), "within_last_rounding": dev <= ulp,
                "within_reported_bound": dev <= Fraction(float(r.reported_err_bound)) + ulp})
o = pd.DataFrame(out)
c["reported_exact_text_inside_certificate"] = o.inside.values
c["deviation_exact_text"] = o.dev.values
c["within_last_float_rounding"] = o.within_last_rounding.values
c["within_reported_bound_exact_text"] = o.within_reported_bound.values
c.to_csv('CERTIFICATION_COMPARISON.csv', index=False)
g = c.groupby('reported_method').agg(rows=('label', 'size'), inside=('reported_exact_text_inside_certificate', 'sum'),
        last_rounding=('within_last_float_rounding', 'sum'), within_bound=('within_reported_bound_exact_text', 'sum'))
print(g)
J = json.load(open('CERTIFIED_DFR_RESULTS.json'))
J["summary"]["comparison_with_round_trip_parsing"] = g.reset_index().to_dict("records")
J["summary"]["note"] = "First comparison used pandas default parsing (not round-trip); superseded by comparison_with_round_trip_parsing."
json.dump(J, open('CERTIFIED_DFR_RESULTS.json', 'w'), indent=1, default=str)
