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
from decimal import Decimal, getcontext, localcontext, ROUND_FLOOR, ROUND_CEILING, ROUND_HALF_EVEN
from fractions import Fraction
from typing import List, Sequence, Tuple

import numpy as np

from .exact_probability import failure_weights_mod_q
from .noise_distributions import Distribution, per_term, validate_distribution, check_m

U = 2.0 ** -53            # unit roundoff, binary64
TINY = 2.0 ** -1074       # smallest subnormal


# =====================================================================================  directed conversions
def frac_down(x: Fraction) -> float:
    """Largest float64 <= x (P18-03: float(Fraction) rounds to nearest and may round UP)."""
    x = Fraction(x)
    f = float(x)
    if Fraction(f) > x:
        f = math.nextafter(f, -math.inf)
    return f


def frac_up(x: Fraction) -> float:
    """Smallest float64 >= x."""
    x = Fraction(x)
    f = float(x)
    if Fraction(f) < x:
        f = math.nextafter(f, math.inf)
    return f


def gamma_frac(n: int) -> Fraction:
    """gamma_n = n u / (1 - n u) with u = 2^-53, as an exact rational (P18-01: no float rounding)."""
    if n < 0 or n >= 2 ** 53:
        raise ValueError("gamma_n undefined (need 0 <= n < 2^53)")
    return Fraction(n, 2 ** 53 - n)


U_FRAC = Fraction(1, 2 ** 53)
TINY_FRAC = Fraction(1, 2 ** 1074)


# =====================================================================================  (A) float route
@dataclass
class ApproxArray:
    """float64 array with a RIGOROUS entrywise error model |computed - exact| <= eps*exact + delta.
    Since Phase 18 (P18-01) eps, delta and mass_bound are exact rationals: the recurrence itself is carried out
    without rounding, so it cannot under-estimate (in Phase 13-17 it was evaluated in float64)."""
    values: np.ndarray    # float64, non-negative
    lo: int               # support offset
    eps: Fraction         # entrywise relative error bound
    delta: Fraction       # entrywise absolute error bound (underflow + propagated)
    mass_bound: Fraction  # upper bound on the exact total mass of the array

    def __post_init__(self):
        self.eps, self.delta, self.mass_bound = Fraction(self.eps), Fraction(self.delta), Fraction(self.mass_bound)


def _conv_bound(a: ApproxArray, b: ApproxArray) -> ApproxArray:
    if np.any(a.values < 0) or np.any(b.values < 0) or not (np.all(np.isfinite(a.values)) and np.all(np.isfinite(b.values))):
        raise ValueError("certified bound requires finite non-negative arrays")
    n = min(len(a.values), len(b.values))
    g = gamma_frac(n)          # each output is a sum of at most n products: n roundings per term suffice
    c = np.convolve(a.values, b.values)
    eps = (1 + a.eps) * (1 + b.eps) * (1 + g) - 1
    # absolute part: propagated absolute errors times the other array's mass, cross term; plus underflow:
    # each of the <= n products may lose at most 2^-1075 (subnormal multiplication); subnormal additions are exact
    delta = (1 + g) * (a.delta * b.mass_bound * (1 + b.eps) + b.delta * a.mass_bound * (1 + a.eps)
                       + n * a.delta * b.delta + n * TINY_FRAC)
    return ApproxArray(c, a.lo + b.lo, eps, delta, a.mass_bound * b.mass_bound)


def gamma(n: int) -> float:
    """Float view of gamma_n (kept for compatibility; rounded UP)."""
    if n * U >= 1:
        raise ValueError("gamma_n undefined (n u >= 1)")
    return frac_up(gamma_frac(n))


def float_power_certified(X: ApproxArray, m: int) -> ApproxArray:
    """X^(*m) by binary exponentiation with the corrected error recurrence (exact rational bookkeeping)."""
    if not isinstance(m, int) or isinstance(m, bool) or m < 1:
        raise ValueError("m must be an int >= 1")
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


def per_term_array(e: Distribution, pmf_eps, trunc=None) -> ApproxArray:
    """Float array for X = r*e with a stated relative error bound of the input pmf (float or Fraction)."""
    X = per_term(e)
    v = X.pmf_float()
    # X = p/2 (exact unless subnormal) + 1/2 at zero (one rounded addition): relative (1+pmf_eps)(1+u)-1,
    # plus absolute 2^-1075 for halving a subnormal
    return ApproxArray(v, X.lo, (1 + Fraction(pmf_eps)) * (1 + U_FRAC) - 1, TINY_FRAC, Fraction(1) + Fraction(pmf_eps) + U_FRAC)


