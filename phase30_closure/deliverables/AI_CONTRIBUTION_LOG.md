# AI_CONTRIBUTION_LOG — Phase 30 (baseline + closure)

| Who | Contribution |
|---|---|
| **Mykyta Uzkykh (author)** | Defined the phases and constraints, relayed materials between the AI systems, collected the recovered ChatGPT inputs. **No mathematical, code or text contribution of the author to Phase 30 is recorded here, and none is claimed on his behalf.** He has not yet stated his own understanding of the proofs; that is required before any submission. |
| **ChatGPT (OpenAI)** | Phase 30.3–30.12 archives (EasyCrypt sketches, finite tests, consolidation, issues C01–C10/F01–F10); Riepel literature addendum; boundary draft (Proposition A, Theorem B, `verify_boundary.py`: 48 configurations, 27,126 key cases); reconciliation audit (notation dictionary, corrections A1 and A2, the H(z) form, the weaker-support proposal, `check_T5_leading.py`, `check_exact_certificates.py`, literature matrix). |
| **Claude (Anthropic, Claude Opus 5.5)** | Baseline Phase 30 (T1–T5, proofs, independent implementation, 1,296,865-assertion verifier, mutation tests); closure: independent re-derivation and acceptance of A1/A2, revised proofs (incl. Prop. 2 bit-wise thresholds, Prop. 3 H(z), full proof of P5′), closure verifier R1–R10, Arb/MPFR recertification of the 180 configurations with a negative control, zero-mass recomputation, logged reproduction of all scripts (own and ChatGPT's), literature reading, all closure documents. Part of the closure work (scripts and first runs, 2026-12-07 21:11–21:21) was done in an earlier turn of this session; it was re-run in full on 2026-12-08. |
| **Human experts** | None. No review, endorsement or approval exists. Literature recommendations relayed earlier (Albrecht, Schwabe, Riepel) are not review. |

"Independent" means a different program or a different AI system, never human-independent. Both AI systems may share blind spots.
