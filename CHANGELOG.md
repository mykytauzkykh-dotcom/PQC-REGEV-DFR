# CHANGELOG

## 0.5.0 — 2026-12-07 (branch `research/phase30`; not published, not pushed)
- Phase 30 (boundary-layer asymptotics of the per-key DFR). All files under `phase30/`; nothing from Phase 29.3 changed.
- ChatGPT Phase 30 package, approved plan 30.3–30.12 and Riepel addendum were NOT available: audit of ChatGPT's statements and
  reproduction of its 48 configurations / 27,126 checks are BLOCKED (see `phase30/deliverables/REMAINING_BLOCKERS.md`).
- Claude's own results T1–T5 with written proofs (`phase30/proofs_body.tex`); independent exact implementation `phase30/bl_exact.py`.
- Verification `phase30/verify_phase30.py`: 1.3 million exact/numerical assertions, 0 failures; criteria revisions recorded in the JSON.
- Mutation testing (`phase30/mutation_phase30.py`), counterexamples (`phase30/counterexamples_phase30.py`), unit tests `tests/test_phase30.py`.
- No proof assistant available; uncompiled Lean sketch `phase30/formal/Phase30.lean`.

## 0.4.3 — 2026-12-02 / 2026-12-07 (branch `research/phase29.3`; not published, not pushed)
- AUD29.2-01 (CONFIRMED, software defect): `sqrt_interval` raised `ValueError: negative shift count` for arguments ≥ 2^(2p+10); fixed with
  a per-endpoint even signed scale; proof in `A5_RIGOROUS_PROOF.md` §3; unreachable in the study (only √π and √2 are used).
- AUD29.2-02 (CONFIRMED for the text, REFUTED for the code): atanh remainder index corrected in the proof and docstring; code unchanged.
- Squaring factored into `_square_pos` with a direct outward-rounding test; the masked mutant is killed; 21 mutants, 19 killed, 2 proved equivalent.
- 124 regression tests (`tests/test_phase29_3_corrections.py`); 2058 tests pass.
- Independent check with MPFR 4.2.2, Arb (python-flint 0.9.0) and mpmath 1.4.1 (`phase29_3/independent_libraries_check.py`): 0 discrepancies.
- Recertification: 180 configurations, 56 per-key, extremes, CC1/CC2 grid — all identical. `perfectly_correct` docstring: support must have positive probability.
- `HUMAN_REVIEW_PENDING.md`, `AUTHOR_LEARNING_GUIDE_PHASE29.3_UK.md`, manuscript `REVISED_MANUSCRIPT_PHASE29.3.*`.

## 0.4.2 — 2026-12-02 (branch `research/phase29.2-rigorous-certification`; not published)
- Audit point: Phase-18 `_erfc_bracket` violates inclusion at y = 500.(1234567890×17), prec = 120 — CONFIRMED (also y = 100.… at prec 80).
- New `src/rigorous_interval.py` (dyadic interval arithmetic, A1 only): exp, π, √, erfc (series + repeated-integral continued
  fraction), ln/log10; `dgauss_bracket`, `rgauss_bracket`, `_erfc_bracket`, `_pi_bracket` replaced (old kept as `*_phase18`).
  Proofs: `A5_RIGOROUS_PROOF.md`. A5 removed; A4 no longer used by DFR certificates.
- Recertification of all 180 configurations: identical float bounds (`RECERTIFICATION_COMPARISON.csv`); extreme values' log10 brackets
  proved; per-key rerun identical; 6 DG grid rows certified (exploratory).
- 86 new tests (adversarial, differential, exact-rational exp check, early-termination/zero-guard hooks); mutation 16/14.
- Theorem audit, novelty matrix, erfc report, manuscript `REVISED_MANUSCRIPT_PHASE29.2.*`.

