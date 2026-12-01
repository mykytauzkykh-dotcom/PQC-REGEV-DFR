"""Phase 20: computational audit of every statement of the revised manuscript, searching for counterexamples.
Exact arithmetic unless stated. Output: COUNTEREXAMPLES.json (root)."""
import itertools, json, math, sys
from fractions import Fraction
from decimal import Decimal, localcontext
sys.path.insert(0, '.'); sys.path.insert(0, 'INDEPENDENT_REFERENCE_IMPLEMENTATION')
import refimpl as R
from src import lwe, exact_probability as ep, noise_distributions as nd
out = {}
# L1 region formulas, both tie conventions, q = 4..10000 (independent decoder from refimpl for ties->1; literal for ties->0)
def dec0(d, q):
    h = q // 2; a, b = R.centred(d, q), R.centred(d - h, q)
    return 0 if a <= b else 1
viol = []
for q in range(4, 10001):
    k, r = divmod(q, 4)
    for ties, decf, pred in ((1, R.decode, {0: (k-1, k-1), 1: (k, k-1), 2: (k, k), 3: (k, k)}[r]),
                             (0, dec0, {0: (k, k), 1: (k, k), 2: (k, k), 3: (k+1, k)}[r])):
        b0 = 0
        while decf(b0 + 1, q) == 0: b0 += 1
        a0 = 0
        while decf(-(a0 + 1), q) == 0: a0 += 1
        zeros = sum(1 for x in range(q) if decf(x, q) == 0)
        if (a0, b0) != pred or zeros != a0 + b0 + 1:
            viol.append((q, ties, (a0, b0), pred))
