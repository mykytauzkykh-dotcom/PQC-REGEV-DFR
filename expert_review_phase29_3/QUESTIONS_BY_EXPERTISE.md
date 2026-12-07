# Questions for reviewers, by expertise

## Lattice cryptography
1. Is the exact per-key analysis (Lemma 7, Prop. 9) already standard in the failure-boosting / weak-key literature? Which reference?
2. Is the benchmark (exact rational DFR for toy Regev) of any use for evaluating DFR estimators of real schemes, given ⟨r,e⟩ with r ∈ {0,1}^m differs from ML-KEM's noise?
3. Is anything in the manuscript at risk of being read as a statement about ML-KEM security?
4. Is the reflection DFR(−e) = DFR(e) for even q known/relevant (e.g. for q = 3329 it does not apply)?

## Probability
5. Are the proofs of Lemmas 2, 6, 7 and Theorems 4, 5 complete and correct? Is the corrected remark after Theorem 4 now right?
6. What is the coarsest invariant of e determining DFR(e)?
7. Is there a large-deviation description of the law of DFR(e) when m → ∞ with mB/M* fixed?
8. Is the IS estimator (Prop. 10) correctly stated, and is the variance claim adequate?

## Numerical analysis
9. Are assumptions A1–A5 sufficient for the claimed brackets? In particular A3 (numpy convolution error ≤ γₙ·exact for non-negative inputs).
10. Is the error recurrence for repeated squaring with Kronecker substitution correct?
11. Is the CGF evaluation (max-shifted, positive atoms only) adequate at large θ?

## Certified computation
12. Would you accept these brackets without an Arb/MPFR cross-check? What minimal check would you require?
13. Is the distinction between the truncated and untruncated discrete Gaussian handled correctly for E3b?
14. Which parts (decoder regions, threshold, per-key formula) would you formalise first, and in which system?

## Saddlepoint approximations
15. Are CC1 (solve at a, u₁ = (1−e^{−θ})√(mK″)) and CC2 (solve at a−½, u₂ = 2 sinh(θ/2)√(mK″)) implemented as in Daniels (1987)/Butler (2007)?
16. Why are CC1/CC2 accurate near the support bound mB? Is a provable error bound known for bounded lattice summands?
17. Is the SPMF normalisation over the support standard, and is our comparison fair to it?
