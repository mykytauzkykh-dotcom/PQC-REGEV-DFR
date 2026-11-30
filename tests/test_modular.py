import pytest
from src.modular_arithmetic import centered, cdist, is_prime, primitive_root_of_unity, multiplicative_order, check_modulus
from tests.proptest import for_all


def test_centered_and_cdist_properties():
    for_all(lambda r: (r.randint(-10**6, 10**6), r.randint(2, 5000)),
            lambda x, q: (centered(x, q) - x) % q == 0 and -q / 2 < centered(x, q) <= q / 2
            and cdist(x, q) == abs(centered(x, q)))


def test_primes_and_roots():
    assert [p for p in range(30) if is_prime(p)] == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
    assert multiplicative_order(17, 3329) == 256
    w = primitive_root_of_unity(512, 7681)
    assert pow(w, 512, 7681) == 1 and pow(w, 256, 7681) != 1
    with pytest.raises(ValueError):
        primitive_root_of_unity(512, 3329)


def test_bad_modulus():
    with pytest.raises(ValueError):
        check_modulus(1)
    with pytest.raises(TypeError):
        check_modulus(2.5)
