"""Phase 29.3 mutation tests (Phase-29.2 set, with the squaring mutant applied at its new location _square_pos, plus mutants
for the AUD29.2-01/02 corrections).  Mutation tests for the rigorous interval arithmetic (src/rigorous_interval.py, rigorous brackets in
src/certified.py). KILLED = tests/test_phase29_2_rigorous.py (or the named file) fails on the mutant."""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
RI = "src/rigorous_interval.py"; CE = "src/certified.py"; T = "tests/test_phase29_2_rigorous.py"
M = [
 ("rd rounds to nearest instead of floor", RI, "        return Fr((x.numerator << s) // x.denominator, 1 << s)", "        return Fr(round(Fr(x.numerator << s, x.denominator)), 1 << s)"),
 ("ilog2 off by one", RI, "    e = n.bit_length() - d.bit_length()\n", "    e = n.bit_length() - d.bit_length() + 1\n"),
 ("interval product uses only lo*lo and hi*hi", RI, "        return self._new(min(c), max(c))\n    __rmul__", "        return self._new(c[0], c[3]) if c[0] <= c[3] else self._new(c[3], c[0])\n    __rmul__"),
 ("subtraction with wrong endpoints", RI, "return self._new(self.lo - o.hi, self.hi - o.lo)", "return self._new(self.lo - o.lo, self.hi - o.hi)"),
 ("exp: last partial sum only (no hull)", RI, "            res = s_prev.hull(s_new)            # exp(-t)", "            res = s_new                         # exp(-t)"),
 ("exp: argument reduction to t <= 2", RI, "    while a / (1 << k) > Fr(1, 2):", "    while a / (1 << k) > Fr(2):"),
 ("exp: squaring rounds hi down", RI, "return I(rd(x.lo * x.lo, p), ru(x.hi * x.hi, p), p)", "return I(rd(x.lo * x.lo, p), rd(x.hi * x.hi, p), p)"),
 ("pi: single partial sum", RI, "        A = I(min(a0, a1), max(a0, a1), p + 16); B = I(min(b0, b1), max(b0, b1), p + 16)", "        A = I(a0, a0, p + 16); B = I(b0, b0, p + 16)"),
 ("sqrt: upper bound without ceiling", RI, "        if r * r < N:\n            r += 1\n", "        if False:\n            r += 1\n"),
 ("sqrt: mechanical fix s = max(0, s)", RI, "    s += s % 2                                  # s even", "    s = max(0, s); s += s % 2                   # s even"),
 ("sqrt: odd scale exponent allowed", RI, "    s += s % 2                                  # s even", "    s += 0                                      # s even"),
 ("sqrt: one scale from the upper end for both ends", RI, "    lo = _sqrt_bound(x.lo, p, upper=False)", "    lo = _sqrt_bound(x.lo, p, upper=False) if x.lo == x.hi else _sqrt_bound(x.lo, p - 60 if p > 64 else 4, upper=False)"),
 ("sqrt: floor used for the upper end", RI, "        N = -((-num) // den)                    # ceil", "        N = num // den                          # ceil"),
 ("atanh: tail exponent 2n+3 after n terms (Phase-29.2 wording)", RI, "        tail = t / ((2 * k + 1) * (1 - z * z))", "        tail = t * z * z / ((2 * k + 3) * (1 - z * z))"),
 ("erf: stop before terms decrease", RI, "        if k >= k0 and add.hi < eps:", "        if add.hi < eps or k >= 3:"),
 ("CF: single approximant (no hull)", RI, "        K = _cf_K(Y, N - 1).hull(_cf_K(Y, N))", "        K = _cf_K(Y, N)"),
 ("CF: wrong partial numerator k instead of k/2", RI, "        f = y + Fr(kk, 2) / f", "        f = y + Fr(kk, 1) / f"),
 ("erfc: no extra precision for cancellation", RI, "        pw = p + int(y * y * 3) + 40 ", "        pw = p + 0 * int(y * y * 3) + 4 "),
 ("dgauss: tail bound without geometric factor", CE, "    tail2_hi = _RI.ru(2 * num_hi / den_lo, p)", "    tail2_hi = _RI.ru(2 * num_hi, p)"),
 ("dgauss: untruncated lower bound divides by Z_in only", CE, '    br["untrunc_lo"] = {x: rd(v / ztot_hi, p) for x, v in br["rho_lo"].items()}', '    br["untrunc_lo"] = {x: rd(v / zh, p) for x, v in br["rho_lo"].items()}'),
 ("rgauss: P(+-k) halves swapped", CE, "            plo, phi = (al - bh) / 2, (ah - bl) / 2", "            plo, phi = (ah - bl) / 2, (al - bh) / 2"),
]
TESTS = [T, "tests/test_phase29_3_corrections.py", "tests/test_phase29_1_independent.py"]
res = []
for desc, f, old, new in M:
    tmp = Path(tempfile.mkdtemp())
    for d in ("src", "phase29_2", "tests", "REFERENCE_V2", "INDEPENDENT_REFERENCE_IMPLEMENTATION"):
        shutil.copytree(ROOT / d, tmp / d, ignore=shutil.ignore_patterns("__pycache__", "*.log", "*.csv", "*.json"))
    src = (tmp / f).read_text()
    assert src.count(old) == 1, (desc, src.count(old))
    (tmp / f).write_text(src.replace(old, new))
    try:
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", *TESTS], cwd=tmp, capture_output=True, text=True, timeout=900)
        killed = r.returncode != 0; tail = r.stdout.strip().splitlines()[-1][:160]
    except subprocess.TimeoutExpired:
        killed = True; tail = "timeout (counted as killed: mutant does not terminate within 900 s)"
    res.append({"mutant": desc, "file": f, "killed": killed, "tail": tail}); print(desc, "KILLED" if killed else "SURVIVED", "|", tail, flush=True)
    shutil.rmtree(tmp)
json.dump({"mutants": len(res), "killed": sum(x["killed"] for x in res), "results": res}, open(ROOT / "phase29_3/mutation_results.json", "w"), indent=1)
