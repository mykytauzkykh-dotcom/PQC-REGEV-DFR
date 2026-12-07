# FORMAL_VERIFICATION_REPORT (30.17)

## Tool availability (checked 2026-12-07, actual command output)
| Environment | lean / lake / elan | easycrypt | coqc | isabelle | why3 | z3 / cvc5 | opam | network |
|---|---|---|---|---|---|---|---|---|
| Cloud container (repository) | not found | not found | not found | not found | not found | not found | – | package installs disabled for this account |
| VM on the author's computer (Claude Science) | not found | not found | not found | not found | not found | not found | not found | off |

No proof assistant or SMT solver could be installed. **Result: nothing in Phase 30 is machine-checked.**

## What was prepared
`phase30/formal/Phase30.lean` — an uncompiled Lean 4 / Mathlib sketch with
* literal definitions of the cyclic distance, the decoder (Definition 1), the doubled failure weight 2f and L;
* the statement of Lemma 1 (step form) for |s| ≤ ⌊q/2⌋, with the intended proof strategy (case split on q mod 4, `omega`);
* a bounded instance (4 ≤ q ≤ 40) intended for `decide`;
* the combinatorial core of Theorem 1 (a sublist sum reaches t iff the sum of positive parts does).
All proofs are `sorry`. The file has never been type-checked and may contain errors.

## Priorities requested and their status
| Priority | Content | Written proof | Exhaustive computation | Machine-checked |
|---|---|---|---|---|
| Regev noise model | d − μh ≡ ⟨r,e⟩ | Phase 29.3 Thm 3 | yes (earlier phases) | no |
| Decoding regions | Lemma 1 | yes | q ≤ 1200, all \|s\| ≤ h (722,390 checks) | no (statement drafted) |
| Conditional error probability | Lemma 2, Thm 1 | yes | exhaustive keys × randomness for small m | no |
| Exact combinatorial formulas | Thm 2(a), Thm 3 exact form, Prop 6 | yes | exact rationals | no |
| Boundary-asymptotic conditions | Thms 2–5 | yes | numerical sequences only | no |

## Separation of evidence
* **Written proofs**: RIGOROUS_PROOFS.tex (AI-written, not human-reviewed).
* **Computer evidence**: exact rational computation (finite statements) and numerical sequences (asymptotic statements).
  Exhaustive enumeration over finite ranges is evidence for those ranges only; it is not a proof of the general statement.
* **Machine-checked proofs**: none.

## How to proceed (for a session with tools)
1. Install Lean 4 + Mathlib (or EasyCrypt as in Barbosa et al. 2025); first close `step_form_small` by `decide`.
2. Prove `step_form` generally by unfolding the residue classes; then `max_subset_sum` by induction on the list.
3. Theorem 1 then follows from Lemma 2 and `max_subset_sum`; the asymptotic theorems would need Mathlib's
   `Filter.Tendsto` and binomial asymptotics and are substantially harder.
