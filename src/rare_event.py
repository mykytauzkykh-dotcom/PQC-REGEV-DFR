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
    estimate: float
    std_error: float
    rel_error: float
    ess: float
    n: int
    theta: float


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
    vals = np.empty(M)
    done = 0
    while done < M:
        k = min(chunk, M - done)
        idx = rng.choice(len(xs), size=(k, m), p=pt)
        S = xs[idx].sum(axis=1)
        flip = rng.integers(0, 2, size=k).astype(bool)   # mixture component: +theta or -theta
        S = np.where(flip, -S, S)
        # log L = m K(t) - log cosh(t S), computed stably
        tS = np.abs(theta * S.astype(float))
        logcosh = tS + np.log1p(np.exp(-2 * tS)) - np.log(2.0)
        L = np.exp(m * Kt - logcosh)
        vals[done:done + k] = fw[S % q] * L
        done += k
    est = float(vals.mean())
    se = float(vals.std(ddof=1) / np.sqrt(M))
    w2 = float((vals ** 2).sum())
    ess = float(vals.sum() ** 2 / w2) if w2 > 0 else 0.0
    return ISResult(est, se, se / est if est > 0 else float("inf"), ess, M, float(theta))
