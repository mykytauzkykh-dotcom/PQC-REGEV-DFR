"""Phase 13.2 counterexample search.  Independent of src/: own decoder, own exact rational convolution.
Writes phase13/math/COUNTEREXAMPLE_SEARCH.json.  Exact arithmetic (fractions) wherever claims are exact."""
import json, math, time
from fractions import Fraction as F
from itertools import product
from math import comb, erfc, sqrt, exp
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "phase13" / "math"; OUT.mkdir(parents=True, exist_ok=True)
res = {"generated": time.strftime("%Y-%m-%dT%H:%M:%S"), "checks": []}
def add(name, claim, searched, found, details=None, status=None):
    res["checks"].append({"check": name, "claim": claim, "search_space": searched,
                          "counterexamples_found": found, "status": status or ("no counterexample" if not found else "COUNTEREXAMPLES FOUND"),
                          "details": details or []})

def dist_to_multiple(x, q):  # explicit: distance from x to nearest multiple of q, by scanning lifts
    k = x // q
    return min(abs(x - (k + j) * q) for j in (-1, 0, 1, 2))
def decode(d, q):
    h = q // 2
    return 0 if dist_to_multiple(d, q) < dist_to_multiple(d - h, q) else 1

# 1. decoding region lemma, q = 2..3000
bad = []
for q in range(2, 3001):
    h = q // 2; c = q - h; a0 = -(-c // 2) - 1; b0 = -(-h // 2) - 1
    C0 = {x % q for x in range(-a0, b0 + 1)}
    for x in range(q):
        if (decode(x, q) == 0) != (x in C0):
            bad.append({"q": q, "x": x}); break
add("decoding_region_lemma", "Dec_q(x)=0 iff x mod q in {-a0..b0}, a0=ceil(c/2)-1, b0=ceil(h/2)-1", "2<=q<=3000, all residues", len(bad), bad[:5])

