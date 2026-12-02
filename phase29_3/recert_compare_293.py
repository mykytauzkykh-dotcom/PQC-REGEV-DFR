"""Phase 29.3: compare recertification (phase29_3/recert) with Phase 29.2 (phase29_2/recert) and with the committed Phase-19/22
values; one row per configuration -> RECERTIFICATION_COMPARISON_PHASE29.3.csv. Also per-key (56) and extremes."""
import json
from fractions import Fraction as F
import pandas as pd

old = json.load(open('phase29_2/recert/CERTIFIED_DFR_RESULTS.json')); new = json.load(open('phase29_3/recert/CERTIFIED_DFR_RESULTS.json'))
k = lambda c: (c['label'], c['m'], c['q'])
oc = {k(c): c for c in old['configurations']}
rows = []
for c in new['configurations']:
    o = oc[k(c)]
    lo_o, hi_o, lo_n, hi_n = (F(x) for x in (o['cert_lower_float_down'], o['cert_upper_float_up'], c['cert_lower_float_down'], c['cert_upper_float_up']))
    same = (lo_o, hi_o) == (lo_n, hi_n)
    w_o = o['log10_upper_hi'] - o['log10_lower_lo']; w_n = c['log10_upper_hi'] - c['log10_lower_lo']
    rows.append({"id": f"{c['label']}|m={c['m']}|q={c['q']}", "label": c['label'], "m": c['m'], "q": c['q'], "status": c['status'],
                 "old_lower_29_2": o['cert_lower_float_down'], "old_upper_29_2": o['cert_upper_float_up'],
                 "new_lower_29_3": c['cert_lower_float_down'], "new_upper_29_3": c['cert_upper_float_up'],
                 "exact_value": c["lower_exact"] if c["status"] == "exact_rational" else None,
                 "intervals_intersect": max(lo_o, lo_n) <= min(hi_o, hi_n), "log10_width_old": w_o, "log10_width_new": w_n,
                 "width_change": w_n - w_o, "identical": same,
                 "reason": "no change (sqrt_interval and atanh changes do not affect these arguments: sqrt only of pi and 2)" if same else "UNEXPLAINED",
                 "final_status": "confirmed" if same else "check"})
df = pd.DataFrame(rows); df.to_csv('RECERTIFICATION_COMPARISON_PHASE29.3.csv', index=False)
a = pd.read_csv('phase29_2/perkey_rerun.csv'); b = pd.read_csv('phase29_3/perkey_rerun.csv'); cols = [x for x in a.columns if x != 'seconds']
e_old = json.load(open('phase29_2/extremes_check.json')); e_new = json.load(open('phase29_3/extremes_rerun.json'))
s = {"configurations": len(df), "exact_rational": int((df.status == 'exact_rational').sum()), "interval": int((df.status != 'exact_rational').sum()),
     "identical": int(df.identical.sum()), "intersecting": int(df.intervals_intersect.sum()),
     "identical_to_committed_phase19_22": None,
     "perkey_56_identical_except_runtime": bool(a[cols].equals(b[cols])),
     "extremes_identical": [ (x['rigorous_log10_lo'], x['rigorous_log10_hi']) == (y['rigorous_log10_lo'], y['rigorous_log10_hi']) for x, y in zip(e_old, e_new)]}
com = json.load(open('CERTIFIED_DFR_RESULTS.json')); cc = {k(c): c for c in com['configurations']}
s["identical_to_committed_phase19_22"] = int(sum((c['cert_lower_float_down'], c['cert_upper_float_up']) == (cc[k(c)]['cert_lower_float_down'], cc[k(c)]['cert_upper_float_up']) for c in new['configurations']))
json.dump(s, open('phase29_3/recert_compare_summary.json', 'w'), indent=1); print(json.dumps(s, indent=1))
