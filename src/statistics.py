"""Statistical tools for binomial proportions and multiple testing.

Educational and research implementation. Not intended for production cryptographic use.
"""
from __future__ import annotations

from math import sqrt
from typing import List, Sequence, Tuple

from scipy.stats import beta, binomtest, norm


def wilson(k: int, n: int, conf: float = 0.95) -> Tuple[float, float]:
    """Wilson score interval [Wilson1927]."""
    if n <= 0 or not 0 <= k <= n:
        raise ValueError("need 0 <= k <= n, n > 0")
    z = norm.ppf(1 - (1 - conf) / 2)
    ph = k / n
    den = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / den
    hw = z * sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / den
    return max(0.0, c - hw), min(1.0, c + hw)


def clopper_pearson(k: int, n: int, conf: float = 0.95) -> Tuple[float, float]:
    """Exact (conservative) Clopper-Pearson interval [CP1934]."""
    if n <= 0 or not 0 <= k <= n:
        raise ValueError("need 0 <= k <= n, n > 0")
    a = 1 - conf
    lo = 0.0 if k == 0 else float(beta.ppf(a / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1 - a / 2, k + 1, n - k))
    return lo, hi


def zero_failure_upper(n: int, conf: float = 0.95) -> float:
    """One-sided upper confidence bound when 0 failures are observed in n i.i.d. trials: 1-(1-conf)^(1/n)."""
    if n <= 0:
        raise ValueError("n must be > 0")
    return 1 - (1 - conf) ** (1 / n)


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
