"""Certified numerics for DFR computations (Phase 13: P13-01, P13-07, P13-08).

Two independent certification routes:

(A) ``float_dfr_certified`` - float64 convolution with a *corrected* rigorous error recurrence.
    For non-negative arrays with entrywise relative error bounds eps_a, eps_b, the computed product
    satisfies  |c_hat - c| <= eps_c * c + delta_c  with
        1 + eps_c = (1 + eps_a)(1 + eps_b)(1 + gamma_n),   gamma_n = n u / (1 - n u),
    n = number of terms per output (min(len a, len b)).  Squaring therefore roughly DOUBLES the error
    each level (eps' ~ 2 eps + gamma), so after binary exponentiation to the m-th power eps ~ (m-1) gamma,
    not "levels * gamma" as the Phase-4 code assumed (see PHASE13_NUMERICAL_VERIFICATION.md).
    delta_c accounts for underflow (subnormals) and propagated absolute errors.
    Assumptions: IEEE-754 binary64, round-to-nearest, np.convolve computes each output as a sum of
    products (direct method; any summation order).  These assumptions are stated, not proved.

(B) ``interval_dfr`` - no floating point at all.  Lower/upper integer arrays with a common power-of-two
    scale; exact big-integer convolution via Kronecker substitution; after each product the arrays are
    rescaled with floor (lower) / ceil (upper).  Because the DFR is a multilinear function of the pmf with
    non-negative coefficients, lower <= true <= upper holds at every stage.  Truncated support (Gaussian
    laws) is handled by the bound  DFR_true <= DFR_upper(truncated) + m * eps_out.

Gaussian pmfs are computed in ``decimal`` (correctly rounded exp) and converted to rational brackets.

Educational and research implementation. Not intended for production cryptographic use.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from decimal import Decimal, getcontext, localcontext, ROUND_FLOOR, ROUND_CEILING
from fractions import Fraction
from typing import List, Sequence, Tuple

import numpy as np

from .exact_probability import failure_weights_mod_q
from .noise_distributions import Distribution, per_term

U = 2.0 ** -53            # unit roundoff, binary64
TINY = 2.0 ** -1074       # smallest subnormal


def gamma(n: int) -> float:
    nu = n * U
    if nu >= 1:
        raise ValueError("gamma_n undefined (n u >= 1)")
    return nu / (1 - nu)


# =====================================================================================  (A) float route
@dataclass
class ApproxArray:
    values: np.ndarray    # float64, non-negative
    lo: int               # support offset
    eps: float            # entrywise relative error bound
    delta: float          # entrywise absolute error bound (underflow + propagated)
    mass_bound: float     # upper bound on the exact total mass of the array


def _conv_bound(a: ApproxArray, b: ApproxArray) -> ApproxArray:
    if np.any(a.values < 0) or np.any(b.values < 0):
        raise ValueError("certified bound requires non-negative arrays")
    n = min(len(a.values), len(b.values))
    g = gamma(n + 1)
    c = np.convolve(a.values, b.values)
    eps = (1 + a.eps) * (1 + b.eps) * (1 + g) - 1
    # absolute part: propagated absolute errors times the other array's mass, cross term, and underflow of
    # each of the n products plus n additions (each contributes at most one subnormal spacing)
    delta = (1 + g) * (a.delta * b.mass_bound * (1 + b.eps) + b.delta * a.mass_bound * (1 + a.eps)
                       + n * a.delta * b.delta) + 2 * n * TINY
    return ApproxArray(c, a.lo + b.lo, eps, delta, a.mass_bound * b.mass_bound)


def float_power_certified(X: ApproxArray, m: int) -> ApproxArray:
    """X^(*m) by binary exponentiation with the corrected error recurrence."""
    if m < 1:
        raise ValueError("m must be >= 1")
    result = None
    base = X
    k = m
    while k:
        if k & 1:
            result = base if result is None else _conv_bound(result, base)
        k >>= 1
        if k:
            base = _conv_bound(base, base)
    return result


def per_term_array(e: Distribution, pmf_eps: float, trunc: float) -> ApproxArray:
    """Float array for X = r*e with a stated relative error bound of the input pmf."""
    X = per_term(e)
    v = X.pmf_float()
    # X = p/2 (exact) + 1/2 at zero (one rounded addition)
    return ApproxArray(v, X.lo, (1 + pmf_eps) * (1 + U) - 1, 0.0, 1.0 + 1e-15)


def float_dfr_certified(e: Distribution, m: int, q: int, pmf_eps: float = None) -> dict:
    """float64 DFR with a rigorous (under the stated IEEE/np.convolve assumptions) error interval."""
    if pmf_eps is None:
        pmf_eps = U if e.exact else measured_pmf_eps(e)   # exact: float(Fraction) correctly rounded
    S = float_power_certified(per_term_array(e, pmf_eps, e.trunc_mass), m)
    fw = np.array([float(x) for x in failure_weights_mod_q(q)])
    idx = (np.arange(len(S.values)) + S.lo) % q
    terms = S.values * fw[idx]
    val = float(np.sum(terms))
    gN = gamma(len(terms) + 1)
    # |val - DFR_trunc| <= (eps + gamma + eps*gamma) * DFR_trunc + len * delta ; DFR_trunc <= val/(1-eps_tot)
    eps_tot = (1 + S.eps) * (1 + gN) - 1
    abs_round = eps_tot * val / max(1 - eps_tot, 1e-300) + len(terms) * S.delta * (1 + gN)
    trunc = m * e.trunc_mass
    return {"value": val, "lower": max(0.0, val - abs_round), "upper": val + abs_round + trunc,
            "rel_eps_recurrence": S.eps, "abs_delta_entry": S.delta, "truncation_term": trunc,
            "method": "float64 + corrected rigorous recurrence (IEEE-754 / direct-convolution assumptions)"}


def measured_pmf_eps(e: Distribution, digits: int = 60) -> float:
    """Relative error bound of the float64 Gaussian pmf, obtained by comparing every entry with a
    decimal bracket of the *same truncated, renormalised* law (an a-posteriori certificate).
    A fixed 4u bound is NOT valid: exp of an argument of size t carries relative error ~3tu
    (found by the Phase-15 differential test)."""
    kind = e.name
    width = e.params["sigma"] if kind == "dgauss" else e.params["s"]
    tau = e.params["tau"]
    pf = e.pmf_float()
    with localcontext() as ctx:
        ctx.prec = digits
        w = Decimal(repr(width))
        if kind == "dgauss":
            rho = {x: (-(Decimal(x) ** 2) / (2 * w * w)).exp() for x in range(-tau, tau + 1)}
        else:
            rho = {x: _phi_decimal((Decimal(x) + Decimal("0.5")) / w, digits) - _phi_decimal((Decimal(x) - Decimal("0.5")) / w, digits)
                   for x in range(-tau, tau + 1)}
        z = sum(rho.values())
        worst = Decimal(0)
        for i, x in enumerate(range(-tau, tau + 1)):
            ref = rho[x] / z
            if ref == 0:
                continue
            worst = max(worst, abs(Decimal(float(pf[i])) - ref) / ref)
    # safety factor 2 for the decimal computation itself (60 digits, negligible) and rounding of the bound
    return float(worst) * 2 + 2 * U


def old_level_bound(e: Distribution, m: int, q: int) -> float:
    """The Phase-4 bound formula (2*levels*len*u*value), reproduced for comparison only."""
    from .exact_probability import dfr_float_legacy_bound
    return dfr_float_legacy_bound(e, m, q)[1]


# =====================================================================================  (B) interval route
def _kronecker_mul(a: Sequence[int], b: Sequence[int]) -> List[int]:
    """Exact product of non-negative integer polynomials via Kronecker substitution."""
    if not a or not b:
        return []
    ma, mb = max(a), max(b)
    bits = (ma.bit_length() + mb.bit_length() + min(len(a), len(b)).bit_length() + 1)
    nbytes = (bits + 7) // 8
    A = int.from_bytes(b"".join(x.to_bytes(nbytes, "little") for x in a), "little")
    B = int.from_bytes(b"".join(x.to_bytes(nbytes, "little") for x in b), "little")
    C = (A * B).to_bytes(nbytes * (len(a) + len(b)), "little")
    return [int.from_bytes(C[i * nbytes:(i + 1) * nbytes], "little") for i in range(len(a) + len(b) - 1)]


@dataclass
class IntervalArray:
    lo_w: List[int]       # lower integer weights
    hi_w: List[int]       # upper integer weights
    shift: int            # value = weight * 2^-shift
    lo: int               # support offset


def _rescale(w: List[int], drop: int, up: bool) -> List[int]:
    if drop <= 0:
        return w
    if up:
        return [-((-x) >> drop) for x in w]
    return [x >> drop for x in w]


def _interval_mul(a: IntervalArray, b: IntervalArray, prec: int) -> IntervalArray:
    L = _kronecker_mul(a.lo_w, b.lo_w)
    H = _kronecker_mul(a.hi_w, b.hi_w)
    shift = a.shift + b.shift
    drop = max(0, max(H).bit_length() - prec)
    return IntervalArray(_rescale(L, drop, False), _rescale(H, drop, True), shift - drop, a.lo + b.lo)


def interval_power(X: IntervalArray, m: int, prec: int = 160) -> IntervalArray:
    result, base, k = None, X, m
    while k:
        if k & 1:
            result = base if result is None else _interval_mul(result, base, prec)
        k >>= 1
        if k:
            base = _interval_mul(base, base, prec)
    return result


def _bracket_from_fractions(pmf: dict, prec_bits: int) -> IntervalArray:
    lo = min(pmf); hi = max(pmf)
    scale = 1 << prec_bits
    L, H = [], []
    for x in range(lo, hi + 1):
        p = Fraction(pmf.get(x, 0))
        f = p * scale
        L.append(f.numerator // f.denominator)
        H.append(-((-f.numerator) // f.denominator))
    return IntervalArray(L, H, prec_bits, lo)


def gaussian_pmf_bracket(kind: str, width: float, tail: float = 1e-40, digits: int = 60) -> Tuple[dict, dict, float]:
    """Rational lower/upper bounds of a discrete ('dgauss') or rounded ('rgauss') Gaussian pmf on |x|<=tau,
    and a rigorous upper bound on the mass outside.  Uses decimal arithmetic with directed margins."""
    tau = max(1, int(math.ceil(width * math.sqrt(2 * math.log(1 / tail)))) + 1)
    with localcontext() as ctx:
        ctx.prec = digits
        w = Decimal(repr(width))
        margin = Decimal(10) ** (-(digits - 8))
        if kind == "dgauss":
            rho = {x: (-(Decimal(x) ** 2) / (2 * w * w)).exp() for x in range(-tau, tau + 1)}
            z_in = sum(rho.values())
            # outside mass of rho beyond tau (both sides), x^2 >= t^2 + 2t(x-t), t = tau+1
            t = Decimal(tau + 1)
            out = 2 * (-(t * t) / (2 * w * w)).exp() / (1 - (-(t) / (w * w)).exp())
            p_lo = {x: rho[x] / (z_in + out) * (1 - margin) for x in rho}      # true Z in [z_in, z_in+out]
            p_hi = {x: rho[x] / z_in * (1 + margin) for x in rho}
            eps_out = out / z_in * (1 + margin)
        elif kind == "rgauss":
            def Phi(x):                          # Phi via erf/erfc series with enough digits
                return _phi_decimal(x / w, digits)
            p = {x: Phi(Decimal(x) + Decimal("0.5")) - Phi(Decimal(x) - Decimal("0.5")) for x in range(-tau, tau + 1)}
            p_lo = {x: v * (1 - margin) - margin for x, v in p.items()}
            p_lo = {x: max(v, Decimal(0)) for x, v in p_lo.items()}
            p_hi = {x: v * (1 + margin) + margin for x, v in p.items()}
            eps_out = 2 * (1 - _phi_decimal((Decimal(tau) + Decimal("0.5")) / w, digits)) * (1 + margin) + margin
        else:
            raise ValueError("kind must be 'dgauss' or 'rgauss'")
        to_frac = lambda d: Fraction(d)
        return ({x: to_frac(v) for x, v in p_lo.items()}, {x: to_frac(v) for x, v in p_hi.items()}, float(eps_out))


def _phi_decimal(x: Decimal, digits: int) -> Decimal:
    """Standard normal CDF in decimal: Taylor series of erf for |x|<=6, continued fraction of erfc beyond."""
    with localcontext() as ctx:
        ctx.prec = digits + 40
        z = abs(x) / Decimal(2).sqrt()
        if z <= 6:
            term = z; s = z; k = 0
            z2 = z * z
            while True:
                k += 1
                term = term * (-z2) / k
                add = term / (2 * k + 1)
                s += add
                if abs(add) < Decimal(10) ** (-(digits + 30)):
                    break
            erf = 2 * s / _sqrt_pi(ctx.prec)
            erfc = 1 - erf
        else:                                   # Lentz continued fraction for erfc(z)
            # erfc(z) = exp(-z^2)/sqrt(pi) * 1/(z + 1/2/(z + 1/(z + 3/2/(z + ...))))
            f = z
            for k in range(400, 0, -1):
                f = z + (Decimal(k) / 2) / f
            erfc = (-(z * z)).exp() / _sqrt_pi(ctx.prec) / f
        val = (2 - erfc) / 2 if x >= 0 else erfc / 2
        return +val


def _sqrt_pi(prec: int) -> Decimal:
    with localcontext() as ctx:
        ctx.prec = prec + 10
        # pi by Machin's formula
        def arctan_inv(n):
            x = Decimal(1) / n; x2 = x * x; s = x; t = x; k = 1
            while True:
                t *= -x2; k += 2; add = t / k; s += add
                if abs(add) < Decimal(10) ** (-(prec + 8)):
                    return s
        pi = 4 * (4 * arctan_inv(5) - arctan_inv(239))
        return pi.sqrt()


def interval_dfr(e: Distribution, m: int, q: int, prec: int = 160, gaussian_tail: float = 1e-40) -> dict:
    """Certified DFR bracket with no floating point in the convolution."""
    if e.exact:
        pmf_lo = pmf_hi = e.pmf_fraction()
        eps_out = 0.0
    else:
        kind = e.name
        width = e.params["sigma"] if kind == "dgauss" else e.params["s"]
        pmf_lo, pmf_hi, eps_out = gaussian_pmf_bracket(kind, width, gaussian_tail)
    # per-term X = r*e : P(X=x) = p(x)/2 + [x==0]/2  (monotone in p)
    X_lo = {x: v / 2 for x, v in pmf_lo.items()}; X_lo[0] = X_lo.get(0, 0) + Fraction(1, 2)
    X_hi = {x: v / 2 for x, v in pmf_hi.items()}; X_hi[0] = X_hi.get(0, 0) + Fraction(1, 2)
    A = _bracket_from_fractions(X_lo, prec)
    Ah = _bracket_from_fractions(X_hi, prec)
    X = IntervalArray(A.lo_w, Ah.hi_w, prec, A.lo)
    S = interval_power(X, m, prec)
    fw = failure_weights_mod_q(q)
    w2 = [int(fw[(S.lo + i) % q] * 2) for i in range(len(S.lo_w))]
    num_lo = sum(c * w for c, w in zip(S.lo_w, w2))
    num_hi = sum(c * w for c, w in zip(S.hi_w, w2))
    den = 2 * (1 << S.shift)
    lower = Fraction(num_lo, den)
    # truncated-support correction: P(some e_i outside) <= m*eps_out  (only for the upper bound;
    # X has outside mass eps_out/2 <= eps_out, so m*eps_out is conservative)
    upper = Fraction(num_hi, den) + Fraction(m) * Fraction(eps_out)
    return {"lower": lower, "upper": upper,
            "log10_lower": (math.log10(lower.numerator) - math.log10(lower.denominator)) if lower > 0 else float("-inf"),
            "log10_upper": (math.log10(upper.numerator) - math.log10(upper.denominator)) if upper > 0 else float("-inf"),
            "rel_width": float((upper - lower) / upper) if upper > 0 else 0.0,
            "method": f"integer interval arithmetic, Kronecker multiplication, {prec}-bit working precision"}


# =====================================================================================  log-domain bounds
def log10_hoeffding_bound(e: Distribution, m: int, a: int) -> float:
    """log10 of Hoeffding's bound exp(-a^2/(2 m B^2)) on P(S >= a), computed in the log domain
    (no underflow).  For a truncated law, B is the truncation point and m*eps_out must be added."""
    B = e.bound
    return -(a * a) / (2.0 * m * B * B) / math.log(10)


def log_chernoff_certified(e: Distribution, m: int, a: int, theta: float, digits: int = 50) -> Fraction:
    """Upper bound on ln P(S >= a) from the Chernoff bound at a given theta, evaluated in decimal from the
    exact rational pmf of X (any theta >= 0 gives a valid bound; the result is rounded upward).
    Only for exact (rational) laws."""
    if not e.exact:
        raise ValueError("certified Chernoff needs an exact law")
    X = per_term(e).pmf_fraction()
    with localcontext() as ctx:
        ctx.prec = digits
        th = Decimal(repr(theta))
        mgf = sum(Decimal(p.numerator) / Decimal(p.denominator) * (th * x).exp() for x, p in X.items())
        val = m * mgf.ln() - th * a
        val = val + abs(val) * Decimal(10) ** (-(digits - 10)) + Decimal(10) ** (-(digits - 10))
    return Fraction(val)
