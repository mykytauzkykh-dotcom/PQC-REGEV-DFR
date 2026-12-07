"""Phase 29.2: adversarial and differential tests of src/rigorous_interval.py and the rigorous Gaussian brackets.
Differential references (phase29_2/ref_hp.py) are high-precision point evaluations; they test the implementation, they do
not replace the proofs in A5_RIGOROUS_PROOF.md."""
import random, sys
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[0]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "phase29_2"))
import ref_hp
from src import rigorous_interval as RI, certified as C

FRAC = "1234567890" * 17
RNG = random.Random(292)


def rand_frac():
    n = RNG.randint(-10 ** RNG.randint(1, 60), 10 ** RNG.randint(1, 60))
    d = RNG.randint(1, 10 ** RNG.randint(1, 60))
    return F(n, d)


# ------------------------------------------------------------------ rounding primitives
def test_ilog2_exact():
    for _ in range(3000):
        x = rand_frac()
        if x == 0:
            continue
        e = RI._ilog2(x)
        assert F(2) ** e <= abs(x) < F(2) ** (e + 1)


@pytest.mark.parametrize("p", [1, 2, 7, 53, 200])
def test_rd_ru_directed_and_tight(p):
    for _ in range(1500):
        x = rand_frac()
        lo, hi = RI.rd(x, p), RI.ru(x, p)
        assert lo <= x <= hi
        assert (lo.denominator & (lo.denominator - 1)) == 0 and (hi.denominator & (hi.denominator - 1)) == 0
        if x != 0:
            assert hi - lo <= abs(x) * F(2) ** (2 - p)          # at most one unit in the p-th bit
        assert RI.rd(lo, p) == lo and RI.ru(hi, p) == hi         # idempotent on representable values


def _sample(iv, n=5):
    pts = [iv.lo, iv.hi]
    for _ in range(n):
        pts.append(iv.lo + (iv.hi - iv.lo) * F(RNG.randint(0, 1000), 1000))
    return pts


@pytest.mark.parametrize("op", ["+", "-", "*", "/"])
def test_interval_operations_contain_all_pointwise_results(op):
    for _ in range(400):
        a, b = sorted([rand_frac(), rand_frac()]), sorted([rand_frac(), rand_frac()])
        A, B = RI.I(a[0], a[1], 64), RI.I(b[0], b[1], 64)
        if op == "/" and B.lo <= 0 <= B.hi:
            with pytest.raises(ZeroDivisionError):
                A / B
            continue
        R = {"+": lambda: A + B, "-": lambda: A - B, "*": lambda: A * B, "/": lambda: A / B}[op]()
        for x in _sample(A, 3):
            for y in _sample(B, 3):
                v = {"+": x + y, "-": x - y, "*": x * y, "/": x / y}[op]
                assert R.lo <= v <= R.hi


def test_empty_interval_rejected():
    with pytest.raises(ValueError):
        RI.I(2, 1)


# ------------------------------------------------------------------ exp, pi, sqrt
EXP_ARGS = ["0", "1e-40", "0.25", "0.5", "0.5000000000000000000001", "1", "2.5", "37.75", "700", "1234.5",
            "250000." + FRAC, "123456.789"]


@pytest.mark.parametrize("a", EXP_ARGS)
def test_exp_neg_contains_reference(a):
    iv = RI.exp_neg_point(F(Decimal(a)), 300)
    ref = F(ref_hp.exp_neg(Decimal(a), 400))
    tol = ref * F(1, 10 ** 380)                                 # reference accuracy margin (~1e-390 relative)
    assert iv.lo - tol <= ref <= iv.hi + tol
    if ref > 0:
        assert iv.rel_width() < F(1, 2 ** 280)


def test_exp_neg_interval_monotone():
    iv = RI.exp_neg(RI.I(F(1, 3), F(1, 2), 200))
    assert iv.lo == RI.exp_neg_point(F(1, 2), 200).lo and iv.hi == RI.exp_neg_point(F(1, 3), 200).hi
    tol = F(1, 10 ** 250)
    assert iv.lo <= F(ref_hp.exp_neg(Decimal("0.5"), 300)) + tol and F(ref_hp.exp_neg(Decimal('0.' + '3' * 400), 300)) - tol <= iv.hi


def test_pi_interval():
    iv = RI.pi_interval(1000)
    assert iv.contains(F(ref_hp.pi(400))) or abs(F(ref_hp.pi(400)) - iv.lo) < F(1, 10 ** 395)
    assert iv.hi - iv.lo < F(1, 2 ** 990)
    assert iv.lo < F(355, 113) and iv.lo > F(333, 106)


