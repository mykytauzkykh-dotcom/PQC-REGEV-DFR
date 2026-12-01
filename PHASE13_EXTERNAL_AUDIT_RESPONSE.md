# Phase 13 — Response to the external audit (findings P13-01 … P13-14)

Branch `research/phases13-17` (created from `f45a8c1`). The main project and all historical commits are
unchanged. Original raw data in `data/raw/` are untouched; every new computation writes to `phase13_17/`.
Verdict scale: **confirmed / partially confirmed / refuted / unresolved**.

Note on numbering: the audit text was received in the Phase 13–17 request. The titles below are the
project's own short descriptions of each finding; the full reasoning and evidence are given for each.

| ID | Finding (short) | Verdict | Fixed in | Regression test |
|---|---|---|---|---|
| P13-01 | Float64 error bound `2·⌈log₂m⌉·len·u` is not rigorous | partially confirmed | `src/certified.py`, `exact_probability.dfr_float` | `tests/test_certified.py` |
| P13-02 | "Positive excess kurtosis ⇒ normal approximation underestimates" | confirmed | text (manuscript, THEOREMS, guides) | `test_kurtosis_counterexample` |
| P13-03 | Decoding regions "asymmetric for odd q" | confirmed | text, `lwe.py` docstring | `test_region_formula_by_residue` |
| P13-04 | Protocol "frozen in a public commit" | confirmed | text | — (documentation) |
| P13-05 | "Three of seven hypotheses refuted/partial" | confirmed (four) | text | — (documentation) |
| P13-06 | Threshold "iff" stated without a support assumption | confirmed | text, `lwe.perfectly_correct` | `test_threshold_converse_fails_for_sparse_support`, `test_threshold_iff_for_contiguous_support` |
| P13-07 | Squaring doubles relative error; levels-based bound ignores this | confirmed | `src/certified.py` | `test_error_doubles_under_squaring` |
| P13-08 | E3b q = 3079 Monte Carlo rejected by Holm | partially confirmed → resolved as statistical | analysis only | `phase13_17/certified/e3b_*.json` |
| P13-09 | Underflow to 0 in approximations / bounds; positive-DFR configurations silently dropped | confirmed | `src/saddlepoint.py` (log domain) | `test_underflowed_configs_are_positive_and_finite_in_log_domain` |
| P13-10 | IS "ESS" is not the Kish ESS; weights not in log domain | confirmed | `src/rare_event.py` | `test_is_log_estimate_and_ess_labels` |
| P13-11 | No validation of degenerate laws / lattice span | confirmed | `src/saddlepoint._check_lattice`, `lwe.perfectly_correct` | `test_saddlepoint_rejects_degenerate_and_span`, `test_degenerate_noise_is_perfectly_correct` |
| P13-12 | Zero-failure bound numerically unstable; `conf` not validated | confirmed | `src/statistics.py` | `test_zero_failure_stable_and_validated` |
| P13-13 | "Saddlepoint with first continuity correction" is mislabelled | confirmed | docstring; new `lr_cc1`, `lr_cc2`, `spmf` | `test_cc_variants_more_accurate_than_hybrid` |
| P13-14 | Per-key "factor ≈ 1200" and per-key sampling claims | confirmed (claim not robust) | analysis, text | `test_per_key_invariance_lemma` |

## P13-01 — float error bound (partially confirmed)
*Claim audited:* `dfr_float` returned the additive bound `m·trunc + 2(2⌈log₂m⌉+1)·len·u·value`, described as rigorous.
*Reasoning:* For non-negative arrays the computed convolution satisfies (1+ε_c) ≤ (1+ε_a)(1+ε_b)(1+γ_n). Squaring
gives ε' ≈ 2ε + γ_n, so after ⌈log₂m⌉ squarings the relative error is of order Σ 2^{L−l} γ_{n_l}, not "levels × u".
The old formula also ignored the input-pmf error (which for Gaussian laws is not 4u, see Phase 15) and underflow.
So the old bound has no valid derivation. **Confirmed.**
*But:* the formula multiplies by `len` (the final support length, about m·w), which makes it numerically large.
In all 80 distinct float-computed configurations of E1–E5, the old value is larger than the corrected rigorous
bound (e.g. CBD(2), m = 256, q = 257: old 3.9·10⁻¹² relative vs corrected 6.3·10⁻¹³), and every reported
value lies inside an independent integer-interval certificate (next section). No published number is wrong
because of this defect. Hence **partially confirmed**: the justification was wrong, the values are right.
*Fix:* `dfr_float` now takes its bound from `certified.float_dfr_certified`; the old formula survives as
`dfr_float_legacy_bound` for comparison only. `certified.interval_dfr` gives a bound with no floating point at all.

