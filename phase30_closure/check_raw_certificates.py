"""Standalone re-check of CERTIFICATE_COMPARISON_RAW.csv using only fractions (no Arb, no gmpy2, no binary64 rounding).
For every row: archived endpoints = exact value of the stored binary64 hex strings; for exact rows check
stored_lower <= numerator/denominator <= stored_upper; for interval rows rebuild the Arb endpoints from mantissa/exponent,
check they equal the stored exact fractions and that stored_lower <= arb_lower <= arb_upper <= stored_upper.
Also reads the archived Phase 29.2 file directly and checks that the hex strings reproduce its stored floats exactly."""
import csv, json, os, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
arch = {(r['label'], r['m'], r['q']): r for r in json.load(open(os.path.join(ROOT, 'phase29_2', 'recert', 'CERTIFIED_DFR_RESULTS.json')))['configurations']}
rows = list(csv.DictReader(open(os.path.join(HERE, 'CERTIFICATE_COMPARISON_RAW.csv'))))
res = dict(rows=len(rows), exact_ok=0, interval_ok=0, hex_matches_archive=0, failures=[])
for r in rows:
    a = arch[(r['label'], int(r['m']), int(r['q']))]
    lo, hi = F(float.fromhex(r['stored_lower_hex'])), F(float.fromhex(r['stored_upper_hex']))
    if lo == F(a['cert_lower_float_down']) and hi == F(a['cert_upper_float_up']) and lo == F(r['stored_lower_exact']) and hi == F(r['stored_upper_exact']):
        res['hex_matches_archive'] += 1
    else:
        res['failures'].append(('hex', r['label'], r['m'], r['q']))
    if r['archived_status'] == 'exact_rational':
        x = F(int(r['exact_numerator']), int(r['exact_denominator']))
        if lo <= x <= hi: res['exact_ok'] += 1
        else: res['failures'].append(('exact', r['label'], r['m'], r['q']))
    else:
        L = F(int(r['arb_lower_man_hex'], 16)) * F(2) ** int(r['arb_lower_exp'])
        H = F(int(r['arb_upper_man_hex'], 16)) * F(2) ** int(r['arb_upper_exp'])
        if L == F(r['arb_lower_exact']) and H == F(r['arb_upper_exact']) and lo <= L <= H <= hi: res['interval_ok'] += 1
        else: res['failures'].append(('interval', r['label'], r['m'], r['q']))
print(json.dumps(res, indent=1))
sys.exit(0 if not res['failures'] and res['rows'] == 180 else 1)