def test_sqrt_interval():
    for _ in range(300):
        a = abs(rand_frac()) + F(1, 10 ** 30)
        iv = RI.sqrt_interval(RI.I(a, a, 120))
        assert iv.lo ** 2 <= a <= iv.hi ** 2
        assert iv.rel_width() < F(1, 2 ** 110)


# ------------------------------------------------------------------ erfc
ERFC_ARGS = ["1e-30", "0.001", "0.5", "1", "2.9999", "5.5", "7.999999", "8", "8.000001", "9.5", "12.25", "27.5",
             "20." + FRAC, "50." + FRAC, "100." + FRAC, "200." + FRAC, "500." + FRAC, "1000.5"]


@pytest.mark.parametrize("y", ERFC_ARGS)
def test_erfc_interval_contains_reference(y):
    iv = RI.erfc_interval(F(Decimal(y)), 420)                  # ~ prec 120 digits
    ref = F(ref_hp.erfc(Decimal(y), 300))
    tol = ref * F(1, 10 ** 280)
    assert iv.lo - tol <= ref <= iv.hi + tol, y
    assert iv.rel_width() < F(1, 10 ** 115)


@pytest.mark.parametrize("ip", [20, 50, 100, 200, 500])
def test_audit_arguments_new_api(ip):
    """The audit's arguments through the Decimal API used by the manuscript code (prec = 120)."""
    y = Decimal(f"{ip}.{FRAC}")
    lo, hi = C._erfc_bracket(y, prec=120)
    ref = ref_hp.erfc(y, 300)
    assert lo <= ref <= hi


def test_phase18_erfc_fails_at_audit_argument():
    """Documents the defect: the Phase-18 bracket excludes the true value at y = 500.1234567890..., prec = 120."""
    y = Decimal("500." + FRAC)
    lo, hi = C._erfc_bracket_phase18(y, prec=120)
    ref = ref_hp.erfc(y, 300)
    assert not (lo <= ref <= hi)


def test_erfc_zero_and_negative():
    assert RI.erfc_interval(0).lo == 1
    with pytest.raises(ValueError):
        RI.erfc_interval(F(-1))


# ------------------------------------------------------------------ brackets: differential against Phase 18
@pytest.mark.parametrize("w", [0.5, 0.7, 1.0, 1.3, 2.0, 4.0, 21.7718177927338])
@pytest.mark.parametrize("kind", ["dgauss", "rgauss"])
def test_new_brackets_overlap_phase18_and_are_tight(kind, w):
    tau = 12 if w < 10 else 40
    new = C.gaussian_bracket(kind, w, tau)
    old = (C.dgauss_bracket_phase18 if kind == "dgauss" else C.rgauss_bracket_phase18)(w, tau)
    for key in ("untrunc", "trunc"):
        for x in range(-tau, tau + 1):
            lo, hi = new[key + "_lo"][x], new[key + "_hi"][x]
            olo, ohi = F(old[key + "_lo"][x]), F(old[key + "_hi"][x])
            assert lo <= hi
            assert max(lo, olo) <= min(hi, ohi)                                     # intervals intersect
            if key == "trunc" and hi > F(1, 10 ** 60):
                assert (hi - lo) / hi < F(1, 10 ** 70)                              # truncated law: tight
            if key == "untrunc" and hi > 0:
                # untruncated law: width dominated by the outside-mass bound, never wider than Phase 18 (+ rounding)
                assert hi - lo <= (ohi - olo) * (1 + F(1, 10 ** 30)) + hi * F(1, 10 ** 70)
    assert new["eps_out_hi"] > 0


# ------------------------------------------------------------------ adversarial: early termination / no guard digits
@pytest.mark.parametrize("stop", [12, 30, 60])
def test_early_termination_still_encloses(monkeypatch, stop):
    monkeypatch.setattr(RI, "_TEST_STOP_BITS", stop)
    for a in ["0.3", "1.7", "45.25", "1234.5"]:
        iv = RI.exp_neg_point(F(Decimal(a)), 300)
        ref = F(ref_hp.exp_neg(Decimal(a), 400))
        assert iv.lo - ref * F(1, 10 ** 300) <= ref <= iv.hi + ref * F(1, 10 ** 300), (stop, a)
    piv = RI.pi_interval(300)
    pref = F(ref_hp.pi(400))
    assert piv.lo - F(1, 10 ** 300) <= pref <= piv.hi + F(1, 10 ** 300)
    for y in ["0.7", "3.3", "7.5"]:
        iv = RI.erfc_interval(F(Decimal(y)), 300)
        ref = F(ref_hp.erfc(Decimal(y), 300))
        assert iv.lo - ref * F(1, 10 ** 280) <= ref <= iv.hi + ref * F(1, 10 ** 280), (stop, y)


