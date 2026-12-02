"""Mutation tests for the Phase-29.1 fixes (P29-02, P29-03, P29-04). Each mutant is applied to a temporary copy of the
relevant files; the mutant is KILLED if the named test file fails. Results: phase29_1/mutation_results.json."""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OLD_CGF = subprocess.run(["git", "show", "d567b1e:src/analytical_bounds.py"], cwd=ROOT, capture_output=True, text=True).stdout
old_cls = OLD_CGF[OLD_CGF.index("class CGF:"):OLD_CGF.index("def _tail_lr")]
cur = (ROOT / "src/analytical_bounds.py").read_text()
new_cls = cur[cur.index("class CGF:"):cur.index("def _tail_lr")]
M = [
 ("P29-02", "zero test ignores failures", "phase29_1/perkey_certify.py", "zero_bits = ds & ~nz", "zero_bits = ds", "tests/test_phase29_1_perkey.py"),
 ("P29-02", "no rounding-error widening", "phase29_1/perkey_certify.py", "lo = Pf / (1 + eps_max); hi = min(F(1), Pf / (1 - eps_max))", "lo = Pf; hi = Pf", "tests/test_phase29_1_perkey.py"),
 ("P29-02", "wrong sign-sum support", "phase29_1/perkey_certify.py", "sh = k * (c - 2 * j)", "sh = k * (c - j)", "tests/test_phase29_1_perkey.py"),
 ("P29-02", "multinomial without denominator", "phase29_1/perkey_certify.py", "            Wn //= math.factorial(c)\n", "            pass\n", "tests/test_phase29_1_perkey.py"),
 ("P29-03", "overall exit code always 0", "reproduce_all.py", "overall = 0 if all(r[\"status\"] in (PASS, SKIPPED) for r in results.values()) else 1", "overall = 0", "tests/test_phase29_1_reproduce.py"),
 ("P29-03", "dependency gating removed", "reproduce_all.py", "elif any(results.get(r, {}).get(\"status\") != PASS for r in s.requires):", "elif False:", "tests/test_phase29_1_reproduce.py"),
 ("P29-03", "exceptions not caught", "reproduce_all.py", "    except Exception as ex:                  # e.g. FileNotFoundError", "    except ZeroDivisionError as ex:          # e.g. FileNotFoundError", "tests/test_phase29_1_reproduce.py"),
 ("P29-03", "timeout ignored", "reproduce_all.py", "env=env, timeout=timeout)", "env=env)", "tests/test_phase29_1_reproduce.py"),
 ("P29-03", "quick mode without Phase-21 subset", "reproduce_all.py", "Step(\"phase21_subset\", [PY, \"phase29_1/phase21_subset_check.py\"], requires=(\"dependencies\",))", "Step(\"phase21_subset\", [PY, \"phase29_1/phase21_subset_check.py\"], quick=False, requires=(\"dependencies\",))", "tests/test_phase29_1_reproduce.py"),
 ("P29-04", "CGF reverted to the Phase-29 class", "src/analytical_bounds.py", new_cls, old_cls, "tests/test_phase29_1_cgf.py"),
 ("P29-04", "zero atoms kept", "src/analytical_bounds.py", "keep = p > 0", "keep = p >= 0", "tests/test_phase29_1_cgf.py"),
 ("P29-04", "shift without log p", "src/analytical_bounds.py", "z = t * self.x + self.lp", "z = t * self.x + 0 * self.lp", "tests/test_phase29_1_cgf.py"),
]
res = []
for issue, desc, f, old, new, test in M:
    tmp = Path(tempfile.mkdtemp())
    for d in ("src", "REFERENCE_V2", "phase21", "phase29_1", "tests"):
        shutil.copytree(ROOT / d, tmp / d, ignore=shutil.ignore_patterns("__pycache__", "*.log", "*.csv"))
    for x in ("reproduce_all.py", "requirements-lock.txt", "SHA256SUMS_FINAL.txt"):
        if (ROOT / x).exists(): shutil.copy(ROOT / x, tmp / x)
    src = (tmp / f).read_text()
    assert src.count(old) == 1, (desc, src.count(old))
    (tmp / f).write_text(src.replace(old, new))
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", test], cwd=tmp, capture_output=True, text=True, timeout=900)
    killed = r.returncode != 0
    res.append({"issue": issue, "mutant": desc, "file": f, "test": test, "killed": killed, "tail": r.stdout.strip().splitlines()[-1][:150]})
    print(issue, desc, "KILLED" if killed else "SURVIVED", flush=True)
    shutil.rmtree(tmp)
json.dump({"mutants": len(res), "killed": sum(x["killed"] for x in res), "results": res}, open(ROOT / "phase29_1/mutation_results.json", "w"), indent=1)
