# Theorem-by-theorem audit (Phase 29.2)

Statements as in `manuscript/derivations_phase29_2.tex` (identical to Phase 29.1 for §A). "Proof check" = re-derived by the AI
that wrote the proof; **no human has checked any proof; nothing is formally verified** (no proof assistant available).
Counterexample searches: `phase29_2/p24_rerun.log` (re-run of the Phase-24 search, 21 checks, 42.9 s; identical to Phase 24),
`tests/test_phase29_1_threshold_remark.py`, `tests/test_phase29_1_independent.py`, `tests/test_phase29_2_rigorous.py`.
Notation: h = ⌊q/2⌋, c = q − h, a₀ = ⌈c/2⌉ − 1, b₀ = ⌈h/2⌉ − 1, M* = ⌊(q−2)/4⌋, S = Σ rᵢeᵢ, f(s) = ½[s ∉ C₀] + ½[s + h ∈ C₀].

## A. Mathematical statements

### Def. 1 — decoder (ties → 1)
* Statement: Dec(d) = 0 iff |d|_q < |d − h|_q. Assumptions: q ≥ 4. Boundary: ties decoded as 1; the ties → 0 variant is checked separately.
* Implementation: `lwe.decode`; second implementation `REFERENCE_V2/ref2.dec` (distance by scanning multiples of q). Agreement: all
  residues for q = 4…2000 (1997 moduli). Status: **definition, implementation verified computationally**.

### Lemma 2 — decoding region C₀ = {−a₀, …, b₀}
* Assumptions: q ≥ 4, ties → 1 (ties → 0: (k,k),(k,k),(k,k),(k+1,k) for q = 4k + r, r = 0…3).
* Proof check: representative x ∈ [−c+1, h]; compare distances to 0 and to h; uses h − c ∈ {0, −1}. Re-derived; correct.
* Counterexample search: q = 4…2000, both tie rules — 0 violations. Boundary: q = 4, 5 (M* = 0); asymmetry exactly when q ≡ 1 (mod 4).
* Implementation: `lwe.correct_region_bounds`. Status: **proof re-checked; exhaustive to q = 2000.**

### Theorem 3 — noise identity d − μh ≡ ⟨r, e⟩ (mod q)
* Assumptions: Regev encryption as defined; arithmetic mod q. Proof: substitute b = As + e; ring identity. Correct.
* Evidence: end-to-end Monte Carlo E10 (earlier phases). Status: **proof re-checked.**

### Theorem 4 — perfect-correctness threshold
* (a) supp χ ⊆ [−B, B] and mB ≤ M* ⇒ DFR = 0 — any law (asymmetric, sparse, degenerate allowed).
* (b) χ(k) > 0 for all |k| ≤ B and mB ≥ M* + 1 ⇒ DFR ≥ ½P(S = M* + 1) > 0.
* Remark (corrected in Phase 24/29.1): +(M*+1) attainable ⇒ DFR > 0; −(M*+1) attainable ⇒ DFR > 0 only for q ≢ 1 (mod 4).
* Proof check: (a) two inequalities a₀ + b₀ + 1 ≤ c and h ≥ 2b₀ + 1 per residue class; (b) b₀ + 1 = M* + 1 ∉ C₀. Correct.
* Counterexamples: (b) fails without full support ({−4, 0, 4}, q = 4); remark with "−" fails for q ≡ 1 (mod 4) ({−1, 0}, m = 1, q = 5;
  6 cases in the search, all q ≡ 1 mod 4). Searches: (a) 1126, (b) 288, "+" remark 566, `perfectly_correct` vs brute force 1850 — 0 violations.
* Implementation: `lwe.perfectly_correct` (exact reachability), `lwe.perfect_correctness_bound`; docstring corrected in 29.1.
* Status: **(a), (b) and corrected remark: proof re-checked, computationally verified on the stated ranges.** Ties → 0 threshold:
  checked for q ≤ 4000 only, not proved.