@pytest.mark.parametrize("guard", [0, 1])
def test_no_guard_bits_still_encloses(monkeypatch, guard):
    monkeypatch.setattr(RI, "_TEST_GUARD_BITS", guard)
    rng = random.Random(guard)
    for _ in range(40):
        a = F(rng.randint(1, 10 ** 6), rng.randint(10, 10 ** 4))           # a <= 1e5: reference stays in decimal range
        iv = RI.exp_neg_point(a, 200)
        with __import__("decimal").localcontext() as c:
            c.prec = 500
            ref = F(ref_hp.exp_neg(Decimal(a.numerator) / Decimal(a.denominator), 400))
        assert iv.lo - ref * F(1, 10 ** 300) <= ref <= iv.hi + ref * F(1, 10 ** 300)


def test_finish_bracket_rejects_inverted_rho():
    br = {"rho_lo": {0: F(2)}, "rho_hi": {0: F(1)}, "z_in_lo": F(1), "z_in_hi": F(2), "tail2_hi": F(0)}
    with pytest.raises(ValueError):
        C._finish_bracket(br, 64)


@pytest.mark.parametrize("w", [0.7, 1.3, 4.0])
def test_rgauss_rho_contains_reference(w):
    br = C.rgauss_bracket(w, 12)
    from decimal import localcontext
    with localcontext() as c:
        c.prec = 400
        s2 = Decimal(w) * Decimal(2).sqrt()
        E = {h: ref_hp.erfc(Decimal(h) / 2 / s2, 300) for h in range(1, 26, 2)}
        refs = {k: F(1 - E[1]) if k == 0 else F((E[2 * k - 1] - E[2 * k + 1]) / 2) for k in range(13)}
    tol = F(1, 10 ** 250)
    for k in range(0, 13):
        ref = refs[k]
        assert br["rho_lo"][k] - tol * ref <= ref <= br["rho_hi"][k] + tol * ref, (w, k)


def _exp_neg_exact_enclosure(a: F, n: int):
    """Exact rational [L, U] with L <= exp(-a) <= U for 0 <= a < n + 2: e^a = S_n + R, 0 <= R <= a^(n+1)/(n+1)! / (1 - a/(n+2))."""
    S = F(0); t = F(1)
    for j in range(n + 1):
        S += t; t = t * a / (j + 1)
    R = t / (1 - a / (n + 2))
    return 1 / (S + R), 1 / S


@pytest.mark.parametrize("guard", [0, 2, None])
def test_exp_against_exact_rational_enclosure(monkeypatch, guard):
    """Independent rigorous check (exact rationals, no reference arithmetic): the interval must intersect the exact
    enclosure [L, U], whose relative width is < 1e-300, i.e. it must contain points arbitrarily close to exp(-a)."""
    monkeypatch.setattr(RI, "_TEST_GUARD_BITS", guard)
    rng = random.Random(29)
    for _ in range(15):
        a = F(rng.randint(0, 6000), 100) + F(1, rng.randint(1, 10 ** 12))   # 0 < a <= 60.01
        L, U = _exp_neg_exact_enclosure(a, 900)
        assert (U - L) / U < F(1, 10 ** 300)
        iv = RI.exp_neg_point(a, 200)
        assert iv.lo <= U and L <= iv.hi, (guard, a)


# ------------------------------------------------------------------ ln / log10 (used for the extreme-value brackets)
@pytest.mark.parametrize("k", [-700, -358, -1, 0, 1, 5, 300])
def test_log10_of_powers_of_ten_contains_integer(k):
    iv = RI.log10_interval(F(10) ** k, 200)
    assert iv.lo <= k <= iv.hi and iv.hi - iv.lo < F(1, 10 ** 50)


def test_ln_matches_exp_inverse():
    for a in (F(1, 7), F(3, 2), F(25), F(1000, 3)):
        x = RI.exp_neg_point(a, 300)                    # x ~ exp(-a); ln(x) must enclose -a up to the width of x
        lo = RI.ln_interval(x.lo, 300); hi = RI.ln_interval(x.hi, 300)
        assert lo.lo <= -a <= hi.hi


def test_ln_rejects_nonpositive():
    with pytest.raises(ValueError):
        RI.ln_interval(F(0))
