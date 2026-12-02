"""Toy LWE encryption schemes.

Regev's one-bit public-key encryption [Regev 2009, Sec. 5] with subset-sum randomness, and a toy
Module-LWE scheme used only for the educational bridge to ML-KEM (E9).

Educational and research implementation. Not intended for production cryptographic use.
All randomness comes from seeded research PRNGs (numpy PCG64), which are NOT cryptographically secure.
Toy parameters used in this project provide NO security.
"""
from __future__ import annotations

import math

from dataclasses import dataclass
from typing import Tuple

import numpy as np

from .modular_arithmetic import check_modulus, cdist
from .noise_distributions import Distribution

WARNING = "Educational and research implementation. Not intended for production cryptographic use."


# --------------------------------------------------------------------------- decoder (Definition 3.2)
def decode(d: int, q: int) -> int:
    """Return 0 iff d is strictly closer (mod q) to 0 than to h = floor(q/2); ties decode to 1."""
    h = q // 2
    return 0 if cdist(d, q) < cdist(d - h, q) else 1


def decode_array(d: np.ndarray, q: int) -> np.ndarray:
    h = q // 2
    r0 = np.mod(d, q)
    dist0 = np.minimum(r0, q - r0)
    r1 = np.mod(d - h, q)
    dist1 = np.minimum(r1, q - r1)
    return (dist0 >= dist1).astype(np.int64)


