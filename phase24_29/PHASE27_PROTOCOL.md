# Phase 27 protocol (fixed 2026-12-02 before running any Phase-27 computation)

P1. Per-key zero mass. For each of the 56 configurations of PER_KEY_EXACT_DISTRIBUTIONS.csv recompute the per-key law with the unchanged
    Phase-21 code (phase21/perkey_lib.perkey_law, min_logw = -745) and report: P0 = total weight of atoms with DFR(e) = 0 (values are
    structurally exact zeros: every term of g is a product of non-negative numbers ≥ 2^-m, so no underflow can create a zero),
    retained weight R, and the bound on the dropped mass 1 - R. Median = 0 is declared **exact** iff P0 ≥ 1/2 + (1 - R) + 1e-12;
    "underflow" iff some zero-valued atom could be a positive value below 1e-308 (excluded by the argument above, but checked: the
    minimum positive atom is reported).
P2. Frequent-zero sample means. Exact P(mean of K i.i.d. keys = 0) = P0^K for K = 100, 1000, 10000, compared with the Phase-21 simulated
    frequencies (binomial 99% interval of the simulated frequency, 20 000 replicates as in Phase 21 — reported, not used to change anything).
P3. Saddlepoint NaN configurations DG(1), m = 32, q ∈ {466, 502}. Hypothesis: NaN arises because the float pmf of X has zero entries at
    the edge of its support, so the stabilised weights sum to 0 at large θ. Remedy tested: evaluate the same CGF on the atoms with
    positive float probability only (mathematically the same function). No formula, grid, criterion or tolerance changes. If values are
    obtained they are reported in a new file (Phase-21 CSV unchanged), with the Phase-21 criteria applied unchanged. If not, the
    configurations remain "no value".
P4. Multiple testing (no new data): recompute the Holm procedure for the family of 89 tests from the Phase-17 p-values as stored, report
    the E3b decision, and phrase every explanation of the E3b rejection as a hypothesis.
