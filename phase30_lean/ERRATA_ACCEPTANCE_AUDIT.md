# Errata to revision 3 (from PHASE30_21_ACCEPTANCE_AUDIT.md) — patch list, baseline files not overwritten

Applies to `phase30_closure/proofs_body_revised.tex`, `RIGOROUS_PROOFS_REVISED.tex`, `RESEARCH_MANUSCRIPT_REVISED.tex` and
`CORRECTED_THEOREMS.md` at commit 7b430c1. These files are left unchanged on this branch; the corrections below are to be applied in
the next text revision.

E1 (Theorem T1-M, last sentence of the statement, and the T1-M row of CORRECTED_THEOREMS):
- replace: "(the hypothesis $mB\le h$ of Theorem 4 is not needed for the criterion; it is still needed for the probability formulas there and for Lemma 2)"
- by: "(the hypothesis $mB\le h$ of Theorem 4 is not needed for the criterion, nor for the inclusion--exclusion identity
  $\Pr[D]=\Pr[U\ge L]+\Pr[V\ge L_-]-\Pr[U\ge L,\,V\ge L_-]$ with the centred sums $U,V$ (or with $\Sigma^\pm$ when $B\le h$);
  $mB\le h$ remains a sufficient condition for the absence of wrap-around in the size formula of Lemma 2)".
  Status of the identity: formalised as `Phase30.inclusion_exclusion` (Lean, kernel-checked). The fixed-bit statement is not extended.

E2 (Remark "Necessary and sufficient conditions" and the note in CORRECTED_THEOREMS):
- replace: "convergence is in law, so there is no pointwise limit of $W_m$"
- by: "convergence is in law; no pointwise or almost-sure convergence is asserted, and $W_\infty$ denotes a random variable with the limit law".

No other change. Public-key-only conditioning, fixed-bit T1-M and ML-KEM remain out of scope.