## 0.4.1 — 2026-12-02 (branch `research/phase29.1-external-audit`; not published)
External AI audit of Phase 29 (P29-01…P29-06), each point reproduced before any change (`EXTERNAL_AUDIT_RESPONSE_PHASE29.1.md`).
- P29-01: docstring of `lwe.perfectly_correct` corrected (−(M*+1) suffices only for q ≢ 1 mod 4); 241 regression tests.
- P29-02: rigorous bounds on P(DFR(e) = 0) for all 56 per-key configurations (`PERKEY_CERTIFICATION_REPORT.md`); exact rationals
  for 28; the 42 median-zero and 28 K = 1000 statements confirmed; "exact law" wording removed for float-evaluated quantities.
- P29-03: `reproduce_all.py` rewritten (statuses, non-zero exit, exceptions, timeouts, dependency check, Phase-21 subset in
  `--quick`, outputs outside tracked files, integrity check); 12 tests (`REPRODUCIBILITY_EXIT_CODE_TESTS.md`).
- P29-04: library `CGF` fixed (positive atoms, log-sum-exp with log p); 12 tests; 180 grid rows re-evaluated (178 unchanged).
- P29-05: certification claims narrowed in abstract, verification section and README.
- P29-06: table q4 with explicit denominators (174/180), includes the two rows; old table kept.
- Numerical review: float-route lower bound now subtracts the truncation term (N1); decimal widening guarded.
- Independent checks (51 tests) and 12 mutants (12 killed). Manuscript `REVISED_MANUSCRIPT_PHASE29.1.*`.

## 0.4.0 — 2026-12-02 (branch `research/phases24-29`; not published)
**Phase 24** — adversarial audit of all statements; second reference implementation `REFERENCE_V2/ref2.py` (brute force from
definitions); 21 checks with pre-registered criteria; **one false remark found** (−(M*+1) attainable does not imply DFR > 0 when
q ≡ 1 mod 4), one inconsistent range (10⁴ vs 4000); hypotheses of Lemma 6 (mean 0) and Prop. 10 (symmetry) shown necessary;
general proof of Prop. 11 containment.
**Phase 25** — independent numerical audit: 10⁻³⁵⁸ and 10⁻⁶⁹⁰ reproduced exactly by an independent implementation; 50 Phase-21 rows
recomputed; assumption checks A2–A5 (empirical); CSV round trip; Arb/MPFR/mpmath/SymPy/Sage/Lean unavailable (recorded, not imitated).
**Phase 26** — literature access attempts (no new full texts; robots/DOI errors), verified references, novelty matrix: **novelty not
established**.
**Phase 27** — pre-registered statistical audit: median-zero per-key DFR exact (structural zeros), exact P(mean of K keys = 0),
Holm recomputed (unchanged), E3b wording softened, the two NaN saddlepoint rows evaluated (CC1/CC2 within 0.1 %).
**Phase 28** — Phase-29 manuscript (tex/pdf/docx) with only confirmed corrections; AI-use and authorship disclosure; publication
policy matrix; PDF/DOCX consistency report (532 math objects, no lost formulas; citation styles differ).
**Phase 29** — expert review package with questions by expertise; Ukrainian learning guide (3 levels), tasks 56–65, 40 oral-defence
questions, checklist section G (nothing ticked); 1518 tests pass; full reproduction run; checksums; git bundle.

## 0.3.0 — 2026-12-02 (branch `research/phases18-23`; not published)
**Phase 18** — baseline verified (archive SHA-256, git fsck, master unchanged, 806 tests); P18-01…05 reproduced and fixed: exact-rational
error bookkeeping, directed-rounding Gaussian brackets at the exact float σ, outward float conversions, Chernoff θ ≥ 0, input
validation; P18-06 (mapping to the original P13 audit) UNVERIFIED; new defects: non-round-trip CSV parsing, interval precision limit.
**Phase 19** — re-certification (200 exact, 118 float rows, E3b, extremes 10⁻³⁵⁸/10⁻⁶⁹⁰), certified Hoeffding/Chernoff for 93
exact-law configurations, proofs and assumptions; Arb/MPFR not available (documented, not claimed).
**Phase 20** — theorem-by-theorem audit with exhaustive counterexample search; reflection property (q even); literature access log
(DT2026 read; CK2026, WWJ2024, Zhou2026, Xiao2026, Cam2026 still abstract-only); novelty matrix; no formal verification.
**Phase 21** — frozen protocol (+ amendments A1–A4); exact per-key laws (56 configurations), moment recursion, K-key sampling error;
CC1/CC2 robust on 172 new evaluable configurations; normal approximation off by up to 708 orders.
**Phase 22** — Ukrainian learning guide, 55+ tasks with separate solutions, authorship record, reproduction script (Windows/Linux),
lock file, property/boundary tests; mutation testing found an ineffective widening step in the decimal brackets (fixed).
**Phase 23** — AI-assisted working-draft manuscript (tex/pdf/docx/bib), expert review package, final readiness assessment.
915 tests pass, 0 skipped; line coverage of src/ 95.4%. H0–H6 and all original data/verdicts unchanged.

