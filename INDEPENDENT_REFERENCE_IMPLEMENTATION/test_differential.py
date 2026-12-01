"""Differential tests: independent reference implementation vs production code (Phase 15).

Run from the repository root:  python3 -m pytest -q INDEPENDENT_REFERENCE_IMPLEMENTATION
Comparisons are EXACT (Fraction equality) wherever both sides are rational.
"""
import math
import os
import random
import sys
from fractions import Fraction

import numpy as np
import pytest

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

import refimpl as R                                    # noqa: E402
from src import lwe, exact_probability as ep, noise_distributions as nd, statistics as st  # noqa: E402

QS = list(range(2, 70)) + [97, 101, 127, 128, 251, 256, 257, 3079, 3329, 7681, 12289]


@pytest.mark.parametrize("q", QS)
def test_decoder_all_residues(q):
    for d in range(q):
        assert lwe.decode(d, q) == R.decode(d, q), (q, d)


@pytest.mark.parametrize("q", [2, 3])
def test_production_rejects_q_below_4(q):
    """Production restricts the analysis to q >= 4 (documented domain); the reference still defines it."""
    with pytest.raises(ValueError):
        ep.failure_weights_mod_q(q)
    with pytest.raises(ValueError):
        lwe.perfect_correctness_bound(q)


@pytest.mark.parametrize("q", [q for q in QS if q >= 4])
def test_threshold(q):
    assert lwe.perfect_correctness_bound(q) == R.threshold(q)
    assert R.threshold(q) == (q - 2) // 4


@pytest.mark.parametrize("q", [q for q in QS if q >= 4])
def test_failure_weights(q):
    fw = ep.failure_weights_mod_q(q)
    for s in range(q):
        assert fw[s] == R.fails(s, q), (q, s)


CASES = [(nd.cbd(1), R.cbd(1), 8, 7), (nd.cbd(1), R.cbd(1), 40, 13), (nd.cbd(2), R.cbd(2), 16, 17),
         (nd.cbd(2), R.cbd(2), 32, 31), (nd.cbd(3), R.cbd(3), 24, 29), (nd.uniform(1), R.uniform(1), 30, 11),
         (nd.uniform(2), R.uniform(2), 20, 23), (nd.uniform(3), R.uniform(3), 12, 19), (nd.cbd(2), R.cbd(2), 64, 97),
         (nd.cbd(1), R.cbd(1), 1, 5), (nd.cbd(2), R.cbd(2), 3, 4), (nd.uniform(2), R.uniform(2), 10, 4)]


@pytest.mark.parametrize("prod,ref,m,q", CASES)
def test_exact_dfr_equal(prod, ref, m, q):
    assert ep.dfr_exact(prod, m, q) == R.dfr(ref, m, q)


@pytest.mark.parametrize("prod,ref,m,q", CASES[:8])
def test_float_paths_close(prod, ref, m, q):
    ex = float(R.dfr(ref, m, q))
    v, err = ep.dfr_float(prod, m, q)
    assert abs(v - ex) <= 1e-12 * max(ex, 1e-300) + 1e-300 or abs(v - ex) <= 1e-15


def test_per_key_dp_vs_bruteforce_and_production():
    rnd = random.Random(20261201)
    for _ in range(60):
        m = rnd.randint(1, 12)
        q = rnd.choice([4, 5, 6, 7, 8, 11, 13, 16, 17])
        e = [rnd.randint(-3, 3) for _ in range(m)]
        bf = R.dfr_fixed_key_bruteforce(e, q)
        assert R.dfr_fixed_key(e, q) == bf
        assert ep.dfr_fixed_key_exact(e, q) == bf


def test_per_key_mean_equals_key_averaged():
    """E_e[DFR(e)] = DFR, checked exactly by enumerating all noise vectors (tiny case)."""
    import itertools
    e_pmf = R.cbd(1)
    m, q = 4, 7
    tot = Fraction(0)
    for vec in itertools.product(sorted(e_pmf), repeat=m):
        w = Fraction(1)
        for x in vec:
            w *= e_pmf[x]
        tot += w * R.dfr_fixed_key(vec, q)
    assert tot == R.dfr(e_pmf, m, q)


@pytest.mark.parametrize("k,n", [(0, 10), (1, 10), (5, 10), (10, 10), (3, 1000), (0, 1), (17, 250)])
def test_wilson(k, n):
    a = st.wilson(k, n); b = R.wilson(k, n)
    assert a[0] == pytest.approx(b[0], abs=1e-12) and a[1] == pytest.approx(b[1], abs=1e-12)


@pytest.mark.parametrize("k,n", [(0, 10), (1, 10), (5, 10), (10, 10), (3, 60), (0, 1)])
def test_clopper_pearson(k, n):
    a = st.clopper_pearson(k, n); b = R.clopper_pearson(k, n)
    assert a[0] == pytest.approx(b[0], abs=1e-9) and a[1] == pytest.approx(b[1], abs=1e-9)


@pytest.mark.parametrize("n", [1, 10, 1000, 10 ** 6, 10 ** 9, 10 ** 12, 10 ** 17, 10 ** 18])
def test_zero_failure(n):
    assert st.zero_failure_upper(n) == pytest.approx(R.zero_failure_upper(n), rel=1e-9, abs=0.0)


def test_dgauss_decimal_vs_production():
    sigma = 1.3
    prod = nd.discrete_gaussian(sigma, tail=1e-30)
    tau = prod.params["tau"]
    ref = R.dgauss_decimal(sigma, tau)
    pf = prod.pmf_float()
    worst = 0.0
    for i, x in enumerate(range(prod.lo, prod.lo + len(pf))):
        rel = abs(pf[i] - float(ref[x])) / float(ref[x])
        worst = max(worst, rel)
        # the float argument -x^2/(2 sigma^2) carries ~3 roundings, so exp(.) has relative error up to
        # about (3t + small) u with t = x^2/(2 sigma^2); allow (4t + 8)u
        assert rel <= (4 * x * x / (2 * sigma * sigma) + 8) * 2.0 ** -53, (x, rel)
    assert worst > 4e-16  # documents that a fixed 4u pmf error bound would be wrong (P13 finding)
    d_ref = float(R.dfr_decimal(ref, 24, 17))
    d_prod = ep.dfr_float(prod, 24, 17)[0]
    assert abs(d_ref - d_prod) <= 1e-12 * d_ref


def test_independent_mc_consistent_with_exact():
    """Different generator (Mersenne Twister) and sampler; 3-sigma binomial agreement."""
    e = R.cbd(2); m, q, n = 16, 17, 20000
    p = float(R.dfr(e, m, q))
    k = R.mc(e, m, q, n, seed=7)
    assert abs(k - n * p) <= 4 * math.sqrt(n * p * (1 - p))
