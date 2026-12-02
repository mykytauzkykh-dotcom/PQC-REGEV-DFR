"""Noise distributions on Z.

Exact distributions (uniform, centred binomial) carry integer weights with a common denominator, so all
derived probabilities can be computed in exact rational arithmetic.  Discrete Gaussian and rounded
continuous Gaussian distributions are irrational; they are represented by float64 probabilities on a
truncated support together with a rigorous upper bound on the truncated probability mass.

Educational and research implementation. Not intended for production cryptographic use.
"""
from __future__ import annotations

import math

from dataclasses import dataclass, field
from fractions import Fraction
from math import comb, exp, sqrt, ceil, log
from typing import Dict, Optional

import numpy as np


@dataclass(frozen=True)
class Distribution:
    """Distribution on the integers lo..lo+len(weights)-1.

    exact=True : `weights` are non-negative ints and probabilities are weights/denominator.
    exact=False: `probs` are float64 probabilities (sum 1 up to rounding); `trunc_mass` bounds the
                 probability mass of the true distribution outside the stored support."""
    name: str
    lo: int
    weights: tuple = ()
    denominator: int = 1
    probs: tuple = ()
    exact: bool = True
    trunc_mass: float = 0.0
    params: Dict = field(default_factory=dict)

    @property
    def hi(self) -> int:
        n = len(self.weights) if self.exact else len(self.probs)
        return self.lo + n - 1

    @property
    def bound(self) -> int:
        """B = max |x| over the support."""
        return max(abs(self.lo), abs(self.hi))

    def pmf_fraction(self) -> Dict[int, Fraction]:
        if not self.exact:
            raise ValueError("distribution is not exact")
        return {self.lo + i: Fraction(w, self.denominator) for i, w in enumerate(self.weights) if w}

    def pmf_float(self) -> np.ndarray:
        if self.exact:
            return np.array(self.weights, dtype=float) / float(self.denominator)
        return np.array(self.probs, dtype=float)

    def support(self) -> np.ndarray:
        return np.arange(self.lo, self.hi + 1)

    def moment(self, k: int):
        if self.exact:
            return sum(p * x ** k for x, p in self.pmf_fraction().items())
        return float(np.sum(self.pmf_float() * self.support().astype(float) ** k))

    def variance(self):
        return self.moment(2) - self.moment(1) ** 2

    def kurtosis(self):
        """E[X^4]/Var^2 for a centred distribution (all distributions here are symmetric)."""
        v = self.moment(2)
        return self.moment(4) / (v * v)

    def is_symmetric(self) -> bool:
        if self.exact:
            return self.lo == -self.hi and list(self.weights) == list(self.weights)[::-1]
        p = self.pmf_float()
        return self.lo == -self.hi and bool(np.allclose(p, p[::-1], rtol=1e-12, atol=0))

    # ------------------------------------------------------------------ sampling
    def sample(self, size, rng: np.random.Generator) -> np.ndarray:
        """Sample with a research PRNG (not cryptographically secure)."""
        if self.name == "cbd":
            eta = self.params["eta"]
            return rng.binomial(2 * eta, 0.5, size=size) - eta
        p = self.pmf_float()
        p = p / p.sum()
        idx = rng.choice(len(p), size=size, p=p)
        return idx + self.lo


def validate_distribution(e: Distribution, tol: float = 1e-9) -> Distribution:
    """Validate a law before it enters a DFR computation (Phase 18, P18-05).

    exact laws : integer weights >= 0, positive integer denominator, sum(weights) == denominator (normalised);
    float laws : finite probabilities >= 0 summing to 1 within `tol` (they are renormalised truncations);
    both       : at least one point of positive mass and an integer offset.
    Degenerate laws (a single atom) are VALID here; methods that cannot handle them check separately."""
    if not isinstance(e, Distribution):
        raise TypeError("expected a Distribution")
    if not isinstance(e.lo, (int, np.integer)) or isinstance(e.lo, bool):
        raise TypeError("lo must be an int")
    if e.exact:
        if not isinstance(e.denominator, (int, np.integer)) or e.denominator <= 0:
            raise ValueError("denominator must be a positive int")
        if any((not isinstance(w, (int, np.integer))) or isinstance(w, bool) or w < 0 for w in e.weights):
            raise ValueError("weights must be non-negative ints")
        if sum(e.weights) != e.denominator:
            raise ValueError(f"weights sum to {sum(e.weights)}, not the denominator {e.denominator} (unnormalised law)")
        if not any(e.weights):
            raise ValueError("law has no mass")
    else:
        p = np.asarray(e.probs, dtype=float)
        if p.size == 0 or not np.all(np.isfinite(p)) or np.any(p < 0):
            raise ValueError("float probabilities must be finite and non-negative")
        if abs(float(p.sum()) - 1.0) > tol:
            raise ValueError("float probabilities must sum to 1")
    return e


