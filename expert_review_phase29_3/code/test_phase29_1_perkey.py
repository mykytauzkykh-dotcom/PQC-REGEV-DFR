"""P29-02 regression tests: rigorous bounds on P0 = P(DFR(e) = 0) (phase29_1/perkey_certify.py) against brute force."""
import itertools, sys
from fractions import Fraction as F
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[0]
for p in (ROOT, ROOT / "REFERENCE_V2", ROOT / "phase21", ROOT / "phase29_1"):
    sys.path.insert(0, str(p))
import ref2
import perkey_certify as PC
from src import noise_distributions as nd
from src.noise_distributions import Distribution

SPARSE = Distribution("sparse", -2, (1, 0, 1, 0, 1), 3, params={})
CASES = [(nd.cbd(1), 4, 7), (nd.cbd(1), 5, 6), (nd.cbd(1), 6, 13), (nd.cbd(2), 3, 9), (nd.cbd(2), 4, 17),
         (nd.uniform(1), 5, 8), (nd.uniform(2), 3, 13), (SPARSE, 5, 10), (nd.cbd(3), 2, 11)]


def brute_P0(e, m, q):
    law = {k: v for k, v in e.pmf_fraction().items() if v}
    P0 = F(0)
    for key in itertools.product(law, repeat=m):
        w = F(1)
        for x in key:
            w *= law[x]
        if ref2.dfr_key(list(key), q) == 0:
            P0 += w
    return P0


@pytest.mark.parametrize("e,m,q", CASES, ids=[f"{c[0].name}-{c[1]}-{c[2]}" for c in CASES])
def test_bounds_contain_brute_force(e, m, q):
    c = PC.certify(e, m, q)
    P0 = brute_P0(e, m, q)
    assert c["P0_lo"] <= P0 <= c["P0_hi"]
    assert c["P0_hi"] - c["P0_lo"] <= F(1, 10 ** 12)                 # bounds are informative
    assert c["total_mass_lo"] <= 1 <= c["total_mass_hi"]
    assert c["float_mask_mismatches"] == 0
    if c["exact"] is not None:
        assert c["exact"] == P0


def test_zero_mass_is_not_trivially_one_or_zero():
    c = PC.certify(nd.cbd(1), 6, 13)
    assert 0 < c["P0_lo"] and c["P0_hi"] < 1


def test_power_bounds_are_monotone():
    lo, hi = F(9, 10) - F(1, 10 ** 15), F(9, 10) + F(1, 10 ** 15)
    L, H = PC.dyadic(lo, 200, False) ** 50, PC.dyadic(hi, 200, True) ** 50
    assert L <= F(9, 10) ** 50 <= H


@pytest.mark.parametrize("e,m,q", [(nd.cbd(1), 64, 130), (nd.uniform(1), 128, 130), (SPARSE, 64, 130)],
                         ids=["cbd1-64-130", "u1-128-130", "sparse-64-130"])
def test_float_rounding_is_covered_by_the_bound(e, m, q):
    """Large m: binomial coefficients exceed 2^53, so the float sum is NOT exact; the exact P0 (integer sign counts,
    one non-zero class) must still lie inside the rigorous bounds, and must not coincide with both of them."""
    c = PC.certify(e, m, q)
    assert c["exact"] is not None
    assert c["P0_lo"] <= c["exact"] <= c["P0_hi"]
    assert c["P0_lo"] < c["exact"] or c["exact"] < c["P0_hi"]
