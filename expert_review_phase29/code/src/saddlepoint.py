"""Log-domain approximations and bounds for the DFR (Phase 13: P13-09, P13-13).

Everything returns natural logarithms, so nothing underflows to 0 (the Phase-4 functions returned 0.0 for
tails below ~1e-308, which silently removed two positive-DFR configurations from the E5 analysis).

Saddlepoint variants for the lattice variable S = X_1+...+X_m (X integer valued, span 1):
  * lr_hybrid : production formula - solve at a-1/2, continuous u = theta*sqrt(mK'')  (NOT a standard
                lattice correction, although the Phase-4 docstring called it "first continuity correction")
  * lr_cc1    : first continuity correction  - solve at a,      u1 = (1-exp(-theta)) sqrt(mK'')
  * lr_cc2    : second continuity correction - solve at a-1/2,  u2 = 2 sinh(theta/2) sqrt(mK'')
    (Daniels 1987; Butler 2007, Sec. 1.2.4-1.2.5)
  * spmf      : saddlepoint mass function summed over the failure set and normalised over the support
Near the mean (a-1/2 <= sd/2) every LR variant falls back to the continuity-corrected normal tail, as in
the production code, so the variants are comparable.

Educational and research implementation. Not intended for production cryptographic use.
"""
from __future__ import annotations

import math
from typing import Callable, Dict, List, Tuple

import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.special import erfcx, log_ndtr, logsumexp

from .analytical_bounds import CGF, failure_intervals
from .lwe import correct_region_bounds
from .noise_distributions import Distribution, per_term

LOG_SQRT_2PI = 0.5 * math.log(2 * math.pi)
NEG_INF = float("-inf")


def _check_symmetric_law(e: Distribution) -> None:
    """All formulas here use S symmetric (left tails from right tails); P18-04/05: asymmetric laws were accepted."""
    from .noise_distributions import validate_distribution
    validate_distribution(e)
    if not e.is_symmetric():
        raise ValueError("these approximations and bounds assume a symmetric noise law")


def _check_lattice(X: Distribution) -> None:
    """Validate the assumptions of the lattice saddlepoint formulas (P13-11)."""
    sup = X.support()
    p = X.pmf_float()
    sup = np.sort(sup[p > 0])
    if len(sup) < 2:
        raise ValueError("degenerate distribution: the saddlepoint method needs a non-degenerate law")
    span = int(np.gcd.reduce(np.diff(sup)))
    if span != 1:
        raise ValueError(f"lattice span {span} != 1: the span-1 continuity corrections do not apply")


def _solve_saddle(cgf: CGF, y: float) -> float:
    """theta >= 0 with K'(theta) = y, 0 < y < B.  Phase 21 fix: the bracket [1e-14, 400/B] was too small for wide-window
    Gaussian laws (K'(theta) ~ sigma^2 theta), which made every LR/SPMF evaluation fail; the upper end is now doubled
    until it brackets the root."""
    hi = 400.0 / max(cgf.B, 1.0)
    while cgf.K1(hi) < y and hi < 1e6:
        hi *= 2.0
    return brentq(lambda t: cgf.K1(t) - y, 1e-14, hi, xtol=1e-15, maxiter=500)


def log_lr_tail(cgf: CGF, m: int, a: float, variant: str, sd: float) -> float:
    """ln P(S >= a) for integer a > 0 by a Lugannani-Rice-type formula (log domain)."""
    am = a - 0.5
    if am <= 0.5 * sd:
        return float(log_ndtr(-am / sd))
    solve_at = a if variant == "lr_cc1" else am
    y = solve_at / m
    if y >= cgf.B:
        return NEG_INF if a > m * cgf.B else float(m * math.log(max(cgf.p[-1], 1e-300)))
    th = _solve_saddle(cgf, y)
    kk = cgf.K(th)
    w2 = 2.0 * m * (th * y - kk)
    if w2 <= 0:
        return float(log_ndtr(-am / sd))
    w = math.sqrt(w2)
    s2 = math.sqrt(m * cgf.K2(th))
    if variant == "lr_hybrid":
        u = th * s2
    elif variant == "lr_cc1":
        u = -math.expm1(-th) * s2
    elif variant == "lr_cc2":
        u = 2.0 * math.sinh(th / 2.0) * s2
    else:
        raise ValueError(variant)
    mills = math.sqrt(math.pi / 2) * float(erfcx(w / math.sqrt(2)))    # Phi(-w)/phi(w)
    bracket = mills + 1.0 / u - 1.0 / w
    if not bracket > 0:
        return float("nan")
    return -0.5 * w2 - LOG_SQRT_2PI + math.log(bracket)


