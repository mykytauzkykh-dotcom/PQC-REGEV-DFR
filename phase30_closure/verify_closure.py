"""Phase 30.17 closure checks (Claude). Exact rational arithmetic unless stated.

R1  ChatGPT Proposition A and Theorem B (recovered draft) re-derived with Claude's independent implementation
    on the same 48 configurations (q = 4L-2, rho = 1/2), plus Theorem B moment identities.
R2  Correction A1: Delta = 0 gives D = G and TV = 0 exactly (all residues, several p, rho, L).
R3  Correction A2: B = 2, Delta = 2, pattern (0): delta > t yet t + s*kappa = Delta - d + s*floor(d/B) (equality);
    class-contribution exponents measured from exact values.
R4  T1 overlapping tails: inclusion-exclusion needed when m*B >= L + L_-; brute force.
R5  General exact ternary law via H(z) = (rho + (1-rho) z)^P ((1-rho) + rho z)^N, both branches, all residues.
R6  Fixed-bit, max-bit and message-averaged per-key DFR: positivity thresholds by bit; brute force.
R7  Candidate weaker support (chi(B), chi(B-1) > 0 only): T5 regimes and constants on sparse laws (numerical).
R8  q = 1 (mod 4) negative branch: contributions to E[W^s|D] are of strictly lower order (measured).
R9  Fractional moment orders s in {1/2, 3/2, B-1/2, B+1/2}: regime predicted by T4/T5 (measured).
R10 Delta < B: every moment order converges (measured, s up to 2B+1).
Writes phase30_closure/CLOSURE_VERIFICATION_RESULTS.json. Exit code 1 if any check fails.
"""
import json, math, os, sys, time
from fractions import Fraction as F
from math import comb, factorial
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'phase30'))
import bl_exact as X
import bl_theorems as T

RES = {"families": {}, "failures": [], "measurements": {}}


class Fam:
    def __init__(s, name):
        s.name, s.n, s.f, s.t = name, 0, 0, time.time()

    def check(s, c, info):
        s.n += 1
        if not c:
            s.f += 1
            RES["failures"].append({"family": s.name, "info": repr(info)[:400]})

    def done(s):
        RES["families"][s.name] = {"checks": s.n, "failed": s.f, "seconds": round(time.time() - s.t, 1)}
        print(f"{s.name}: {s.n} checks, {s.f} failed", flush=True)


def q_for(L, r):
    for q in range(4 * (L - 1) + 2, 4 * (L - 1) + 6):
        if q % 4 == r:
            return q


def d_classes(chi, rho, m, q):
    B = X.bound(chi); L, Lm = T.L_of(q), T.L_minus(q)
    out = []
    for side, c in X.boundary_classes(chi, m, m * B - L, m * B - Lm):
        if X.sigma_plus(c) >= L or X.sigma_minus(c) >= Lm:
            out.append((c, X.class_prob(c, chi), X.dfr_of_counts(c, rho, q)))
    return out


