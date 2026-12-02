"""Reproduction script (Phase 22; rewritten in Phase 29.1 after audit point P29-03). Windows and Linux, pure Python.

Usage:  python reproduce_all.py [--quick] [--out DIR] [--timeout SECONDS]

  --quick : dependency check, test suite, certified Hoeffding/Chernoff bounds, fixed Phase-21 subset check,
            integrity check of the historical data                                         (~3-5 min)
  default : additionally re-runs E1-E10 into DIR/data, compares them column by column with data/raw, and
            re-certifies the 318 float/exact DFR values into DIR                             (~25-40 min)

Every step gets one status:  PASS (exit code 0), FAIL (non-zero exit code, exception, missing program or timeout),
SKIPPED (not part of the chosen mode), NOT RUN (a step it depends on did not pass).
The script exits with code 0 only if no step has status FAIL or NOT RUN; otherwise with code 1 (2 for bad arguments).

Nothing is written to tracked files: all outputs go to DIR (default ./reproduction_output). The final integrity step
verifies the SHA-256 of data/raw/*, data/processed/* and the certified result files against SHA256SUMS_FINAL.txt."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = sys.executable
PASS, FAIL, SKIPPED, NOT_RUN = "PASS", "FAIL", "SKIPPED", "NOT RUN"
REQUIRED_MODULES = ("numpy", "scipy", "pandas", "pytest")
PROTECTED_GLOBS = ("data/raw/*", "data/processed/*", "CERTIFIED_DFR_RESULTS.json", "CERTIFICATION_COMPARISON.csv",
                   "EXTENDED_SADDLEPOINT_RESULTS.csv", "PER_KEY_EXACT_DISTRIBUTIONS.csv", "phase18_23/certified_bounds.csv")


@dataclass
class Step:
    name: str
    cmd: list | None = None                 # subprocess command, or None for an in-process function
    func: object = None                     # callable(out_dir) -> (ok: bool, message: str)
    env: dict = field(default_factory=dict)
    quick: bool = True                      # part of --quick mode
    requires: tuple = ()


def check_dependencies(out_dir: Path):
    missing, versions = [], {}
    for mod in REQUIRED_MODULES:
        try:
            versions[mod] = __import__(mod).__version__
        except Exception as ex:             # ImportError or a broken installation
            missing.append(f"{mod} ({type(ex).__name__})")
    lock = {}
    lf = ROOT / "requirements-lock.txt"
    if lf.exists():
        for line in lf.read_text().splitlines():
            if "==" in line:
                k, v = line.strip().split("==", 1)
                lock[k.lower()] = v
    mism = {m: (versions[m], lock[m]) for m in versions if m in lock and versions[m] != lock[m]}
    msg = f"python {sys.version.split()[0]}; " + ", ".join(f"{k} {v}" for k, v in versions.items())
    if mism:
        msg += f"; version differs from requirements-lock.txt (allowed, results may differ in the last digits): {mism}"
    if missing:
        return False, "missing modules: " + ", ".join(missing)
    return True, msg


def _protected_files():
    files = []
    for g in PROTECTED_GLOBS:
        files += sorted(p for p in ROOT.glob(g) if p.is_file())
    return files


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check_integrity(out_dir: Path):
    sums_file = ROOT / "SHA256SUMS_FINAL.txt"
    if not sums_file.exists():
        return False, "SHA256SUMS_FINAL.txt not found"
    ref = {}
    for line in sums_file.read_text().splitlines():
        if line.strip():
            h, name = line.split(None, 1)
            ref[name.strip().lstrip("*")] = h
    bad, checked = [], 0
    for p in _protected_files():
        rel = p.relative_to(ROOT).as_posix()
        if rel in ref:
            checked += 1
            if _sha(p) != ref[rel]:
                bad.append(rel)
    if bad:
        return False, f"historical files changed: {bad}"
    return True, f"{checked} protected files unchanged"


def run_step(step: Step, out_dir: Path, timeout: float):
    t = time.time()
    try:
        if step.func is not None:
            ok, msg = step.func(out_dir)
            return (PASS if ok else FAIL), None, msg, time.time() - t
        env = {**os.environ, "MCPQC_OUTPUT_DIR": str(out_dir), **step.env}
        r = subprocess.run(step.cmd, cwd=ROOT, env=env, timeout=timeout)
        return (PASS if r.returncode == 0 else FAIL), r.returncode, "", time.time() - t
    except subprocess.TimeoutExpired:
        return FAIL, None, f"timeout after {timeout} s", time.time() - t
    except Exception as ex:                  # e.g. FileNotFoundError for a missing interpreter
        return FAIL, None, f"{type(ex).__name__}: {ex}", time.time() - t


def run_steps(steps, quick: bool, out_dir: Path, timeout: float = 7200.0):
    out_dir.mkdir(parents=True, exist_ok=True)
    results = {}
    for s in steps:
        if quick and not s.quick:
            results[s.name] = {"status": SKIPPED, "exit_code": None, "message": "not part of --quick", "seconds": 0.0}
        elif any(results.get(r, {}).get("status") != PASS for r in s.requires):
            results[s.name] = {"status": NOT_RUN, "exit_code": None, "seconds": 0.0,
                               "message": "required step did not pass: " + ", ".join(r for r in s.requires
                                                                                 if results.get(r, {}).get("status") != PASS)}
        else:
            print(f">> {s.name}", flush=True)
            st, code, msg, sec = run_step(s, out_dir, timeout)
            results[s.name] = {"status": st, "exit_code": code, "message": msg, "seconds": round(sec, 1)}
        print(f"   {s.name}: {results[s.name]['status']} {results[s.name]['message']}", flush=True)
    overall = 0 if all(r["status"] in (PASS, SKIPPED) for r in results.values()) else 1
    return overall, results


def build_steps(out_dir: Path):
    data_dir = out_dir / "data"
    return [
        Step("dependencies", func=check_dependencies),
        Step("tests", [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests", "INDEPENDENT_REFERENCE_IMPLEMENTATION"],
             requires=("dependencies",)),
        Step("certified_bounds", [PY, "phase18_23/certify_bounds.py"], requires=("dependencies",)),
        Step("phase21_subset", [PY, "phase29_1/phase21_subset_check.py"], requires=("dependencies",)),
        Step("experiments", [PY, "-m", "experiments.run", "all"], env={"MCPQC_DATA_DIR": str(data_dir)}, quick=False,
             requires=("dependencies",)),
        Step("compare", [PY, "phase13_17/reproduction/column_diff.py", str(data_dir)], quick=False, requires=("experiments",)),
        Step("recertify", [PY, "phase18_23/recertify.py"], quick=False, requires=("dependencies",)),
        Step("integrity", func=check_integrity),
    ]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--out", default=str(ROOT / "reproduction_output"))
    ap.add_argument("--timeout", type=float, default=7200.0)
    a = ap.parse_args(argv)
    out_dir = Path(a.out).resolve()
    if out_dir == ROOT or ROOT in out_dir.parents and out_dir.relative_to(ROOT).parts[0] in ("data", "src", "tests"):
        print("refusing to write into the repository's data/src/tests directories", file=sys.stderr)
        return 2
    t0 = time.time()
    overall, results = run_steps(build_steps(out_dir), a.quick, out_dir, a.timeout)
    summary = {"mode": "quick" if a.quick else "full", "overall_exit_code": overall, "seconds": round(time.time() - t0, 1),
               "python": sys.version.split()[0], "platform": sys.platform, "steps": results}
    (out_dir / "REPRODUCTION_RUN.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps({k: v["status"] for k, v in results.items()}), "overall exit", overall)
    return overall


if __name__ == "__main__":
    sys.exit(main())