def float_dfr_certified(e: Distribution, m: int, q: int, pmf_eps=None) -> dict:
    """float64 DFR with a rigorous error interval under the stated assumptions (CERTIFICATION_ASSUMPTIONS.md):
    IEEE-754 binary64 round-to-nearest, every np.convolve / np.sum output is a sum of products in some order.
    All error bookkeeping is exact rational; the final bounds are converted to float with outward rounding."""
    validate_distribution(e)
    if pmf_eps is None:
        pmf_eps = U_FRAC if e.exact else measured_pmf_eps(e)   # exact: float(Fraction) correctly rounded
    S = float_power_certified(per_term_array(e, pmf_eps), m)
    fw = np.array([float(x) for x in failure_weights_mod_q(q)])
    idx = (np.arange(len(S.values)) + S.lo) % q
    terms = S.values * fw[idx]                        # x0.5 may lose 2^-1075 on subnormals
    val = float(np.sum(terms))
    N = len(terms)
    gN = gamma_frac(N)
    eps_tot = (1 + S.eps) * (1 + gN) - 1
    if eps_tot >= 1:
        raise ValueError("error bound degenerate (eps >= 1)")
    V = Fraction(val)
    # |val - DFR_trunc| <= eps_tot * DFR_trunc + (1+gN)*N*(delta + 2^-1075)  and  DFR_trunc <= (V + A)/(1 - eps_tot)
    A = (1 + gN) * N * (S.delta + TINY_FRAC)
    abs_round = eps_tot * (V + A) / (1 - eps_tot) + A
    trunc = 0 if e.exact else m * gaussian_outside_mass_upper(e)
    # Phase 29.1 (N1): the lower bound must also allow for truncation.  DFR_true = P(all e_i in W) DFR_W + P(out) DFR_out
    # >= (1 - m eps_out) DFR_W >= DFR_W - m eps_out, as stated in RIGOROUS_NUMERICAL_PROOFS.md section 7; before, the
    # term was added to the upper bound only (magnitude <= m * 1.4e-62 for the laws used; no reported value changes).
    lo_f, hi_f = max(Fraction(0), V - abs_round - trunc), V + abs_round + trunc
    return {"value": val, "lower": frac_down(lo_f), "upper": frac_up(hi_f), "lower_exact": lo_f, "upper_exact": hi_f,
            "rel_eps_recurrence": frac_up(S.eps), "abs_delta_entry": frac_up(S.delta), "truncation_term": frac_up(Fraction(trunc)),
            "method": "float64 values; exact-rational error recurrence; outward-rounded bounds"}


def measured_pmf_eps(e: Distribution) -> Fraction:
    """Rigorous relative error of the float64 Gaussian pmf w.r.t. the truncated-renormalised law, from the
    directed-rounding bracket (P18-02).  A fixed 4u bound is NOT valid (Phase 15 finding)."""
    br = gaussian_bracket(e.name, e.params["sigma"] if e.name == "dgauss" else e.params["s"], e.params["tau"])
    pf = e.pmf_float()
    worst = Fraction(0)
    for i, x in enumerate(range(-e.params["tau"], e.params["tau"] + 1)):
        lo, hi = br["trunc_lo"][x], br["trunc_hi"][x]
        f = Fraction(float(pf[i]))
        if lo <= 0:
            raise ValueError("pmf lower bracket is zero; cannot bound the relative error")
        worst = max(worst, f / lo - 1, 1 - f / hi)
    return worst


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


# ----------------------------------------------------------------------------- rigorous decimal brackets (P18-02)
# Facts about Python's decimal module used here (General Decimal Arithmetic specification, libmpdec):
#  (D1) +, -, *, / are correctly rounded in the context's precision and rounding mode (ROUND_FLOOR/ROUND_CEILING
#       therefore give one-sided results);
#  (D2) exp, ln and sqrt are correctly rounded with ROUND_HALF_EVEN whatever the context rounding, so the true value
#       lies within (1 +- 10^(1-p)) of the result; we widen by that factor;
#  (D3) Decimal(float) and Fraction(Decimal) are exact conversions.
DPREC = 80


def _C(rnd, prec=DPREC):
    from decimal import Context
    return Context(prec=prec, rounding=rnd)


