# Remaining blockers (updated Phase 29.3, 7 December 2026; earlier rows kept)

| ID | Blocker | Severity | Who can resolve it | How |
|---|---|---|---|---|
| B1 | No independent human verification of proofs, code or results; all checks were made by the AI that produced the work | Critical | Author + a qualified reviewer | `AUTHOR_CONTRIBUTION_CHECKLIST.md` sections A, B; external expert review |
| B2 | Full texts not read: CK2026, WWJ2024, Zhou2026, Xiao2026, Cam2026; Daniels 1987 and Butler 2007 chapters | Major | Author | Obtain via library / open-access pages; update related work and novelty matrix |
| B3 | Text, code, data and figures were produced by an AI; some publishers do not accept AI-generated papers or AI-created data/figures (De Gruyter Brill), and IACR ePrint editors reject AI-produced submissions | Major | Author | Rewrite in own words after verification; full disclosure; choose venue accordingly |
| B4 | Novelty is modest: no result is currently defensible as an original contribution (see novelty matrix) | Major | Author + reviewer | Present as a verified educational/replication study, or extend after expert advice |
| B5 | Licence and acknowledgement decisions (naming the researcher requires his permission) | Minor | Author | Decide; obtain permission or keep anonymous |
| B6 | Certified numerics rest on stated assumptions (IEEE-754, direct convolution, 60-digit decimal margin); no formal verification | Minor | Reviewer | Independent review of `src/certified.py`; optional formalisation |
| B7 | E3b q = 3079 rejection is explained as a type-I error; this cannot be proven | Minor (documented) | — | Keep reported as is |
| B8 | The incomplete NTT for q = 3329 is not checked against FIPS 203 test vectors | Minor (educational part) | Author | Use official vectors, or keep the claim out |
| B9 | Pre-registration was local only (no public timestamp) | Minor (documented) | — | State openly (done) |


## New or changed in Phases 18–23
| ID | Blocker | Severity | Status |
|---|---|---|---|
| B10 | Original Phase-13 audit text unavailable; mapping P13-01…14 to it is UNVERIFIED | Minor | author must compare with the original |
| B11 | Arb / MPFR / Lean unavailable in the workspace: no third-party rigorous cross-check, no formalisation | Major | author or reviewer with those tools |
| B12 | Three certification defects found late (Phase-13 repr σ; float recurrence; ineffective widening fixed in Phase 22) — the certification code needs independent review | Major | reviewer |
| B13 | Phase-21 Gaussian part incomplete (m = 512 dropped; moments partially computed) | Minor | documented (amendments A2, A3) |
| B14 | 2 Gaussian configurations cannot be evaluated by the saddlepoint implementation (NaN in K′) | Minor | documented |
| B15 | Current manuscript conflicts with De Gruyter Brill AI policy (AI-generated data/figures/text) | Major for that venue | choose venue accordingly / redo work |
| B16 | arXiv requires an endorsement for first submissions and bans unchecked LLM output | Major for arXiv | author's own verification first |

Items resolved in Phases 13–16 are listed in `PHASE13_EXTERNAL_AUDIT_RESPONSE.md` and `CHANGELOG.md`.


## Status after Phases 24–29
| ID | Change |
|---|---|
| B1 | **unchanged, critical**: still no human verification. Phase 24 found one false remark by AI self-audit — evidence that AI checks are fallible. |
| B2 | unchanged: Phase-26 attempts blocked (robots / DOI errors); no full texts read in Phase 26. |
| B4 | sharpened: Phase 26 classifies novelty as **not established**; best framing is a replication/benchmark study. |
| B6/B11/B12 | unchanged: Arb, MPFR, mpmath, SymPy, Lean unavailable; exact-rational extremes independently reproduced (Phase 25). |
| B7 | reworded: type-I error is a possible explanation; sampler defect not excluded. |
| B14 | **resolved**: both rows evaluated (Phase 27, `PHASE27_SADDLEPOINT_FIX.csv`). |
| B17 (new) | DOCX citation style differs from PDF (author–year vs numeric); DOCX not opened in Word. Minor. |
| B18 (new) | Table q4 of the manuscript does not include the two newly evaluated rows. Minor. |
| B19 (new) | Author has not ticked any item of `AUTHOR_CONTRIBUTION_CHECKLIST.md` (A–G); author cannot yet be described as having verified or understood the work. Critical for any submission. |


## Status after Phase 29.1 (external AI audit)
| ID | Change |
|---|---|
| B1, B19 | **unchanged, critical** — the Phase-29.1 audit was another AI system, not a human review; author has ticked no checklist item. |
| B6/B11/B12 | unchanged; one more certification defect (N1, float-route lower bound) found and fixed — further evidence that the certification code needs independent human review. |
| B17 | unchanged (DOCX citation style). |
| B18 | **resolved** (table q4 includes all 174 rows with explicit denominators). |
| B20 (new) | The external audit's own figures (1518 tests in 83.61 s, 324/192/300 checks, mpmath at 180 digits) could not be reproduced as such: no mpmath here and the audit's scripts were not provided. Equivalent checks were rerun. Minor. |
| B21 (new) | Per-key quantiles other than 0, variance and CV are float64 estimates without certified error bounds. Minor. |
| B22 (new) | Windows reproduction and a clean dependency installation are still untested. Minor. |


## Status after Phase 29.2
| ID | Change |
|---|---|
| B1, B19 | **unchanged, critical**: no human has checked any proof (now including `A5_RIGOROUS_PROOF.md`) or any code; the author has ticked no checklist item. |
| B6/B11/B12 | **partly resolved**: A5 removed; Gaussian certificates rely on A1 and written proofs only. Still no Arb/MPFR/python-flint cross-check and no formal verification; the new interval code needs independent human review (one real defect class — rounding direction in squaring — is guarded only by the proof, see mutation report). |
| B2 | partly: Zhou 2026 full text processed by an automated summariser (not read by a human); CK2026, Xiao2026, Cam2026 PDFs still refused; Daniels 1987, Butler 2007 still unread; Fung & Robinson 2006 identified (abstract). |
| B23 (new) | The 6 DG rows certified in Phase 29.2 are exploratory: approximations used a window with outside mass ≈ 1e-300, the reference is for the untruncated law; the effect of the difference is not bounded. Minor. |
| B24 (new) | Two surviving mutants in `rigorous_interval.py` (one equivalent, one masked) — tests cannot replace the proof there. Minor. |


## Status after Phase 29.3
| ID | Change |
|---|---|
| B1, B19 | **unchanged, critical**: no human has checked any proof or code; the author has ticked no checklist item. The author reports that requests for expert review were sent; no answer is recorded (`HUMAN_REVIEW_PENDING.md`). |
| B6/B11/B12 | **partly improved**: the interval routines were compared with MPFR 4.2.2 and Arb (python-flint 0.9.0) — 415 routine cases + 238 bracket values, 0 discrepancies. Still evidence, not proof; still no formal verification. |
| B22 | partly: quick reproduction passed in a second Python environment (Claude Science); a truly clean install from the lock file could not be tested (no network for pip in the repository's environment). Windows untested. |
| B24 | **resolved**: the masked squaring mutant is now killed by a direct property test; the two survivors are proved equivalent. |
| B25 (new, resolved) | `sqrt_interval` raised for arguments ≥ 2^(2p+10) (AUD29.2-01); fixed, unreachable in the study. |
| B26 (new, resolved) | atanh remainder index in the proof text (AUD29.2-02); code was correct. |
