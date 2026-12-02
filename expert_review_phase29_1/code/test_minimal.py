"""Minimal checks for a reviewer: python -m pytest -q   (needs numpy, scipy)."""
import itertools, math
from fractions import Fraction
from src import exact_probability as ep, noise_distributions as nd, certified as C, perkey as PK, lwe

def test_region_table():
    for q in range(4, 500):
        k, r = divmod(q, 4)
        assert lwe.correct_region_bounds(q) == {0: (k-1, k-1), 1: (k, k-1), 2: (k, k), 3: (k, k)}[r]

def test_threshold():
    for q in (17, 97, 257):
        M = (q - 2) // 4
        assert ep.dfr_exact(nd.cbd(2), M // 2, q) == 0 and ep.dfr_exact(nd.cbd(2), M // 2 + 1, q) > 0

def test_exact_dfr_bruteforce():
    law, m, q = nd.cbd(1), 4, 7
    p = law.pmf_fraction(); h = q // 2; tot = Fraction(0)
    for ev in itertools.product(sorted(p), repeat=m):
        w = math.prod(p[x] for x in ev)
        for mask in range(1 << m):
            s = sum(ev[i] for i in range(m) if mask >> i & 1)
            for mu in (0, 1):
                tot += w * Fraction(int(lwe.decode((mu * h + s) % q, q) != mu), 2 * (1 << m))
    assert tot == ep.dfr_exact(law, m, q)

def test_interval_certificate():
    ex = ep.dfr_exact(nd.cbd(2), 64, 97)
    iv = C.interval_dfr(nd.cbd(2), 64, 97)
    assert iv["lower"] <= ex <= iv["upper"]

def test_perkey_law_mean_equals_dfr():
    e, m, q = nd.cbd(2), 40, 37
    v, w = PK.perkey_law(e, m, q)
    assert abs((v * w).sum() / w.sum() - float(ep.dfr_exact(e, m, q))) < 1e-12 * float(ep.dfr_exact(e, m, q))
