"""Exact and error-bounded computation of decryption-failure probabilities (DFR).

Key-averaged DFR of Regev's scheme (Theorem 3.6):
    DFR = 1/2 P(S mod q not in C0) + 1/2 P((S+h) mod q in C0),  S = sum_i r_i e_i,
with C0 = {-a0..b0} the decoding region of 0 (Lemma 3.3).  The distribution of S is the m-fold
convolution of the per-term law X = r*e.

Exact path: integer weights + Python big integers -> fractions.Fraction.
Float path: float64 convolution of non-negative arrays (relative error <= (number of additions)*u,
see Lemma 3.9), used for irrational (Gaussian) noise and for large m.

Educational and research implementation. Not intended for production cryptographic use.
"""
from __future__ import annotations

from fractions import Fraction
from typing import List, Sequence, Tuple

import numpy as np

from .lwe import correct_region_bounds
from .modular_arithmetic import check_modulus
from .noise_distributions import Distribution, per_term, validate_distribution, check_m


# --------------------------------------------------------------------------- failure weights
def failure_weights_mod_q(q: int) -> List[Fraction]:
    """w[x] for x in 0..q-1: probability (over mu uniform) that decryption fails when S = x mod q."""
    a0, b0 = correct_region_bounds(q)
    h = q // 2
    C0 = {y % q for y in range(-a0, b0 + 1)}
    w = []
    for x in range(q):
        f0 = 0 if x in C0 else 1            # mu = 0 fails iff x not in C0
        f1 = 1 if (x + h) % q in C0 else 0  # mu = 1 fails iff x+h in C0
        w.append(Fraction(f0 + f1, 2))
    return w


def failure_weight(s: int, q: int, _cache={}) -> Fraction:
    if q not in _cache:
        _cache[q] = failure_weights_mod_q(q)
    return _cache[q][s % q]


# --------------------------------------------------------------------------- exact convolution
def _convolve_int(a: Sequence[int], b: Sequence[int]) -> List[int]:
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                if y:
                    out[i + j] += x * y
    return out


_EXACT_CACHE: dict = {}


def sum_distribution_exact(X: Distribution, m: int) -> Tuple[int, List[int], int]:
    """Exact law of S = X_1+...+X_m: returns (lo, integer weights, denominator).  Results are cached
    by (support, weights, denominator, m) because the law of S does not depend on q."""
    key = (X.lo, tuple(X.weights), X.denominator, m)
    if key in _EXACT_CACHE:
        return _EXACT_CACHE[key]
    _EXACT_CACHE[key] = _sum_distribution_exact(X, m)
    return _EXACT_CACHE[key]


def _sum_distribution_exact(X: Distribution, m: int) -> Tuple[int, List[int], int]:
    if not X.exact:
        raise ValueError("exact path needs an exact distribution")
    if m < 1:
        raise ValueError("m must be >= 1")
    # binary exponentiation of the generating polynomial
    result, rlo = [1], 0
    base, blo = list(X.weights), X.lo
    k = m
    while k:
        if k & 1:
            result, rlo = _convolve_int(result, base), rlo + blo
        k >>= 1
        if k:
            base, blo = _convolve_int(base, base), 2 * blo
    return rlo, result, X.denominator ** m


def dfr_exact(e: Distribution, m: int, q: int) -> Fraction:
    """Exact key-averaged DFR of Regev's scheme as a Fraction."""
    check_modulus(q, 4)
    validate_distribution(e); check_m(m)
    lo, w, den = sum_distribution_exact(per_term(e), m)
    fw = failure_weights_mod_q(q)
    num2 = 0  # numerator over 2*den
    for i, c in enumerate(w):
        if c:
            f = fw[(lo + i) % q]
            num2 += c * int(f * 2)
    return Fraction(num2, 2 * den)


# --------------------------------------------------------------------------- float path
def sum_distribution_float(X: Distribution, m: int) -> Tuple[int, np.ndarray]:
    """float64 law of S by repeated squaring with np.convolve (non-negative arrays only)."""
    p = X.pmf_float()
    result, rlo = np.array([1.0]), 0
    base, blo = p, X.lo
    k = m
    while k:
        if k & 1:
            result, rlo = np.convolve(result, base), rlo + blo
        k >>= 1
        if k:
            base, blo = np.convolve(base, base), 2 * blo
    return rlo, result


