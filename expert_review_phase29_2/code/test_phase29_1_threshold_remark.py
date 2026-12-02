"""P29-01 regression tests: the remark after Theorem 4 / docstring of lwe.perfectly_correct.
Exact brute force over (e, r, mu) via REFERENCE_V2/ref2.py; symmetric, asymmetric, sparse and degenerate laws."""
import sys
from fractions import Fraction as F
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[0]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "REFERENCE_V2"))
import ref2
from src import lwe

QS = list(range(4, 31))


def mstar(q):
    return (q - 2) // 4


@pytest.mark.parametrize("q", QS)
def test_minus_mstar_plus_one_fails_iff_q_not_1_mod_4(q):
    law = {-(mstar(q) + 1): F(1, 2), 0: F(1, 2)}          # asymmetric two-point law, m = 1
    dfr = ref2.dfr(law, 1, q)
    assert (dfr > 0) == (q % 4 != 1)
    assert lwe.perfectly_correct(list(law), 1, q) == (dfr == 0)


@pytest.mark.parametrize("q", QS)
def test_plus_mstar_plus_one_always_fails(q):
    law = {0: F(1, 2), mstar(q) + 1: F(1, 2)}
    assert ref2.dfr(law, 1, q) > 0
    assert lwe.perfectly_correct(list(law), 1, q) is False


@pytest.mark.parametrize("q", [5, 9, 13, 17, 21, 25, 29])
def test_q_1_mod_4_minus_value_reached_only_as_sum(q):
    # -(M*+1) reached as a sum of several smaller negative values (m > 1), still no failure when every attainable
    # value lies in [-(M*+1), M*]
    M = mstar(q)
    if M == 0:
        law, m = {-1: F(1, 3), 0: F(2, 3)}, 1
    else:
        law, m = {-1: F(1, 2), 0: F(1, 2)}, M + 1
    assert ref2.dfr(law, m, q) == 0
    assert lwe.perfectly_correct(list(law), m, q) is True


LAWS = {
    "cbd1": {-1: F(1, 4), 0: F(1, 2), 1: F(1, 4)},
    "asym": {-1: F(1, 3), 0: F(1, 3), 2: F(1, 3)},
    "sparse": {-2: F(1, 3), 0: F(1, 3), 2: F(1, 3)},
    "degenerate": {0: F(1)},
    "minus_only": {-1: F(1, 2), 0: F(1, 2)},
    "plus_only": {0: F(1, 2), 1: F(1, 2)},
}


@pytest.mark.parametrize("name", sorted(LAWS))
@pytest.mark.parametrize("q", [4, 5, 6, 7, 8, 9, 10, 11, 12, 13])
@pytest.mark.parametrize("m", [1, 2, 3])
def test_perfectly_correct_matches_brute_force(name, q, m):
    law = LAWS[name]
    assert lwe.perfectly_correct(list(law), m, q) == (ref2.dfr(law, m, q) == 0)
