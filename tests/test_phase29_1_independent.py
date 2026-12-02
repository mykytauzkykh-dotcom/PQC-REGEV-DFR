"""Phase 29.1 independent checks (replicating and extending the external audit's checks).
 1. exact DFR (production) vs brute force over all (e, r, mu) in REFERENCE_V2/ref2.py, q = 4..30, m = 1..3,
    symmetric / asymmetric / sparse / degenerate laws;
 2. interval and float-route certificates contain the exact DFR for CBD(1), CBD(2), Uniform(1);
 3. Gaussian pmf brackets (discrete and rounded Gaussian, widths 0.5 ... 4.0, tau = 12) contain a high-precision reference
    computed with independent series (own exp, own pi, own erf; only +,-,*,/ and integer powers of decimal are used).
    mpmath / Arb / MPFR are not installed; point 3 is a high-precision comparison, not a proof of inclusion."""
import sys
from decimal import Decimal, localcontext
from fractions import Fraction as F
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "REFERENCE_V2"))
import ref2
from src import exact_probability as ep, certified as C, noise_distributions as nd
from src.noise_distributions import Distribution

LAWS = {  # name: (lo, integer weights)
    "cbd1": (-1, (1, 2, 1)), "cbd2": (-2, (1, 4, 6, 4, 1)), "unif1": (-1, (1, 1, 1)),
    "asym_m1_0_2": (-1, (1, 1, 0, 1)), "asym_0_1": (0, (1, 1)), "sparse_m2_0_2": (-2, (1, 0, 1, 0, 1)),
    "degenerate": (0, (1,)), "minus_only": (-1, (1, 1)),
}


def as_dist(name):
    lo, w = LAWS[name]
    return Distribution(name, lo, w, sum(w), params={})


def as_law(name):
    lo, w = LAWS[name]
    return {lo + i: F(x, sum(w)) for i, x in enumerate(w) if x}


@pytest.mark.parametrize("m", [1, 2, 3])
@pytest.mark.parametrize("name", sorted(LAWS))
def test_exact_dfr_vs_brute_force(name, m):
    d, law = as_dist(name), as_law(name)
    for q in range(4, 31):
        assert ep.dfr_exact(d, m, q) == ref2.dfr(law, m, q), (name, m, q)


@pytest.mark.parametrize("name", ["cbd1", "cbd2", "unif1"])
@pytest.mark.parametrize("m", [1, 2, 3, 8, 16])
def test_interval_and_float_certificates_contain_exact(name, m):
    d = as_dist(name)
    for q in range(4, 31):
        ex = ep.dfr_exact(d, m, q)
        iv = C.interval_dfr(d, m, q, prec=160)
        assert iv["lower"] <= ex <= iv["upper"], (name, m, q)
        fl = C.float_dfr_certified(d, m, q)
        assert fl["lower_exact"] <= ex <= fl["upper_exact"], (name, m, q)


# ---------------------------------------------------------------- independent high-precision Gaussian references
P = 520


def _exp1():
    s = t = Decimal(1); k = 0
    while True:
        k += 1; t = t / k; s += t
        if t < Decimal(10) ** (-P - 5):
            return s


def _exp_neg(a: Decimal, e1):
    n = int(a); f = a - n                          # a = n + f, 0 <= f < 1
    s = t = Decimal(1); k = 0
    while True:
        k += 1; t = -t * f / k; s += t
        if abs(t) < Decimal(10) ** (-P - 5):
            break
    return s / (e1 ** n)


def _atan_inv(n):
    x = Decimal(1) / n; x2 = x * x; s = t = x; k = 1
    while True:
        t = -t * x2; k += 2; s += t / k
        if abs(t) < Decimal(10) ** (-P - 5):
            return s


def _sqrt(v: Decimal):
    x = Decimal(1.7724538509055159)                # Newton, quadratic convergence
    for _ in range(12):
        x = (x + v / x) / 2
    return x


def _erfc(y: Decimal, sqrt_pi):
    y2 = y * y; t = y; s = y; k = 0
    while True:
        k += 1; t = -t * y2 / k; add = t / (2 * k + 1); s += add
        if k > y2 + 2 and abs(add) < Decimal(10) ** (-P + 5):
            break
    return 1 - 2 * s / sqrt_pi


@pytest.fixture(scope="module")
def consts():
    with localcontext() as c:
        c.prec = P
        e1 = _exp1()
        pi = 48 * _atan_inv(18) + 32 * _atan_inv(57) - 20 * _atan_inv(239)     # Gauss's formula (not Machin's)
        return e1, pi, _sqrt(pi)


WIDTHS = [0.5, 0.7, 1.0, 1.3, 2.0, 4.0]
TAU = 12


@pytest.mark.parametrize("w", WIDTHS)
def test_dgauss_bracket_contains_reference(w, consts):
    e1, _, _ = consts
    br = C.dgauss_bracket(w, TAU)
    with localcontext() as c:
        c.prec = P
        W = Decimal(w)
        rho = {x: _exp_neg(Decimal(x * x) / (2 * W * W), e1) for x in range(-400, 401)}
        z_all = sum(rho.values()); z_in = sum(rho[x] for x in range(-TAU, TAU + 1))
        for x in range(-TAU, TAU + 1):
            un, tr = F(rho[x] / z_all), F(rho[x] / z_in)
            assert br["untrunc_lo"][x] <= un <= br["untrunc_hi"][x], (w, x)
            assert br["trunc_lo"][x] <= tr <= br["trunc_hi"][x], (w, x)
        assert F((z_all - z_in) / z_all) <= br["eps_out_hi"]


@pytest.mark.parametrize("w", WIDTHS)
def test_rgauss_bracket_contains_reference(w, consts):
    _, _, sp = consts
    br = C.rgauss_bracket(w, TAU)
    with localcontext() as c:
        c.prec = P
        S2 = Decimal(w) * _sqrt(Decimal(2))
        E = {h: _erfc(Decimal(h) / 2 / S2, sp) for h in range(1, 2 * TAU + 2, 2)}
        prob = {0: 1 - E[1]}
        for k in range(1, TAU + 1):
            prob[k] = prob[-k] = (E[2 * k - 1] - E[2 * k + 1]) / 2
        z_in = sum(prob.values())
        for x in range(-TAU, TAU + 1):
            assert br["untrunc_lo"][x] <= F(prob[x]) <= br["untrunc_hi"][x], (w, x)
            assert br["trunc_lo"][x] <= F(prob[x] / z_in) <= br["trunc_hi"][x], (w, x)
        assert abs(F(E[2 * TAU + 1]) - F(1 - z_in)) <= F(1, 10 ** 300)      # two routes to the outside mass agree
        assert F(1 - z_in) <= br["eps_out_hi"]
