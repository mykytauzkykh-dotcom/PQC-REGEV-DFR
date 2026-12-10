/-
Phase 30.29 — finite reconciliation lemmas.

* L2 normalisation (lem:perkey): the mask masses `wmass` and key-mask masses `jmass` are normalised by `b^m` and
  `b^m·W^m`; together with `perkey_fixed`/`perkey_uncond`/`perkey_uncond_sym` (Phase 30.26, unchanged) this is the
  finite rational form of L2 with α± = a2p/2, a2m/2 and probabilities P[·] = mass / (positive denominator).
* T4 mirror remainder: `RemN … 0 = 0` (the case i = 1).
* F04c (finite form): Σ_k w_k DFRnum(k) ≥ J[S = L] (i.e. average DFR ≥ ½·P[S = L]) for atoms in [−B, B], mB ≤ h, and
  P[S = L] > 0 when the atom 1 has positive weight and L ≤ m.
* F07 (finite pieces): Markov inequality over the finite key law (latent-noise / full-key conditioning only).
* SB2: the finite idealised product space (key noise × selection mask × uniform bit, optionally × a finite law of public
  parts (A, s)): normalisation, factorisation, and identification of the failure expectation with Σ_k w_k DFRnum(k),
  also when failures are computed through the modular scheme of `ModRegev`.
Scope: finite natural-number weights (rational probabilities). Nothing here concerns real ρ, real χ, asymptotics, any
implementation of a sampler, public-key-only conditioning or security.
-/
import Phase30Formal.GeneralB
import Phase30Formal.ModRegev
import Phase30Formal.Threshold

namespace Phase30

/-! ### L2 normalisation -/

/-- `P[S ∈ P] + P[S ∉ P] = 1` for the selector law of a fixed key: masses add up to `b^m`. -/
theorem wmass_add_compl (a b : Nat) (hab : a ≤ b) (e : List Int) (P : Int → Bool) :
    wmass a b e P + wmass a b e (fun s => !P s) = b ^ e.length := by
  unfold wmass
  rw [← sum_map_add, ← weight_total a b hab e.length]
  apply sum_map_congr
  intro msk _
  cases hP : P (maskSum e msk) <;> simp [hP]

/-- Unconditional normalisation: `J[S ∈ P] + J[S ∉ P] = b^m · W^m`. -/
theorem jmass_add_compl (a b : Nat) (hab : a ≤ b) (d : List (Nat × Int)) (m : Nat) (P : Int → Bool) :
    jmass a b d m P + jmass a b d m (fun s => !P s) = b ^ m * total d ^ m := by
  unfold jmass
  rw [← sumK_add, ← keys_total d m, ← sumK_mul_left]
  apply sumK_congr_mem
  intro p hp
  rw [wmass_add_compl a b hab, keys_length d m p hp, Nat.mul_one]

/-- The two denominators of L2 are positive. -/
theorem L2_denoms_pos (b m : Nat) (d : List (Nat × Int)) (hb : 0 < b) (hW : 0 < total d) :
    0 < 2 * b ^ m ∧ 0 < 2 * b ^ m * total d ^ m :=
  ⟨dfr_den_pos b m hb, Nat.mul_pos (dfr_den_pos b m hb) (Nat.pos_pow_of_pos m hW)⟩

/-! ### T4: mirror remainder at i = 1 -/

theorem RemN_zero (r s n P : Nat) : RemN r s n P 0 = 0 := by simp [RemN, rsum]

/-! ### F04c (finite form) -/

theorem mem_extend (d : List (Nat × Int)) (K : List (Nat × List Int)) (w : Nat) (k : List Int) (hk : (w, k) ∈ K)
    (wp : Nat) (x : Int) (hx : (wp, x) ∈ d) : (w * wp, x :: k) ∈ extend d K := by
  induction K with
  | nil => simp at hk
  | cons p ps ih =>
    obtain ⟨w', k'⟩ := p
    simp only [extend, List.mem_append]
    rcases List.mem_cons.1 hk with h | h
    · left; cases h; exact List.mem_map.2 ⟨(wp, x), hx, rfl⟩
    · right; exact ih h

/-- The constant key `(x, …, x)` occurs in the key law with weight `w^m`. -/
theorem mem_keys_replicate (d : List (Nat × Int)) (w : Nat) (x : Int) (hx : (w, x) ∈ d) (m : Nat) :
    (w ^ m, List.replicate m x) ∈ keys d m := by
  induction m with
  | zero => simp [keys]
  | succ m ih =>
    simp only [keys, List.replicate_succ, Nat.pow_succ]
    exact mem_extend d _ _ _ ih w x hx

