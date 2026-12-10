# Phase 30.29 — F08/F09: certificate inventory, checker specification and trust boundary (item B8)

**Status: F08 and F09 remain OPEN.** Nothing in Lean verifies Arb, MPFR, gmpy2, CPython `fractions`, binary64 rounding,
the Gaussian weights, erfc, truncation tails or any certificate value. This file only delimits what is trusted and what was
re-checked. C01 (external provenance of the standalone Phase 29.2 bundle) and C09 (fresh OS image) stay unresolved; no new
evidence was obtained in 30.29. EasyCrypt was not installed.

## 1. Inventory (scope frozen: 180 configurations; 595 obsolete records excluded and never read)
Source of truth: `phase29_2/recert/CERTIFIED_DFR_RESULTS.json` (SHA-256 `2f715e9e1ced5b956f84817471780bf1f9470f57b40c7bc09513a2f33262d015`),
180 rows: **100 `exact_rational`**, **80 `interval_certificate`**. Each row: label (noise law), m, q, archived outward binary64
endpoints `cert_lower_float_down`, `cert_upper_float_up`. Quantity certified: the **average** DFR = E_e DFR(e) of the one-bit
scheme for the given noise law (not a per-key value).

| Family | Rows | Kind | m | q |
|---|---|---|---|---|
| CBD(η), η ∈ {1,2,3,4,5,6,7,8,20} | 70 exact + 3 interval (CBD(2), m = 573…2264) | exact / interval | 8 … 2264 | 89 … 467 |
| U(B), B ∈ {2,3,5} (uniform on [−B,B]) | 30 | exact | 128 | 89 … 467 |
| DG(σ) (discrete Gaussian, 18 widths) | 47 | interval | 128, 256 | 89 … 4093 |
| RG(σ) (rounded Gaussian, 3 widths) | 30 | interval | 128 | 89 … 467 |

(Counts per label are reproducible from the JSON: exact = 70 CBD + 30 U = 100; interval = 3 CBD(2) + 47 DG + 30 RG = 80.)

## 2. Comparison files and checkers (existing, unchanged)
| File | SHA-256 | Role |
|---|---|---|
| `phase30_closure/certify_independent_raw.py` | `683190577fa6a5c29b7e6f46ce0707dae96aac7d0d58b99384d2c97acdb4ad20` | recomputation: exact rows by Kronecker substitution with gmpy2 integers and the literal decoder; interval rows by Arb (python-flint 0.9.0) ball arithmetic incl. Gaussian weights, erfc, truncation tails; writes RAW csv |
| `phase30_closure/CERTIFICATE_COMPARISON_RAW.csv` | `9f01609dd82adcdabefc2bba2d16244d3d16f1d7a2b034477b2c193762d37406` | per row: exact numerator/denominator (exact rows), Arb endpoints as dyadic mantissa/exponent and exact fractions (interval rows), archived endpoints as `float.hex` and exact fractions |
| `phase30_closure/check_raw_certificates.py` | `774ba96d30a6a5349cb6c88f694f5b2b5a2c364bc753a8a2ce7c3cc2b39b811f` | **checker**, fractions only (no Arb, no gmpy2, no binary64 arithmetic) |
| `phase30_closure/CERTIFICATE_NEGATIVE_CONTROL.json` | `de678b0b57b7bb342b4ce87fb04426a50ab5185105f31092442864880789c347` | 66/66 perturbed widths fall outside |
| `interval_params.json`, `CERTIFICATE_COMPARISON*.csv/json` | see `SHA256SUMS` of the package | parameters and earlier summaries |

## 3. Checker specification (what `check_raw_certificates.py` decides)
For every one of the 180 rows, with lo, hi := the exact rational values of the stored hex strings:
1. **archive binding**: lo and hi equal the archived floats of `CERTIFIED_DFR_RESULTS.json` exactly, and equal the stored
   exact fractions (180/180 `hex_matches_archive`);
2. **exact rows**: lo ≤ N/D ≤ hi for the stored exact DFR N/D (100/100);
3. **interval rows**: the Arb endpoints rebuilt from mantissa·2^exponent equal the stored fractions, and
   lo ≤ arb_lower ≤ arb_upper ≤ hi (80/80);
4. exit 0 iff no failure and exactly 180 rows.
Re-run in 30.29: `logs/phase30_29/CHECK_RAW_CERTIFICATES.txt` (exit 0; 100 exact, 80 interval, 180 archive matches).

## 4. Trust boundary
| Claim | Trusted component (not verified) | Checked by |
|---|---|---|
| N/D is the exact average DFR of row i | CPython + gmpy2 implementation of the convolution and decoder in `certify_independent_raw.py`; the noise-law tables | independent program (ChatGPT `check_exact_certificates.py`, 30.18), TEST |
| [arb_lower, arb_upper] encloses the DFR of the Gaussian-type law | Arb/python-flint, its erfc/exp/π/√, the truncation-tail argument, interval_params recovery | Arb only; TEST |
| archived interval contains N/D or the Arb ball | fractions comparison | `check_raw_certificates.py` (fractions) |
| the Lean `DFRnum` is the quantity computed by the Python | — | **not established**: the Python program is not derived from or checked against the Lean definitions for these sizes (m up to 2264; 2^m masks are far beyond kernel evaluation in Lean core) |

**Optional finite Lean checker lemma: not added.** A Lean check would have to re-evaluate the certificate quantity from the
certificate bytes; the only feasible step (comparing two given rationals) adds nothing over the fractions checker and would
not be connected to the meaning of N/D. Per the phase instruction it is therefore left out rather than labelled as a bridge.

## 5. What would close F08/F09 (not attempted)
A verified convolution of the noise law to the decoder output (or a Lean evaluation of `DFRnum`-style averages by
generating functions with a proof of equivalence), verified interval arithmetic for exp/erfc/π/√ and tails, and a proof
that the checker's acceptance implies the specification. Until then: **100 exact and 80 interval values are computational
results with a delimited trusted base.**
