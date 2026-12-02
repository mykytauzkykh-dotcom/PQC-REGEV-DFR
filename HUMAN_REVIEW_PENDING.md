# Questions that require human expertise (Phase 29.3)

Status on 2 December 2026: **no human expert has reviewed any part of this work.** The author reports that requests for independent
expertise have been sent and that four questions were prepared for scientific communities; no answer is recorded here, none is
assumed, and a request to a professor is not an agreement to review. Nothing below may be cited as a review.

## A. The four community questions prepared by the author
1. **Finite bounds from the erfc continued fraction.** Is it correct that, because every tail of the Laplace continued fraction equals
   iⁿ⁻¹erfc(y)/(2·iⁿerfc(y)) > 0 (DLMF 7.18.7), erfc(y) lies between any two consecutive approximants for every depth N ≥ 1 and every
   real y > 0, without a convergence theorem? (`A5_RIGOROUS_PROOF.md` §5.)
2. **Exact perfect-correctness threshold for Regev one-bit LWE.** Is the threshold mB ≤ ⌊(q − 2)/4⌋ (ties → 1), its converse under full
   interval support, and the corrected remark (+(M*+1) attainable ⇒ DFR > 0; −(M*+1) only for q ≢ 1 mod 4) known, and are the proofs
   complete? (Theorem 4, remark.)
3. **Moments of conditional failure probabilities of random sums.** Is the recursion for E[DFR(e)^k] via k coupled sums mod q
   (Proposition 9) standard, and is the (T, |e|-histogram) reduction (Lemma 7) in the literature?
4. **Saddlepoint approximation for rare lattice events.** Why are the continuity-corrected Lugannani–Rice variants (CC1, CC2) accurate
   to ≈ 10 % up to probabilities 10⁻⁴⁶⁸ near the support bound mB, and is a provable error bound known for bounded lattice summands?

## B. Further points that need a human
5. Correctness of all proofs in `manuscript/derivations_phase29_3.tex` (Definition 1 – Proposition 11).
6. Correctness of `A5_RIGOROUS_PROOF.md` (interval arithmetic, exp, π, √, erfc, ln) and of `RIGOROUS_NUMERICAL_PROOFS.md`.
7. Whether the interval code in `src/rigorous_interval.py` and `src/certified.py` implements those proofs (code review).
8. Whether the six exploratory DG certificates can be connected to the truncated laws used by the approximations (bound on the
   truncation effect) — currently not certified for the comparison.
9. Literature: full reading of CK2026, WWJ2024, Xiao2026, Cam2026, Zhou2026 (only an automated summary so far), Daniels 1987, Butler 2007,
   Fung & Robinson 2006; judgement of novelty (currently: not established).
10. Whether the study has any value for real-scheme DFR estimation (it makes no claim about ML-KEM).
11. Publication ethics: whether and where an AI-generated study verified by a student may be submitted, and how the author's own
    contribution should be described.
12. The author's own understanding (`AUTHOR_CONTRIBUTION_CHECKLIST.md`, `AUTHOR_LEARNING_GUIDE_PHASE29.3_UK.md`).
