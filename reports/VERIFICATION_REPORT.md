# VERIFICATION REPORT — Phase 7

Status 2026-11-30. All checks run by the AI assistant in the cloud sandbox. **No independent human verification
has taken place yet**; this is the most important open item (see `reports/FINAL_SCIENTIFIC_AUDIT.md`).

## Summary
| Check | Result |
|---|---|
| Test suite | 76 tests, 76 passed (`reports/TEST_RESULTS.json`) |
| Statement coverage of `src/` | 96.5 % (`reports/COVERAGE_REPORT.md`) |
| Mutation testing, round 1 | 16 / 20 non-equivalent mutants killed (score 0.80) — 4 real test gaps found |
| Mutation testing, final | 20 / 20 killed (score 1.00) after adding `tests/test_mutation_gaps.py`; 1 equivalent control mutant survives as expected |
| Formal verification (Lean 4) | **Not performed** — Lean is not installed in the build environment |

## The ten required checks
| # | What | How | Where |
|---|---|---|---|
| 1 | Modular arithmetic | property test (200 seeded random cases) + deterministic boundary test for all q < 400 | `test_modular.py`, `test_mutation_gaps.py` |
| 2 | Distribution generation | exact moments in rational arithmetic; sampling vs pmf (2·10⁵ samples); symmetry; variance solver to 10⁻¹⁰ | `test_distributions.py` |
| 3 | Correctness without noise | 500 encryptions with χ ≡ 0 decrypt correctly; pure-Python reference scheme as well | `test_lwe.py` |
| 4 | Decryption boundaries | **exhaustive**: decoder vs independent reference for all residues, 4 ≤ q < 400; region lemma 4 ≤ q < 1500; threshold theorem 4 ≤ q < 1500 (and 4 ≤ q ≤ 2000 in the Phase 3 script); vectorised vs scalar decoder for 4 ≤ q < 600 | `test_lwe.py`, `test_mutation_gaps.py` |
| 5 | Exact probabilities | **differential**: DP/convolution vs brute-force enumeration over all (e, r, μ) in exact rationals (6 parameter sets); E_e[DFR(e)] = DFR_avg exactly; float vs exact within the proved bound | `test_exact.py` |
| 6 | Statistical estimators | Wilson/CP vs known values; empirical coverage simulation (2000 reps); Holm; IS unbiasedness vs exact | `test_statistics.py`, `test_bounds_mc_is.py` |
| 7 | NTT / inverse NTT | round trip; cyclic and negacyclic vs schoolbook **and** vs an independent reference (full product + explicit reduction); exhaustive over all 625 pairs in Z₅[X]/(X²+1); incomplete NTT (q = 3329) vs reference | `test_ntt.py` |
| 8 | Polynomial products agree | as 7, plus E8 records `correct = 1` for every benchmarked product | `data/raw/E8_ntt_benchmark.csv` |
| 9 | Reproducibility | identical results for identical seeds; independent seed streams in E10 all consistent | `test_bounds_mc_is.py`, E10 |
| 10 | Formula ↔ code | Theorem/lemma numbers are cited in docstrings; each theorem has a machine check listed in `theory/THEOREMS_AND_PROOFS.md`; Hoeffding and continuity-corrected normal formulas checked literally (added after mutation round 1) | `src/*.py`, `test_mutation_gaps.py` |

## Independent implementations (differential testing)
See `INDEPENDENT_REFERENCE_REPORT.md`. Caveat: the "independent" references were written by the same AI system in
the same session; they share no code with `src/`, but not necessarily no misconceptions. Agreement with the
literature-defined formulas (Regev's scheme) and with brute-force enumeration is the strongest evidence available here.

## What mutation testing taught us (round 1 survivors)
1. The vectorised decoder used by all Monte Carlo runs was not tested against the scalar decoder → now exhaustive.
   The code itself was correct (the new test passes on the unchanged code), so no experiment is affected.
2. A wrong Hoeffding constant still produced "valid-looking" bounds in the tested cases → literal formula test added.
3. The sign of the continuity correction was untested → literal formula test added.
4. The boundary case r = ⌊q/2⌋ of the centred representative was never hit by random tests → deterministic test added.
