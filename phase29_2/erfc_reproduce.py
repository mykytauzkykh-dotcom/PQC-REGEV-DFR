"""Phase 29.2 step 1: reproduce the reported _erfc_bracket containment failure.
Reference: independently coded erfc (continued fraction with self-contained interval error control is NOT used here; this is a
plain high-precision evaluation at 1200 digits with only +,-,*,/ of decimal): own exp via argument halving + Taylor, own pi
(Gauss arctan formula), Newton sqrt, Laplace continued fraction at depth chosen until two successive approximants agree
to 1e-900 relative."""
import json, sys
from decimal import Decimal, localcontext
sys.path.insert(0, '.')
from src import certified as C
P = 1200
FRAC = "1234567890" * 17

def exp_neg(x):                                     # exp(-x), x > 0, by halving + Taylor + squaring
    k = 0
    while x > Decimal("0.001"):
        x /= 2; k += 1
    s = t = Decimal(1); j = 0
    while True:
        j += 1; t = -t * x / j; s += t
        if abs(t) < Decimal(10) ** (-P - 10): break
    for _ in range(k): s = s * s
    return s

def atan_inv(n):
    x = Decimal(1) / n; x2 = x * x; s = t = x; k = 1
    while True:
        t = -t * x2; k += 2; s += t / k
        if abs(t) < Decimal(10) ** (-P - 10): return s

def ref_erfc(y):
    with localcontext() as c:
        c.prec = P
        pi = 48 * atan_inv(18) + 32 * atan_inv(57) - 20 * atan_inv(239)
        sp = Decimal(1.7724538509055159)
        for _ in range(14): sp = (sp + pi / sp) / 2
        def cf(N):
            f = y
            for kk in range(N, 0, -1): f = y + (Decimal(kk) / 2) / f
            return f
        N = 50
        while True:
            a, b = cf(N), cf(N + 1)
            if abs(a - b) / a < Decimal(10) ** (-900): break
            N *= 2
        K = (a + b) / 2
        return exp_neg(y * y) / sp / K, abs(a - b) / a, N

if __name__ == "__main__":
    rows = []
    for ip in (20, 50, 100, 200, 500):
        y = Decimal(f"{ip}.{FRAC}")
        lo, hi = C._erfc_bracket(y, prec=120)
        ref, cfgap, N = ref_erfc(y)
        with localcontext() as c:
            c.prec = 60
            rel_lo = (ref - lo) / ref; rel_hi = (hi - ref) / ref; width = (hi - lo) / ref
        ok = lo <= ref <= hi
        rows.append({"y": f"{ip}.(1234567890 x17)", "inside": ok, "(ref-lo)/ref": f"{rel_lo:.3e}", "(hi-ref)/ref": f"{rel_hi:.3e}",
                     "rel_width": f"{width:.3e}", "ref_cf_gap": f"{cfgap:.1e}", "cf_depth": N, "y_digits": len(str(y).replace('.', ''))})
        print(rows[-1], flush=True)
    json.dump(rows, open('phase29_2/erfc_reproduce.json', 'w'), indent=1)