### Theorem 5 — exact formula DFR = ½P(S ∉ C₀) + ½P(S + h ∈ C₀)
* Assumptions: r, e, μ independent, μ uniform; any law. Proof: condition on μ. Correct.
* Checks: 238 cases incl. asymmetric laws (Phase-24 search) + 648 brute-force comparisons q = 4…30, m = 1…3, 8 laws (29.1) — 0 differences.
* Implementation: `exact_probability.dfr_exact`. Status: **verified (proof + exhaustive small cases).**

### Lemma 6 — moments of X = r·e and of S
* Assumptions: **E χ = 0 and σ² > 0** (symmetry sufficient, not necessary). Var X = σ²/2, kurt X = 2 kurt χ, excess(S) = (kurt X − 3)/m.
* Counterexample outside hypothesis: χ uniform on {0, 1}: Var X = 3/16 ≠ 1/8. δ₀ excluded (σ = 0).
* Status: **proof re-checked; hypothesis sharpened (Phase 24).**

### Lemma 7 — per-key structure
* DFR(e) depends only on T = Σeᵢ and the multiset {|eᵢ|}: S has the law of T/2 + ½Σεᵢ|eᵢ| (εᵢ = ±1 uniform). Any law.
* Proof check: rᵢ = (1 + εᵢ)/2; εᵢeᵢ has the law of εᵢ|eᵢ|. Correct. Not minimal (counterexample CBD(2), m = 5, q = 11).
* Checks: 72 (law, q) groups incl. asymmetric laws — 0 violations. Implementation: `perkey.perkey_law` (enumeration needs symmetric
  finite laws; documented); zero test now also exact by bit sets (`phase29_1/perkey_certify.py`, 0 mismatches over all classes).
* Status: **verified.**

### Proposition 8 — reflection for even q
* q even ⇒ f(−s) = f(s), DFR(−e) = DFR(e). Proof: C₀ symmetric and h ≡ −h. Correct.
* Checks: 4148 keys even q — 0 violations; odd q: 158 counterexamples (smallest q = 5, e = (−1, −1, −1)). Status: **verified; odd case false as stated.**

### Proposition 9 — per-key moments mod q and zero condition
* E[DFR(e)^k] = E[∏ f(S⁽ʲ⁾)] with independent r⁽ʲ⁾ sharing e; cost O(m q^k 2^k |supp|). Zero condition:
  max(Σ_{eᵢ>0} eᵢ, Σ_{eᵢ<0}|eᵢ|) ≤ M* ⇒ DFR(e) = 0 (sufficient, not necessary).
* Checks: k = 1, 2 vs brute force (16 cases), zero condition 6666 keys — 0 violations. Implementation: `perkey.moments_modq` (k = 2,
  float64 — numerical, not certified). Status: **proof re-checked; implementation numerical.**

### Proposition 10 — importance sampling with the ±θ mixture
* Assumptions: **law of X symmetric, finite support**, θ real. Weight e^{mK(θ)}/cosh(θS) = dP/dQ; unbiased, finite variance.
* Counterexample outside hypothesis: {0, 1}: expectation 0.632 vs DFR 0.469. Checks: exact 60-digit expectations for symmetric laws.
* Status: **verified; symmetry necessary.**

### Proposition 11 — analytic upper bounds
* Union bound over four half-lines; Hoeffding (mean 0, |X| ≤ B); Chernoff θ ≥ 0. Containment proved for all q (smallest positive s with
  s + h ∈ C₀ is c − a₀ = ⌊c/2⌋ + 1, largest negative is b₀ − h = −⌊h/2⌋ − 1). Checks: containment and attainment q = 4…2000.
* Certified Chernoff bounds (exact laws): 93/93 valid (use decimal exp — assumption A4). Status: **verified.**

## B. Numerical-certification statements (new or re-audited in Phase 29.2)

