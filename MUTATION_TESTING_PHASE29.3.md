# Mutation testing (Phase 29.3)

## 1. Reproduction of the Phase-29.2 run
`phase29_2/mutation_p292.py` re-run unchanged on a clean worktree of commit 69d2755 (`phase29_3/mutation_phase29_2_reproduction.log`):
**16 mutants, 14 killed — identical to the Phase-29.2 report**; survivors: "exp: argument reduction to t ≤ 2" and "exp: squaring rounds
hi down".

## 2. Independent re-classification of the two survivors
**(a) Squaring rounds the upper end down — NOT equivalent (a real defect).** Directly violated property: the squaring of a
non-negative interval must contain h² for its upper end h. Minimal counterexample: p = 2, x = 3/2 (2 significant bits),
x² = 9/4 = 10.01₂ needs 3 bits; rd(9/4, 2) = 2 < 9/4, so the mutant returns an interval that excludes x². In general x = 1 + 2^{1−p}
works for every p ≥ 2. It survived in Phase 29.2 because the end-to-end tests only see exp after the series step, whose outward-rounded
partial sums leave a margin of many units in the last place; the mutated rounding (≤ 1 unit per squaring) never consumed it.
Action: the squaring was factored out into `_square_pos(x, p)` (behaviour unchanged) and `test_square_pos_rounds_outward` checks the
property directly (p ∈ {2, 3, 8, 53, 120}, the minimal counterexample plus 300 random intervals each). The unmutated code passes; the
mutant (now applied at its new location) fails — killed.

**(b) Argument reduction to t ≤ 2 instead of t ≤ ½ — equivalent with respect to the specification (proved, not just "not found").**
The specification of `exp_neg_point` is: return a valid enclosure of e^{−a} whose relative width is about 2^{−p}. Validity needs the
alternating-series bound for e^{−t} = Σ(−t)^j/j!: e^{−t} lies between S_{j−1} and S_j provided |t^i/i!| is non-increasing for i ≥ j.
The ratio of consecutive terms is t/(i+1). For t ≤ 2 it is ≤ 1 for all i ≥ 1, and the code stops at index j only when the j-th term is
below 2^{−(pw+8)}; since the first term is t > 2^{−(pw+8)} unless t itself is that small (then all ratios are < 1), the stopping index
satisfies j ≥ 1 and the bound holds. So every output of the mutant is a valid enclosure. Width: with t ≤ 2 the terms are at most 2, so the
alternating sum loses at most a constant number of bits, and one squaring less is needed — the width stays far below the guard
precision pw = p + 2k + 24. Hence no test that checks only the specification can kill it. The constant ½ in the proof is a convenient
sufficient condition, not a necessary one.

## 3. Phase-29.3 mutation run (`phase29_3/mutation_p293.py`, `phase29_3/mutation_results.json`)
21 mutants: the 16 of Phase 29.2 (the squaring mutant applied to `_square_pos`) + 5 for the corrections
(sqrt: odd scale allowed; floor instead of ceiling for the upper end; one reduced-precision scale for the lower end of wide intervals;
the mechanical `s = max(0, s)`; atanh: tail exponent 2n+3 after n terms). Tests: `test_phase29_2_rigorous.py`,
`test_phase29_3_corrections.py`, `test_phase29_1_independent.py`.

**Result: 21 mutants, 19 killed, 2 survivors, both equivalent with respect to the specification.**
* exp, t ≤ 2: equivalent (§2b).
* sqrt, `s = max(0, s)`: equivalent. For ⌊log₂ a⌋ ≤ 2p + 8 the scale is unchanged. Otherwise s = 0 and N = ⌊a⌋ (or ⌈a⌉) ≥ 2^{2p+8},
  so the inclusion proof of `A5_RIGOROUS_PROOF.md` §3 applies verbatim (s = 0 is even) and √N ≥ 2^{p+4} gives the same width bound;
  the mutant is only slower (integer square roots of numbers with log₂ a bits).
In a first run of the new set, the mutant "one reduced-precision scale for the lower end" also survived because the width test used
powers of two only (whose square roots are exact). The test `test_each_end_is_tight_for_wide_intervals` (non-dyadic endpoints) was added;
the test criteria of the existing tests were not changed. Mutation score: 19/21 = 90.5 % overall; 19/19 = 100 % of the non-equivalent mutants.
