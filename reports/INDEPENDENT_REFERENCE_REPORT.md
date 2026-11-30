# INDEPENDENT REFERENCE REPORT

| Quantity | Production implementation (`src/`) | Independent reference | Agreement |
|---|---|---|---|
| Decoder | `lwe.decode`, `lwe.decode_array` (centred distance) | `reference.brute_force.nearest_codeword_decode` (explicit distances to lifts of 0 and h) | identical on all residues, 4 ≤ q < 400 |
| Exact key-averaged DFR | binary-exponentiation convolution of integer weights | brute-force enumeration of all e ∈ supp^m, r ∈ {0,1}^m, μ (exact Fractions) | exactly equal (6 parameter sets, m ≤ 6) |
| Exact DFR, larger m | exact rational path | float64 path (proved error bound) and FFT path | relative differences ≤ 10⁻¹² (exact vs float); ≤ 10⁻⁸ (FFT vs float); D1: direct vs FFT 3.6·10⁻¹¹ |
| Per-key DFR | float DP | exact integer subset-sum counts; fixed-key Monte Carlo | max relative difference 3.6·10⁻¹⁶ (E5 checks, 10 keys); MC within 99.9% CP |
| Key-averaged DFR, end-to-end | noise-level MC (`mc_key_averaged`) | full NumPy Regev scheme with n = 32 (`mc_end_to_end`); pure-Python scheme (`regev_pure`) | E10: consistent within 95% Wilson intervals |
| Negacyclic product | NTT with ψ-twist; incomplete NTT for q = 3329 | full product + explicit X^n = −1 reduction; schoolbook loop | identical on all tested inputs (incl. exhaustive Z₅[X]/(X²+1)) |

Not available: SageMath / SymPy / mpmath as third-party references (not installed; no package network access).
Recommended for the author: re-run `tests/` on a machine with SageMath and add a Sage cross-check of
`dfr_exact` for 3–5 parameter sets.