def dfr_float(e: Distribution, m: int, q: int) -> Tuple[float, float]:
    """(DFR estimate, additive error bound) using the float path.

    Phase 13 (P13-01/P13-07): the Phase-4 bound 2*ceil(log2 m)*len*u had no valid derivation (it ignored
    that squaring doubles relative errors, the input-pmf error and underflow).  The bound is now taken
    from ``certified.float_dfr_certified`` (corrected recurrence (1+e_c)=(1+e_a)(1+e_b)(1+gamma_n), measured
    pmf error for Gaussian laws, underflow term, truncation m*trunc_mass).  It is rigorous under the stated
    IEEE-754 / direct-convolution assumptions.  For a bound that needs no floating-point assumptions use
    ``certified.interval_dfr``.  The legacy value is available as ``dfr_float_legacy_bound``."""
    check_modulus(q, 4)
    validate_distribution(e); check_m(m)
    from .certified import float_dfr_certified
    c = float_dfr_certified(e, m, q)
    val = c["value"]
    err = max(c["upper"] - val, val - c["lower"])
    return val, err


def dfr_float_legacy_bound(e: Distribution, m: int, q: int) -> Tuple[float, float]:
    """Phase-4 formula, kept only for comparison (NOT a valid rigorous bound; see P13-01)."""
    check_modulus(q, 4)
    lo, p = sum_distribution_float(per_term(e), m)
    fw = np.array([float(x) for x in failure_weights_mod_q(q)])
    idx = (np.arange(len(p)) + lo) % q
    val = float(np.sum(p * fw[idx]))
    u = np.finfo(float).eps / 2
    levels = 2 * int(np.ceil(np.log2(max(m, 2)))) + 1
    round_rel = levels * len(p) * u * 2
    err = m * e.trunc_mass + round_rel * max(val, 0.0) + 1e-300
    return val, err


# --------------------------------------------------------------------------- per-key DFR
def dfr_fixed_key_float(e_vec: Sequence[int], q: int) -> float:
    """DFR conditional on the key's error vector e (probability over r ~ U{0,1}^m and mu)."""
    e_vec = [int(x) for x in e_vec]
    lo = sum(x for x in e_vec if x < 0)
    hi = sum(x for x in e_vec if x > 0)
    p = np.zeros(hi - lo + 1)
    p[-lo] = 1.0
    for x in e_vec:
        if x == 0:
            continue
        shifted = np.zeros_like(p)
        if x > 0:
            shifted[x:] = p[:-x]
        else:
            shifted[:x] = p[-x:]
        p = 0.5 * (p + shifted)
    fw = np.array([float(x) for x in failure_weights_mod_q(q)])
    idx = (np.arange(len(p)) + lo) % q
    return float(np.sum(p * fw[idx]))


def _int_vector(e_vec) -> List[int]:
    """Validate a fixed noise vector: non-empty, integer entries (P18-05: floats were silently truncated)."""
    out = []
    for x in e_vec:
        if isinstance(x, bool):
            raise ValueError("noise entries must be integers")
        if isinstance(x, float):
            if not (x == x and abs(x) != float("inf") and x.is_integer()):
                raise ValueError(f"noise entries must be integers, got {x!r}")
        elif not hasattr(x, "__index__"):
            raise ValueError(f"noise entries must be integers, got {x!r}")
        out.append(int(x))
    if not out:
        raise ValueError("empty noise vector (m >= 1 required)")
    return out


def dfr_fixed_key_exact(e_vec: Sequence[int], q: int) -> Fraction:
    """Exact per-key DFR via integer subset-sum counts (count / 2^m)."""
    check_modulus(q, 4)
    e_vec = _int_vector(e_vec)
    counts = {0: 1}
    for x in e_vec:
        new = dict(counts)
        for s, c in counts.items():
            new[s + x] = new.get(s + x, 0) + c
        counts = new
    num2 = sum(c * int(failure_weight(s, q) * 2) for s, c in counts.items())
    return Fraction(num2, 2 * 2 ** len(e_vec))


def dfr_float_fft(e: Distribution, m: int, q: int) -> Tuple[float, float]:
    """FFT-based float path for wide Gaussian noise (E3b).  Returns (value, heuristic error estimate).

    FFT convolution has ABSOLUTE (not relative) rounding error of order len * u * max(p).  The returned
    error estimate is that heuristic quantity, NOT a rigorous bound; it is only used where the DFR is
    many orders of magnitude larger (cross-checked against the direct path at smaller q, see E3b)."""
    from scipy.signal import fftconvolve
    check_modulus(q, 4)
    X = per_term(e)
    p = X.pmf_float()
    result, rlo = np.array([1.0]), 0
    base, blo = p, X.lo
    k, levels = m, 0
    while k:
        if k & 1:
            result, rlo = np.clip(fftconvolve(result, base), 0, None), rlo + blo
            levels += 1
        k >>= 1
        if k:
            base, blo = np.clip(fftconvolve(base, base), 0, None), 2 * blo
            levels += 1
    result /= result.sum()
    fw = np.array([float(x) for x in failure_weights_mod_q(q)])
    idx = (np.arange(len(result)) + rlo) % q
    val = float(np.sum(result * fw[idx]))
    u = np.finfo(float).eps
    err = m * e.trunc_mass + levels * len(result) * u * float(result.max()) * 10
    return val, err