def log_spmf_terms(cgf: CGF, m: int, smax: int) -> np.ndarray:
    """ln of the unnormalised saddlepoint mass function p(s), s = 0..smax (symmetric law)."""
    out = np.full(smax + 1, NEG_INF)
    B = cgf.B
    for s in range(smax + 1):
        y = s / m
        if s == 0:
            out[s] = -LOG_SQRT_2PI - 0.5 * math.log(m * cgf.K2(0.0))
            continue
        if y >= B:
            out[s] = m * math.log(cgf.p[-1]) if s == m * B else NEG_INF   # exact boundary atom
            continue
        th = _solve_saddle(cgf, y)
        out[s] = m * cgf.K(th) - th * s - LOG_SQRT_2PI - 0.5 * math.log(m * cgf.K2(th))
    return out


def tail_logfn(method: str, X: Distribution, m: int) -> Callable[[int], float]:
    var = float(X.variance()) * m
    sd = math.sqrt(var)
    if method == "normal":
        return lambda a: float(log_ndtr(-a / sd))
    if method == "normal_cc":
        return lambda a: float(log_ndtr(-(a - 0.5) / sd))
    if method in ("lr_hybrid", "lr_cc1", "lr_cc2"):
        _check_lattice(X)
        cgf = CGF(X)
        return lambda a: (0.0 if a <= 0 else log_lr_tail(cgf, m, a, method, sd))
    if method == "hoeffding":
        B = float(X.bound)
        return lambda a: 0.0 if a <= 0 else -a * a / (2.0 * m * B * B)
    if method == "chernoff":
        cgf = CGF(X)
        def T(a):
            if a <= 0:
                return 0.0
            if a > m * cgf.B:
                return NEG_INF
            res = minimize_scalar(lambda t: m * cgf.K(t) - t * a, bounds=(0.0, 400.0 / max(cgf.B, 1.0)),
                                  method="bounded", options={"xatol": 1e-13})
            return min(res.fun, 0.0)
        return T
    raise ValueError(f"unknown method {method}")


def _log_interval_prob(lT: Callable[[int], float], lo: int, hi: int) -> float:
    """ln P(lo <= S <= hi) from right-tail logs, S symmetric."""
    if lo > 0:
        a, b = lT(lo), lT(hi + 1)
    elif hi < 0:
        a, b = lT(-hi), lT(-lo + 1)
    else:
        p = 1.0 - math.exp(lT(hi + 1)) - math.exp(lT(-lo + 1))
        return math.log(p) if p > 0 else NEG_INF
    if a == NEG_INF or math.isnan(a):
        return a
    if b == NEG_INF:
        return a
    d = b - a
    if d >= 0:
        return NEG_INF
    return a + math.log(-math.expm1(d))


def log_dfr_approx(method: str, e: Distribution, m: int, q: int) -> float:
    """ln DFR approximation, method in normal, normal_cc, lr_hybrid, lr_cc1, lr_cc2, spmf."""
    _check_symmetric_law(e)
    X = per_term(e)
    sd = math.sqrt(float(X.variance()) * m)
    mB = int(X.bound * m)
    if method == "spmf":
        _check_lattice(X)
        cgf = CGF(X)
        L = min(mB, int(60 * sd + q))
        lp = log_spmf_terms(cgf, m, L)
        full = np.concatenate([lp[:0:-1], lp])           # s = -L..L
        lZ = logsumexp(full)
        fw = failure_intervals(q, L)
        pieces = []
        for lo, hi, w in fw:
            seg = full[lo + L: hi + L + 1]
            pieces.append(math.log(w) + logsumexp(seg) - lZ)
        return float(logsumexp(pieces)) if pieces else NEG_INF
    lT = tail_logfn(method, X, m)
    L = int(60 * sd + q) if method in ("normal", "normal_cc") else min(mB, int(60 * sd + q))
    pieces = []
    for lo, hi, w in failure_intervals(q, L):
        lp = _log_interval_prob(lT, lo, hi)
        if lp != NEG_INF and not math.isnan(lp):
            pieces.append(math.log(w) + lp)
    return float(logsumexp(pieces)) if pieces else NEG_INF


def log_dfr_bound(method: str, e: Distribution, m: int, q: int) -> float:
    """ln of the Hoeffding/Chernoff DFR upper bound (Corollary 3.7), no underflow.

    Status (Phase 18): the failure set is contained in four half-lines, each bounded by a one-sided tail bound and
    combined by a union bound (valid for two-sided events).  The values are EVALUATED IN FLOAT64 (approximate
    bounds); `certified.log_chernoff_certified` gives a rigorous single-tail value for exact laws.  For truncated
    (Gaussian) laws the outside mass m*eps_out is added, since Hoeffding/Chernoff are computed from the truncated law."""
    _check_symmetric_law(e)
    X = per_term(e)
    lT = tail_logfn(method, X, m)
    a0, b0 = correct_region_bounds(q)
    h, c = q // 2, q - q // 2
    terms = [lT(b0 + 1), lT(a0 + 1), lT(c // 2 + 1), lT(h // 2 + 1)]
    val = math.log(0.5) + float(logsumexp(terms))
    if not e.exact and e.trunc_mass > 0:
        val = float(np.logaddexp(val, math.log(m * e.trunc_mass)))
    return min(0.0, val)
