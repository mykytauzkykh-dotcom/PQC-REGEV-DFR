# SADDLEPOINT protocol (P13-13) — frozen before any comparison is computed

Frozen: 2026-12-01, before running `phase13_17/saddlepoint/compare_variants.py`. The SHA-256 of this file
is recorded in `phase13_17/saddlepoint/PROTOCOL_HASH.txt` at freezing time and the file is not edited
afterwards (any later change goes to a separate amendment file).

## Question
The production "saddlepoint" method solves K'(θ) = (a − ½)/m and uses the *continuous* Lugannani–Rice
formula with u = θ√(mK''(θ)). Its docstring calls this the "first continuity correction". The standard lattice
corrections (Daniels 1987; Butler 2007, §1.2.4–1.2.5) are:

* **CC1** (first continuity correction): solve at a; w from a; u₁ = (1 − e^{−θ})√(mK''(θ)).
* **CC2** (second continuity correction): solve at a⁻ = a − ½; w from a⁻; u₂ = 2 sinh(θ/2)√(mK''(θ)).

How do the three variants (and a summed saddlepoint mass function, SPMF) compare with the exact DFR?

## Configurations
All rows of `data/raw/E5_exact_vs_approx.csv` with exact rational DFR > 0 (no other selection). Rows with
DFR = 0 (perfect correctness) are reported separately: an approximation is "correct" there if it returns 0.

## Methods (all evaluated in the log domain; no underflow to 0 is allowed)
`normal`, `normal_cc`, `lr_hybrid` (production formula), `lr_cc1`, `lr_cc2`, `spmf` (unnormalised saddlepoint
mass function summed over the failure set, then divided by the same sum over the whole support).

## Metrics (fixed in advance)
1. Primary: e = |log10(approx / exact)| per configuration.
2. Summaries per method: median e, 90th percentile, max e, share of configurations with relative error ≤ 10%.
3. Secondary: the same summaries restricted to "near threshold" configurations, defined as
   1 < mB / M* ≤ 2 (B = noise bound, M* = ⌊(q−2)/4⌋).
4. Pairwise: for CC1 vs CC2 vs hybrid, the count of configurations where each is the most accurate.

## Decision rules
* No method is declared "best" unless it has the smallest median e AND the smallest max e.
* Results are descriptive for these toy configurations only; no asymptotic claim is made.
* The production results reported in Phase 12 are not changed; the new comparison is supplementary.
