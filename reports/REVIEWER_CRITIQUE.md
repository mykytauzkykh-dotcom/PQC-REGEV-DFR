# REVIEWER CRITIQUE (simulated, written by the AI assistant as a sceptical referee)

**Summary of the submission.** The paper computes exact decryption-failure probabilities for Regev's one-bit LWE
scheme at toy parameters and uses them to benchmark analytic approximations, Monte Carlo and importance sampling.

**Strengths.** Clear exact characterisation of decoding regions and of the perfect-correctness threshold; careful
separation of per-key and key-averaged estimands; pre-registered hypotheses with negative results reported; strong
reproducibility; rigorous error bounds for the floating-point path; importance-sampling coverage study.

**Weaknesses.**
1. *Significance.* The scheme is the textbook Regev scheme, with subset-sum randomness, not the LP/Kyber structure
   used in practice. It is unclear which conclusions survive for product-of-small-polynomials noise with compression.
   A minimal extension (LP-style scheme with exact convolution of products) would make the work far more relevant.
2. *Novelty.* Exact convolution, saddlepoint approximations and exponential tilting have all been applied to DFR
   estimation (Kyber script, CK2026, Zhou2026, Xiao2026). The contribution is a careful benchmark, which should be
   stated plainly in the title and abstract (it largely is).
3. *Saddlepoint variant.* Only one continuity correction was tested; the refutation of H3 could be an artefact of
   that choice.
4. *Per-key study.* Sampling 1000 keys is inadequate where weak keys dominate; an exact or IS-based treatment of the
   key distribution is needed for the CV claims at small η.
5. *Pre-registration quality.* Three hypotheses had imprecise criteria. Their honest treatment is commendable, but
   it weakens the confirmatory value.
6. *Presentation.* Too many figures for the main text; E7–E9 are educational and could move to an appendix.

**Questions to the author.** Why is the DFR independent of n, and what does that imply for the "dimension"
experiment? How does the result change for even q? Why is the normal approximation *under*-estimating near the
threshold although its support is unbounded? What exactly does the importance-sampling weight correct for?

**Recommendation.** Major revision for a research venue; suitable in current form (after author verification) as a
student research report or a Zenodo preprint clearly labelled as methodological and AI-assisted.
