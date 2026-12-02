# Rigorous numerical proofs (Phase 19)

Notation: X = r·e with law p on a finite window W (or on ℤ), S = X₁ + … + X_m, f(s) ∈ {0, ½, 1} the μ-averaged failure
weight of s mod q, DFR = Σ_s P(S = s) f(s). u = 2⁻⁵³. Code: `src/certified.py`. Assumptions A1–A5, M1–M3: `CERTIFICATION_ASSUMPTIONS.md`.
Each item separates the **mathematical property** (proved) from the **implementation claim** (relies on assumptions).

## 1. Interval convolution
*Property.* Let 0 ≤ ℓ_a ≤ a ≤ h_a and 0 ≤ ℓ_b ≤ b ≤ h_b entrywise. Then ℓ_a * ℓ_b ≤ a * b ≤ h_a * h_b entrywise.
*Proof.* (a * b)_k = Σ_i a_i b_{k−i} is a sum of products of non-negative numbers, each monotone non-decreasing in every
argument on the non-negative orthant. ∎
*Implementation.* Integer arrays; products by Kronecker substitution (A1). Kronecker correctness: with field width w bits such that
every coefficient of the product is < 2^w (w = bits(max a) + bits(max b) + bits(min len) + 1 ≥ bits of any sum of ≤ min(len) products),
packing in base 2^w is an injective ring homomorphism on these polynomials, so unpacking recovers the coefficients exactly. Tested against
schoolbook multiplication.

## 2. Powers
*Property.* For 0 ≤ ℓ ≤ p ≤ h: ℓ^{*m} ≤ p^{*m} ≤ h^{*m}. *Proof.* Induction on the binary-exponentiation schedule using §1;
every intermediate array is a convolution of arrays that are already bracketed. ∎

## 3. Scaling of integer intervals
*Property.* Represent a value v by an integer W with v = W·2^{−s}. Dropping d bits: ⌊W/2^d⌋·2^{−(s−d)} ≤ v ≤ ⌈W/2^d⌉·2^{−(s−d)}.
*Proof.* ⌊W/2^d⌋ ≤ W/2^d ≤ ⌈W/2^d⌉. ∎ `_rescale` uses `x >> d` (floor for non-negative x) and `-((-x) >> d)` (ceiling).
*Limit (Phase 18, P18-N2).* With a fixed number of bits, entries smaller than ~2^{−prec}·max are rounded to 0 (lower) or to one unit
(upper): the bracket stays valid but can become trivial. `prec="auto"` increases precision until the relative width is ≤ 10⁻¹².

## 4. Rounding of lower and upper bounds
*Property.* For a rational x, `frac_down(x)` ≤ x ≤ `frac_up(x)`. *Proof.* f = float(x) is a float; if Fraction(f) > x the next float
below f is ≤ x because there is no float strictly between them (A2); symmetric for frac_up. Underflow: frac_down of a positive x
below 2⁻¹⁰⁷⁵ is 0 ≤ x; frac_up is the smallest subnormal ≥ x. ∎ Decimal → Fraction is exact (A4).

## 5. Normalisation and truncation of the discrete Gaussian
Let ρ(x) = exp(−x²/(2σ²)), σ the exact float (M2), Z = Σ_{x∈ℤ} ρ(x), W = [−τ, τ], Z_W = Σ_W ρ, T = Z − Z_W.
*Tail lemma.* For t = τ + 1 and x ≥ t: x² ≥ t² + 2t(x − t), hence Σ_{x≥t} ρ(x) ≤ ρ(t) Σ_{j≥0} e^{−tj/σ²} = ρ(t)/(1 − e^{−t/σ²}); so
T ≤ 2ρ(t)/(1 − e^{−t/σ²}). ∎
*Brackets.* With directed operations (A4): ρ_lo(x) ≤ ρ(x) ≤ ρ_hi(x) (argument bracketed by ROUND_FLOOR/CEILING division, exp
widened by 1 ± 10^{1−p} because it is correctly rounded); Z_lo := Σ_W ρ_lo ≤ Z_W ≤ Σ_W ρ_hi =: Z_hi (FLOOR/CEILING sums); T ≤ T_hi.
Then, since Z_W ≤ Z ≤ Z_hi + T_hi:
p(x) = ρ(x)/Z ∈ [ρ_lo/(Z_hi + T_hi), ρ_hi/Z_lo] (untruncated law), p_W(x) = ρ(x)/Z_W ∈ [ρ_lo/Z_hi, ρ_hi/Z_lo] (truncated-renormalised),
and the outside mass ε_out = T/Z ≤ T_hi/Z_lo. ∎