| ID | Statement | Assumptions | Proof | Tests / counterexample search | Implementation | Status |
|---|---|---|---|---|---|---|
| N1 | outward dyadic rounding rd ≤ x ≤ ru, width ≤ 2^{1−p}\|x\| | A1 | `A5_RIGOROUS_PROOF.md` §1 | 3000 random `_ilog2`, 7500 rd/ru (5 precisions incl. p = 1) | `rigorous_interval.rd/ru` | proved; tested |
| N2 | interval +, −, ×, ÷ contain all pointwise results | A1 | §1 (corner argument) | 1600 random interval pairs incl. mixed signs; 0 ∈ divisor rejected | `I` | proved; tested |
| N3 | exp(−a) enclosure | A1 | §2 | 12 adversarial arguments up to 2.5·10⁵ with 173-digit fractions; exact-rational enclosures for 15 random a ≤ 60; early-termination and zero-guard-bit hooks | `exp_neg_point` | proved; tested |
| N4 | π, √ enclosures | A1 | §3 | reference π (Gauss formula, 400 digits); 300 random √ | `pi_interval`, `sqrt_interval` | proved; tested |
| N5 | erfc series branch (y ≤ 8) | A1 | §4 | 18 adversarial y incl. 1e−30, 7.999999, 8, 8.000001 | `erfc_interval` | proved; tested |
| N6 | erfc continued-fraction branch (y > 8) | A1 + DLMF 7.18.7 | §5 (no convergence theorem needed) | audit arguments 20…500 with 170-digit fractions; y = 1000.5 | `erfc_interval` | proved (modulo the cited recurrence); tested |
| N7 | D_{ℤ,σ} and rounded-Gaussian pmf brackets | A1 | §7 (geometric tail bound; erfc monotone) | 7 widths × both kinds vs Phase-18 brackets (overlap) and vs independent 520-digit references; inverted-bracket guard | `dgauss_bracket`, `rgauss_bracket` | proved; tested |
| N8 | ln / log10 enclosure | A1 | §6 | log10(10^k) for k = −700…300; ln∘exp consistency | `ln_interval`, `log10_interval` | proved; tested |
| N9 | interval DFR certificate: [Σℓf, Σhf + m ε_out] ∋ DFR | A1 (+ N7) | `RIGOROUS_NUMERICAL_PROOFS.md` §6 | 405 configurations vs exact rationals (29.1) | `interval_dfr` | proved; tested |
| N10 | float route: DFR ∈ [V − abs_round − mε_out, V + abs_round + mε_out] | A1–A3 | same §7; lower term fixed in 29.1 (N1 of 29.1) | 405 configurations | `float_dfr_certified` | proved under A2–A3 |
| N11 | per-key P0 bounds | A1–A3 (28 configs) / A1 (28 exact) | `PERKEY_CERTIFICATION_REPORT.md` | brute force 9 configs; 3 large configs where float sums are inexact | `phase29_1/perkey_certify.py` | proved under stated assumptions |
| N12 (old) | Phase-18 erfc bracket with heuristic allowance (A5) | A4, A5 | none (heuristic) | **counterexample**: y = 500.1234567890…, prec = 120: true value 3.0·10⁻¹⁵⁵ (relative) below the lower bound | `_erfc_bracket_phase18` | **false in general**; replaced |

Mutation testing of N1–N8 (`phase29_2/mutation_results.json`): 16 mutants, 14 killed. Survivors: (i) argument reduction to t ≤ 2
instead of ½ — an equivalent mutant (the alternating-series bound still holds because the code stops only long after the terms start
to decrease; the proof's t ≤ ½ is sufficient, not necessary); (ii) rounding the upper end of a squaring down — a real defect whose
effect (≤ 1 unit in the last place per squaring) is masked by the outward rounding of the preceding series sum in every tested case.
For (ii) correctness rests on the proof, not on the tests.

## C. Summary
No proved statement had to be withdrawn in Phase 29.2. One numerical routine (Phase-18 erfc bracket) was shown to be invalid in
general and replaced by a proved one; all certificates recomputed with the new routine have identical float bounds
(`RECERTIFICATION_COMPARISON.csv`).
