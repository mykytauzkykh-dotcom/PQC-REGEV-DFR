"""Phase 30 mutation testing: deliberately wrong versions of the claimed closed forms must be caught by the
verification battery. Writes phase30/MUTATION_RESULTS_PHASE30.json.  Usage: python3 phase30/mutation_phase30.py"""
import json, os, sys, importlib
from fractions import Fraction as F
from math import comb, factorial

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.argv.append("--quick")
import bl_theorems as T
import verify_phase30 as V

ORIG = {k: getattr(T, k) for k in dir(T) if not k.startswith("__")}
HALF = F(1, 2)


def mut(name, desc, **repl):
    return (name, desc, repl)


MUTANTS = [
    mut("M01", "alpha_- = 1/2 for q = 1 mod 4", ALPHA_TABLE={0: (HALF, HALF), 1: (HALF, HALF), 2: (F(1), F(1)), 3: (HALF, F(1))}),
    mut("M02", "alpha_+ and alpha_- swapped for q = 3 mod 4", ALPHA_TABLE={0: (HALF, HALF), 1: (HALF, F(0)), 2: (F(1), F(1)), 3: (F(1), HALF)}),
    mut("M03", "L off by one (L = M* + 2)", L_of=lambda q: (q - 2) // 4 + 2),
    mut("M04", "theta = p/2 instead of p/(2-p)", theta=lambda p: F(p) / 2),
    mut("M05", "conditional-mean limit without the factor 2", limit_cond_mean_ternary=lambda p, rho, D, q: ORIG["abar"](q) * ((1 - F(rho) * F(p)) / (2 - F(p))) ** D),
    mut("M06", "limit-law mean uses theta*(1-rho)", mean_limit_law_ternary=lambda p, rho, D, q: ORIG["abar"](q) * (1 - ORIG["theta"](p) * (1 - F(rho))) ** D),
    mut("M07", "TV bound factor 1 also when alpha_- = 0", tv_upper_bound=lambda p, m, D, q: ORIG["tv_eps"](p, m, D) / (1 - ORIG["tv_eps"](p, m, D))),
    mut("M08", "L_- = L always", L_minus=lambda q: ORIG["L_of"](q)),
    mut("M09", "f(-L) = alpha_+", step_f=lambda q, s: ORIG["alphas"](q)[0] if s == -ORIG["L_of"](q) else ORIG["step_f"](q, s)),
    mut("M10", "trinomial point drops the b >= 1 terms", trinomial_point=lambda m, u, d: comb(m, d) * F(u) ** (m - d) * (1 - 2 * F(u)) ** d),
    mut("M11", "C_s with (Delta!)^s instead of (Delta!)^(s-1)", moment_C_s_ternary=lambda p, rho, D, q, s: ORIG["moment_C_s_ternary"](p, rho, D, q, s) / factorial(D)),
    mut("M12", "moment regime: mismatch whenever s == B (ignores Delta < B)", moment_regime=lambda s, D, B: "mismatch" if s == B else ORIG["moment_regime"](s, D, B)),
    mut("M13", "limit law N ~ Bin(Delta, p/2)", limit_law_ternary=None),
    mut("M14", "E DFR closed form without the factor 2 on Pr[S > L]", total_dfr_ternary_closed=None),
    mut("M15", "Pr[D] ternary counts only the positive side", prob_nonzero_ternary=lambda p, m, q: ORIG["binom_tail"](m, F(p) / 2, ORIG["L_of"](q))),
    mut("M16", "s<1 limit uses (1-rho)^s replaced by (1-rho)", moment_limit_ternary=lambda p, rho, D, q, s: ORIG["moment_limit_ternary"](p, rho, D, q, s) if s >= 1 else
        (sum(float(A) ** s for A in ([ORIG['alphas'](q)[0]] + ([ORIG['alphas'](q)[1]] if ORIG['alphas'](q)[1] > 0 else []))) / ORIG['sigma'](q)) * (1 - float(ORIG['theta'](p)) * float(rho)) ** D),
]


def m13(p, rho, Delta, q):
    ap, am = ORIG["alphas"](q); th = F(p) / 2; rho = F(rho)
    As = [ap, am] if am > 0 else [ap]
    out = {}
    for A in As:
        for n in range(Delta + 1):
            w = A * (1 - rho) ** n
            out[w] = out.get(w, 0) + F(1, len(As)) * comb(Delta, n) * th ** n * (1 - th) ** (Delta - n)
    return out


def m14(p, rho, m, q):
    u = F(rho) * F(p) / 2; L = ORIG["L_of"](q); ap, am = ORIG["alphas"](q); D = m - L
    if D < 0:
        return F(0)
    return (ap + am) * ORIG["trinomial_point"](m, u, D) + sum(ORIG["trinomial_point"](m, u, d) for d in range(D))


def battery():
    V.RESULTS.update({"families": {}, "failures": [], "negative_results": [], "observations": []})
    for fn in (V.V1, V.V3, V.V4, V.V5, V.V7, V.V8):
        try:
            fn()
        except Exception as exc:  # a crash also kills the mutant
            V.RESULTS["failures"].append({"family": fn.__name__, "info": "exception " + repr(exc)[:200]})
            V.RESULTS["families"][fn.__name__ + "_crash"] = {"checks": 1, "failed": 1}
    ids = {repr(f["info"]) for f in V.RESULTS["failures"]}
    return sum(v["failed"] for v in V.RESULTS["families"].values()), sorted({f["family"] for f in V.RESULTS["failures"]}), ids


if __name__ == "__main__":
    out = []
    base_fail, _, base_ids = battery()
    out.append({"id": "M00", "desc": "unmutated baseline", "failed_checks": base_fail})
    for name, desc, repl in MUTANTS:
        if name == "M13":
            repl = {"limit_law_ternary": m13}
        if name == "M14":
            repl = {"total_dfr_ternary_closed": m14}
        for k, v in repl.items():
            setattr(T, k, v)
        try:
            nfail, fams, ids = battery()
        finally:
            for k in repl:
                setattr(T, k, ORIG[k])
        new_fail = len(ids - base_ids)   # a mutant is killed only by failures absent from the unmutated baseline
        out.append({"id": name, "desc": desc, "failed_checks": nfail, "new_failures_vs_baseline": new_fail,
                    "killed": new_fail > 0, "detected_by": fams})
        print(name, desc, "->", "KILLED" if new_fail else "SURVIVED", new_fail, flush=True)
    killed = sum(1 for o in out[1:] if o["killed"])
    res = {"baseline_failed_checks": base_fail, "mutants": len(out) - 1, "killed": killed, "results": out}
    json.dump(res, open(os.path.join(HERE, "MUTATION_RESULTS_PHASE30.json"), "w"), indent=1)
    print("killed", killed, "of", len(out) - 1)