## 6. Rounded Gaussian
P(k) = Φ((k+½)/s) − Φ((k−½)/s), computed from erfc brackets at y = (2k±1)/(2s√2) (y bracketed with directed division and a widened
√2). erfc is decreasing, so a bracket of y gives a bracket of erfc. *Series branch* (y ≤ 6): the Maclaurin series of erf is alternating
and its terms decrease monotonically once k > y²; the loop stops only after that, so the remainder is at most the first omitted term,
which is added to the allowance. *Continued-fraction branch* (y > 6): erfc(y) = e^{−y²}π^{−1/2}/K(y) with
K = y + (1/2)/(y + 1/(y + (3/2)/(y + …))); all partial numerators are positive, so consecutive truncations K_N, K_{N+1} bracket K. The
backward evaluation f_k = y + a_k/f_{k+1} has relative condition ≤ 1 per level (a_k/f_{k+1} ≤ f_k), so N levels add at most 2N
roundings; we allow 4(N+2). π is bracketed by Machin's formula with alternating-series remainders. The rounding allowances (A5) are
argued, not machine-checked.

## 7. Propagation of relative and absolute errors (float route)
*Model.* Each computed entry satisfies |ĉ − c| ≤ ε c + δ with c the exact value for the truncated-renormalised law.
*Step.* For non-negative â, b̂ with |â − a| ≤ ε_a a + δ_a and similarly for b, and n = min(len) terms per output, the computed
convolution satisfies |ĉ − c| ≤ [(1+ε_a)(1+ε_b)(1+γ_n) − 1] c + (1+γ_n)[δ_a M_b(1+ε_b) + δ_b M_a(1+ε_a) + n δ_a δ_b + n·2⁻¹⁰⁷⁵],
γ_n = nu/(1 − nu), M = upper bounds on the exact masses.
*Proof.* Expand (a + Δa)(b + Δb); bound Σ_j |Δa_i| b_j ≤ δ_a Σ b̂-ish ≤ δ_a M_b(1+ε_b) etc.; the floating-point sum of n non-negative
products is within γ_n of the exact sum of the computed products (standard, any order, A3); each product may additionally underflow by
at most 2⁻¹⁰⁷⁵ (A2). ∎ All quantities ε, δ, M, γ are carried as exact rationals (P18-01), so the recurrence is evaluated without rounding.
Squaring doubles ε to first order; hence ε after binary exponentiation is O(m·n·u), not O(log m·u) (P13-07).

## 8. DFR from interval distributions
DFR = Σ_s P(S=s) f(s) with f ≥ 0 is monotone in the law of S; with §1–3, Σ ℓ_s f(s) ≤ DFR_W ≤ Σ h_s f(s) where DFR_W uses the
window part of the law. For the untruncated law, DFR = E[f; all e_i ∈ W] + E[f; some e_i ∉ W] with the first term in
[Σ ℓ f, Σ h f] (sub-probability brackets) and 0 ≤ second ≤ P(some e_i ∉ W) ≤ m ε_out (union bound). ∎
For the float route: DFR_true ∈ DFR_W ± m ε_out (total variation between product measures of the law and its conditioning on W). ∎

## 9. Underflow and subnormals
Float route: product underflow ≤ 2⁻¹⁰⁷⁵ per product (charged in §7), subnormal addition is exact, multiplication by ½ of a subnormal
may lose 2⁻¹⁰⁷⁵ (charged). Integer route: no underflow (§3 limit instead). Output: §4. log10 values of extreme rationals:
`log10_bracket` uses decimal ln of numerator and denominator (A4), widened and divided with directed rounding.

## 10. Analytic upper bounds
*Hoeffding* (laws on [−B, B], mean 0): P(S ≥ a) ≤ exp(−a²/(2mB²)) for X with range of length 2B — stated here as the project uses it
(Hoeffding's inequality gives exp(−2a²/(m(2B)²)) = exp(−a²/(2mB²))). *Chernoff:* P(S ≥ a) ≤ exp(mK(θ) − θa) for every θ ≥ 0 (Markov
applied to e^{θS}); for θ < 0 the inequality does not follow (P18-04). *Two-sided event:* the failure set is contained in the union
of four half-lines (Corollary 3.7), so DFR ≤ ½[T(b₀+1) + T(a₀+1)] + ½[T(⌊c/2⌋+1) + T(⌊h/2⌋+1)], using symmetry of S for left tails.
*Implementation:* `log_chernoff_certified` evaluates an upper bound of mK(θ) − θa with directed rounding for exact laws; the union
is combined with upward-widened decimal exp/ln (`phase18_23/certify_bounds.py`).
