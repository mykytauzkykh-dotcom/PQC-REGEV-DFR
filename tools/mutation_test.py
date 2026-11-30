"""Hand-written mutation testing (no mutmut available).  Each mutant is a single textual change in src/;
the full test suite is run; a mutant is 'killed' if any test fails.  Files are always restored.
Usage: python3 tools/mutation_test.py -> reports/mutation_results.json"""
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
 ("rare_event.py", "L = np.exp(m * Kt - logcosh)", "L = np.exp(m * Kt - logcosh) * 1.05", "IS weight biased by 5%"),
 ("statistics.py", "hi = 1.0 if k == n else float(beta.ppf(1 - a / 2, k + 1, n - k))", "hi = 1.0 if k == n else float(beta.ppf(1 - a, k + 1, n - k))", "Clopper-Pearson upper quantile wrong"),
 ("statistics.py", "return 1 - (1 - conf) ** (1 / n)", "return 1 - conf ** (1 / n)", "zero-failure bound wrong"),
 ("ntt.py", "A[k], A[k + half] = (u + v) % q, (u - v) % q", "A[k], A[k + half] = (u + v) % q, (v - u) % q", "butterfly sign"),
 ("ntt.py", "pinv = pow(psi, -1, q)", "pinv = psi", "negacyclic untwist wrong"),
 ("ntt.py", "c[2 * i] = (a0 * b0 + a1 * b1 * g) % KQ", "c[2 * i] = (a0 * b0 - a1 * b1 * g) % KQ", "base multiplication gamma sign"),
 ("polynomial_arithmetic.py", "c[k - n] -= ai * b[j]", "c[k - n] += ai * b[j]", "negacyclic -> cyclic"),
 ("modular_arithmetic.py", "return r - q if r > q // 2 else r", "return r - q if r >= q // 2 else r", "centred representative boundary"),
]
res = []
for f, old, new, desc in MUTANTS:
    p = ROOT / "src" / f; orig = p.read_text()
    assert old in orig, (f, old)
    try:
        p.write_text(orig.replace(old, new, 1))
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "tests"], cwd=ROOT,
                           capture_output=True, text=True, timeout=600)
        killed = r.returncode != 0
    finally:
        p.write_text(orig)
    res.append({"file": f, "description": desc, "killed": killed})
    print(("KILLED  " if killed else "SURVIVED"), f, desc, flush=True)
nonequiv = [r for r in res if "EQUIVALENT" not in r["description"]]
score = sum(r["killed"] for r in nonequiv) / len(nonequiv)
(ROOT / "reports" / "mutation_results.json").write_text(json.dumps({"mutants": res, "non_equivalent": len(nonequiv),
    "killed_non_equivalent": sum(r["killed"] for r in nonequiv), "mutation_score": score}, indent=2))
print("score", score)
