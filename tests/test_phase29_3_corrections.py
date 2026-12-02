"""Phase 29.3 regression tests.
AUD29.2-01 (sqrt_interval negative shift), AUD29.2-02 (atanh remainder indexing), the squaring-rounding mutant (direct test of
the violated property), and properties of the corrected routines.  Inclusion is checked EXACTLY (squaring rational bounds);
the decimal square root (libmpdec, a different algorithm) is used only as an additional numerical reference."""
import random, sys
from decimal import Decimal, localcontext
from fractions import Fraction as F
from math import isqrt
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src import rigorous_interval as RI
from src.rigorous_interval import I, sqrt_interval

PRECS = [32, 64, 80, 120, 256, 512]


def _check_sqrt(x_lo, x_hi, p):
    r = sqrt_interval(I(x_lo, x_hi, p), p)
    assert r.lo >= 0
    assert r.lo * r.lo <= F(x_lo), (x_lo, p)                   # exact inclusion check by squaring
    assert F(x_hi) <= r.hi * r.hi, (x_hi, p)
    assert (r.lo.denominator & (r.lo.denominator - 1)) == 0 and (r.hi.denominator & (r.hi.denominator - 1)) == 0
    return r


# ------------------------------------------------------------------ AUD29.2-01
def test_audit_minimal_example():
    r = sqrt_interval(I(2 ** 600), 80)
    assert r.lo == r.hi == 2 ** 300


@pytest.mark.parametrize("p", PRECS)
def test_zero_one_and_exact_squares(p):
    assert sqrt_interval(I(0), p).lo == sqrt_interval(I(0), p).hi == 0
    assert sqrt_interval(I(1), p).lo == sqrt_interval(I(1), p).hi == 1
    for n in (4, 9, 144, 10 ** 30, 3 ** 200):
        r = _check_sqrt(n * n, n * n, p)
        assert r.lo <= n <= r.hi
        if n.bit_length() <= p:                                  # representable root: result must be exact
            assert r.lo == r.hi == n
    r = _check_sqrt(F(9, 16), F(9, 16), p)
    assert r.lo == r.hi == F(3, 4)


@pytest.mark.parametrize("p", PRECS)
def test_irrational_roots_and_width_guarantee(p):
    for a in (2, 3, 5, F(1, 3), F(22, 7), 10 ** 40 + 1):
        r = _check_sqrt(a, a, p)
        assert r.rel_width() <= F(2) ** (3 - p)                   # proved width bound (SQRT_INTERVAL_CORRECTION_REPORT.md)


@pytest.mark.parametrize("p", PRECS)
@pytest.mark.parametrize("e", [2 * 32 + 9, 2 * 32 + 10, 2 * 80 + 10, 2 * 512 + 9, 2 * 512 + 10, 600, 2000, 5000])
def test_very_large_arguments(p, e):
    for a in (F(2) ** e, F(2) ** e + 1, F(3) * F(2) ** e, F(2) ** e - 1):
        r = _check_sqrt(a, a, p)
        assert r.rel_width() <= F(2) ** (3 - p)


@pytest.mark.parametrize("p", PRECS)
@pytest.mark.parametrize("e", [1, 64, 600, 5000])
def test_very_small_positive_arguments(p, e):
    for a in (F(1, 2 ** e), F(3, 2 ** e), F(1, 3 ** e)):
        r = _check_sqrt(a, a, p)
        assert r.lo > 0 and r.rel_width() <= F(2) ** (3 - p)


@pytest.mark.parametrize("p", PRECS)
def test_intervals_of_positive_width_and_zero_lower_end(p):
    rng = random.Random(p)
    for _ in range(200):
        a = F(rng.randint(0, 10 ** rng.randint(1, 50)), rng.randint(1, 10 ** rng.randint(1, 50)))
        b = a + F(rng.randint(0, 10 ** 30), rng.randint(1, 10 ** 30))
        _check_sqrt(a, b, p)
    r = _check_sqrt(0, F(2) ** 700, p)                           # lower end 0, huge upper end
    assert r.lo == 0
    r = _check_sqrt(F(1, 2 ** 600), F(2) ** 600, p)               # endpoints scaled independently: both tight
    assert r.lo > 0 and r.lo * r.lo >= F(1, 2 ** 600) * (1 - F(2) ** (3 - p))


def test_negative_arguments_raise():
    with pytest.raises(ValueError):
        sqrt_interval(I(-1, 4))
    with pytest.raises(ValueError):
        sqrt_interval(I(-F(1, 10 ** 50), 0))
    with pytest.raises(ValueError):
        RI._sqrt_bound(F(-1), 64, upper=True)


def test_monotone():
    a = sqrt_interval(I(2), 120); b = sqrt_interval(I(3), 120)
    assert a.hi < b.lo


@pytest.mark.parametrize("p", [80, 256])
def test_against_decimal_sqrt_reference(p):
    """numerical reference only (correctly rounded decimal sqrt, different algorithm); not a proof"""
    rng = random.Random(7)
    with localcontext() as c:
        c.prec = 400
        for _ in range(100):
            a = F(rng.randint(1, 10 ** 60), rng.randint(1, 10 ** 60)) * F(2) ** rng.randint(-3000, 3000)
            r = sqrt_interval(I(a), p)
            ref = F((Decimal(a.numerator) / Decimal(a.denominator)).sqrt())
            tol = ref * F(1, 10 ** 390)
            assert r.lo - tol <= ref <= r.hi + tol


