# AUTHOR GUIDE (English) — version 0.2 (Phase 16, 1 December 2026)

> v0.2 corrects v0.1 (`education/AUTHOR_GUIDE_EN.md`, kept unchanged) after the external audit (Phase 13).
> Changes: kurtosis argument withdrawn; decoding-region asymmetry only for q ≡ 1 (mod 4); four (not three) of seven
> hypotheses refuted or partial; saddlepoint section rewritten (hybrid vs CC1/CC2); numbers updated to 131 configurations;
> new section 10 on what changed and what you must check yourself.


Written by the AI assistant for Mykyta Uzkykh. Goal: after working through this guide you should be able to explain
every part of the project **without AI help**. Mark each section ✅ only when you can redo it on paper.

---

## 1. LWE in plain words
Imagine you know many equations like `3·s₁ + 5·s₂ ≈ 7 (mod 17)`. Each one is off by a small error (−1, 0 or +1).
Without errors you would solve the system with Gaussian elimination in a second. With errors, every elimination step
*adds up* errors until they are as big as the numbers themselves, and nothing useful is left. That is the **Learning
with Errors** problem: recover the secret s (or just tell the equations apart from random numbers) when small noise is
added. It is believed to be hard even for quantum computers, so it underlies post-quantum cryptography such as ML-KEM.

**Encryption idea (Regev).** The public key is the noisy system (A, b = As + e). To send one bit you add up a random
selection of the equations (the random 0/1 vector r) and add half of q if the bit is 1. The receiver, who knows s,
removes the "A·s part" and is left with `(sum of the selected errors) + bit·q/2`. If the summed error is small, the
receiver sees a number near 0 (bit 0) or near q/2 (bit 1). If the summed error is too big, he guesses wrong — a
**decryption failure**. Your project measures *how often* this happens, exactly.

## 2. The algorithms, one by one
| Algorithm | What it does | Key formula / idea | File |
|---|---|---|---|
| KeyGen / Enc / Dec | Regev's scheme | d = v − ⟨u,s⟩ ≡ ⟨r,e⟩ + μ⌊q/2⌋ | `src/lwe.py` |
| Decoder | decides 0 or 1 | 0 if and only if d is strictly closer to 0 than to ⌊q/2⌋ on the circle Z_q; ties → 1 | `lwe.decode` |
| Exact DFR | exact probability | law of S = Σ rᵢeᵢ = m-fold convolution of X = r·e; then add the probabilities of failing values | `exact_probability.dfr_exact` |
| Binary exponentiation | fast convolution power | P^m computed as P², P⁴, … (like fast powering of numbers) | `sum_distribution_exact` |
| Per-key DFR | probability for one fixed key | subset-sum dynamic programming: add one eᵢ at a time with probability ½ | `dfr_fixed_key_*` |
| Normal approx. | Gaussian with the same variance | P(S ≥ a) ≈ 1 − Φ(a/σ) (or (a − ½)/σ with continuity correction) | `analytical_bounds` |
| Saddlepoint (Lugannani–Rice) | refined tail approximation | uses the CGF K(θ) = log E e^{θX}; solve K′(θ̂) = a/m | same |
| Hoeffding | upper bound | exp(−a²/(2mB²)) — uses only the range [−B, B] | same |
| Chernoff | best exponential upper bound | min over θ of exp(mK(θ) − θa) | same |
| Monte Carlo | simulation | repeat "fresh key, fresh r, random bit, decrypt"; count failures | `monte_carlo.py` |
| Importance sampling | simulation of rare events | sample from a "tilted" law that fails often, re-weight by the likelihood ratio | `rare_event.py` |
| Wilson / Clopper–Pearson | confidence intervals | intervals for a proportion k/N | `statistics.py` |
| NTT | fast polynomial multiplication | evaluate at roots of unity, multiply pointwise, interpolate back | `ntt.py` |

## 3. The proofs, step by step
**Lemma 3.3 (decoding region).** Take q = 17, so h = 8 and c = 9. Draw 0…16 on a circle.
1. For x between 0 and 8, the distance to 0 is x and the distance to 8 is 8 − x. Decode 0 ⇔ x < 8 − x ⇔ x ≤ 3.
2. For x between −8 and −1 (that is, 9…16), the distance to 0 is −x. The shortest way to 8 goes "around": x + 9.
   Decode 0 ⇔ −x < x + 9 ⇔ x ≥ −4.
3. So C₀ = {−4, …, 3} — **not symmetric!** Check it on the circle in Figure 10 (right panel).

*Exercise:* repeat for q = 16 and q = 18.

