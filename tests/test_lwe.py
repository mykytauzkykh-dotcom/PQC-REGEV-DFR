import numpy as np
import pytest
from src import lwe, noise_distributions as nd
from reference.brute_force import nearest_codeword_decode, regev_pure


def test_decoder_matches_reference_exhaustively():
    for q in range(4, 400):
        for d in range(q):
            assert lwe.decode(d, q) == nearest_codeword_decode(d, q)


def test_region_lemma_exhaustive():
    for q in range(4, 1500):
        a0, b0 = lwe.correct_region_bounds(q)
        C0 = {x % q for x in range(-a0, b0 + 1)}
        assert all((lwe.decode(x, q) == 0) == (x in C0) for x in range(q))


def test_perfect_correctness_threshold_exhaustive():
    for q in range(4, 1500):
        M, h = lwe.perfect_correctness_bound(q), q // 2
        ok = lambda s: lwe.decode(s, q) == 0 and lwe.decode(s + h, q) == 1
        assert all(ok(s) for s in range(-M, M + 1))
        assert not (ok(M + 1) and ok(-M - 1))


def test_noise_free_correctness():
    rng = np.random.default_rng(0)
    zero = nd.uniform(0)
    sch = lwe.RegevScheme(16, 64, 257, zero)
    k = sch.keygen(rng)
    mu = rng.integers(0, 2, 500)
    u, v, _ = sch.encrypt(k, mu, rng)
    assert np.array_equal(sch.decrypt(k, u, v), mu)


def test_decryption_noise_identity():
    """d - mu*h == r.e (mod q): the noise does not depend on A, s or n (Theorem 3.4)."""
    rng = np.random.default_rng(1)
    for n in (4, 32):
        sch = lwe.RegevScheme(n, 50, 1031, nd.cbd(3))
        k = sch.keygen(rng)
        mu = rng.integers(0, 2, 200)
        u, v, r = sch.encrypt(k, mu, rng)
        d = (v - u @ k.s) % 1031
        assert np.array_equal((d - mu * (1031 // 2)) % 1031, (r @ k.e) % 1031)


def test_pure_reference_agrees_noise_free():
    enc, dec, _ = regev_pure(8, 20, 97, lambda r: 0, seed=3)
    for mu in (0, 1, 1, 0):
        assert dec(*enc(mu)) == mu


def test_toy_module_lwe_small_noise():
    rng = np.random.default_rng(2)
    t = lwe.ToyModuleLWE(16, 2, 3329, nd.cbd(1))
    k = t.keygen(rng)
    bits = rng.integers(0, 2, 16)
    u, v, _ = t.encrypt(k, bits, rng)
    assert np.array_equal(t.decrypt(k, u, v), bits)


def test_invalid_parameters():
    with pytest.raises(ValueError):
        lwe.RegevScheme(0, 10, 257, nd.cbd(1))
    with pytest.raises(ValueError):
        lwe.RegevScheme(4, 10, 3, nd.cbd(1))
