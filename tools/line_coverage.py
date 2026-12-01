"""Line coverage of src/ under the test suite using sys.monitoring (coverage.py is not installed).
Usage: python3 tools/line_coverage.py [OUTDIR]  -> OUTDIR/COVERAGE_REPORT.md, OUTDIR/coverage.json (default reports/).
Phase 15: also runs INDEPENDENT_REFERENCE_IMPLEMENTATION tests; OUTDIR lets new runs avoid overwriting earlier reports."""
import ast, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SRC = ROOT / "src"
hit = {}
mon = sys.monitoring
TOOL = mon.COVERAGE_ID
mon.use_tool_id(TOOL, "linecov")
def on_line(code, line):
    f = code.co_filename
    if f.startswith(str(SRC)):
        hit.setdefault(f, set()).add(line)
    return mon.DISABLE
mon.register_callback(TOOL, mon.events.LINE, on_line)
mon.set_events(TOOL, mon.events.LINE)
import pytest
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "reports"
OUT.mkdir(parents=True, exist_ok=True)
rc = pytest.main(["-q", "-p", "no:cacheprovider", str(ROOT / "tests"), str(ROOT / "INDEPENDENT_REFERENCE_IMPLEMENTATION")])
mon.set_events(TOOL, 0)

def executable_lines(path):
    src = path.read_text(); tree = ast.parse(src)
    lines = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.stmt) and not isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.Import, ast.ImportFrom)):
            if isinstance(node, ast.Expr) and isinstance(getattr(node, "value", None), ast.Constant) and isinstance(node.value.value, str):
                continue  # docstrings
            lines.add(node.lineno)
    nocover = {i + 1 for i, l in enumerate(src.splitlines()) if "pragma: no cover" in l}
    return lines - nocover

rows, tot_e, tot_h = [], 0, 0
for p in sorted(SRC.glob("*.py")):
    ex = executable_lines(p); h = hit.get(str(p), set()) & ex
    tot_e += len(ex); tot_h += len(h)
    rows.append({"file": f"src/{p.name}", "statements": len(ex), "covered": len(h),
                 "percent": round(100 * len(h) / len(ex), 1) if ex else 100.0, "missing": sorted(ex - h)})
res = {"pytest_exit_code": int(rc), "total_statements": tot_e, "total_covered": tot_h,
       "total_percent": round(100 * tot_h / tot_e, 1), "files": rows}
(OUT / "coverage.json").write_text(json.dumps(res, indent=2))
md = ["# COVERAGE REPORT", "", "Statement coverage of `src/` by `tests/` (measured with `sys.monitoring`, `tools/line_coverage.py`;",
      "coverage.py was not available). Coverage is one indicator only; it does not show that assertions are strong —",
      "see the mutation-testing results in VERIFICATION_REPORT.md.", "",
      f"**Total: {tot_h}/{tot_e} statements = {res['total_percent']}%** (pytest exit code {rc})", "",
      "| file | statements | covered | % | missing lines |", "|---|---|---|---|---|"]
for r in rows:
    miss = ", ".join(map(str, r["missing"][:25])) + (" …" if len(r["missing"]) > 25 else "")
    md.append(f"| {r['file']} | {r['statements']} | {r['covered']} | {r['percent']} | {miss} |")
(OUT / "COVERAGE_REPORT.md").write_text("\n".join(md) + "\n")
print(res["total_percent"], [ (r["file"], r["percent"]) for r in rows])
