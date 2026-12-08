"""Follow-up to the two R7 failures of run 1 (sparse B=3 laws, s=B): the same quantity at larger m.
The R7 criterion and its run-1 failures are kept unchanged in CLOSURE_VERIFICATION_RESULTS_run1.json."""
import json, os, sys
from fractions import Fraction as F
from math import factorial
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import verify_closure as V
import bl_theorems as T
out = []
for name, chi, Delta in (("B=3 {-3,-2,2,3}", {-3: F(1, 4), -2: F(1, 4), 2: F(1, 4), 3: F(1, 4)}, 6),
                         ("B=3 {-3,-2,0,2,3}", {-3: F(1, 6), -2: F(1, 6), 0: F(1, 3), 2: F(1, 6), 3: F(1, 6)}, 4)):
    B = 3; rho = F(1, 2); lam = chi[B] / chi[B - 1] * (1 - rho) / rho
    pred = float(sum(F(factorial(Delta), factorial(Delta - k * B) * factorial(k) ** B) * lam ** (k * B) for k in range(Delta // B + 1)))
    rows = V.moments_B(chi, rho, Delta, 2, (320, 640, 1280, 2560, 5120), [B])
    seq = [(x["m"], x["ratio"][str(B)]) for x in rows]
    errs = [abs(v - pred) for _, v in seq]
    out.append(dict(law=name, Delta=Delta, s=B, prediction=pred, sequence=seq, abs_error=errs,
                    m_times_error=[m * e for (m, _), e in zip(seq, errs)],
                    monotone_decrease_after_peak=all(errs[i + 1] < errs[i] for i in range(len(errs) - 1))))
    print(name, pred, seq, errs, flush=True)
json.dump(out, open(os.path.join(HERE, "R7_FOLLOWUP.json"), "w"), indent=1)
