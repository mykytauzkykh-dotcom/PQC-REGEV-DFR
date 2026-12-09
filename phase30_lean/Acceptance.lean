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

#print axioms Phase30.cor7_P0
#print axioms Phase30.P0_eq_rect
#print axioms Phase30.T1M
