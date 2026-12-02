"""Phase 29.2: differential comparison of the Phase-18 and rigorous erfc brackets (prec = 80 and 120) against the independent
high-precision reference, on the audit arguments and on a grid of 400 arguments in (0, 40] including 170-digit fractions."""
import json, random, sys, time
from decimal import Decimal
from fractions import Fraction as F
sys.path[:0] = ['.', 'phase29_2']
from src import certified as C
import ref_hp
FRAC = "1234567890" * 17
rng = random.Random(2922)
args = [Decimal(f"{ip}.{FRAC}") for ip in (20, 50, 100, 200, 500)]
args += [Decimal(rng.randint(1, 4000)) / 100 for _ in range(200)]
args += [Decimal(f"{rng.randint(0, 39)}.{''.join(rng.choice('0123456789') for _ in range(170))}") for _ in range(200)]
rows = []; t0 = time.time()
for prec in (80, 120):
    for y in args:
        if y == 0: continue
        ref = F(ref_hp.erfc(y, 300))
        o_lo, o_hi = C._erfc_bracket_phase18(y, prec); n_lo, n_hi = C._erfc_bracket(y, prec)
        rows.append({"prec": prec, "y": str(y)[:12], "y_digits": len(str(y).replace('.', '')),
                     "old_inside": bool(F(o_lo) <= ref <= F(o_hi)), "new_inside": bool(F(n_lo) <= ref <= F(n_hi)),
                     "old_rel_width": float((F(o_hi) - F(o_lo)) / ref), "new_rel_width": float((F(n_hi) - F(n_lo)) / ref)})
S = {}
for prec in (80, 120):
    R = [r for r in rows if r["prec"] == prec]
    S[prec] = {"arguments": len(R), "old_violations": [r["y"] for r in R if not r["old_inside"]], "new_violations": [r["y"] for r in R if not r["new_inside"]],
               "old_max_rel_width": max(r["old_rel_width"] for r in R), "new_max_rel_width": max(r["new_rel_width"] for r in R)}
S["seconds"] = round(time.time() - t0, 1)
json.dump({"summary": S, "rows": rows}, open('phase29_2/erfc_differential.json', 'w'), indent=1); print(json.dumps(S, indent=1))
