"""Regression tests for Phase-13 findings P13-02 .. P13-14 (one or more per defect)."""
import math
from fractions import Fraction

import numpy as np
import pytest

from src import (exact_probability as ep, lwe, noise_distributions as nd, rare_event as RE, saddlepoint as SP,
                 statistics as st)


# P13-03: residue-class formulas of the decoding region (ties -> 1)
@pytest.mark.parametrize("q", range(4, 400))
def test_region_formula_by_residue(q):
    a0, b0 = lwe.correct_region_bounds(q)
    k, r = q // 4, q % 4
    assert (a0, b0) == {0: (k - 1, k - 1), 1: (k, k - 1), 2: (k, k), 3: (k, k)}[r]
    # asymmetric only for q = 1 mod 4 (NOT "for odd q")
    assert (a0 != b0) == (r == 1)


# P13-06: the converse of the threshold theorem needs a support assumption
def test_threshold_converse_fails_for_sparse_support():
    assert 2 * 4 > lwe.perfect_correctness_bound(4)
    assert lwe.perfectly_correct([-4, 0, 4], 2, 4)          # mB = 8 > M* = 0, yet never fails


@pytest.mark.parametrize("B,m,q", [(1, 63, 257), (1, 64, 257), (2, 31, 257), (2, 32, 257), (3, 8, 101)])
def test_threshold_iff_for_contiguous_support(B, m, q):
    assert lwe.perfectly_correct(range(-B, B + 1), m, q) == (m * B <= lwe.perfect_correctness_bound(q))


def test_degenerate_noise_is_perfectly_correct():
    assert lwe.perfectly_correct([0], 1000, 5)


# P13-02: positive excess kurtosis does not imply that the normal approximation underestimates
def test_kurtosis_counterexample():
    e = nd.cbd(1)
    X = nd.per_term(e)
    lo, w, den = ep.sum_distribution_exact(X, 128)
    t = 128
    exact = Fraction(sum(c for i, c in enumerate(w) if lo + i >= t), den)
    from scipy.special import log_ndtr
    var = float(X.variance()) * 128
    log_normal = float(log_ndtr(-t / math.sqrt(var)))
    log_exact = math.log(exact.numerator) - math.log(exact.denominator)
    assert float(X.kurtosis()) > 3 and log_normal > log_exact      # normal OVERestimates here


# P13-09: log-domain approximations do not underflow; the two hidden positive configurations
@pytest.mark.parametrize("q", [3079, 4093])
def test_underflowed_configs_are_positive_and_finite_in_log_domain(q):
    e, m = nd.cbd(4), 256
    ex = ep.dfr_exact(e, m, q)
    assert ex > 0 and float(ex) == 0.0          # positive, but float64 underflow
    lex = math.log(ex.numerator) - math.log(ex.denominator)
    for meth in ("lr_cc1", "lr_cc2", "normal_cc"):
        v = SP.log_dfr_approx(meth, e, m, q)
        assert math.isfinite(v)
    assert abs(SP.log_dfr_approx("lr_cc2", e, m, q) - lex) < 0.05
    assert SP.log_dfr_bound("chernoff", e, m, q) >= lex
    assert SP.log_dfr_bound("hoeffding", e, m, q) >= lex


# P13-10: IS reports both ESS notions and a finite log estimate
def test_is_log_estimate_and_ess_labels():
    r = RE.is_estimate(nd.cbd(4), 256, 3079, 2000, np.random.default_rng(3))
    assert r.estimate == 0.0 and math.isfinite(r.log_estimate)
    assert r.ess_kish < r.ess          # the two notions differ; Kish ESS is not the integrand ESS


# P13-11: validation of degenerate / non-unit-span laws in the saddlepoint module
def test_saddlepoint_rejects_degenerate_and_span():
    from src.noise_distributions import Distribution
    with pytest.raises(ValueError):
        SP._check_lattice(Distribution("delta", 0, (1,), 1))
    with pytest.raises(ValueError):
        SP._check_lattice(Distribution("span2", -2, (1, 0, 1, 0, 1), 3))


# P13-12: stable zero-failure bound and conf validation
def test_zero_failure_stable_and_validated():
    assert st.zero_failure_upper(10 ** 18) == pytest.approx(-math.log(0.05) / 1e18, rel=1e-9, abs=0.0)  # abs=0: approx defaults to abs=1e-12 (survivor found by mutation testing)
    for bad in (0.0, 1.0, -0.1, 1.5):
        with pytest.raises(ValueError):
            st.zero_failure_upper(10, bad)
        with pytest.raises(ValueError):
            st.wilson(1, 10, bad)
        with pytest.raises(ValueError):
            st.clopper_pearson(1, 10, bad)


