"""(Library copy used by tests; phase21/perkey_lib.py is the frozen script version.) Exact per-key DFR law via the (T, histogram) reduction, and moments via a mod-q 2-D recursion (Phase 21)."""
import math
from fractions import Fraction
import numpy as np
from . import exact_probability as ep


def class_probs(e):
    """P(|e| = k), k = 0..B, for a symmetric exact law."""
    p = e.pmf_fraction(); B = e.bound
    pi = [p.get(0, Fraction(0))] + [p.get(k, Fraction(0)) + p.get(-k, Fraction(0)) for k in range(1, B + 1)]
    assert sum(pi) == 1 and all(p.get(k, 0) == p.get(-k, 0) for k in range(1, B + 1)), "symmetric exact law required"
    return pi


def _compositions(m, parts):
    if parts == 1:
        yield (m,); return
    for i in range(m + 1):
        for rest in _compositions(m - i, parts - 1):
            yield (i,) + rest


def perkey_law(e, m, q, min_logw=-745.0):
    """Return (values, weights) of DFR(e) over e ~ law^m (float64 values; weights sum to ~1).
    Uses Lemma: DFR(e) = sum_w P(W=w) f((T+w)/2), W and T i.i.d. given the |e| histogram."""
    pi = class_probs(e); B = len(pi) - 1
    lp = [math.log(float(x)) if x > 0 else -math.inf for x in pi]
    f = np.array([float(x) for x in ep.failure_weights_mod_q(q)])
    lgm = math.lgamma(m + 1)
    vals, wts = [], []
    active = [k for k in range(B + 1) if pi[k] > 0]
    for comp in _compositions(m, len(active)):
        n = dict(zip(active, comp))
        lw = lgm + sum(-math.lgamma(c + 1) + (c * lp[k] if c else 0.0) for k, c in n.items())
        if lw < min_logw:
            continue
        W = np.array([1.0]); L = 0
        for k, c in n.items():
            if k == 0 or c == 0:
                continue
            b = np.array([math.comb(c, j) for j in range(c + 1)], float) / 2.0 ** c
            bs = np.zeros(2 * k * c + 1); bs[::2 * k] = b                     # values k(2j - c)
            W = np.convolve(W, bs); L += k * c
        wlo = -L
        # g(t) = sum_w P(W=w) f((t+w)/2) for t in [-L, L]; t+w even
        idx = np.arange(-2 * L, 2 * L + 1)
        fv = np.where(idx % 2 == 0, f[(idx // 2) % q], 0.0)
        g = np.correlate(fv, W, mode='valid')                                # g[j] = sum_i fv[i+j] W[i]
        tw = W                                                               # law of T equals law of W
        nz = tw > 0
        vals.append(g[nz]); wts.append(math.exp(lw) * tw[nz])
    v = np.concatenate(vals); w = np.concatenate(wts)
    o = np.argsort(v, kind='stable'); return v[o], w[o]


def summarise(v, w, exact_mean=None):
    w = w / w.sum(); cw = np.cumsum(w)
    qf = lambda p: float(v[min(np.searchsorted(cw, p), len(v) - 1)])
    mean = float((v * w).sum()); var = float(((v - mean) ** 2 * w).sum())
    med = qf(0.5)
    out = {"mean": mean, "median": med, "q01": qf(0.01), "q10": qf(0.10), "q90": qf(0.90), "q99": qf(0.99), "q999": qf(0.999),
           "variance": var, "cv": math.sqrt(var) / mean if mean > 0 else float('nan'),
           "P_gt_mean": float(w[v > mean].sum()), "log10_mean_over_median": (math.log10(mean / med) if med > 0 and mean > 0 else float('inf')),
           "atoms": int(len(v))}
    if exact_mean is not None:
        out["rel_err_mean_vs_exact"] = float(abs(mean - float(exact_mean)) / float(exact_mean)) if exact_mean > 0 else None
    return out


def moments_modq(e, m, q):
    """E[DFR(e)] and E[DFR(e)^2] by the mod-q recursion on the joint law of (S mod q, S' mod q), S, S' sharing e and using
    independent r, r'.  Float64, non-negative terms only (relative rounding error <= ~m*q*u)."""
    p = e.pmf_float(); xs = np.arange(e.lo, e.hi + 1)
    J = np.zeros((q, q)); J[0, 0] = 1.0
    for _ in range(m):
        N = np.zeros((q, q))
        for x, px in zip(xs, p):
            if px == 0: continue
            a = int(x) % q
            # (r e, r' e) in {(0,0),(x,0),(0,x),(x,x)} each with prob 1/4
            N += 0.25 * px * (J + np.roll(J, a, axis=0) + np.roll(J, a, axis=1) + np.roll(np.roll(J, a, axis=0), a, axis=1))
        J = N
    f = np.array([float(x) for x in ep.failure_weights_mod_q(q)])
    m1 = float((J.sum(axis=1) * f).sum())
    m2 = float(f @ J @ f)
    return m1, m2