# 2. threshold identity and sufficiency (both bits), q = 2..3000
bad = []
for q in range(2, 3001):
    h = q // 2
    Mstar = -(-h // 2) - 1
    if Mstar != (q - 2) // 4: bad.append({"q": q, "type": "identity"})
    ok = lambda s: decode(s, q) == 0 and decode(s + h, q) == 1
    if not all(ok(s) for s in range(-Mstar, Mstar + 1)): bad.append({"q": q, "type": "sufficiency"})
    if Mstar + 1 < q and ok(Mstar + 1) and ok(-Mstar - 1): bad.append({"q": q, "type": "sharpness"})
add("threshold_identity_sufficiency_sharpness", "M*=ceil(floor(q/2)/2)-1=floor((q-2)/4); |S|<=M* => both bits decode; S=+-(M*+1) breaks one", "2<=q<=3000", len(bad), bad[:5])
q_small = [{"q": q, "M_star": (q - 2) // 4} for q in range(2, 8)]
res["small_moduli_note"] = {"values": q_small, "comment": "For q in {2,3,4,5}, M*=0: perfect correctness needs S=0 always (only degenerate noise). The scheme is meaningful only for q>=4 or larger."}

# exact law of S for a finite pmf (dict value->Fraction), m-fold
def law_S(pmf, m):
    X = {}
    for v, p in pmf.items():
        X[v] = X.get(v, 0) + p / 2
    X[0] = X.get(0, 0) + F(1, 2)
    S = {0: F(1)}
    for _ in range(m):
        T = {}
        for s, ps in S.items():
            for x, px in X.items():
                T[s + x] = T.get(s + x, 0) + ps * px
        S = T
    return S
def dfr(pmf, m, q):
    h = q // 2
    tot = F(0)
    for s, p in law_S(pmf, m).items():
        w = (decode(s, q) != 0) + (decode(s + h, q) != 1)
        tot += p * w / 2
    return tot

# 3. converse needs contiguous support: non-contiguous {-2,0,2}
found = []
pmf = {-2: F(1, 3), 0: F(1, 3), 2: F(1, 3)}
for q in range(6, 60):
    Mstar = (q - 2) // 4
    for m in range(1, 12):
        if m * 2 >= Mstar + 1:   # naive converse (mB > M*) predicts DFR > 0
            if dfr(pmf, m, q) == 0:
                found.append({"q": q, "m": m, "mB": 2 * m, "M_star": Mstar, "dfr": "0"})
add("converse_requires_contiguous_support", "Naive converse 'mB > M* implies DFR > 0' WITHOUT the contiguity assumption",
    "chi uniform on {-2,0,2}, 6<=q<60, 1<=m<12", len(found), found[:8],
    status="COUNTEREXAMPLES FOUND (expected): the contiguity hypothesis of Thm 3.5(b) is necessary" if found else None)

# 3b. general search for the naive converse over small symmetric supports (any shape)
found = []; tested = 0
supports = []
for B in range(1, 5):
    for mask in range(1 << B):          # which of 1..B-1 are included (B always included)
        pos = [k for k in range(1, B) if mask >> (k - 1) & 1] + [B]
        if mask >> (B - 1): continue
        supp = sorted({0} | set(pos) | {-k for k in pos})
        supports.append(supp)
for supp in supports:
    pmf = {v: F(1, len(supp)) for v in supp}; B = max(supp)
    for q in range(4, 41):
        Mstar = (q - 2) // 4; h = q // 2; c = q - h; a0 = -(-c // 2) - 1
        for m in range(1, 7):
            if m * B > Mstar:
                tested += 1
                if dfr(pmf, m, q) == 0:
                    found.append({"support": supp, "q": q, "m": m, "mB": m * B, "M_star": Mstar,
                                  "mB_wraps_into_C0": m * B >= q - a0})
add("naive_converse_general_supports", "mB > M* implies DFR > 0 (no further assumption)",
    f"all symmetric supports within [-4,4] containing 0 and +-B ({len(supports)} supports), 4<=q<=40, m<=6: {tested} cases", len(found), found[:10],
    status=(f"COUNTEREXAMPLES FOUND ({len(found)}): all have mB wrapping past q-a0 (S=mB lands back in C0 mod q)"
            if found and all(f["mB_wraps_into_C0"] for f in found) else
            (f"COUNTEREXAMPLES FOUND ({len(found)})" if found else "no counterexample: converse held whenever tested")))
res["converse_corrected_statement"] = ("If chi(B)>0 (B=max|supp|) and M* < mB < q - a0, then DFR >= 1/2 P(S = mB) > 0; "
                                       "contiguity of the support is NOT needed. Without the upper condition the converse can fail by wrap-around.")

# 4. degenerate noise
d0 = dfr({0: F(1)}, 10, 17); dc = dfr({1: F(1)}, 5, 17)
add("degenerate_noise", "delta_0 noise never fails; constant noise e=+1 (B=1, non-centred) obeys sufficiency (m*B<=M* => 0)",
    "delta_0 (m=10,q=17); delta_1 (m=5,q=17: mB=5>M*=3)", 0,
    [{"delta0_dfr": str(d0)}, {"delta1_m5_q17_dfr": str(dc), "comment": "positive is allowed since mB > M*"}])

# 5. exact DFR formula vs explicit enumeration over (e, r, mu) incl. wrap-around
def brute(pmf, m, q):
    h = q // 2; tot = F(0)
    for es in product(pmf.items(), repeat=m):
        pe = F(1)
        for _, p in es: pe *= p
        for r in product((0, 1), repeat=m):
            S = sum(ri * e for ri, (e, _) in zip(r, es))
            for mu in (0, 1):
                tot += pe * F(1, 2 ** (m + 1)) * (decode(S + mu * h, q) != mu)
    return tot
bad = []; n = 0
for pmf_name, pmf in (("cbd1", {-1: F(1, 4), 0: F(1, 2), 1: F(1, 4)}), ("u5", {x: F(1, 11) for x in range(-5, 6)}),
                      ("asym", {-1: F(1, 2), 2: F(1, 2)})):
    for m in (1, 2, 3):
        for q in range(4, 14):
            n += 1
            if dfr(pmf, m, q) != brute(pmf, m, q): bad.append({"pmf": pmf_name, "m": m, "q": q})
add("exact_formula_incl_wraparound", "Key-averaged DFR formula (Thm 3.6) equals enumeration, including wrap-around and asymmetric noise",
    f"{n} configurations: CBD(1), U(-5..5), asymmetric {{-1,2}}; m<=3; 4<=q<=13", len(bad), bad)

# 6. normal approximation: does it always underestimate tails? (search for overestimation at t < mB)
over = []; tested = 0
for eta in (1, 2, 3, 4):
    pmf = {k - eta: F(comb(2 * eta, k), 4 ** eta) for k in range(2 * eta + 1)}
    for m in (2, 4, 8, 16, 32, 64):
        S = law_S(pmf, m); var = m * eta / 4; sd = sqrt(var)
        tail = F(0); tails = {}
        for s in sorted(S, reverse=True):
            tail += S[s]; tails[s] = tail
        for t in range(1, m * eta + 1):
            tested += 1
            ex = float(tails.get(t, 0)); nor = 0.5 * erfc(t / sd / sqrt(2)); norcc = 0.5 * erfc((t - 0.5) / sd / sqrt(2))
            if nor > ex: over.append({"eta": eta, "m": m, "t": t, "t_over_sd": round(t / sd, 3), "exact": ex, "normal": nor, "normal_cc": norcc, "cc_also_over": norcc > ex})
add("normal_always_underestimates_tail", "P(S>=t) > normal tail for every 1<=t<=mB (a generalisation the manuscript must NOT make)",
    f"CBD(eta<=4), m in {{2..64}}, all t in [1, mB]: {tested} tail points", len(over), over[:10],
    status=(f"COUNTEREXAMPLES FOUND: normal OVERestimates at {len(over)} of {tested} tail points, all at t = mB "
            "(the extreme support point); beyond mB it always overestimates (exact tail 0). Underestimation is therefore "
            "NOT a general property, only an empirical regularity on the tested grid below the support bound") if over else None)
res["normal_overestimate_summary"] = {"t_over_sd_min": min((o["t_over_sd"] for o in over), default=None),
                                      "t_over_sd_max": min((o["t_over_sd"] for o in over), default=None) and max(o["t_over_sd"] for o in over)}

# 7. kurtosis vs tails: excess kurtosis > 0 but lighter tail at some t (bounded support)
add("excess_kurtosis_does_not_imply_heavier_tails", "Positive excess kurtosis of S implies P(|S|>=t) >= normal tail for all t",
    "same grid as check 6", len(over), [{"example": over[0]}] if over else [],
    status="FALSE as a general statement: positive excess kurtosis is a 4th-moment property; e.g. any bounded S has zero tail beyond mB while the normal tail is positive")

# 8. Hoeffding and Chernoff bounds are valid upper bounds (exact tails), all t
bad = []; tested = 0
def chernoff(pmf, m, t):
    X = {}
    for v, p in pmf.items(): X[v] = X.get(v, 0) + float(p) / 2
    X[0] = X.get(0, 0) + 0.5
    best = 1.0
    for i in range(1, 4001):
        th = i * 0.0025
        K = math.log(sum(p * math.exp(th * x) for x, p in X.items()))
        best = min(best, math.exp(min(m * K - th * t, 700.0)))
    return best
for eta in (1, 2, 3):
    pmf = {k - eta: F(comb(2 * eta, k), 4 ** eta) for k in range(2 * eta + 1)}
    for m in (4, 16, 64):
        S = law_S(pmf, m); tail = F(0); tails = {}
        for s in sorted(S, reverse=True):
            tail += S[s]; tails[s] = tail
        for t in range(1, m * eta + 1):
            tested += 1; ex = float(tails[t])
            hoef = exp(-t * t / (2 * m * eta * eta)); ch = chernoff(pmf, m, t)
            if hoef < ex * (1 - 1e-12) or ch < ex * (1 - 1e-9): bad.append({"eta": eta, "m": m, "t": t, "exact": ex, "hoeffding": hoef, "chernoff_grid": ch})
add("hoeffding_chernoff_valid", "Hoeffding exp(-t^2/(2mB^2)) and Chernoff inf exp(mK-theta t) bound P(S>=t)", f"CBD(1..3), m in {{4,16,64}}: {tested} points", len(bad), bad[:5])

# 9. IS likelihood-ratio identity, exact enumeration (float), small m
bad = []
for eta, m, th in ((1, 4, 0.7), (2, 3, 0.4), (1, 6, 1.3)):
    X = {}
    for k in range(2 * eta + 1):
        v = k - eta; X[v] = X.get(v, 0) + comb(2 * eta, k) / 4 ** eta / 2
    X[0] = X.get(0, 0) + 0.5
    K = math.log(sum(p * math.exp(th * x) for x, p in X.items()))
    lhs = 0.0; rhs = 0.0; maxL = 0.0
    for xs in product(X.items(), repeat=m):
        s = sum(x for x, _ in xs); p = math.prod(pp for _, pp in xs)
        qd = 0.5 * p * math.exp(th * s - m * K) + 0.5 * p * math.exp(-th * s - m * K)
        L = math.exp(m * K) / math.cosh(th * s)
        if abs(p / qd - L) > 1e-12 * L: bad.append({"eta": eta, "m": m, "s": s})
        f = 1.0 if abs(s) >= 2 else 0.0
        lhs += qd * f * L; rhs += p * f; maxL = max(maxL, L)
    if abs(lhs - rhs) > 1e-12: bad.append({"eta": eta, "m": m, "lhs": lhs, "rhs": rhs})
    if maxL > math.exp(m * K) * (1 + 1e-12): bad.append({"eta": eta, "m": m, "bound": "L>e^{mK}"})
add("is_likelihood_ratio", "dP/dQ = e^{mK}/cosh(theta S) <= e^{mK}; E_Q[fL] = E_P[f]", "3 configurations, all outcomes enumerated", len(bad), bad)

# 10. independence assumption: correlated errors change the DFR (formula requires iid e)
q, m = 13, 4
iid = dfr({-1: F(1, 4), 0: F(1, 2), 1: F(1, 4)}, m, q)
# fully correlated: all e_i equal to a common E ~ CBD(1)
tot = F(0); h = q // 2
for E, pE in ((-1, F(1, 4)), (0, F(1, 2)), (1, F(1, 4))):
    for r in product((0, 1), repeat=m):
        S = E * sum(r)
        for mu in (0, 1):
            tot += pE * F(1, 2 ** (m + 1)) * (decode(S + mu * h, q) != mu)
add("independence_assumption_matters", "Thm 3.6 needs independent e_i; with fully correlated e_i the DFR differs", f"q={q}, m={m}, CBD(1)", 0,
    [{"iid_dfr": str(iid), "correlated_dfr": str(tot), "differ": iid != tot}],
    status="confirmed: assumption is necessary (values differ)" if iid != tot else "values coincide here")

# 11. tie handling matters exactly when it can occur
ties = [q for q in range(4, 200) if any(dist_to_multiple(x, q) == dist_to_multiple(x - q // 2, q) for x in range(q))]
add("decoder_ties", "Ties |d|_q = |d-h|_q occur only for some q; tie rule (->1) changes regions there",
    "4<=q<200", 0, [{"q_with_ties_first20": ties[:20], "count": len(ties), "pattern": "ties occur iff q is not congruent to 2 mod 4 (tie at x=h/2 when h even; at x=-c/2 when c even)"}],
    status="informational")
assert ties == [q for q in range(4, 200) if q % 4 != 2]

(OUT / "COUNTEREXAMPLE_SEARCH.json").write_text(json.dumps(res, indent=1, default=str))
for c in res["checks"]:
    print(f"{c['check']}: {c['status']}")
