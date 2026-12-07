# sqrt_interval correction report (Phase 29.3, audit point AUD29.2-01)

Audit point raised by another AI system (relayed by the author); not a human review. Verdict: **CONFIRMED (software defect)**.

## 1. Reproduction (Phase-29.2 code, commit 69d2755; `phase29_3/sqrt_reproduce.txt`)
| call | result |
|---|---|
| `sqrt_interval(I(2**600), 80)` | `ValueError: negative shift count` |
| `sqrt_interval(I(2**170), 80)` | `ValueError: negative shift count` |
| `sqrt_interval(I(2**169), 80)` | correct |
| `sqrt_interval(I(2**1100), 512)` | `ValueError: negative shift count` |
| `sqrt_interval(I(2**-600), 80)`, `I(2)` | correct |

## 2. Exact cause and domain
The function is specified for intervals 0 ≤ lo ≤ hi of any size. The code computed one scale `s = 2p + 8 − ⌊log₂ hi⌋`, made it even
with `s += s % 2`, and evaluated `1 << s`. For ⌊log₂ hi⌋ ≥ 2p + 10, s ≤ −2 and the shift raises. (For ⌊log₂ hi⌋ = 2p + 9, s = −1 becomes
0 and the call works, which is why 2^169 passes and 2^170 fails at p = 80.) A second, silent weakness: the lower end used the scale of the
upper end, so for wide intervals (e.g. [2⁻⁶⁰⁰, 2⁶⁰⁰]) the lower bound collapsed towards 0 — still valid, but much wider than necessary.

## 3. Correction
`_sqrt_bound(a, p, upper)` treats each end separately with its own **even, possibly negative** scale s = 2p + 8 − ⌊log₂ a⌋ (rounded up to
even): N = ⌊a·2^s⌋ (lower) or ⌈a·2^s⌉ (upper) by exact integer division, r = isqrt(N) (+1 if r² < N for the upper end), and the result
r·2^{−s/2} is exact because s is even (for s < 0 the factor is the integer 2^{|s|/2}). `sqrt_interval` returns [rd(lower), ru(upper)].
a = 0 gives 0 exactly; a negative lower end raises `ValueError` (as before).
Why not just `s = max(0, s)`: that would also be valid and, for large a, at least as precise (N = ⌊a⌋ has more than 2p + 8 bits), but it
takes integer square roots of numbers with log₂ a bits; it does not repair the lower-end weakness. Mutation testing confirms that
`max(0, s)` is an equivalent mutant with respect to validity and the width bound (see `MUTATION_TESTING_PHASE29.3.md`).

## 4. Proof of inclusion and width (`A5_RIGOROUS_PROOF.md` §3)
N₋ ≤ a·2^s ≤ N₊ (floor/ceiling); √ is increasing; ⌊√N₋⌋ ≤ √N₋ and ⌈√N₊⌉ ≥ √N₊ (isqrt is the exact integer floor); multiplying by the
exact factor 2^{−s/2} gives ⌊√N₋⌋2^{−s/2} ≤ √a ≤ ⌈√N₊⌉2^{−s/2}; outward rounding preserves this. Width: since a·2^s ≥ 2^{2p+8},
√N₋ ≥ 2^{p+4}, so each end is within a relative 2^{−(p+4)}(1 + o(1)) of √a before rounding, and the relative width of a point interval
is < 2^{3−p} after outward rounding to p bits. These are proofs written and checked by the AI that wrote the code; not human-checked.

## 5. Call sites and effect on earlier results
`sqrt_interval` is called in `erfc_interval` (argument: enclosure of π, both ends in [2, 4)) and in `rgauss_bracket` (argument 2).
⌊log₂⌋ = 1 in both, so s = 2p + 7 → 2p + 8 > 0: the defect was **unreachable** in every computation of Phases 29.2–29.3, and for these
arguments old and new code use the same scale and return identical intervals. Recertification confirms identical results
(`RECERTIFICATION_COMPARISON_PHASE29.3.csv`).

## 6. Regression tests (`tests/test_phase29_3_corrections.py`)
Zero; one; exact squares (incl. 3^400 and 10^60; exact result when the root fits in p bits); irrational roots (2, 3, 5, 1/3, 22/7,
10^40 + 1); very large arguments 2^e·{1, 1 + 2^{−e}, 3, 1 − 2^{−e}} with e up to 5000, including the boundary e = 2p + 9 / 2p + 10;
very small positive arguments down to 2^{−5000} and 3^{−5000}; random rationals; random intervals of positive width; lower end 0; each
end of wide intervals tight (non-dyadic endpoints); negative arguments raise; monotonicity; precisions 32, 64, 80, 120, 256, 512.
Inclusion is checked **exactly** by squaring the rational bounds. A comparison with the correctly rounded `decimal` square root
(a different algorithm) is an additional numerical reference only. On the Phase-29.2 code, 62 of the 124 new tests fail
(`phase29_3/new_tests_on_phase29_2_code.log`); on the corrected code all pass.

## 7. Independent libraries
On 2 December mpmath, Arb and MPFR could not be installed. On 7 December they were installed in the Claude Science compute environment
and `phase29_3/independent_libraries_check.py` compared `sqrt_interval` with MPFR 4.2.2 (directed rounding) and Arb (python-flint 0.9.0):
114 cases (zero, one, exact squares, irrational roots, 2^600, 2^601, 2^1100, 2^−600, 3·10^−500, (10^400 + 7)/3, wide intervals including
lower end 0) at 32, 64, 80, 120, 256 and 512 bits — 0 MPFR violations, 0 intervals disjoint from the Arb ball, and all 114 pass the exact
squaring check. This comparison is evidence, not a proof of inclusion; the proof is §4.