# ------------------------------------------------------------------ R1
def R1():
    f = Fam("R1_chatgpt_propA_thmB_reproduced_independently")
    laws = [{-1: F(1, 4), 0: F(1, 2), 1: F(1, 4)}, {-1: F(1, 3), 0: F(1, 3), 1: F(1, 3)},
            {-2: F(1, 10), -1: F(1, 5), 0: F(2, 5), 1: F(1, 5), 2: F(1, 10)}, {-2: F(1, 4), 0: F(1, 2), 2: F(1, 4)}]
    configs = keys = 0
    for law in laws:
        B = max(law)
        for m in range(2, 8 if B == 1 else 5):
            for d in range(m * B):
                L = m * B - d; q = 4 * L - 2
                if L < 2 or m * B > 2 * L - 1:
                    continue
                assert T.L_of(q) == L and T.alphas(q) == (1, 1)
                half = F(1, 2)
                # Claude route: all classes, exact per-class DFR from the literal decoder
                W = Dm = F(0); mom = [F(0)] * 3
                for c in X.all_classes(law, m):
                    pr = X.class_prob(c, law); g = X.dfr_of_counts(c, half, q)
                    keys += 1
                    crit = X.sigma_plus(c) >= L or X.sigma_minus(c) >= L
                    f.check((g > 0) == crit, ("crit", m, d, c))
                    if g > 0:
                        W += pr; Dm += pr * g
                        for k in range(3):
                            mom[k] += pr * (2 ** m * g) ** (k + 1)
                # Proposition A: W = 2 sum_{j<=d}[z^j]K^m, D = 2 sum_{j<=d}[z^j]A^m
                K, A = {}, {}
                for e, pe in law.items():
                    K[B - max(e, 0)] = K.get(B - max(e, 0), 0) + pe
                    A[B - e] = A.get(B - e, 0) + pe / 2
                A[B] = A.get(B, 0) + half

                def mass(poly):
                    v = [F(1)] + [F(0)] * d
                    for _ in range(m):
                        v = [sum(v[j - i] * poly.get(i, 0) for i in range(j + 1)) for j in range(d + 1)]
                    return 2 * sum(v)
                f.check(W == mass(K), ("PropA W", m, d)); f.check(Dm == mass(A), ("PropA D", m, d))
                if B == 1:
                    a = law[1]; zeta = (1 - 2 * a) / (1 - a)       # ChatGPT's rho, renamed zeta here
                    ws = [F(comb(m, j)) * a ** (m - j) * (1 - a) ** j for j in range(d + 1)]
                    for k in range(3):
                        tb = sum(w * sum(F(comb(j, z)) * zeta ** z * (1 - zeta) ** (j - z) *
                                         (2 ** z * sum(comb(m - z, i) for i in range(d - j + 1))) ** (k + 1)
                                         for z in range(j + 1)) for j, w in enumerate(ws)) / sum(ws)
                        f.check(mom[k] / W == tb, ("ThmB moment", m, d, k + 1))
                configs += 1
    RES["measurements"]["R1"] = {"configurations": configs, "class_cases": keys,
                                 "note": "class-level (count vectors), not key vectors; ChatGPT's 27,126 key-vector cases were rerun separately"}
    # Theorem B (iii) constant vs Claude T4 constant: Y = 2^d W, E[Y^k|D] ~ (a/(1-a))^d (d!)^(1-k) m^((k-1)d)
    for a in (F(1, 4), F(1, 3)):
        for d in (1, 2, 3):
            for k in (2, 3):
                C_claude = T.moment_C_s_ternary(2 * a, F(1, 2), d, 2, k) * 2 ** (d * k)
                C_gpt = float((a / (1 - a)) ** d) / factorial(d) ** (k - 1)
                f.check(abs(C_claude - C_gpt) <= 1e-12 * C_gpt, ("constant", a, d, k))
                f.check(T.limit_cond_mean_ternary(2 * a, F(1, 2), d, 2) * 2 ** d == 2 ** d, ("mean limit", a, d))
                zeta = (1 - 2 * a) / (1 - a)
                f.check(T.mean_limit_law_ternary(2 * a, F(1, 2), d, 2) * 2 ** d == (1 + zeta) ** d, ("EW", a, d))
    f.done()


# ------------------------------------------------------------------ R2
def R2():
    f = Fam("R2_A1_Delta0_TV_zero")
    for p in (F(1, 2), F(1, 3), F(1)):
        for rho in (F(1, 2), F(1, 3), F(3, 4)):
            for r in range(4):
                for L in (6, 11, 23, 47):
                    q = q_for(L, r); m = L
                    cls = d_classes(X.ternary(p), rho, m, q)
                    PD = sum(pr for c, pr, d in cls)
                    law = T.limit_law_ternary(p, rho, 0, q)
                    agg = {}
                    for c, pr, d in cls:
                        agg[d / rho ** L] = agg.get(d / rho ** L, 0) + pr / PD
                    tv = sum(abs(agg.get(k, 0) - law.get(k, 0)) for k in set(agg) | set(law)) / 2
                    f.check(tv == 0, (str(p), str(rho), r, L, tv))
    f.done()