theorem sumK_ge_mem (K : List (Nat × List Int)) (g : List Int → Nat) (p : Nat × List Int) (hp : p ∈ K) :
    p.1 * g p.2 ≤ sumK K g := le_sum_of_mem K (fun p => p.1 * g p.2) p hp

theorem maskSum_ones (t k : Nat) :
    maskSum (List.replicate (t + k) 1) (List.replicate t true ++ List.replicate k false) = t := by
  induction t with
  | zero =>
    simp only [Nat.zero_add, List.replicate_zero, List.nil_append]
    induction k with
    | zero => rfl
    | succ k ih => simp only [List.replicate_succ, maskSum]; rw [ih]; rfl
  | succ t ih =>
    rw [Nat.succ_add]
    show (if true then (1 : Int) else 0) + maskSum (List.replicate (t + k) 1) (List.replicate t true ++ List.replicate k false) = _
    rw [ih]; simp; omega

/-- `P[S = t] > 0` for the all-ones key, `t ≤ m`, `0 < a < b`. -/
theorem wmass_ones_pos (a b : Nat) (ha : 0 < a) (hab : a < b) (t m : Nat) (ht : t ≤ m) :
    0 < wmass a b (List.replicate m 1) (fun s => decide (s = (t : Int))) := by
  obtain ⟨k, rfl⟩ : ∃ k, m = t + k := ⟨m - t, by omega⟩
  let msk := List.replicate t true ++ List.replicate k false
  have hl : msk.length = (List.replicate (t + k) (1 : Int)).length := by simp [msk]
  have hmem : msk ∈ allMasks (List.replicate (t + k) (1 : Int)).length := mem_allMasks _ msk hl
  have hs : maskSum (List.replicate (t + k) 1) msk = t := maskSum_ones t k
  have hw : 0 < weight a b msk := by
    rw [weight_eq_pow]; exact Nat.mul_pos (Nat.pos_pow_of_pos _ ha) (Nat.pos_pow_of_pos _ (by omega))
  unfold wmass
  refine Nat.lt_of_lt_of_le ?_ (le_sum_of_mem _ _ msk hmem)
  show 0 < weight a b msk * (if decide (maskSum (List.replicate (t + k) 1) msk = (t : Int)) then 1 else 0)
  rw [hs]; simp; exact hw

/-- **F04c, finite form.** For atoms in [−B, B] and mB ≤ h: `J[S = L] ≤ Σ_k w_k DFRnum(k)`; dividing by
    `2·b^m·W^m` this is `E_e DFR(e) ≥ ½·P[S = L]`. -/
theorem F04c_bound (q B : Int) (hq : 4 ≤ q) (a b : Nat) (d : List (Nat × Int)) (m : Nat)
    (hd : ∀ p ∈ d, -B ≤ p.2 ∧ p.2 ≤ B) (hm : (m : Int) * B ≤ h q) :
    jmass a b d m (fun s => decide (s = L q)) ≤ sumK (keys d m) (fun k => DFRnum q a b k) := by
  rw [perkey_uncond q B hq a b d m hd hm]
  have : 1 ≤ a2p q := by unfold a2p; split <;> omega
  have := Nat.mul_le_mul_right (jmass a b d m (fun s => decide (s = L q))) this
  omega

/-- **F04c, positivity.** If the atom 1 has positive weight and `L ≤ m`, then `P[S = L] > 0`. -/
theorem F04c_pos (q : Int) (hq : 4 ≤ q) (a b : Nat) (ha : 0 < a) (hab : a < b) (d : List (Nat × Int)) (w : Nat)
    (hw : 0 < w) (h1 : (w, (1 : Int)) ∈ d) (m : Nat) (hLm : L q ≤ m) :
    0 < jmass a b d m (fun s => decide (s = L q)) := by
  have hL0 : 0 ≤ L q := by unfold L; omega
  have hLe : L q = ((L q).toNat : Int) := (Int.toNat_of_nonneg hL0).symm
  have hp := mem_keys_replicate d w 1 h1 m
  have hge := sumK_ge_mem (keys d m) (fun k => wmass a b k (fun s => decide (s = L q))) _ hp
  have hpos := wmass_ones_pos a b ha hab (L q).toNat m (by omega)
  rw [← hLe] at hpos
  unfold jmass
  exact Nat.lt_of_lt_of_le (Nat.mul_pos (Nat.pos_pow_of_pos m hw) hpos) hge

