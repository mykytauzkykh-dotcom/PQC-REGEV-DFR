"""Phase 29.2 (exploratory): add the 6 newly certified DG rows to the grid statistics (denominator 180) next to the
pre-registered statistics (denominator 174, unchanged)."""
import json
import pandas as pd
d = pd.read_csv('EXTENDED_SADDLEPOINT_RESULTS_PHASE29_1.csv', float_precision='round_trip')
six = json.load(open('phase29_2/six_dg_attempt.json'))
d['certification_source'] = d.certified.map({True: 'phase19_21', False: 'none'})
for r in six:
    i = d[(d.law == r['law']) & (d.m == r['m']) & (d.q == r['q'])].index[0]
    d.loc[i, ['log10_exact_lo', 'log10_exact_hi', 'prec_bits']] = [r['log10_lo'], r['log10_hi'], r['prec_bits']]
    d.loc[i, 'certified'] = True; d.loc[i, 'certification_source'] = 'phase29_2_exploratory_window_1e-545'
d.to_csv('EXTENDED_SADDLEPOINT_RESULTS_PHASE29_2.csv', index=False)
d['mid'] = (d.log10_exact_lo + d.log10_exact_hi) / 2
out = {}
for name, use in (("preregistered_174", d[d.certification_source == 'phase19_21']), ("exploratory_180", d)):
    o = {}
    for m in ("normal_cc", "lr_hybrid", "lr_cc1", "lr_cc2", "spmf"):
        err = (use[m] - use.mid); rel = (10 ** err - 1).abs()
        o[m] = {"n": int(err.notna().sum()), "within_10pct": int((rel <= 0.1).sum()), "max_abs_log10": float(err.abs().max()),
                "median_abs_log10": float(err.abs().median())}
    out[name] = o
six_err = {f"{r['law']} q={r['q']}": {"cc1": r['lr_cc1'] - (r['log10_lo'] + r['log10_hi']) / 2, "cc2": r['lr_cc2'] - (r['log10_lo'] + r['log10_hi']) / 2} for r in six}
out["six_rows_log10_errors"] = six_err
json.dump(out, open('phase29_2/grid_180_summary.json', 'w'), indent=1); print(json.dumps(out, indent=1))
