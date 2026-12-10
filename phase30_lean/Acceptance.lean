/- Acceptance module (Phase 30.23). Every main theorem is restated here verbatim as the type of an `example`; the file
   only elaborates if each library theorem has exactly this statement (up to definitional unfolding of notation).
   The axioms of every project constant are checked separately by scripts/AxiomAudit.lean (environment based).
   Run: lake env lean Acceptance.lean -/
import Phase30Formal

open Phase30

-- Lemma 1 (step form), T1-M and its corollaries (46ce23d)
example : ∀ (q s : Int), 4 ≤ q → -h q ≤ s → s ≤ h q →
    f2 q s = (if -L q < s ∧ s < L q then 0 else if s = L q then a2p q else if s = -L q then a2m q else 2) :=
  @step_form
example : ∀ (q : Int), 4 ≤ q → ∀ (e : List Int),
    (∃ b : List Bool, b.length = e.length ∧ 0 < f2 q (maskSum e b)) ↔ (L q ≤ U q e ∨ Lm q ≤ V q e) := @T1M_core
example : ∀ (q : Int), 4 ≤ q → ∀ (a b : Nat), 0 < a → a < b → ∀ (e : List Int),
    0 < DFRnum q a b e ↔ (L q ≤ U q e ∨ Lm q ≤ V q e) := @T1M
example : ∀ (q B : Int), 4 ≤ q → B ≤ h q → ∀ (e : List Int), (∀ x ∈ e, -B ≤ x ∧ x ≤ B) →
    ((∃ b : List Bool, b.length = e.length ∧ 0 < f2 q (maskSum e b)) ↔ (L q ≤ posSum e ∨ Lm q ≤ negSum e)) :=
  @T1M_small_entries
example : ∀ (q B : Int), 4 ≤ q → B ≤ h q → ∀ (a b : Nat), 0 < a → a < b → ∀ (e : List Int),
    (∀ x ∈ e, -B ≤ x ∧ x ≤ B) → (0 < DFRnum q a b e ↔ (L q ≤ posSum e ∨ Lm q ≤ negSum e)) := @T1M_small
example : ¬ (∃ b : List Bool, b.length = [(4 : Int)].length ∧ 0 < f2 4 (maskSum [4] b)) ∧ L 4 ≤ posSum [4] :=
  counterexample_q4
example : ∀ (q : Int), 4 ≤ q → ∀ (a b : Nat), 0 < a → a < b → ∀ (keys : List (Nat × List Int)),
    mass (fun e => decide (0 < DFRnum q a b e)) keys + mass (fun e => decide (L q ≤ U q e ∧ Lm q ≤ V q e)) keys
      = mass (fun e => decide (L q ≤ U q e)) keys + mass (fun e => decide (Lm q ≤ V q e)) keys := @inclusion_exclusion
example : ∀ (q B : Int), 4 ≤ q → B ≤ h q → ∀ (a b : Nat), 0 < a → a < b → ∀ (e : List Int),
    (∀ x ∈ e, -B ≤ x ∧ x ≤ B) → e.length * B < L q → DFRnum q a b e = 0 := @threshold_zero
example : ∀ (q B : Int), 4 ≤ q → 0 ≤ B → B ≤ h q → ∀ (a b : Nat), 0 < a → a < b → ∀ (m : Nat),
    L q ≤ m * B → 0 < DFRnum q a b (List.replicate m B) := @threshold_attained

-- Exact P0, numerator form (3add1e6)
example : ∀ (q : Int), 4 ≤ q → ∀ (a b : Nat), 0 < a → a < b → ∀ (d : List (Nat × Int)) (m : Nat),
    P0num q a b d m = rect (coef q d m) (L q).toNat (Lm q).toNat := @exact_P0_num
example : ∀ (q : Int), 4 ≤ q → ∀ (a b : Nat), 0 < a → a < b → ∀ (d : List (Nat × Int)) (m : Nat),
    P0num q a b d m = rect (tcoef q d (L q).toNat (Lm q).toNat m) (L q).toNat (Lm q).toNat := @exact_P0_trunc
example : ∀ (q : Int) (d : List (Nat × Int)) (m : Nat) (u v : Nat), coef q d m u v = sumK (keys d m) (indUV q u v) :=
  @coef_spec
example : ∀ (q : Int) (d : List (Nat × Int)) (A B m : Nat) (u v : Nat), u < A → v < B →
    tcoef q d A B m u v = coef q d m u v := @tcoef_eq
example : ∀ (q : Int), 4 ≤ q → ∀ (a b : Nat), 0 < a → a < b → ∀ (e : List Int),
    DFRnum q a b e = 0 ↔ (U q e < L q ∧ V q e < Lm q) := @T1M_zero_iff
example : ∀ (d : List (Nat × Int)) (m : Nat), sumK (keys d m) (fun _ => 1) = total d ^ m := @keys_total
example : ∀ (q : Int) (a b : Nat) (d : List (Nat × Int)) (m : Nat), P0num q a b d m ≤ total d ^ m := @P0num_le_total
example : ∀ (q : Int) (a b : Nat) (d : List (Nat × Int)) (m : Nat),
    sumK (keys d m) (fun k => if DFRnum q a b k = 0 then 0 else 1) + P0num q a b d m = total d ^ m := @P0_complement
example : ∀ (n : Nat), (allMasks n).Nodup := @allMasks_nodup
example : ∀ (q : Int) (a b : Nat), a ≤ b → ∀ (e : List Int), DFRnum q a b e ≤ 2 * b ^ e.length := @DFRnum_le

-- Gate B (30.23): normalised probabilities in ℚ≥0 (quotient construction NNQ)
example : ∀ (a b c d : Nat) (hb : 0 < b) (hd : 0 < d), NNQ.mk a b hb = NNQ.mk c d hd ↔ a * d = c * b := @NNQ.mk_eq_iff
example : ∀ (W m : Nat), 0 < W → 0 < W ^ m := @denom_pow_pos
example : ∀ (b m : Nat), 0 < b → 0 < 2 * b ^ m := @dfr_den_pos
example : ∀ (q : Int) (a b : Nat), a ≤ b → ∀ (hb : 0 < b) (e : List Int), NNQ.le (DFR q a b hb e) NNQ.one := @DFR_le_one
example : ∀ (q : Int), 4 ≤ q → ∀ (a b : Nat), 0 < a → a < b → ∀ (d : List (Nat × Int)) (m : Nat) (hW : 0 < total d),
    P0 q a b d m hW = NNQ.mk (rect (coef q d m) (L q).toNat (Lm q).toNat) (total d ^ m) (denom_pow_pos _ m hW) :=
  @P0_eq_rect
example : ∀ (q : Int) (a b : Nat) (d : List (Nat × Int)) (m : Nat) (hW : 0 < total d), NNQ.le NNQ.zero (P0 q a b d m hW) :=
  @P0_nonneg
example : ∀ (q : Int) (a b : Nat) (d : List (Nat × Int)) (m : Nat) (hW : 0 < total d), NNQ.le (P0 q a b d m hW) NNQ.one :=
  @P0_le_one
example : ∀ (q : Int) (a b : Nat) (d : List (Nat × Int)) (m : Nat) (hW : 0 < total d),
    NNQ.add (PrD q a b d m hW) (P0 q a b d m hW) = NNQ.one := @PrD_add_P0
example : ∀ (q : Int), 4 ≤ q → ∀ (a b a' b' : Nat), 0 < a → a < b → 0 < a' → a' < b' →
    ∀ (d : List (Nat × Int)) (m : Nat) (hW : 0 < total d), P0 q a b d m hW = P0 q a' b' d m hW := @P0_selector_indep

-- Gate C (30.23): Corollary 7 as printed
example : ∀ (q : Int) (d : List (Nat × Int)) (F : Nat → Nat → Nat) (u v : Nat),
    (d.map (fun p => if up q p.2 ≤ u ∧ vp q p.2 ≤ v then p.1 * F (u - up q p.2) (v - vp q p.2) else 0)).sum
    = w0 q d * F u v + rsum (u + 1) (fun k => Aco q d k * F (u - k) v) + rsum (v + 1) (fun k => Cco q d k * F u (v - k)) :=
  @G_split
example : ∀ (q : Int) (d : List (Nat × Int)) (k : Nat),
    Aco q d k = (d.map fun p => if 0 < k ∧ cent q p.2 = (k : Int) then p.1 else 0).sum := @A_coef_reduced
example : ∀ (q : Int) (d : List (Nat × Int)) (k : Nat),
    Cco q d k = (d.map fun p => if 0 < k ∧ cent q p.2 = -(k : Int) then p.1 else 0).sum := @C_coef_reduced