**Theorem 3.4 (noise identity).** Substitute b = As + e into v and subtract ⟨u, s⟩ = ⟨Aᵀr, s⟩ = ⟨r, As⟩. The As
parts cancel, leaving ⟨r, e⟩ + μ⌊q/2⌋. *Consequence:* n, A and s do not matter for correctness at all.

**Theorem 3.5 (threshold).** If every |eᵢ| ≤ B, then |S| ≤ mB.
- For μ = 0 we need S ∈ C₀, which is guaranteed if mB ≤ b₀ = ⌈h/2⌉ − 1.
- For μ = 1 we need S + h ∉ C₀. Show that S + h lies between b₀ + 1 and q − a₀ − 1.
- Then check ⌈⌊q/2⌋/2⌉ − 1 = ⌊(q − 2)/4⌋ in the four cases q mod 4.

Example: q = 257 gives M* = 63; CBD(2) has B = 2, so m ≤ 31 means no failure is possible.

**Theorem 3.6 (exact formula).** Condition on μ: half of the time μ = 0 (fail if S ∉ C₀), half of the time μ = 1
(fail if S + h ∈ C₀). S is a sum of independent copies of X = r·e, so its law is a convolution.

**Lemma 3.8 (kurtosis).** E[r^k] = ½. So Var(X) = σ²/2 and E X⁴ = E e⁴/2, which gives kurt X = (E e⁴/2)/(σ⁴/4) = 2 kurt e.
Since kurt(CBD) = 3 − 1/η > 1.5, X has kurtosis > 3. **Careful (corrected in v0.2):** this does *not* prove that the
normal approximation underestimates the DFR. Counterexample: CBD(1), m = 128, threshold t = 128: the normal tail is
10^2.66 times *larger* than the exact one, because the exact law stops at mB. In our E5 data the normal approximation is
below the exact value at all 131 points, but that is an observation, not a consequence of kurtosis.

**Proposition 3.11 (importance sampling).** If we sample from Q instead of P, then E_P[f] = E_Q[f · P/Q]. For tilted
laws, P/Q = e^{mK(θ)}/cosh(θS) ≤ e^{mK(θ)}, so the weights are bounded and the estimator is unbiased.

## 4. Statistical methods
- **Why not "failures/trials ± 2·SE"?** The Wald interval behaves badly for small proportions [BCD2001]. Wilson's
  interval is better; Clopper–Pearson is exact but conservative.
- **Zero failures** in N trials do *not* mean DFR = 0. With 95 % confidence, DFR ≤ 1 − 0.05^{1/N} ≈ 3/N (the "rule of three").
- **Independence.** Trials are independent only if each uses a fresh key. Many encryptions under one key estimate
  that key's DFR, not the average.
- **Sample size.** To get ±10 % relative precision you need about 400 failures, i.e. N ≈ 400/p trials.
- **Holm correction.** With 89 tests, a few p < 0.05 are expected by chance. Holm controls the chance of *any* false
  rejection. One test (E3b, q = 3079) was rejected; the diagnostic showed it was a fluke.
- **Bootstrap.** Resample the 1000 keys with replacement 2000 times to get an interval for the coefficient of variation.
- **Coverage test.** 379 of 400 IS intervals contained the true value. Compared with 95 % expected, p = 0.82, so this is fine.

## 5. How to read each figure
1. **fig01:** DFR rises with noise variance; CBD and discrete Gaussian are almost the same; MC error bars hit the exact line.
2. **fig02 left:** for m ≤ 31 the DFR is exactly 0 (triangles), then it jumps to 10⁻⁴⁹ and rises. **Right:** with
   m tied to n, larger n means larger m, so a larger DFR.
3. **fig03 left:** fixed noise, larger q means the DFR collapses (down to 10⁻⁶⁹⁰). **Right:** if the noise grows with
   q, the DFR stays constant at 1.84·10⁻³.
4. **fig04:** at equal variance, uniform noise fails least and the Gaussian most (except in the bulk); discrete and
   rounded Gaussians nearly coincide.
5. **fig05:** every MC point lies on the diagonal within its error bar (one exception explained by D1).
6. **fig06 left:** the normal approximation is always below 0 (it underestimates), extremely so near the threshold;
   the saddlepoint is near 0. **Right:** Hoeffding is far too pessimistic; Chernoff is tight.
7. **fig07:** IS reduces variance by 10³–10¹⁴; coverage is near 95 % in every configuration.
8. **fig08–09:** schoolbook time grows like n², NTT like n log n; the NTT wins from n ≈ 64–128.
9. **fig10:** an illustration of rounding to the nearest lattice point; skewed bases make errors more likely; the
   right panel shows the exact decoding regions on Z₁₇.
10. **fig11:** most keys are much better than average; a few weak keys dominate the average DFR.