# P13-13: standard lattice continuity corrections beat the production hybrid on a reference case
def test_cc_variants_more_accurate_than_hybrid():
    e, m, q = nd.cbd(1), 256, 257
    ex = ep.dfr_exact(e, m, q)
    lex = math.log(ex.numerator) - math.log(ex.denominator)
    err = {v: abs(SP.log_dfr_approx(v, e, m, q) - lex) for v in ("lr_hybrid", "lr_cc1", "lr_cc2")}
    assert err["lr_cc1"] < err["lr_hybrid"] and err["lr_cc2"] < err["lr_hybrid"]


# P13-14: per-key lemma - DFR(e) depends only on T = sum e and the histogram of |e_i|
def test_per_key_invariance_lemma():
    rng = np.random.default_rng(5)
    q = 97
    for _ in range(20):
        e = list(map(int, nd.cbd(3).sample(24, rng)))
        # flip the signs of a pair (+a, -a) -> (-a, +a): T and |e| histogram unchanged
        perm = list(rng.permutation(len(e)))
        e2 = [e[i] for i in perm]
        assert ep.dfr_fixed_key_exact(e, q) == ep.dfr_fixed_key_exact(e2, q)
        pos = [i for i, x in enumerate(e2) if x > 0]; neg = [i for i, x in enumerate(e2) if x < 0]
        for i in pos:
            j = next((j for j in neg if e2[j] == -e2[i]), None)
            if j is not None:
                e3 = list(e2); e3[i], e3[j] = -e2[i], -e2[j]
                assert ep.dfr_fixed_key_exact(e3, q) == ep.dfr_fixed_key_exact(e2, q)
                break
    # and a change of T changes it in general
    assert ep.dfr_fixed_key_exact([3, 3, 3, 0], 13) != ep.dfr_fixed_key_exact([3, 3, -3, 0], 13)


# P15-A (found by the Phase-15 headless dashboard test): Wilson endpoints at k = 0 and k = n
@pytest.mark.parametrize("n", [3, 6, 7, 10, 12, 13, 25, 1000, 20000])
def test_wilson_boundaries_exact(n):
    assert st.wilson(0, n)[0] == 0.0
    assert st.wilson(n, n)[1] == 1.0


@pytest.mark.parametrize("e,m,q", [(nd.uniform(2), 64, 101), (nd.cbd(3), 48, 61), (nd.cbd(1), 40, 23)])
def test_log_domain_methods_consistent_with_exact(e, m, q):
    ex = ep.dfr_exact(e, m, q)
    lex = math.log(ex.numerator) - math.log(ex.denominator)
    for meth in ("lr_cc1", "lr_cc2", "spmf", "lr_hybrid"):
        assert abs(SP.log_dfr_approx(meth, e, m, q) - lex) < 0.2
    for b in ("chernoff", "hoeffding"):
        assert SP.log_dfr_bound(b, e, m, q) >= lex - 1e-9
    # wrap-around and near-mean branches: q small relative to sd
    assert math.isfinite(SP.log_dfr_approx("lr_cc2", nd.cbd(4), 256, 13))
    assert math.isfinite(SP.log_dfr_approx("normal", nd.cbd(4), 256, 13))


def test_lr_tail_at_support_edge():
    from src.analytical_bounds import CGF
    X = nd.per_term(nd.cbd(1))
    cgf = CGF(X)
    sd = math.sqrt(float(X.variance()) * 8)
    assert SP.log_lr_tail(cgf, 8, 9, "lr_cc1", sd) == float("-inf")        # beyond mB
    exact_atom = 8 * math.log(float(X.pmf_float()[-1]))
    assert SP.log_lr_tail(cgf, 8, 8, "lr_cc1", sd) == pytest.approx(exact_atom)
    with pytest.raises(ValueError):
        SP.log_lr_tail(cgf, 8, 5, "nonsense", sd)
    with pytest.raises(ValueError):
        SP.tail_logfn("nonsense", X, 8)


def test_spmf_terms_are_symmetric_normalisable():
    from src.analytical_bounds import CGF
    X = nd.per_term(nd.cbd(2))
    lp = SP.log_spmf_terms(CGF(X), 16, 32)
    assert np.isfinite(lp[:32]).all() and lp[0] > lp[10]
