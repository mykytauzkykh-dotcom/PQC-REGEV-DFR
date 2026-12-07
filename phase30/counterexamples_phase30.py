"""Phase 30 counterexamples to natural (wrong) variants of the boundary-layer statements.
Each entry is an exact rational computation. Writes phase30/COUNTEREXAMPLES_PHASE30.json."""
import json, os, sys
from fractions import Fraction as F
from math import comb
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bl_exact as X, bl_theorems as T


def q_for(L, r):
    for q in range(4 * (L - 1) + 2, 4 * (L - 1) + 6):
        if q % 4 == r:
            return q


def PD_classes(chi, rho, m, q):
    B = X.bound(chi); L, Lm = T.L_of(q), T.L_minus(q)
    tot = F(0); mean = F(0); items = []
    for side, c in X.boundary_classes(chi, m, m * B - L, m * B - Lm):
        if X.sigma_plus(c) >= L or X.sigma_minus(c) >= Lm:
            pr = X.class_prob(c, chi); d = X.dfr_of_counts(c, rho, q)
            tot += pr; mean += pr * d; items.append((pr, d))
    return tot, mean, items


out = []
# CE1: symmetric formula 2 P[Bin >= L] for q = 1 mod 4
p = F(1, 2); q = q_for(10, 1); L = T.L_of(q); m = L + 2
exact = T.prob_nonzero_general(X.ternary(p), m, q)
naive = 2 * T.binom_tail(m, p / 2, L)
out.append(dict(id="CE1", wrong_claim="Pr[DFR(e)>0] = 2 Pr[Bin(m,p/2) >= L] for all q",
                instance=dict(q=q, m=m, p=str(p)), exact=float(exact), wrong_value=float(naive), ratio=float(naive / exact)))
# CE2: conditional mean -> mean of limit law (false for B=1, Delta>=1)
rows = []
for Lx in (40, 160, 640):
    qq = q_for(Lx, 0); mm = Lx + 2; rho = F(1, 2)
    tot, mean, _ = PD_classes(X.ternary(p), rho, mm, qq)
    rows.append(dict(q=qq, m=mm, cond_mean=float(mean / tot / rho ** Lx)))
out.append(dict(id="CE2", wrong_claim="E[DFR/rho^L | DFR>0] -> E W (mean of the limit law)", instance="CBD(1), rho=1/2, q=0 mod 4, Delta=2",
                sequence=rows, mean_of_limit_law=float(T.mean_limit_law_ternary(p, F(1, 2), 2, 4)),
                limit_proved=float(T.limit_cond_mean_ternary(p, F(1, 2), 2, 4))))
# CE3: mean mismatch persists for CBD(2) (false) - but second moment mismatch appears
rows = []
for L0 in (40, 160, 640):
    Lx = L0 + ((-(L0 + 2)) % 2); mm = (Lx + 2) // 2; qq = q_for(Lx, 0); rho = F(1, 2)
    tot, mean, items = PD_classes(X.cbd(2), rho, mm, qq)
    m1 = sum(pr * d for pr, d in items) / tot / rho ** mm
    m2 = sum(pr * d * d for pr, d in items) / tot / rho ** (2 * mm)
    rows.append(dict(q=qq, m=mm, mean_over_EA=float(m1 / F(1, 2)), second_moment_over_EA2=float(m2 / F(1, 4))))
out.append(dict(id="CE3", wrong_claim="the mean mismatch persists for CBD(eta>=2)", instance="CBD(2), rho=1/2, q=0 mod 4, Delta=2",
                sequence=rows, predicted_second_moment_ratio=1 + 2 * (F(1, 4)) ** 2))
# CE4: Lemma 2 / Theorem 1 without m*B <= h (wrap-around)
found = None
for qq in range(5, 16):
    for mm in range(qq // 2 + 1, 9):
        ex = sum(pe for pe, d in X.brute_force_perkey(X.ternary(p), mm, F(1, 2), qq) if d > 0)
        fo = T.prob_nonzero_general(X.ternary(p), mm, qq)
        if ex != fo:
            found = dict(q=qq, m=mm, exact=float(ex), formula=float(fo)); break
    if found:
        break
out.append(dict(id="CE4", wrong_claim="Theorem 1 holds without m*B <= h", instance=found))
# CE5: rho = 1
qq, mm = 13, 4
ex = sum(pe for pe, d in X.brute_force_perkey(X.ternary(p), mm, F(1), qq) if d > 0)
out.append(dict(id="CE5", wrong_claim="Theorem 1 holds for rho = 1", instance=dict(q=qq, m=mm), exact=float(ex),
                formula=float(T.prob_nonzero_general(X.ternary(p), mm, qq))))
# CE6: disjoint-sum formula when m >= L + L_-
found = None
for qq in range(8, 40):
    Lx, Lm = T.L_of(qq), T.L_minus(qq)
    for mm in range(Lx + Lm, qq // 2 + 1):
        ex = T.prob_nonzero_general(X.ternary(F(1)), mm, qq)
        fo = T.prob_nonzero_ternary(F(1), mm, qq)
        if ex != fo:
            found = dict(q=qq, m=mm, p="1", exact=float(ex), disjoint_formula=float(fo)); break
    if found:
        break
out.append(dict(id="CE6", wrong_claim="Pr[D] = Pr[Sigma+>=L] + Pr[Sigma+>=L_-] without m*B < L+L_-", instance=found,
                note="None means no m with L+L_- <= m <= h exists in the scanned range (then the hypothesis is automatic)"))
# CE7: TV rate faster than 1/m (false): m*TV stays bounded away from 0
rows = []
for Lx in (40, 160, 640):
    qq = q_for(Lx, 0); mm = Lx + 1; rho = F(1, 2)
    tot, mean, items = PD_classes(X.ternary(p), rho, mm, qq)
    law = T.limit_law_ternary(p, rho, 1, qq); agg = {}
    for pr, d in items:
        agg[d / rho ** Lx] = agg.get(d / rho ** Lx, 0) + pr / tot
    tv = sum(abs(agg.get(k, 0) - law.get(k, 0)) for k in set(agg) | set(law)) / 2
    rows.append(dict(m=mm, TV=float(tv), m_times_TV=float(mm * tv)))
out.append(dict(id="CE7", wrong_claim="d_TV = o(1/m)", instance="CBD(1), rho=1/2, Delta=1", sequence=rows, predicted_limit_of_mTV=float(T.theta(p))))
json.dump(out, open(os.path.join(HERE, "COUNTEREXAMPLES_PHASE30.json"), "w"), indent=1, default=str)
for o in out:
    print(o["id"], json.dumps({k: v for k, v in o.items() if k not in ("id",)}, default=str)[:400])
