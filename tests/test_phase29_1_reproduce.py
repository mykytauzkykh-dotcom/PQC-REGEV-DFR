"""P29-03 regression tests for reproduce_all.py: exit codes and statuses PASS / FAIL / SKIPPED / NOT RUN."""
import json, subprocess, sys, textwrap
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import reproduce_all as R

PY = sys.executable
OK = [PY, "-c", "pass"]
BAD = [PY, "-c", "import sys; sys.exit(3)"]


def test_failing_child_gives_fail_and_nonzero_overall(tmp_path):
    steps = [R.Step("a", BAD), R.Step("b", OK, requires=("a",)), R.Step("c", OK)]
    code, res = R.run_steps(steps, quick=False, out_dir=tmp_path)
    assert code == 1
    assert res["a"]["status"] == R.FAIL and res["a"]["exit_code"] == 3
    assert res["b"]["status"] == R.NOT_RUN
    assert res["c"]["status"] == R.PASS


def test_all_pass_gives_zero(tmp_path):
    code, res = R.run_steps([R.Step("a", OK), R.Step("b", OK, requires=("a",))], quick=False, out_dir=tmp_path)
    assert code == 0 and all(r["status"] == R.PASS for r in res.values())


def test_quick_mode_skips_full_only_steps(tmp_path):
    code, res = R.run_steps([R.Step("a", OK), R.Step("full", BAD, quick=False), R.Step("dep", OK, quick=False, requires=("full",))],
                            quick=True, out_dir=tmp_path)
    assert code == 0 and res["full"]["status"] == R.SKIPPED and res["dep"]["status"] == R.SKIPPED


def test_missing_program_is_fail(tmp_path):
    code, res = R.run_steps([R.Step("x", ["/nonexistent/program-xyz"])], quick=False, out_dir=tmp_path)
    assert code == 1 and res["x"]["status"] == R.FAIL and "FileNotFoundError" in res["x"]["message"]


def test_exception_in_function_step_is_fail(tmp_path):
    def boom(out):
        raise RuntimeError("boom")
    code, res = R.run_steps([R.Step("f", func=boom)], quick=False, out_dir=tmp_path)
    assert code == 1 and res["f"]["status"] == R.FAIL and "RuntimeError" in res["f"]["message"]


def test_timeout_is_fail(tmp_path):
    code, res = R.run_steps([R.Step("slow", [PY, "-c", "import time; time.sleep(5)"])], quick=False, out_dir=tmp_path, timeout=0.5)
    assert code == 1 and res["slow"]["status"] == R.FAIL and "timeout" in res["slow"]["message"]


def test_missing_dependency_detected(monkeypatch, tmp_path):
    monkeypatch.setattr(R, "REQUIRED_MODULES", ("numpy", "no_such_module_p291"))
    ok, msg = R.check_dependencies(tmp_path)
    assert not ok and "no_such_module_p291" in msg
    monkeypatch.setattr(R, "REQUIRED_MODULES", ("numpy",))
    assert R.check_dependencies(tmp_path)[0]


def test_dependency_failure_blocks_dependants(monkeypatch, tmp_path):
    monkeypatch.setattr(R, "REQUIRED_MODULES", ("no_such_module_p291",))
    steps = [R.Step("dependencies", func=R.check_dependencies), R.Step("tests", OK, requires=("dependencies",))]
    code, res = R.run_steps(steps, quick=True, out_dir=tmp_path)
    assert code == 1 and res["tests"]["status"] == R.NOT_RUN


@pytest.mark.parametrize("child,expected", [("import sys; sys.exit(3)", 1), ("pass", 0)])
def test_process_exit_code_end_to_end(tmp_path, child, expected):
    script = textwrap.dedent(f"""
        import sys; sys.path.insert(0, {str(ROOT)!r})
        import reproduce_all as R
        R.build_steps = lambda out: [R.Step("child", [sys.executable, "-c", {child!r}])]
        sys.exit(R.main(["--quick", "--out", {str(tmp_path)!r}]))
    """)
    r = subprocess.run([PY, "-c", script], cwd=ROOT)
    assert r.returncode == expected
    summary = json.loads((tmp_path / "REPRODUCTION_RUN.json").read_text())
    assert summary["overall_exit_code"] == expected


def test_refuses_to_write_into_data_dir():
    assert R.main(["--quick", "--out", str(ROOT / "data" / "x")]) == 2


def test_build_steps_quick_contains_phase21_subset(tmp_path):
    names = {s.name: s for s in R.build_steps(tmp_path)}
    assert names["phase21_subset"].quick and names["certified_bounds"].quick
    assert not names["experiments"].quick and not names["recertify"].quick and names["integrity"].quick