/-! ### F07 (finite pieces): Markov over the key law -/

/-- Markov inequality for a nonnegative key functional `g`: `T · W[g ≥ T] ≤ Σ_k w_k g(k)`. -/
theorem markov_keys (K : List (Nat × List Int)) (g : List Int → Nat) (T : Nat) :
    T * sumK K (fun k => if T ≤ g k then 1 else 0) ≤ sumK K g := by
  rw [← sumK_mul_left]
  unfold sumK
  induction K with
  | nil => simp
  | cons p ps ih =>
    simp only [List.map_cons, List.sum_cons]
    have : p.1 * (T * (if T ≤ g p.2 then 1 else 0)) ≤ p.1 * g p.2 := by
      apply Nat.mul_le_mul_left; split <;> omega
    dsimp only at ih ⊢
    omega

/-- Markov for the per-key DFR numerator (latent-noise / full-key conditioning): `W[DFRnum ≥ T]·T ≤ Σ_k w_k DFRnum(k)`. -/
theorem markov_DFR (q : Int) (a b : Nat) (d : List (Nat × Int)) (m T : Nat) :
    T * sumK (keys d m) (fun k => if T ≤ DFRnum q a b k then 1 else 0) ≤ sumK (keys d m) (fun k => DFRnum q a b k) :=
  markov_keys _ _ T

/-! ### SB2: finite idealised product space -/

/-- Expectation (unnormalised) over the product law: key `k` with weight `w_k` (i.i.d. atoms of `d`), selection mask
    `r` with weight `weight a b r` (independent Bernoulli(a/b)), bit μ ∈ {0,1} with weight 1 each.
    Normaliser `2·b^m·W^m` (`EXP_one`). -/
def EXP (d : List (Nat × Int)) (a b m : Nat) (F : List Int → List Bool → Int → Nat) : Nat :=
  sumK (keys d m) (fun k => ((allMasks m).map (fun r => weight a b r * (F k r 0 + F k r 1))).sum)

theorem EXP_one (d : List (Nat × Int)) (a b m : Nat) (hab : a ≤ b) :
    EXP d a b m (fun _ _ _ => 1) = 2 * b ^ m * total d ^ m := by
  unfold EXP
  rw [sumK_congr _ _ (fun _ => 2 * b ^ m * 1) (fun k => by
    rw [sum_map_congr _ _ (fun r => 2 * weight a b r) (fun r _ => by dsimp only; omega),
      nat_sum_map_mul, weight_total a b hab, Nat.mul_one]), sumK_mul_left, keys_total]

/-- Factorisation (independence): `E[G(k)·H(r)·M(μ)] = E[G]·E[H]·E[M]` (unnormalised). -/
theorem EXP_factor (d : List (Nat × Int)) (a b m : Nat) (G : List Int → Nat) (H : List Bool → Nat) (M : Int → Nat) :
    EXP d a b m (fun k r μ => G k * H r * M μ)
      = sumK (keys d m) G * ((allMasks m).map (fun r => weight a b r * H r)).sum * (M 0 + M 1) := by
  unfold EXP
  show sumK (keys d m) (fun k => ((allMasks m).map (fun r => weight a b r * (G k * H r * M 0 + G k * H r * M 1))).sum) = _
  have inner : ∀ k, ((allMasks m).map (fun r => weight a b r * (G k * H r * M 0 + G k * H r * M 1))).sum
      = (G k * (M 0 + M 1)) * ((allMasks m).map (fun r => weight a b r * H r)).sum := by
    intro k; rw [← nat_sum_map_mul]; apply sum_map_congr; intro r _
    simp only [Nat.mul_add, Nat.add_mul, Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm]
  rw [sumK_congr _ _ _ inner]
  unfold sumK
  rw [sum_map_congr _ _ (fun p => (((allMasks m).map (fun r => weight a b r * H r)).sum * (M 0 + M 1)) * (p.1 * G p.2))
    (fun p _ => by simp only [Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm]), nat_sum_map_mul]
  simp only [Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm]

/-- The failure expectation of the product space is Σ_k w_k DFRnum(k) (message-averaged, latent-noise conditioning
    integrated out). -/
