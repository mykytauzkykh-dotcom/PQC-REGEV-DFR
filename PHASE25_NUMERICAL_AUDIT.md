# Phase 25 — Independent numerical certification audit

Script: `phase24_29/p25_numerical.py` (55 s). Results: `INDEPENDENT_REFERENCE_RESULTS.json`. Matrix: `CERTIFICATION_VERIFICATION_MATRIX.csv`.

## Environment limits (stated, not imitated)
python-flint (Arb), gmpy2 (MPFR), mpmath, SymPy, SageMath and Lean 4 are **not installed**, and package installation is disabled in this
environment. No Arb/MPFR/Lean check was performed, and none is claimed. The only independent tool available is the Python standard
library (`fractions`, `decimal`), used through the separately written `INDEPENDENT_REFERENCE_IMPLEMENTATION/refimpl.py` (sequential
convolution, no code shared with `src/`).

## What was re-checked
1. **Extreme values (exact laws).** DFR for CBD(4), m = 256 at q = 3079 (≈10⁻³⁵⁸) and q = 4093 (≈10⁻⁶⁹⁰) recomputed by the independent
   implementation: identical rationals to production. These two values need **no numerical assumption** (exact rational arithmetic).
2. **E3b.** The certified object is the *untruncated* discrete Gaussian with width equal to the exact binary value of the float σ
   (21.771817792733799024…). The variance of that law is 474.01205 to float accuracy, i.e. the σ representation matches the
   variance-matching definition used in the manuscript. The production float value uses the law truncated at τ and renormalised;
   m · (outside mass) ≤ 3.5·10⁻⁶⁰, far below the certificate width 2·10⁻¹⁹, so both objects share the same printed bracket
   [0.0018401315706770406, 0.0018401315706770408]. The certificate is conditional on A1–A5.
3. **Phase-21 finite-law configurations, m = 32** (50 rows): recomputed exactly and independently; 50/50 log10 brackets agree.
   Gaussian rows and larger m were not recomputed independently (time; and no second Gaussian implementation outside `src/`).
4. **Assumptions.** A2 behaviour consistent; A3 empirical max error 0.43 γₙ over 200 random convolutions (consistent, not a proof — numpy
   does not document its summation order); A4: 0 mismatches of `decimal.exp` against a 200-digit reference over 300 arguments; A5: no
   independent erfc implementation available.
5. **CSV.** 64 864 floats written in `data/raw`: all are shortest round-trip representations. The reading issue P18-N1 remains a
   documented requirement (`float_precision="round_trip"`).
6. **Historical certificates.** The 595 Phase-17 certificates computed with repr(σ) refer to a different law and remain superseded
   (Phase 18); 118 float rows and 200 exact rows of `CERTIFICATION_COMPARISON.csv` keep their Phase-23 status (121 historical values
   inside the certificate, 137 outside but within their stated bound or last-place rounding, 9 historical zeros that are positive).

## Conclusion
Exact-rational results (including 10⁻³⁵⁸ and 10⁻⁶⁹⁰): confirmed by an independent implementation, assumption-free. Gaussian and
float-route certificates: internally consistent, conditional on A1–A5; they are **not** independently certified, because no
independent arbitrary-precision interval library was available. No new numerical error was found in Phase 25.
