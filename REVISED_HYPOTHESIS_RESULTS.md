# Revised hypothesis results (Phase 16)

**The pre-registered verdicts are not changed.** `reports/HYPOTHESIS_RESULTS.md` and `HYPOTHESES.md` (frozen in local commit
`3052a9d`, plus the documented Amendment H-A1) remain the record. H3 in particular is not re-scored. This file adds
supplementary notes produced after the external audit; each note says whether it affects the evidence behind a verdict.

| ID | Pre-registered verdict (unchanged) | Supplementary note (Phase 13–16) | Effect on the evidence |
|---|---|---|---|
| H0 | Supported | The theorem's converse needs the full-interval support assumption, which holds for every law used in the experiments (CBD, uniform, discrete/rounded Gaussian). The short label "iff" in the hypothesis table omits that assumption; counterexample {−4, 0, 4}, q = 4. | None for the experiments; wording corrected in the revised manuscript |
| H1 | Partially supported | With the two previously underflowed configurations restored, the normal approximation is still below the exact value at all 131 positive points; the largest error grows from 53 to 199.6 orders of magnitude. The "kurtosis explains underestimation" argument is withdrawn (P13-02). | Strengthens the "no overestimation for DFR > 0" part; verdict unchanged |
| H2a | Supported | Hoeffding looseness now up to 635 orders (was 158) because of the restored configurations. | Same direction |
| H2b | Supported by criterion; growth law inconclusive | Chernoff maximum looseness unchanged (factor ≈ 40). | None |
| H3 | **Refuted** | H3 was tested with the hybrid saddlepoint variant (5 of 127 eligible points beyond 10%). Daniels' CC1/CC2 corrections are within 10% at all 131 points. This is a *different method*, evaluated after the fact under a separately frozen protocol; it does not rescue H3, which concerned the method actually pre-registered. | None (supplementary analysis only) |
| H4 | Supported as a trend, not strictly | The exact per-key law (η = 1, 2) confirms that the sample of 1000 keys is consistent with the exact law (KS 0.017, 0.034). The CV estimates were not recomputed from the exact law. | None |
| H5 | Refuted as literally stated | No new analysis. | None |
| H6 | Supported | IS "ESS" was the integrand ESS, not Kish's ESS (P13-10); coverage and variance-reduction figures do not use ESS. | None |

Count: four of seven hypotheses (H1, H3, H4, H5) were refuted or only partially supported. The first draft said three.