def _widen(c: Decimal, prec=DPREC):
    """[lo, hi] containing the true value of a correctly-rounded (half-even) transcendental result c >= 0."""
    r = Decimal(10) ** (1 - prec)
    F, Cc = _C(ROUND_FLOOR, prec), _C(ROUND_CEILING, prec)
    # Phase 29.1: the (1 +- 10^(1-p)) factor is valid only for a normal (non-subnormal, non-zero) result; a subnormal
    # result of exp has fewer significant digits.  Not reachable for our arguments (|a| <= ~1e3, Emin = -999999),
    # but checked instead of assumed.
    if c < 0 or (c != 0 and not c.is_normal(F)) or c == 0:
        raise ValueError("widening needs a positive normal decimal result")
    # Phase 22 fix: the factors 1 -+ r must be formed in the directed context; in the default 28-digit context
    # 1 - 10^-79 rounds to 1 and the widening silently disappeared (found by mutation testing).
    return F.multiply(c, F.subtract(1, r)), Cc.multiply(c, Cc.add(1, r))


def _exp_neg_bracket(a_lo: Decimal, a_hi: Decimal, prec=DPREC):
    """[lo, hi] with lo <= exp(-a) <= hi for every a in [a_lo, a_hi] (a_lo <= a_hi)."""
    with localcontext(_C(ROUND_HALF_EVEN, prec)):
        e_hi_arg = (-a_hi).exp()
        e_lo_arg = (-a_lo).exp()
    return _widen(e_hi_arg, prec)[0], _widen(e_lo_arg, prec)[1]


def dgauss_bracket_phase18(width: float, tau: int, prec=DPREC) -> dict:
    """Rigorous brackets for D_{Z,sigma} with sigma = the float `width` EXACTLY (Decimal(width), not repr:
    the Phase-13 code used repr(width), i.e. a slightly different sigma - P18-02)."""
    F, Cc = _C(ROUND_FLOOR, prec), _C(ROUND_CEILING, prec)
    w = Decimal(width)                                  # exact (D3)
    tw2_lo, tw2_hi = F.multiply(2, F.multiply(w, w)), Cc.multiply(2, Cc.multiply(w, w))
    rho_lo, rho_hi = {}, {}
    for x in range(-tau, tau + 1):
        x2 = Decimal(x * x)
        a_lo, a_hi = F.divide(x2, tw2_hi), Cc.divide(x2, tw2_lo)
        rho_lo[x], rho_hi[x] = _exp_neg_bracket(a_lo, a_hi, prec)
    # one-sided tail: sum_{x>=t} exp(-x^2/2w^2) <= exp(-t^2/2w^2) / (1 - exp(-t/w^2)),  t = tau+1
    t = Decimal(tau + 1)
    num_hi = _exp_neg_bracket(F.divide(t * t, tw2_hi), Cc.divide(t * t, tw2_lo), prec)[1]
    w2_lo, w2_hi = F.multiply(w, w), Cc.multiply(w, w)
    q_hi = _exp_neg_bracket(F.divide(t, w2_hi), Cc.divide(t, w2_lo), prec)[1]
    den_lo = F.subtract(1, q_hi)
    if den_lo <= 0:
        raise ValueError("tail bound degenerate")
    tail2_hi = Cc.multiply(2, Cc.divide(num_hi, den_lo))
    z_lo = Decimal(0); z_hi = Decimal(0)
    for x in rho_lo:
        z_lo = F.add(z_lo, rho_lo[x]); z_hi = Cc.add(z_hi, rho_hi[x])
    out = {"rho_lo": rho_lo, "rho_hi": rho_hi, "z_in_lo": z_lo, "z_in_hi": z_hi, "tail2_hi": tail2_hi}
    return _finish_bracket_phase18(out, prec)


def _finish_bracket_phase18(br: dict, prec) -> dict:
    F, Cc = _C(ROUND_FLOOR, prec), _C(ROUND_CEILING, prec)
    zl, zh, t2 = br["z_in_lo"], br["z_in_hi"], br["tail2_hi"]
    ztot_hi = Cc.add(zh, t2)
    fr = Fraction
    br["untrunc_lo"] = {x: fr(F.divide(v, ztot_hi)) for x, v in br["rho_lo"].items()}
    br["untrunc_hi"] = {x: fr(Cc.divide(v, zl)) for x, v in br["rho_hi"].items()}
    br["trunc_lo"] = {x: fr(F.divide(v, zh)) for x, v in br["rho_lo"].items()}
    br["trunc_hi"] = {x: fr(Cc.divide(v, zl)) for x, v in br["rho_hi"].items()}
    br["eps_out_hi"] = fr(Cc.divide(t2, zl))           # outside mass of the normalised law (Z >= Z_in)
    return br


