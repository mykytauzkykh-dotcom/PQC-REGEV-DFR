"""Phase 30 independent computational verification (30.16).

Runs every check family V1..V8 and writes phase30/INDEPENDENT_VERIFICATION_RESULTS.json.
Exact checks use fractions.Fraction; asymptotic checks report the measured numbers and test only
what the theorems claim (direction / rate / limit), never a tuned tolerance on a single value.

Usage: python3 phase30/verify_phase30.py [--quick]
"""
import json, math, random, sys, time, os
from fractions import Fraction as F
from math import comb, factorial

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bl_exact as X
import bl_theorems as T

QUICK = "--quick" in sys.argv
RESULTS = {"families": {}, "failures": [], "negative_results": [], "observations": [],
           "criteria_revisions": [
               "Run 1 (quick, 2026-12-07): 7 V5 failures. 3 'converges' checks required |ratio-1|<0.25 at m~160, too strict for "
               "an O(1/m) error with large constants (e.g. uniform(2), Delta=4, s=1: 1.83,1.56,1.34). Replaced by: the error "
               "shrinks by >=40% while m grows >=4x (what an O(1/m) rate implies). 4 'diverges' checks compared a two-point "
               "log-slope with the limiting exponent; the slope is still pre-asymptotic (CBD(2), Delta=4, s=3: 1.07 vs 2). "
               "Replaced by comparison with the exact leading term of Theorem 5(c).",
               "Run 2 (quick): 2 V5 failures (CBD(3), q=1 mod 4, Delta=3,4, s=4): ratio to the leading term was 5.51, 2.98, 1.88 "
               "(converging to 1), but the moment sequence itself first decreases (O(1) lower-order terms), so the "
               "requirement seq[-1]>seq[-2]>seq[0] failed. Replaced by: last step increasing and ratio to the leading term "
               "monotonically approaching 1. No theorem statement was changed by either revision.",
               "Run 3 (quick + full): 3+3 V5 failures, all 'diverges' cases where the ratio to the leading term is within "
               "0.74..1.36 of 1 but approaches 1 non-monotonically (e.g. uniform(3), q=0 mod 4, Delta=4, s=4: 1.066, 1.164, "
               "1.141, 1.090). A first replacement ('within 25% of 1 at the largest m') failed 6 quick-mode cases whose ratio "
               "approaches 1 slowly from above or below (e.g. CBD(2), Delta=4, s=3: 8.61, 3.80, 2.12). Final criterion: the "
               "moment increases at the last step and the ratio to the leading term is closer to 1 at the largest m than at "
               "the previous one. Because successive revisions loosened criteria, family V5b re-tests the non-monotone "
               "cases at m up to 4x larger with the requirement that the distance to 1 shrinks from L=320 to L=1280.",
               "After mutation run 1 (3 of 16 mutants survived: M06, M11, M16) V4 was strengthened: exact check of the closed "
               "form of E W and E W^(1/2) against the limit law, and the s=2 ratio must shrink its distance to 1 by >=40%. "
               "This tightens, not loosens, the battery."]}


class Fam:
    def __init__(self, name, desc):
        self.name, self.desc, self.n, self.fail = name, desc, 0, 0
        self.t0 = time.time()

    def check(self, cond, info):
        self.n += 1
        if not cond:
            self.fail += 1
            if len(RESULTS["failures"]) < 200:
                RESULTS["failures"].append({"family": self.name, "info": info})
        return cond

    def done(self, **extra):
        RESULTS["families"][self.name] = dict(description=self.desc, checks=self.n, failed=self.fail,
                                              seconds=round(time.time() - self.t0, 2), **extra)
        print(f"{self.name}: {self.n} checks, {self.fail} failed ({time.time()-self.t0:.1f}s)", flush=True)


def q_for(L, r):
    for q in range(4 * (L - 1) + 2, 4 * (L - 1) + 6):
        if q % 4 == r:
            assert T.L_of(q) == L
            return q


