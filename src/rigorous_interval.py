"""Rigorous interval arithmetic on dyadic rationals (Phase 29.2; replaces assumption A5).

Every quantity is an interval [lo, hi] of Python ``Fraction`` values with power-of-two denominators.  Arithmetic on the
endpoints is exact (``Fraction``/``int``, assumption A1 only); after each operation the endpoints are rounded OUTWARD to
``p`` significant bits by integer floor/ceiling division.  No floating-point number and no ``decimal`` operation is used,
so the enclosures depend on A1 and on the mathematical facts proved in ``A5_RIGOROUS_PROOF.md``:

  (E) exp(-t), 0 <= t <= 1/2: the Taylor series is alternating with decreasing terms, so exp(-t) lies between any two
      consecutive partial sums; exp(-a) = exp(-a/2^k)^(2^k).
  (P) pi = 16 atan(1/5) - 4 atan(1/239); each arctan series is alternating with decreasing terms.
  (S) erf series: for k + 1 >= y^2 the terms y^(2k+1)/(k!(2k+1)) decrease, so the tail is alternating-decreasing.
  (C) erfc(y) = exp(-y^2) / (sqrt(pi) K(y)), K = y + (1/2)/(y + 1/(y + (3/2)/(y + ...))); every tail of this continued
      fraction is a ratio of positive repeated integrals i^n erfc(y), hence K lies between consecutive approximants
      cf(N-1) and cf(N) for every N >= 1 (no convergence theorem needed for validity).
"""
from __future__ import annotations

from fractions import Fraction as Fr
from math import isqrt

__all__ = ["I", "rd", "ru", "exp_neg", "exp_neg_point", "pi_interval", "sqrt_interval", "erfc_interval"]

# Test hooks (adversarial tests only; None = production behaviour).  _TEST_STOP_BITS forces early termination of the
# series (term < 2^-bits), _TEST_GUARD_BITS replaces the extra working precision.  Correct code must still return valid
# (wider) enclosures under both; this lets tests detect defects that the production guard digits would otherwise hide.
_TEST_STOP_BITS = None
_TEST_GUARD_BITS = None


def _eps(default_bits: int) -> Fr:
    return Fr(1, 1 << (default_bits if _TEST_STOP_BITS is None else _TEST_STOP_BITS))


def _ilog2(x: Fr) -> int:
    """floor(log2 |x|) for x != 0, exactly."""
    n, d = abs(x.numerator), x.denominator
    e = n.bit_length() - d.bit_length()
    # 2^e <= n/d < 2^(e+1) after correction
    if e >= 0:
        if n < d << e:
            e -= 1
    else:
        if n << -e < d:
            e -= 1
    return e