## P13-02 — kurtosis and the normal approximation (confirmed)
Counterexample (exact rational arithmetic, `phase13_17/math/counterexamples.json`): X = r·e with e ~ CBD(1)
has excess kurtosis +1, but for m = 128 the normal tail at t = 128 is 10^{2.66} times **larger** than the exact
tail (log₁₀ exact −115.60 vs normal −112.93); also m = 64, t = 64 (+0.60) and m = 128, t = 127 (+1.51).
Single-variable counterexample: P(X = 0) = 4/5, P(X = ±1) = 1/10 has excess kurtosis +2 and zero tail
beyond 1, while the variance-matched normal tail is 0.025. Near the support bound the normal approximation
over-estimates because the exact tail is cut off at mB. The statement "this is why the normal approximation
underestimates" (THEOREMS Lemma 3.8 consequence; author guides) is withdrawn. What survives: in all 131
positive-DFR configurations of E5 the normal approximation is below the exact value (an observation for these
configurations, not a theorem).

## P13-03 — decoding regions (confirmed)
With ties decoded as 1 and q = 4k + r: r = 0 → a₀ = b₀ = k − 1; r = 1 → a₀ = k, b₀ = k − 1; r = 2, 3 → a₀ = b₀ = k
(verified for q = 4 … 4000, both tie conventions, zero violations). The region is asymmetric **only for q ≡ 1 (mod 4)**;
"asymmetric for odd q" is false (q ≡ 3 mod 4 is symmetric). Text corrected; regression test over q = 4 … 399.

## P13-04 — "frozen in a public commit" (confirmed)
The repository has no remote; protocol and hypotheses were frozen in a **local** git commit. Text now says
"frozen in a local git commit (hash …) before data collection; no public timestamp exists".

## P13-05 — hypothesis count (confirmed)
`reports/HYPOTHESIS_RESULTS.md` gives H1 *partially supported*, H3 *refuted*, H4 *supported as a trend, not strictly*
(i.e. partially) and H5 *refuted as literally stated*: **four** of seven (H0–H6) were refuted or only partially supported,
not three. (H2b's growth law is also marked inconclusive; it is counted under H2, which is supported by its criterion.) Corrected in the revised abstract, the manuscript and both author guides. H3 is not changed.

## P13-06 — threshold "iff" (confirmed)
Where the defect is: Theorem 3.5 in `theory/THEOREMS_AND_PROOFS.md` and in the manuscript already stated the converse
with the assumption χ(k) > 0 for |k| ≤ B; the unqualified "iff" appears in the H0 label of the hypothesis table, in the
README and in the first-draft abstract. Those short forms were wrong without the assumption.
Sufficiency (mB ≤ M* ⇒ perfect correctness) holds for every support. The converse needs an assumption.
Counterexample: e ∈ {−4, 0, 4}, q = 4: every attainable sum is ≡ 0 (mod 4), so DFR = 0 although mB > M* = 0
(12 such cases for {−B,0,B}, 13 for {0,B}, none for the full interval [−B, B] in the exhaustive search).
The degenerate law δ₀ is perfectly correct for all m, q. Corrected statement: *if the positive-probability
support of e is the integer interval [−B, B], then perfect correctness ⇔ mB ≤ ⌊(q−2)/4⌋.* The general case is
decided exactly by the new `lwe.perfectly_correct(support, m, q)`. The threshold is the same for both tie
conventions (verified q ≤ 4000).

## P13-07 — error doubling under squaring (confirmed)
Test `test_error_doubles_under_squaring`: the corrected relative bound grows by a factor > 6 from m = 64 to
m = 512 (the levels model predicts ≈ 1.5). Included in the P13-01 fix.

## P13-08 — E3b q = 3079 (partially confirmed; resolved as statistical)
Main run: 473 failures in 217 376 trials, binomial p = 3.8·10⁻⁴ against the FFT value, rejected by Holm over 89 tests
(threshold 0.05/89 = 5.6·10⁻⁴).
1. *Numerical error ruled out:* integer interval certificate DFR ∈ [0.00184013157067704, same] (relative width 2.4·10⁻³²);
   the reported FFT value differs from it by 3.6·10⁻¹¹ relative.
2. *Sampler and generator:* three new runs (Philox, MT19937, SFC64; inverse-CDF sampler instead of `rng.choice`;
   seeds 20261201–20261203; N = 2·10⁶ each) give 3648, 3594, 3684 failures, p = 0.60, 0.16, 0.95. A χ² test of the
   production sampler on 10⁷ fresh draws gives p = 0.105 (197 d.f.).
3. *Exact reproduction:* the original main run reproduces bit-for-bit (Phase 15), so it is not a transient fault.
**Conclusion:** the most consistent explanation is a family-wise type-I error (expected probability of at least one false
rejection ≈ 5% by design). This cannot be proven; the original rejection stays in the record. D1 data unchanged.

## P13-09 — underflow and silently excluded configurations (confirmed)
Two E5 configurations (CBD(4), m = 256, q = 3079 and 4093) have exact DFR 10^{−358.15} and 10^{−690.56}. Stored as
float they became 0.0, so the E5 analysis used 129 instead of **131** positive configurations, and Hoeffding/normal
extremes were understated. Log-domain re-analysis (frozen protocol, `phase13_17/saddlepoint/`): the normal
approximation underestimates by up to 199.6 orders of magnitude (was "53"), Hoeffding is loose by up to 635 orders
(was "158"), Chernoff by at most 1.61 orders (factor 40, unchanged). `src/saddlepoint.py` provides log-domain
versions of every approximation and bound.

## P13-10 — importance-sampling ESS (confirmed)
`rare_event.is_estimate` reported (Σv)²/Σv² with v = f·L, i.e. the **integrand** ESS, under the name "ESS".
Kish's ESS is (ΣL)²/ΣL². They differ by orders of magnitude (CBD(2), m = 256, q = 257, M = 20 000: integrand 2985,
Kish 9.8). The field is now documented; `ess_kish` and `log_estimate` were added; weights are handled in the log domain
(the estimate for q = 3079 is now e^{−824.62} against exact e^{−824.68}, where the old code returned 0).
The E6 coverage results do not use ESS, so they are unaffected.