example : ∀ (q : Int) (d : List (Nat × Int)) (m : Nat) (u v : Nat), coef q d m u v = Tm q d m u v := @coef_eq_T
example : ∀ (q : Int) (d : List (Nat × Int)) (m A B : Nat), rect (coef q d m) A B = cor7rhs q d m A B := @cor7_printed
example : ∀ (q : Int) (d : List (Nat × Int)) (m A B : Nat), cor7rhs q d m A B =
    rsum (m + 1) (fun i => rsum (m - i + 1) (fun j =>
      binom m i * binom (m - i) j * rsum A (pA q d i) * rsum B (pC q d j) * w0 q d ^ (m - i - j))) := fun _ _ _ _ _ => rfl
example : ∀ (q : Int), 4 ≤ q → ∀ (a b : Nat), 0 < a → a < b → ∀ (d : List (Nat × Int)) (m : Nat) (hW : 0 < total d),
    P0 q a b d m hW = NNQ.mk (cor7rhs q d m (L q).toNat (Lm q).toNat) (total d ^ m) (denom_pow_pos _ m hW) := @cor7_P0
example : ∀ (q : Int) (d : List (Nat × Int)) (A B m u v : Nat), ¬ (u < A ∧ v < B) → tcoef q d A B (m + 1) u v = 0 :=
  @tcoef_outside
example : ∀ (q : Int), 4 ≤ q → 0 < (L q).toNat ∧ 0 < (Lm q).toNat := @thresholds_pos

-- Phase 30.25 semantic bridge (appended; the statements above are unchanged)
example : ∀ (q : Int), 4 ≤ q → ∀ (wt : List Bool → Nat) (e : List Int), (∀ msk, msk.length = e.length → 0 < wt msk) →
    (0 < ((allMasks e.length).map (fun msk => wt msk * f2 q (maskSum e msk))).sum ↔ (L q ≤ U q e ∨ Lm q ≤ V q e)) :=
  @T1M_any_positive_weights
example : ∀ (a b : Nat) (msk : List Bool), weight a b msk = a ^ (msk.count true) * (b - a) ^ (msk.count false) :=
  @weight_eq_pow
example : ∀ (a b : Nat) (m1 m2 : List Bool), weight a b (m1 ++ m2) = weight a b m1 * weight a b m2 := @weight_append
example : ∀ (a b : Nat), a ≤ b → ∀ n, ((allMasks n).map (fun m => weight a b (true :: m))).sum = a * b ^ n := @marginal_true
example : ∀ (a b : Nat), a ≤ b → ∀ n, ((allMasks n).map (fun m => weight a b (false :: m))).sum = (b - a) * b ^ n :=
  @marginal_false
example : ∀ (q : Int) (n : Nat) (s : List Int) (rows : List (List Int × Int)) (r : List Bool) (μ : Int),
    (∀ p ∈ rows, p.1.length = n) → regevD q n s rows r μ = μ * h q + maskSum (rows.map Prod.snd) r := @regev_noise_identity
example : ∀ (q : Int) (n : Nat) (s : List Int) (rows : List (List Int × Int)) (r : List Bool), (∀ p ∈ rows, p.1.length = n) →
    f2 q (maskSum (rows.map Prod.snd) r)
      = (if dec q (regevD q n s rows r 0 % q) ≠ 0 then 1 else 0) + (if dec q (regevD q n s rows r 1 % q) ≠ 1 then 1 else 0) :=
  @f2_eq_regev_failures
example : ∀ (q x y : Int), x % q = y % q → dec q x = dec q y := @dec_congr
example : ∀ (q : Int), L q = (h q + 1) / 2 := @L_eq_ceil_half_h
example : h 4 < 3 ∧ f2 4 3 = 1 ∧ stepRHS 4 3 = 2 ∧ f2 4 3 ≠ stepRHS 4 3 := step_form_fails_beyond_h
example : ∀ (q : Int), 4 ≤ q → ∀ (a b : Nat),
    DFRnum q a b [] = 0 ∧ U q [] = 0 ∧ V q [] = 0 ∧ U q [] < L q ∧ V q [] < Lm q := @T1M_m0

-- Phase 30.26 per-key law (appended; all statements above unchanged)
example : ∀ (q s : Int), 4 ≤ q → -h q ≤ s → s ≤ h q → (fbit q 0 s = 1 ↔ (Lp0 q ≤ s ∨ s ≤ -Lm0 q)) := @bit0_iff
example : ∀ (q s : Int), 4 ≤ q → -h q ≤ s → s ≤ h q → (fbit q 1 s = 1 ↔ (Lp1 q ≤ s ∨ s ≤ -Lm1 q)) := @bit1_iff
example : ∀ (q : Int), 4 ≤ q → min (Lp0 q) (Lp1 q) = L q ∧ min (Lm0 q) (Lm1 q) = Lm q := @bit_thresholds_min
example : ∀ (q : Int), 4 ≤ q →
    fbit q 0 (L q) + fbit q 1 (L q) = a2p q ∧ fbit q 0 (-L q) + fbit q 1 (-L q) = a2m q := @bits_at_L
example : ∀ (q : Int) (a b : Nat) (e : List Int), DFRnum q a b e = DFRbit q 0 a b e + DFRbit q 1 a b e := @DFRnum_eq_bits
example : ∀ (q : Int) (a b : Nat) (e : List Int),
    DFRnum q a b e = 0 ↔ max (DFRbit q 0 a b e) (DFRbit q 1 a b e) = 0 := @zero_sets_equal
example : ∀ (q B : Int), 4 ≤ q → ∀ (a b : Nat), 0 < a → a < b → ∀ (e : List Int), (∀ x ∈ e, -B ≤ x ∧ x ≤ B) →
    e.length * B ≤ h q → (0 < DFRbit q 0 a b e ↔ (Lp0 q ≤ posSum e ∨ Lm0 q ≤ negSum e)) := @DFRbit0_pos_iff
example : ∀ (q B : Int), 4 ≤ q → ∀ (a b : Nat), 0 < a → a < b → ∀ (e : List Int), (∀ x ∈ e, -B ≤ x ∧ x ≤ B) →
    e.length * B ≤ h q → (0 < DFRbit q 1 a b e ↔ (Lp1 q ≤ posSum e ∨ Lm1 q ≤ negSum e)) := @DFRbit1_pos_iff
example : ∀ (q B : Int) (e : List Int), (∀ x ∈ e, -B ≤ x ∧ x ≤ B) → e.length * B < L q + Lm q →
    ¬ (L q ≤ posSum e ∧ Lm q ≤ negSum e) := @branch_disjoint
example : ∀ (q B : Int), 4 ≤ q → ∀ (a b : Nat) (e : List Int), (∀ x ∈ e, -B ≤ x ∧ x ≤ B) → e.length * B ≤ h q →
    DFRnum q a b e = a2p q * wmass a b e (fun s => decide (s = L q)) + 2 * wmass a b e (fun s => decide (L q < s))
      + a2m q * wmass a b e (fun s => decide (s = -L q)) + 2 * wmass a b e (fun s => decide (s < -L q)) := @perkey_fixed
example : ∀ (q B : Int), 4 ≤ q → ∀ (a b : Nat) (d : List (Nat × Int)) (m : Nat), (∀ p ∈ d, -B ≤ p.2 ∧ p.2 ≤ B) →
    (m : Int) * B ≤ h q → SymLaw d →
    sumK (keys d m) (fun k => DFRnum q a b k)
      = (a2p q + a2m q) * jmass a b d m (fun s => decide (s = L q)) + 4 * jmass a b d m (fun s => decide (L q < s)) :=
  @perkey_uncond_sym
example : ∀ (d : List (Nat × Int)), SymLaw d → ∀ (m : Nat) (t : Int),
    sumK (keys d m) (fun k => if t ≤ negSum k then 1 else 0) = sumK (keys d m) (fun k => if t ≤ posSum k then 1 else 0) :=
  @exchangeable
example : ∀ (wn w0 wp m j : Nat),
    pmass (tern wn w0 wp) m j = if j ≤ m then binom m j * wp ^ j * (wn + w0) ^ (m - j) else 0 := @pmass_tern
