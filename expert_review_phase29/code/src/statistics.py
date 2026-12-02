"""Statistical tools for binomial proportions and multiple testing.

Educational and research implementation. Not intended for production cryptographic use.
"""
from __future__ import annotations

from math import expm1, log1p, sqrt
from typing import List, Sequence, Tuple

from scipy.stats import beta, binomtest, norm


def _check_int(**kw) -> None:
    for k, v in kw.items():
        if isinstance(v, bool) or not hasattr(v, "__index__"):
            raise ValueError(f"{k} must be an int")


def _check_conf(conf: float) -> None:
    if not (0.0 < conf < 1.0):
        raise ValueError("conf must satisfy 0 < conf < 1")


def wilson(k: int, n: int, conf: float = 0.95) -> Tuple[float, float]:
    """Wilson score interval [Wilson1927]."""
    _check_conf(conf); _check_int(k=k, n=n)
    if n <= 0 or not 0 <= k <= n:
        raise ValueError("need 0 <= k <= n, n > 0")
    z = norm.ppf(1 - (1 - conf) / 2)
    ph = k / n
    den = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / den
    hw = z * sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / den
    # exact endpoints at the boundary (Phase 15: rounding made the k=0 lower end ~1e-17 > 0, so an interval
    # for a configuration with DFR = 0 exactly would not cover 0)
    lo = 0.0 if k == 0 else max(0.0, c - hw)
    hi = 1.0 if k == n else min(1.0, c + hw)
    return lo, hi


def clopper_pearson(k: int, n: int, conf: float = 0.95) -> Tuple[float, float]:
    """Exact (conservative) Clopper-Pearson interval [CP1934]."""
    _check_conf(conf); _check_int(k=k, n=n)
    if n <= 0 or not 0 <= k <= n:
        raise ValueError("need 0 <= k <= n, n > 0")
    a = 1 - conf
    lo = 0.0 if k == 0 else float(beta.ppf(a / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1 - a / 2, k + 1, n - k))
    return lo, hi


def zero_failure_upper(n: int, conf: float = 0.95) -> float:
    """One-sided upper confidence bound when 0 failures are observed in n i.i.d. trials: 1-(1-conf)^(1/n)."""
    _check_conf(conf); _check_int(n=n)
    if n <= 0:
        raise ValueError("n must be > 0")
    # stable form: 1-(1-conf)^(1/n) = -expm1(log1p(-conf)/n); the naive form loses all digits for n >~ 1e16
    return -expm1(log1p(-conf) / n)


def coverage_test(covered: int, total: int, nominal: float = 0.95) -> float:
    """Two-sided exact binomial test p-value of observed coverage vs nominal."""
    return float(binomtest(covered, total, nominal).pvalue)


def holm(pvalues: Sequence[float], alpha: float = 0.05) -> List[bool]:
    """Holm step-down procedure; returns reject decisions in the input order."""
    order = sorted(range(len(pvalues)), key=lambda i: pvalues[i])
    rej = [False] * len(pvalues)
    for rank, i in enumerate(order):
        if pvalues[i] <= alpha / (len(pvalues) - rank):
            rej[i] = True
        else:
            break
    return rej


def trials_for_relative_halfwidth(p: float, rel: float = 0.1, conf: float = 0.95) -> int:
    z = norm.ppf(1 - (1 - conf) / 2)
    return int(z * z * (1 - p) / (rel * rel * p)) + 1