## P13-11 — degenerate laws and lattice span (confirmed)
The saddlepoint code assumed a non-degenerate law of span 1 without checking. `_check_lattice` now raises
`ValueError` for δ₀ and for span ≠ 1 (e.g. support {−2, 0, 2}). The project's own laws all have span 1.

## P13-12 — zero-failure bound (confirmed)
`1 − (1 − conf)^{1/n}` returns 0.0 for n = 10¹⁸ (catastrophic cancellation). Replaced by −expm1(log1p(−conf)/n)
(2.996·10⁻¹⁸ for n = 10¹⁸). `conf` is validated (0 < conf < 1) in Wilson, Clopper–Pearson and zero-failure bounds.
No reported number used n > 10⁹, so no published value changes.

## P13-13 — saddlepoint continuity correction (confirmed)
The production method solves at a − ½ but uses the continuous u = θ√(mK''); it is neither Daniels' first nor second
continuity correction. On all 131 positive configurations (protocol frozen before computing, SHA-256 in
`phase13_17/saddlepoint/PROTOCOL_HASH.txt`):

| method | median \|log₁₀ err\| | max | share ≤ 10% rel. err |
|---|---|---|---|
| production hybrid | 1.5·10⁻³ | 0.697 | 93.1% |
| CC1 (Daniels first) | 8·10⁻⁵ | 0.035 | 100% |
| CC2 (Daniels second) | 1.2·10⁻⁴ | 0.039 | 100% |
| summed saddlepoint pmf | 5.1·10⁻⁴ | 0.036 | 100% |

By the protocol's decision rule (smallest median AND smallest maximum), CC1 is the most accurate variant on these
configurations (max: CC1 0.0352, SPMF 0.0357, CC2 0.0394). CC1 is the most accurate of the three LR variants at 109
configurations, CC2 at 22, the hybrid at none. This is descriptive for toy parameters only. The Phase-12 statement "within 10% at
94.6% of points, fails by up to 61%" describes the hybrid on 129 configurations and is kept as a historical result,
with the corrected label.

## P13-14 — per-key analysis (confirmed: the "factor 1200" is not a robust quantity)
Elementary lemma (proved in the revised manuscript, tested): with r_i = (1+ε_i)/2, S = T/2 + ½Σε_i|e_i|, so DFR(e)
depends only on T = Σe_i and the histogram of |e_i|. This gives the **exact** law of DFR(e) for CBD(1) (m = 256,
q = 257; 33 153 atoms; its mean equals the exact key-averaged DFR as a rational identity). From the exact law:
mean/median = 10^{17.60}; P(DFR(e) > mean) = 2.9·10⁻⁴. The observed ratio mean / (mean of the 1000 sampled keys) = 1196
is one draw from a very wide sampling distribution: resampling 1000 keys 20 000 times from the exact law gives median
ratio 6366, 90% range 21 … 3.4·10⁵, and P(ratio ≥ 1196) = 0.70. The abstract's "underestimate the average by a factor
of about 1200" is replaced by this distributional statement. See `PER_KEY_DFR_ANALYSIS.md`.
