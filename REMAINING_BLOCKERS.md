# Remaining blockers (updated Phase 23, 2 December 2026; Phase-17 list kept below the new rows)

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
