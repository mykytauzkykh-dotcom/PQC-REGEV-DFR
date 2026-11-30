# FINAL SCIENTIFIC AUDIT — Phase 11

Auditor: the same AI system that produced the work (Claude), acting as a critical reviewer on 2026-11-30.
**This is not an independent audit.** An independent human review (ideally by someone with lattice-cryptography and
statistics background) is required before any submission.

## Verdict: NOT READY FOR PUBLICATION — 2 critical issues unresolved

| ID | Severity | Area | Finding | Required action |
|---|---|---|---|---|
| C1 | **Critical** | Verification | No proof, line of code, number or sentence has yet been checked by the author or any human. The project rules (Phase 12) require the author to understand and verify the work | Author works through `education/AUTHOR_GUIDE_*.md`, re-derives Lemma 3.3 and Theorems 3.4–3.6, re-runs `make test` and `make experiments-key` on his own machine |
| C2 | **Critical** | Novelty | Closest prior work (CK2026, FWZ2022, Zhou2026, Xiao2026, Cam2026, WWJ2024, BKLSS2025) was read at abstract level only. The claimed gap (exact toy benchmark for Regev's scheme) may already be covered in their full texts or elsewhere | Read the full texts; adjust "Research gap" and contribution wording; keep the "methodological/replication" classification |
| M1 | Major | Pre-registration | Wording defects: H1's refutation criterion is satisfied by a trivial sign change; H4's refutation sentence contradicts the hypothesis; H5's "moderate tail" was undefined | Already reported transparently (HYPOTHESIS_RESULTS.md, Amendment H-A1). A reviewer may still see them as weaknesses — discuss them in the paper's Limitations (done) |
| M2 | Major | Method choice | Saddlepoint used only with the first continuity correction (a − ½). Other lattice corrections exist; H3's refutation may depend on the variant | Add a comparison with an alternative continuity correction, or state the dependence explicitly (stated in Limitations; comparison not done) |
| M3 | Major | Per-key analysis | 1000 keys per η cannot capture the rare weak keys that dominate DFR_avg for η ≤ 3; CV values there are unreliable | Use exact per-key distribution via importance sampling over keys, or report only η ≥ 4 for H4 |
| M4 | Major | Bibliography | Two entries have incomplete author lists ("and others": SLZ2024, CK2026); several DOIs unconfirmed; Kyber script repository not opened | Complete before submission (see literature/SOURCE_VERIFICATION.md) |
| M5 | Major | Scope of conclusions | Discussion relates findings to Kyber literature; numbers concern only Regev's subset-sum scheme | Keep the explicit non-transferability statements (present in abstract, discussion, limitations) |
| m1 | Minor | Statistics | Holm correction applied over pilot and main MC runs together (89 tests); pilot runs are not independent replications of the same question | Acceptable but should be stated (stated in STATISTICAL_ANALYSIS.md) |
| m2 | Minor | Numerics | E3b uses an FFT path with a heuristic error estimate | Cross-checked rigorously at q ≤ 1031 and q = 3079; could switch E3b to the direct path entirely (it took ~1 s in D1) |
| m3 | Minor | Benchmarks | E8 timings partly measured during E6; pure Python | Only ratios used; re-run E8 alone on the author's machine for the final paper |
| m4 | Minor | NTT | Incomplete NTT not checked against FIPS 203 test vectors | No conformance claim is made; keep it that way |
| m5 | Minor | Manuscript | Float placement leaves some figures far from their text; English not proofread by a human | Proofread; adjust float placement |
| m6 | Minor | Ethics/attribution | Acknowledgement of the external researcher is anonymous | Ask for permission before naming; do not change otherwise |
| i1 | Informational | ML-KEM statements | Only checked facts are stated (q = 3329, order of 17 is 256, no 512-th root, 128 quadratic factors); no conformance or security claims | None |
| i2 | Informational | Reproducibility | Bit-identical reproduction confirmed for E4, E7, E9; seeds and commits recorded | Re-run `make experiments-all` once on the author's machine |

## Checklist of the brief's audit items
| Item | Assessment |
|---|---|
| Scientific novelty | Low–medium, methodological; not established (C2) |
| Correctness of proofs | Elementary proofs; machine-checked exhaustively for 4 ≤ q < 1500–2000; human check outstanding (C1) |
| Code ↔ mathematics | Theorem numbers in docstrings; formula-level tests; mutation score 1.00 |
| Statistical correctness | Wilson/CP intervals on i.i.d. trials only; dependence handled by one key per trial; Holm; IS coverage tested |
| Sample sizes | Pre-fixed (≈ 400 expected failures); adequate for ≈ 10 % relative precision; per-key sampling inadequate for η ≤ 3 (M3) |
| Reproducibility | Good (seeds, write-once raw data, metadata, bit-identical re-runs) |
| Sources | 51 entries verified at stated levels; 2 incomplete (M4) |
| Systematic errors | Possible shared misconceptions between production code and references (same author); mitigated by brute-force enumeration against definitions |
| Conclusions vs data | Verdicts follow pre-registered wording; negative results reported |
| Limitations | Documented (reports/KNOWN_LIMITATIONS.md, paper §11) |
| Scientific English | Not human-proofread (m5) |
| ML-KEM claims | Correctly limited (i1) |