def check_m(m) -> int:
    """m must be a (non-bool) int >= 1."""
    if not isinstance(m, (int, np.integer)) or isinstance(m, bool) or m < 1:
        raise ValueError("m must be an int >= 1")
    return int(m)


def uniform(a: int) -> Distribution:
    """Uniform on {-a,...,a}; variance a(a+1)/3."""
    if not isinstance(a, int) or isinstance(a, bool) or a < 0:
        raise ValueError("a must be an int >= 0 (a = 0 gives the degenerate law delta_0)")
    return Distribution("uniform", -a, tuple([1] * (2 * a + 1)), 2 * a + 1, params={"a": a})


def cbd(eta: int) -> Distribution:
    """Centred binomial B(2*eta,1/2)-eta on {-eta..eta}; variance eta/2."""
    if eta < 1:
        raise ValueError("eta must be >= 1")
    return Distribution("cbd", -eta, tuple(comb(2 * eta, k) for k in range(2 * eta + 1)), 4 ** eta,
                        params={"eta": eta})


def _gauss_tail_bound(tau: int, sigma: float) -> float:
    """Upper bound on sum_{x>=tau+1} exp(-x^2/(2 sigma^2)) (one side, unnormalised).

    Uses x^2 >= t^2 + 2t(x-t) for t = tau+1, giving a geometric series."""
    t = tau + 1
    return exp(-t * t / (2 * sigma * sigma)) / (1.0 - exp(-t / (sigma * sigma)))


def discrete_gaussian(sigma: float, tail: float = 1e-60) -> Distribution:
    """Discrete Gaussian D_{Z,sigma}: P(x) proportional to exp(-x^2/(2 sigma^2)), truncated at |x|<=tau.

    `sigma` is the width parameter, NOT the standard deviation (they differ at small sigma).
    tau is chosen so that the (normalised) truncated mass is below `tail`."""
    if not (isinstance(sigma, (int, float)) and math.isfinite(sigma) and sigma > 0):
        raise ValueError("sigma must be a finite number > 0")
    tau = max(1, int(ceil(sigma * sqrt(2 * log(1 / tail)))) + 1)
    xs = np.arange(-tau, tau + 1, dtype=float)
    rho = np.exp(-xs * xs / (2 * sigma * sigma))
    z = rho.sum()
    trunc = 2 * _gauss_tail_bound(tau, sigma) / z   # rho(Z) >= z, so this bounds the true outside mass
    return Distribution("dgauss", -tau, probs=tuple(rho / z), exact=False, trunc_mass=float(trunc),
                        params={"sigma": sigma, "tau": tau})


def rounded_gaussian(s: float, tail: float = 1e-60) -> Distribution:
    """Rounded continuous Gaussian: X = round(Y), Y ~ N(0, s^2) (a different model from D_{Z,sigma})."""
    from scipy.stats import norm
    if not (isinstance(s, (int, float)) and math.isfinite(s) and s > 0):
        raise ValueError("s must be a finite number > 0")
    tau = max(1, int(ceil(s * sqrt(2 * log(1 / tail)))) + 1)
    k = np.arange(-tau, tau + 1, dtype=float)
    # P(k) = P(k-1/2 <= Y < k+1/2); use survival functions on the positive side for tail accuracy
    ak = np.abs(k)
    p = norm.sf((ak - 0.5) / s) - norm.sf((ak + 0.5) / s)
    p[k == 0] = 1 - 2 * norm.sf(0.5 / s)
    trunc = float(2 * norm.sf((tau + 0.5) / s))
    return Distribution("rgauss", -tau, probs=tuple(p / p.sum()), exact=False, trunc_mass=trunc,
                        params={"s": s, "tau": tau})


def solve_width_for_variance(kind: str, target_var: float) -> float:
    """Width parameter (sigma for 'dgauss', s for 'rgauss') giving the exact target variance."""
    from scipy.optimize import brentq
    make = discrete_gaussian if kind == "dgauss" else rounded_gaussian
    f = lambda w: make(w).variance() - target_var
    return brentq(f, 0.05, 10 * sqrt(target_var) + 5, xtol=1e-14, rtol=1e-14)


def per_term(e: Distribution) -> Distribution:
    """Distribution of X = r*e with r ~ Bernoulli(1/2) independent of e (Regev's subset-sum term)."""
    if e.exact:
        # P(X=x) = 1/2 P(e=x) + 1/2 [x==0]  -> weights over 2D: P(e=x)*D + D*[x==0]
        w = list(e.weights)
        lo = e.lo
        if not (lo <= 0 <= e.hi):
            raise ValueError("support must contain 0")
        w[-lo] += e.denominator
        return Distribution("X[" + e.name + "]", lo, tuple(w), 2 * e.denominator, params=dict(e.params))
    p = np.array(e.probs) / 2.0
    p[-e.lo] += 0.5
    return Distribution("X[" + e.name + "]", e.lo, probs=tuple(p), exact=False, trunc_mass=e.trunc_mass / 2,
                        params=dict(e.params))
