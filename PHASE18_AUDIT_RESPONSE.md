# Phase 18 — Response to the new audit points (P18-01 … P18-06) and new defects

Each point was reproduced independently before any change. Scripts and outputs: `phase18_23/`.
Regression tests: `tests/test_phase18_regressions.py` (46 tests).

| ID | Verdict | Fix | Effect on earlier results |
|---|---|---|---|
| P18-01 float evaluation of the error recurrence | **partially confirmed** | exact rational recurrence | no reported bound was too small on real paths |
| P18-02 heuristic decimal margin | **confirmed** (stronger than stated) | directed-rounding decimal brackets with exact σ | Phase-13 Gaussian certificates referred to a slightly different σ; re-certified, values unchanged |
| P18-03 float conversion of upper/lower bounds | **confirmed** | `frac_down` / `frac_up` everywhere | no reported conclusion affected |
| P18-04 Chernoff domain | **confirmed** | θ ≥ 0 enforced, a ≤ 0 → 0, directed rounding, symmetry check | no published number used θ < 0 |
| P18-05 input validation | **confirmed** | validators in all public entry points | none (no experiment used invalid input) |
| P18-06 reconciliation with the original P13 audit | **unverified** | — | — |
| P18-N1 (new) pandas CSV parsing not round-trip | **confirmed** | `float_precision="round_trip"` in new analyses | analyses of raw data carried perturbations ≤ 9.7·10⁻¹³ relative |
| P18-N2 (new) interval route precision limit | **confirmed** | `prec="auto"` | Phase-13 claim "certified all 118 float values" unaffected (those DFRs are ≥ 10⁻¹⁷); extreme values are certified by exact rationals |

## P18-01 — loss of precision in `eps = (1+a.eps)(1+b.eps)(1+g) − 1`
*Reproduction.* In float64, `(1+u)*(1+u) − 1` with u = 2⁻⁵³ returns exactly 0, although the true value is 2u + u² > 0
(`tests/test_phase18_regressions.py::test_float_recurrence_can_vanish_but_rational_does_not`). So the Phase-13 evaluation was
not a proof of an upper bound.
*Real paths.* Replaying the float recurrence on 10 real schedules (CBD 1, 2, 4; uniform; discrete Gaussian σ = 1.5 and the
E3b width; m up to 2264) gives float/exact ratios between 1.00006 and 1.04 — the float version was never below the exact
rational recurrence on these paths (`phase18_23/p18_01_check.json`). Hence **partially confirmed**: the defect is real in
principle, but did not produce a too-small bound in practice.
*Fix and proof.* `eps`, `delta` and mass bounds are now `Fraction`s; γₙ = n/(2⁵³ − n) exactly; nothing in the bookkeeping is
rounded. Final bounds are converted to float64 outward (`frac_down`, `frac_up`). The proof is in
`RIGOROUS_NUMERICAL_PROOFS.md` §7 under the assumptions A1–A3 of `CERTIFICATION_ASSUMPTIONS.md`. As the audit notes, log1p/expm1
would not have been a proof; they are not used for this purpose.
Two further corrections in the same function: underflow of products is now charged per product (2⁻¹⁰⁷⁵ each), and halving a
subnormal (failure weight ½) is charged as well.

## P18-02 — the Decimal margin
*Reproduction* (`phase18_23/p18_02_03_check.json`): the Phase-13 bracket used `Decimal(repr(σ))`. For the E3b width,
repr(σ) = 21.7718177927338 while the float is exactly 21.771817792733799024063046090304851531982421875 (relative difference
4.5·10⁻¹⁷). The resulting change in a tail probability is far larger than the 10⁻⁵² margin: **all 595** entries of the old
bracket exclude the rigorous bracket for the actual float σ (example x = 297: old 7.14563103983989·10⁻⁴³ vs. rigorous
7.14563103983983·10⁻⁴³). The old bracket therefore certified the law with σ' = repr(σ), not the law used in the computation. Concretely, for E3b
(q = 3079) the Phase-13 "certified" value 0.0018401315706770415 lies **outside** the Phase-19 certificate
[0.0018401315706770406, 0.0018401315706770408] (difference 4·10⁻¹⁶ relative): harmless for every conclusion, but the Phase-13
claim of a certificate for the float σ was wrong.
The margin itself was also a heuristic.
*Fix.* `dgauss_bracket` uses `Decimal(σ)` (exact), computes x²/(2σ²) with ROUND_FLOOR / ROUND_CEILING, widens each
correctly-rounded `exp` by a factor 1 ± 10^(1−p), sums the normaliser with directed rounding, bounds the infinite tail by the
geometric-series inequality with directed rounding, and divides with directed rounding. `rgauss_bracket` brackets erfc
rigorously (series remainder after monotone decrease; consecutive convergents of the Laplace continued fraction) — its rounding
allowance is a stated, conservative bound (assumption A4). Proofs: `RIGOROUS_NUMERICAL_PROOFS.md` §5–6.

