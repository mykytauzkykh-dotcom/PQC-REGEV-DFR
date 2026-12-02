"""Compare Phase-29.2 recertification (rigorous brackets) with the committed Phase-19/22 certificates; writes
RECERTIFICATION_COMPARISON.csv (one row per distinct configuration)."""
import json
from fractions import Fraction as F
import pandas as pd
old = json.load(open('CERTIFIED_DFR_RESULTS.json')); new = json.load(open('phase29_2/recert/CERTIFIED_DFR_RESULTS.json'))
key = lambda c: (c['label'], c['m'], c['q'])
oc = {key(c): c for c in old['configurations']}
rows = []
for c in new['configurations']:
    o = oc[key(c)]
    kind = c['label'].split('(')[0]
    lo_o, hi_o, lo_n, hi_n = (F(x) for x in (o['cert_lower_float_down'], o['cert_upper_float_up'], c['cert_lower_float_down'], c['cert_upper_float_up']))
    rows.append({"label": c['label'], "m": c['m'], "q": c['q'], "kind": kind, "status": c['status'],
                 "depends_on_A5_before": kind == 'RG', "depends_on_A4_exp_before": kind in ('DG', 'RG'),
                 "old_lower": o['cert_lower_float_down'], "old_upper": o['cert_upper_float_up'],
                 "new_lower": c['cert_lower_float_down'], "new_upper": c['cert_upper_float_up'],
                 "identical": (lo_o == lo_n and hi_o == hi_n), "intervals_intersect": max(lo_o, lo_n) <= min(hi_o, hi_n),
                 "new_inside_old": lo_o <= lo_n and hi_n <= hi_o,
                 "old_log10_width": o['log10_upper_hi'] - o['log10_lower_lo'] if o['status'] != 'exact_rational' else 0.0,
                 "new_log10_width": c['log10_upper_hi'] - c['log10_lower_lo'] if c['status'] != 'exact_rational' else 0.0,
                 "float_route_brackets_cert_new": c['float_route_brackets_cert']})
df = pd.DataFrame(rows); df.to_csv('RECERTIFICATION_COMPARISON.csv', index=False)
s = {"configurations": len(df), "exact_rational": int((df.status == 'exact_rational').sum()),
     "interval": int((df.status != 'exact_rational').sum()),
     "depended_on_A5": int(df.depends_on_A5_before.sum()), "depended_on_A4_transcendental": int(df.depends_on_A4_exp_before.sum()),
     "identical_float_bounds": int(df.identical.sum()), "intersecting": int(df.intervals_intersect.sum()),
     "not_identical": df[~df.identical][['label', 'm', 'q', 'old_lower', 'new_lower', 'old_upper', 'new_upper']].to_dict('records'),
     "float_route_brackets_all": bool(df.float_route_brackets_cert_new.all())}
oc2 = pd.read_csv('CERTIFICATION_COMPARISON.csv'); nc2 = pd.read_csv('phase29_2/recert/CERTIFICATION_COMPARISON.csv')
s["rows_318_reported_inside_certificate_old_new"] = [int(oc2.reported_inside_certificate.sum()), int(nc2.reported_inside_certificate.sum())]
json.dump(s, open('phase29_2/recert_compare_summary.json', 'w'), indent=1, default=str); print(json.dumps(s, indent=1, default=str)[:3000])