def _pi_bracket_phase18(prec):
    """pi by Machin: pi = 16 atan(1/5) - 4 atan(1/239); alternating-series remainders bound the truncation,
    rounding is tracked by a generous allowance of 10*K ulps."""
    with localcontext(_C(ROUND_HALF_EVEN, prec + 20)):
        def atan_inv(n):
            x = Decimal(1) / n; x2 = x * x; s = x; t = x; k = 1; cnt = 0
            while True:
                t = -t * x2; k += 2; add = t / k; s += add; cnt += 1
                if abs(add) < Decimal(10) ** (-(prec + 15)):
                    return s, abs(add), cnt
        s5, r5, c5 = atan_inv(5); s239, r239, c239 = atan_inv(239)
        pi = 16 * s5 - 4 * s239
        err = 16 * r5 + 4 * r239 + Decimal(10) ** (-(prec + 15)) * 10 * (c5 + c239 + 10)
        return pi - err, pi + err


def _erfc_bracket_phase18(y: Decimal, prec=DPREC):
    """[lo, hi] containing erfc(y) for y >= 0 given exactly as a Decimal.
    y <= 6 : erfc = 1 - (2/sqrt(pi)) sum_k (-1)^k y^(2k+1)/(k!(2k+1)); the sum is stopped only after the terms decrease
             monotonically (k > y^2), so the alternating-series remainder is <= the first omitted term; rounding errors
             are bounded by (number of operations) * ulp of the largest partial quantity (allowance below).
    y > 6  : Laplace continued fraction erfc(y) = exp(-y^2)/sqrt(pi) / (y + (1/2)/(y + 1/(y + (3/2)/(y + ...)))); for a
             continued fraction with positive partial numerators, successive truncations bracket the value; backward
             evaluation is relatively stable (relative error <= 2 per level), allowance 4N ulps."""
    P = prec + 40
    pi_lo, pi_hi = _pi_bracket_phase18(P)
    with localcontext(_C(ROUND_HALF_EVEN, P)):
        sp_lo, sp_hi = _widen(pi_lo.sqrt(), P)[0], _widen(pi_hi.sqrt(), P)[1]
        r = Decimal(10) ** (1 - P)
        if y <= 6:
            y2 = y * y; term = y; s = y; k = 0; big = abs(y); nops = 0
            while True:
                k += 1
                term = term * (-y2) / k
                add = term / (2 * k + 1)
                s += add; nops += 4
                big = max(big, abs(term), abs(s))
                if k > y2 + 1 and abs(add) < Decimal(10) ** (-(prec + 20)):
                    nxt = abs(term * y2 / (k + 1)) / (2 * k + 3)
                    break
            allowance = big * r * (nops + 10) * (k + 2) + nxt
            erf_lo = 2 * (s - allowance) / sp_hi
            erf_hi = 2 * (s + allowance) / sp_lo
            lo, hi = 1 - erf_hi, 1 - erf_lo
            lo, hi = lo - abs(lo) * r * 10, hi + abs(hi) * r * 10
        else:
            def cf(N):
                f = y
                for kk in range(N, 0, -1):
                    f = y + (Decimal(kk) / 2) / f
                return f
            N = 600
            f1, f2 = cf(N), cf(N + 1)
            f_lo, f_hi = min(f1, f2) * (1 - 4 * (N + 2) * r), max(f1, f2) * (1 + 4 * (N + 2) * r)
            e_lo, e_hi = _widen((-(y * y)).exp(), P)
            lo = e_lo / sp_hi / f_hi * (1 - 10 * r)
            hi = e_hi / sp_lo / f_lo * (1 + 10 * r)
    if lo < 0:
        lo = Decimal(0)
    return lo, hi


