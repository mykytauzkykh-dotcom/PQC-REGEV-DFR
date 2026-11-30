import random
import pytest
from src import ntt, polynomial_arithmetic as pa
from reference.brute_force import negacyclic_reference


@pytest.mark.parametrize("q,n", [(17, 8), (97, 16), (7681, 256), (12289, 1024)])
def test_negacyclic_ntt_vs_schoolbook_and_reference(q, n):
    r = random.Random(q * n)
    for _ in range(3 if n >= 1024 else 10):
        a = [r.randrange(q) for _ in range(n)]
        b = [r.randrange(q) for _ in range(n)]
        c = ntt.negacyclic_mul_ntt(a, b, q)
        assert c == negacyclic_reference(a, b, q)
        if n <= 256:
            assert c == pa.negacyclic_mul_schoolbook(a, b, q)


@pytest.mark.parametrize("q,n", [(17, 16), (257, 256), (3329, 256), (7681, 512)])
def test_cyclic_ntt_and_inverse(q, n):
    r = random.Random(1)
    a = [r.randrange(q) for _ in range(n)]
    w = ntt.primitive_root_of_unity(n, q)
    assert ntt.intt(ntt.ntt(a, q, w), q, w) == a
    b = [r.randrange(q) for _ in range(n)]
    assert ntt.cyclic_mul_ntt(a, b, q) == pa.cyclic_mul_schoolbook(a, b, q)


def test_exhaustive_tiny_ring():
    q, n = 5, 2          # all 625 pairs in Z_5[X]/(X^2+1); 4 | q-1
    from itertools import product
    for a in product(range(q), repeat=n):
        for b in product(range(q), repeat=n):
            assert ntt.negacyclic_mul_ntt(list(a), list(b), q) == negacyclic_reference(list(a), list(b), q)


def test_incomplete_ntt_3329():
    r = random.Random(2)
    for _ in range(5):
        a = [r.randrange(3329) for _ in range(256)]
        b = [r.randrange(3329) for _ in range(256)]
        assert ntt.incomplete_mul(a, b) == negacyclic_reference(a, b, 3329)
        assert ntt.incomplete_intt(ntt.incomplete_ntt(a)) == a
    assert not ntt.roots_exist(256, 3329, negacyclic=True)
    with pytest.raises(ValueError):
        ntt.negacyclic_mul_ntt([0] * 256, [0] * 256, 3329)


def test_invalid_length():
    with pytest.raises(ValueError):
        ntt.ntt([1, 2, 3], 17, 2)