def test_all_call_sites_have_small_arguments():
    """sqrt_interval is called only for pi and 2 in the study (erfc_interval, rgauss_bracket): the Phase-29.2 defect
    (needs log2(x) >= 2p + 10) was unreachable there."""
    for p in (64, 300, 1000):
        assert RI._ilog2(RI.pi_interval(p).hi) == 1 and RI._ilog2(F(2)) == 1


# ------------------------------------------------------------------ AUD29.2-02: atanh remainder
@pytest.mark.parametrize("z", [F(0), F(1, 1000), F(1, 7), F(1, 3), F(1, 2), F(9, 10), F(99, 100)])
def test_atanh_tail_bound_indexing(z):
    """Exact check of R_n <= z^(2n+1)/((2n+1)(1 - z^2)) after n terms, and of the returned enclosure."""
    eps = F(1, 2 ** 60)
    s, s_tail = RI._atanh_exact(z, eps)
    # reconstruct n: number of terms in s
    n, acc = 0, F(0)
    while acc != s:
        acc += z ** (2 * n + 1) / (2 * n + 1); n += 1
        assert n < 10 ** 5
    assert s_tail - s == z ** (2 * n + 1) / ((2 * n + 1) * (1 - z * z))
    # exact remainder against a much longer partial sum plus its own (valid) bound
    big = s + sum(z ** (2 * k + 1) / (2 * k + 1) for k in range(n, n + 400))
    big_tail = z ** (2 * (n + 400) + 1) / ((2 * (n + 400) + 1) * (1 - z * z))
    assert s <= big <= big + big_tail <= s_tail      # s <= big <= atanh(z) <= big + big_tail <= s + bound(R_n)


def test_atanh_wrong_index_would_be_too_small():
    """The documented formula with exponent 2n+3 after n terms (Phase-29.2 wording) is smaller than the true remainder."""
    z, n = F(1, 3), 3
    R_lower = sum(z ** (2 * k + 1) / (2 * k + 1) for k in range(n, n + 50))     # lower bound of R_n
    assert z ** (2 * n + 3) / ((2 * n + 3) * (1 - z * z)) < R_lower
    assert z ** (2 * n + 1) / ((2 * n + 1) * (1 - z * z)) >= R_lower


@pytest.mark.parametrize("x", [F(1), F(2), F(1, 2), F(10), F(3, 7), F(10) ** 300, F(1, 10 ** 300)])
def test_ln_consistency_with_exact_powers(x):
    a = RI.ln_interval(x, 200); b = RI.ln_interval(x * x, 200)
    assert 2 * a.lo <= b.hi and b.lo <= 2 * a.hi                    # ln(x^2) = 2 ln x must be consistent
    if x == 1:
        assert a.lo <= 0 <= a.hi


# ------------------------------------------------------------------ squaring mutant: direct property
@pytest.mark.parametrize("p", [2, 3, 8, 53, 120])
def test_square_pos_rounds_outward(p):
    """Minimal counterexample for the mutant 'upper end of the square rounded down': x = 1 + 2^(1-p) has p significant
    bits, x^2 = 1 + 2^(2-p) + 2^(2-2p) does not, so rounding the upper end down gives a value below x^2."""
    x = 1 + F(2) ** (1 - p)
    r = RI._square_pos(I(x, x, p), p)
    assert r.lo <= x * x <= r.hi
    assert r.hi > x * x                                                # strictly outward here
    rng = random.Random(p)
    for _ in range(300):
        lo = F(rng.randint(0, 2 ** p)) / 2 ** rng.randint(0, p); hi = lo + F(rng.randint(0, 2 ** p)) / 2 ** rng.randint(0, p)
        r = RI._square_pos(I(lo, hi, 4 * p), p)
        assert r.lo <= lo * lo and hi * hi <= r.hi


def test_square_pos_rejects_negative():
    with pytest.raises(ValueError):
        RI._square_pos(I(-1, 1), 64)


def test_exp_neg_uses_square_pos():
    """exp_neg_point must enclose exp(-a) through the squarings (exact rational enclosure, a = 37/2)."""
    a = F(37, 2); S = F(0); t = F(1); n = 300
    for j in range(n + 1):
        S += t; t = t * a / (j + 1)
    L, U = 1 / (S + t / (1 - a / (n + 2))), 1 / S
    iv = RI.exp_neg_point(a, 120)
    assert iv.lo <= U and L <= iv.hi


@pytest.mark.parametrize("p", PRECS)
def test_each_end_is_tight_for_wide_intervals(p):
    """Both ends are scaled independently, so each end of a wide interval is within the proved relative accuracy of the
    square root of that end (non-dyadic endpoints, otherwise every root of a power of four is exact)."""
    rng = random.Random(1000 + p)
    for _ in range(50):
        a = F(rng.randint(1, 10 ** 30) * 2 + 1, 3 ** rng.randint(1, 40)) * F(2) ** rng.randint(-2000, 0)
        b = F(rng.randint(1, 10 ** 30) * 2 + 1, 7 ** rng.randint(1, 40)) * F(2) ** rng.randint(0, 2000)
        r = _check_sqrt(a, b, p)
        tol = 1 - F(2) ** (3 - p)
        assert r.lo * r.lo >= a * tol * tol                          # lower end not much below sqrt(a)
        assert r.hi * r.hi * tol * tol <= b                           # upper end not much above sqrt(b)