def rd(x: Fr, p: int) -> Fr:
    """Largest dyadic with p significant bits that is <= x (exact integer floor)."""
    x = Fr(x)
    if x == 0:
        return x
    s = p - 1 - _ilog2(x)
    if s >= 0:
        return Fr((x.numerator << s) // x.denominator, 1 << s)
    return Fr((x.numerator // (x.denominator << -s)) << -s)


def ru(x: Fr, p: int) -> Fr:
    """Smallest dyadic with p significant bits that is >= x."""
    return -rd(-Fr(x), p)


class I:
    """Closed interval [lo, hi] of rationals; operations round outward to p bits."""
    __slots__ = ("lo", "hi", "p")

    def __init__(self, lo, hi=None, p: int = 256):
        lo = Fr(lo)
        hi = lo if hi is None else Fr(hi)
        if lo > hi:
            raise ValueError("empty interval")
        self.lo, self.hi, self.p = lo, hi, p

    def _new(self, lo, hi, p=None):
        p = p or self.p
        return I(rd(lo, p), ru(hi, p), p)

    @staticmethod
    def _c(x, p):
        return x if isinstance(x, I) else I(x, x, p)

    def __add__(self, o):
        o = self._c(o, self.p); return self._new(self.lo + o.lo, self.hi + o.hi)
    __radd__ = __add__

    def __neg__(self):
        return I(-self.hi, -self.lo, self.p)

    def __sub__(self, o):
        o = self._c(o, self.p); return self._new(self.lo - o.hi, self.hi - o.lo)

    def __rsub__(self, o):
        return self._c(o, self.p) - self

    def __mul__(self, o):
        o = self._c(o, self.p)
        c = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi)
        return self._new(min(c), max(c))
    __rmul__ = __mul__

    def __truediv__(self, o):
        o = self._c(o, self.p)
        if o.lo <= 0 <= o.hi:
            raise ZeroDivisionError("divisor interval contains 0")
        c = (self.lo / o.lo, self.lo / o.hi, self.hi / o.lo, self.hi / o.hi)
        return self._new(min(c), max(c))

    def __rtruediv__(self, o):
        return self._c(o, self.p) / self

    def hull(self, o):
        return I(min(self.lo, o.lo), max(self.hi, o.hi), self.p)

    def contains(self, x) -> bool:
        return self.lo <= Fr(x) <= self.hi

    def rel_width(self):
        m = max(abs(self.lo), abs(self.hi))
        return (self.hi - self.lo) / m if m else Fr(0)

    def __repr__(self):
        return f"I[{float(self.lo)!r}, {float(self.hi)!r}]"


# ------------------------------------------------------------------------------------------------ exp(-a)
def exp_neg_point(a, p: int = 256) -> I:
    """Enclosure of exp(-a) for an exact rational a >= 0 (fact E)."""
    a = Fr(a)
    if a < 0:
        raise ValueError("a must be >= 0")
    if a == 0:
        return I(1, 1, p)
    k = 0
    while a / (1 << k) > Fr(1, 2):
        k += 1
    pw = p + (2 * k + 24 if _TEST_GUARD_BITS is None else _TEST_GUARD_BITS)   # squaring doubles the relative width
    t = I(a / (1 << k), None, pw)               # exact point (a / 2^k), rounded outward to pw bits
    term = I(1, 1, pw)
    s_prev = I(1, 1, pw)                        # S_0
    j = 0
    eps = _eps(pw + 8)
    while True:
        j += 1
        term = term * t / j                     # enclosure of t^j / j!  (t >= 0)
        s_new = s_prev - term if j % 2 else s_prev + term
        if term.hi < eps:
            res = s_prev.hull(s_new)            # exp(-t) between S_{j-1} and S_j  (alternating, decreasing; t <= 1/2)
            break
        s_prev = s_new
    for _ in range(k):
        res = I(rd(res.lo * res.lo, pw), ru(res.hi * res.hi, pw), pw)     # positive interval: [lo^2, hi^2]
    return I(rd(res.lo, p), ru(res.hi, p), p)


def exp_neg(a: I, p: int = None) -> I:
    """Enclosure of exp(-x) for all x in the interval a (a.lo >= 0); exp(-x) is decreasing."""
    p = p or a.p
    return I(exp_neg_point(a.hi, p).lo, exp_neg_point(a.lo, p).hi, p)


# ------------------------------------------------------------------------------------------------ pi, sqrt
_PI_CACHE = {}


def _atan_inv_exact(n: int, eps: Fr):
    """(S_j, S_{j+1}) consecutive exact partial sums of atan(1/n) = sum (-1)^j / ((2j+1) n^(2j+1)), with term < eps."""
    s = Fr(0); j = 0
    while True:
        term = Fr(1, (2 * j + 1) * n ** (2 * j + 1))
        s_new = s + term if j % 2 == 0 else s - term
        if term < eps and j > 0:
            return s, s_new
        s = s_new; j += 1


def pi_interval(p: int = 256) -> I:
    """Enclosure of pi (fact P): Machin's formula with exact rational partial sums."""
    key = (p, _TEST_STOP_BITS)
    if key not in _PI_CACHE:
        eps = _eps(p + 16)
        a0, a1 = _atan_inv_exact(5, eps); b0, b1 = _atan_inv_exact(239, eps)
        A = I(min(a0, a1), max(a0, a1), p + 16); B = I(min(b0, b1), max(b0, b1), p + 16)
        v = 16 * A - 4 * B
        _PI_CACHE[key] = I(rd(v.lo, p), ru(v.hi, p), p)
    return _PI_CACHE[key]


def sqrt_interval(x: I, p: int = None) -> I:
    """Enclosure of sqrt on a positive interval by integer square roots (isqrt is exact floor)."""
    p = p or x.p
    if x.lo < 0:
        raise ValueError("sqrt of a negative interval")
    s = 2 * p + 8 - _ilog2(x.hi) if x.hi > 0 else 2 * p
    s += s % 2
    sc = 1 << s
    lo_num = (x.lo.numerator * sc) // x.lo.denominator
    hi_num = -((-x.hi.numerator * sc) // x.hi.denominator)
    lo = Fr(isqrt(lo_num), 1 << (s // 2))
    r = isqrt(hi_num)
    if r * r < hi_num:
        r += 1
    hi = Fr(r, 1 << (s // 2))
    return I(rd(lo, p), ru(hi, p), p)


# ------------------------------------------------------------------------------------------------ erfc
SERIES_MAX_Y = 8


def _erf_series_sum(y: I, pw: int) -> I:
    """Enclosure of sum_k (-1)^k y^(2k+1)/(k!(2k+1)) (= sqrt(pi)/2 erf(y)) for 0 <= y <= SERIES_MAX_Y (fact S)."""
    y2 = y * y
    k0 = int(y2.hi) + 1                          # for k + 1 >= y^2 the terms decrease
    term = y                                     # y^(2k+1)/k!, k = 0
    s_prev = y                                   # partial sum S_0
    eps = _eps(pw + 8)
    k = 0
    while True:
        k += 1
        term = term * y2 / k
        add = term / (2 * k + 1)
        s_new = s_prev - add if k % 2 else s_prev + add
        if k >= k0 and add.hi < eps:
            return s_prev.hull(s_new)
        s_prev = s_new


def _cf_K(y: I, N: int) -> I:
    """Interval evaluation of cf(N) = y + (1/2)/(y + 1/(y + ... + (N/2)/y))."""
    f = y
    for kk in range(N, 0, -1):
        f = y + Fr(kk, 2) / f
    return f


def erfc_interval(y, p: int = 256) -> I:
    """Enclosure of erfc(y) for an exact rational y >= 0 (facts S, C, E, P)."""
    y = Fr(y)
    if y < 0:
        raise ValueError("y must be >= 0")
    if y == 0:
        return I(1, 1, p)
    if y <= SERIES_MAX_Y:
        pw = p + int(y * y * 3) + 40                # cancellation: largest term ~ e^(y^2), and 1 - erf loses ~ y^2/ln 2 bits
        Y = I(y, None, pw)
        sp = sqrt_interval(pi_interval(pw + 8), pw)
        erf = 2 * _erf_series_sum(Y, pw) / sp
        res = 1 - erf
        if res.lo < 0:
            res = I(0, res.hi, pw)
        return I(rd(res.lo, p), ru(res.hi, p), p)
    pw = p + 40
    Y = I(y, None, pw)
    sp = sqrt_interval(pi_interval(pw + 8), pw)
    e = exp_neg(Y * Y, pw)
    N = 16
    target = Fr(1, 1 << (p + 4))
    while True:
        K = _cf_K(Y, N - 1).hull(_cf_K(Y, N))       # K(y) between consecutive approximants (fact C)
        if K.rel_width() < target or N > 1 << 17:
            break
        N *= 2
    res = e / (sp * K)
    return I(rd(res.lo, p), ru(res.hi, p), p)


# ------------------------------------------------------------------------------------------------ ln, log10
def _atanh_exact(z: Fr, eps: Fr):
    """Exact rational [S_n, S_n + tail] containing atanh(z), 0 <= z < 1: sum z^(2k+1)/(2k+1) with positive terms and
    tail <= z^(2n+3) / ((2n+3)(1 - z^2))."""
    s = Fr(0); t = z; k = 0
    while True:
        s += t / (2 * k + 1)
        k += 1
        t = t * z * z
        tail = t / ((2 * k + 1) * (1 - z * z))
        if tail < eps:
            return s, s + tail


def ln_interval(x, p: int = 256) -> I:
    """Enclosure of ln(x) for an exact rational x > 0: x = m 2^e, 1 <= m < 2, ln m = 2 atanh((m-1)/(m+1)),
    ln 2 = 2 atanh(1/3)."""
    x = Fr(x)
    if x <= 0:
        raise ValueError("x must be > 0")
    e = _ilog2(x)
    m = x / Fr(2) ** e
    eps = Fr(1, 1 << (p + 20))
    a0, a1 = _atanh_exact((m - 1) / (m + 1), eps)
    b0, b1 = _atanh_exact(Fr(1, 3), eps / (abs(e) + 1))
    lo = 2 * a0 + 2 * e * (b0 if e >= 0 else b1)
    hi = 2 * a1 + 2 * e * (b1 if e >= 0 else b0)
    return I(rd(lo, p), ru(hi, p), p)


def log10_interval(x, p: int = 256) -> I:
    """Enclosure of log10(x) = ln(x)/ln(10) for an exact rational x > 0."""
    return ln_interval(x, p + 16) / ln_interval(10, p + 16)
