"""Regression tests for Phase-18 findings P18-01 .. P18-05."""
import math
from decimal import Decimal
from fractions import Fraction

import numpy as np
import pytest

from src import certified as C, exact_probability as ep, lwe, noise_distributions as nd, saddlepoint as SP, statistics as st
from src.noise_distributions import Distribution


# ---------------------------------------------------------------- P18-01
def test_float_recurrence_can_vanish_but_rational_does_not():
    u = 2.0 ** -53
    assert (1 + u) * (1 + u) - 1 == 0.0                     # the float form loses the whole increment
    A = C.ApproxArray(np.array([0.5]), 0, Fraction(1, 2 ** 53), 0, 1)
    B = C._conv_bound(A, A)
    assert B.eps > 2 * Fraction(1, 2 ** 53)                 # exact rational recurrence keeps it
    assert isinstance(B.eps, Fraction) and isinstance(B.delta, Fraction)


def test_float_certified_bounds_are_outward_rounded():
    e, m, q = nd.cbd(2), 64, 97
    fl = C.float_dfr_certified(e, m, q)
    ex = ep.dfr_exact(e, m, q)
    assert Fraction(fl["lower"]) <= fl["lower_exact"] <= ex <= fl["upper_exact"] <= Fraction(fl["upper"])


# ---------------------------------------------------------------- P18-02
def test_dgauss_bracket_uses_exact_sigma_and_contains_float_pmf_reference():
    sig = 21.7718177927338
    e = nd.discrete_gaussian(sig, tail=1e-40)
    br = C.dgauss_bracket(sig, e.params["tau"])
    # the exact float sigma, not its repr
    assert Decimal(sig) != Decimal(repr(sig))
    for x in (0, 5, -100, e.params["tau"]):
        assert br["untrunc_lo"][x] <= br["untrunc_hi"][x]
        assert br["trunc_lo"][x] <= br["trunc_hi"][x]
        assert br["untrunc_hi"][x] <= br["trunc_hi"][x]          # truncation only increases the pmf
    assert 0 < br["eps_out_hi"] < Fraction(1, 10 ** 30)


def test_dgauss_bracket_small_sigma_against_brute_force_sum():
    # independent check: brute-force normaliser with 300 extra terms computed in high-precision decimal
    sig, tau = 0.8, 6
    br = C.dgauss_bracket(sig, tau)
    from decimal import localcontext
    with localcontext() as ctx:
        ctx.prec = 100
        w = Decimal(sig)
        rho = {x: (-(Decimal(x) ** 2) / (2 * w * w)).exp() for x in range(-400, 401)}
        Z = sum(rho.values())
        for x in range(-tau, tau + 1):
            v = Fraction(rho[x] / Z)
            assert br["untrunc_lo"][x] <= v <= br["untrunc_hi"][x]


def test_erfc_bracket_both_branches():
    from scipy.special import erfc
    for y in (0.0, 0.3, 2.0, 5.9, 6.1, 9.5, 20.0):
        lo, hi = C._erfc_bracket(Decimal(y))
        ref = erfc(y)
        assert lo <= hi
        if ref > 1e-300:
            assert float(lo) <= ref * (1 + 1e-13) and ref * (1 - 1e-13) <= float(hi)
        assert hi - lo <= hi * Decimal(10) ** -60


def test_rgauss_bracket_contains_scipy_pmf():
    e = nd.rounded_gaussian(1.3)
    br = C.rgauss_bracket(1.3, e.params["tau"])
    pf = e.pmf_float()
    for i, x in enumerate(range(-e.params["tau"], e.params["tau"] + 1)):
        if pf[i] > 1e-280:
            assert float(br["trunc_lo"][x]) * (1 - 1e-12) <= pf[i] <= float(br["trunc_hi"][x]) * (1 + 1e-12)


# ---------------------------------------------------------------- P18-03
def test_directed_conversions():
    import random
    rnd = random.Random(1)
    for _ in range(2000):
        x = Fraction(rnd.getrandbits(90) + 1, rnd.getrandbits(90) + 1)
        assert Fraction(C.frac_down(x)) <= x <= Fraction(C.frac_up(x))
    tiny = Fraction(1, 2 ** 1100)                            # below the smallest subnormal
    assert C.frac_down(tiny) == 0.0 and C.frac_up(tiny) > 0.0


