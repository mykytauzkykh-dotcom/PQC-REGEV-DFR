"""Regression tests for Phase-13 certified numerics (P13-01, P13-07, P13-08)."""
import math
from fractions import Fraction

import pytest

from src import certified as C, exact_probability as ep, noise_distributions as nd

EXACT = [(nd.cbd(1), 40, 13), (nd.cbd(2), 64, 97), (nd.cbd(3), 128, 257), (nd.uniform(2), 128, 257),
         (nd.uniform(1), 300, 101), (nd.cbd(2), 256, 3329)]


@pytest.mark.parametrize("e,m,q", EXACT)
def test_interval_brackets_exact_rational(e, m, q):
    ex = ep.dfr_exact(e, m, q)
    iv = C.interval_dfr(e, m, q, prec=96)
    assert iv["lower"] <= ex <= iv["upper"]


@pytest.mark.parametrize("e,m,q", EXACT)
def test_float_certified_brackets_exact(e, m, q):
    ex = float(ep.dfr_exact(e, m, q))
    fl = C.float_dfr_certified(e, m, q)
    assert fl["lower"] <= ex <= fl["upper"]


def test_error_doubles_under_squaring():
    """P13-07: the relative bound after m-fold binary exponentiation grows ~linearly in m, not in log m."""
    X = C.per_term_array(nd.cbd(2), C.U, 0.0)
    e64 = C.float_power_certified(X, 64).eps
    e512 = C.float_power_certified(X, 512).eps
    assert e512 / e64 > 6          # log-levels model would predict ratio ~ 9/6 = 1.5


def test_old_bound_numerically_conservative_but_corrected_bound_is_the_certificate():
    """P13-01 (partially confirmed): the Phase-4 formula 2*levels*len*u*value has no valid derivation
    (it ignores error doubling under squaring, input-pmf error and underflow), yet in the tested cases its
    numerical value exceeds the corrected rigorous bound.  The corrected bound is the one we certify."""
    for e, m, q in [(nd.cbd(2), 256, 257), (nd.uniform(1), 2048, 1031)]:
        v, old = ep.dfr_float_legacy_bound(e, m, q)
        fl = C.float_dfr_certified(e, m, q)
        ex = float(ep.dfr_exact(e, m, q))
        assert fl["lower"] <= ex <= fl["upper"]
        assert old / v > fl["rel_eps_recurrence"]


def test_gaussian_interval_contains_float_and_is_narrow():
    e = nd.discrete_gaussian(1.5)
    iv = C.interval_dfr(e, 64, 61, prec=128)
    v = ep.dfr_float(e, 64, 61)[0]
    assert float(iv["lower"]) * (1 - 1e-12) <= v <= float(iv["upper"]) * (1 + 1e-12)
    assert iv["rel_width"] < 1e-20


def test_measured_pmf_eps_exceeds_naive_4u():
    """Phase-15 differential finding: float Gaussian pmf errors exceed a fixed 4u."""
    assert C.measured_pmf_eps(nd.discrete_gaussian(1.3, tail=1e-30)) > 4 * C.U


def test_kronecker_mul_matches_schoolbook():
    a, b = [3, 0, 7, 1 << 70], [5, 1 << 90, 2]
    ref = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            ref[i + j] += x * y
    assert C._kronecker_mul(a, b) == ref


def test_negative_input_rejected():
    import numpy as np
    A = C.ApproxArray(np.array([0.5, -0.1]), 0, 0.0, 0.0, 1.0)
    with pytest.raises(ValueError):
        C._conv_bound(A, A)


def test_log_hoeffding_no_underflow():
    v = C.log10_hoeffding_bound(nd.cbd(2), 256, 5000)
    assert math.isfinite(v) and v < -300


def test_certified_chernoff_is_upper_bound():
    e, m, q = nd.cbd(2), 64, 97
    a = 24
    ex = ep.sum_distribution_exact(nd.per_term(e), m)
    lo, w, den = ex
    tail = Fraction(sum(c for i, c in enumerate(w) if lo + i >= a), den)
    for th in (0.1, 0.3, 0.6):
        ub = C.log_chernoff_certified(e, m, a, th)
        assert math.log(tail) <= float(ub)