out["L_region_q4_10000_both_ties"] = {"violations": viol[:20], "count": len(viol)}
# T threshold and lower bound DFR >= 1/2 P(S = M*+1), exhaustive small cases with full-interval CBD / uniform laws
v2 = []; checked = 0
for q in range(4, 80):
    M = (q - 2) // 4
    for law in [nd.cbd(1), nd.cbd(2), nd.uniform(1), nd.uniform(2), nd.uniform(3)]:
        B = law.bound
        for m in range(1, 2 * M // max(B, 1) + 3):
            dfr = ep.dfr_exact(law, m, q); checked += 1
            if (m * B <= M) != (dfr == 0):
                v2.append(("iff", q, law.name, law.params, m))
            if m * B >= M + 1:
                lo, w, den = ep.sum_distribution_exact(nd.per_term(law), m)
                pS = Fraction(w[M + 1 - lo], den) if 0 <= M + 1 - lo < len(w) else Fraction(0)
                if dfr < pS / 2:
                    v2.append(("lowerbound", q, law.name, law.params, m, float(dfr), float(pS / 2)))
out["T_threshold_and_lower_bound"] = {"cases": checked, "violations": v2[:20], "count": len(v2)}
# moments lemma: kurt X = 2 kurt chi; CBD kurt = 3 - 1/eta; uniform kurt formula; excess kurtosis of S = (kurt X - 3)/m
mv = []
def mom(p, k): return sum(Fraction(x) ** k * w for x, w in p.items())
for law in [nd.cbd(e) for e in range(1, 9)] + [nd.uniform(a) for a in range(1, 9)]:
    p = law.pmf_fraction(); X = nd.per_term(law).pmf_fraction()
    kc = mom(p, 4) / mom(p, 2) ** 2; kx = mom(X, 4) / mom(X, 2) ** 2
    if kx != 2 * kc: mv.append(("kurtX", law.name, law.params))
    if law.name == "cbd" and kc != 3 - Fraction(1, law.params["eta"]): mv.append(("cbd", law.params))
    if law.name == "uniform":
        a = law.params["a"]
        if kc != Fraction(3, 5) * (3 * a * a + 3 * a - 1) / (a * (a + 1)): mv.append(("uniform", a))
    for m in (2, 3, 5):
        lo, w, den = ep.sum_distribution_exact(nd.per_term(law), m)
        S = {lo + i: Fraction(c, den) for i, c in enumerate(w) if c}
        ex = mom(S, 4) / mom(S, 2) ** 2 - 3
        if ex != (kx - 3) / m: mv.append(("excess_S", law.name, law.params, m))
out["L_moments"] = {"violations": mv, "count": len(mv)}
# exact DFR formula vs brute force over (e, r, mu)
bf = []
for law, m, q in [(nd.cbd(1), 4, 7), (nd.cbd(2), 3, 9), (nd.uniform(1), 5, 6), (nd.uniform(2), 3, 5), (nd.cbd(1), 6, 4)]:
    p = law.pmf_fraction(); tot = Fraction(0)
    for ev in itertools.product(sorted(p), repeat=m):
        w = math.prod(p[x] for x in ev)
        tot += w * R.dfr_fixed_key_bruteforce(list(ev), q)
    if tot != ep.dfr_exact(law, m, q): bf.append((law.name, law.params, m, q))
out["T_exact_formula_bruteforce"] = {"violations": bf, "count": len(bf)}
# per-key lemma: exhaustive invariance check over all keys for small m
pk = []
for law, m, q in [(nd.cbd(2), 5, 11), (nd.uniform(2), 4, 9)]:
    groups = {}
    for ev in itertools.product(sorted(law.pmf_fraction()), repeat=m):
        key = (sum(ev), tuple(sorted(abs(x) for x in ev)))
        groups.setdefault(key, set()).add(ep.dfr_fixed_key_exact(list(ev), q))
    bad = [k for k, s in groups.items() if len(s) > 1]
    pk.append({"law": law.name, "m": m, "q": q, "classes": len(groups), "keys": len(law.pmf_fraction()) ** m, "classes_with_two_values": len(bad)})
# is (T, histogram) also NECESSARY? count distinct DFR values vs classes (coarser invariants may suffice)
    vals = {}
    for k, s in groups.items():
        vals.setdefault(next(iter(s)), []).append(k)
    pk[-1]["distinct_dfr_values"] = len(vals)
out["L_per_key_invariance_exhaustive"] = pk
# IS unbiasedness: exact expectation under the mixture proposal (high-precision decimal)
with localcontext() as ctx:
    ctx.prec = 60
    law, m, q, th = nd.cbd(1), 6, 7, Decimal("0.7")
    X = nd.per_term(law).pmf_fraction(); xs = sorted(X)
    K = sum(Decimal(X[x].numerator) / Decimal(X[x].denominator) * (th * x).exp() for x in xs).ln()
    tot = Decimal(0); fw = ep.failure_weights_mod_q(q)
    for xv in itertools.product(xs, repeat=m):
        S = sum(xv); P = math.prod(X[x] for x in xv)
        Pd = Decimal(P.numerator) / Decimal(P.denominator)
        Qp = Pd * (th * S - m * K).exp(); Qm = Pd * (-th * S - m * K).exp()
        Q = (Qp + Qm) / 2
        L = (m * K).exp() / ((th * S).exp() + (-th * S).exp()) * 2
        tot += Q * Decimal(float(fw[S % q])) * L if fw[S % q] else 0
    ex = ep.dfr_exact(law, m, q)
    out["P_IS_unbiased_exact_expectation"] = {"E_Q[fL]": str(tot), "exact_DFR": str(Decimal(ex.numerator) / Decimal(ex.denominator)),
        "abs_diff": str(abs(tot - Decimal(ex.numerator) / Decimal(ex.denominator)))}
# counterexamples recorded earlier
c13 = json.load(open('phase13_17/math/counterexamples.json'))
out["earlier_counterexamples_phase13"] = {k: c13[k] for k in ("P13_02_single_variable",) } | {"P13_06_converse_summary": c13["P13_06_converse_search"]["summary"], "P13_02_rows_where_normal_overestimates": [r for r in c13["P13_02_tail_vs_kurtosis"]["rows"] if r["normal_over_exact_log10"] > 0]}
json.dump(out, open('COUNTEREXAMPLES.json', 'w'), indent=1, default=str)
print(json.dumps({k: (v.get("count") if isinstance(v, dict) and "count" in v else v) for k, v in out.items() if k != "earlier_counterexamples_phase13"}, indent=1, default=str))
