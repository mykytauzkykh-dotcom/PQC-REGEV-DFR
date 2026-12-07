# Independent numerical verification (Phase 29.3)

## Libraries
| Library | Status | Used? |
|---|---|---|
| MPFR 4.2.2 via gmpy2 2.3.2 (directed rounding) | installed on 2026-12-07 in the Claude Science compute environment (not in the repository's own Python, which has no network) | **yes** — `phase29_3/independent_libraries_check.py` |
| FLINT/Arb via python-flint 0.9.0 (ball arithmetic) | same | **yes** — same script |
| mpmath 1.4.1 | same | **yes**, only as a numerical orientation point (not a rigorous reference) |
| SymPy | not installed | no |
| Python `fractions.Fraction`, `int`, `math.isqrt` | available | yes — exact references |
| Python `decimal` (libmpdec) | available | yes — only as an extra numerical reference for √ |
The first part of Phase 29.3 (2 December) was run when none of these libraries was available; the external-library check was added
on 7 December, when they could be installed through the Claude Science compute tool. Nothing was claimed before it was run.

## External-library check (`phase29_3/independent_libraries_check.py`, result `phase29_3/independent_library_check_phase29_3.json`)
Logic: MPFR returns correctly rounded results, so with directed rounding RD(f(x)) ≤ f(x) ≤ RU(f(x)); arguments are converted with the
rounding that keeps each bound valid (for decreasing functions the argument is rounded the other way). Our interval **provably misses**
f(x) if its lower end exceeds RU or its upper end is below RD. Arb returns a ball that contains f(x), so our interval must intersect it.
mpmath at 3p + 64 bits is only an orientation point.

| Routine | Cases (6 precisions: 32, 64, 80, 120, 256, 512 bits) | MPFR violations | disjoint from Arb ball | outside mpmath ±1e−8 rel. |
|---|---|---|---|---|
| `sqrt_interval` (zero, one, exact squares, irrational roots, 2^±600, 2^1100, 3·10^−500, (10^400+7)/3, wide intervals incl. lower end 0, [2^−900, 2^900]) | 114 (+114 exact squaring checks) | 0 | 0 | — |
| `exp_neg_point` (0, 10^−30, 2^−100, ½, ½ ± 10^−30, ln 2 approx., up to 10^6) | 90 | 0 | 0 | 0 |
| `pi_interval` (also 1000 bits) | 7 | 0 | 0 | — |
| `ln_interval` (1, 2, 10, ⅓, 3/2, 2^±600, 10^−700, 1 ± 10^−30 …) | 60 | 0 | 0 | — |
| `erfc_interval` (10^−30 … 1000.5, the audit argument 500.(1234567890×17), 8 ± 2^−k for k = 1, 10, 30, 60, 7.999999, 8, 8.000001) | 144 | 0 | 0 | 0 |
| monotonicity: erfc on 41 points 7.998 … 8.002; exp on 60 points | 40 + 59 pairs | 0 violations | | |
| Gaussian pmf brackets `dgauss_bracket`, `rgauss_bracket` (ρ values; widths 0.5, 0.7, 1.0, 1.3, 2.0, 4.0, 21.77…) | 238 | 0 | | |
Total: 415 routine cases + 238 bracket values, 0 violations. Maximum relative width of our intervals: 7·10⁻¹⁰ (at 32 bits, as expected
for p = 32; it scales as 2^{−p}).

A first version of the Gaussian-bracket check reported 119 "violations" for `rgauss_bracket`; they came from a bug in the **reference**:
safety margins were multiplied outside the 500-bit MPFR context (at gmpy2's default 53 bits), which moved the reference bounds. Replacing
them by directed-rounded bounds of the argument removed all of them; a cross-check of three values with mpmath at 400 bits showed the
bracket values were right all along. The test criterion was not changed. This episode is recorded because it shows how easily a
reference can be wrong.

## Method: references based on different algorithms (`phase29_3/independent_algorithms.py`, results `.json`)
Each reference is itself an exact-rational enclosure, so a check means "the two enclosures intersect"; disjoint enclosures would prove
an error in one of them. No reference reuses the algorithm it checks:

| Routine (algorithm) | Reference (different algorithm) | Cases | Failures |
|---|---|---|---|
| `exp_neg_point` (argument halving + alternating Taylor series + squaring) | 1/e^a with the positive series of e^a and a geometric remainder bound | 240 (48 arguments from 0 to 10⁶/… incl. ½ ± 10⁻³⁰, × p ∈ {32, 64, 120, 256, 512}) | 0 |
| exp monotonicity | ordered pairs of 60 random arguments | 59 | 0 violations |
| `pi_interval` (Machin, arctan) | Bailey–Borwein–Plouffe series with tail bound | 7 precisions (32…1000 bits) | 0; the reference lies inside every routine interval |
| `sqrt_interval` (scaled isqrt) | exact squaring of the returned bounds | 2400 (400 random rationals 2^{±4000}, 6 precisions) | 0 |
| `ln_interval` (atanh series) | exp of the returned bounds must enclose x (or 1/x) | 180 | 0 |
| `erfc_interval`, y ≤ 8 (alternating erf series) | positive-term series erf = 2y e^{−y²}/√π Σ(2y²)ⁿ/(2n+1)!! with geometric tail + exp and π references | 15 values × 4 precisions incl. 10⁻³⁰, 7.99, 7.999999, 8 | 0 |
| `erfc_interval`, y > 8 (repeated-integral continued fraction) | alternating erf series in exact rationals at 10⁻¹⁰⁰⁰ absolute accuracy | incl. 8 + 10⁻⁶, 8.01, 9, 12, 20.123…, 13.5, 30 | 0 |
| erfc across the branch switch | 41 points 7.998…8.002, monotonicity | 40 pairs | 0 violations |
Total erfc cases: 60, max reference relative width 3.7·10⁻³¹⁶.

Further checks in the test suite: Phase-29.2 tests (exact-rational exp enclosures with zero guard bits; early-termination hooks;
Gaussian brackets vs Phase-18 brackets and vs 520-digit series), Phase-29.3 tests (√ inclusion by exact squaring at 32…512 bits;
`decimal` square root as an additional numerical reference).

## What this is not
The external-library results are strong evidence (MPFR's correct rounding is itself a guarantee about MPFR, and Arb's balls are
rigorous), but a finite set of test points is not a proof that the routines are correct for every input: that rests on the proofs in
`A5_RIGOROUS_PROOF.md`, which no human has checked. None of this is formal verification or human review.