def rgauss_bracket_phase18(width: float, tau: int, prec=DPREC) -> dict:
    """Rigorous brackets for the rounded Gaussian round(Y), Y ~ N(0, s^2), s = the float `width` exactly."""
    F, Cc = _C(ROUND_FLOOR, prec + 40), _C(ROUND_CEILING, prec + 40)
    s = Decimal(width)
    sq2_lo, sq2_hi = _widen(_C(ROUND_HALF_EVEN, prec + 40).sqrt(Decimal(2)), prec + 40)
    den_lo, den_hi = F.multiply(s, sq2_lo), Cc.multiply(s, sq2_hi)
    cache = {}

    def erfc_at(h2):                     # erfc((h2/2)/(s sqrt2)) bracket, h2 = 2k+1 >= 1 integer
        if h2 not in cache:
            yl = F.divide(Decimal(h2) / 2, den_hi); yh = Cc.divide(Decimal(h2) / 2, den_lo)
            lo1, _ = _erfc_bracket_phase18(yh, prec); _, hi2 = _erfc_bracket_phase18(yl, prec)   # erfc decreasing
            cache[h2] = (lo1, hi2)
        return cache[h2]
    rho_lo, rho_hi = {}, {}
    for k in range(0, tau + 1):
        if k == 0:
            l, h = erfc_at(1)
            plo, phi = F.subtract(1, h), Cc.subtract(1, l)
        else:
            al, ah = erfc_at(2 * k - 1); bl, bh = erfc_at(2 * k + 1)
            plo, phi = F.divide(F.subtract(al, bh), 2), Cc.divide(Cc.subtract(ah, bl), 2)
        plo = max(plo, Decimal(0))
        rho_lo[k] = rho_lo[-k] = plo; rho_hi[k] = rho_hi[-k] = phi
    z_lo = Decimal(0); z_hi = Decimal(0)
    for x in range(-tau, tau + 1):
        z_lo = F.add(z_lo, rho_lo[x]); z_hi = Cc.add(z_hi, rho_hi[x])
    tail2_hi = erfc_at(2 * tau + 1)[1]                  # P(|round(Y)| > tau) = erfc((tau+1/2)/(s sqrt 2))
    br = {"rho_lo": rho_lo, "rho_hi": rho_hi, "z_in_lo": z_lo, "z_in_hi": z_hi, "tail2_hi": tail2_hi}
    return _finish_bracket_phase18(br, prec + 40)


# ------------------------------------------------------------------------- Phase 29.2: rigorous brackets without A5 / A4
# The Phase-18 functions above (suffix _phase18) are kept unchanged for history and differential testing.  The functions
# below compute the same quantities with src/rigorous_interval.py: exact rationals with outward dyadic rounding, no float,
# no decimal.  They depend on assumption A1 only (exact int/Fraction arithmetic) and on the facts proved in
# A5_RIGOROUS_PROOF.md.  Outputs are Fractions (same keys as before).
from . import rigorous_interval as _RI

def _bits(prec_digits: int) -> int:
    return int(prec_digits * 3.33) + 24


def _finish_bracket(br: dict, p: int) -> dict:
    rd, ru = _RI.rd, _RI.ru
    zl, zh, t2 = br["z_in_lo"], br["z_in_hi"], br["tail2_hi"]
    if zl <= 0 or zl > zh or t2 < 0 or any(br["rho_lo"][x] > br["rho_hi"][x] for x in br["rho_lo"]):
        raise ValueError("inconsistent bracket (empty interval or non-positive normaliser)")
    ztot_hi = zh + t2
    br["untrunc_lo"] = {x: rd(v / ztot_hi, p) for x, v in br["rho_lo"].items()}
    br["untrunc_hi"] = {x: ru(v / zl, p) for x, v in br["rho_hi"].items()}
    br["trunc_lo"] = {x: rd(v / zh, p) for x, v in br["rho_lo"].items()}
    br["trunc_hi"] = {x: ru(v / zl, p) for x, v in br["rho_hi"].items()}
    br["eps_out_hi"] = ru(t2 / zl, p)
    br["method"] = "Phase 29.2 rigorous dyadic interval arithmetic (assumption A1 only)"
    return br


