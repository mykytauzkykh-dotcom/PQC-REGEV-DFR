import numpy as np
import pytest
from src import exact_probability as ep, noise_distributions as nd, monte_carlo as mc, statistics as st
from src import polynomial_arithmetic as pa


def test_fixed_key_mc_matches_exact_per_key():
    rng = np.random.default_rng(21)
    ev = nd.cbd(8).sample(256, rng)
    exact = float(ep.dfr_fixed_key_exact(ev, 257))
    N = 200000
    k = mc.mc_fixed_key(ev, 257, N, rng)
    lo, hi = st.clopper_pearson(k, N, 0.999)
    assert lo <= exact <= hi


def test_fft_path_agrees_with_direct_path():
    e = nd.discrete_gaussian(nd.solve_width_for_variance("dgauss", 5.0))
    a, _ = ep.dfr_float(e, 256, 257)
    b, _ = ep.dfr_float_fft(e, 256, 257)
    assert abs(a - b) / a < 1e-8


def test_poly_add_sub_full_product():
    q = 97
    a, b = [1, 2, 96], [5, 96, 3]
    assert pa.poly_add(a, b, q) == [6, 1, 2]
    assert pa.poly_sub(pa.poly_add(a, b, q), b, q) == a
    assert pa.full_product([1, 1], [1, 1], q) == [1, 2, 1]
    with pytest.raises(ValueError):
        pa.poly_add([1], [1, 2], q)


def test_statistics_helpers():
    assert st.trials_for_relative_halfwidth(1e-3) > 380000
    assert st.coverage_test(95, 100) > 0.5
    with pytest.raises(ValueError):
        st.clopper_pearson(3, 2)
    with pytest.raises(ValueError):
        st.zero_failure_upper(0)


def test_exact_path_rejects_inexact_and_bad_m():
    with pytest.raises(ValueError):
        ep.sum_distribution_exact(nd.per_term(nd.discrete_gaussian(1.0)), 4)
    with pytest.raises(ValueError):
        ep._sum_distribution_exact(nd.per_term(nd.cbd(1)), 0)
