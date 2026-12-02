"""Phase 24 adversarial audit (criteria fixed in phase24_29/PLAN.md §A before running)."""
import itertools, json, math, random, sys, time
from fractions import Fraction
from decimal import Decimal, localcontext
sys.path.insert(0, '.'); sys.path.insert(0, 'REFERENCE_V2')
import ref2 as R
from src import exact_probability as ep, noise_distributions as nd, lwe, perkey as PK
from src.noise_distributions import Distribution
T0 = time.time(); OUT = {}
def law_dist(law):
    lo = min(law); hi = max(law); den = 1
    for v in law.values(): den = den * v.denominator // math.gcd(den, v.denominator)
    return Distribution("test", lo, tuple(int(law.get(x, 0) * den) for x in range(lo, hi + 1)), den)
F = Fraction
LAWS = {"CBD1": {-1: F(1, 4), 0: F(1, 2), 1: F(1, 4)}, "CBD2": {x: F(math.comb(4, x + 2), 16) for x in range(-2, 3)},
        "U1": {x: F(1, 3) for x in (-1, 0, 1)}, "U2": {x: F(1, 5) for x in range(-2, 3)},
        "sparse_m2_0_2": {-2: F(1, 3), 0: F(1, 3), 2: F(1, 3)}, "asym_0_1": {0: F(1, 2), 1: F(1, 2)},
        "asym_m1_0_2": {-1: F(1, 3), 0: F(1, 3), 2: F(1, 3)}, "delta0": {0: F(1)}, "minus_only": {-1: F(1, 2), 0: F(1, 2)}}
def rec(name, ok, detail=None):
    OUT.setdefault(name, {"violations": 0, "checks": 0, "examples": []})
    OUT[name]["checks"] += 1
    if not ok:
        OUT[name]["violations"] += 1
        if len(OUT[name]["examples"]) < 5: OUT[name]["examples"].append(detail)
# S1 region table, both tie rules, q = 4..2000; production vs ref2
for q in range(4, 2001):
    k, r = divmod(q, 4)
    for ties in (1, 0):
        reg = R.region(q, ties)
        b0 = 0
        while (b0 + 1) % q in reg: b0 += 1
        a0 = 0
        while (-(a0 + 1)) % q in reg: a0 += 1
        contiguous = len(reg) == a0 + b0 + 1
        pred = {0: (k-1, k-1), 1: (k, k-1), 2: (k, k), 3: (k, k)}[r] if ties == 1 else {0: (k, k), 1: (k, k), 2: (k, k), 3: (k+1, k)}[r]
        rec(f"S1_region_table_ties{ties}", contiguous and (a0, b0) == pred, (q, a0, b0, pred))
        if ties == 1:
            rec("S1_production_vs_ref2_decoder", all(lwe.decode(d, q) == R.dec(d, q) for d in range(q)), q)
# S2 threshold (ties 1) over laws, q 4..40, m 1..6; plus the Remark's '±(M*+1) attainable' variant
for name, law in LAWS.items():
    B = max(abs(x) for x in law)
    full = all(law.get(k, 0) > 0 for k in range(-B, B + 1))
    for q in range(4, 41):
        M = (q - 2) // 4
        for m in range(1, 7):
            if len(law) ** m > 800: continue
            d = R.dfr(law, m, q)
            if m * B <= M: rec("S2a_sufficiency_any_law", d == 0, (name, q, m))
            if full and m * B >= M + 1:
                pS = F(0)
                for e in itertools.product(sorted(law), repeat=m):
                    w = math.prod(law[x] for x in e)
                    for r in itertools.product((0, 1), repeat=m):
                        if sum(a * b for a, b in zip(r, e)) == M + 1: pS += w / 2 ** m
                rec("S2b_converse_full_support", d >= pS / 2 and d > 0, (name, q, m))
            # remark variants: attainable +(M*+1) => DFR>0 ; attainable -(M*+1) => DFR>0
            att = {sum(a * b for a, b in zip(r, e)) for e in itertools.product([x for x in law if law[x] > 0], repeat=m) for r in itertools.product((0, 1), repeat=m)}
            if (M + 1) in att: rec("S2c_remark_plus_attainable_implies_failure", d > 0, (name, q, m))
            if -(M + 1) in att: rec("S2d_remark_minus_attainable_implies_failure", d > 0, (name, q, m, "q mod 4 = %d" % (q % 4)))
            rec("S2e_production_perfectly_correct_vs_ref2", lwe.perfectly_correct([x for x in law if law[x] > 0], m, q) == (d == 0), (name, q, m))
