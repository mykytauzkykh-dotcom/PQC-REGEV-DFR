"""Modular arithmetic helpers.  Educational and research implementation. Not intended for production cryptographic use."""
from __future__ import annotations


def check_modulus(q: int, minimum: int = 2) -> int:
    """Validate a modulus and return it as int."""
    if not isinstance(q, int) or isinstance(q, bool):
        raise TypeError("q must be an int")
    if q < minimum:
        raise ValueError(f"q must be >= {minimum}")
    return q


def centered(x: int, q: int) -> int:
    """Representative of x mod q in the interval (-ceil(q/2), floor(q/2)]."""
    r = x % q
    return r - q if r > q // 2 else r


def cdist(x: int, q: int) -> int:
    """Distance |x|_q from x to the nearest multiple of q."""
    r = x % q
    return min(r, q - r)


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    f = 3
    while f * f <= n:
        if n % f == 0:
            return False
        f += 2
    return True


def mod_inverse(a: int, q: int) -> int:
    """Inverse of a modulo q (raises ValueError if it does not exist)."""
    return pow(a, -1, q)


def multiplicative_order(g: int, q: int) -> int:
    g %= q
    if g == 0:
        raise ValueError("0 has no multiplicative order")
    k, x = 1, g
    while x != 1:
        x = x * g % q
        k += 1
        if k > q:
            raise ValueError("g is not invertible mod q")
    return k


def primitive_root_of_unity(order: int, q: int) -> int:
    """Smallest element of multiplicative order exactly `order` in Z_q (q prime).

    Raises ValueError when `order` does not divide q-1 (no such root exists)."""
    if not is_prime(q):
        raise ValueError("q must be prime")
    if (q - 1) % order:
        raise ValueError(f"no primitive {order}-th root of unity mod {q}: {order} does not divide {q-1}")
    for g in range(2, q):
        w = pow(g, (q - 1) // order, q)
        if multiplicative_order(w, q) == order:
            return w
    raise ValueError("not found")  # pragma: no cover


def bit_reverse(x: int, bits: int) -> int:
    r = 0
    for _ in range(bits):
        r = (r << 1) | (x & 1)
        x >>= 1
    return r
