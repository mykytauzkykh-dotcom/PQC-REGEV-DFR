"""Analytic approximations and bounds for the DFR of Regev's scheme.

All methods approximate tails of S = X_1+...+X_m, X = r*e (symmetric, mean 0):
  * normal      : N(0, m Var X) without continuity correction
  * normal_cc   : with continuity correction (+-1/2)
  * saddlepoint : Lugannani-Rice [LR1980] with the saddlepoint solved at a-1/2 and the CONTINUOUS u = theta*sqrt(mK'').
                  Correction (P13-13): this is NOT the first continuity correction of Daniels (1987); it is a hybrid.
                  The standard CC1/CC2 lattice variants are in src/saddlepoint.py (lr_cc1, lr_cc2).
  * hoeffding   : Hoeffding bound using the range [-B, B]  (upper bound)
  * chernoff    : optimised exponential (Chernoff) bound      (upper bound)

Approximations are applied to the *periodic* failure set (they do not know the support bound mB);
bounds use the four half-lines that contain the failure set (Corollary 3.7), so they remain valid
upper bounds even with wrap-around.

Underflow (P13-09): these functions work in linear scale and return 0.0 for probabilities below ~1e-308.
Use the log-domain versions in src/saddlepoint.py (log_dfr_approx, log_dfr_bound) for any analysis.

Educational and research implementation. Not intended for production cryptographic use.
"""
from __future__ import annotations

from math import exp, log, sqrt
from typing import Callable, List, Tuple

import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.special import log_ndtr, ndtr
from scipy.stats import norm

from .exact_probability import failure_weights_mod_q
from .lwe import correct_region_bounds
from .noise_distributions import Distribution, per_term


class CGF:
    """Cumulant generating function of X (float), with derivatives, for the saddlepoint method.

    Phase 29.1 (P29-04): only atoms with positive float probability are kept, and the exponentials are shifted by the
    maximum of t*x + log p(x) (log-sum-exp over positive atoms).  Before, the shift used max(t*x) over *all* support
    points; when the largest support point had float probability 0 (underflow of a tail of order 1e-300) every
    weight underflowed at large t, the normaliser became 0 and K'(t) was NaN.  B is now the largest |x| with
    positive probability (the declared bound is kept as ``bound_declared``).  Mathematically the function is unchanged:
    atoms with p = 0 do not contribute to sum p e^{tx}."""

    def __init__(self, X: Distribution):
        x = np.asarray(X.support(), dtype=float)
        p = np.asarray(X.pmf_float(), dtype=float)
        if p.shape != x.shape or not np.all(np.isfinite(p)) or np.any(p < 0) or not p.sum() > 0:
            raise ValueError("CGF needs a finite non-negative pmf with positive total mass")
        keep = p > 0
        self.x = x[keep]
        self.p = p[keep]
        self.lp = np.log(self.p)
        self.B = float(np.max(np.abs(self.x)))
        self.bound_declared = float(X.bound)

    def _z(self, t):
        z = t * self.x + self.lp
        return z, z.max()

    def _w(self, t):
        z, mx = self._z(t)
        w = np.exp(z - mx)
        return w / w.sum()

    def K(self, t: float) -> float:
        z, mx = self._z(t)
        return float(mx + np.log(np.sum(np.exp(z - mx))))

    def K1(self, t: float) -> float:
        return float(np.sum(self._w(t) * self.x))

    def K2(self, t: float) -> float:
        w = self._w(t)
        mu = np.sum(w * self.x)
        return float(np.sum(w * (self.x - mu) ** 2))


def _tail_lr(cgf: CGF, m: int, a: float) -> float:
    """Lugannani-Rice approximation of P(S >= a) with a := a - 1/2 already applied by caller."""
    if a <= 0:
        return float("nan")
    y = a / m
    if y >= cgf.B:
        return 0.0
    th = brentq(lambda t: cgf.K1(t) - y, 1e-12, 200.0 / max(cgf.B, 1.0), xtol=1e-14)
    kk = cgf.K(th)
    wv = np.sqrt(max(2.0 * m * (th * y - kk), 0.0))
    u = th * np.sqrt(m * cgf.K2(th))
    if wv < 1e-6:
        return float("nan")
    # P(S>=a) ~ 1 - Phi(w) + phi(w) (1/u - 1/w), computed in a numerically safe form
    return float(ndtr(-wv) + norm.pdf(wv) * (1.0 / u - 1.0 / wv))


