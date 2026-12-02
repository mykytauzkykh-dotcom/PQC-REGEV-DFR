"""Phase-24 regression tests: corrected remark after Theorem 4, hypotheses of Lemma 6 / Prop. 10, Prop. 11 containment,
agreement of the production code with the second reference implementation (REFERENCE_V2/ref2.py)."""
import sys, math
from fractions import Fraction
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[0]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "REFERENCE_V2"))
import ref2
from src import lwe, exact_probability as ep
from src.noise_distributions import Distribution


def test_minus_Mstar_plus_one_attainable_does_not_imply_failure_for_q_1_mod_4():
    law = {-1: Fraction(1, 2), 0: Fraction(1, 2)}
    assert ref2.dfr(law, 1, 5) == 0          # S = -1 = -(M*+1) attainable, yet DFR = 0


@pytest.mark.parametrize("q", [6, 7, 8, 13, 17, 21])
def test_plus_Mstar_plus_one_attainable_implies_failure(q):
    M = (q - 2) // 4
    law = {0: Fraction(1, 2), M + 1: Fraction(1, 2)}   # asymmetric, sparse
    assert ref2.dfr(law, 1, q) > 0


@pytest.mark.parametrize("q", range(4, 400))
def test_bound_containment_general_proof(q):
    h = q // 2; c = q - h; a0 = -(-c // 2) - 1; b0 = -(-h // 2) - 1
    C0 = lambda x: (x % q) in {y % q for y in range(-a0, b0 + 1)}
    fails = [s for s in range(-3 * q, 3 * q + 1) if C0(s + h)]
    assert min(s for s in fails if s > 0) == c // 2 + 1
    assert max(s for s in fails if s < 0) == -(h // 2) - 1


@pytest.mark.parametrize("q", range(4, 200))
def test_decoder_production_vs_ref2(q):
    for d in range(q):
        assert lwe.decode(d, q) == ref2.dec(d, q, ties=1)


@pytest.mark.parametrize("q,m", [(5, 3), (6, 4), (9, 3), (12, 4)])
def test_exact_dfr_production_vs_ref2_cbd1(q, m):
    from src import noise_distributions as nd
    e = nd.cbd(1)
    law = {k: v for k, v in e.pmf_fraction().items() if v}
    assert ep.dfr_exact(e, m, q) == ref2.dfr(law, m, q)
