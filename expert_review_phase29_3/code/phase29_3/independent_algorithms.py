"""Phase 29.3: verification of the interval routines against references that use DIFFERENT algorithms (no Arb / MPFR /
python-flint / mpmath is installed; package installation is disabled).  Every reference below is itself a rigorous
exact-rational enclosure, so a check is "the two enclosures intersect" (a disjoint pair would prove a bug in one of them).

  exp(-a)   reference: 1/e^a with e^a = S_n + R, 0 <= R <= a^(n+1)/(n+1)! / (1 - a/(n+2))      (routine: halving + alternating series)
  pi        reference: Bailey-Borwein-Plouffe series, positive terms, geometric tail bound     (routine: Machin arctan)
  sqrt      reference: exact squaring of the returned bounds                                 (routine: isqrt with scaling)
  ln        reference: exp of the returned bounds must enclose x (exp and atanh are unrelated series)
  erfc      reference for y > 8 (routine: continued fraction): 1 - erf with the erf series evaluated in exact rationals with an
            alternating-tail bound; reference for y <= 8 (routine: alternating erf series): the positive-term series
            erf(y) = 2y e^(-y^2)/sqrt(pi) * sum_n (2y^2)^n / (1*3*...*(2n+1)) with a geometric tail bound, together with the
            exp and pi references above.
Outputs phase29_3/independent_algorithms.json."""
import json, random, sys, time
from fractions import Fraction as F
from math import factorial
sys.path.insert(0, '.')
from src import rigorous_interval as RI


def exp_neg_ref(a: F, n=None):
    n = n or int(3 * a) + 400
    if n + 2 <= a: n = int(a) + 400
    S = F(0); t = F(1)
    for j in range(n + 1):
        S += t; t = t * a / (j + 1)
    R = t / (1 - a / (n + 2))
    return 1 / (S + R), 1 / S


def pi_ref(n=900):
    S = F(0)
    for k in range(n):
        S += F(1, 16 ** k) * (F(4, 8 * k + 1) - F(2, 8 * k + 4) - F(1, 8 * k + 5) - F(1, 8 * k + 6))
    tail = F(4, 16 ** n) * F(16, 15)            # each term < 4/16^k
    return S, S + tail                           # terms are positive


def sqrt_pi_ref():
    lo, hi = pi_ref()
    sl = RI.sqrt_interval(RI.I(lo, lo, 4000), 4000).lo; sh = RI.sqrt_interval(RI.I(hi, hi, 4000), 4000).hi
    assert sl * sl <= lo and hi <= sh * sh         # verified by exact squaring
    return sl, sh


def erf_pos_series_ref(y: F, n=None):
    """lower/upper bounds of sum_n (2y^2)^n/(1*3*...*(2n+1)) (positive terms; ratio 2y^2/(2n+3) < 1/2 once 2n+3 > 4y^2)."""
    y2 = y * y; n = n or int(4 * y2) + 600
    S = F(0); t = F(1)
    for k in range(n):
        S += t; t = t * 2 * y2 / (2 * k + 3)
    # t is now term n; for n with 2n+3 > 4y^2 the tail is <= t / (1 - 1/2)
    assert 2 * n + 3 > 4 * y2
    return S, S + 2 * t


def erfc_ref(y: F):
    spl, sph = sqrt_pi_ref()
    if y > 8:
        # alternating erf series in exact rationals: sqrt(pi)/2 erf = sum (-1)^k y^(2k+1)/(k!(2k+1))
        y2 = y * y; s = F(0); t = y; k = 0; prev = None
        while True:
            term = t / (2 * k + 1)
            s_new = s + term if k % 2 == 0 else s - term
            if k > y2 + 2 and term < F(1, 10 ** 1000):
                lo, hi = min(s, s_new), max(s, s_new); break
            s = s_new; k += 1; t = t * y2 / k
        erf_lo, erf_hi = 2 * lo / sph, 2 * hi / spl
        return 1 - erf_hi, 1 - erf_lo
    el, eh = exp_neg_ref(y * y)
    Sl, Sh = erf_pos_series_ref(y)
    erf_lo = 2 * y * el * Sl / sph; erf_hi = 2 * y * eh * Sh / spl
    return 1 - erf_hi, 1 - erf_lo


def intersect(a, b):
    return max(a[0], b[0]) <= min(a[1], b[1])