def tail_function(method: str, X: Distribution, m: int) -> Callable[[float], float]:
    """Return T(a) ~ P(S >= a) for integer a (right tail; S symmetric so left tails follow)."""
    var = float(X.variance()) * m
    sd = sqrt(var)
    if method == "normal":
        return lambda a: float(ndtr(-a / sd))
    if method == "normal_cc":
        return lambda a: float(ndtr(-(a - 0.5) / sd))
    if method == "saddlepoint":
        cgf = CGF(X)
        def T(a):
            aa = a - 0.5
            if aa <= 0.5 * sd:   # LR is singular near the mean; normal_cc is accurate there
                return float(ndtr(-aa / sd))
            return _tail_lr(cgf, m, aa)
        return T
    if method == "hoeffding":
        B = float(X.bound)
        return lambda a: 1.0 if a <= 0 else min(1.0, exp(-a * a / (2.0 * m * B * B)))
    if method == "chernoff":
        cgf = CGF(X)
        def T(a):
            if a <= 0:
                return 1.0
            if a > m * cgf.B:
                return 0.0
            res = minimize_scalar(lambda t: m * cgf.K(t) - t * a, bounds=(0.0, 50.0 / max(cgf.B, 1.0)),
                                  method="bounded", options={"xatol": 1e-12})
            return min(1.0, exp(min(res.fun, 0.0)))
        return T
    raise ValueError(f"unknown method {method}")


def failure_intervals(q: int, L: int) -> List[Tuple[int, int, float]]:
    """Maximal integer intervals [lo, hi] within [-L, L] on which the failure weight is constant > 0."""
    fw = failure_weights_mod_q(q)
    out, cur = [], None
    for s in range(-L, L + 1):
        w = float(fw[s % q])
        if cur and cur[2] == w and w > 0:
            cur[1] = s
        else:
            if cur and cur[2] > 0:
                out.append(tuple(cur))
            cur = [s, s, w]
    if cur and cur[2] > 0:
        out.append(tuple(cur))
    return out


def dfr_approx(method: str, e: Distribution, m: int, q: int) -> float:
    """Approximate DFR with `method` in {'normal','normal_cc','saddlepoint'}."""
    X = per_term(e)
    T = tail_function(method, X, m)
    sd = sqrt(float(X.variance()) * m)
    # normal approximations do not know the support bound mB; the saddlepoint CGF does (T=0 beyond mB)
    L = int(60 * sd + q) if method in ("normal", "normal_cc") else int(min(X.bound * m, 60 * sd + q))
    total = 0.0
    for lo, hi, w in failure_intervals(q, L):
        if lo > 0:
            p = T(lo) - T(hi + 1)
        elif hi < 0:
            p = T(-hi) - T(-lo + 1)   # symmetry: P(lo<=S<=hi) = P(-hi<=S<=-lo)
        else:
            p = 1.0 - T(hi + 1) - T(-lo + 1)
        total += w * max(p, 0.0)
    return total


def dfr_bound(method: str, e: Distribution, m: int, q: int) -> float:
    """Upper bound on DFR with `method` in {'hoeffding','chernoff'} (Corollary 3.7)."""
    X = per_term(e)
    T = tail_function(method, X, m)
    a0, b0 = correct_region_bounds(q)
    h, c = q // 2, q - q // 2
    # mu=0 fails => S >= b0+1 or S <= -(a0+1); mu=1 fails => S >= floor(c/2)+1 or S <= -(floor(h/2)+1)
    return min(1.0, 0.5 * (T(b0 + 1) + T(a0 + 1)) + 0.5 * (T(c // 2 + 1) + T(h // 2 + 1)))
