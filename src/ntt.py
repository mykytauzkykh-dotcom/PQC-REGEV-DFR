"""Number Theoretic Transform (NTT) over Z_q.

* ntt / intt                    : full length-n cyclic NTT (needs a primitive n-th root of unity, n | q-1)
* cyclic_mul_ntt                : product in Z_q[X]/(X^n - 1)
* negacyclic_mul_ntt            : product in Z_q[X]/(X^n + 1) via the psi-twist (needs a primitive 2n-th root)
* incomplete_ntt / ..._mul      : "Kyber-style" transform for q = 3329, n = 256, where only 256-th roots
                                  of unity exist; it splits X^256+1 into 128 quadratic factors
                                  X^2 - zeta^(2 br7(i) + 1), zeta = 17.  This is written from the
                                  mathematics and checked against schoolbook multiplication only.
                                  NO claim of FIPS 203 conformance is made (no official test vectors used).

Educational and research implementation. Not intended for production cryptographic use.
"""
from __future__ import annotations

from typing import List, Sequence

from .modular_arithmetic import bit_reverse, is_prime, multiplicative_order, primitive_root_of_unity


def _is_pow2(n: int) -> bool:
    return n >= 1 and n & (n - 1) == 0


def ntt(a: Sequence[int], q: int, omega: int) -> List[int]:
    """Iterative radix-2 Cooley-Tukey NTT: A_k = sum_j a_j omega^(jk) mod q."""
    n = len(a)
    if not _is_pow2(n):
        raise ValueError("length must be a power of two")
    if pow(omega, n, q) != 1 or (n > 1 and pow(omega, n // 2, q) == 1):
        raise ValueError("omega must be a primitive n-th root of unity")
    bits = n.bit_length() - 1
    A = [a[bit_reverse(i, bits)] % q for i in range(n)]
    length = 2
    while length <= n:
        wl = pow(omega, n // length, q)
        half = length // 2
        for start in range(0, n, length):
            w = 1
            for k in range(start, start + half):
                u, v = A[k], A[k + half] * w % q
                A[k], A[k + half] = (u + v) % q, (u - v) % q
                w = w * wl % q
        length <<= 1
    return A


def intt(A: Sequence[int], q: int, omega: int) -> List[int]:
    n = len(A)
    a = ntt(A, q, pow(omega, -1, q))
    ninv = pow(n, -1, q)
    return [x * ninv % q for x in a]


def cyclic_mul_ntt(a: Sequence[int], b: Sequence[int], q: int) -> List[int]:
    n = len(a)
    w = primitive_root_of_unity(n, q)
    return intt([x * y % q for x, y in zip(ntt(a, q, w), ntt(b, q, w))], q, w)


def negacyclic_mul_ntt(a: Sequence[int], b: Sequence[int], q: int) -> List[int]:
    """Uses psi with psi^2 = omega, psi^n = -1: twist a_j -> a_j psi^j turns X^n+1 into X^n-1."""
    n = len(a)
    psi = primitive_root_of_unity(2 * n, q)
    w = psi * psi % q
    pw = [pow(psi, j, q) for j in range(n)]
    at = [a[j] * pw[j] % q for j in range(n)]
    bt = [b[j] * pw[j] % q for j in range(n)]
    c = intt([x * y % q for x, y in zip(ntt(at, q, w), ntt(bt, q, w))], q, w)
    pinv = pow(psi, -1, q)
    return [c[j] * pow(pinv, j, q) % q for j in range(n)]


def roots_exist(n: int, q: int, negacyclic: bool) -> bool:
    """Whether a full (cyclic/negacyclic) NTT of length n exists mod prime q."""
    need = 2 * n if negacyclic else n
    return is_prime(q) and (q - 1) % need == 0


# ----------------------------------------------------------------- incomplete (Kyber-style) NTT
KQ, KN, KZETA = 3329, 256, 17


def _zetas() -> List[int]:
    assert multiplicative_order(KZETA, KQ) == 256
    return [pow(KZETA, bit_reverse(i, 7), KQ) for i in range(128)]


def incomplete_ntt(f: Sequence[int]) -> List[int]:
    """7 layers of Cooley-Tukey butterflies; output = 128 degree-1 residues (pairs of coefficients)."""
    if len(f) != KN:
        raise ValueError("length must be 256")
    z = _zetas()
    a = [x % KQ for x in f]
    k = 1
    length = 128
    while length >= 2:
        for start in range(0, KN, 2 * length):
            zeta = z[k]
            k += 1
            for j in range(start, start + length):
                t = zeta * a[j + length] % KQ
                a[j + length] = (a[j] - t) % KQ
                a[j] = (a[j] + t) % KQ
        length //= 2
    return a


def incomplete_intt(a: Sequence[int]) -> List[int]:
    z = _zetas()
    f = [x % KQ for x in a]
    k = 127
    length = 2
    while length <= 128:
        for start in range(0, KN, 2 * length):
            zeta = z[k]
            k -= 1
            for j in range(start, start + length):
                t = f[j]
                f[j] = (t + f[j + length]) % KQ
                f[j + length] = zeta * (f[j + length] - t) % KQ
        length *= 2
    inv128 = pow(128, -1, KQ)
    return [x * inv128 % KQ for x in f]


def incomplete_basemul(a: Sequence[int], b: Sequence[int]) -> List[int]:
    """Pointwise product of 128 pairs modulo X^2 - gamma_i, gamma_i = zeta^(2 br7(i) + 1)."""
    c = [0] * KN
    for i in range(128):
        g = pow(KZETA, 2 * bit_reverse(i, 7) + 1, KQ)
        a0, a1, b0, b1 = a[2 * i], a[2 * i + 1], b[2 * i], b[2 * i + 1]
        c[2 * i] = (a0 * b0 + a1 * b1 * g) % KQ
        c[2 * i + 1] = (a0 * b1 + a1 * b0) % KQ
    return c


def incomplete_mul(f: Sequence[int], g: Sequence[int]) -> List[int]:
    return incomplete_intt(incomplete_basemul(incomplete_ntt(f), incomplete_ntt(g)))