def correct_region_bounds(q: int) -> Tuple[int, int]:
    """(a0, b0) with Dec(x)=0  <=>  x mod q in {-a0,...,b0}  (Lemma 3.3)."""
    check_modulus(q, 4)
    h = q // 2
    c = q - h
    return (-(-c // 2) - 1, -(-h // 2) - 1)


def perfect_correctness_bound(q: int) -> int:
    """M* = ceil(floor(q/2)/2) - 1 = floor((q-2)/4)  (Theorem 3.5)."""
    check_modulus(q, 4)
    return (q - 2) // 4


def perfectly_correct(support, m: int, q: int) -> bool:
    """Exact test of perfect correctness for an arbitrary finite noise support (P13-06).

    `support` must be the set of values that e_i takes with POSITIVE probability (Phase 29.3 clarification): every value
    listed is treated as attainable, and since r_i is uniform on {0, 1}, every enumerated sum is then attained with positive
    probability, so the answer is exact; listing a zero-probability value can only turn True into False.

    Theorem 4 of the manuscript ("Theorem 3.5" in Phase-13 drafts) gives: support within [-B, B] with mB <= M* ==> perfect
    correctness (sufficient condition), and the
    converse holds when the positive-probability support of e is the full integer interval [-B, B], or more generally
    whenever +(M*+1) is an attainable value of S = sum_i r_i e_i.  Attainability of -(M*+1) is NOT sufficient in general:
    it implies a failure for q mod 4 in {0, 2, 3}, but for q = 1 (mod 4) we have -(M*+1) = -a0 in C0 and -a0 + h = b0 + 1
    outside C0, so S = -(M*+1) decodes correctly for both messages (counterexample: support {-1, 0}, m = 1, q = 5 gives
    DFR = 0; corrected in Phase 29.1 after the Phase-24 audit).  For other supports (e.g. {-4,0,4} with q = 4) the converse
    FAILS; this function decides the question exactly by enumerating the attainable residues of
    sum_i r_i e_i mod q (r_i in {0,1}).  Degenerate noise {0} is perfectly correct for every m, q."""
    check_modulus(q, 4)
    if not isinstance(m, int) or isinstance(m, bool) or m < 1:
        raise ValueError("m must be an int >= 1")           # P18-05: m < 0 used to return True vacuously
    vals = list(support)
    if not vals:
        raise ValueError("empty support")
    sup = set()
    for x in vals:
        if isinstance(x, bool) or not isinstance(x, (int, np.integer)):
            if isinstance(x, float) and math.isfinite(x) and x.is_integer():
                x = int(x)
            else:
                raise ValueError(f"support values must be integers, got {x!r}")   # 1.5 was silently truncated
        sup.add(int(x))
    sup = sorted(sup)
    h = q // 2
    reach = {0}
    for _ in range(m):
        new = set(reach)
        for s in reach:
            for e in sup:
                new.add((s + e) % q)
        if new == reach:
            break
        reach = new
    return all(decode(s, q) == 0 and decode(s + h, q) == 1 for s in reach)


# --------------------------------------------------------------------------- Regev scheme
@dataclass
class RegevKeys:
    A: np.ndarray      # m x n
    s: np.ndarray      # n
    e: np.ndarray      # m
    b: np.ndarray      # m


class RegevScheme:
    """Regev's one-bit scheme. Educational; not secure at the parameters used here."""

    def __init__(self, n: int, m: int, q: int, chi: Distribution):
        if n < 1 or m < 1:
            raise ValueError("n and m must be positive")
        check_modulus(q, 4)
        if q > 2 ** 20:
            raise ValueError("q too large for int64 toy arithmetic")
        self.n, self.m, self.q, self.chi = n, m, q, chi

    def keygen(self, rng: np.random.Generator) -> RegevKeys:
        A = rng.integers(0, self.q, size=(self.m, self.n), dtype=np.int64)
        s = rng.integers(0, self.q, size=self.n, dtype=np.int64)
        e = self.chi.sample(self.m, rng).astype(np.int64)
        b = (A @ s + e) % self.q
        return RegevKeys(A, s, e, b)

    def encrypt(self, keys: RegevKeys, mu: np.ndarray, rng: np.random.Generator):
        """Encrypt a batch of bits mu (shape (k,)). Returns (u, v) with u shape (k, n)."""
        mu = np.asarray(mu, dtype=np.int64)
        if np.any((mu != 0) & (mu != 1)):
            raise ValueError("messages must be bits")
        r = rng.integers(0, 2, size=(mu.shape[0], self.m), dtype=np.int64)
        u = (r @ keys.A) % self.q
        v = (r @ keys.b + mu * (self.q // 2)) % self.q
        return u, v, r

    def decrypt(self, keys: RegevKeys, u: np.ndarray, v: np.ndarray) -> np.ndarray:
        d = (v - u @ keys.s) % self.q
        return decode_array(d, self.q)


# --------------------------------------------------------------------------- toy Module-LWE (E9 only)
class ToyModuleLWE:
    """Toy Module-LWE PKE over R_q = Z_q[X]/(X^N+1), rank k, LP-style structure.

    For illustration of the scalar -> polynomial -> module transition only.  It is NOT ML-KEM:
    no compression, no hashing/FO transform, no encoding as in FIPS 203."""

    def __init__(self, N: int, k: int, q: int, chi: Distribution):
        from .polynomial_arithmetic import negacyclic_mul_schoolbook
        self.N, self.k, self.q, self.chi = N, k, q, chi
        self._mul = negacyclic_mul_schoolbook

    def _small(self, rng, shape):
        return self.chi.sample(int(np.prod(shape)), rng).astype(np.int64).reshape(shape)

    def _matvec(self, M, v):  # M: (k,k,N), v: (k,N)
        out = np.zeros((M.shape[0], self.N), dtype=np.int64)
        for i in range(M.shape[0]):
            for j in range(M.shape[1]):
                out[i] = (out[i] + np.array(self._mul(list(M[i, j]), list(v[j]), self.q))) % self.q
        return out

    def keygen(self, rng):
        A = rng.integers(0, self.q, size=(self.k, self.k, self.N), dtype=np.int64)
        s = self._small(rng, (self.k, self.N))
        e = self._small(rng, (self.k, self.N))
        t = (self._matvec(A, s) + e) % self.q
        return {"A": A, "s": s, "e": e, "t": t}

    def encrypt(self, pk, bits, rng):
        bits = np.asarray(bits, dtype=np.int64)
        At = np.transpose(pk["A"], (1, 0, 2))
        r = self._small(rng, (self.k, self.N))
        e1 = self._small(rng, (self.k, self.N))
        e2 = self._small(rng, (self.N,))
        u = (self._matvec(At, r) + e1) % self.q
        v = e2.copy()
        for j in range(self.k):
            v = (v + np.array(self._mul(list(pk["t"][j]), list(r[j]), self.q))) % self.q
        v = (v + bits * (self.q // 2)) % self.q
        return u, v, {"r": r, "e1": e1, "e2": e2}

    def decrypt(self, sk, u, v):
        w = v.copy()
        for j in range(self.k):
            w = (w - np.array(self._mul(list(sk["s"][j]), list(u[j]), self.q))) % self.q
        return decode_array(w, self.q)
