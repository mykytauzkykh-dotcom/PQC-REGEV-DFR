"""Phase 13 mathematical checks and counterexample search (P13-02, P13-03, P13-06, P13-10).
Self-contained: does NOT import src/.  Exact integer/rational arithmetic throughout.
Usage: python3 counterexamples.py  -> counterexamples.json"""
import json, math
from fractions import Fraction
from itertools import product

def dist_q(x, q):            # distance from x to nearest multiple of q (definition)
    return min(abs(x - k * q) for k in range(x // q - 1, x // q + 3))

def dec(d, q, ties_to=1):    # decoder by definition; ties_to selects the convention
    a, b = dist_q(d, q), dist_q(d - q // 2, q)
    if a < b: return 0
    if a > b: return 1
    return ties_to

out = {}
# ---------------- P13-03: decoding region per residue class (both tie conventions)
reg = {0: [], 1: [], 2: [], 3: []}; bad = []
for ties in (1, 0):
    for q in range(4, 4001):
        zeros = [x for x in range(-(q // 2) - 1, q // 2 + 2) if dec(x, q, ties) == 0 and -(q - q // 2) < x <= q // 2]
        lo, hi = min(zeros), max(zeros)
        if sorted(zeros) != list(range(lo, hi + 1)): bad.append((q, ties, "region not an interval"))
        a0, b0 = -lo, hi
        k = q // 4; r = q % 4
        if ties == 1:
            pred = {0: (k - 1, k - 1), 1: (k, k - 1), 2: (k, k), 3: (k, k)}[r]
        else:
            pred = {0: (k, k), 1: (k, k), 2: (k, k), 3: (k + 1, k)}[r]
        if (a0, b0) != pred: bad.append((q, ties, (a0, b0), pred))
        if ties == 1 and q <= 40: reg[r].append({"q": q, "a0": a0, "b0": b0})
out["P13_03_region_formulas"] = {
    "ties_to_1": "q=4k: a0=b0=k-1 (symmetric); q=4k+1: a0=k, b0=k-1 (a0=b0+1); q=4k+2: a0=b0=k (symmetric); q=4k+3: a0=b0=k (symmetric)",
    "ties_to_0": "q=4k: a0=b0=k; q=4k+1: a0=b0=k; q=4k+2: a0=b0=k; q=4k+3: a0=k+1, b0=k",
    "checked_q": "4..4000, both conventions", "violations": bad, "examples_ties_to_1": reg}

# ---------------- perfect-correctness threshold for both tie conventions
thr = {}
for ties in (1, 0):
    viol = []
    for q in range(4, 4001):
        h = q // 2; M = 0
        while all(dec(s, q, ties) == 0 and dec(s + h, q, ties) == 1 for s in (M + 1, -(M + 1))): M += 1
        if ties == 1 and M != (q - 2) // 4: viol.append((q, M))
        thr.setdefault(ties, {})[q] = M
    out[f"threshold_ties_to_{ties}"] = {"violations_of_(q-2)//4": viol if ties == 1 else "n/a"}
alt = {q: thr[0][q] for q in range(4, 4001)}
out["threshold_ties_to_0"]["formula_check"] = all(alt[q] == (q - 1) // 4 - (1 if q % 4 == 1 else 0) for q in alt)
out["threshold_ties_to_0"]["observed_formula"] = "M*_alt(q) = floor((q-1)/4) - [q = 1 mod 4]  (verified 4..4000)" if out["threshold_ties_to_0"]["formula_check"] else "see data"
out["threshold_ties_to_0"]["differs_from_ties_to_1_for_q_mod_4"] = sorted({q % 4 for q in alt if alt[q] != thr[1][q]})

# ---------------- P13-06: converse needs assumptions; search with exact attainable sums
def attainable(support, m):
    S = {0}
    for _ in range(m):
        S = {s + r * e for s in S for e in support for r in (0, 1)}
    return S
def fails(s, q):                       # does value s fail for some mu (ties_to=1)?
    return dec(s, q) != 0 or dec(s + q // 2, q) != 1
cex = []
supports = {"contiguous[-B..B]": lambda B: list(range(-B, B + 1)),
            "{-B,0,B}": lambda B: [-B, 0, B], "{-B,B} (no zero)": lambda B: [-B, B],
            "{0,B} (asymmetric)": lambda B: [0, B], "even[-B..B]": lambda B: [x for x in range(-B, B + 1) if x % 2 == 0]}
counts = {}
for name, sp in supports.items():
    n_pos_pred = n_cex = 0
    for B in range(1, 5):
        sup = sp(B)
        if not sup: continue
        Bpos = max(abs(x) for x in sup)
        for q in range(4, 70):
            Ms = (q - 2) // 4
            for m in range(1, 13):
                S = attainable(sup, m)
                dfr_pos = any(fails(s, q) for s in S)
                pred = m * Bpos > Ms
                if pred != dfr_pos:
                    n_cex += 1
                    if len(cex) < 25: cex.append({"support": name, "support_values": sup, "m": m, "q": q, "mB": m * Bpos, "M*": Ms, "DFR_positive": dfr_pos})
                n_pos_pred += pred
    counts[name] = {"cases_with_mB>M*": n_pos_pred, "cases_where_iff_fails": n_cex}
out["P13_06_converse_search"] = {"summary": counts, "examples": cex,
    "note": "sufficiency (mB <= M* => DFR=0) never fails (it is a theorem); the converse needs P(e=x)>0 for a set of values whose attainable subset sums reach b0+1 or another failing value"}

# degenerate: chi = delta_0
out["P13_06_degenerate"] = {"chi=delta0": "B=0: DFR=0 for all m,q (S=0 always); kurtosis undefined (0/0)"}

# ---------------- P13-02: kurtosis does not determine tail comparisons
def pmf_X_cbd(eta):
    w = {k - eta: Fraction(math.comb(2 * eta, k), 4 ** eta) for k in range(2 * eta + 1)}
    X = {x: p / 2 for x, p in w.items()}; X[0] += Fraction(1, 2); return X
def conv_pow(X, m):
    R = {0: Fraction(1)}; base = dict(X); k = m
    def conv(a, b):
        o = {}
        for x, p in a.items():
            for y, r in b.items(): o[x + y] = o.get(x + y, 0) + p * r
        return o
    while k:
        if k & 1: R = conv(R, base)
        k >>= 1
        if k: base = conv(base, base)
    return R
def normal_tail(z): return 0.5 * math.erfc(z / math.sqrt(2))
def log10_normal_tail(z):   # asymptotic-safe: use erfc directly where it does not underflow, else Mills ratio series
    v = normal_tail(z)
    if v > 1e-300: return math.log10(v)
    return (-z * z / 2 - math.log(z * math.sqrt(2 * math.pi)) + math.log1p(-1 / z**2 + 3 / z**4)) / math.log(10)
rows = []
for eta in (1, 2, 3):
    X = pmf_X_cbd(eta); var = sum(p * x * x for x, p in X.items()); m4 = sum(p * x**4 for x, p in X.items())
    exk = float(m4 / var**2 - 3)
    for m in (8, 16, 32, 64, 128):
        S = conv_pow(X, m); sd = math.sqrt(float(var) * m); M = m * eta
        for t in (M // 2, (3 * M) // 4, M - 1, M):
            p = sum(v for s, v in S.items() if s >= t)
            lp = math.log10(p.numerator) - math.log10(p.denominator)
            ln = log10_normal_tail(t / sd)
            rows.append({"chi": f"CBD({eta})", "excess_kurt_X": exk, "m": m, "t": t, "t_over_mB": t / M,
                         "log10_exact_tail": lp, "log10_normal_tail": ln, "normal_over_exact_log10": ln - lp})
over = [r for r in rows if r["normal_over_exact_log10"] > 0]
out["P13_02_tail_vs_kurtosis"] = {"rows": rows, "n_rows": len(rows), "n_normal_overestimates": len(over),
    "first_overestimates": over[:8],
    "conclusion": "Positive excess kurtosis of X does NOT imply that the normal approximation underestimates P(S >= t): for CBD(1) at t = mB the exact tail 8^-m decays faster than the normal tail (~exp(-2m)), so the normal approximation overestimates for large m. The direction of the error depends on the whole law (cumulant generating function / rate function), not on the fourth moment."}
# a single-variable counterexample: positive excess kurtosis but lighter tail than normal beyond its support
p = Fraction(1, 5); a = 1
out["P13_02_single_variable"] = {"law": "P(X=0)=4/5, P(X=+-1)=1/10", "excess_kurtosis": float(Fraction(1) / p - 3),
    "P(|X|>1)": 0, "normal_same_variance_P(|Z|>1)": 2 * normal_tail(1 / math.sqrt(float(p))),
    "comment": "excess kurtosis +2 > 0, yet the tail beyond 1 is zero while the variance-matched normal tail is positive"}

json.dump(out, open("counterexamples.json", "w"), indent=1, default=str)
print(json.dumps({k: (v if k.startswith("threshold") else ("..." if isinstance(v, dict) and len(str(v)) > 400 else v)) for k, v in out.items()}, indent=1, default=str)[:3000])
print("P13-03 violations:", len(bad)); print("P13-06:", counts); print("P13-02 overestimates:", len(over), over[:3])