# ------------------------------------------------------------------ R3
def R3():
    f = Fam("R3_A2_floor_equality_counterexample")
    B, Delta = 2, 2
    # pattern pi = (0): t = 1, delta = 2, d = Delta - t = 1, kappa = floor((Delta-delta)/B) = 0 = floor(d/B)
    t, delta = 1, 2
    kappa = (Delta - delta) // B; d = Delta - t
    for s in (F(1, 2), 1, 2, 3):
        lhs = t + s * kappa; rhs = Delta - d + s * (d // B)
        f.check(lhs == rhs and delta > t, ("equality with delta>t", s))
    # Claude's original claim 'equality iff delta = t' is therefore false; record
    RES["measurements"]["R3_claim"] = "Original T5 proof: 't + s kappa <= Delta - d + s floor(d/B), with equality iff delta = t' is FALSE (B=2, Delta=2, pi=(0)). Correct condition: equality iff u <= d mod B, u = delta - t (A2)."
    # the conclusions survive: measure exact class contributions of pattern (0) and of the dominant pattern
    chi = X.cbd(2); rho = F(1, 2); rows = []
    for L0 in (40, 80, 160, 320):
        L = L0 + ((-(L0 + Delta)) % B); m = (L + Delta) // B; q = q_for(L, 2)
        cls = d_classes(chi, rho, m, q); PD = sum(pr for c, pr, d_ in cls)
        def contrib(pred, s):
            return float(sum(pr * (d_ / rho ** m) ** s for c, pr, d_ in cls if pred(c)) / PD)
        is_zero_pattern = lambda c: c.get(0, 0) == 1 and c.get(2, 0) == m - 1
        rows.append(dict(m=m, s1=contrib(is_zero_pattern, 1), s2=contrib(is_zero_pattern, 2), s3=contrib(is_zero_pattern, 3)))
    # predicted exponent t + s*kappa - Delta = 1 - 2 = -1 for every s: contributions decay like 1/m
    for s in ("s1", "s2", "s3"):
        slope = math.log(rows[-1][s] / rows[-2][s]) / math.log(rows[-1]["m"] / rows[-2]["m"])
        f.check(abs(slope + 1) < 0.05, (s, slope))
    RES["measurements"]["R3_pattern0_contributions"] = rows
    # general check of the corrected equality condition over all patterns, B in 2..4, Delta <= 7
    for B_ in (2, 3, 4):
        for D in range(0, 8):
            vals = [v for v in range(-B_, B_)]
            from itertools import combinations_with_replacement as cwr
            for tt in range(D + 1):
                for pi in cwr(vals, tt):
                    dl = sum(B_ - max(v, 0) for v in pi)
                    if dl > D:
                        continue
                    dd = D - tt; u = dl - tt; kap = (D - dl) // B_
                    eq = kap == dd // B_
                    f.check(eq == (u <= dd % B_), (B_, D, pi))
    f.done()


# ------------------------------------------------------------------ R4
def R4():
    f = Fam("R4_T1_overlapping_tails")
    found = []
    for p in (F(1), F(1, 2), F(2, 3)):
        chi = X.ternary(p)
        for q in range(8, 30):
            L, Lm = T.L_of(q), T.L_minus(q)
            for m in range(1, q // 2 + 1):
                if m > 7:
                    break
                keys = X.brute_force_perkey(chi, m, F(1, 2), q)
                pD = sum(pe for pe, d in keys if d > 0)
                gen = T.prob_nonzero_general(chi, m, q)
                f.check(pD == gen, ("general T1", str(p), q, m))
                if m >= L + Lm:
                    disj = T.prob_nonzero_ternary(p, m, q)
                    from itertools import product as pr_
                    both = sum(pe for (pe, d), e in zip(keys, pr_(sorted(k for k in chi if chi[k] > 0), repeat=m))
                               if sum(x for x in e if x > 0) >= L and sum(-x for x in e if x < 0) >= Lm)
                    f.check(disj - pD == both, ("inclusion-exclusion", str(p), q, m))
                    if both > 0:
                        found.append(dict(p=str(p), q=q, m=m, exact=str(pD), disjoint_formula=str(disj), both_tails_mass=str(both)))
    RES["measurements"]["R4_overlap_examples"] = found[:10]
    f.check(len(found) > 0, "overlap example exists")
    f.done()


# ------------------------------------------------------------------ R5
def coeffs_H(P, N, rho):
    """coefficients of (rho + (1-rho) z)^P ((1-rho) + rho z)^N."""
    a = [comb(P, i) * rho ** (P - i) * (1 - rho) ** i for i in range(P + 1)]
    b = [comb(N, j) * (1 - rho) ** (N - j) * rho ** j for j in range(N + 1)]
    c = [F(0)] * (P + N + 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i + j] += x * y
    return c


def R5():
    f = Fam("R5_general_exact_ternary_law_Hz")
    for rho in (F(1, 2), F(1, 3), F(3, 4), F(1, 10)):
        for r in range(4):
            for L in (5, 9, 14):
                q = q_for(L, r); h = q // 2; ap, am = T.alphas(q); Lm = T.L_minus(q)
                for m in range(L, min(h, L + L - 1) + 1):
                    if m >= L + Lm:
                        continue
                    for P in range(m + 1):
                        for N in range(m - P + 1):
                            c = {1: P, -1: N, 0: m - P - N}
                            g = X.dfr_of_counts(c, rho, q)
                            if P >= L:      # positive branch: S = P - U, U = omitted positives + selected negatives
                                H = coeffs_H(P, N, rho)
                                pred = ap * H[P - L] + sum(H[j] for j in range(P - L))
                            elif N >= Lm:   # negative branch: exchange P and N; endpoint weight alpha_- at threshold L_-
                                H = coeffs_H(N, P, rho)
                                if am > 0:
                                    pred = am * H[N - L] + sum(H[j] for j in range(N - L))
                                else:       # threshold L + 1 with weight 1
                                    pred = sum(H[j] for j in range(N - L))
                            else:
                                pred = F(0)
                            f.check(g == pred, (str(rho), q, m, P, N))
    f.done()


# ------------------------------------------------------------------ R6
def R6():
    f = Fam("R6_fixed_bit_max_bit_message_averaged")
    from itertools import product as pr_
    table = {}
    for q in range(5, 40):
        h, c = q // 2, q - q // 2
        a0, b0 = (c + 1) // 2 - 1, (h + 1) // 2 - 1
        thr = {0: (b0 + 1, a0 + 1), 1: (c // 2 + 1, h // 2 + 1)}   # (L^mu_+, L^mu_-)
        table[q] = thr
        # fixed-bit failure sets on |s| <= h
        for s in range(-h, h + 1):
            for mu in (0, 1):
                fails = int(X.dec(q, s + mu * h) != mu)
                Lp, Lmn = thr[mu]
                f.check(fails == int(s >= Lp or s <= -Lmn), (q, s, mu))
        f.check(min(thr[0][0], thr[1][0]) == T.L_of(q) and min(thr[0][1], thr[1][1]) == T.L_minus(q), ("min thresholds", q))
    chi = X.ternary(F(1, 2)); rho = F(1, 3)
    for q in range(7, 22):
        h = q // 2; thr = table[q]
        for m in range(1, min(h, 6) + 1):
            supp = (-1, 0, 1)
            for e in pr_(supp, repeat=m):
                sp = sum(x for x in e if x > 0); sm = -sum(x for x in e if x < 0)
                dmu = []
                for mu in (0, 1):
                    tot = F(0)
                    for rv in pr_((0, 1), repeat=m):
                        k = sum(rv); s = sum(a * b for a, b in zip(rv, e))
                        tot += rho ** k * (1 - rho) ** (m - k) * int(X.dec(q, s + mu * h) != mu)
                    dmu.append(tot)
                    f.check((tot > 0) == (sp >= thr[mu][0] or sm >= thr[mu][1]), (q, m, e, mu))
                avg = (dmu[0] + dmu[1]) / 2
                f.check(avg == X.dfr_of_key(e, rho, q), (q, m, e, "avg"))
                f.check((max(dmu) > 0) == (avg > 0), (q, m, e, "max vs avg positivity"))
    RES["measurements"]["R6_threshold_table_q5_12"] = {q: table[q] for q in range(5, 13)}
    f.done()


# ------------------------------------------------------------------ helpers for asymptotic families
def moments_B(chi, rho, Delta, r, Ls, svals, scale_m=True):
    B = X.bound(chi); rows = []
    for L0 in Ls:
        L = L0 + ((-(L0 + Delta)) % B); m = (L + Delta) // B; q = q_for(L, r)
        if m * B > q // 2:
            continue
        cls = d_classes(chi, rho, m, q); PD = sum(pr for c, pr, d in cls)
        ap, am = T.alphas(q)
        sc = rho ** m if scale_m else rho ** L
        mom = {}
        for s in svals:
            if isinstance(s, int):
                mom[s] = float(sum(pr * (d / sc) ** s for c, pr, d in cls) / PD)
            else:
                mom[s] = sum(float(pr / PD) * float(d / sc) ** float(s) for c, pr, d in cls)
        EA = {s: (float(ap) ** float(s) + (float(am) ** float(s) if am > 0 else 0)) / T.sigma(q) for s in svals}
        neg = None
        if am == 0:
            negcls = [(pr, d) for c, pr, d in cls if X.sigma_minus(c) >= T.L_minus(q)]
            neg = {s: sum(float(pr / PD) * float(d / sc) ** float(s) for pr, d in negcls) for s in svals}
        rows.append(dict(m=m, q=q, ratio={str(s): mom[s] / EA[s] for s in svals}, neg=neg and {str(s): v for s, v in neg.items()}))
    return rows


# ------------------------------------------------------------------ R7
def R7():
    f = Fam("R7_candidate_weaker_support_T5prime")
    rho = F(1, 2); out = []
    sparse = [("B=2 {-2,-1,1,2}", {-2: F(1, 4), -1: F(1, 4), 1: F(1, 4), 2: F(1, 4)}),
              ("B=3 {-3,-2,2,3}", {-3: F(1, 4), -2: F(1, 4), 2: F(1, 4), 3: F(1, 4)}),
              ("B=3 {-3,-2,0,2,3}", {-3: F(1, 6), -2: F(1, 6), 0: F(1, 3), 2: F(1, 6), 3: F(1, 6)})]
    for name, chi in sparse:
        B = X.bound(chi); lam = chi[B] / chi[B - 1] * (1 - rho) / rho
        for Delta in range(0, 2 * B + 1):
            rows = moments_B(chi, rho, Delta, 2, (40, 80, 160, 320), [1, B, B + 1])
            for s in (1, B, B + 1):
                seq = [x["ratio"][str(s)] for x in rows]
                reg = T.moment_regime(s, Delta, B)
                if reg == "converges":
                    f.check(abs(seq[-1] - 1) <= 0.6 * abs(seq[0] - 1) + 1e-12, (name, Delta, s, reg, seq))
                elif reg == "mismatch":
                    pred = float(sum(F(factorial(Delta), factorial(Delta - k * B) * factorial(k) ** B) * lam ** (k * B) for k in range(Delta // B + 1)))
                    f.check(abs(seq[-1] - pred) < abs(seq[0] - pred), (name, Delta, s, seq, pred))
                else:
                    f.check(seq[-1] > seq[-2], (name, Delta, s, seq))
            out.append(dict(law=name, Delta=Delta, rows=rows))
    RES["measurements"]["R7"] = out
    f.done()


# ------------------------------------------------------------------ R8, R9, R10
def R8():
    f = Fam("R8_q1mod4_negative_branch_lower_order")
    out = []
    for name, chi, B in (("ternary p=1/2", X.ternary(F(1, 2)), 1), ("CBD(2)", X.cbd(2), 2), ("uniform(2)", X.uniform(2), 2)):
        for Delta in (1, 2, 3, 4):
            rows = moments_B(chi, F(1, 2), Delta, 1, (40, 80, 160, 320), [F(1, 2), 1, 2, 3], scale_m=(B > 1))
            for s in ("1/2", "1", "2", "3"):
                negs = [x["neg"][s] for x in rows]
                tot = [x["ratio"][s] for x in rows]
                # negative branch share of the s-th conditional moment must tend to 0
                share = [n / (t * 1.0) for n, t in zip(negs, tot)]
                f.check(share[-1] < share[0] or share[-1] == 0, (name, Delta, s, share))
            out.append(dict(law=name, Delta=Delta, rows=rows))
    RES["measurements"]["R8"] = out
    f.done()


def R9_R10():
    f = Fam("R9_R10_fractional_orders_and_Delta_lt_B")
    rho = F(1, 2); out = []
    for name, chi in (("CBD(2)", X.cbd(2)), ("CBD(3)", X.cbd(3)), ("uniform(3)", X.uniform(3))):
        B = X.bound(chi)
        svals = [F(1, 2), F(3, 2), F(2 * B - 1, 2), F(2 * B + 1, 2)] + list(range(1, 2 * B + 2))
        for Delta in range(0, 2 * B + 1):
            rows = moments_B(chi, rho, Delta, 0, (40, 80, 160, 320), svals)
            for s in svals:
                seq = [x["ratio"][str(s)] for x in rows]
                if Delta < B or s < B:
                    f.check(abs(seq[-1] - 1) <= 0.6 * abs(seq[0] - 1) + 1e-12, (name, Delta, str(s), "converges", seq))
                elif s > B:
                    f.check(seq[-1] > seq[-2], (name, Delta, str(s), "diverges", seq))
            out.append(dict(law=name, Delta=Delta, rows=rows))
    RES["measurements"]["R9_R10"] = out
    f.done()


if __name__ == "__main__":
    t0 = time.time()
    for fn in (R1, R2, R3, R4, R5, R6, R7, R8, R9_R10):
        fn()
    tot = sum(v["checks"] for v in RES["families"].values()); bad = sum(v["failed"] for v in RES["families"].values())
    RES["summary"] = {"total_checks": tot, "failed": bad, "seconds": round(time.time() - t0, 1),
                      "note": "finite exact checks and measured asymptotic sequences; not proofs"}
    json.dump(RES, open(os.path.join(HERE, "CLOSURE_VERIFICATION_RESULTS.json"), "w"), indent=1, default=str)
    print("TOTAL", tot, "FAILED", bad)
    sys.exit(1 if bad else 0)
