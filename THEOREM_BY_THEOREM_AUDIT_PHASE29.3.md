# Theorem-by-theorem audit (Phase 29.3)

Supersedes nothing: `THEOREM_BY_THEOREM_AUDIT_PHASE29.2.md` stays valid; this file records the Phase-29.3 re-checks. Statements and
proofs are unchanged (`manuscript/derivations_phase29_3.tex` = `derivations_phase29_2.tex`). All checks were done by the AI that wrote
the proofs and the code. **No human check, no formal verification.**

## Evidence used in Phase 29.3
* `phase29_3/p24_rerun.log` — re-run of the Phase-24 adversarial search (21 checks, second reference implementation by brute force
  over all (e, r, μ)): output identical to Phases 24 and 29.2.
* `tests/test_phase29_1_independent.py` — 648 brute-force comparisons of the exact DFR (q = 4…30, m = 1…3, symmetric, asymmetric, sparse,
  degenerate laws) and 405 interval/float certificate containment checks; `tests/test_phase29_1_threshold_remark.py` — 241 tests of
  Theorem 4 and its remark over all classes q mod 4; all pass in the 2058-test run (`phase29_3/full_suite.log`).
* `phase29_3/saddle_regrid.csv` — CC1/CC2/hybrid/SPMF on the 180 grid rows recomputed: identical to Phase 29.1 (max difference 0).
* `phase29_3/recert/` — 180 DFR certificates recomputed: identical; `phase29_3/perkey_rerun.csv` — 56 per-key P0 bounds: identical;
  `phase29_3/extremes_rerun.json` — rigorous log10 brackets of 10⁻³⁵⁸ and 10⁻⁶⁹⁰: identical.

## Re-checked statements (as requested)
| Item | Sufficient vs necessary; attainability vs positive probability | Code correspondence | Phase-29.3 status |
|---|---|---|---|
| Theorem 4(a) | mB ≤ M* is **sufficient** for DFR = 0 for any law; not necessary (sparse supports, {−4,0,4}) | `perfect_correctness_bound` | holds; unchanged |
| Theorem 4(b) | under **full** interval support, mB ≥ M* + 1 ⇒ S = M* + 1 is attained **with positive probability** (product of positive pmf values and 2^{−m}), hence DFR ≥ ½P(S = M*+1) > 0 | — | holds |
| Remark after Thm 4 | +(M*+1) attainable with positive probability ⇒ DFR > 0 for every q; −(M*+1) only for q mod 4 ∈ {0, 2, 3} | docstring of `perfectly_correct` (fixed 29.1) | holds |
| `perfectly_correct` | decides DFR = 0 exactly **provided the input lists the positive-probability support**; a zero-probability value would be treated as attainable (conservative). Docstring clarified in 29.3 (no code change); all internal callers pass positive-probability supports | `lwe.perfectly_correct` | holds |
| Lemma 7 | DFR(e) depends only on (T, multiset of \|eᵢ\|): a sufficient statistic, not minimal | `perkey_law`, `perkey_certify` | holds |
| Proposition 9 | moment identity exact; the zero condition is **sufficient**, not necessary | `moments_modq` (float, not certified) | holds |
| Exact rational DFR | 100 configurations, 150 grid rows, 2 extreme values | `dfr_exact` + independent `refimpl` | holds (identical) |
| Interval certificates | 80 configurations + 24 grid rows; A1 + written proofs | `interval_dfr`, rigorous brackets | holds (identical) |
| Per-key P0 bounds | 28 exact, 28 under A2–A3 | `phase29_1/perkey_certify.py` | holds (identical) |
| CC1, CC2 | approximations; errors measured, not bounded | `saddlepoint` | 173/174 and 174/174 within 10 % (identical) |
| A5 removal proof | §3 (√) corrected for large arguments; §6 (atanh) re-indexed; other sections unchanged | `rigorous_interval` | holds after correction; see reports |
| Six exploratory DG rows | not certified for the comparison (truncation effect unbounded) | — | unchanged status: exploratory |

## Manuscript consistency
The Phase-29.3 manuscript changes only the draft notice, the audit sentence, the test count (2058) and the mutation sentence. Theorem
numbering, hypotheses H0–H6, negative results, limitations and the exploratory status of the six DG rows are unchanged.

## New defects found in Phase 29.3
Software: `sqrt_interval` (AUD29.2-01, unreachable in the study). Documentation: atanh remainder index (AUD29.2-02); the docstring of
`perfectly_correct` referred to "Theorem 3.5" (Phase-13 numbering) and did not state that the support must have positive probability
— clarified. No mathematical statement of the manuscript was found false.
