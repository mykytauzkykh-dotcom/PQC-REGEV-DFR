"""P29-04 regression tests: library CGF with zero-probability atoms (no monkey patch)."""
import math, sys
from pathlib import Path
import numpy as np
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[0]))
from src import noise_distributions as nd, saddlepoint as SP, analytical_bounds as AB
from src.noise_distributions import Distribution

# exact values (log10 bracket midpoints) from EXTENDED_SADDLEPOINT_RESULTS.csv; Phase-27 values within 10 %
EXACT = {502: -118.20265251613806, 466: -103.34983208497514}


@pytest.fixture(scope="module")
def dg1():
    return nd.discrete_gaussian(1.0, tail=1e-300)      # parameters of phase21/q4_gauss.py


@pytest.mark.parametrize("q,method", [(502, "lr_cc1"), (502, "lr_cc2"), (466, "lr_cc1"), (466, "lr_cc2")])
def test_dg1_m32_mandatory(dg1, q, method):
    v = SP.log_dfr_approx(method, dg1, 32, q) / math.log(10)
    assert math.isfinite(v)
    assert abs(10 ** (v - EXACT[q]) - 1) <= 0.01          # CC1/CC2 within 1 % (observed <= 0.1 %)


@pytest.mark.parametrize("q", [502, 466])
def test_dg1_m32_hybrid_and_spmf_evaluate(dg1, q):
    for method in ("lr_hybrid", "spmf"):
        assert math.isfinite(SP.log_dfr_approx(method, dg1, 32, q))


def _law(name, lo, w):
    return Distribution(name, lo, tuple(w), sum(w), params={})


def test_zero_atoms_do_not_change_cgf():
    a = _law("a", -2, (1, 2, 3, 2, 1))
    b = _law("b", -4, (0, 0, 1, 2, 3, 2, 1, 0, 0))            # same law with zero-probability edge atoms
    ca, cb = AB.CGF(a), AB.CGF(b)
    assert cb.B == 2.0 and cb.bound_declared == 4.0
    for t in (0.0, 0.3, 5.0, 80.0, 700.0):
        for f in ("K", "K1", "K2"):
            x, y = getattr(ca, f)(t), getattr(cb, f)(t)
            assert math.isfinite(y) and abs(x - y) <= 1e-12 * max(1.0, abs(x))


def test_large_theta_tends_to_edge_atom():
    c = AB.CGF(_law("a", -3, (0, 1, 2, 3, 2, 1, 0)))      # support -3..3, positive on -2..2
    assert abs(c.K1(500.0) - 2.0) < 1e-12 and c.K2(500.0) < 1e-12
    assert abs(c.K(500.0) - (1000.0 + math.log(1 / 9))) < 1e-9


def test_derivatives_match_finite_differences():
    c = AB.CGF(nd.cbd(3))
    for t in (0.0, 0.7, 3.0):
        h = 1e-5
        assert abs((c.K(t + h) - c.K(t - h)) / (2 * h) - c.K1(t)) < 1e-6
        assert abs((c.K1(t + h) - c.K1(t - h)) / (2 * h) - c.K2(t)) < 1e-5


def test_degenerate_law():
    c = AB.CGF(_law("d", 0, (1,)))
    assert c.B == 0.0 and c.K(3.0) == 0.0 and c.K1(3.0) == 0.0 and c.K2(3.0) == 0.0


def test_sparse_law():
    c = AB.CGF(_law("s", -2, (1, 0, 1, 0, 1)))
    assert abs(c.K2(0.0) - 8 / 3) < 1e-12 and abs(c.K1(0.0)) < 1e-15


def test_invalid_pmf_rejected():
    class Bad:
        bound = 1
        def support(self): return np.array([-1, 0, 1])
        def pmf_float(self): return np.array([0.0, 0.0, 0.0])
    with pytest.raises(ValueError):
        AB.CGF(Bad())
