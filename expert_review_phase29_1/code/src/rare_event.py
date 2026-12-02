"""Importance sampling (IS) for the key-averaged DFR with two-sided mixture exponential tilting.

Per-term law p(x) of X = r*e is tilted to p_t(x) = p(x) e^{t x - K(t)}.  The proposal is the equal
mixture of the m-fold tilted laws with +t and -t (the failure event is two-sided [Sadowsky1996]).
For symmetric p, K(t) = K(-t) and the likelihood ratio is
    L(S) = prod p(X_i) / (1/2 prod p_t(X_i) + 1/2 prod p_{-t}(X_i)) = exp(m K(t)) / cosh(t S).
The estimator averages  f(S) * L(S)  where f(S) in {0,1/2,1} is the exact failure weight averaged over
the message bit (Rao-Blackwellisation over mu).  t solves K'(t) = a/m for the first failure point a.

Research PRNG, NOT cryptographically secure.  Educational and research implementation.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.optimize import brentq

from .analytical_bounds import CGF
from .exact_probability import failure_weights_mod_q
from .lwe import correct_region_bounds
from .noise_distributions import Distribution, per_term


@dataclass
class ISResult:
    """``ess`` is the INTEGRAND effective sample size (sum v)^2 / sum v^2 with v = f(S) L(S) (it was labelled
    as if it were the Kish ESS before Phase 13, P13-10).  ``ess_kish`` = (sum L)^2 / sum L^2 is the weight-based
    Kish ESS.  ``log_estimate`` is ln(estimate) computed by log-sum-exp, finite even when the estimate
    underflows in float64."""
    estimate: float
    std_error: float
    rel_error: float
    ess: float
    n: int
    theta: float
    ess_kish: float = float("nan")
    log_estimate: float = float("nan")


def tilt_parameter(X: Distribution, m: int, q: int) -> float:
    a0, b0 = correct_region_bounds(q)
    a = b0 + 1                      # first failure point on the right for mu = 0
    cgf = CGF(X)
    y = min(a / m, 0.999 * cgf.B)
    return brentq(lambda t: cgf.K1(t) - y, 1e-12, 200.0 / max(cgf.B, 1.0), xtol=1e-14)


def is_estimate(e: Distribution, m: int, q: int, M: int, rng: np.random.Generator, theta: float = None,
                chunk: int = 20000) -> ISResult:
    X = per_term(e)
    xs = X.support()
    p = X.pmf_float()
    if theta is None:
        theta = tilt_parameter(X, m, q)
    cgf = CGF(X)
    Kt = cgf.K(theta)
    pt = p * np.exp(theta * xs - Kt)
    pt /= pt.sum()
    fw = np.array([float(w) for w in failure_weights_mod_q(q)])
    logv = np.empty(M)               # ln(f L), -inf where f = 0
    logL = np.empty(M)
    done = 0
    while done < M:
        k = min(chunk, M - done)
        idx = rng.choice(len(xs), size=(k, m), p=pt)
        S = xs[idx].sum(axis=1)
        flip = rng.integers(0, 2, size=k).astype(bool)   # mixture component: +theta or -theta
        S = np.where(flip, -S, S)
        # log L = m K(t) - log cosh(t S), computed stably (no overflow of exp(m K))
        tS = np.abs(theta * S.astype(float))
        logcosh = tS + np.log1p(np.exp(-2 * tS)) - np.log(2.0)
        lL = m * Kt - logcosh
        f = fw[S % q]
        with np.errstate(divide="ignore"):
            logv[done:done + k] = np.where(f > 0, np.log(np.where(f > 0, f, 1.0)) + lL, -np.inf)
        logL[done:done + k] = lL
        done += k
    from scipy.special import logsumexp
    log_sum = float(logsumexp(logv))
    log_est = log_sum - np.log(M)
    # moments in a scaled domain to avoid overflow: v / c with c = max v
    c = float(np.max(logv))
    if np.isfinite(c):
        sv = np.exp(logv - c)
        est = float(np.exp(log_est))
        se_scaled = float(sv.std(ddof=1) / np.sqrt(M))
        rel = se_scaled / float(sv.mean())
        se = est * rel
        ess = float(sv.sum() ** 2 / (sv ** 2).sum())
    else:
        est, se, rel, ess = 0.0, 0.0, float("inf"), 0.0
    cl = float(np.max(logL))
    wl = np.exp(logL - cl)
    ess_kish = float(wl.sum() ** 2 / (wl ** 2).sum())
    return ISResult(est, se, rel, ess, M, float(theta), ess_kish, float(log_est))
