"""Phase 29.3: independent check of src/rigorous_interval.py and of the Gaussian pmf brackets against external libraries.

Executed on 2026-12-07 with the Claude Science compute tool (Python 3.13.18, gmpy2 2.3.2 / MPFR 4.2.2, python-flint 0.9.0 (Arb),
mpmath 1.4.1); output: phase29_3/independent_library_check_phase29_3.json. The repository's own Python has no network and none of
these libraries; to rerun:  pip install gmpy2 python-flint mpmath  &&  python phase29_3/independent_libraries_check.py

Logic of each check (none of these is a proof of the routine; the proofs are in A5_RIGOROUS_PROOF.md):
* MPFR with directed rounding gives RD(f(x)) <= f(x) <= RU(f(x)) (MPFR guarantees correct rounding). If our lower end exceeds RU,
  or our upper end is below RD, our interval provably misses f(x). Arguments are converted with the rounding that keeps the bound valid.
* Arb balls contain f(x); our interval and the ball must intersect.
* mpmath (3p + 64 bits) is only a numerical orientation point.
"""
import json, platform, sys, time
from fractions import Fraction as F
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import gmpy2, flint, mpmath
from gmpy2 import mpq, mpfr
import src.rigorous_interval as RI
from src import certified as C


def q2F(x):
    n, d = mpq(x).as_integer_ratio()
    return F(int(n), int(d))


def mpf2F(v):
    return F(int(v.man)) * F(2) ** int(v.exp)


def mp_bounds(fn, x_lo, x_hi, prec, decreasing=False):
    a_lo, a_hi = (x_hi, x_lo) if decreasing else (x_lo, x_hi)
    with gmpy2.context(precision=prec, round=gmpy2.RoundDown, emin=-(2 ** 40), emax=2 ** 40):
        lo = q2F(fn(mpfr(mpq(a_lo.numerator, a_lo.denominator))))
    with gmpy2.context(precision=prec, round=gmpy2.RoundUp, emin=-(2 ** 40), emax=2 ** 40):
        hi = q2F(fn(mpfr(mpq(a_hi.numerator, a_hi.denominator))))
    return lo, hi


def arbF(v):
    m, e = v.mid().man_exp(); r, er = v.rad().man_exp()
    mid = F(int(m)) * F(2) ** int(e); rad = F(int(r)) * F(2) ** int(er)
    return mid - rad, mid + rad


def arb_ball(fname, x, prec):
    flint.ctx.prec = prec
    a = flint.arb(flint.fmpq(x.numerator, x.denominator))
    return arbF((-a).exp() if fname == "exp_neg" else getattr(a, fname)())


PRECS = [32, 64, 80, 120, 256, 512]
results = {"cases": 0, "exact_square_checks": 0, "mpfr_violations": [], "arb_disjoint": [], "mpmath_outside": [], "max_rel_width": {},
           "per_routine_cases": {}}


def check(name, our, true_lo, true_hi, arb_lo, arb_hi, mpm, ctx):
    results["cases"] += 1
    results["per_routine_cases"][name] = results["per_routine_cases"].get(name, 0) + 1
    if our.lo > true_hi or our.hi < true_lo:
        results["mpfr_violations"].append((name, ctx))
    if our.hi < arb_lo or our.lo > arb_hi:
        results["arb_disjoint"].append((name, ctx))
    if mpm is not None and not (our.lo - abs(mpm) * F(1, 10 ** 8) <= mpm <= our.hi + abs(mpm) * F(1, 10 ** 8)):
        results["mpmath_outside"].append((name, ctx))
    if our.hi > 0:
        results["max_rel_width"][name] = max(results["max_rel_width"].get(name, 0.0), float((our.hi - our.lo) / our.hi))