# S3 exact formula: production dfr_exact vs ref2 brute force (all laws incl. asymmetric)
for name, law in LAWS.items():
    for q in (4, 5, 6, 7, 9, 11, 13):
        for m in (1, 2, 3, 4):
            if len(law) ** m > 400: continue
            rec("S3_exact_formula_vs_bruteforce", ep.dfr_exact(law_dist(law), m, q) == R.dfr(law, m, q), (name, q, m))
# S4 moments lemma needs mean 0: check claim on all laws with mean 0, and record failures for mean != 0 (boundary)
def mom(p, k): return sum(F(x) ** k * w for x, w in p.items())
for name, law in LAWS.items():
    mean = mom(law, 1); var = mom(law, 2) - mean ** 2
    if var == 0: rec("S4_moments_degenerate_excluded", True); continue
    X = {}
    for x, w in law.items():
        X[x] = X.get(x, 0) + w / 2
    X[0] = X.get(0, 0) + F(1, 2)
    varX = mom(X, 2) - mom(X, 1) ** 2
    key = "S4_moments_mean_zero" if mean == 0 else "S4_moments_nonzero_mean_(outside_hypothesis)"
    rec(key, varX == var / 2, (name, str(varX), str(var / 2)))
# S5 per-key invariance (sufficiency) over all keys, m <= 5, all laws; S6 reflection
for name, law in LAWS.items():
    vals = [x for x in law if law[x] > 0]
    for q in (6, 7, 8, 9, 10, 11, 13, 16):
        m = 5 if len(vals) <= 3 else 4
        groups = {}
        for e in itertools.product(vals, repeat=m):
            d = R.dfr_key(e, q)
            groups.setdefault((sum(e), tuple(sorted(abs(x) for x in e))), set()).add(d)
            if q % 2 == 0 and len(vals) <= 3:
                rec("S6_reflection_even_q", R.dfr_key(tuple(-x for x in e), q) == d, (name, q, e))
        rec("S5_perkey_invariance", all(len(s) == 1 for s in groups.values()), (name, q))
odd_cex = [(q, e) for q in (5, 7, 9, 11) for e in itertools.product((-1, 0, 1, 2), repeat=3) if R.dfr_key(e, q) != R.dfr_key(tuple(-x for x in e), q)]
OUT["S6_reflection_odd_q_counterexamples_found"] = {"count": len(odd_cex), "example": odd_cex[:2]}
# S7 moments k=1,2 vs ref2; zero condition
for name in ("CBD1", "U1", "sparse_m2_0_2", "CBD2"):
    law = LAWS[name]
    for q in (5, 7, 10, 13):
        m = 4 if name != "CBD2" else 3
        r1, r2 = R.moment(law, m, q, 1), R.moment(law, m, q, 2)
        p1, p2 = PK.moments_modq(law_dist(law), m, q)
        rec("S7_moments_mod_q_vs_bruteforce", abs(p1 - float(r1)) <= 1e-12 * max(float(r1), 1e-300) and abs(p2 - float(r2)) <= 1e-12 * max(float(r2), 1e-300), (name, q, float(r1), p1, float(r2), p2))
for name, law in LAWS.items():
    vals = [x for x in law if law[x] > 0]
    for q in range(4, 30):
        M = (q - 2) // 4
        for e in itertools.product(vals, repeat=3):
            if max(sum(x for x in e if x > 0), sum(-x for x in e if x < 0)) <= M:
                rec("S7b_zero_condition", R.dfr_key(e, q) == 0, (name, q, e))
