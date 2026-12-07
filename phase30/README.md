# Phase 30 — boundary-layer asymptotics (branch research/phase30)

* `bl_exact.py` — independent exact implementation (decoder from the definition, rational arithmetic).
* `bl_theorems.py` — closed forms claimed in the theorems (tested against `bl_exact.py`).
* `proofs_body.tex` — statements and written proofs (shared by RIGOROUS_PROOFS.tex and the manuscript).
* `verify_phase30.py [--quick]` → `INDEPENDENT_VERIFICATION_RESULTS[_quick].json`.
* `mutation_phase30.py` → `MUTATION_RESULTS_PHASE30.json` (`MUTATION_RESULTS_PHASE30_run1.json` = first run, 3 survivors).
* `counterexamples_phase30.py` → `COUNTEREXAMPLES_PHASE30.json`.
* `formal/Phase30.lean` — uncompiled Lean 4 sketch.
* `deliverables/` — the Phase 30 deliverables (kept here so that same-named files of earlier phases at the repository root stay unchanged).

Reproduce: `python3 phase30/verify_phase30.py` (≈ 2 min), `python3 phase30/mutation_phase30.py` (≈ 3 min), `python3 -m pytest tests/test_phase30.py`.