theorem EXP_fail (q : Int) (d : List (Nat × Int)) (a b m : Nat) :
    EXP d a b m (fun k r μ => fbit q μ (maskSum k r)) = sumK (keys d m) (fun k => DFRnum q a b k) := by
  unfold EXP
  apply sumK_congr_mem
  intro p hp
  unfold DFRnum
  rw [keys_length d m p hp]
  apply sum_map_congr
  intro r _
  rw [f2_eq_fbits]

/-- Per key: the inner expectation over (r, μ) of the modular scheme's failures equals `DFRnum` for every well-formed
    public part (A, s). -/
theorem EXP_fail_modular (q : Int) (n : Nat) (d : List (Nat × Int)) (a b m : Nat) (A : List (List Int)) (s : List Int)
    (hrows : ∀ x ∈ A, x.length = n) (hs : s.length = n) (hA : A.length = m) :
    EXP d a b m (fun k r μ => failMod q n A s k r μ) = sumK (keys d m) (fun k => DFRnum q a b k) := by
  unfold EXP
  apply sumK_congr_mem
  intro p hp
  rw [DFRnum_modular q n m A s p.2 a b hrows hs hA (keys_length d m p hp)]

/-- With an additional finite law `pub` of public parts (A, s) (e.g. uniform A, s over ℤ_q, given as a weighted list;
    independence = product weights), the failure expectation is `(Σ w_pub) · Σ_k w_k DFRnum(k)`. -/
theorem EXP_pub_modular (q : Int) (n : Nat) (d : List (Nat × Int)) (a b m : Nat)
    (pub : List (Nat × (List (List Int) × List Int)))
    (hwf : ∀ p ∈ pub, (∀ x ∈ p.2.1, x.length = n) ∧ p.2.2.length = n ∧ p.2.1.length = m) :
    (pub.map (fun p => p.1 * EXP d a b m (fun k r μ => failMod q n p.2.1 p.2.2 k r μ))).sum
      = (pub.map Prod.fst).sum * sumK (keys d m) (fun k => DFRnum q a b k) := by
  rw [sum_map_congr _ _ (fun p => sumK (keys d m) (fun k => DFRnum q a b k) * p.1) (fun p hp => by
    obtain ⟨h1, h2, h3⟩ := hwf p hp
    rw [EXP_fail_modular q n d a b m _ _ h1 h2 h3, Nat.mul_comm]), nat_sum_map_mul, Nat.mul_comm]

/-- Regev's selector ρ = 1/2: every mask has weight 1 (so all `2^m` masks are equally likely). -/
theorem weight_half (r : List Bool) : weight 1 2 r = 1 := by
  induction r with
  | nil => rfl
  | cons x xs ih => cases x <;> simp [weight, ih]

/-! ### T5 setting (corrected: mB ≤ h, not m ≤ h) -/

/-- For each level `L` exactly the moduli q ∈ {4L−2, 4L−1, 4L, 4L+1} have `L q = L`; for them `h ≥ 2L − 1` and
    `L₋ ≥ L`. Hence with `mB = L + Δ`: `h − mB ≥ mB − 2Δ − 1` always, `mB ≤ h` as soon as `Δ ≤ L − 1`, and branch
    disjointness `mB < L + L₋` as soon as `Δ < L` (both hold eventually for fixed Δ and L → ∞). -/
theorem T5_setting (Lv q Δ mB : Int) (hq : q = 4 * Lv - 2 ∨ q = 4 * Lv - 1 ∨ q = 4 * Lv ∨ q = 4 * Lv + 1)
    (hmB : mB = Lv + Δ) :
    L q = Lv ∧ 2 * Lv - 1 ≤ h q ∧ Lv ≤ Lm q ∧ mB - 2 * Δ - 1 ≤ h q - mB
      ∧ (Δ ≤ Lv - 1 → mB ≤ h q) ∧ (Δ < Lv → mB < Lv + Lm q) := by
  have hLq : L q = Lv := by unfold L; omega
  have hh : 2 * Lv - 1 ≤ h q := by unfold h; omega
  have hLm : Lv ≤ Lm q := by unfold Lm; rw [hLq]; split <;> omega
  refine ⟨hLq, hh, hLm, by omega, fun h1 => by omega, fun h1 => by omega⟩

/-- Conversely, no other modulus has level `L`: `L q = Lv` forces q ∈ {4L−2, …, 4L+1}. -/
theorem T5_residues (Lv q : Int) (hL : L q = Lv) :
    q = 4 * Lv - 2 ∨ q = 4 * Lv - 1 ∨ q = 4 * Lv ∨ q = 4 * Lv + 1 := by
  unfold L at hL; omega

end Phase30