## 6. What the results mean (your 1-minute summary)
"I computed exactly how often a simple lattice-based encryption fails, for small parameters, and used that as the
truth to test the shortcuts people use. The saddlepoint shortcut with the standard continuity corrections is within 10% at all
131 points; the normal shortcut can be wrong by about 200 orders of magnitude right above the threshold. Importance sampling works
and is unbiased. Failures are dominated by a few bad keys. Four of my seven predictions were wrong or only partly
right, and I report that. All of this is for toy parameters, not for ML-KEM."

## 7. Fifty likely jury questions with answers
1. **What is LWE?** Solving linear equations mod q when each equation has a small random error; believed hard, even for quantum computers.
2. **Why is LWE important?** It underlies post-quantum standards such as ML-KEM (FIPS 203).
3. **What is a decryption failure?** The receiver decodes the wrong bit because the accumulated noise is too large.
4. **Why do failures matter for security?** The DFR appears in the security bound of the Fujisaki–Okamoto transform, and failures can leak the key.
5. **What is your research question?** How accurate are standard DFR estimates, compared with exact values, at small parameters, and where do they fail?
6. **Is this new cryptography?** No. It is a methodological study with exact ground truth.
7. **Which scheme did you use and why?** Regev's original one-bit scheme, because its DFR can be computed exactly.
8. **What is S?** The accumulated noise ⟨r, e⟩, the sum of the errors of the randomly selected samples.
9. **Why doesn't the DFR depend on n?** Because d − μh = ⟨r, e⟩: the terms with A and s cancel exactly.
10. **Then what did your dimension experiment show?** That n matters only through the rule linking m to n.
11. **What is the perfect-correctness threshold?** If mB ≤ ⌊(q − 2)/4⌋, decryption can never fail.
12. **Is the decoding region asymmetric for odd q?** Only for q ≡ 1 (mod 4). For q = 4k + 1 we get a₀ = k, b₀ = k − 1; for q ≡ 3 (mod 4), e.g. q = 7, it is symmetric (a₀ = b₀ = 1). (v0.1 said "for odd q", which was wrong.)
13. **How did you compute the exact DFR?** Convolution of the law of X = r·e with itself m times, in exact integer/rational arithmetic.
14. **Why exact rational arithmetic?** Floating point cannot represent 10⁻⁶⁹⁰, and rounding errors could dominate tiny tails.
15. **And for Gaussian noise?** Float64 with proved bounds for truncation and rounding.
16. **What is a discrete Gaussian?** A law on the integers with P(x) ∝ exp(−x²/2σ²).
17. **How is it different from a rounded Gaussian?** A rounded Gaussian rounds a continuous normal value. These are different laws; at width 1 the variances are 1.000 vs 1.083.
18. **What is the centred binomial distribution?** The difference of two sums of η coin flips; used in ML-KEM because it is easy to sample.
19. **What is kurtosis and why does it matter?** A measure of tail heaviness. The random subset doubles it, so S has heavier tails than a normal law.
20. **What did you find about the normal approximation?** It always underestimates, by up to 10 orders of magnitude just above the threshold.
21. **What is the saddlepoint approximation?** A refined approximation built from the cumulant generating function (Lugannani–Rice).
22. **How good was it?** The variant in my first draft (a hybrid, mislabelled as the first continuity correction) was within 10% at 93.1% of 131 points and wrong by a factor 5 at the worst point. Daniels' standard corrections CC1 and CC2 are within 10% (at most 8.4% and 8.7%) at all 131 points.
23. **What is the Hoeffding bound and why is it bad here?** It uses only the range of the noise, not its variance, so it is off by up to 635 orders of magnitude (158 in v0.1, before two underflowed configurations were restored).
24. **And Chernoff?** It uses the exact CGF and was never more than about 41 times too large.
25. **What is Monte Carlo?** Repeating random encryptions and counting failures.
26. **Why can't Monte Carlo confirm 2⁻¹²⁸?** You would need about 400·2¹²⁸ trials.
27. **How did you choose sample sizes?** In advance: about 400/p trials for about 10 % relative precision.
28. **What is a Wilson interval?** A confidence interval for a proportion with good coverage even for small p.
29. **What if you observe zero failures?** Report the upper bound 1 − 0.05^{1/N} ≈ 3/N, never "zero".
30. **Why a fresh key per trial?** Trials under one key are dependent with respect to the average DFR.
31. **What is importance sampling?** Sampling from a law where failures are common and correcting by weights.
32. **Why a mixture of +θ and −θ?** Failures happen on both sides (S too large or too small).
33. **How do you know IS was correct?** 379/400 intervals covered the exact value (expected 95 %).
34. **What is per-key DFR?** The failure probability for one fixed key, averaged only over the encryption randomness.
35. **What did you find?** Most keys are much better than average; rare weak keys dominate the average.
36. **What is a pre-registered hypothesis?** A prediction written down and frozen before the experiments.
37. **Which hypotheses failed?** H3 (saddlepoint accuracy near the threshold) and H5 (ordering in the bulk); H1 and H4 were only partly supported — four of seven in total.
38. **Why report failed hypotheses?** Hiding them would bias the science; negative results are informative.
39. **What was the E3b anomaly?** One MC run disagreed at p = 0.0004. Fresh runs and an independent recomputation confirmed the exact value: a statistical fluke.
40. **How did you verify the code?** 76 tests, comparison with brute-force enumeration, exhaustive checks, 96.5 % coverage, mutation testing.
41. **What is mutation testing?** Deliberately inserting bugs to see whether the tests catch them. It found 4 gaps, which were then fixed.
42. **What is the NTT?** The FFT over Z_q; it multiplies polynomials in O(n log n).
43. **Why can't ML-KEM use a full NTT of length 256?** q = 3329 has no 512-th root of unity (512 does not divide 3328), so the transform stops at 128 quadratic factors.
44. **Is your NTT FIPS 203-compliant?** No claim: it was checked only against schoolbook multiplication.
45. **What is Module-LWE?** LWE with vectors of polynomials; ML-KEM is based on it.
46. **Do your results apply to ML-KEM?** Not numerically: its noise has a different structure. They apply as methodology.
47. **What was the role of AI?** It wrote most code and text and ran the experiments; I defined the project and must verify it. All of this is logged.
48. **What would you do next?** Repeat the benchmark for an LP/Kyber-style noise structure, and compute the exact distribution of per-key DFR.
49. **What is the main limitation?** Toy parameters and one scheme; no independent human review yet.
50. **What did you personally learn?** *(Answer yourself — this is the question juries care about most.)*