def dgauss_bracket(width: float, tau: int, prec=DPREC) -> dict:
    """Rigorous brackets for D_{Z,sigma}, sigma = the float `width` exactly; exp(-x^2/(2 sigma^2)) enclosed by
    rigorous_interval.exp_neg_point at an exact rational argument; tail sum_{x>t} rho(x) <= rho(t)/(1 - exp(-t/sigma^2))."""
    p = _bits(prec)
    w = Fraction(width)
    rho_lo, rho_hi = {}, {}
    for x in range(0, tau + 1):
        iv = _RI.exp_neg_point(Fraction(x * x) / (2 * w * w), p)
        rho_lo[x] = rho_lo[-x] = iv.lo
        rho_hi[x] = rho_hi[-x] = iv.hi
    t = tau + 1
    num_hi = _RI.exp_neg_point(Fraction(t * t) / (2 * w * w), p).hi
    q_hi = _RI.exp_neg_point(Fraction(t) / (w * w), p).hi
    den_lo = 1 - q_hi
    if den_lo <= 0:
        raise ValueError("tail bound degenerate")
    tail2_hi = _RI.ru(2 * num_hi / den_lo, p)
    z_lo = sum(rho_lo[x] for x in range(-tau, tau + 1))
    z_hi = sum(rho_hi[x] for x in range(-tau, tau + 1))
    return _finish_bracket({"rho_lo": rho_lo, "rho_hi": rho_hi, "z_in_lo": z_lo, "z_in_hi": z_hi, "tail2_hi": tail2_hi}, p)


def rgauss_bracket(width: float, tau: int, prec=DPREC) -> dict:
    """Rigorous brackets for round(Y), Y ~ N(0, s^2), s = the float `width` exactly:
    P(0) = 1 - erfc(1/(2 s sqrt 2)), P(+-k) = (erfc((2k-1)/(2 s sqrt 2)) - erfc((2k+1)/(2 s sqrt 2)))/2,
    P(|round(Y)| > tau) = erfc((2 tau + 1)/(2 s sqrt 2)); erfc enclosed by rigorous_interval.erfc_interval."""
    p = _bits(prec)
    pw = p + 32
    s = Fraction(width)
    den = _RI.sqrt_interval(_RI.I(2, 2, pw), pw) * s          # s * sqrt(2), enclosure
    cache = {}

    def E(h2):                                                 # enclosure of erfc((h2/2)/(s sqrt 2)), h2 odd >= 1
        if h2 not in cache:
            y = _RI.I(Fraction(h2, 2), None, pw) / den           # y in [y.lo, y.hi]; erfc decreasing
            cache[h2] = (_RI.erfc_interval(y.hi, pw).lo, _RI.erfc_interval(y.lo, pw).hi)
        return cache[h2]
    rho_lo, rho_hi = {}, {}
    for k in range(0, tau + 1):
        if k == 0:
            l, h = E(1)
            plo, phi = 1 - h, 1 - l
        else:
            al, ah = E(2 * k - 1); bl, bh = E(2 * k + 1)
            plo, phi = (al - bh) / 2, (ah - bl) / 2
        plo = max(plo, Fraction(0))
        rho_lo[k] = rho_lo[-k] = _RI.rd(plo, pw); rho_hi[k] = rho_hi[-k] = _RI.ru(phi, pw)
    z_lo = sum(rho_lo[x] for x in range(-tau, tau + 1))
    z_hi = sum(rho_hi[x] for x in range(-tau, tau + 1))
    tail2_hi = E(2 * tau + 1)[1]
    return _finish_bracket({"rho_lo": rho_lo, "rho_hi": rho_hi, "z_in_lo": z_lo, "z_in_hi": z_hi, "tail2_hi": tail2_hi}, p)


def _dec_floor(x: Fraction, digits: int) -> Decimal:
    """Largest decimal with `digits` digits after the point that is <= x (pure integer arithmetic)."""
    v = (x.numerator * 10 ** digits) // x.denominator
    return Decimal(v).scaleb(-digits, _C(ROUND_FLOOR, len(str(abs(v))) + 5))


