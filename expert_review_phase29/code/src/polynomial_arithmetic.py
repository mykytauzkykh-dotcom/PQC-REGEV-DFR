"""Polynomial arithmetic over Z_q (schoolbook reference algorithms).

Educational and research implementation. Not intended for production cryptographic use.
"""
from __future__ import annotations

from typing import List, Sequence


def _check(a: Sequence[int], b: Sequence[int]) -> int:
    if len(a) != len(b) or len(a) == 0:
        raise ValueError("polynomials must have the same positive length")
    return len(a)


def poly_add(a: Sequence[int], b: Sequence[int], q: int) -> List[int]:
    _check(a, b)
    return [(x + y) % q for x, y in zip(a, b)]


def poly_sub(a: Sequence[int], b: Sequence[int], q: int) -> List[int]:
    _check(a, b)
    return [(x - y) % q for x, y in zip(a, b)]


def full_product(a: Sequence[int], b: Sequence[int], q: int) -> List[int]:
    """Product in Z_q[X] (no reduction), length len(a)+len(b)-1."""
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] += x * y
    return [c % q for c in out]


def cyclic_mul_schoolbook(a: Sequence[int], b: Sequence[int], q: int) -> List[int]:
    """Product in Z_q[X]/(X^n - 1)."""
    n = _check(a, b)
    c = [0] * n
    for i in range(n):
        ai = a[i]
        if ai:
            for j in range(n):
                c[(i + j) % n] += ai * b[j]
    return [x % q for x in c]


def negacyclic_mul_schoolbook(a: Sequence[int], b: Sequence[int], q: int) -> List[int]:
    """Product in Z_q[X]/(X^n + 1)."""
    n = _check(a, b)
    c = [0] * n
    for i in range(n):
        ai = a[i]
        if ai:
            for j in range(n):
                k = i + j
                if k < n:
                    c[k] += ai * b[j]
                else:
                    c[k - n] -= ai * b[j]
    return [x % q for x in c]