example : ∀ (q : Int), 4 ≤ q → ∀ (a b : Nat), 0 < a → a < b → ∀ (w w0 m : Nat), (m : Int) < L q + Lm q →
    sumK (keys (tern w w0 w) m) (fun k => if 0 < DFRnum q a b k then 1 else 0)
      = rsum (m + 1) (fun j => if (L q).toNat ≤ j then binom m j * w ^ j * (w + w0) ^ (m - j) else 0)
        + rsum (m + 1) (fun j => if (Lm q).toNat ≤ j then binom m j * w ^ j * (w + w0) ^ (m - j) else 0) := @nonzero_ternary
example : sumK (keys (tern 1 0 1) 4) (fun k => if 0 < DFRnum 8 1 2 k then 1 else 0) = 16
      ∧ sumK (keys (tern 1 0 1) 4) (fun k => if L 8 ≤ posSum k then 1 else 0) = 11
      ∧ sumK (keys (tern 1 0 1) 4) (fun k => if Lm 8 ≤ negSum k then 1 else 0) = 11
      ∧ total (tern 1 0 1) ^ 4 = 16 ∧ L 8 + Lm 8 = 4 := overlap_counterexample_q8
example : ∀ (a b : Nat), a ≤ b → ∀ (σ : Int), (σ = 1 ∨ σ = -1) → ∀ (e : List Int), Tern e →
    ∀ j, ((allMasks e.length).map (fun msk => weight a b msk * (if cntU σ e msk = j then 1 else 0))).sum
      = b ^ (e.count 0) * Hco a b (e.count σ) (e.count (-σ)) j := @cnt_dist
example : ∀ (q : Int), 4 ≤ q → ∀ (a b : Nat), 0 < a → a < b → ∀ (e : List Int), Tern e →
    (e.length : Int) ≤ h q → (e.length : Int) < L q + Lm q → L q ≤ (e.count 1 : Int) →
    DFRnum q a b e = b ^ (e.count 0) * (a2p q * Hco a b (e.count 1) (e.count (-1)) (e.count 1 - (L q).toNat)
      + 2 * rsum (e.count 1 - (L q).toNat) (Hco a b (e.count 1) (e.count (-1)))) := @propH_pos
example : ∀ (q : Int), 4 ≤ q → ∀ (a b : Nat), 0 < a → a < b → ∀ (e : List Int), Tern e →
    (e.length : Int) ≤ h q → (e.length : Int) < L q + Lm q → Lm q ≤ (e.count (-1) : Int) →
    DFRnum q a b e = b ^ (e.count 0) * (a2m q * Hco a b (e.count (-1)) (e.count 1) (e.count (-1) - (L q).toNat)
      + 2 * rsum (e.count (-1) - (L q).toNat) (Hco a b (e.count (-1)) (e.count 1))) := @propH_neg
example : ∀ (q : Int), 4 ≤ q → ∀ (a b : Nat), 0 < a → a < b → ∀ (e : List Int), Tern e →
    (e.count 1 : Int) < L q → (e.count (-1) : Int) < Lm q → DFRnum q a b e = 0 := @propH_zero
example : ∀ (P N j : Nat), Hco 1 2 P N j = binom (P + N) j := @Hco_half
example : ∀ (q : Int), 4 ≤ q → q % 4 = 2 → ∀ (e : List Int), Tern e →
    (e.length : Int) ≤ h q → (e.length : Int) < L q + Lm q → L q ≤ (e.count 1 : Int) →
    DFRnum q 1 2 e = 2 * (2 ^ (e.count 0) * rsum (e.count 1 - (L q).toNat + 1) (fun i => binom (e.length - e.count 0) i)) :=
  @propH_half_q2_pos
example : ∀ (q : Int), 4 ≤ q → q % 4 = 2 → ∀ (e : List Int), Tern e →
    (e.length : Int) ≤ h q → (e.length : Int) < L q + Lm q → Lm q ≤ (e.count (-1) : Int) →
    DFRnum q 1 2 e = 2 * (2 ^ (e.count 0) * rsum (e.count (-1) - (L q).toNat + 1) (fun i => binom (e.length - e.count 0) i)) :=
  @propH_half_q2_neg
example : DFRnum 8 1 2 [1, 1] = 1 ∧ a2p 8 = 1 ∧ L 8 = 2 ∧ h 8 = 4 ∧ Lm 8 = 2
      ∧ 2 ^ 0 * (a2p 8 * Hco 1 2 2 0 0 + 2 * rsum 0 (Hco 1 2 2 0)) = 1
      ∧ 2 * (2 ^ 0 * rsum (2 - 2 + 1) (fun i => binom 2 i)) = 2 := propH_counterexample_q8

