# Remaining blockers (Phase 17)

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

Items resolved in Phases 13–16 are listed in `PHASE13_EXTERNAL_AUDIT_RESPONSE.md` and `CHANGELOG.md`.
