"""Phase 30 unit tests (fast subset of phase30/verify_phase30.py)."""
import os, sys
from fractions import Fraction as F
from math import comb
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "phase30"))
import bl_exact as X
import bl_theorems as T


def q_for(L, r):
    for q in range(4 * (L - 1) + 2, 4 * (L - 1) + 6):
        if q % 4 == r:
            return q


@pytest.mark.parametrize("q", range(4, 120))
def test_step_form(q):
    h = q // 2
    assert all(X.fail_weight(q, s) == T.step_f(q, s) for s in range(-h, h + 1))
    assert X.alphas_from_decoder(q) == T.alphas(q)


def test_step_form_fails_beyond_h():
    assert any(X.fail_weight(q, s) != T.step_f(q, s) for q in range(4, 30) for s in range(q // 2 + 1, q))


@pytest.mark.parametrize("q", [9, 10, 11, 12, 13])
@pytest.mark.parametrize("m", [2, 3, 4])
def test_bruteforce_theorem1_ternary(q, m):
    chi = X.ternary(F(1, 2)); rho = F(1, 3)
    keys = X.brute_force_perkey(chi, m, rho, q)
    pD = sum(pe for pe, d in keys if d > 0)
    assert pD == T.prob_nonzero_general(chi, m, q)
    if m < T.L_of(q) + T.L_minus(q):
        assert pD == T.prob_nonzero_ternary(F(1, 2), m, q)


def test_rho_one_breaks_theorem1():
    # with rho = 1 the selection is deterministic: DFR(e) = f(sum e), so the criterion of Theorem 1 fails
    q, m = 13, 4
    chi = X.ternary(F(1, 2))
    keys = X.brute_force_perkey(chi, m, F(1), q)
    pD = sum(pe for pe, d in keys if d > 0)
    assert pD != T.prob_nonzero_general(chi, m, q)


@pytest.mark.parametrize("r", range(4))
@pytest.mark.parametrize("Delta", [0, 1, 2, 3])
def test_ternary_boundary_exact(r, Delta):
    p, rho = F(1, 2), F(1, 2); chi = X.ternary(p); L = 12; q = q_for(L, r); m = L + Delta
    E_closed = T.total_dfr_ternary_closed(p, rho, m, q)
    assert E_closed == X.total_dfr(chi, m, rho, q)
    PD = T.prob_nonzero_ternary(p, m, q)
    Lm = T.L_minus(q)
    cls = [c for side, c in X.boundary_classes(chi, m, m - L, m - Lm) if X.sigma_plus(c) >= L or X.sigma_minus(c) >= Lm]
    assert sum(X.class_prob(c, chi) for c in cls) == PD
    good = [(X.class_prob(c, chi), X.dfr_of_counts(c, rho, q) / rho ** L) for c in cls
            if X.sigma_plus(c) == L or (T.alphas(q)[1] > 0 and X.sigma_minus(c) == L)]
    PG = sum(w for w, v in good)
    law = {}
    for w, v in good:
        law[v] = law.get(v, 0) + w / PG
    assert law == {k: v for k, v in T.limit_law_ternary(p, rho, Delta, q).items() if v}


def test_mismatch_ratio_cbd1():
    # CBD(1), rho = 1/2: limit of the conditional mean is abar for every Delta; E W = abar (5/6)^Delta
    for Delta in range(5):
        assert T.limit_cond_mean_ternary(F(1, 2), F(1, 2), Delta, 12) == F(1, 2)
        assert T.mean_limit_law_ternary(F(1, 2), F(1, 2), Delta, 12) == F(1, 2) * F(5, 6) ** Delta
        assert T.mismatch_ratio(F(1, 2), F(1, 2), Delta) == F(6, 5) ** Delta


def test_moment_regimes():
    assert T.moment_regime(1, 3, 1) == "mismatch" and T.moment_regime(2, 3, 1) == "diverges"
    assert T.moment_regime(1, 5, 2) == "converges" and T.moment_regime(2, 5, 2) == "mismatch"
    assert T.moment_regime(3, 1, 2) == "converges"
    assert T.exponent_e(3, 4, 2) - 4 == 2
