from fractions import Fraction
import numpy as np
import pytest
from src import noise_distributions as nd


@pytest.mark.parametrize("eta", [1, 2, 3, 5, 8])
def test_cbd_exact_moments(eta):
    d = nd.cbd(eta)
    assert sum(d.pmf_fraction().values()) == 1
    assert d.moment(1) == 0 and d.variance() == Fraction(eta, 2)
    assert d.kurtosis() == 3 - Fraction(1, eta)
    x = nd.per_term(d)
    assert x.variance() == Fraction(eta, 4) and x.kurtosis() == 2 * d.kurtosis()


@pytest.mark.parametrize("a", [0, 1, 2, 5])
def test_uniform_moments(a):
    d = nd.uniform(a)
    assert sum(d.pmf_fraction().values()) == 1 and d.variance() == Fraction(a * (a + 1), 3)


def test_gaussians_normalised_and_symmetric():
    for d in (nd.discrete_gaussian(0.7), nd.discrete_gaussian(3.0), nd.rounded_gaussian(1.2)):
        assert abs(d.pmf_float().sum() - 1) < 1e-14 and d.is_symmetric() and d.trunc_mass < 1e-50
    # discrete vs rounded Gaussian are different laws at small width
    assert abs(nd.discrete_gaussian(1.0).variance() - nd.rounded_gaussian(1.0).variance()) > 0.05


def test_variance_solver():
    for kind in ("dgauss", "rgauss"):
        w = nd.solve_width_for_variance(kind, 2.0)
        d = nd.discrete_gaussian(w) if kind == "dgauss" else nd.rounded_gaussian(w)
        assert abs(d.variance() - 2.0) < 1e-10


def test_sampling_matches_pmf():
    rng = np.random.default_rng(7)
    for d in (nd.cbd(3), nd.uniform(2), nd.discrete_gaussian(1.5)):
        s = d.sample(200000, rng)
        emp = np.bincount(s - d.lo, minlength=len(d.pmf_float())) / len(s)
        assert np.max(np.abs(emp - d.pmf_float())) < 0.005


def test_invalid():
    with pytest.raises(ValueError):
        nd.cbd(0)
    with pytest.raises(ValueError):
        nd.discrete_gaussian(-1)