# S8 importance sampling: exact expectation (60 digits) for symmetric X; and for asymmetric X the cosh formula is NOT dP/dQ
def is_expect(law, m, q, th, use_cosh=True):
    X = {}
    for x, w in law.items(): X[x] = X.get(x, 0) + w / 2
    X[0] = X.get(0, 0) + F(1, 2)
    with localcontext() as c:
        c.prec = 60
        thD = Decimal(th); D = lambda f: Decimal(f.numerator) / Decimal(f.denominator)
        Kp = sum(D(w) * (thD * x).exp() for x, w in X.items()).ln(); Km = sum(D(w) * (-thD * x).exp() for x, w in X.items()).ln()
        tot = Decimal(0)
        for xs in itertools.product(sorted(X), repeat=m):
            P = D(math.prod(X[x] for x in xs)); S = sum(xs)
            Q = P * ((thD * S - m * Kp).exp() + (-thD * S - m * Km).exp()) / 2
            L = (m * Kp).exp() / ((thD * S).exp() + (-thD * S).exp()) * 2 if use_cosh else P / Q
            f = (R.enc_fail(S, 0, q) + R.enc_fail(S, 1, q)) / Decimal(2)
            tot += Q * L * Decimal(f)
        return tot
for name in ("CBD1", "U1", "asym_0_1", "asym_m1_0_2"):
    law = LAWS[name]; m, q = 4, 5
    with localcontext() as c_:
        c_.prec = 60
        ex = Decimal(R.dfr(law, m, q).numerator) / Decimal(R.dfr(law, m, q).denominator)   # 60 digits (first run used 28: test artefact)
    v = is_expect(law, m, q, 0.6, True)
    sym = all(law.get(x, 0) == law.get(-x, 0) for x in law)
    key = "S8_IS_unbiased_symmetric" if sym else "S8_IS_cosh_formula_with_asymmetric_law_(outside_hypothesis)"
    rec(key, abs(v - ex) < Decimal(10) ** -45, (name, str(v)[:20], str(ex)[:20]))
# S9 bound containment: failure sets inside the four half-lines, q = 4..2000, |S| <= 3q
for q in range(4, 2001):
    k, r = divmod(q, 4); h = q // 2; c = q - h
    a0, b0 = math.ceil(c / 2) - 1, math.ceil(h / 2) - 1
    ok = True
    for s in range(-3 * q, 3 * q + 1, max(1, q // 50)):
        f0 = lwe.decode(s % q, q) != 0; f1 = lwe.decode((s + h) % q, q) != 1
        if f0 and not (s >= b0 + 1 or s <= -a0 - 1): ok = False
        if f1 and not (s >= c // 2 + 1 or s <= -(h // 2) - 1): ok = False
    # also exact boundary points
    for s in (b0 + 1, -a0 - 1, c // 2 + 1, -(h // 2) - 1, b0, -a0, c // 2, -(h // 2)):
        f0 = lwe.decode(s % q, q) != 0; f1 = lwe.decode((s + h) % q, q) != 1
        if f0 and not (s >= b0 + 1 or s <= -a0 - 1): ok = False
        if f1 and not (s >= c // 2 + 1 or s <= -(h // 2) - 1): ok = False
    rec("S9_bound_containment", ok, q)
# tightness of the half-line thresholds: each threshold point itself fails (so the constants are best possible)
for q in range(4, 2001):
    h = q // 2; c = q - h; a0, b0 = math.ceil(c / 2) - 1, math.ceil(h / 2) - 1
    rec("S9b_thresholds_attained", (lwe.decode((b0 + 1) % q, q) != 0) and (lwe.decode((c // 2 + 1 + h) % q, q) != 1), q)
OUT["_seconds"] = round(time.time() - T0, 1)
json.dump(OUT, open('phase29_2/p24_rerun_results.json', 'w'), indent=1, default=str)
for k, v in OUT.items():
    if isinstance(v, dict) and "violations" in v: print(f"{k:70s} checks={v['checks']:6d} violations={v['violations']}  {v['examples'][:1]}")
    else: print(k, v)