-- Phase 30.27 CountLaw (appended; all statements above unchanged)
example : ∀ (n : Nat), ∀ k, binom n (k + 1) * (k + 1) = binom n k * (n - k) := @binom_succ_mul
example : ∀ (n k : Nat), binom (n + 1) k * (n + 1 - k) = binom n k * (n + 1) := @binom_succ_left_mul
example : ∀ (n : Nat), ∀ k, k ≤ n → binom n k = binom n (n - k) := @binom_symm
example : ∀ (m A B : Nat), tri (m + 1) A B = (if B = 0 then 0 else tri m A (B - 1)) + tri m A B + (if A = 0 then 0 else tri m (A - 1) B) := @tri_succ
example : ∀ (m A B : Nat), tri m (A + 1) (B + 1) * ((A + 1) * (B + 1)) = tri m A B * ((m - A - B) * (m - A - B - 1)) := @tri_ratio
example : ∀ (wn w0 wp : Nat) (m : Nat), ∀ A B, cmass wn w0 wp m A B = tri m A B * wp ^ A * wn ^ B * w0 ^ (m - A - B) := @cmass_closed
example : ∀ (wn w0 wp m : Nat) (G : Nat → Nat → Nat), sumK (keys (tern wn w0 wp) m) (fun k => G (k.count 1) (k.count (-1))) = rsum (m + 1) (fun A => rsum (m + 1) (fun B => cmass wn w0 wp m A B * G A B)) := @sumK_counts
example : ∀ (wn w0 wp m j : Nat), sumK (keys (tern wn w0 wp) m) (fun k => if k.count 1 = j then 1 else 0) = if j ≤ m then binom m j * wp ^ j * (wn + w0) ^ (m - j) else 0 := @count1_mass
example : ∀ (w w0 m A B : Nat), cmass w w0 w m A B = cmass w w0 w m B A := @cmass_symm
example : ∀ (w w0 m j : Nat), sumK (keys (tern w w0 w) m) (fun k => if k.count (-1) = j then 1 else 0) = if j ≤ m then binom m j * w ^ j * (w + w0) ^ (m - j) else 0 := @countm1_mass
example : ∀ (x y n : Nat), rsum (n + 1) (fun j => binom n j * x ^ j * y ^ (n - j)) = (x + y) ^ n := @binom_thm
example : ∀ (r s : Nat) (d : List (Nat × Int)) (m : Nat), ∀ G : Int → Nat, sumK (keys d m) (fun k => selSum r s k G) = sumK (keys (thin r s d) m) (fun k => G k.sum) := @thin_sum
example : ∀ (d d' : List (Nat × Int)) (hd : LawEq d d') (m : Nat), ∀ G : Int → Nat, sumK (keys d m) (fun k => G k.sum) = sumK (keys d' m) (fun k => G k.sum) := @law_equiv_sum
example : ∀ (r s w w0 : Nat), LawEq (thin r s (tern w w0 w)) (tern (r * w) (r * w0 + (s - r) * (w + w0 + w)) (r * w)) := @thin_tern
example : ∀ (k : List Int) (hk : Tern k), k.sum = (k.count 1 : Int) - (k.count (-1) : Int) := @sum_tern
-- Phase 30.27 CondLaw (appended; all statements above unchanged)
example : ∀ (f : Nat → Nat) (En Ed : Nat) (h : ∀ i, f (i + 1) * Ed ≤ f i * En), ∀ k, rsum k (fun i => f (i + 1)) * Ed ≤ (f 0 + rsum k (fun i => f (i + 1))) * En := @geom_tail
example : ∀ (a b P N : Nat), Hco a b P N 0 = a ^ P * (b - a) ^ N := @Hco_zero
example : ∀ (a b P N : Nat), P * a ^ P * (b - a) ^ (N + 1) ≤ a * Hco a b P N 1 := @Hco_one_lb
example : ∀ (q : Int) (r s m : Nat) (hs : Std q r s m) (e : List Int) (he : Tern e) (hl : e.length = m), 0 < DFRnum q r s e ↔ (L q ≤ (e.count 1 : Int) ∨ Lm q ≤ (e.count (-1) : Int)) := @key_D
example : ∀ (q : Int) (r s m : Nat) (hs : Std q r s m) (e : List Int) (he : Tern e) (hl : e.length = m) (hP : e.count 1 = (L q).toNat), DFRnum q r s e = s ^ (m - (L q).toNat - e.count (-1)) * (a2p q * (r ^ (L q).toNat * (s - r) ^ e.count (-1))) := @key_on_PL
example : ∀ (q : Int) (r s m : Nat) (hs : Std q r s m) (e : List Int) (he : Tern e) (hl : e.length = m) (hN : e.count (-1) = (L q).toNat) (ha : 0 < a2m q), DFRnum q r s e = s ^ (m - (L q).toNat - e.count 1) * (a2m q * (r ^ (L q).toNat * (s - r) ^ e.count 1)) := @key_on_NL
example : ∀ (q : Int) (r s m : Nat) (hs : Std q r s m) (e : List Int) (he : Tern e) (hl : e.length = m) (hP : e.count 1 = (L q).toNat + 1), s ^ e.count 0 * (a2p q * (((L q).toNat + 1) * r ^ ((L q).toNat + 1) * (s - r) ^ (e.count (-1) + 1))) ≤ r * DFRnum q r s e := @key_on_PL1
example : ∀ (μG μC ν : Nat → Nat) (ZG' ZC' Zν V : Nat) (hG : ∀ v, μG v * Zν = ν v * ZG') (hC : rsum (V + 1) μC ≤ ZC') (hν : rsum (V + 1) ν ≤ Zν), tvN (fun v => μG v + μC v) ν (ZG' + ZC') Zν V ≤ 2 * Zν * ZC' := @tv_mixture_le
example : ∀ (μ ν : Nat → Nat) (Zμ Zν V t : Nat) (hμ : rsum (V + 1) μ = Zμ) (hν : rsum (V + 1) ν = Zν) (h0 : ∀ v, t < v → ν v = 0), 2 * Zν * rsum (V + 1) (fun v => if t < v then μ v else 0) ≤ tvN μ ν Zμ Zν V := @tv_lower
example : ∀ (K : List (Nat × List Int)) (P : List Int → Prop) [DecidablePred P] (g : List Int → Nat) (V : Nat) (hb : ∀ p ∈ K, P p.2 → g p.2 ≤ V), rsum (V + 1) (fun v => sumK K (fun k => if P k ∧ g k = v then 1 else 0)) = sumK K (fun k => if P k then 1 else 0) := @value_sum_eq
example : ∀ (wa w0 m Lq n : Nat), cmass wa w0 wa m Lq n = (binom m Lq * wa ^ Lq) * (binom (m - Lq) n * wa ^ n * w0 ^ (m - Lq - n)) := @joint_PL
example : ∀ (wa w0 m Lq n : Nat), cmass wa w0 wa m n Lq = (binom m Lq * wa ^ Lq) * (binom (m - Lq) n * wa ^ n * w0 ^ (m - Lq - n)) := @joint_NL
example : ∀ (wa w0 m Lq : Nat) (hwa : 0 < wa) (hLm : Lq ≤ m), 0 < gP wa w0 m Lq 0 := @tDelta_pos
example : ∀ (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (v : Nat), MG q r s wa w0 m v = binom m (L q).toNat * wa ^ (L q).toNat * RW q r s wa w0 (m - (L q).toNat) v := @MG_eq
example : ∀ (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m), ZG q wa w0 m = sig q * gP wa w0 m (L q).toNat 0 := @ZG_eq
example : ∀ (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (v : Nat), MG q r s wa w0 m v * ZR q wa w0 (m - (L q).toNat) = RW q r s wa w0 (m - (L q).toNat) v * ZG q wa w0 m := @T2a
example : ∀ (q : Int) (wa w0 Δ : Nat) (hwa : 0 < wa), 0 < ZR q wa w0 Δ := @ZR_pos
example : ∀ (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (hwa : 0 < wa), 0 < ZG q wa w0 m := @ZG_pos
example : ∀ (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m), ZC q r s wa w0 m = 2 * Rt wa w0 m (L q).toNat := @ZC_eq
example : ∀ (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m), ZD q r s wa w0 m = sig q * gP wa w0 m (L q).toNat 0 + 2 * Rt wa w0 m (L q).toNat := @ZD_eq
example : ∀ (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m), ZD q r s wa w0 m = ZG q wa w0 m + ZC q r s wa w0 m := @ZD_split
example : ∀ (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (v : Nat), MD q r s wa w0 m v = MG q r s wa w0 m v + MC q r s wa w0 m v := @MD_split
example : ∀ (wa w0 m Lq i : Nat), gP wa w0 m Lq i = if Lq + i ≤ m then binom m (Lq + i) * wa ^ (Lq + i) * (wa + w0) ^ (m - (Lq + i)) else 0 := @gP_closed
example : ∀ (wa w0 m Lq : Nat) (hLm : Lq ≤ m) (i : Nat), gP wa w0 m Lq (i + 1) * ((Lq + 1) * (wa + w0)) ≤ gP wa w0 m Lq i * ((m - Lq) * wa) := @gP_ratio
example : ∀ (wa w0 m Lq : Nat) (hLm : Lq ≤ m), gP wa w0 m Lq 1 * ((Lq + 1) * (wa + w0)) = gP wa w0 m Lq 0 * ((m - Lq) * wa) := @gP_first
example : ∀ (wa w0 m Lq : Nat) (hLm : Lq ≤ m), Rt wa w0 m Lq * ((Lq + 1) * (wa + w0)) ≤ (gP wa w0 m Lq 0 + Rt wa w0 m Lq) * ((m - Lq) * wa) := @Rt_geom
example : ∀ (q : Int) (r s wa w0 Δ V : Nat), rsum (V + 1) (RW q r s wa w0 Δ) ≤ ZR q wa w0 Δ ∧ ((∀ n, n ≤ Δ → refVal q r s Δ (a2p q) n ≤ V ∧ refVal q r s Δ (a2m q) n ≤ V) → rsum (V + 1) (RW q r s wa w0 Δ) = ZR q wa w0 Δ) := @RW_sum
example : ∀ (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (V : Nat), tvN (MD q r s wa w0 m) (RW q r s wa w0 (m - (L q).toNat)) (ZD q r s wa w0 m) (ZR q wa w0 (m - (L q).toNat)) V ≤ 2 * ZR q wa w0 (m - (L q).toNat) * ZC q r s wa w0 m := @T2b_tv_le
example : ∀ (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m), ZC q r s wa w0 m * (((L q).toNat + 1) * (wa + w0)) ≤ ZC q r s wa w0 m * ((m - (L q).toNat) * wa) + cq q * ((m - (L q).toNat) * wa) * ZD q r s wa w0 m := @T2b_GC_add
example : ∀ (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (V : Nat) (_hε : (m - (L q).toNat) * wa < ((L q).toNat + 1) * (wa + w0)), ZC q r s wa w0 m * (((L q).toNat + 1) * (wa + w0) - (m - (L q).toNat) * wa) ≤ cq q * ((m - (L q).toNat) * wa) * ZD q r s wa w0 m ∧ tvN (MD q r s wa w0 m) (RW q r s wa w0 (m - (L q).toNat)) (ZD q r s wa w0 m) (ZR q wa w0 (m - (L q).toNat)) V * (((L q).toNat + 1) * (wa + w0) - (m - (L q).toNat) * wa) ≤ 2 * ZR q wa w0 (m - (L q).toNat) * (cq q * ((m - (L q).toNat) * wa) * ZD q r s wa w0 m) := @T2b
example : ∀ (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (h0 : m = (L q).toNat) (V : Nat), ZC q r s wa w0 m = 0 ∧ ZD q r s wa w0 m = ZG q wa w0 m ∧ tvN (MD q r s wa w0 m) (RW q r s wa w0 (m - (L q).toNat)) (ZD q r s wa w0 m) (ZR q wa w0 (m - (L q).toNat)) V = 0 := @T2_Delta0
example : ∀ (q : Int) (r s Δ a2 n : Nat) (ha2 : a2 ≤ 2) (hrs : r ≤ s) (hn : n ≤ Δ), refVal q r s Δ a2 n ≤ 2 * s ^ Δ * r ^ (L q).toNat := @refVal_le
example : ∀ (q : Int) (r s wa w0 Δ v : Nat) (hrs : r ≤ s) (hv : 2 * s ^ Δ * r ^ (L q).toNat < v), RW q r s wa w0 Δ v = 0 := @RW_zero_above
example : ∀ (q : Int) (r s wa w0 m : Nat) (hrs : r ≤ s), rsum (2 * s ^ m + 1) (MD q r s wa w0 m) = ZD q r s wa w0 m := @MD_sum
example : ∀ (q : Int) (r s m : Nat) (hs : Std q r s m) (e : List Int) (he : Tern e) (hl : e.length = m) (hP : e.count 1 = (L q).toNat + 1) (hα : 2 * s ^ (m - (L q).toNat) < a2p q * ((L q).toNat + 1) * (s - r) ^ (m - (L q).toNat)), 2 * s ^ (m - (L q).toNat) * r ^ (L q).toNat < DFRnum q r s e := @key_PL1_big
example : ∀ (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (hΔ : (L q).toNat + 1 ≤ m) (hα : 2 * s ^ (m - (L q).toNat) < a2p q * ((L q).toNat + 1) * (s - r) ^ (m - (L q).toNat)), 2 * ZR q wa w0 (m - (L q).toNat) * gP wa w0 m (L q).toNat 1 ≤ tvN (MD q r s wa w0 m) (RW q r s wa w0 (m - (L q).toNat)) (ZD q r s wa w0 m) (ZR q wa w0 (m - (L q).toNat)) (2 * s ^ m) ∧ ZD q r s wa w0 m * (((m - (L q).toNat) * wa) * (((L q).toNat + 1) * (wa + w0) - (m - (L q).toNat) * wa)) ≤ 2 * gP wa w0 m (L q).toNat 1 * (((L q).toNat + 1) * (wa + w0)) ^ 2 ∧ ZD q r s wa w0 m * ZR q wa w0 (m - (L q).toNat) * (((m - (L q).toNat) * wa) * (((L q).toNat + 1) * (wa + w0) - (m - (L q).toNat) * wa)) ≤ tvN (MD q r s wa w0 m) (RW q r s wa w0 (m - (L q).toNat)) (ZD q r s wa w0 m) (ZR q wa w0 (m - (L q).toNat)) (2 * s ^ m) * (((L q).toNat + 1) * (wa + w0)) ^ 2 := @T2c
example : ∀ (wa w0 Δ a b : Nat) (hwa : 0 < wa) (ha : 0 < a), ∃ L0 : Nat, ∀ (q : Int) (r s m V : Nat), Std q r s m → m = (L q).toNat + Δ → L0 ≤ (L q).toNat → b * tvN (MD q r s wa w0 m) (RW q r s wa w0 (m - (L q).toNat)) (ZD q r s wa w0 m) (ZR q wa w0 (m - (L q).toNat)) V ≤ a * (2 * ZD q r s wa w0 m * ZR q wa w0 (m - (L q).toNat)) := @T2_tv_eventually
-- Phase 30.27 CondMean (appended; all statements above unchanged)
example : ∀ (r s wa w0 m : Nat) (P : Int → Bool), jmass r s (tern wa w0 wa) m P = sumK (keys (tern (r * wa) (V0w r s wa w0) (r * wa)) m) (fun k => if P k.sum then 1 else 0) := @J_thin
example : ∀ (r s wa w0 m d : Nat) (hd : d ≤ m), Jpt r s wa w0 m d = rsum (d / 2 + 1) (trterm (r * wa) (V0w r s wa w0) m d) := @J_point
example : ∀ (U V0 m d : Nat) (hd : d ≤ m), trterm U V0 m d 0 = binom m d * U ^ (m - d) * V0 ^ d := @trterm_zero
example : ∀ (r s wa w0 m Lq : Nat) (hLm : Lq ≤ m), sumK (keys (tern (r * wa) (V0w r s wa w0) (r * wa)) m) (fun k => if (Lq : Int) < k.sum then 1 else 0) = rsum (m - Lq) (fun d => Jpt r s wa w0 m d) := @J_gt
example : ∀ (q : Int) (r s wa w0 m : Nat) (hrs : r ≤ s), EN q r s wa w0 m = rsum (2 * s ^ m + 1) (fun v => v * MD q r s wa w0 m v) := @EN_pushforward
example : ∀ (q : Int) (r s wa w0 m : Nat) (hq : 4 ≤ q) (hmh : (m : Int) ≤ h q) (hLm : L q ≤ (m : Int)), EN q r s wa w0 m = (a2p q + a2m q) * Jpt r s wa w0 m (m - (L q).toNat) + 4 * rsum (m - (L q).toNat) (fun d => Jpt r s wa w0 m d) := @T3_exact
example : ∀ (U V0 m d D : Nat) (hdD : d ≤ D) (hDm : D ≤ m) (b : Nat), trterm U V0 m d (b + 1) * ((m - D + 1) * V0 ^ 2) ≤ trterm U V0 m d b * (D ^ 2 * U ^ 2) := @trterm_ratio
example : ∀ (r s wa w0 m d D : Nat) (hdD : d ≤ D) (hDm : D ≤ m), tau r s wa w0 m d ≤ Jpt r s wa w0 m d ∧ Jpt r s wa w0 m d * ((m - D + 1) * V0w r s wa w0 ^ 2) ≤ tau r s wa w0 m d * ((m - D + 1) * V0w r s wa w0 ^ 2) + Jpt r s wa w0 m d * (D ^ 2 * (r * wa) ^ 2) := @finite_a
example : ∀ (r s wa w0 m d : Nat) (hd : d + 1 ≤ m), tau r s wa w0 m d * ((m - d) * V0w r s wa w0) = tau r s wa w0 m (d + 1) * ((d + 1) * (r * wa)) := @tau_step
example : ∀ (r s wa w0 m Δ : Nat) (hΔ : Δ ≤ m), rsum Δ (fun d => tau r s wa w0 m d) * ((m - Δ + 1) * V0w r s wa w0) ≤ (tau r s wa w0 m Δ + rsum Δ (fun d => tau r s wa w0 m d)) * (Δ * (r * wa)) := @tau_tail
example : ∀ (r s wa w0 m Lq : Nat) (hLm : Lq ≤ m), tau r s wa w0 m (m - Lq) * (wa + w0) ^ (m - Lq) = (binom m Lq * wa ^ Lq * (wa + w0) ^ (m - Lq)) * r ^ Lq * V0w r s wa w0 ^ (m - Lq) := @tau_kappa
example : ∀ (q : Int) (r s wa w0 Δ V : Nat) (hrs : r ≤ s) (hV : 2 * s ^ Δ * r ^ (L q).toNat ≤ V), rsum (V + 1) (fun v => v * RW q r s wa w0 Δ v) = (a2p q + a2m q) * r ^ (L q).toNat * (wa * (s - r) + w0 * s) ^ Δ := @EW_closed
example : ∀ (r s wa w0 : Nat) (hrs : r ≤ s), V0w r s wa w0 = (wa * (s - r) + w0 * s) + wa * (s - r) := @V0_split
example : ∀ (r s wa w0 : Nat) (hwa : 0 < wa) (hrs : r < s), wa * (s - r) + w0 * s < V0w r s wa w0 := @R_gt_one
example : ∀ (r s wa w0 Δ : Nat) (hwa : 0 < wa) (hrs : r < s), ((wa * (s - r) + w0 * s) ^ Δ < V0w r s wa w0 ^ Δ ↔ 1 ≤ Δ) := @ratio_pow
example : V0w 1 2 1 2 = 2 * (1 + 2) ∧ 1 * (2 - 1) + 2 * 2 = 5 := cbd1_half
example : ∀ (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m), gP wa w0 m (L q).toNat 0 ≤ sumK (KT wa w0 m) (fun k => if (L q).toNat ≤ k.count 1 then 1 else 0) ∧ sumK (KT wa w0 m) (fun k => if (L q).toNat ≤ k.count 1 then 1 else 0) * (((L q).toNat + 1) * (wa + w0) - (m - (L q).toNat) * wa) ≤ gP wa w0 m (L q).toNat 0 * (((L q).toNat + 1) * (wa + w0)) ∧ sig q * gP wa w0 m (L q).toNat 0 ≤ ZD q r s wa w0 m ∧ ZD q r s wa w0 m * (((L q).toNat + 1) * (wa + w0) - (m - (L q).toNat) * wa) ≤ sig q * gP wa w0 m (L q).toNat 0 * (((L q).toNat + 1) * (wa + w0) + (m - (L q).toNat) * wa) := @finite_b
example : ∀ (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (hε' : (m - (L q).toNat) * (r * wa) ≤ ((L q).toNat + 1) * V0w r s wa w0), r ^ (L q).toNat * ZD q r s wa w0 m * (a2p q + a2m q) * V0w r s wa w0 ^ (m - (L q).toNat) * (((L q).toNat + 1) * (wa + w0) - (m - (L q).toNat) * wa) ≤ EN q r s wa w0 m * sig q * (wa + w0) ^ (m - (L q).toNat) * (((L q).toNat + 1) * (wa + w0) + (m - (L q).toNat) * wa) ∧ EN q r s wa w0 m * sig q * (wa + w0) ^ (m - (L q).toNat) * (((L q).toNat + 1) * V0w r s wa w0 - (m - (L q).toNat) * (r * wa)) * (((L q).toNat + 1) * V0w r s wa w0 ^ 2 - (m - (L q).toNat) ^ 2 * (r * wa) ^ 2) ≤ r ^ (L q).toNat * ZD q r s wa w0 m * (a2p q + a2m q) * V0w r s wa w0 ^ (m - (L q).toNat) * (((L q).toNat + 1) * V0w r s wa w0 + 3 * ((m - (L q).toNat) * (r * wa))) * (((L q).toNat + 1) * V0w r s wa w0 ^ 2) := @finite_c

-- Phase 30.28 Moments (appended; all statements above unchanged)
example : ∀ (n : Nat), ∀ k, k ≤ n → binom n k * fct k * fct (n - k) = fct n := @Phase30.binom_fct
example : ∀ (m A B : Nat) (h : A + B ≤ m), tri m A B * (fct A * fct B * fct (m - A - B)) = fct m := @Phase30.tri_fct
example : ∀ (L i : Nat), fct i * binom (L + i) i = rising L i := @Phase30.rising_binom
example : ∀ (n : Nat), ∀ x, fct x * binom n x ≤ n ^ x := @Phase30.fct_binom_le
example : ∀ (a b : Nat) (N : Nat), ∀ j, H0 a b N j = binom N j * a ^ j * (b - a) ^ (N - j) := @Phase30.H0_explicit
example : ∀ (a b N : Nat) (P : Nat), ∀ j, Hco a b P N j = rsum (j + 1) (fun y => H0 a b N y * HP a b P (j - y)) := @Phase30.Hco_explicit
example : ∀ (r s n L' i' j : Nat) (hj : j ≤ i'), Hco r s (L' + i') n j = r ^ L' * rsum (j + 1) (fun y => tm r s n (L' + i') i' j y) := @Phase30.Hco_factor
example : ∀ (q : Int) (r s m : Nat) (hs : Std q r s m) (e : List Int) (he : Tern e) (hl : e.length = m) (i : Nat) (hP : e.count 1 = (L q).toNat + i), DFRnum q r s e = r ^ (L q).toNat * (s ^ e.count 0 * (a2p q * ((s - r) ^ (i + e.count (-1)) * binom ((L q).toNat + i) i) + RemP q r s (e.count (-1)) ((L q).toNat + i) i)) ∧ RemP q r s (e.count (-1)) ((L q).toNat + i) i ≤ ((L q).toNat + i) ^ (i - 1) * KP q r s (e.count (-1)) i := @Phase30.class_pos
example : ∀ (q : Int) (r s m : Nat) (hs : Std q r s m) (e : List Int) (he : Tern e) (hl : e.length = m) (i : Nat) (hP : e.count 1 = (L q).toNat + i), r ^ (L q).toNat * s ^ e.count 0 * (a2p q * ((s - r) ^ (i + e.count (-1)) * binom ((L q).toNat + i) i)) ≤ DFRnum q r s e := @Phase30.class_pos_lb
example : ∀ (q : Int) (r s m : Nat) (hs : Std q r s m) (ha : a2m q = 0) (e : List Int) (he : Tern e) (hl : e.length = m) (i : Nat) (hi : 1 ≤ i) (hN : e.count (-1) = (L q).toNat + i), DFRnum q r s e = r ^ ((L q).toNat + 1) * (s ^ e.count 0 * (2 * ((s - r) ^ ((i - 1) + e.count 1) * binom ((L q).toNat + i) (i - 1)) + RemN r s (e.count 1) ((L q).toNat + i) (i - 1))) ∧ RemN r s (e.count 1) ((L q).toNat + i) (i - 1) ≤ ((L q).toNat + i) ^ (i - 2) * KN r s (e.count 1) (i - 1) := @Phase30.class_neg0
example : ∀ (q : Int) (r s wa w0 m j : Nat) (hrs : r ≤ s), MomD q r s wa w0 m j = rsum (2 * s ^ m + 1) (fun v => v ^ j * MD q r s wa w0 m v) := @Phase30.mom_pushforward
example : ∀ (q : Int) (r s wa w0 m j : Nat) (hj : 1 ≤ j), MomN q r s wa w0 m j = MomD q r s wa w0 m j := @Phase30.MomN_eq_MomD
example : ∀ (q : Int) (r s wa w0 Lq Δ j : Nat) (hj : 1 ≤ j), MomN q r s wa w0 (Lq + Δ) j * ((s ^ Lq) ^ j * (total (tern wa w0 wa)) ^ (Lq + Δ) * ((2 * s ^ Δ * r ^ Lq) ^ j * ZD q r s wa w0 (Lq + Δ))) = (r ^ Lq) ^ j * ZD q r s wa w0 (Lq + Δ) * MomD q r s wa w0 (Lq + Δ) j * ((2 * s ^ (Lq + Δ)) ^ j * (total (tern wa w0 wa)) ^ (Lq + Δ)) := @Phase30.scaling_identity
example : ∀ (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (j V : Nat), rsum (V + 1) (fun v => v ^ j * MG q r s wa w0 m v) * ZR q wa w0 (m - (L q).toNat) = rsum (V + 1) (fun v => v ^ j * RW q r s wa w0 (m - (L q).toNat) v) * ZG q wa w0 m := @Phase30.momG_ref
example : ∀ (q : Int) (r s wa w0 m : Nat) (hs : Std q r s m) (h0 : m = (L q).toNat) (j : Nat), MomD q r s wa w0 m j * ZR q wa w0 (m - (L q).toNat) = rsum (2 * s ^ m + 1) (fun v => v ^ j * RW q r s wa w0 (m - (L q).toNat) v) * ZD q r s wa w0 m := @Phase30.mom_Delta0
example : ∀ (q : Int) (r s wa w0 Δ V j : Nat) (hrs : r ≤ s) (hV : 2 * s ^ Δ * r ^ (L q).toNat ≤ V), rsum (V + 1) (fun v => v ^ j * RW q r s wa w0 Δ v) = (a2p q ^ j + (if 0 < a2m q then a2m q ^ j else 0)) * (r ^ (L q).toNat) ^ j * (wa * (s - r) ^ j + w0 * s ^ j) ^ Δ := @Phase30.ref_moment
example : ∀ (P i : Nat) (h : 2 * i ≤ P), ∀ x, x ≤ i → binom P x ≤ binom P i := @Phase30.binom_mono_le
example : ∀ (r s n j : Nat) (hrs : r ≤ s), rsum (j + 1) (H0 r s n) ≤ s ^ n := @Phase30.H0_partial_le
example : ∀ (q : Int) (r s m : Nat) (hs : Std q r s m) (e : List Int) (he : Tern e) (hl : e.length = m) (i : Nat) (hP : e.count 1 = (L q).toNat + i), DFRnum q r s e ≤ 2 * (i + 1) * binom ((L q).toNat + i) i * r ^ (L q).toNat * s ^ (m - (L q).toNat) := @Phase30.class_pos_ub
-- Phase 30.28 GeneralB (appended; all statements above unchanged)
example : ∀ (B x : Int) (hB : 2 ≤ B) (hx : -B ≤ x ∧ x ≤ B) (hne : x ≠ B), 1 ≤ B - max x 0 := @Phase30.deficit_ge_one
example : ∀ (B x : Int) (hB : 2 ≤ B) (_hx : -B ≤ x ∧ x ≤ B) (_hne : x ≠ B), B - max x 0 = 1 ↔ x = B - 1 := @Phase30.deficit_eq_one_iff
example : ∀ (B : Int) (k : List Int), posSum k + defi B k = (k.length : Int) * B := @Phase30.posSum_add_defi
example : ∀ (B : Int) (hB : 2 ≤ B) (k : List Int) (hk : ∀ x ∈ k, -B ≤ x ∧ x ≤ B), ((nonB B k).length : Int) ≤ defi B k := @Phase30.t_le_defi
example : ∀ (q B Δ : Int) (e : List Int) (hm : (e.length : Int) * B = L q + Δ), L q ≤ posSum e ↔ defi B e ≤ Δ := @Phase30.posD_iff
example : ∀ (q B Δ : Int) (hq : 4 ≤ q) (hBh : B ≤ h q) (r s : Nat) (hr : 0 < r) (hrs : r < s) (e : List Int) (he : ∀ x ∈ e, -B ≤ x ∧ x ≤ B) (hm : (e.length : Int) * B = L q + Δ), 0 < DFRnum q r s e ↔ (defi B e ≤ Δ ∨ defi B (negList e) + (Lm q - L q) ≤ Δ) := @Phase30.D_iff_budget
example : ∀ (B d u : Nat) (h : u ≤ d), (d - u) / B ≤ d / B := @Phase30.a2_le
example : ∀ (B d u : Nat) (hB : 0 < B) (h : u ≤ d), (d - u) / B = d / B ↔ u ≤ d % B := @Phase30.a2_eq_iff
example : (nonB 2 [0]).length = 1 ∧ defi 2 [0] = 2 ∧ (1 - 1) / 2 = 1 / 2 ∧ (2 - 2) / 2 = (2 - 1) / 2 := Phase30.a2_counterexample
example : ∀ (B Δ j t δ : Nat) (_hB : 0 < B) (htd : t ≤ δ) (hdΔ : δ ≤ Δ), expo B Δ j t δ ≤ Δ + (j - B) * (Δ / B) := @Phase30.expo_le
example : ∀ (B Δ j t δ : Nat) (hjB : j < B) (htd : t ≤ δ) (hdΔ : δ ≤ Δ), expo B Δ j t δ ≤ Δ ∧ (expo B Δ j t δ = Δ ↔ t = Δ) := @Phase30.expo_lt_max_iff
example : ∀ (B Δ t δ : Nat) (_hB : 0 < B) (htd : t ≤ δ) (hdΔ : δ ≤ Δ), expo B Δ B t δ ≤ Δ ∧ (expo B Δ B t δ = Δ ↔ (δ = t ∧ (Δ - t) % B = 0)) := @Phase30.expo_crit_max_iff
example : ∀ (B Δ j t δ : Nat) (hB : 0 < B) (hjB : B < j) (htd : t ≤ δ) (hdΔ : δ ≤ Δ), expo B Δ j t δ ≤ Δ + (j - B) * (Δ / B) ∧ (expo B Δ j t δ = Δ + (j - B) * (Δ / B) ↔ (δ = t ∧ t = Δ - B * (Δ / B))) := @Phase30.expo_super_max_iff
example : ∀ (B Δ j t δ : Nat) (hB : 0 < B) (htd : t ≤ δ) (hdΔ : δ + 1 ≤ Δ), expo B (Δ - 1) j t δ < Δ + (j - B) * (Δ / B) := @Phase30.expo_mirror_lt
example : ∀ (a b c : Nat) (F : Nat → Nat), rsum (c + 2) (fun K => binom (c + 1) K * a ^ (c + 1 - K) * b ^ K * F (c + 1 - K)) = a * rsum (c + 1) (fun K => binom c K * a ^ (c - K) * b ^ K * F (c + 1 - K)) + b * rsum (c + 1) (fun K => binom c K * a ^ (c - K) * b ^ K * F (c - K)) := @Phase30.pascal_sum
example : ∀ (r s : Nat) (v : Int) (k : List Int), ∀ G : Int → Nat, selSum r s k G = rsum (k.count v + 1) (fun K => binom (k.count v) K * r ^ (k.count v - K) * (s - r) ^ K * selSum r s (k.filter (fun x => x != v)) (fun y => G (v * ((k.count v - K : Nat) : Int) + y))) := @Phase30.selSum_block
example : ∀ (q s0 : Int) (hq : 4 ≤ q) (h1 : -h q ≤ s0) (h2 : s0 ≤ h q), f2 q s0 = fpos (L q) (a2p q) s0 + fpos (L q) (a2m q) (-s0) := @Phase30.f2_split
example : ∀ (q B : Int) (hq : 4 ≤ q) (r s : Nat) (e : List Int) (he : ∀ x ∈ e, -B ≤ x ∧ x ≤ B) (hmh : (e.length : Int) * B ≤ h q), DFRnum q r s e = DFRpos q r s e + DFRneg q r s e := @Phase30.DFRnum_split
example : ∀ (q : Int) (_hq : 4 ≤ q) (r s : Nat) (e : List Int) (hn : negSum e < Lm q), DFRneg q r s e = 0 := @Phase30.DFRneg_zero
example : ∀ (B : Int) (e : List Int), (e.filter (fun x => x != B)).length + e.count B = e.length := @Phase30.nonB_len
example : ∀ (q B Δ : Int) (r s : Nat) (e : List Int) (hm : (e.length : Int) * B = L q + Δ), DFRpos q r s e = rsum (e.count B + 1) (fun K => binom (e.count B) K * r ^ (e.count B - K) * (s - r) ^ K * gk B Δ (nonB B e) (a2p q) r s K) := @Phase30.DFRpos_decomp
example : ∀ (B : Int) (hB : 0 ≤ B) (k : List Int), defi B (nonB B k) = defi B k := @Phase30.defi_nonB
example : ∀ (B Δ : Int) (π : List Int) (w r s K : Nat) (hK : Δ - defi B π < B * (K : Int)), gk B Δ π w r s K = 0 := @Phase30.gk_vanish
example : ∀ (B Δ : Int) (π : List Int) (r s K : Nat) (hK : Δ - defi B π ≤ B * (K : Int)), gk B Δ π 0 r s K = 0 := @Phase30.gk_vanish0
example : ∀ (B Δ : Int) (π : List Int) (w r s K : Nat) (hw : 1 ≤ w) (hr : 0 < r) (hrs : r < s) (hK : B * (K : Int) ≤ Δ - defi B π), 0 < gk B Δ π w r s K := @Phase30.gk_top_pos
example : ∀ (B Δ : Int) (π : List Int) (r s K : Nat) (hr : 0 < r) (hrs : r < s) (hK : B * (K : Int) + 1 ≤ Δ - defi B π), 0 < gk B Δ π 0 r s K := @Phase30.gk_top_pos0
example : ∀ (q B Δ : Int) (hq : 4 ≤ q) (hB : 2 ≤ B) (r s : Nat) (_hr : 0 < r) (_hrs : r < s) (e : List Int) (he : ∀ x ∈ e, x = B - 1 ∨ x = B) (hΔ : ((nonB B e).length : Int) = Δ) (hm : (e.length : Int) * B = L q + Δ) (hmh : (e.length : Int) * B ≤ h q), DFRnum q r s e = a2p q * r ^ e.length := @Phase30.dominant_exact
example : ∀ (d : List (Nat × Int)) (B : Int) (m : Nat), ∀ (t : Nat) (g : List Int → Nat), sumK (keys d m) (fun k => if (nonB B k).length = t then g (nonB B k) else 0) = binom m t * wAt d B ^ (m - t) * sumK (keys (lawNot d B) t) g := @Phase30.pattern_mass
example : ∀ (d : List (Nat × Int)) (v : Int) (t : Nat), sumK (keys d t) (fun k => if k.all (fun x => x == v) then 1 else 0) = wAt d v ^ t := @Phase30.all_value_mass
example : ∀ (B Δ : Int) (hB : 2 ≤ B) (π : List Int) (hπ : ∀ x ∈ π, x = B - 1) (w r s k : Nat) (hΔ : Δ = (π.length : Int) + B * (k : Int)), gk B Δ π w r s k = w * r ^ π.length := @Phase30.gk_allBm1
example : ∀ (d : List (Nat × Int)) (B : Int) (m Δ : Nat), sumK (keys d m) (fun k => if (nonB B k).length = Δ then (if (nonB B k).all (fun x => x == B - 1) then 1 else 0) else 0) = binom m Δ * wAt d B ^ (m - Δ) * wAt (lawNot d B) (B - 1) ^ Δ := @Phase30.dominant_mass
-- Phase 30.29 ModRegev (appended; all statements above unchanged)
example : ∀ (q : Int) (x s : List Int), dot (modv q x) s % q = dot x s % q := @Phase30.dot_emod
example : ∀ (q : Int) (x : List Int) (r : List Bool), maskSum (modv q x) r % q = maskSum x r % q := @Phase30.maskSum_emod
example : ∀ (q : Int) (A : List (List Int)) (s e : List Int) (hl : A.length = e.length), pkB q A s e = modv q ((List.zip A e).map (fun p => dot p.1 s + p.2)) := @Phase30.pkB_eq
example : ∀ (q : Int) (n m : Nat) (A : List (List Int)) (s e : List Int) (r : List Bool) (μ : Int) (wf : WF n m A s e r), (ctV q A s e r μ - dot (ctU q n A r) s) % q = (μ * h q + maskSum e r) % q := @Phase30.modRes_eq
example : ∀ (q : Int) (n m : Nat) (A : List (List Int)) (s e : List Int) (r : List Bool) (μ : Int) (wf : WF n m A s e r), decMod q n A s e r μ = dec q (μ * h q + maskSum e r) := @Phase30.decMod_eq
example : ∀ (q : Int) (n m : Nat) (A : List (List Int)) (s e : List Int) (r : List Bool) (wf : WF n m A s e r), failMod q n A s e r 0 = fbit q 0 (maskSum e r) ∧ failMod q n A s e r 1 = fbit q 1 (maskSum e r) := @Phase30.failMod_bits
example : ∀ (q : Int) (n m : Nat) (A : List (List Int)) (s e : List Int) (r : List Bool) (wf : WF n m A s e r), failMod q n A s e r 0 + failMod q n A s e r 1 = f2 q (maskSum e r) := @Phase30.failMod_f2
example : ∀ (q : Int) (n m : Nat) (A : List (List Int)) (s e : List Int) (a b : Nat) (hrows : ∀ x ∈ A, x.length = n) (hs : s.length = n) (hA : A.length = m) (he : e.length = m), DFRnum q a b e = ((allMasks m).map (fun r => weight a b r * (failMod q n A s e r 0 + failMod q n A s e r 1))).sum := @Phase30.DFRnum_modular
example : ∀ (q : Int) (n : Nat) (A : List (List Int)) (s e : List Int) (r : List Bool) (μ : Int), decMod q n A s e r μ = 0 ∨ decMod q n A s e r μ = 1 := @Phase30.decMod_bit
example : ∀ (q : Int) (hq : 0 < q) (n : Nat) (A : List (List Int)) (r : List Bool), ∀ x ∈ ctU q n A r, 0 ≤ x ∧ x < q := @Phase30.ctU_range
example : decMod 8 2 [[1, 2], [3, 5], [7, 0]] [2, 3] [1, 0, -1] [true, false, true] 0 = 0 ∧ decMod 8 2 [[1, 2], [3, 5], [7, 0]] [2, 3] [1, 0, -1] [true, false, true] 1 = 1 ∧ failMod 8 2 [[1, 2], [3, 5], [7, 0]] [2, 3] [1, 1, 1] [true, true, true] 0 + failMod 8 2 [[1, 2], [3, 5], [7, 0]] [2, 3] [1, 1, 1] [true, true, true] 1 = f2 8 3 := Phase30.modRegev_example
example : dot [1, 1] [5] = 5 := Phase30.dot_truncates
-- Phase 30.29 Reconcile (appended; all statements above unchanged)
example : ∀ (a b : Nat) (hab : a ≤ b) (e : List Int) (P : Int → Bool), wmass a b e P + wmass a b e (fun s => !P s) = b ^ e.length := @Phase30.wmass_add_compl
example : ∀ (a b : Nat) (hab : a ≤ b) (d : List (Nat × Int)) (m : Nat) (P : Int → Bool), jmass a b d m P + jmass a b d m (fun s => !P s) = b ^ m * total d ^ m := @Phase30.jmass_add_compl
example : ∀ (b m : Nat) (d : List (Nat × Int)) (hb : 0 < b) (hW : 0 < total d), 0 < 2 * b ^ m ∧ 0 < 2 * b ^ m * total d ^ m := @Phase30.L2_denoms_pos
example : ∀ (r s n P : Nat), RemN r s n P 0 = 0 := @Phase30.RemN_zero
example : ∀ (d : List (Nat × Int)) (w : Nat) (x : Int) (hx : (w, x) ∈ d) (m : Nat), (w ^ m, List.replicate m x) ∈ keys d m := @Phase30.mem_keys_replicate
example : ∀ (t k : Nat), maskSum (List.replicate (t + k) 1) (List.replicate t true ++ List.replicate k false) = t := @Phase30.maskSum_ones
example : ∀ (a b : Nat) (ha : 0 < a) (hab : a < b) (t m : Nat) (ht : t ≤ m), 0 < wmass a b (List.replicate m 1) (fun s => decide (s = (t : Int))) := @Phase30.wmass_ones_pos
example : ∀ (q B : Int) (hq : 4 ≤ q) (a b : Nat) (d : List (Nat × Int)) (m : Nat) (hd : ∀ p ∈ d, -B ≤ p.2 ∧ p.2 ≤ B) (hm : (m : Int) * B ≤ h q), jmass a b d m (fun s => decide (s = L q)) ≤ sumK (keys d m) (fun k => DFRnum q a b k) := @Phase30.F04c_bound
example : ∀ (q : Int) (hq : 4 ≤ q) (a b : Nat) (ha : 0 < a) (hab : a < b) (d : List (Nat × Int)) (w : Nat) (hw : 0 < w) (h1 : (w, (1 : Int)) ∈ d) (m : Nat) (hLm : L q ≤ m), 0 < jmass a b d m (fun s => decide (s = L q)) := @Phase30.F04c_pos
example : ∀ (K : List (Nat × List Int)) (g : List Int → Nat) (T : Nat), T * sumK K (fun k => if T ≤ g k then 1 else 0) ≤ sumK K g := @Phase30.markov_keys
example : ∀ (q : Int) (a b : Nat) (d : List (Nat × Int)) (m T : Nat), T * sumK (keys d m) (fun k => if T ≤ DFRnum q a b k then 1 else 0) ≤ sumK (keys d m) (fun k => DFRnum q a b k) := @Phase30.markov_DFR
example : ∀ (d : List (Nat × Int)) (a b m : Nat) (hab : a ≤ b), EXP d a b m (fun _ _ _ => 1) = 2 * b ^ m * total d ^ m := @Phase30.EXP_one
example : ∀ (d : List (Nat × Int)) (a b m : Nat) (G : List Int → Nat) (H : List Bool → Nat) (M : Int → Nat), EXP d a b m (fun k r μ => G k * H r * M μ) = sumK (keys d m) G * ((allMasks m).map (fun r => weight a b r * H r)).sum * (M 0 + M 1) := @Phase30.EXP_factor
example : ∀ (q : Int) (d : List (Nat × Int)) (a b m : Nat), EXP d a b m (fun k r μ => fbit q μ (maskSum k r)) = sumK (keys d m) (fun k => DFRnum q a b k) := @Phase30.EXP_fail
example : ∀ (q : Int) (n : Nat) (d : List (Nat × Int)) (a b m : Nat) (A : List (List Int)) (s : List Int) (hrows : ∀ x ∈ A, x.length = n) (hs : s.length = n) (hA : A.length = m), EXP d a b m (fun k r μ => failMod q n A s k r μ) = sumK (keys d m) (fun k => DFRnum q a b k) := @Phase30.EXP_fail_modular
example : ∀ (q : Int) (n : Nat) (d : List (Nat × Int)) (a b m : Nat) (pub : List (Nat × (List (List Int) × List Int))) (hwf : ∀ p ∈ pub, (∀ x ∈ p.2.1, x.length = n) ∧ p.2.2.length = n ∧ p.2.1.length = m), (pub.map (fun p => p.1 * EXP d a b m (fun k r μ => failMod q n p.2.1 p.2.2 k r μ))).sum = (pub.map Prod.fst).sum * sumK (keys d m) (fun k => DFRnum q a b k) := @Phase30.EXP_pub_modular
example : ∀ (r : List Bool), weight 1 2 r = 1 := @Phase30.weight_half
example : ∀ (Lv q Δ mB : Int) (hq : q = 4 * Lv - 2 ∨ q = 4 * Lv - 1 ∨ q = 4 * Lv ∨ q = 4 * Lv + 1) (hmB : mB = Lv + Δ), L q = Lv ∧ 2 * Lv - 1 ≤ h q ∧ Lv ≤ Lm q ∧ mB - 2 * Δ - 1 ≤ h q - mB ∧ (Δ ≤ Lv - 1 → mB ≤ h q) ∧ (Δ < Lv → mB < Lv + Lm q) := @Phase30.T5_setting
example : ∀ (Lv q : Int) (hL : L q = Lv), q = 4 * Lv - 2 ∨ q = 4 * Lv - 1 ∨ q = 4 * Lv ∨ q = 4 * Lv + 1 := @Phase30.T5_residues


#print axioms Phase30.cor7_P0
#print axioms Phase30.P0_eq_rect
#print axioms Phase30.T1M
