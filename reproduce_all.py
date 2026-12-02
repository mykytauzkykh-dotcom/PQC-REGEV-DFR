"""Full reproduction script (Phase 22). Works on Windows and Linux (pure Python; no shell features).
Usage:  python reproduce_all.py [--quick]
  --quick : tests + certification checks + Phase-21 Q1 subset (~10 min)
  default : additionally re-runs E1-E10 into ./data_reproduced and compares column by column (~20-30 min on 2 cores)
Original data in data/raw are never modified."""
import os, subprocess, sys, time, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent
PY = sys.executable
def run(args, env=None, ok_codes=(0,)):
    t = time.time(); print(">>", " ".join(args), flush=True)
    r = subprocess.run(args, cwd=ROOT, env={**os.environ, **(env or {})})
    print(f"   exit {r.returncode} in {time.time() - t:.0f} s", flush=True)
    return r.returncode
log = {}
log["tests"] = run([PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests", "INDEPENDENT_REFERENCE_IMPLEMENTATION"])
log["certified_bounds"] = run([PY, "phase18_23/certify_bounds.py"])
if "--quick" not in sys.argv:
    log["experiments"] = run([PY, "-m", "experiments.run", "all"], env={"MCPQC_DATA_DIR": str(ROOT / "data_reproduced")})
    log["compare"] = run([PY, "phase13_17/reproduction/column_diff.py", str(ROOT / "data_reproduced")])
    log["recertify"] = run([PY, "phase18_23/recertify.py"])
(ROOT / "REPRODUCTION_RUN.json").write_text(json.dumps(log, indent=2))
print(log)
