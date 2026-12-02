"""Phase 22: randomized property tests (seeded; `hypothesis` is not installed), boundary tests and differential tests of the
per-key library against brute force."""
import itertools, math
from fractions import Fraction
import numpy as np
import pytest
from src import certified as C, exact_probability as ep, noise_distributions as nd, perkey as PK, lwe

RNG = np.random.default_rng(20261222)
LAWS = [nd.cbd(1), nd.cbd(2), nd.cbd(3), nd.uniform(1), nd.uniform(2)]


@pytest.mark.parametrize("i", range(25))
def test_property_interval_brackets_exact(i):
    e = LAWS[RNG.integers(len(LAWS))]; m = int(RNG.integers(1, 40)); q = int(RNG.integers(4, 120))
    ex = ep.dfr_exact(e, m, q)
    iv = C.interval_dfr(e, m, q, prec=int(RNG.choice([64, 128, 256])))
    assert iv["lower"] <= ex <= iv["upper"]
    fl = C.float_dfr_certified(e, m, q)
    assert Fraction(fl["lower"]) <= ex <= Fraction(fl["upper"])


@pytest.mark.parametrize("i", range(15))
def test_property_perkey_mean_and_moments(i):
    e = LAWS[RNG.integers(len(LAWS))]; m = int(RNG.integers(1, 20)); q = int(RNG.integers(4, 60))
    ex = float(ep.dfr_exact(e, m, q))
    v, w = PK.perkey_law(e, m, q)
    mean = float((v * w).sum() / w.sum())
    m1, m2 = PK.moments_modq(e, m, q)
    assert abs(mean - ex) <= 1e-12 * max(ex, 1e-300) + 1e-300
    assert abs(m1 - ex) <= 1e-12 * max(ex, 1e-300) + 1e-300
    assert abs(m2 - float((v * v * w).sum() / w.sum())) <= 1e-11 * max(m2, 1e-300) + 1e-300


@pytest.mark.parametrize("law,m,q", [(nd.cbd(1), 4, 7), (nd.uniform(1), 5, 9), (nd.cbd(2), 3, 6)])
def test_perkey_law_equals_bruteforce_over_all_keys(law, m, q):
    p = law.pmf_fraction(); dist = {}
    for ev in itertools.product(sorted(p), repeat=m):
        w = math.prod(p[x] for x in ev)
        d = ep.dfr_fixed_key_exact(list(ev), q)
        dist[d] = dist.get(d, 0) + w
    v, w = PK.perkey_law(law, m, q)
    agg = {}
    for a, b in zip(v, w):
        key = min(dist, key=lambda d: abs(float(d) - a))
        assert abs(float(key) - a) < 1e-12
        agg[key] = agg.get(key, 0.0) + b
    for d, wt in dist.items():
        assert abs(agg.get(d, 0.0) - float(wt)) < 1e-12


@pytest.mark.parametrize("q", [4, 5, 6, 7])
def test_boundary_smallest_moduli(q):
    for e in (nd.cbd(1), nd.uniform(1)):
        assert ep.dfr_exact(e, 1, q) == R(e, q)


def R(e, q):
    p = e.pmf_fraction(); fw = ep.failure_weights_mod_q(q); tot = Fraction(0)
    for x, px in p.items():
        for r in (0, 1):
            tot += px * Fraction(1, 2) * fw[(r * x) % q]
    return tot


def test_boundary_m1_and_threshold_edges():
    for q in (4, 5, 6, 7, 257):
        M = lwe.perfect_correctness_bound(q)
        if M >= 1:
            assert ep.dfr_exact(nd.uniform(1), M, q) == 0
        assert ep.dfr_exact(nd.uniform(1), M + 1, q) > 0


@pytest.mark.parametrize("i", range(10))
def test_property_failure_weight_symmetry_even_q(i):
    q = int(RNG.integers(2, 300)) * 2
    fw = ep.failure_weights_mod_q(q)
    assert all(fw[s] == fw[(-s) % q] for s in range(q))
