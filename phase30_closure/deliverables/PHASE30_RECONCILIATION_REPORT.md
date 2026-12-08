# PHASE30_RECONCILIATION_REPORT — Phase 30.17–30.20 closure

Date 2026-12-08. Author of this report: Claude (AI). Not peer review. Nothing published, submitted, sent or pushed.

## 1. Inputs and integrity
| Item | Value |
|---|---|
| Reconciliation archive (upload) | `PQC_PHASE30_RECONCILIATION_AUDIT.zip`, SHA-256 `96237d07913c16e4152ca69d2e70fe108bab6e5f378dec29168ace00245f7c6c` |
| Its `SHA256SUMS.txt` | 33/33 files OK |
| Inner archives (7) | all manifests OK (INITIAL 3, 3_5 6, 6_8 6, 9_10 5, BOUNDARY_NOVELTY_DRAFT 5, FINAL_REVIEW, RIEPEL 4 files) |
| Baseline | branch `research/phase30`, commit `57b6070d1a49649df53197122de53ec0b2e3fada` (= the commit listed in the audit); baseline archive `PQC_PHASE30_COMPLETE.zip` SHA-256 `7a271fad5df5409267968ed65f71df7543d0e92a43a1ae66f3f781a92dbca18f` (the user's copy `PQC_PHASE30_COMPLETE_1.zip` was not uploaded; the original file and the commit were used) |
| Working copy | separate local clone, branch `research/phase30-closure`; the original repository, Phase 29.3 (`488d118`) and `research/phase30` are unchanged |

**Process note.** An earlier turn of this session (2026-12-07 21:11–21:21) had already written the closure scripts
and a first run (logs kept unchanged in `phase30_closure/PRIOR_SESSION_LOGS_2026-12-07/`). On 2026-12-08 everything was
re-run from one command in the separate clone (REPRODUCTION_LOGS).

## 2. Reconciliation of ChatGPT Proposition A / Theorem B with Claude T1–T5
See CORRECTED_THEOREMS.md §0 (notation dictionary) and §2. ChatGPT's results are the special case ρ = ½, q = 4L−2 (α₊ = α₋ = 1)
of T1–T4 with the dictionary p_G = p/2, its "ρ" = ζ = 1−θ, d = Δ, Y_m = 2^Δ W_m. All constants agree; family R1 rechecks the
ChatGPT formulas with Claude's independent decoder (1,433 checks, 0 failed). The ChatGPT hypothesis m ≥ 2d+1 equals branch
disjointness.

## 3. Mathematical audit items (30.17.2) — independent verdicts
| Item | ChatGPT audit claim | Claude's verdict | Evidence |
|---|---|---|---|
| A1 | TV rate Θ(1/m) only for Δ ≥ 1; Δ = 0 exact | **Accepted.** For Δ = 0 every key in D has P = m (or N = m), so D = G and W_m = A exactly | proof (Thm 2); R2: 144 checks, TV = 0 exactly |
| A2 | T5 equality condition wrong; counterexample B = 2, Δ = 2, π = (0) | **Accepted.** Baseline proof said "equality iff δ = t"; correct condition u ≤ d mod B. Conclusions unchanged because every maximiser has d ≡ 0 (mod B), forcing u = 0 | revised proof; R3: 549 checks incl. the counterexample |
| T1 disjointness | sum of tails needs mB < L + L₋ | **Accepted** (the baseline statement already had the hypothesis; the general formula now uses inclusion–exclusion) | R4: 433 checks; overlap example q = 8, m = 4 |
| H(z) law | general exact ternary per-key law | **Accepted, re-derived** (Prop. 3) | R5: 74,560 exact checks |
| conditioning | message-averaged vs fixed-bit vs max-bit vs public-key | **Added** Prop. 2 and conditioning paragraph; public-key-only not studied | R6: 49,309 checks |
| q ≡ 1 (mod 4) negative branch | exponent ≤ (s−1)Δ − s | **Confirmed** | R8: 48 checks |
| fractional orders, Δ < B | convergence | **Confirmed numerically** | R9/R10: 188 checks |
| weaker support χ(B), χ(B−1) > 0 | candidate | **Proved by inspection, kept separate (P5′)** | R7: 57 checks, **2 failed** (non-monotone transient; criterion unchanged); follow-up to m ≈ 1,700: error ∝ 1/m |

Standard facts vs model-specific results: see the final Remark in RIGOROUS_PROOFS_REVISED and the novelty matrix.

## 4. Reproduction (30.17.3) — actual exit codes (REPRODUCTION_LOGS)
| Step | Command (short) | Exit | Result |
|---|---|---|---|
| 01 | Claude baseline verifier (phase30, identical to 57b6070) | 0 | 1,296,865 checks, 0 failed |
| 02 | pytest tests/test_phase30.py | 0 | 151 passed |
| 03 | ChatGPT `verify_boundary.py` (copy, byte-identical, SHA-256 d14975…7c39) | 0 | 48 configurations, 27,126 key cases, 42 asymptotic rows, 0 failed |
| 04 | ChatGPT `check_T5_leading.py` | 0 | 648 configurations, 11,409 patterns, 3,708 comparisons, 0 failed |
| 05 | ChatGPT `check_exact_certificates.py` | 0 | 100/100 exact certificates inside the archived endpoints |
| 06 | Claude `verify_closure.py` (R1–R10) | **1** | 126,721 checks, **2 failed** (R7, see §3) |
| 07 | R7 follow-up | 0 | error 20.3 → 1.47 and 1.19 → 0.084 as m grows to ≈ 1,700 |
| 08 | Claude `certify_independent.py` (Arb/MPFR, 180 configurations) | 0 | exact 100/100 inside; interval 80/80 independent enclosure inside the archived interval |
| 09 | negative control (perturbed widths) | 0 | 0/66 and 0/66 still inside (the comparison discriminates) |
| 10 | zero mass P0, original 2-D route | cancelled | too slow (B ≥ 2, m = 256); recorded, not hidden |
| 10b-1 | zero mass, fast route, attempt 1 | cancelled | per-class convolution too slow for B = 1, m = 256 > h |
| 10b-2 | zero mass, attempt 2 | **1** | 38/41 inside: the script used weights ¼, ½, ¼ for sparse{−2,0,2}; Phase 29.1 uses ⅓ each (`phase29_1/perkey_certify.py` l. 120). Input error, not a theorem error |
| 10c | zero mass, attempt 3 (law corrected) | 0 | 41/41 exact P0 values inside the Phase 29.1 certified intervals; 15 rows (B ≥ 2, mB > h) outside the T1 hypothesis not recomputed |
| 11 | Claude mutation testing | 0 | 16/16 mutants killed |
| 20–24 | ChatGPT suites INITIAL, 30.3–5, 30.6–8, 30.9–10, Riepel (fresh copies) | 0 (all) | results.json byte-identical to the archived one for 4 suites; 30.9–10 differs only in the recorded mpmath version (1.4.1 vs 1.3.0) |

Versions: Python 3.13.18, gmpy2 2.3.2 (MPFR 4.2.2), python-flint 0.9.0, mpmath 1.4.1, pytest 9.1.1. No criterion was changed in
this closure. Negative results kept: R7 run failures, cancelled steps 10 and 10b-1, the sparse-law input error of 10b-2, the missing boundary CSV copy in step 03 (the copy command
in the runner pointed to a vanished temporary directory; the script's JSON summary is in the log), Stehlé full text inaccessible,
D'Anvers PKC 2019 repository server error, toolchain install refused.

## 5. Certificates (30.18.4)
CERTIFICATE_COMPARISON.csv: 180 rows = the Phase 29.2 recertification configurations only (100 exact, 80 interval); the 595 obsolete
records are excluded and were not read; the 180-row exploratory grids of other phases are not involved. Exact rows: raw exact
numerators/denominators (ChatGPT log) and bit lengths (Claude CSV) retained; archived endpoints unchanged. Interval rows: independent
Arb enclosures (relative width ≤ 9.8 × 10⁻³⁵) lie inside the archived outward intervals in 80/80 cases. Trust base: Arb/MPFR (not
formally verified) and the recovered width parameters (`interval_params.json`, recovered from the raw data by the original selection
rule; the negative control shows the comparison is sensitive to 10⁻⁹ relative changes).

## 6. Formal verification (30.18.5)
BLOCKED; see FORMAL_PROOF_STATUS.md (C01–C10, F01–F10 individually). Machine-checked theorems: 0.

## 7. Literature (30.19) and recommendation
See SCIENTIFIC_NOVELTY_MATRIX_UPDATED.md. **Go/no-go:** *No-go* for submission now. *Go* for sending the revised proofs
(RIGOROUS_PROOFS_REVISED.pdf) and CORRECTED_THEOREMS.md to a human probabilist/cryptographer for review, after the author has
worked through AUTHOR_LEARNING_GUIDE_UK.md himself. Decision stays with Mykyta and the human reviewer.