def _dec_ceil(x: Fraction, digits: int) -> Decimal:
    v = -((-x.numerator * 10 ** digits) // x.denominator)
    return Decimal(v).scaleb(-digits, _C(ROUND_CEILING, len(str(abs(v))) + 5))


def _pi_bracket(prec):
    iv = _RI.pi_interval(_bits(prec))
    return _dec_floor(iv.lo, prec + 5), _dec_ceil(iv.hi, prec + 5)


def _erfc_bracket(y, prec=DPREC):
    """[lo, hi] (Decimals) containing erfc(y) for y >= 0 given exactly (Decimal or Fraction); Phase 29.2 rigorous
    version (the Phase-18 heuristic allowance, assumption A5, is no longer used)."""
    iv = _RI.erfc_interval(Fraction(y), _bits(prec))
    if iv.hi == 0:
        return Decimal(0), Decimal(0)
    e = _RI._ilog2(iv.hi)
    digits = prec + 10 + max(0, int(-e * 0.30103) + 2)          # enough fractional digits for `prec` significant ones
    return _dec_floor(iv.lo, digits), _dec_ceil(iv.hi, digits)


def gaussian_bracket(kind: str, width: float, tau: int) -> dict:
    if not (isinstance(width, float) or isinstance(width, int)) or not math.isfinite(width) or width <= 0:
        raise ValueError("width must be a finite positive number")
    if kind == "dgauss":
        return dgauss_bracket(float(width), tau)
    if kind == "rgauss":
        return rgauss_bracket(float(width), tau)
    raise ValueError("kind must be 'dgauss' or 'rgauss'")


def gaussian_outside_mass_upper(e: Distribution) -> Fraction:
    w = e.params["sigma"] if e.name == "dgauss" else e.params["s"]
    return gaussian_bracket(e.name, w, e.params["tau"])["eps_out_hi"]


def gaussian_pmf_bracket(kind: str, width: float, tail: float = 1e-40, digits: int = 60):
    """Compatibility wrapper (Phase 13 API): untruncated-law brackets on |x| <= tau and the outside mass."""
    tau = max(1, int(math.ceil(width * math.sqrt(2 * math.log(1 / tail)))) + 1)
    br = gaussian_bracket(kind, width, tau)
    return br["untrunc_lo"], br["untrunc_hi"], br["eps_out_hi"]


def _phi_decimal(x: Decimal, digits: int) -> Decimal:
    """Midpoint of a rigorous bracket of the standard normal CDF (display / tests only)."""
    y = abs(x) / Decimal(2).sqrt()
    lo, hi = _erfc_bracket(y)
    with localcontext(_C(ROUND_HALF_EVEN, DPREC + 40)):
        e = (lo + hi) / 2
        return 1 - e / 2 if x >= 0 else e / 2


def interval_dfr(e: Distribution, m: int, q: int, prec: int = 160, gaussian_tail: float = None) -> dict:
    """Certified DFR bracket with no floating point anywhere (Phase 18: Gaussian brackets with directed decimal
    rounding at the law's own window tau and exact sigma; outside mass as an exact rational; directed float output).
    `gaussian_tail` is ignored (kept for API compatibility): the window is the one stored in the distribution.
    Precision limit (Phase 18 finding): with a fixed relative working precision of `prec` bits the floor/ceil rescaling
    discards entries below ~2^-prec of the largest one, so for extremely small DFRs the bracket is valid but trivial
    (e.g. CBD(4), m=256, q=3079: [0, 1.1e-47] at 160 bits for a DFR of 1e-358).  prec="auto" doubles the precision
    until the relative width is below 1e-12 (or 8192 bits)."""
    if prec == "auto":
        p = 160
        while True:
            res = interval_dfr(e, m, q, prec=p)
            if (res["lower"] > 0 and (res["upper"] - res["lower"]) <= res["upper"] * Fraction(1, 10 ** 12)) or p >= 8192:
                res["prec_used"] = p
                return res
            p *= 2
    validate_distribution(e)
    if not isinstance(m, int) or isinstance(m, bool) or m < 1:
        raise ValueError("m must be an int >= 1")
    if e.exact:
        pmf_lo = pmf_hi = e.pmf_fraction()
        eps_out = Fraction(0)
    else:
        w = e.params["sigma"] if e.name == "dgauss" else e.params["s"]
        br = gaussian_bracket(e.name, w, e.params["tau"])
        pmf_lo, pmf_hi, eps_out = br["untrunc_lo"], br["untrunc_hi"], br["eps_out_hi"]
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
    # outside the window: P(some e_i outside) <= m * eps_out (union bound), added to the upper bound only
    upper = Fraction(num_hi, den) + m * eps_out
    return {"lower": lower, "upper": upper,
            "lower_float_down": frac_down(lower), "upper_float_up": frac_up(upper),
            "log10_lower_approx": _log10_frac(lower), "log10_upper_approx": _log10_frac(upper),
            "log10_lower": _log10_frac(lower), "log10_upper": _log10_frac(upper),
            "rel_width": frac_up((upper - lower) / upper) if upper > 0 else 0.0,
            "method": f"integer interval arithmetic, Kronecker multiplication, {prec}-bit working precision"}


def _log10_frac(x: Fraction) -> float:
    """log10 of a positive rational for DISPLAY (float accuracy, not a certified bound)."""
    if x <= 0:
        return float("-inf")
    n, d = x.numerator, x.denominator
    sh = max(n.bit_length(), d.bit_length()) - 1000
    if sh > 0:
        return math.log10(n >> sh) - math.log10(d >> sh) if (n >> sh) and (d >> sh) else (math.log10(n) - math.log10(d))
    return math.log10(n) - math.log10(d)


# =====================================================================================  log-domain bounds
def log10_hoeffding_bound(e: Distribution, m: int, a: int) -> float:
    """log10 of Hoeffding's bound exp(-a^2/(2 m B^2)) on P(S >= a), computed in the log domain
    (no underflow).  For a truncated law, B is the truncation point and m*eps_out must be added."""
    B = e.bound
    return -(a * a) / (2.0 * m * B * B) / math.log(10)


def log_chernoff_certified(e: Distribution, m: int, a, theta, digits: int = DPREC) -> Fraction:
    """Rigorous upper bound on ln P(S >= a) from P(S >= a) <= E[exp(theta S)] exp(-theta a), theta >= 0
    (Markov's inequality needs theta >= 0; P18-04: negative theta was accepted before and gave invalid values).
    For a <= 0 the trivial bound 0 = ln 1 is returned.  Directed rounding throughout (D1-D3); exact laws only.
    This is a ONE-SIDED (right-tail) bound; two-sided events need a separate bound for each tail plus a union bound."""
    validate_distribution(e)
    if not e.exact:
        raise ValueError("certified Chernoff needs an exact law")
    if not isinstance(m, int) or isinstance(m, bool) or m < 1:
        raise ValueError("m must be an int >= 1")
    th = Fraction(theta)                 # exact (raises on NaN/inf)
    if th < 0:
        raise ValueError("theta must be >= 0 for a right-tail Chernoff bound")
    a = Fraction(a)
    if a <= 0 or th == 0:
        return Fraction(0)
    X = per_term(e).pmf_fraction()
    F, Cc = _C(ROUND_FLOOR, digits), _C(ROUND_CEILING, digits)
    mgf_hi = Decimal(0)
    for x, p in X.items():
        # exp(theta x): argument bracket, exp upper
        arg_hi = Cc.divide(Decimal(th.numerator * x), Decimal(th.denominator))
        with localcontext(_C(ROUND_HALF_EVEN, digits)):
            ex = arg_hi.exp()
        ex_hi = _widen(ex, digits)[1]
        p_hi = Cc.divide(Decimal(p.numerator), Decimal(p.denominator))
        mgf_hi = Cc.add(mgf_hi, Cc.multiply(p_hi, ex_hi))
    with localcontext(_C(ROUND_HALF_EVEN, digits)):
        ln = mgf_hi.ln()
    r = Decimal(10) ** (1 - digits)
    ln_hi = Cc.add(ln, Cc.multiply(abs(ln), r)) if ln != 0 else Decimal(0)
    val = Fraction(Cc.multiply(m, ln_hi)) - th * a        # exact subtraction in rationals
    return val


def log10_bracket(x: Fraction, digits: int = 50):
    """Rigorous [lo, hi] for log10(x), x > 0 rational (decimal ln correctly rounded, widened; D1-D3)."""
    x = Fraction(x)
    if x <= 0:
        raise ValueError("x must be > 0")
    with localcontext(_C(ROUND_HALF_EVEN, digits)):
        ln_n = Decimal(x.numerator).ln(); ln_d = Decimal(x.denominator).ln(); ln10 = Decimal(10).ln()
    r = Decimal(10) ** (1 - digits)
    F, Cc = _C(ROUND_FLOOR, digits), _C(ROUND_CEILING, digits)
    nl, nh = F.subtract(ln_n, abs(ln_n) * r), Cc.add(ln_n, abs(ln_n) * r)
    dl, dh = F.subtract(ln_d, abs(ln_d) * r), Cc.add(ln_d, abs(ln_d) * r)
    tl, th = F.subtract(ln10, ln10 * r), Cc.add(ln10, ln10 * r)
    num_lo, num_hi = F.subtract(nl, dh), Cc.subtract(nh, dl)
    lo = F.divide(num_lo, th if num_lo >= 0 else tl)
    hi = Cc.divide(num_hi, tl if num_hi >= 0 else th)
    return frac_down(Fraction(lo)), frac_up(Fraction(hi))