## 0.2.0 — 2026-12-01 (branch `research/phases13-17`; not published)
**Phase 13 — external audit remediation** (`PHASE13_EXTERNAL_AUDIT_RESPONSE.md`)
- Verdicts for P13-01 … P13-14 with counterexamples and regression tests (`tests/test_phase13_regressions.py`, `tests/test_certified.py`).
- New `src/certified.py`: corrected float error recurrence (measured Gaussian pmf error) and integer interval arithmetic;
  `dfr_float` now uses the corrected bound (legacy formula kept as `dfr_float_legacy_bound`).
- New `src/saddlepoint.py`: log-domain normal / Lugannani–Rice hybrid / CC1 / CC2 / summed-SPMF approximations and
  Hoeffding / Chernoff bounds; lattice-span and degeneracy validation.
- `src/rare_event.py`: integrand ESS documented, Kish ESS and log-domain estimate added.
- `src/statistics.py`: stable zero-failure bound; `conf` validation; exact Wilson endpoints at k = 0 and k = n (found in Phase 15).
- `src/lwe.py`: `perfectly_correct(support, m, q)` exact decision procedure.
- E3b q = 3079 reanalysis (certified value; three new generators; sampler GOF). Two underflowed E5 configurations restored (131, not 129).
- Exact law of the per-key DFR (η = 1, 2); the "factor ≈ 1200" replaced by its sampling distribution.
**Phase 14** — literature review of eight priority sources with access status; novelty matrix.
**Phase 15** — independent reference implementation (standard library only) with differential tests; baseline
reproduction 13/13 bit-identical; post-fix reproduction; certification of all 118 float values; expanded mutation testing;
coverage 96.2 % with 804 passing tests (tests + independent reference).
**Phase 16** — revised manuscript (original kept), corrected theory texts, author guides v0.2 (UK/EN), dashboard
corrections card and in-browser log-domain importance-sampling module, AI-use disclosure, author contribution checklist.
**Phase 17** — publication-readiness report and remaining blockers. Nothing published or submitted.
Original raw data, hypotheses (H3 included) and verdicts are unchanged.

## 0.1.0 — 2026-11-30 (preprint draft; not published)
- Phases 0–2: feasibility, literature review (51 verified sources), novelty assessment, pre-registered hypotheses.
- Phase 3: theorems (decoding region, noise identity, exact perfect-correctness threshold, exact DFR formula, moments,
  truncation/rounding bounds, IS unbiasedness).
- Phase 4: research code (`src/`), independent references (`reference/`), CLI experiment runner.
- Phase 5–6: experiments E1–E10 + post-hoc diagnostic D1; statistical analysis; 11 figures; hypothesis verdicts
  (H0, H2a, H2b, H6 supported; H1, H4 partially; H3, H5 refuted).
- Phase 7: 76 tests, 96.5 % statement coverage, mutation score 0.80 → 1.00.
- Phase 8: bilingual (UK/EN) interactive laboratory.
- Phase 9: manuscript (LaTeX/PDF/DOCX/MD).
- Phase 10–12: reproducibility package, self-audit, author education package, AI contribution log.

## Pre-history
- 2026-11-29: checkpoint 1 (Phase 0 partial, Phase 1 sources).
- 2026-11-30 12:22: checkpoint 2 (Phases 0–2 drafts).
