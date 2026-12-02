# Phase 29 — final reproducibility and integrity check (2026-12-02)

| Check | Result |
|---|---|
| SHA-256 of the Phase-23 archive `MATHCRYPT_PQC_RESEARCH_PHASE23.zip` | 772ed62e51e0a5bc65e56e4c6142db5e4d4c63b104fc0c6b1d5398605ee264e6 — matches the recorded value |
| `git fsck --full` | no errors |
| `master` | f45a8c1, unchanged since Phase 18 baseline |
| Phase-23 branch `research/phases18-23` | dd23cf3, unchanged; Phase-23 files on the new branch are unchanged except the files listed in CHANGELOG 0.4.0 that were explicitly updated (learning guide, tasks, checklist, README, CHANGELOG, blockers, novelty), whose Phase-23 versions remain in dd23cf3 and in the Phase-23 archive |
| Environment | Python 3.13.18, numpy 2.5.3, scipy 1.18.1, pandas 3.0.5 — identical to `requirements-lock.txt`. A clean `pip install` could not be tested: package installation is disabled in this environment |
| `python reproduce_all.py` (full, Linux) | all steps exit 0: tests (1518 passed, 60 s), certified bounds (51 s), experiments E1–E10 (861 s), column comparison, recertification (331 s) |
| Column comparison with `data/raw` | E3a, E3b, E5 per-key, E7–E10 identical; E1, E2, E4, E5 differ only in `abs_err_bound` (the Phase-13/18 corrected error bound, as documented); E6 differs by ≤ 1.5·10⁻¹⁴ relative (last-digit float rounding) — same pattern as Phase 23 |
| Recertification | 180 configurations, identical certificate bounds and statuses to the committed `CERTIFIED_DFR_RESULTS.json`; the script's outputs (without the Phase-19 round-trip columns, which are produced by a separate script) are stored in `phase24_29/reproduction_outputs/`; the committed files were restored |
| Windows | not tested (no Windows machine); the script uses only `subprocess` with `sys.executable` and `pathlib` paths. Instructions: `py -3.13 -m venv .venv`, `.venv\Scripts\pip install -r requirements-lock.txt`, `.venv\Scripts\python reproduce_all.py --quick` |
| `--quick` | is a subset of the full run above (tests + certified bounds); not run separately |
Log: `phase24_29/reproduce_full_phase29.log`; summary: `REPRODUCTION_RUN_PHASE29.json`.