def run():
    out = {"libraries": {}, "checks": {}}
    for m in ("flint", "gmpy2", "mpmath", "sympy"):
        try:
            __import__(m); out["libraries"][m] = "available"
        except Exception:
            out["libraries"][m] = "NOT available (not used)"
    rng = random.Random(293); t0 = time.time()
    C = out["checks"]
    # exp
    args = [F(0), F(1, 10 ** 40), F(1, 2), F(1, 2) + F(1, 10 ** 30), F(1), F(37, 2), F(250), F(1000) + F(1, 7)]
    args += [F(rng.randint(1, 10 ** 6), rng.randint(1, 10 ** 4)) for _ in range(40)]
    res = []
    for a in args:
        for p in (32, 64, 120, 256, 512):
            iv = RI.exp_neg_point(a, p); ref = exp_neg_ref(a)
            res.append({"a": float(a), "p": p, "intersect": intersect((iv.lo, iv.hi), ref), "dyadic": iv.lo.denominator & (iv.lo.denominator - 1) == 0,
                        "ref_inside_up_to_ref_width": iv.lo <= ref[1] and ref[0] <= iv.hi})
    C["exp"] = {"cases": len(res), "failures": [r for r in res if not (r["intersect"] and r["dyadic"])]}
    # monotonicity of exp
    xs = sorted(F(rng.randint(0, 10 ** 5), 1000) for _ in range(60)); mono = 0
    for a, b in zip(xs, xs[1:]):
        if a < b:
            ra, rb = RI.exp_neg_point(a, 120), RI.exp_neg_point(b, 120)
            if rb.lo > ra.hi: mono += 1
    C["exp_monotonicity_violations"] = mono
    # pi
    pr = pi_ref(); res = []
    for p in (32, 64, 80, 120, 256, 512, 1000):
        iv = RI.pi_interval(p); res.append({"p": p, "intersect": intersect((iv.lo, iv.hi), pr), "ref_inside": iv.lo <= pr[0] and pr[1] <= iv.hi})
    C["pi"] = {"cases": len(res), "failures": [r for r in res if not r["intersect"]], "ref_inside_all": all(r["ref_inside"] for r in res)}
    # sqrt (exact squaring)
    res = 0; fails = []
    for _ in range(400):
        a = F(rng.randint(0, 10 ** 40), rng.randint(1, 10 ** 40)) * F(2) ** rng.randint(-4000, 4000)
        for p in (32, 64, 80, 120, 256, 512):
            iv = RI.sqrt_interval(RI.I(a, a, p), p); res += 1
            if not (iv.lo ** 2 <= a <= iv.hi ** 2): fails.append((str(a)[:40], p))
    C["sqrt"] = {"cases": res, "failures": fails}
    # ln via exp
    res = 0; fails = []
    for _ in range(60):
        x = F(rng.randint(1, 10 ** 12), rng.randint(1, 10 ** 12))
        for p in (64, 120, 256):
            L = RI.ln_interval(x, p); res += 1
            if x < 1:     # ln x < 0: exp(ln x) = exp(-(-ln x))
                a_lo, a_hi = -L.hi, -L.lo
                if a_lo < 0: a_lo = F(0)
                enc = (RI.exp_neg_point(a_hi, p + 20).lo, RI.exp_neg_point(a_lo, p + 20).hi)
                ok = enc[0] <= x <= enc[1]
            else:         # 1/x = exp(-ln x)
                a_lo, a_hi = L.lo, L.hi
                if a_lo < 0: a_lo = F(0)
                enc = (RI.exp_neg_point(a_hi, p + 20).lo, RI.exp_neg_point(a_lo, p + 20).hi)
                ok = enc[0] <= 1 / x <= enc[1]
            if not ok: fails.append((str(x), p))
    C["ln"] = {"cases": res, "failures": fails}
    # erfc
    ys = [F(1, 10 ** 30), F(1, 2), F(1), F(3), F(7), F(799, 100), F(7999999, 10 ** 6), F(8), F(8) + F(1, 10 ** 6), F(801, 100), F(9), F(12),
          F(20) + F(1234567890, 10 ** 10), F(27, 2), F(30)]
    res = []
    for y in ys:
        ref = erfc_ref(y)
        for p in (64, 120, 256, 420):
            iv = RI.erfc_interval(y, p)
            res.append({"y": float(y), "p": p, "branch": "series" if y <= 8 else "continued fraction",
                        "reference_algorithm": "positive-term series" if y <= 8 else "alternating series (exact)",
                        "intersect": intersect((iv.lo, iv.hi), ref), "ref_rel_width": float((ref[1] - ref[0]) / ref[1]),
                        "routine_rel_width": float(iv.rel_width())})
    C["erfc"] = {"cases": len(res), "failures": [r for r in res if not r["intersect"]], "max_ref_rel_width": max(r["ref_rel_width"] for r in res)}
    # erfc monotonicity across the branch switch
    grid = [F(8) + F(k, 10 ** 4) for k in range(-20, 21)]
    ivs = [RI.erfc_interval(y, 256) for y in grid]
    C["erfc_monotonicity_violations_near_8"] = sum(1 for a, b in zip(ivs, ivs[1:]) if b.lo > a.hi)
    out["seconds"] = round(time.time() - t0, 1)
    return out


if __name__ == "__main__":
    o = run()
    json.dump(o, open('phase29_3/independent_algorithms.json', 'w'), indent=1, default=str)
    print(json.dumps({k: (v if not isinstance(v, dict) else {kk: (vv if not isinstance(vv, list) else len(vv)) for kk, vv in v.items()}) for k, v in o["checks"].items()}, indent=1), o["libraries"], o["seconds"])
