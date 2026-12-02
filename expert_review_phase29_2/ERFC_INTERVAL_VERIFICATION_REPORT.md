# erfc interval verification report (Phase 29.2)

## 1. Audit point (external AI audit, relayed by the author as ChatGPT)
Claim: `_erfc_bracket` in `src/certified.py` can return an interval that does not contain erfc(y) for long-fraction arguments.
**Verdict: CONFIRMED.**

Reproduction (`phase29_2/erfc_reproduce.py`, `phase29_2/erfc_reproduce.json`): y = N.(1234567890 × 17), N ∈ {20, 50, 100, 200, 500},
`prec = 120`; reference = independent 1200-digit evaluation using only +, −, ×, ÷ of `decimal` (own exp by halving and Taylor, π by
Gauss's arctan formula, Newton square root, Laplace continued fraction iterated until consecutive approximants agree to 10⁻⁹⁰⁰).

| N | inside (Phase 18) | (ref − lo)/ref | (hi − ref)/ref | bracket width |
|---|---|---|---|---|
| 20 | yes | 2.5e−156 | 2.4e−156 | 4.8e−156 |
| 50 | yes | 2.1e−156 | 2.7e−156 | 4.8e−156 |
| 100 | yes | 1.2e−156 | 3.6e−156 | 4.8e−156 |
| 200 | yes | 3.4e−156 | 1.4e−156 | 4.8e−156 |
| 500 | **no** | **−3.0e−155** | 3.5e−155 | 4.8e−156 |

Cause (see `A5_RIGOROUS_PROOF.md` §0): y·y is rounded half-even to P = prec + 40 digits before `exp`; for y ≈ 500 with 173 significant
digits this perturbs exp(−y²) by up to ≈ 5·10⁻¹⁵⁵ relative, ~10× more than the heuristic allowance. At prec = 80 the same defect also
appears at N = 100 (differential run below). The defect could not occur for an exact representation of y², and the allowances of the
series branch and of π were also unproved — together this is assumption A5.

## 2. Does it affect the study's certificates?
The Phase-18 erfc bracket was used only for the 30 rounded-Gaussian (RG) configurations of E1–E5. Their arguments are
(2k+1)/(2s√2) ≤ ~27 with ~120-digit decimal representations, where the rounding of y² is ≈ 7·10⁻¹¹⁸ relative against an allowance of
≈ 2·10⁻¹¹⁶: inside the allowance, but only by luck, not by proof. All 30 were recertified with the rigorous routine
(`RECERTIFICATION_COMPARISON.csv`): identical float bounds.

## 3. Rigorous replacement
`src/rigorous_interval.erfc_interval` (proof: `A5_RIGOROUS_PROOF.md` §4–5): exact rational arithmetic with outward dyadic rounding;
series with alternating-tail bound for y ≤ 8; for y > 8 the continued fraction whose tails are ratios of positive repeated integrals
iⁿerfc(y), so K(y) lies between any two consecutive approximants (no convergence theorem needed); y² enclosed exactly; e^{−y²} by
the proved exp enclosure. The Decimal API `_erfc_bracket(y, prec)` now wraps it (conversion to Decimal by integer floor/ceiling).

## 4. Differential verification (`phase29_2/erfc_differential.py`)
405 arguments (5 audit arguments, 200 random 2-decimal arguments in (0, 40], 200 arguments with 170 random fractional digits),
at prec = 80 and 120, against the independent 300-digit reference:

| prec | Phase-18 violations | rigorous violations | max relative width Phase 18 | max relative width rigorous |
|---|---|---|---|---|
| 80 | 2 (N = 100, 500 audit arguments) | **0** | 3.4e−82 | 1.4e−87 |
| 120 | 1 (N = 500) | **0** | 4.8e−122 | 9.2e−128 |

The rigorous bracket is both valid and narrower.

## 5. Tests (`tests/test_phase29_2_rigorous.py`, 86 tests) and mutation testing
Adversarial: rounding primitives (random rationals with up to 60-digit numerators/denominators, p = 1…200); interval operations with
mixed signs; exp up to a = 250 000.1234567890…; exact-rational exp enclosures (independent of any reference arithmetic) with zero guard
bits; forced early termination of every series (2⁻¹², 2⁻³⁰, 2⁻⁶⁰) — the enclosures must stay valid; erfc at 18 adversarial arguments
incl. the branch switch 7.999999/8/8.000001, 10⁻³⁰ and 1000.5; ln/log10 at powers of ten; a regression test that the Phase-18 routine
fails at the audit argument (documents the defect).
Differential: rigorous vs Phase-18 Gaussian brackets (7 widths × 2 kinds; intervals must intersect; truncated-law brackets narrower than
10⁻⁷⁰ relative); rounded-Gaussian probabilities vs independent references.
Mutation (`phase29_2/mutation_results.json`): 16 mutants of the new code, 14 killed, 2 survivors explained in
`THEOREM_BY_THEOREM_AUDIT_PHASE29.2.md` §B (one equivalent mutant; one real defect masked by rounding margins — correctness of that
line rests on the proof).

## 6. Independent libraries
Arb (python-flint), MPFR (gmpy2), mpmath and SageMath are **not installed**, and package installation is disabled in this environment.
No comparison with them was made; none is claimed. The references used here are independent implementations written for this purpose
with plain decimal arithmetic — evidence, not proof.
