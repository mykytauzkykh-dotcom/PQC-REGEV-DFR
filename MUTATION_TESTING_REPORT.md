# Mutation testing report (Phase 15)

Tool: `tools/mutation_test.py` (hand-written; `mutmut` is not installed and network installs are disabled). Each mutant is
one textual change in `src/`; the full suite (`tests/` + `INDEPENDENT_REFERENCE_IMPLEMENTATION/`) is run; a mutant is
killed if any test fails. Runs were made on copies of the repository so that the concurrent reproduction runs were not
affected.

| Round | Mutants | Non-equivalent | Killed | Score | Output |
|---|---|---|---|---|---|
| Phase 7 (historical) | 21 | 20 | 20 | 1.00 | `reports/mutation_results.json` |
| Phase 15, round 1 (37 mutants: the 21 updated to the new code + 16 new for Phase-13 code) | 37 | 36 | 33 | 0.917 | `reports/mutation_results_phase15.json`, `phase13_17/mutation_round1.log` |
| Phase 15, round 2 (re-run of the 3 survivors after adding tests) | 3 | 3 | 3 | 1.00 | `reports/mutation_results_phase15_rerun.json` |

The control mutant (`+ 0`) is equivalent and survives by design.

## Survivors of round 1 and what they revealed
1. **zero-failure: unstable legacy form restored.** The new regression test used `pytest.approx(x, rel=1e-9)`, whose default
   absolute tolerance 10⁻¹² silently accepted 0.0 for an expected 3·10⁻¹⁸. Fixed with `abs=0.0`; the same weakness was
   removed from the differential test, which now also checks n = 10¹⁷ and 10¹⁸.
2. **gamma_n too small** (γₙ = nu instead of nu/(1−nu)). No test pinned the exact formula. Added `test_gamma_exact_formula`.
3. **error recurrence: no doubling** — the very defect of P13-07 was not detected by the original growth test, because the
   growth of n with m also makes an additive recurrence grow. Added `test_squaring_doubles_relative_error_exactly`
   (length-1 arrays isolate the propagation of the input error).

## New mutants and the defect each one encodes
Certified arithmetic (bracket rounding direction, truncation term, per-term law), saddlepoint variants (CC1/CC2 u-terms,
CC1 solve point, span check, interval upper end, halved log bound), `perfectly_correct` (μ = 1 ignored), Kish ESS computed
from the integrand (the P13-10 defect), weakened `conf` validation. All killed.

## Limits
Hand-picked mutants, not an exhaustive operator set; a high score shows that these specific defects would be caught,
not that the code is correct.
