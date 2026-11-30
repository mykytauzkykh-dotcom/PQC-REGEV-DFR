import numpy as np
import pytest
from src import analytical_bounds as ab, exact_probability as ep, noise_distributions as nd
from src import monte_carlo as mc, rare_event as re_, statistics as st


@pytest.mark.parametrize("eta,m,q", [(1, 256, 257), (2, 256, 257), (4, 256, 257), (2, 128, 257), (3, 300, 1031)])
def test_bounds_are_upper_bounds(eta, m, q):
    ex = ep.dfr_float(nd.cbd(eta), m, q)[0]
    for method in ("hoeffding", "chernoff"):
        assert ab.dfr_bound(method, nd.cbd(eta), m, q) >= ex * (1 - 1e-9)


def test_chernoff_tighter_than_hoeffding():
    e = nd.cbd(2)
    assert ab.dfr_bound("chernoff", e, 256, 257) < ab.dfr_bound("hoeffding", e, 256, 257)


def test_approximations_reasonable_in_bulk():
    e = nd.cbd(8)
    ex = ep.dfr_float(e, 256, 257)[0]
    for m_ in ("normal", "normal_cc", "saddlepoint"):
        assert 0.5 * ex < ab.dfr_approx(m_, e, 256, 257) < 2 * ex


def test_mc_consistent_with_exact():
    rng = np.random.default_rng(11)
    e, m, q = nd.cbd(8), 256, 257
    ex = ep.dfr_float(e, m, q)[0]
    N = 200000
    k = mc.mc_key_averaged(e, m, q, N, rng)
    lo, hi = st.clopper_pearson(k, N, 0.999)
    assert lo <= ex <= hi


def test_end_to_end_mc_consistent():
    rng = np.random.default_rng(12)
    e, n, m, q = nd.cbd(3), 8, 64, 61
    ex = float(ep.dfr_exact(e, m, q))
    N = 3000
    k = mc.mc_end_to_end(n, m, q, e, N, rng)
    lo, hi = st.clopper_pearson(k, N, 0.999)
    assert lo <= ex <= hi


def test_is_unbiased_against_exact():
    rng = np.random.default_rng(13)
    e, m, q = nd.cbd(2), 256, 257
    ex = ep.dfr_float(e, m, q)[0]
    r = re_.is_estimate(e, m, q, 50000, rng)
    assert abs(r.estimate - ex) < 4 * r.std_error


def test_reproducibility_same_seed():
    a = mc.mc_key_averaged(nd.cbd(8), 64, 61, 20000, np.random.default_rng(99))
    b = mc.mc_key_averaged(nd.cbd(8), 64, 61, 20000, np.random.default_rng(99))
    assert a == b
