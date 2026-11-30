# HYPOTHESIS RESULTS

Hypotheses H0–H6 were frozen before any experiment (git commit `3052a9d`). Verdicts follow the pre-registered
wording; machine-readable evidence is in `data/processed/analysis_summary.json`. Toy parameters only — nothing
here is a statement about ML-KEM.

| ID | Pre-registered claim (short) | Verdict | Key evidence |
|---|---|---|---|
| H0 | DFR = 0 exactly iff mB ≤ M* (theorem) | **Supported** (proved + confirmed) | CBD(2), q = 257: m ≤ 31 → DFR = 0; m = 32 → 3.42·10⁻⁴⁹. Parity cases q = 256…259 agree with M* = ⌊(q−2)/4⌋. Normal approximation is positive where the exact DFR is 0; the saddlepoint (which knows the support) gives 0 there |
| H1 | Normal approx underestimates in the moderate tail, overestimates near/after the support bound (sign change) | **Partially supported** | Underestimation at all 95 moderate-tail points (median log10 ratio −0.14). The predicted overestimation *near* the support bound with DFR > 0 was **not** observed: just above the threshold the normal approximation is too small by 8–10 orders of magnitude (m = 32–40). The only sign change is at the threshold itself (exact DFR = 0), which formally satisfies the refutation criterion but is trivial |
| H2a | Hoeffding is exponentially loose in t²/m | **Supported** | log10(bound/exact) grows linearly in t²/m (slope 0.150, R² = 0.95; up to 158 orders of magnitude) |
| H2b | Chernoff is only sub-exponentially loose | **Supported** by the pre-registered criterion; growth law **inconclusive** | Chernoff/exact ≤ 10^1.61 (factor ≤ 41) at all 129 points; slope per t²/m 0.0008 vs 0.150 for Hoeffding. Neither a linear nor a log-log fit describes the ratio well (R² < 0.3), so "polynomial" is not established |
| H3 | Saddlepoint (continuity-corrected) relative error < 10% except within 3 units of the support bound | **Refuted** | 122 of 127 eligible points are within 10% (median log10 ratio 0.0015). Five points fail, all on the CBD(2), q = 257 threshold grid with m ≤ 64 (exact DFR ≤ 10⁻²⁵): errors 61%, 43%, 29%, 19%, 11% at distances 4–64 units from the support bound |
| H4 | Coefficient of variation of per-key DFR increases as DFR_avg decreases | **Supported as a trend, not strictly** | Spearman ρ = −0.98 between CV and DFR_avg; CV falls from ≈ 22 (η = 1) to ≈ 3.6 (η = 8) but CV(η = 5) > CV(η = 4). For η ≤ 3 the 1000-key sample mean underestimates DFR_avg (η = 1: 0.08% of it), so CV estimates there are unreliable |
| H5 | Equal-variance ordering uniform < CBD < discrete Gaussian in the moderate tail | **Refuted as literally stated** | Ordering holds at 28 of 30 points; the 2 violations are at the smallest margin (t/sd = 1.5, DFR ≈ 0.12–0.13, i.e. the bulk) where the four laws differ by < 0.2% relative. "Moderate tail" had not been defined numerically in advance — a weakness of the pre-registration. Discrete vs rounded Gaussian: measurable but small difference (|log10 ratio| ≤ 0.0021) |
| H6 | IS 95% intervals have nominal coverage; variance reduction ≥ 10³ when DFR ≤ 10⁻⁸ | **Supported** | Coverage 379/400 = 0.9475 (binomial test vs 0.95: p = 0.82). Variance reduction 7.9·10⁷ – 7.4·10¹³ for DFR ≤ 10⁻⁸; ≥ 3.6·10³ even at DFR = 6.5·10⁻⁵ |

## Lessons recorded for the author
1. Two pre-registered criteria were imperfectly worded (H1: the "sign change" includes a trivial one; H4: the
   refutation sentence contradicts the hypothesis — see Amendment H-A1 in HYPOTHESES.md). They were *not* edited
   to fit the results; the verdicts above explain the issue openly.
2. H5's "moderate tail" should have been defined as, e.g., DFR ≤ 10⁻³.
3. The negative results (H1 near-threshold, H3, H5) are scientifically the most informative: just above the
   perfect-correctness threshold, every continuous approximation fails badly, and only exact computation is reliable.