## 8. Questions you must learn to answer yourself (no AI)
- Re-derive C₀ for q = 16, 17, 18 by hand.
- Compute the exact DFR for m = 2, CBD(1), q = 7 by hand and compare with `ep.dfr_exact(nd.cbd(1), 2, 7)`.
- Explain why the IS weight is e^{mK(θ)}/cosh(θS) (write out the product of tilted probabilities).
- Explain Figure 6 to a classmate in 2 minutes.
- Explain what a 95 % confidence interval does *and does not* mean.
- Explain why 1000 keys are not enough for η = 1.

## 9. Reading plan (≈ 6 weeks)
| Week | Read | Goal |
|---|---|---|
| 1 | Regev, *The LWE problem* (survey) §1–3 | Definitions, intuition |
| 2 | Regev 2009, Section 5 (the cryptosystem) | Recognise our scheme and its correctness argument |
| 3 | Brown–Cai–DasGupta 2001 (first 6 pages); Wikipedia: rule of three | Confidence intervals |
| 4 | Peikert, *A Decade of Lattice Cryptography* §4.2, §5.2 | LWE encryption landscape |
| 5 | FIPS 203 §§ 2–4 (overview, NTT) | ML-KEM structure; incomplete NTT |
| 6 | Full texts of CK2026 and FWZ2022 | Compare with your contribution (audit item C2) |


---

## 10. What changed after the audit, and what you must check yourself (v0.2)

1. **Error bound.** The old float bound had no valid proof. Be able to explain why squaring an array *doubles* its
   relative error, and why interval arithmetic with floor/ceil gives a guaranteed bracket (the DFR is a sum of products
   of non-negative pmf values, so smaller inputs give a smaller result).
2. **Underflow.** 10^−358 is a real probability but float64 stores it as 0. Two configurations were silently lost this way.
   Explain what a logarithm-domain computation is.
3. **Continuity corrections.** For an integer-valued S, P(S ≥ a) needs a correction. Learn the two standard ones (CC1, CC2)
   from Butler (2007), §1.2 — this book was *not* read in this project, so reading it is your task.
4. **Per-key lemma.** Write r = (1 + ε)/2 and derive S = T/2 + ½Σεᵢ|eᵢ| yourself. Then explain why the mean of 1000 keys is
   a poor estimator of the average DFR (median ratio 6366, 5–95% range 21 … 340 000).
5. **E3b q = 3079.** One Monte Carlo test was rejected. Explain why one rejection among 89 tests is expected about 5% of the
   time under Holm's procedure, and what evidence (certified value, three generators) supports a false alarm.
6. **Papers you must read in full before submitting:** CK2026, WWJ2024, Zhou2026, Xiao2026, Cam2026 (see
   `PHASE14_LITERATURE_REVIEW.md`). The AI could only read their abstracts.
7. **Nothing here has been checked by a human expert.** Do not say otherwise.