## P18-03 — conversions to float64
`float(Fraction)` rounds to nearest; for 49.7% of random rationals it rounds **up** (`p18_02_03_check.json`), so a "lower bound"
converted this way may exceed the true value. Fixed: `frac_down`, `frac_up` (exact comparison, then `math.nextafter`).
`interval_dfr` now returns `lower_float_down` / `upper_float_up`; log10 values are labelled as display values and a rigorous
`log10_bracket` was added. The Phase-13 measured-pmf-error also passed through `float`; it is now a `Fraction`.

## P18-04 — Chernoff domain
*Reproduction.* `log_chernoff_certified(CBD(1), m = 8, a = −5, θ = −0.1)` returned −0.49, i.e. P(S ≥ −5) ≤ 0.61, whereas the
true probability is ≈ 1: an **invalid bound**. Markov's inequality requires θ ≥ 0.
*Fix.* θ < 0 and non-finite θ raise; a ≤ 0 or θ = 0 return the trivial bound 0 = ln 1; θ is used exactly (`Fraction(θ)`); exp
and ln are widened and every other operation is directed. The function is documented as a one-sided right-tail bound.
`saddlepoint.log_dfr_bound` (used for E5) covers the two-sided failure event by four one-sided tails and a union bound
(Corollary 3.7) — this is valid — but its values are evaluated in float64 and are therefore labelled *approximate bounds*; it now
rejects asymmetric laws (left tails are taken from right tails) and adds m·ε_out for truncated Gaussian laws.

## P18-05 — input validation (reproduced with `phase18_23/p18_05_probe.txt`)
Defects found: `perfectly_correct` returned True for m = −3 and for m = True, silently truncated support value 1.5 to 1;
`dfr_exact` accepted negative and unnormalised weights (returned DFR 1/162 and 1/20000); NaN/negative float probabilities gave
an obscure `KeyError`; `interval_dfr(m = 0)` raised `AttributeError`; `dfr_fixed_key_exact([])` returned 0; `wilson(1.5, 10)` and
`zero_failure_upper(1.5)` were accepted; asymmetric laws were accepted by the bounds. Fixed with `validate_distribution`,
`check_m`, integer checks and symmetry checks. Documented domain: q integer ≥ 4; m integer ≥ 1; support values integers;
exact laws with non-negative integer weights summing to the denominator; float laws finite, non-negative, summing to 1 ± 10⁻⁹;
saddlepoint methods additionally need a symmetric, non-degenerate law of lattice span 1; degenerate δ₀ is valid for exact
DFR and perfect correctness (DFR = 0).

## P18-06 — reconciliation with the original Phase-13 audit
The original audit text is **not available** in this workspace: the file uploaded with this request is the project's own
`PHASE13_EXTERNAL_AUDIT_RESPONSE.md`, not the audit. The correspondence between the titles P13-01 … P13-14 used by the project and
the original audit items is therefore **UNVERIFIED** and is not reconstructed by guesswork. What can be said: each of the 14 items
in the response has a minimal reproducible example, verdict, fix, regression test and impact statement in
`PHASE13_EXTERNAL_AUDIT_RESPONSE.md`; whether they are the auditor's items, in the auditor's order, must be checked by the author
against the original text.

## New defects found in Phase 18
**P18-N1 — CSV parsing.** pandas 3.0.5's default float parser is not round-trip: re-reading `data/raw` changes 7084 of 26 737
float values by up to 9.7·10⁻¹³ relative. All earlier analyses that read raw CSVs with pandas carried this perturbation
(e.g. the Phase-13 statement "max relative deviation 6.8·10⁻¹³" was largely parsing noise). With exact parsing all 200 exact-rational
rows equal the certified value up to the final float rounding, and all 118 float rows lie within their reported bounds
(`CERTIFICATION_COMPARISON.csv`). No conclusion changes.
**P18-N2 — interval precision.** With 160 working bits the interval route returns the valid but trivial bracket [0, 1.1·10⁻⁴⁷] for
the DFR 10⁻³⁵⁸·¹⁵ (CBD(4), m = 256, q = 3079). `prec="auto"` raises precision until the relative width is ≤ 10⁻¹²; 1400 bits give the
correct bracket. Extreme DFRs of exact laws are in any case certified by exact rational arithmetic.