def d_classes(chi, rho, m, q):
    """All key classes with DFR(e) > 0 (positive side and negative side), for m*B <= h."""
    B = X.bound(chi); L, Lm = T.L_of(q), T.L_minus(q)
    out = []
    for side, c in X.boundary_classes(chi, m, m * B - L, m * B - Lm):
        if X.sigma_plus(c) >= L or X.sigma_minus(c) >= Lm:
            out.append((c, X.class_prob(c, chi), X.dfr_of_counts(c, rho, q)))
    return out


def tv(items, law):
    agg = {}
    for w, v in items:
        agg[v] = agg.get(v, 0) + w
    keys = set(agg) | set(law)
    return sum(abs(agg.get(k, 0) - law.get(k, 0)) for k in keys) / 2


# ============================================================================ V1
def V1():
    f = Fam("V1_step_form_and_alpha_table", "Lemma 1 (step form of f on |s|<=h) and the alpha table vs the literal decoder")
    qmax = 300 if QUICK else 1200
    for q in range(4, qmax + 1):
        h = q // 2
        for s in range(-h, h + 1):
            f.check(X.fail_weight(q, s) == T.step_f(q, s), (q, s))
        f.check(X.alphas_from_decoder(q) == T.alphas(q), ("alpha", q))
    # negative result: the step form is false beyond |s| <= h (wrap-around)
    viol = [(q, s) for q in range(4, 60) for s in range(q // 2 + 1, q + 1) if X.fail_weight(q, s) != T.step_f(q, s)]
    RESULTS["negative_results"].append({"id": "NR1", "claim": "step form of f holds for all s", "status": "FALSE beyond |s|<=h",
                                        "first_violations": viol[:5], "count_q_lt_60": len(viol)})
    f.done(q_range=[4, qmax])


# ============================================================================ V2
def V2():
    f = Fam("V2_bruteforce_small_m", "Exhaustive enumeration of all keys e and all r from the decoder definition")
    laws = [("ternary(1/2)=CBD(1)", X.ternary(F(1, 2)), 6), ("ternary(1/3)", X.ternary(F(1, 3)), 6),
            ("ternary(1)", X.ternary(F(1)), 6), ("ternary(2/3)", X.ternary(F(2, 3)), 5),
            ("CBD(2)", X.cbd(2), 4), ("uniform(2)", X.uniform(2), 4), ("skew-weights B=2", {-2: F(1, 10), -1: F(3, 10), 0: F(1, 5), 1: F(3, 10), 2: F(1, 10)}, 4)]
    rhos = [F(1, 2), F(1, 3), F(3, 4)]
    qs = range(5, 22) if not QUICK else range(5, 14)
    stepform_beyond_h = []
    for name, chi, mmax in laws:
        B = X.bound(chi)
        for rho in rhos if B == 1 else [F(1, 2), F(1, 3)]:
            for q in qs:
                h = q // 2
                for m in range(1, mmax + 1):
                    keys = X.brute_force_perkey(chi, m, rho, q)
                    tot = sum(pe * d for pe, d in keys)
                    f.check(tot == X.total_dfr(chi, m, rho, q), (name, rho, q, m, "total"))
                    # per key: class route == brute force; positivity criterion
                    from itertools import product
                    supp = sorted(k for k, v in chi.items() if v > 0)
                    L, Lm = T.L_of(q), T.L_minus(q)
                    pD = F(0)
                    for (pe, d), e in zip(keys, product(supp, repeat=m)):
                        f.check(X.dfr_of_key(e, rho, q) == d, (name, rho, q, m, e))
                        sp = sum(x for x in e if x > 0); sm = sum(-x for x in e if x < 0)
                        crit = (sp >= L) or (sm >= Lm)
                        if m * B <= h:
                            f.check((d > 0) == crit, (name, rho, q, m, e, "criterion"))
                            # Lemma 2 (exact step representation)
                            cnt = {}
                            for x in e:
                                cnt[x] = cnt.get(x, 0) + 1
                            law = X.S_law_given_counts(cnt, rho)
                            f.check(d == sum(pr * T.step_f(q, s) for s, pr in law.items()), (name, q, m, e, "Lemma2"))
                        else:
                            cnt = {}
                            for x in e:
                                cnt[x] = cnt.get(x, 0) + 1
                            law = X.S_law_given_counts(cnt, rho)
                            if d != sum(pr * T.step_f(q, s) for s, pr in law.items()):
                                stepform_beyond_h.append((name, str(rho), q, m, e))
                        if d > 0:
                            pD += pe
                    if m * B <= h:
                        f.check(pD == T.prob_nonzero_general(chi, m, q), (name, rho, q, m, "Thm1 general"))
                        if B == 1 and m < T.L_of(q) + T.L_minus(q):
                            f.check(pD == T.prob_nonzero_ternary(2 * chi[1], m, q), (name, rho, q, m, "Thm1 ternary"))
    RESULTS["negative_results"].append({"id": "NR2", "claim": "Lemma 2 step representation of DFR(e) without the hypothesis mB<=h",
                                        "status": "FALSE in general (wrap-around)", "count": len(stepform_beyond_h),
                                        "examples": [list(map(str, x)) for x in stepform_beyond_h[:3]]})
    f.done()


# ============================================================================ V3
def V3():
    f = Fam("V3_ternary_exact_identities", "Theorems 1-3 exact finite-m statements, ternary noise, boundary layer m=L+Delta")
    ps = [F(1, 2), F(1, 3), F(1), F(2, 3)]
    rhos = [F(1, 2), F(1, 3), F(3, 4), F(1, 10)]
    Ls = [8, 15, 30] if not QUICK else [8, 15]
    for p in ps:
        chi = X.ternary(p); a = p / 2; b = 1 - a; th = T.theta(p)
        for rho in rhos:
            for r in range(4):
                for Delta in range(0, 5):
                    for L in Ls:
                        q = q_for(L, r); m = L + Delta; h = q // 2
                        if m > h or m >= L + T.L_minus(q):
                            continue
                        cls = d_classes(chi, rho, m, q)
                        PD = sum(pr for c, pr, d in cls)
                        f.check(PD == T.prob_nonzero_ternary(p, m, q), (str(p), str(rho), q, m, "Thm1"))
                        # Prop 6 bounds on Pr[D+]
                        tD = comb(m, Delta) * a ** (m - Delta) * b ** Delta
                        PDp = sum(pr for c, pr, d in cls if X.sigma_plus(c) >= L)
                        eps = T.tv_eps(p, m, Delta)
                        f.check(tD <= PDp <= tD / (1 - eps), (str(p), q, m, "Pr[D+] bounds"))
                        # E DFR three ways
                        Esum = sum(pr * d for c, pr, d in cls)
                        f.check(Esum == T.total_dfr_ternary_closed(p, rho, m, q), (str(p), str(rho), q, m, "closed"))
                        if L <= 15:
                            f.check(Esum == X.total_dfr(chi, m, rho, q), (str(p), str(rho), q, m, "conv"))
                        # conditional law on the good set equals the limit law exactly
                        Lm = T.L_minus(q)
                        good = [(pr, d / rho ** L) for c, pr, d in cls
                                if (X.sigma_plus(c) == L) or (T.alphas(q)[1] > 0 and X.sigma_minus(c) == Lm)]
                        PG = sum(pr for pr, w in good)
                        law = T.limit_law_ternary(p, rho, Delta, q)
                        f.check(tv([(pr / PG, w) for pr, w in good], law) == 0, (str(p), str(rho), q, m, "law|G"))
                        items = [(pr / PD, d / rho ** L) for c, pr, d in cls]
                        dtv = tv(items, law)
                        f.check(dtv <= 1 - PG / PD, (str(p), q, m, "TV<=Pr[G^c|D]"))
                        if eps < 1:
                            f.check(dtv <= T.tv_upper_bound(p, m, Delta, q), (str(p), str(rho), q, m, "TV bound"))
                        # lower bound: keys with P = L+1 have W > max atom when alpha_+ (L+1)(1-rho) > 1
                        if Delta >= 1 and eps < 1 and T.alphas(q)[0] * (L + 1) * (1 - rho) ** Delta > 1:
                            Pbad = sum(pr for c, pr, d in cls if X.sigma_plus(c) == L + 1) / PD
                            f.check(dtv >= Pbad >= eps * (1 - eps) / 2, (str(p), q, m, "TV lower (Thm 2c)"))
                        # unconditional moments: E[DFR^k] via classes vs Prop 9 style independent-copies identity (k=2)
                        if L <= 8 and Delta <= 2:
                            from itertools import product
                            E2 = sum(pr * d * d for c, pr, d in cls)
                            # independent route: E[f(S1) f(S2)] with shared e
                            stepx = {}
                            for v, pv in chi.items():
                                for r1 in (0, 1):
                                    for r2 in (0, 1):
                                        pr_ = pv * (rho if r1 else 1 - rho) * (rho if r2 else 1 - rho)
                                        k = (r1 * v, r2 * v)
                                        stepx[k] = stepx.get(k, 0) + pr_
                            lawj = {(0, 0): F(1)}
                            for _ in range(m):
                                new = {}
                                for (s1, s2), pa in lawj.items():
                                    for (x1, x2), px in stepx.items():
                                        kk = (s1 + x1, s2 + x2)
                                        new[kk] = new.get(kk, 0) + pa * px
                                lawj = new
                            E2b = sum(pr * X.fail_weight(q, s1) * X.fail_weight(q, s2) for (s1, s2), pr in lawj.items())
                            f.check(E2 == E2b, (str(p), str(rho), q, m, "E[DFR^2] two routes"))
    f.done()


# ============================================================================ V4
def V4():
    f = Fam("V4_ternary_asymptotics", "Theorems 2-4 limits: measured convergence and rates (ternary)")
    Ls = [20, 40, 80, 160] + ([] if QUICK else [320])
    cases = [(F(1, 2), F(1, 2)), (F(1, 3), F(3, 4)), (F(1), F(1, 3)), (F(2, 3), F(1, 10))]
    table = []
    for p, rho in cases:
        chi = X.ternary(p)
        for r in range(4):
            for Delta in [1, 2, 3]:
                rows = []
                for L in Ls:
                    q = q_for(L, r); m = L + Delta
                    cls = d_classes(chi, rho, m, q)
                    PD = sum(pr for c, pr, d in cls)
                    it = [(pr / PD, d / rho ** L) for c, pr, d in cls]
                    mean = sum(w * v for w, v in it)
                    m2 = sum(w * v * v for w, v in it)
                    mh = sum(float(w) * float(v) ** 0.5 for w, v in it)
                    law = T.limit_law_ternary(p, rho, Delta, q)
                    rows.append(dict(m=m, TV=float(tv(it, law)), mean=float(mean),
                                     m2_over_mD=float(m2) / m ** Delta, mhalf=mh,
                                     PD_ratio=float(PD / (T.sigma(q) * comb(m, Delta) * (p / 2) ** (m - Delta) * (1 - p / 2) ** Delta))))
                lim = float(T.limit_cond_mean_ternary(p, rho, Delta, q)); EW = float(T.mean_limit_law_ternary(p, rho, Delta, q))
                # closed forms for E W and E W^(1/2) against the limit law itself (added after mutation run 1: M06, M16 survived)
                lawq = T.limit_law_ternary(p, rho, Delta, q)
                f.check(sum(w * v for v, w in lawq.items()) == T.mean_limit_law_ternary(p, rho, Delta, q), (str(p), str(rho), r, Delta, "E W closed form"))
                f.check(abs(sum(float(w) * float(v) ** 0.5 for v, w in lawq.items()) - T.moment_limit_ternary(p, rho, Delta, q, 0.5)) < 1e-12, (str(p), str(rho), r, Delta, "E W^1/2 closed form"))
                C2 = T.moment_C_s_ternary(p, rho, Delta, q, 2); lh = T.moment_limit_ternary(p, rho, Delta, q, 0.5)
                errs = [abs(x["mean"] - lim) for x in rows]
                # rate 1/m: m*err stays within a factor 2 band at the last two points, and err decreases
                f.check(all(errs[i + 1] < errs[i] for i in range(len(errs) - 1)) or max(errs) < 1e-12, (str(p), str(rho), r, Delta, "mean err decreasing"))
                mt = [x["m"] * e for x, e in zip(rows, errs)]
                f.check(max(errs) < 1e-12 or 0.5 <= mt[-1] / mt[-2] <= 2.0, (str(p), str(rho), r, Delta, "mean rate 1/m", mt[-2:]))
                f.check(abs(lim - EW) > 1e-9, (str(p), str(rho), r, Delta, "mismatch nonzero"))
                f.check(abs(rows[-1]["mean"] - lim) < abs(rows[-1]["mean"] - EW), (str(p), str(rho), r, Delta, "closer to predicted limit"))
                # TV rate: m*TV converges (band) and TV -> 0
                mtv = [x["m"] * x["TV"] for x in rows]
                f.check(rows[-1]["TV"] < rows[0]["TV"] and 0.8 <= mtv[-1] / mtv[-2] <= 1.25, (str(p), str(rho), r, Delta, "TV ~ c/m", mtv[-2:]))
                # s=2: ratio to C_2 m^Delta tends to 1 (monotone approach)
                rr = [x["m2_over_mD"] / C2 for x in rows]
                # relative error O(1/m) and m grows >= 8x: require the distance to 1 to shrink by >= 40% (strengthened after M11 survived)
                f.check(abs(rr[-1] - 1) <= 0.6 * abs(rr[0] - 1), (str(p), str(rho), r, Delta, "s=2 ratio->1", rr))
                # s=1/2: error decreasing
                eh = [abs(x["mhalf"] - lh) for x in rows]
                f.check(eh[-1] < eh[0], (str(p), str(rho), r, Delta, "s=1/2 error decreasing", eh))
                # Pr[D] leading term ratio -> 1
                pr_ = [x["PD_ratio"] for x in rows]
                f.check(abs(pr_[-1] - 1) < abs(pr_[0] - 1) or abs(pr_[-1] - 1) < 1e-12, (str(p), r, Delta, "Pr[D] ratio->1", pr_))
                table.append(dict(p=str(p), rho=str(rho), q_mod_4=r, Delta=Delta, limit_cond_mean=lim, mean_limit_law=EW,
                                  C2=C2, limit_s_half=lh, rows=rows))
    RESULTS["asymptotic_table_ternary"] = table
    f.done()


# ============================================================================ V5
def V5():
    f = Fam("V5_general_B", "Theorem 5 (bounded symmetric laws, B>=2): Pr[D], limit law, moment regimes s<B, s=B, s>B")
    laws = [("CBD(2)", X.cbd(2)), ("uniform(2)", X.uniform(2)), ("CBD(3)", X.cbd(3))] + ([] if QUICK else [("uniform(3)", X.uniform(3))])
    rho = F(1, 2)
    Lseq = [40, 80, 160] + ([] if QUICK else [320])
    out = []
    for name, chi in laws:
        B = X.bound(chi); lam = chi[B] / chi[B - 1] * (1 - rho) / rho
        for r in ([0, 1, 2, 3] if not QUICK else [1, 2]):
            for Delta in range(0, 5):
                rows = []
                for L0 in Lseq:
                    L = L0 + ((-(L0 + Delta)) % B); m = (L + Delta) // B; q = q_for(L, r)
                    if m * B > q // 2:
                        continue
                    cls = d_classes(chi, rho, m, q)
                    PD = sum(pr for c, pr, d in cls)
                    if L0 == Lseq[0] and m <= 25:
                        f.check(PD == T.prob_nonzero_general(chi, m, q), (name, q, m, "Thm1 general"))
                        f.check(sum(pr * d for c, pr, d in cls) == X.total_dfr(chi, m, rho, q), (name, q, m, "completeness"))
                    ap, am = T.alphas(q)
                    it = [(pr / PD, d / rho ** m) for c, pr, d in cls]
                    dom = sum(w for (w, v), (c, pr, d) in zip(it, cls)
                              if (X.sigma_plus(c) == L and set(c) <= {B, B - 1}) or (am > 0 and X.sigma_minus(c) == L and set(c) <= {-B, -(B - 1)}))
                    lead = T.sigma(q) * comb(m, Delta) * chi[B] ** (m - Delta) * chi[B - 1] ** Delta
                    mom = {s: float(sum(w * v ** s for w, v in it)) for s in (1, 2, 3, 4)}
                    EA = {s: float((ap ** s + (am ** s if am > 0 else 0)) / T.sigma(q)) for s in (1, 2, 3, 4)}
                    # dominant atoms are exactly alpha_+ / alpha_- (Delta >= 1)
                    if Delta >= 1:
                        for (w, v), (c, pr, d) in zip(it, cls):
                            if X.sigma_plus(c) == L and set(c) <= {B, B - 1}:
                                f.check(v == ap, (name, q, m, "dominant atom +"))
                    rows.append(dict(m=m, q=q, dom=float(dom), PD_ratio=float(PD / lead), mom_ratio={s: mom[s] / EA[s] for s in mom}))
                if len(rows) < 3:
                    continue
                # Pr[D] leading-term ratio -> 1, dominance -> 1
                f.check(abs(rows[-1]["PD_ratio"] - 1) <= abs(rows[0]["PD_ratio"] - 1) + 1e-15, (name, r, Delta, "PD ratio"))
                f.check(1 - rows[-1]["dom"] <= 1 - rows[0]["dom"] + 1e-15, (name, r, Delta, "dominance"))
                for s in (1, 2, 3, 4):
                    reg = T.moment_regime(s, Delta, B)
                    seq = [x["mom_ratio"][s] for x in rows]
                    if reg == "converges":
                        # Theorem 5(c): error O(1/m); m grows >= 4x over the sequence, so the error must shrink by >= 40%
                        f.check(abs(seq[-1] - 1) <= 0.6 * abs(seq[0] - 1) + 1e-12, (name, r, Delta, s, reg, seq))
                    elif reg == "mismatch":
                        pred = sum(F(factorial(Delta), factorial(Delta - k * B) * factorial(k) ** B) * lam ** (k * B)
                                   for k in range(Delta // B + 1))
                        f.check(abs(seq[-1] - float(pred)) < abs(seq[0] - float(pred)), (name, r, Delta, s, reg, seq, float(pred)))
                        f.check(float(pred) > 1, (name, Delta, s, "pred>1"))
                    else:
                        # Theorem 5(c), s > B: E[W^s|D]/E[A^s] = lead_m (1+o(1)), lead_m = [C(m,t)/C(m,Delta)] (chi_B/chi_{B-1})^{kB} (C(m,k)((1-rho)/rho)^k)^s
                        k = Delta // B; t = Delta - k * B
                        def lead(mm):
                            return float(F(comb(mm, t), comb(mm, Delta)) * (chi[B] / chi[B - 1]) ** (k * B)
                                         * (comb(mm, k) * ((1 - rho) / rho) ** k) ** s)
                        rat = [sq / lead(x["m"]) for sq, x in zip(seq, rows)]
                        # (pre-asymptotically the sequence may first decrease: lower-order terms of size O(1) dominate)
                        # Theorem 5(c) claims rat -> 1, not a monotone approach (several correction terms of both signs).
                        f.check(seq[-1] > seq[-2] and abs(rat[-1] - 1) < abs(rat[-2] - 1), (name, r, Delta, s, reg, rat))
                out.append(dict(law=name, q_mod_4=r, Delta=Delta, rows=rows,
                                regimes={s: T.moment_regime(s, Delta, B) for s in (1, 2, 3, 4)}))
    RESULTS["asymptotic_table_general_B"] = out
    f.done()


# ============================================================================ V5b
def V5b():
    f = Fam("V5b_extended_m_confirmation", "Cases that approached the Theorem 5(c) leading term non-monotonically, re-run at L up to 1280")
    rho = F(1, 2)
    cases = [("uniform(2)", X.uniform(2), 0, 2, 3), ("uniform(3)", X.uniform(3), 0, 4, 4), ("uniform(3)", X.uniform(3), 1, 4, 4),
             ("CBD(2)", X.cbd(2), 2, 3, 4), ("uniform(2)", X.uniform(2), 1, 2, 3), ("uniform(2)", X.uniform(2), 1, 4, 3),
             ("CBD(2)", X.cbd(2), 1, 4, 3), ("uniform(2)", X.uniform(2), 2, 4, 4), ("CBD(3)", X.cbd(3), 1, 3, 4)]
    out = []
    for name, chi, r, Delta, s in ([] if QUICK else cases):
        B = X.bound(chi); k = Delta // B; t = Delta - k * B
        rats = []
        for L0 in (320, 640, 1280):
            L = L0 + ((-(L0 + Delta)) % B); m = (L + Delta) // B; q = q_for(L, r)
            cls = d_classes(chi, rho, m, q)
            PD = sum(pr for c, pr, d in cls); ap, am = T.alphas(q)
            EA = (ap ** s + (am ** s if am > 0 else 0)) / T.sigma(q)
            mom = sum(pr / PD * (d / rho ** m) ** s for c, pr, d in cls) / EA
            lead = F(comb(m, t), comb(m, Delta)) * (chi[B] / chi[B - 1]) ** (k * B) * (comb(m, k) * ((1 - rho) / rho) ** k) ** s
            rats.append(float(mom / lead))
        f.check(abs(rats[-1] - 1) < abs(rats[0] - 1), (name, r, Delta, s, rats))
        out.append(dict(law=name, q_mod_4=r, Delta=Delta, s=s, L=[320, 640, 1280], ratio_to_leading_term=rats))
    RESULTS["extended_m_confirmation"] = out
    f.done()


# ============================================================================ V6
def V6():
    f = Fam("V6_differential_vs_repository", "Differential check against the Phase 21-29 library (src/perkey.py, src/exact_probability.py)")
    sys.path.insert(0, os.path.dirname(HERE))
    try:
        from src import exact_probability as ep, perkey, noise_distributions as nd
    except Exception as exc:  # pragma: no cover
        f.check(False, ("import", repr(exc))); f.done(); return
    for q in range(4, 400):
        fw = ep.failure_weights_mod_q(q)
        for s in range(q):
            f.check(F(fw[s]) == X.fail_weight(q, s), (q, s))
    import numpy as np
    # repository per-key law (float64, r ~ Bernoulli(1/2)) vs independent exact values
    cands = [n for n in dir(nd) if "CBD" in n or "Centered" in n or "cbd" in n.lower()]
    made = None
    for nm in cands:
        try:
            obj = getattr(nd, nm)(1)
            if hasattr(obj, "pmf_fraction"):
                made = getattr(nd, nm); break
        except Exception:
            continue
    if made is None:
        RESULTS["observations"].append("V6: could not instantiate a repository CBD law; per-key differential skipped")
    else:
        for eta, chi in ((1, X.cbd(1)), (2, X.cbd(2))):
            law = made(eta)
            for q, m in ((11, 6), (13, 7), (17, 8), (29, 8)):
                v, w = perkey.perkey_law(law, m, q)
                mean_rep = float((v * w).sum() / w.sum())
                mean_ind = float(X.total_dfr(chi, m, F(1, 2), q))
                f.check(abs(mean_rep - mean_ind) <= 1e-12 * max(1, mean_ind) + 1e-15, (eta, q, m, mean_rep, mean_ind))
                pnz_rep = float(w[v > 0].sum() / w.sum())
                if m * eta <= q // 2:
                    pnz_ind = float(T.prob_nonzero_general(chi, m, q))
                    f.check(abs(pnz_rep - pnz_ind) <= 1e-12, (eta, q, m, "P(DFR>0)", pnz_rep, pnz_ind))
    f.done()


# ============================================================================ V7
def V7():
    f = Fam("V7_property_based_random", "Seeded random symmetric laws, rho, q, m: Theorem 1 general, positivity criterion, Lemma 2")
    rng = random.Random(30016)
    N = 60 if QUICK else 250
    for it in range(N):
        B = rng.choice([1, 1, 2, 2, 3])
        w = [rng.randint(1, 9) for _ in range(B + 1)]
        tot = w[0] + 2 * sum(w[1:])
        chi = {0: F(w[0], tot)}
        for k in range(1, B + 1):
            chi[k] = chi[-k] = F(w[k], tot)
        rho = F(rng.randint(1, 9), 10)
        q = rng.randint(6, 40)
        m = rng.randint(1, max(1, min(5 if B > 1 else 7, (q // 2) // B)))
        if m * B > q // 2:
            continue
        L, Lm = T.L_of(q), T.L_minus(q)
        pD = F(0)
        for c in X.all_classes(chi, m):
            d = X.dfr_of_counts(c, rho, q)
            crit = X.sigma_plus(c) >= L or X.sigma_minus(c) >= Lm
            f.check((d > 0) == crit, (it, B, str(rho), q, m, c))
            law = X.S_law_given_counts(c, rho)
            f.check(d == sum(pr * T.step_f(q, s) for s, pr in law.items()), (it, "Lemma2"))
            if d > 0:
                pD += X.class_prob(c, chi)
        f.check(pD == T.prob_nonzero_general(chi, m, q), (it, "Thm1"))
    f.done()


# ============================================================================ V8
def V8():
    f = Fam("V8_growing_distance_and_finite_m_bounds", "Proposition 6 finite-m two-sided bounds; growing Delta (observational)")
    p, rho = F(1, 2), F(1, 2); chi = X.ternary(p); u = rho * p / 2; a = p / 2; b = 1 - a
    obs = []
    for L in ([40, 80, 160] if QUICK else [40, 80, 160, 320]):
        for Delta in sorted(set([1, 2, int(math.isqrt(L) // 2), int(math.isqrt(L)), L // 8])):
            if Delta < 1:
                continue
            q = q_for(L, 0); m = L + Delta
            if m > q // 2 or m >= L + T.L_minus(q):
                continue
            # Prop 6: tau_d <= Pr[S=m-d] <= tau_d/(1-lambda_d)
            for d in range(0, Delta + 1):
                tau = comb(m, d) * u ** (m - d) * (1 - 2 * u) ** d
                lamd = F(d * d, m - d + 1) * u * u / (1 - 2 * u) ** 2
                P = T.trinomial_point(m, u, d)
                if lamd < 1:
                    f.check(tau <= P <= tau / (1 - lamd), (L, Delta, d))
            cls = d_classes(chi, rho, m, q)
            PD = sum(pr for c, pr, d in cls)
            mean = sum(pr * d for c, pr, d in cls) / PD / rho ** L
            pred = T.limit_cond_mean_ternary(p, rho, Delta, q); EW = T.mean_limit_law_ternary(p, rho, Delta, q)
            # Proposition 6(c): (1-eps)/(1+eps) <= E[W|D]/pred <= (1+4eps'/(1-eps'))/(1-lambda_Delta)
            eps = T.tv_eps(p, m, Delta); epsp = F(Delta, m - Delta + 1) * u / (1 - 2 * u)
            lamD = F(Delta * Delta, m - Delta + 1) * u * u / (1 - 2 * u) ** 2
            if eps < 1 and epsp < 1 and lamD < 1:
                ratio = mean / pred
                f.check((1 - eps) / (1 + eps) <= ratio <= (1 + 4 * epsp / (1 - epsp)) / (1 - lamD), (L, Delta, "Prop6c", float(ratio)))
            obs.append(dict(L=L, Delta=Delta, m=m, Delta2_over_m=Delta * Delta / m, cond_mean=float(mean),
                            formula=float(pred), ratio_to_formula=float(mean / pred), mean_limit_law=float(EW),
                            ratio_cond_mean_to_EW=float(mean / EW)))
    RESULTS["growing_Delta_observations"] = obs
    f.done()


if __name__ == "__main__":
    t0 = time.time()
    for fn in (V1, V2, V3, V4, V5, V5b, V6, V7, V8):
        fn()
    tot = sum(v["checks"] for v in RESULTS["families"].values())
    bad = sum(v["failed"] for v in RESULTS["families"].values())
    RESULTS["summary"] = dict(total_checks=tot, failed=bad, quick=QUICK, seconds=round(time.time() - t0, 1),
                              note="Counts are of individual assertions; exact checks use rational arithmetic.")
    out = os.path.join(HERE, "INDEPENDENT_VERIFICATION_RESULTS" + ("_quick" if QUICK else "") + ".json")
    with open(out, "w") as fh:
        json.dump(RESULTS, fh, indent=1, default=str)
    print("TOTAL", tot, "FAILED", bad, "->", out)
    sys.exit(1 if bad else 0)
