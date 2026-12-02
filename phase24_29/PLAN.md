# Plan for Phases 24–29 (written before starting, 2026-12-02)
Start point: Phase 23 = branch research/phases18-23 @ dd23cf3; archive MATHCRYPT_PQC_RESEARCH_PHASE23.zip
SHA-256 772ed62e51e0a5bc65e56e4c6142db5e4d4c63b104fc0c6b1d5398605ee264e6 (verified). Phase-23 files are not edited; new
versions get new names.
1. P24: statement-by-statement audit of the Phase-23 manuscript (Def 1 … Prop 11 + numerical proofs); a second reference
   implementation written from the definitions only (`REFERENCE_V2/`), exhaustive and randomized counterexample search with criteria
   fixed in advance (this file, §A). Commit + checkpoint.
2. P25: numerical audit (libraries available?, round-trip CSV, sigma representation, truncated vs unbounded law, extreme values,
   Phase-21 rows); formal verification only if Lean exists. Commit.
3. P26: literature re-attempt (publisher, arXiv, ePrint, Crossref metadata), verified bibliography, novelty comparison. Commit.
4. P27: statistics audit (Wilson/CP/Holm recomputed independently, E3b wording, IS checks), per-key 56-config re-check,
   attempt to fix the 2 failing Gaussian saddlepoint evaluations without changing the grid. Commit.
5. P28: Phase-29 manuscript built only from confirmed results; DOCX formula check; AI disclosure; policy matrix. Commit.
6. P29: expert package, author materials (3 levels, ≥30 defence questions, tasks without answers), reproducibility checks, bundle.
## §A Pre-registered test criteria for P24 (fixed before running)
* A statement is "verified (computationally)" only if 0 counterexamples occur in its search range; any counterexample is reported.
* Search ranges: q = 4…2000 for decoder statements (both tie rules); exact DFR statements: q = 4…60, m ≤ 6, laws: CBD(1,2),
  uniform(1,2), sparse {−2,0,2}, {0,1}, asymmetric {−1,0,2}, δ₀; per-key statements: all keys for m ≤ 5.
* Criteria are not changed after results; any change is documented with a reason.
