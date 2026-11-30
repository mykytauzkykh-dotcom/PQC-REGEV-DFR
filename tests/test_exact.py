from fractions import Fraction
import numpy as np
import pytest
from src import exact_probability as ep, noise_distributions as nd, lwe
from reference.brute_force import brute_force_dfr


@pytest.mark.parametrize("dist,m,q", [(nd.cbd(1), 4, 7), (nd.cbd(2), 3, 9), (nd.uniform(1), 5, 8),
                                      (nd.uniform(2), 3, 13), (nd.cbd(3), 2, 10), (nd.cbd(1), 6, 5)])
def test_exact_equals_brute_force(dist, m, q):
    assert ep.dfr_exact(dist, m, q) == brute_force_dfr(dist.pmf_fraction(), m, q)


@pytest.mark.parametrize("eta,m,q", [(1, 64, 61), (2, 40, 101), (3, 100, 257), (2, 256, 257)])
def test_float_path_within_bound(eta, m, q):
    ex = ep.dfr_exact(nd.cbd(eta), m, q)
    val, err = ep.dfr_float(nd.cbd(eta), m, q)
    assert abs(val - float(ex)) <= err + 1e-300 or abs(val - float(ex)) <= 1e-12 * float(ex)


def test_threshold_zero_and_first_positive():
    for q in (61, 257, 258, 1031):
        M = lwe.perfect_correctness_bound(q)
        for eta in (1, 2, 3):
            m0 = M // eta  # m*eta <= M  -> DFR = 0
            if m0 >= 1:
                assert ep.dfr_exact(nd.cbd(eta), m0, q) == 0
            assert ep.dfr_exact(nd.cbd(eta), m0 + 1, q) > 0 or (m0 + 1) * eta <= M


def test_fixed_key_exact_vs_float_and_average():
    rng = np.random.default_rng(5)
    q, m = 61, 40
    e = nd.cbd(2)
    vals = []
    for _ in range(30):
        ev = e.sample(m, rng)
        ex = ep.dfr_fixed_key_exact(ev, q)
        assert abs(float(ex) - ep.dfr_fixed_key_float(ev, q)) <= 1e-12 * max(float(ex), 1e-300)
        vals.append(ex)
    assert all(0 <= v <= 1 for v in vals)


def test_average_of_per_key_equals_key_averaged_exactly_tiny():
    # enumerate all keys for tiny m: E_e[DFR(e)] == DFR_avg
    from itertools import product
    q, m, e = 9, 3, nd.cbd(1)
    pmf = e.pmf_fraction()
    avg = sum(np.prod([pmf[x] for x in ev]) * ep.dfr_fixed_key_exact(ev, q) for ev in product(pmf, repeat=m))
    assert avg == ep.dfr_exact(e, m, q)


def test_failure_weights_symmetry_and_range():
    for q in (17, 256, 257):
        w = ep.failure_weights_mod_q(q)
        assert all(x in (0, Fraction(1, 2), 1) for x in w) and w[0] == 0
