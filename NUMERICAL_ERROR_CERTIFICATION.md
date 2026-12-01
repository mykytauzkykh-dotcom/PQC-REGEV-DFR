# Numerical error certification (Phases 13 and 15)

## What is certified, and under which assumptions

| Route | Code | What the bound covers | Assumptions (stated, not machine-proved) |
|---|---|---|---|
| Exact rational | `exact_probability.dfr_exact` | the DFR itself (no error) | correctness of Python big-integer arithmetic |
| Integer interval | `certified.interval_dfr` | lower ≤ DFR ≤ upper for CBD, uniform, discrete and rounded Gaussian laws | (i) Kronecker substitution implemented correctly (tested against schoolbook multiplication); (ii) Gaussian pmf brackets from 60-digit `decimal` arithmetic with a relative margin of 10⁻⁵², which is assumed to exceed the accumulated decimal rounding; (iii) the outside mass of the truncated Gaussian is bounded by the geometric-series bound in `gaussian_pmf_bracket`; the DFR error from truncation is then ≤ m·ε_out |
| Float with corrected recurrence | `certified.float_dfr_certified` (now used by `dfr_float`) | \|computed − DFR\| ≤ stated bound | IEEE-754 binary64 with round-to-nearest; `np.convolve` uses the direct method (sum of products, any order); input-pmf error measured a posteriori against a decimal reference |

The DFR is a multilinear function of the per-term pmf with non-negative coefficients, so replacing every pmf entry by
its lower (upper) bracket gives a lower (upper) bound; floor/ceil rescaling after each integer product keeps the
ordering. This is the whole argument of the interval route.

**Not certified:** the FFT path (`dfr_float_fft`, used for E3b) on its own. Its nine values are certified *a posteriori*
by the interval route (below). The legacy Phase-4 bound is not a valid bound (P13-01).

## Results on the published data

`phase13_17/certified/certify_all_float.py` recomputes every float-computed DFR in `data/raw/E1…E5` (118 rows,
80 distinct configurations) by the integer interval route at 128-bit working precision.

| method in raw data | distinct configs | max \|reported − certified\| / certified | max (\|reported − certified\|) / (reported bound) | certificate relative width |
|---|---|---|---|---|
| float64_bounded | 71 | 6.8·10⁻¹³ | 0.0021 | < 10⁻²⁰ |
| float64_fft_heuristic | 9 | 5.2·10⁻¹¹ | 0.016 | < 10⁻²⁰ |

All 118 reported values lie within their reported error bounds of the certified value. Total certification time
101 s (2-CPU Xeon 2.1 GHz). E3b q = 3079: certified DFR = 0.00184013157067704 (exact rational lower bound
1784130865467210272103375205/969567010260452777636494911044 after `limit_denominator(10³⁰)`; relative width 2.4·10⁻³²).

Exact rational values (200 rows) need no certificate. Two of them (CBD(4), m = 256, q = 3079 / 4093) are positive
but smaller than the smallest float64 number; they were stored as 0.0 (P13-09). Their exact log₁₀ values are
−358.1549 and −690.5620.

## Independent cross-checks

* `tests/test_certified.py` (20 tests): interval and float certificates bracket the exact rational DFR in six
  configurations up to m = 300; error growth under squaring; Kronecker product vs schoolbook.
* Phase 15 differential test found that the float64 discrete-Gaussian pmf has relative errors up to ≈ 3t·u
  (t = x²/2σ²), i.e. 1.1·10⁻¹⁴ at σ = 1.3, x = −16. A fixed 4u assumption would have been wrong; the certificate
  now measures the pmf error.

## Limits

* The certificates are computer-assisted, not formal proofs. No Lean/Coq/EasyCrypt formalisation exists in this
  project. The closest formally verified work is Barbosa et al. (CCS 2025), whose numerical step is also not formally verified.
* The decimal margin assumption and the IEEE assumptions have not been audited by an independent human expert.