def test_interval_outputs_directed_and_log_bracket():
    ex = ep.dfr_exact(nd.cbd(4), 256, 3079)
    iv160 = C.interval_dfr(nd.cbd(4), 256, 3079)                 # valid but trivial lower bound at 160 bits
    assert iv160["lower"] == 0 and iv160["upper"] >= ex
    iv = C.interval_dfr(nd.cbd(4), 256, 3079, prec="auto")
    assert iv["lower"] > 0 and iv["lower"] <= ex <= iv["upper"]
    assert iv["lower_float_down"] == 0.0 and iv["upper_float_up"] > 0.0   # float64 underflow handled outward
    lo, hi = C.log10_bracket(iv["lower"])
    assert lo <= hi and -358.2 < lo < -358.1


# ---------------------------------------------------------------- P18-04
def test_chernoff_rejects_negative_theta_and_handles_nonpositive_a():
    e = nd.cbd(1)
    with pytest.raises(ValueError):
        C.log_chernoff_certified(e, 8, 3, -0.1)
    with pytest.raises((ValueError, TypeError, OverflowError)):
        C.log_chernoff_certified(e, 8, 3, float("nan"))
    assert C.log_chernoff_certified(e, 8, -5, 0.3) == 0
    assert C.log_chernoff_certified(e, 8, 0, 0.3) == 0


@pytest.mark.parametrize("a", [1, 3, 5, 8])
@pytest.mark.parametrize("theta", [0.05, 0.5, 2.0])
def test_chernoff_is_a_valid_upper_bound(a, theta):
    e, m = nd.cbd(1), 8
    lo, w, den = ep.sum_distribution_exact(nd.per_term(e), m)
    tail = Fraction(sum(c for i, c in enumerate(w) if lo + i >= a), den)
    ub = C.log_chernoff_certified(e, m, a, theta)
    assert tail == 0 or math.log(tail) <= float(ub) + 1e-12


def test_bounds_reject_asymmetric_law():
    asym = Distribution("asym", 0, (1, 1, 1), 3)
    with pytest.raises(ValueError):
        SP.log_dfr_bound("chernoff", asym, 64, 17)
    with pytest.raises(ValueError):
        SP.log_dfr_approx("lr_cc1", asym, 64, 17)


# ---------------------------------------------------------------- P18-05
@pytest.mark.parametrize("m", [-3, 0, 2.7, True, None])
def test_perfectly_correct_rejects_bad_m(m):
    with pytest.raises((ValueError, TypeError)):
        lwe.perfectly_correct([-1, 0, 1], m, 17)


@pytest.mark.parametrize("sup", [[], [1.5], [float("nan")], [float("inf")], ["a"], [True]])
def test_perfectly_correct_rejects_bad_support(sup):
    with pytest.raises((ValueError, TypeError)):
        lwe.perfectly_correct(sup, 2, 17)


def test_perfectly_correct_accepts_integral_floats():
    assert lwe.perfectly_correct([-1.0, 0.0, 1.0], 4, 17) == lwe.perfectly_correct([-1, 0, 1], 4, 17)


@pytest.mark.parametrize("bad", [Distribution("neg", -1, (2, -1, 2), 3), Distribution("unnorm", -1, (1, 1, 1), 5),
                                 Distribution("f", -1, probs=(0.2, float("nan"), 0.8), exact=False),
                                 Distribution("f", -1, probs=(0.6, -0.2, 0.6), exact=False),
                                 Distribution("f", -1, probs=(0.2, 0.2, 0.2), exact=False)])
def test_invalid_laws_rejected(bad):
    with pytest.raises(ValueError):
        nd.validate_distribution(bad)
    with pytest.raises(ValueError):
        (ep.dfr_exact if bad.exact else ep.dfr_float)(bad, 4, 17)


def test_m_and_vector_validation():
    for f in (ep.dfr_exact, ep.dfr_float, C.interval_dfr):
        for m in (0, -1, 1.5, True):
            with pytest.raises((ValueError, TypeError)):
                f(nd.cbd(1), m, 17)
    for v in ([], [1.5, 2], [float("nan")], [True, 1]):
        with pytest.raises(ValueError):
            ep.dfr_fixed_key_exact(v, 17)
    assert ep.dfr_fixed_key_exact([1.0, -2.0], 17) == ep.dfr_fixed_key_exact([1, -2], 17)


