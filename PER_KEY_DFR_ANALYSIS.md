# Per-key DFR analysis (P13-14)

Setting: one-bit Regev, m = 256, q = 257, e ~ CBD(η)^m fixed ("key"), r uniform in {0,1}^m and μ uniform.
DFR(e) = P_{r,μ}(decryption fails | e). Code: `phase13_17/per_key/per_key_exact.py`; output `per_key_exact.json`.

## Lemma (elementary; proof)
Write r_i = (1+ε_i)/2 with ε_i i.i.d. uniform on {−1, 1}. Then S = Σ r_i e_i = T/2 + ½ Σ ε_i e_i with T = Σ e_i, and
ε_i e_i has the same law as ε_i |e_i| (ε_i is symmetric and independent of e). Hence the conditional law of S given e,
and therefore DFR(e), depends on e only through T and the multiset {|e_i|}. ∎
Tested: `tests/test_phase13_regressions.py::test_per_key_invariance_lemma` (exact equality under permutations and
paired sign swaps); the η = 2 evaluator agrees with the exact production per-key routine on 5 random keys to ≤ 1.7·10⁻¹⁶ relative.

## Exact law of DFR(e)
Enumerating histograms (multinomial weights) and T gives the law of DFR(e) exactly (η = 1: integer arithmetic,
33 153 atoms; η = 2: float64, 8 487 425 atoms).

| | η = 1 | η = 2 |
|---|---|---|
| mean of DFR(e) (= key-averaged DFR) | 1.78816·10⁻¹⁵ — **equal as rationals** to `dfr_exact` | 1.83736·10⁻⁸ (rel. diff 4.5·10⁻¹⁴ to exact) |
| median | 4.44·10⁻³³ | 7.28·10⁻¹⁵ |
| log₁₀(mean / median) | 17.60 | 6.40 |
| 99th / 99.9th percentile | 3.2·10⁻²⁰ / 7.8·10⁻¹⁷ | 2.1·10⁻⁸ / 1.3·10⁻⁶ |
| P(DFR(e) > mean) | 2.9·10⁻⁴ | 1.07·10⁻² |
| 1st percentile | 0 (keys with no failing r at all) | 4.1·10⁻²⁰ |

The mean is carried by rare keys: for η = 1 only 0.029% of keys are above the average.

## Is the Phase-12 sample consistent with the exact law?
Kolmogorov–Smirnov distance between the 1000 sampled keys of E5 and the exact law: 0.0168 (η = 1) and 0.0344 (η = 2);
the asymptotic 5% critical value is 0.043 (conservative for discrete laws). No evidence that the sample is wrong.

## The "factor about 1200" (abstract of the original manuscript)
Observed: mean / (mean of 1000 sampled keys) = 1196 (η = 1) and 4.79 (η = 2). Resampling 1000 keys 20 000 times from
the exact law (seeds 20261212, 20261213):

| | η = 1 | η = 2 |
|---|---|---|
| median of the ratio | 6366 | 4.33 |
| 5% … 95% range | 21 … 3.4·10⁵ | 0.33 … 23.8 |
| P(ratio ≥ observed) | 0.70 | 0.47 |

So the observed 1196 is a typical, not a characteristic, value: a fresh sample of 1000 keys could just as well have
given 20 or 300 000. The sample mean is unbiased, but its distribution is so skewed that it is almost always far below
the true mean. **Corrected statement for the manuscript:** "For CBD(1), m = 256, q = 257, the mean of DFR(e) exceeds its
median by 17.6 orders of magnitude and only 0.03% of keys exceed the mean; consequently the mean of 1000 sampled keys
typically underestimates the key-averaged DFR by a factor between 21 and 3.4·10⁵ (5–95% range of the exact sampling
distribution; observed 1196)."

## Scope
This is a statement about toy one-bit Regev with fixed e. It says nothing about weak keys of ML-KEM. An elevated
conditional failure probability for some keys is **not** a demonstrated vulnerability.
