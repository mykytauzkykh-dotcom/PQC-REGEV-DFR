"""Tests added after mutation testing round 1 revealed gaps (see VERIFICATION_REPORT.md)."""
from math import exp, sqrt
import numpy as np
from scipy.special import ndtr
from src import lwe, noise_distributions as nd, analytical_bounds as ab
from src.modular_arithmetic import centered


def test_vectorised_decoder_equals_scalar_exhaustively():
    for q in range(4, 600):
        d = np.arange(-q, 2 * q)
        assert np.array_equal(lwe.decode_array(d, q), np.array([lwe.decode(int(x), q) for x in d]))


def test_centered_boundaries():
    for q in range(2, 400):
        for r in (q // 2, q // 2 + 1, 0, q - 1):
            c = centered(r, q)
            assert -q / 2 < c <= q / 2 and (c - r) % q == 0


def test_hoeffding_exact_formula():
    X = nd.per_term(nd.cbd(2)); T = ab.tail_function("hoeffding", X, 256)
    assert abs(T(64) - exp(-64 * 64 / (2 * 256 * 4))) < 1e-15


def test_normal_cc_exact_formula():
    X = nd.per_term(nd.cbd(2)); T = ab.tail_function("normal_cc", X, 100)
    sd = sqrt(100 * 0.5)
    assert abs(T(20) - float(ndtr(-(19.5) / sd))) < 1e-15
