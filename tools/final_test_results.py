"""Run the complete test suite (tests/ + INDEPENDENT_REFERENCE_IMPLEMENTATION/) and write FINAL_TEST_RESULTS.json.
Skipped tests are counted separately and never as passed.  Usage: python3 tools/final_test_results.py"""
import datetime, json, os, platform, subprocess, sys, time
import xml.etree.ElementTree as ET
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
xml = ROOT / "phase13_17" / "final_tests_junit.xml"
t = time.time()
r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--junitxml={xml}",
                    "tests", "INDEPENDENT_REFERENCE_IMPLEMENTATION"], cwd=ROOT, capture_output=True, text=True)
dt = time.time() - t
suites = ET.parse(xml).getroot()
suites = [suites] if suites.tag == "testsuite" else list(suites)
tot = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0}
per_file = {}
for s in suites:
    for k in tot:
        tot[k] += int(s.get(k, 0))
    for c in s.iter("testcase"):
        f = (c.get("classname") or "").split(".")
        key = "/".join(f[:-1]) if len(f) > 1 else f[0]
        d = per_file.setdefault(key, {"tests": 0, "failed": 0, "skipped": 0})
        d["tests"] += 1
        if c.find("failure") is not None or c.find("error") is not None:
            d["failed"] += 1
        if c.find("skipped") is not None:
            d["skipped"] += 1
passed = tot["tests"] - tot["failures"] - tot["errors"] - tot["skipped"]
import numpy, scipy
cov = json.loads((ROOT / "phase13_17/coverage/coverage.json").read_text()) if (ROOT / "phase13_17/coverage/coverage.json").exists() else {}
mut = json.loads((ROOT / "reports/mutation_results_phase15.json").read_text()) if (ROOT / "reports/mutation_results_phase15.json").exists() else {}
out = {"generated": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
       "git_commit": subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip(),
       "command": "python3 -m pytest -q tests INDEPENDENT_REFERENCE_IMPLEMENTATION",
       "pytest_exit_code": r.returncode, "seconds": round(dt, 1),
       "collected": tot["tests"], "passed": passed, "failed": tot["failures"], "errors": tot["errors"], "skipped": tot["skipped"],
       "skipped_counted_as_passed": False, "per_module": per_file,
       "coverage_src_percent": cov.get("total_percent"), "coverage_note": "line coverage of src/ via sys.monitoring (tools/line_coverage.py)",
       "mutation": {k: mut.get(k) for k in ("non_equivalent", "killed_non_equivalent", "mutation_score")},
       "environment": {"python": platform.python_version(), "numpy": numpy.__version__, "scipy": scipy.__version__,
                       "platform": platform.platform(), "cpu_count": os.cpu_count()}}
(ROOT / "FINAL_TEST_RESULTS.json").write_text(json.dumps(out, indent=2))
print(json.dumps({k: out[k] for k in ("collected", "passed", "failed", "errors", "skipped", "seconds")}))