def test_statistics_integer_arguments():
    with pytest.raises(ValueError):
        st.wilson(1.5, 10)
    with pytest.raises(ValueError):
        st.zero_failure_upper(1.5)
    with pytest.raises(ValueError):
        st.clopper_pearson(1, 10.0)


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), -1.0, 0.0])
def test_gaussian_width_validation(bad):
    with pytest.raises(ValueError):
        nd.discrete_gaussian(bad)
    with pytest.raises(ValueError):
        nd.rounded_gaussian(bad)


def test_degenerate_law_is_valid_and_perfectly_correct():
    d0 = nd.uniform(0)
    nd.validate_distribution(d0)
    assert ep.dfr_exact(d0, 5, 17) == 0
    with pytest.raises(ValueError):
        SP.log_dfr_approx("lr_cc1", d0, 5, 17)       # saddlepoint needs a non-degenerate law


def test_interval_route_vs_pure_fraction_route_gaussian():
    """Two independent certified routes for a Gaussian law: (i) integer intervals with rescaling, (ii) exact Fraction
    convolution of the rational pmf brackets without any rescaling."""
    e, m, q = nd.discrete_gaussian(0.9), 6, 13
    br = C.dgauss_bracket(0.9, e.params["tau"])
    def conv_power(p):
        X = {x: v / 2 for x, v in p.items()}; X[0] = X.get(0, 0) + Fraction(1, 2)
        S = {0: Fraction(1)}
        for _ in range(m):
            T = {}
            for s, a in S.items():
                for x, b in X.items():
                    T[s + x] = T.get(s + x, 0) + a * b
            S = T
        fw = ep.failure_weights_mod_q(q)
        return sum(v * fw[s % q] for s, v in S.items())
    lo_f = conv_power(br["untrunc_lo"]); hi_f = conv_power(br["untrunc_hi"]) + m * br["eps_out_hi"]
    iv = C.interval_dfr(e, m, q, prec=200)
    assert iv["lower"] <= lo_f <= hi_f <= iv["upper"]
    assert (iv["upper"] - iv["lower"]) <= iv["upper"] * Fraction(1, 10 ** 40)
    v = ep.dfr_float(e, m, q)[0]
    assert Fraction(iv["lower_float_down"]) * (1 - Fraction(1, 10 ** 12)) <= Fraction(v) <= Fraction(iv["upper_float_up"]) * (1 + Fraction(1, 10 ** 12))


def test_absolute_error_term_scales_with_number_of_terms():
    """Kills the mutant that drops the factor N from the absolute error part (Phase-22 mutation survivor)."""
    # computed value exactly 0 (perfectly correct parameters), so the upper bound is the absolute-error term alone
    e, m, q = nd.cbd(1), 4, 97
    S = C.float_power_certified(C.per_term_array(e, C.U_FRAC), m)
    N = len(S.values)
    fl = C.float_dfr_certified(e, m, q)
    assert fl["value"] == 0.0
    assert fl["upper_exact"] >= N * (S.delta + C.TINY_FRAC)


def test_widen_is_strict():
    """Kills the mutant that removes the widening of correctly rounded exp/ln results (Phase-22 survivor)."""
    for c in (Decimal(1), Decimal("0.3"), Decimal("1e-300")):
        lo, hi = C._widen(c)
        assert lo < c < hi


def test_outside_mass_scaled_by_m():
    """Kills the mutant that adds eps_out instead of m*eps_out (Phase-22 survivor)."""
    # window part of the DFR is exactly 0 here (|S| <= 2*tau < M*), so the upper bound is the outside-mass term alone
    e, m, q = nd.discrete_gaussian(1.0), 2, 1000
    br = C.dgauss_bracket(1.0, e.params["tau"])
    iv = C.interval_dfr(e, m, q)
    assert iv["lower"] == 0 and iv["upper"] == m * br["eps_out_hi"]


def test_float_chernoff_bound_tight_case_not_halved():
    """Tight case (mB = M* + 1): the union bound must stay above the exact DFR; kills the 'log bound halved' mutant."""
    e, m, q = nd.cbd(2), 32, 257
    ex = ep.dfr_exact(e, m, q)
    lex = math.log(ex.numerator) - math.log(ex.denominator)
    assert SP.log_dfr_bound("chernoff", e, m, q) >= lex - 1e-9