def main():
    t0 = time.time()
    sqrt_args = [(F(0), F(0)), (F(1), F(1)), (F(4), F(4)), (F(9, 4), F(9, 4)), (F(2), F(2)), (F(3), F(3)), (F(1, 3), F(1, 3)),
                 (F(22, 7), F(22, 7)), (F(2) ** 600, F(2) ** 600), (F(2) ** 601, F(2) ** 601), (F(2) ** 1100, F(2) ** 1100),
                 (F(2) ** -600, F(2) ** -600), (F(3, 10 ** 500), F(3, 10 ** 500)), (F(10 ** 400 + 7, 3), F(10 ** 400 + 7, 3)),
                 (F(2), F(3)), (F(0), F(5)), (F(0), F(2) ** 700), (F(1, 2 ** 900), F(2) ** 900), (F(10 ** 12 - 1), F(10 ** 12 + 1))]
    for p in PRECS:
        for lo, hi in sqrt_args:
            our = RI.sqrt_interval(RI.I(lo, hi, p), p)
            assert our.lo >= 0 and our.lo ** 2 <= lo and our.hi ** 2 >= hi          # exact squaring check
            results["exact_square_checks"] += 1
            _, tl_up = mp_bounds(gmpy2.sqrt, lo, lo, p + 64); th_dn, _ = mp_bounds(gmpy2.sqrt, hi, hi, p + 64)
            al, _ = arb_ball("sqrt", lo, p + 64); _, ah = arb_ball("sqrt", hi, p + 64)
            results["cases"] += 1; results["per_routine_cases"]["sqrt"] = results["per_routine_cases"].get("sqrt", 0) + 1
            if our.lo > tl_up or our.hi < th_dn:
                results["mpfr_violations"].append(("sqrt", str(lo)[:20], str(hi)[:20], p))
            if our.lo > ah or our.hi < al:
                results["arb_disjoint"].append(("sqrt", str(lo)[:20], p))
            if lo == hi and our.hi > 0:
                results["max_rel_width"]["sqrt"] = max(results["max_rel_width"].get("sqrt", 0.0), float((our.hi - our.lo) / our.hi))
    exp_args = [F(0), F(1, 10 ** 30), F(1, 2 ** 100), F(1, 2), F(1, 2) + F(1, 10 ** 30), F(1, 2) - F(1, 10 ** 30), F(1), F(7, 3),
                F(int(0.6931471805599453 * 2 ** 60), 2 ** 60), F(10), F(100), F(745), F(1000), F(123456789, 1000), F(10 ** 6)]
    for p in PRECS:
        for a in exp_args:
            our = RI.exp_neg_point(a, p)
            tl, th = mp_bounds(lambda x: gmpy2.exp(-x), a, a, p + 64, decreasing=True)
            al, ah = arb_ball("exp_neg", a, p + 64)
            mpm = None
            if a < 10 ** 5:
                mpmath.mp.prec = 3 * p + 64; mpm = mpf2F(mpmath.exp(-mpmath.mpf(a.numerator) / a.denominator))
            check("exp_neg", our, tl, th, al, ah, mpm, (str(a)[:24], p))
    for p in PRECS + [1000]:
        our = RI.pi_interval(p)
        with gmpy2.context(precision=p + 64, round=gmpy2.RoundDown): tl = q2F(gmpy2.const_pi())
        with gmpy2.context(precision=p + 64, round=gmpy2.RoundUp): th = q2F(gmpy2.const_pi())
        flint.ctx.prec = p + 64
        al, ah = arbF(flint.arb.pi())
        check("pi", our, tl, th, al, ah, None, p)
    ln_args = [F(1), F(2), F(10), F(1, 3), F(3, 2), F(2) ** 600, F(1, 2 ** 600), F(10) ** -700, F(10 ** 30 + 1, 10 ** 30), F(99999, 100000)]
    for p in PRECS:
        for x in ln_args:
            our = RI.ln_interval(x, p)
            tl, th = mp_bounds(gmpy2.log, x, x, p + 64)
            al, ah = arb_ball("log", x, p + 64)
            check("ln", our, tl, th, al, ah, None, (str(x)[:24], p))
    erfc_args = [F(1, 10 ** 30), F(1, 1000), F(1, 2), F(1), F(3), F(6), F(7999999, 10 ** 6), F(8), F(8) + F(1, 10 ** 6), F(9), F(12),
                 F(27, 2), F(30), F(1000), F(2001, 2), F(10 ** 170 * 500 + int("1234567890" * 17), 10 ** 170)]
    erfc_args += [F(8) - F(1, 2 ** k) for k in (1, 10, 30, 60)] + [F(8) + F(1, 2 ** k) for k in (1, 10, 30, 60)]
    for p in PRECS:
        for y in erfc_args:
            our = RI.erfc_interval(y, p)
            tl, th = mp_bounds(gmpy2.erfc, y, y, p + 64, decreasing=True)
            al, ah = arb_ball("erfc", y, p + 64)
            mpm = None
            if y < 30:
                mpmath.mp.prec = 3 * p + 64; mpm = mpf2F(mpmath.erfc(mpmath.mpf(y.numerator) / y.denominator))
            check("erfc", our, tl, th, al, ah, mpm, (float(y), p))
    mono = 0; prev = None
    for k in range(41):
        iv = RI.erfc_interval(F(7998, 1000) + F(k, 10000), 120)
        if prev is not None and prev.hi < iv.lo: mono += 1
        prev = iv
    results["erfc_monotonicity_violations_around_8"] = mono
    mono_e = 0; prev = None
    for k in range(60):
        iv = RI.exp_neg_point(F(k, 7) + F(1, 10 ** 20), 120)
        if prev is not None and iv.lo > prev.hi: mono_e += 1
        prev = iv
    results["exp_monotonicity_violations"] = mono_e
    # Gaussian pmf brackets against MPFR (rho values)
    def erfc_b(h2, W):
        Wq = mpq(W.numerator, W.denominator)
        with gmpy2.context(precision=500, round=gmpy2.RoundUp): den_hi = mpfr(Wq) * gmpy2.sqrt(mpfr(2))
        with gmpy2.context(precision=500, round=gmpy2.RoundDown):
            den_lo = mpfr(Wq) * gmpy2.sqrt(mpfr(2)); ylo = mpfr(h2) / 2 / den_hi
        with gmpy2.context(precision=500, round=gmpy2.RoundUp): yhi = mpfr(h2) / 2 / den_lo
        with gmpy2.context(precision=500, round=gmpy2.RoundDown): elo = q2F(gmpy2.erfc(yhi))
        with gmpy2.context(precision=500, round=gmpy2.RoundUp): ehi = q2F(gmpy2.erfc(ylo))
        return elo, ehi
    g = {"cases": 0, "violations": []}
    for w in (0.5, 0.7, 1.0, 1.3, 2.0, 4.0, 21.7718177927338):
        W = F(w); tau = 12 if w < 10 else 40
        br = C.dgauss_bracket(w, tau)
        for x in range(0, tau + 1):
            a = F(x * x) / (2 * W * W)
            tl, th = mp_bounds(lambda t: gmpy2.exp(-t), a, a, 400, decreasing=True)
            g["cases"] += 1
            if br["rho_lo"][x] > th or br["rho_hi"][x] < tl: g["violations"].append(("dgauss", w, x))
        br = C.rgauss_bracket(w, tau)
        E = {h: erfc_b(h, W) for h in range(1, 2 * tau + 2, 2)}
        for k in range(0, tau + 1):
            if k == 0: plo, phi = 1 - E[1][1], 1 - E[1][0]
            else: plo, phi = (E[2 * k - 1][0] - E[2 * k + 1][1]) / 2, (E[2 * k - 1][1] - E[2 * k + 1][0]) / 2
            g["cases"] += 1
            if br["rho_lo"][k] > phi or br["rho_hi"][k] < plo: g["violations"].append(("rgauss", w, k))
    results["gaussian_brackets_vs_mpfr"] = {"cases": g["cases"], "violations": len(g["violations"])}
    results["seconds"] = round(time.time() - t0, 1)
    results["versions"] = {"gmpy2": gmpy2.version(), "mpfr": gmpy2.mpfr_version(), "python-flint": flint.__version__,
                           "mpmath": mpmath.__version__, "python": platform.python_version()}
    json.dump(results, open(ROOT / "phase29_3/independent_library_check_phase29_3.json", "w"), indent=1, default=str)
    print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in results.items()}, indent=1, default=str))


if __name__ == "__main__":
    main()
