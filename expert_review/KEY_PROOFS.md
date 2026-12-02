# Key proofs (short form; full versions in the manuscript and `RIGOROUS_NUMERICAL_PROOFS.md`)

**Setting.** One-bit Regev: d − μh ≡ S := Σᵢ rᵢeᵢ (mod q), h = ⌊q/2⌋, r uniform on {0,1}^m, μ uniform, ties decoded as 1.
f(s) = ½[s ∉ C₀] + ½[s + h ∈ C₀] (mod q), DFR = E f(S).

1. **Decoding region.** C₀ = {−a₀,…,b₀}, a₀ = ⌈c/2⌉ − 1, b₀ = ⌈h/2⌉ − 1, c = q − h. For q = 4k + r: (a₀, b₀) = (k−1, k−1), (k, k−1), (k, k), (k, k)
   for r = 0, 1, 2, 3. *Proof:* compare |x| with |x − h| on the representative interval. Checked for q ≤ 10⁴, both tie conventions.
2. **Threshold.** supp χ ⊆ [−B, B] and mB ≤ M* = ⌊(q−2)/4⌋ ⇒ DFR = 0; if additionally χ(k) > 0 for |k| ≤ B and mB > M*, then
   DFR ≥ ½P(S = M*+1) > 0. The support assumption is necessary ({−4, 0, 4}, q = 4).
3. **Per-key structure.** rᵢ = (1+εᵢ)/2 ⇒ S = T/2 + ½Σεᵢeᵢ and εᵢeᵢ =ᵈ εᵢ|eᵢ| ⇒ DFR(e) depends only on (T, histogram of |eᵢ|).
   Sufficient, not minimal.
4. **Reflection.** q even ⇒ f(−s) = f(s) ⇒ DFR(−e) = DFR(e); false for odd q.
5. **Moments.** E_e[DFR(e)^k] = E[∏ⱼ f(S⁽ʲ⁾)] for independent r⁽ʲ⁾ sharing e; computable by an m-step recursion on ℤ_q^k.
6. **Interval soundness.** DFR is a sum of products of non-negative pmf values times f ≥ 0 ⇒ monotone in the pmf; floor/ceil
   rescaling preserves the order; truncated support adds ≤ m·ε_out to the upper bound.
