# Saddlepoint regression report (Phase 29.1, audit points P29-04 and P29-06)

## Reproduction (before the fix, library code of Phase 29, parameters of `phase21/q4_gauss.py`, tail = 1e-300)
`SP.log_dfr_approx(method, nd.discrete_gaussian(1.0, tail=1e-300), 32, q)`:

| q | lr_cc1 | lr_cc2 | lr_hybrid | spmf | normal_cc |
|---|---|---|---|---|---|
| 502 | ValueError (K′ = NaN at θ = 41.03) | ValueError | ValueError | ValueError | −215.35 |
| 466 | ValueError | ValueError | ValueError | ValueError | −185.76 |

The audit named four failing calls (CC1, CC2 at both q); the hybrid and SPMF variants fail the same way (eight failing calls).
**Confirmed.**

## Cause
`analytical_bounds.CGF` shifted exponents by max(t·x) over all support points. The float pmf of X = r·e has zero entries at the
edge of its declared support (tail probabilities of order 10⁻³⁰⁰ that underflow or are set to 0). At θ ≈ 41 every positive-probability
weight p(x)e^{θx − θx_max} underflowed while the edge atom had p = 0, so Σw = 0 and K′ = 0/0. Phase 27 worked around this with a
monkey-patched subclass in `phase24_29/p27_stats.py`; the library itself was unchanged.

## Fix (library)
`CGF.__init__` keeps only atoms with p > 0 and stores log p; K, K′, K″ use the log-sum-exp shift max(t·x + log p). `B` is the
largest |x| with positive probability (declared bound kept as `bound_declared`). Mathematically K is unchanged (zero atoms do not
contribute). Invalid pmfs (non-finite, negative, zero total) raise `ValueError`. The historical Phase-27 script is unchanged; the
new route is `phase29_1/saddle_regrid.py` without any patching.

## Regression tests (`tests/test_phase29_1_cgf.py`)
* four mandatory: DG(1), m = 32, q ∈ {502, 466} × {CC1, CC2}: finite and within 1 % of the exact value (observed ≤ 0.1 %);
* hybrid and SPMF evaluate at both configurations;
* zero edge atoms give identical K, K′, K″ (t up to 700); limit θ → ∞ goes to the edge atom; finite-difference check of K′ and K″;
  degenerate law {0}; sparse law {−2, 0, 2}; invalid pmf rejected.
* Mutation: reverting the class, keeping zero atoms, or dropping log p from the shift — all three mutants are killed.

## Re-evaluation of the whole Phase-21 grid (180 rows; `EXTENDED_SADDLEPOINT_RESULTS_PHASE29_1.csv`)
* 178 previously evaluated values: unchanged to ≤ 1.4·10⁻¹² in log10 for every method; 2 rows newly evaluated; 0 rows lost.
* Values at the two rows agree with Phase 27 (monkey-patch route) to ≤ 2·10⁻¹³.

## Denominators (P29-06)
| Count | Meaning |
|---|---|
| 180 | rows of the pre-registered grid (13 laws; m = 32, 128, 512 for finite laws; m = 32, 128 for DG; m = 512 DG dropped by Amendment A2) |
| 6 | DG rows with m = 128 near the threshold (ρ = 1.02, 1.10) for which no interval certificate was obtained → excluded |
| 0 | rows with DFR = 0 |
| **174** | rows with a certified reference value (150 exact rational + 24 interval certificates) = denominator of every share |
| 172 | rows evaluated by LR/SPMF in Phase 21–29 (the two DG(1), m = 32 rows failed) — historical |

## Updated statistics (denominator 174; `manuscript/revised_tables/q4_phase29_1.tex`)
| method | evaluated | median \|log10\| | max \|log10\| | within ±10 % |
|---|---|---|---|---|
| normal, cont. corr. | 174/174 | 5.3 | 708 | 17 (9.8 %) |
| LR hybrid | 174/174 | 0.038 | 0.488 | 88 (50.6 %; was 88/172 = 51.2 %) |
| LR CC1 | 174/174 | 0.00042 | 0.0495 | 173 (99.4 %; was 171/172) |
| LR CC2 | 174/174 | 0.00025 | 0.0295 | 174 (100 %; was 172/172) |
| summed SP pmf | 174/174 | 0.0016 | 0.0513 | 173 (99.4 %; was 171/172) |

Protocol criterion (≥ 95 % within 10 % and max |log10| ≤ 0.1) is met by CC1 and CC2, as before. The Phase-23/29 table
(`manuscript/revised_tables/q4.tex`) is kept unchanged as history; the Phase-29.1 manuscript uses the new table.

## Remaining limitations
The 6 uncertified DG rows remain without a reference value. Approximation errors are measured on the grid, not proved.
The Chernoff bounds of `phase18_23/certify_bounds.py` use the CGF only to choose θ; with the new CGF the certified Chernoff
bounds move by ≤ 1.2·10⁻¹³ in log10 and all remain valid (93/93).
