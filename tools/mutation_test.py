"""Hand-written mutation testing (no mutmut available).  Each mutant is a single textual change in src/;
the full test suite is run; a mutant is 'killed' if any test fails.  Files are always restored.
Phase 15: expanded set (original 21 + new mutants for the Phase-13 code); also runs the independent-reference
differential tests.  Run it on a COPY of the repository while other jobs use src/ (it edits files in place).
Usage: python3 tools/mutation_test.py -> reports/mutation_results_phase15.json"""
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
MUTANTS = [
 ("lwe.py", "0 if cdist(d, q) < cdist(d - h, q) else 1", "0 if cdist(d, q) <= cdist(d - h, q) else 1", "tie rule flipped"),
 ("lwe.py", "return (dist0 >= dist1).astype(np.int64)", "return (dist0 > dist1).astype(np.int64)", "vectorised tie rule flipped"),
 ("lwe.py", "return (-(-c // 2) - 1, -(-h // 2) - 1)", "return (-(-c // 2) - 1, -(-h // 2))", "region bound off by one"),
 ("lwe.py", "return (q - 2) // 4", "return (q - 1) // 4", "threshold formula wrong"),
 ("lwe.py", "v = (r @ keys.b + mu * (self.q // 2)) % self.q", "v = (r @ keys.b + mu * (self.q // 2 + 1)) % self.q", "wrong encoding of bit 1"),
 ("noise_distributions.py", "w[-lo] += e.denominator", "w[-lo] += 2 * e.denominator", "per-term law: wrong mass at 0"),
 ("noise_distributions.py", "return rng.binomial(2 * eta, 0.5, size=size) - eta", "return rng.binomial(2 * eta, 0.5, size=size) - eta + 0", "EQUIVALENT mutant (control)"),
 ("noise_distributions.py", "tuple(comb(2 * eta, k) for k in range(2 * eta + 1)), 4 ** eta", "tuple(comb(2 * eta, k) for k in range(2 * eta + 1)), 4 ** eta + 1", "CBD denominator wrong"),
 ("exact_probability.py", "f1 = 1 if (x + h) % q in C0 else 0", "f1 = 1 if (x - h) % q in C0 else 0", "mu=1 failure set shifted the wrong way"),
 ("exact_probability.py", "return Fraction(num2, 2 * den)", "return Fraction(num2, den)", "missing factor 1/2 over mu"),
 ("exact_probability.py", "p = 0.5 * (p + shifted)", "p = 0.5 * (p + shifted) * 1.0000001", "per-key DP drift"),
 ("analytical_bounds.py", "return lambda a: 1.0 if a <= 0 else min(1.0, exp(-a * a / (2.0 * m * B * B)))", "return lambda a: 1.0 if a <= 0 else min(1.0, exp(-a * a / (1.0 * m * B * B)))", "Hoeffding constant wrong (bound invalid)"),
 ("analytical_bounds.py", "return lambda a: float(ndtr(-(a - 0.5) / sd))", "return lambda a: float(ndtr(-(a + 0.5) / sd))", "continuity correction sign"),
 ("rare_event.py", "lL = m * Kt - logcosh", "lL = m * Kt - logcosh + 0.05", "IS weight biased by 5%"),
 ("statistics.py", "hi = 1.0 if k == n else float(beta.ppf(1 - a / 2, k + 1, n - k))", "hi = 1.0 if k == n else float(beta.ppf(1 - a, k + 1, n - k))", "Clopper-Pearson upper quantile wrong"),
 ("statistics.py", "return -expm1(log1p(-conf) / n)", "return -expm1(log1p(conf) / n)", "zero-failure bound wrong"),
 ("statistics.py", "return -expm1(log1p(-conf) / n)", "return 1 - (1 - conf) ** (1 / n)", "zero-failure: unstable legacy form restored"),
 ("statistics.py", "if not (0.0 < conf < 1.0):", "if not (0.0 <= conf <= 1.0):", "conf validation weakened"),
 ("certified.py", "return Fraction(n, 2 ** 53 - n)", "return Fraction(n, 2 ** 53)", "gamma_n too small"),
 ("certified.py", "eps = (1 + a.eps) * (1 + b.eps) * (1 + g) - 1", "eps = max(a.eps, b.eps) + g", "error recurrence: no doubling (the P13-07 defect)"),
 ("certified.py", "    if Fraction(f) > x:\n        f = math.nextafter(f, -math.inf)", "    if False:\n        f = math.nextafter(f, -math.inf)", "P18-03: frac_down rounds to nearest"),
 ("certified.py", "w = Decimal(width)                                  # exact (D3)", "w = Decimal(repr(width))", "P18-02: repr(sigma) instead of exact sigma"),
 ("certified.py", "return _C(ROUND_FLOOR, prec).multiply(c, 1 - r), _C(ROUND_CEILING, prec).multiply(c, 1 + r)", "return c, c", "P18-02: no widening of correctly rounded exp"),
 ("certified.py", "upper = Fraction(num_hi, den) + m * eps_out", "upper = Fraction(num_hi, den) + eps_out", "outside mass not multiplied by m"),
 ("certified.py", "    if th < 0:", "    if th < -10:", "P18-04: negative theta accepted"),
 ("certified.py", "A = (1 + gN) * N * (S.delta + TINY_FRAC)", "A = (1 + gN) * (S.delta + TINY_FRAC)", "absolute error not multiplied by N"),
 ("noise_distributions.py", "if sum(e.weights) != e.denominator:", "if sum(e.weights) < 0:", "P18-05: unnormalised law accepted"),
 ("lwe.py", "if not isinstance(m, int) or isinstance(m, bool) or m < 1:\n        raise ValueError(\"m must be an int >= 1\")           # P18-05", "if not isinstance(m, int) or isinstance(m, bool) or m < -100:\n        raise ValueError(\"m must be an int >= 1\")           # P18-05", "P18-05: negative m accepted"),
 ("saddlepoint.py", "if not e.is_symmetric():", "if False:", "asymmetric law accepted by bounds"),
 ("perkey.py", "bs = np.zeros(2 * k * c + 1); bs[::2 * k] = b", "bs = np.zeros(k * c + 1); bs[::k] = b", "per-key: wrong step of epsilon sums"),
 ("certified.py", "return [-((-x) >> drop) for x in w]", "return [x >> drop for x in w]", "upper bracket rounded down"),
 ("certified.py", "return [x >> drop for x in w]", "return [-((-x) >> drop) for x in w]", "lower bracket rounded up"),
 ("certified.py", "upper = Fraction(num_hi, den) + m * eps_out", "upper = Fraction(num_hi, den)", "truncation term dropped from upper bound"),
 ("certified.py", "X_lo[0] = X_lo.get(0, 0) + Fraction(1, 2)", "X_lo[0] = X_lo.get(0, 0) + Fraction(1, 3)", "interval per-term law wrong at 0"),
 ("saddlepoint.py", "u = -math.expm1(-th) * s2", "u = th * s2", "CC1 u replaced by continuous u"),
 ("saddlepoint.py", "u = 2.0 * math.sinh(th / 2.0) * s2", "u = th * s2", "CC2 u replaced by continuous u"),
 ("saddlepoint.py", 'solve_at = a if variant == "lr_cc1" else am', "solve_at = am", "CC1 solved at a-1/2"),
 ("saddlepoint.py", "if span != 1:", "if span != 1 and False:", "span check disabled"),
 ("saddlepoint.py", "return a + math.log(-math.expm1(d))", "return a", "interval probability ignores upper end"),
 ("saddlepoint.py", "val = math.log(0.5) + float(logsumexp(terms))", "val = math.log(0.25) + float(logsumexp(terms))", "log bound halved (invalid bound)"),
 ("lwe.py", "return all(decode(s, q) == 0 and decode(s + h, q) == 1 for s in reach)", "return all(decode(s, q) == 0 for s in reach)", "perfect-correctness check ignores mu=1"),
 ("rare_event.py", "ess_kish = float(wl.sum() ** 2 / (wl ** 2).sum())", "ess_kish = float(sv.sum() ** 2 / (sv ** 2).sum())", "Kish ESS computed from integrand (P13-10 defect)"),
 ("ntt.py", "A[k], A[k + half] = (u + v) % q, (u - v) % q", "A[k], A[k + half] = (u + v) % q, (v - u) % q", "butterfly sign"),
 ("ntt.py", "pinv = pow(psi, -1, q)", "pinv = psi", "negacyclic untwist wrong"),
 ("ntt.py", "c[2 * i] = (a0 * b0 + a1 * b1 * g) % KQ", "c[2 * i] = (a0 * b0 - a1 * b1 * g) % KQ", "base multiplication gamma sign"),
 ("polynomial_arithmetic.py", "c[k - n] -= ai * b[j]", "c[k - n] += ai * b[j]", "negacyclic -> cyclic"),
 ("modular_arithmetic.py", "return r - q if r > q // 2 else r", "return r - q if r >= q // 2 else r", "centred representative boundary"),
]
ONLY = sys.argv[1:]          # optional description substrings: re-run only these mutants
res = []
for f, old, new, desc in MUTANTS:
    if ONLY and not any(o in desc for o in ONLY):
        continue
    p = ROOT / "src" / f; orig = p.read_text()
    assert old in orig, (f, old)
    try:
        p.write_text(orig.replace(old, new, 1))
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "tests", "INDEPENDENT_REFERENCE_IMPLEMENTATION"], cwd=ROOT,
                           capture_output=True, text=True, timeout=600)
        killed = r.returncode != 0
    finally:
        p.write_text(orig)
    res.append({"file": f, "description": desc, "killed": killed})
    print(("KILLED  " if killed else "SURVIVED"), f, desc, flush=True)
nonequiv = [r for r in res if "EQUIVALENT" not in r["description"]]
score = sum(r["killed"] for r in nonequiv) / len(nonequiv)
(ROOT / "reports" / ("mutation_results_phase22_rerun.json" if ONLY else "mutation_results_phase22.json")).write_text(json.dumps({"mutants": res, "non_equivalent": len(nonequiv),
    "killed_non_equivalent": sum(r["killed"] for r in nonequiv), "mutation_score": score}, indent=2))
print("score", score)
