"""Phase 30 -- closed forms stated in MAIN_THEOREMS.md (Claude's derivation).
These are the *claims*; phase30/bl_exact.py is the independent exact ground truth they are tested against."""
from fractions import Fraction as F
from math import comb, factorial

HALF = F(1, 2)
ALPHA_TABLE = {0: (HALF, HALF), 1: (HALF, F(0)), 2: (F(1), F(1)), 3: (HALF, F(1))}


def L_of(q):
    return (q - 2) // 4 + 1


def alphas(q):
    return ALPHA_TABLE[q % 4]


def L_minus(q):
    return L_of(q) + (1 if alphas(q)[1] == 0 else 0)


def step_f(q, s):
    """Lemma 1 (step form), claimed valid for |s| <= h = floor(q/2)."""
    L = L_of(q); ap, am = alphas(q)
    if -L < s < L:
        return F(0)
    if s == L:
        return ap
    if s == -L:
        return am
    return F(1)


# ---------------------------------------------------------------- Theorem 1 (exact Pr[DFR(e)>0])

def binom_tail(m, a, k):
    a = F(a)
    return sum(comb(m, j) * a ** j * (1 - a) ** (m - j) for j in range(max(k, 0), m + 1))


def prob_nonzero_ternary(p, m, q):
    """Theorem 1, ternary case, under m <= h and m < L + L_-: Pr[Bin(m,p/2) >= L] + Pr[Bin(m,p/2) >= L_-]."""
    a = F(p) / 2
    return binom_tail(m, a, L_of(q)) + binom_tail(m, a, L_minus(q))


def prob_nonzero_general(chi, m, q):
    """Theorem 1, general symmetric law: Pr[Sigma+ >= L or Sigma- >= L_-] via the joint law of (Sigma+, Sigma-)."""
    step = {}
    for v, pv in chi.items():
        if pv == 0:
            continue
        key = (max(v, 0), max(-v, 0))
        step[key] = step.get(key, 0) + pv
    law = {(0, 0): F(1)}
    for _ in range(m):
        new = {}
        for (a, b), pa in law.items():
            for (x, y), px in step.items():
                k = (a + x, b + y)
                new[k] = new.get(k, 0) + pa * px
        law = new
    L, Lm = L_of(q), L_minus(q)
    return sum(pr for (a, b), pr in law.items() if a >= L or b >= Lm)


# ---------------------------------------------------------------- ternary boundary layer m = L + Delta

def sigma(q):
    return 2 if alphas(q)[1] > 0 else 1


def abar(q):
    ap, am = alphas(q)
    return (ap + am) / sigma(q)


def theta(p):
    p = F(p)
    return p / (2 - p)


def limit_law_ternary(p, rho, Delta, q):
    """Theorem 2: law of W = A (1-rho)^N, A uniform on the positive alphas, N ~ Bin(Delta, theta), independent.
    W is the limit of DFR(e)/rho^L conditional on DFR(e)>0."""
    ap, am = alphas(q); th = theta(p); rho = F(rho)
    As = [ap, am] if am > 0 else [ap]
    out = {}
    for A in As:
        for n in range(Delta + 1):
            w = A * (1 - rho) ** n
            out[w] = out.get(w, 0) + F(1, len(As)) * comb(Delta, n) * th ** n * (1 - th) ** (Delta - n)
    return out


def tv_eps(p, m, Delta):
    return Delta * theta(p) / (m - Delta + 1)


def tv_upper_bound(p, m, Delta, q):
    """Theorem 2(iii): d_TV <= eps/(1-eps) (alpha_- > 0) or 2 eps/(1-eps) (alpha_- = 0)."""
    e = tv_eps(p, m, Delta)
    assert e < 1
    return (1 if alphas(q)[1] > 0 else 2) * e / (1 - e)


def limit_cond_mean_ternary(p, rho, Delta, q):
    """Theorem 3: lim E[DFR(e)/rho^L | DFR(e)>0]."""
    p, rho = F(p), F(rho)
    return abar(q) * (2 * (1 - rho * p) / (2 - p)) ** Delta


def mean_limit_law_ternary(p, rho, Delta, q):
    p, rho = F(p), F(rho)
    return abar(q) * (1 - theta(p) * rho) ** Delta


def mismatch_ratio(p, rho, Delta):
    p, rho = F(p), F(rho)
    return ((2 - 2 * rho * p) / (2 - p - rho * p)) ** Delta


def trinomial_point(m, u, d):
    """Pr[S = m - d] for S a sum of m i.i.d. {-1: u, 0: 1-2u, +1: u} (exact closed form)."""
    u = F(u)
    tot = F(0)
    for b in range(d // 2 + 1):
        a = m - d + b; z = d - 2 * b
        if a < 0:
            continue
        tot += F(factorial(m), factorial(a) * factorial(b) * factorial(z)) * u ** (a + b) * (1 - 2 * u) ** z
    return tot


def total_dfr_ternary_closed(p, rho, m, q):
    """Theorem 3 (exact part): E DFR = (alpha_+ + alpha_-) Pr[S=L] + 2 Pr[S >= L+1], valid for m <= h."""
    u = F(rho) * F(p) / 2
    L = L_of(q); ap, am = alphas(q); D = m - L
    if D < 0:
        return F(0)
    PL = trinomial_point(m, u, D)
    Pgt = sum(trinomial_point(m, u, d) for d in range(D))
    return (ap + am) * PL + 2 * Pgt


def moment_limit_ternary(p, rho, Delta, q, s):
    """Theorem 4 for s < 1 (limit), s == 1 (Theorem 3), returns None for s > 1 (divergent)."""
    ap, am = alphas(q); th = theta(p); rho = F(rho)
    if s == 1:
        return float(limit_cond_mean_ternary(p, rho, Delta, q))
    if s > 1:
        return None
    As = [ap] + ([am] if am > 0 else [])
    EA = sum(float(A) ** s for A in As) / len(As)
    return EA * (1 - float(th) + float(th) * float(1 - rho) ** s) ** Delta


def moment_C_s_ternary(p, rho, Delta, q, s):
    """Theorem 4, s > 1: E[W^s | D] ~ C_s m^{(s-1) Delta}."""
    ap, am = alphas(q)
    th = float(theta(p)); r = float(rho)
    return (float(ap) ** s + (float(am) ** s if am > 0 else 0.0)) / sigma(q) * th ** Delta * (1 - r) ** (s * Delta) \
        / factorial(Delta) ** (s - 1)


# ---------------------------------------------------------------- general bound B (Theorem 5)

def exponent_e(s, Delta, B):
    """e(s) = max_{0<=t<=Delta} t + s*floor((Delta-t)/B); E[W^s|D] = Theta(m^{e(s)-Delta})."""
    return max(t + s * ((Delta - t) // B) for t in range(Delta + 1))


def moment_regime(s, Delta, B):
    """'converges' (to E[A^s] times the limit-law factor), 'mismatch' (finite, strictly larger), 'diverges'."""
    if Delta < B or s < B:
        return "converges"
    if s == B:
        return "mismatch"
    return "diverges"
