# Phase 24 — Adversarial mathematical audit

Scope: every definition, lemma, theorem, proposition and remark of `REVISED_MANUSCRIPT_PHASE23.tex` (derivations in
`manuscript/derivations_phase23.tex`), plus the numerical-certification proofs (audited in Phase 25). Matrix with assumptions,
status and implementation links: `THEOREM_VERIFICATION_MATRIX.md`. Counterexamples: `COUNTEREXAMPLES.md`. Raw results:
`PHASE24_TEST_RESULTS.json` (21 checks, 0 violations of any stated result within its hypotheses).

## Method
1. Each proof was re-derived from the definitions (by the AI; not a human check).
2. A second reference implementation `REFERENCE_V2/ref2.py` was written from the definitions only: the distance |x|_q by scanning
   multiples of q, the decoder by comparing distances, DFR by enumerating every key, every r and both messages, all in `Fraction`.
   It shares no code with `src/` or with the Phase-15 reference.
3. Statements were attacked on laws inside and **outside** their hypotheses (asymmetric {0,1}, {−1,0,2}, {−1,0}; sparse {−2,0,2};
   δ₀), both tie rules, all residue classes of q mod 4, even and odd q.
4. Search ranges and pass criteria were fixed in `phase24_29/PLAN.md` §A before running.

## Findings
| Item | Finding | Action |
|---|---|---|
| Remark after Thm 4 | "±(M*+1) attainable" is wrong for −(M*+1) when q ≡ 1 (mod 4) — 6 counterexamples | corrected in the Phase-29 manuscript |
| Remark after Thm 4 | inconsistent check range for ties → 0 (10⁴ vs 4000) | corrected to 4000 (what was actually checked for the threshold) |
| Lemma 6 | hypothesis "symmetric" is more than needed; the minimal hypothesis is E χ = 0, σ > 0 | stated precisely |
| Prop 10 | symmetry of the law of X is necessary (counterexample outside the hypothesis) | hypothesis already present; now emphasised |
| Prop 11 | "checked residue class by residue class" replaced by a general proof (two-line computation of the extreme failing S) | proof added |
| Lemma 7 | holds for every law; only the enumeration *algorithm* needs symmetry | wording clarified |
| All others | no counterexample; proofs re-checked | none |

No statement that was proved in Phase 23 had to be withdrawn; one remark was false and one was inconsistently worded.

## Edge cases examined
Ties (both rules, Lemma 2); q = 4, 5 (M* = 0); δ₀ (DFR = 0 for all m, q; Lemma 6 undefined); sparse supports (converse fails);
asymmetric laws (Thm 5 and Lemma 7 hold; Lemma 6, Prop 10, Prop 11 need their hypotheses); zero per-key DFR (sufficient condition
verified; not necessary); complexity of Prop 9 (q^k memory: k = 2 feasible for q ≲ 2000 in practice, as Phase-21 Amendment A3 showed).

## Status
Mathematics: **conditionally verified** — re-derived and computationally attacked by an AI system. Independent human verification
and formal verification are still missing (`FORMAL_VERIFICATION_STATUS.md`).
