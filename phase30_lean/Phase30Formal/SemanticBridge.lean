/-
Phase 30.25: scoped semantic-bridge lemmas for A24-03 (no baseline definition is changed; only new lemmas and the new
definitions `stepRHS`, `dot`, `selVec`, `regevU`, `regevV`, `regevD` are added).

  B1  positivity of every selection weight is all that T1-M uses: for ANY weight function that is positive on every mask,
      the weighted failure sum is positive iff U ≥ L or V ≥ L₋ (`T1M_any_positive_weights`). The real-ρ statement itself
      needs real numbers (not available in Lean core without Mathlib) and stays OPEN; see SEMANTIC_BRIDGE_OBLIGATIONS.md.
  B2  finite weighted expectation: the selection weight is the Bernoulli mass a^{#true}(b−a)^{#false}
      (`weight_eq_pow`), it is multiplicative over concatenation (`weight_append`, product/independence structure) and the
      first coordinate has marginal mass a·b^n resp. (b−a)·b^n (`marginal_true`, `marginal_false`).
  B3  one-bit Regev decryption identity in an integer model: with b_i = ⟨a_i,s⟩ + e_i, u = Σ_{r_i=1} a_i,
      v = Σ_{r_i=1} b_i + μ·h, one has v − ⟨u,s⟩ = μ·h + Σ_{r_i=1} e_i exactly (`regev_noise_identity`), hence decryption
      only depends on S = maskSum e r, and f2(S) counts the decryption failures of μ = 0 and μ = 1 (`f2_eq_regev_failures`),
      also after any reduction mod q (`dec_congr`). Sampling distributions of a_i, s, e, r: modelling, OPEN.
  B4  L = ⌈h/2⌉ = (h + 1)/2 (`L_eq_ceil_half_h`, every q).
  B5  the step form fails beyond |s| ≤ h: q = 4, s = 3 (`step_form_fails_beyond_h`).
  B6  m = 0 (outside rev. 3's T1-M, which assumes m ≥ 1): DFRnum = 0, U = V = 0 and both sides of T1-M are false (`T1M_m0`).
-/
import Phase30Formal.Cor7

namespace Phase30

/-! ### B1: any positive mask weights -/

theorem sum_mul_pos_iff (l : List (List Bool)) (wt : List Bool → Nat) (f : List Bool → Nat)
    (hw : ∀ x ∈ l, 0 < wt x) : 0 < (l.map (fun x => wt x * f x)).sum ↔ ∃ x ∈ l, 0 < f x := by
  rw [sum_pos_iff]
  constructor
  · rintro ⟨y, hy, hp⟩
    simp only [List.mem_map] at hy
    obtain ⟨x, hx, rfl⟩ := hy
    exact ⟨x, hx, Nat.pos_of_ne_zero (fun h0 => by rw [h0, Nat.mul_zero] at hp; exact Nat.lt_irrefl 0 hp)⟩
  · rintro ⟨x, hx, hp⟩
    exact ⟨wt x * f x, List.mem_map.mpr ⟨x, hx, rfl⟩, Nat.mul_pos (hw x hx) hp⟩

/-- **B1.** T1-M for an arbitrary weight function that is positive on every mask of the right length. -/
theorem T1M_any_positive_weights (q : Int) (hq : 4 ≤ q) (wt : List Bool → Nat) (e : List Int)
    (hw : ∀ msk, msk.length = e.length → 0 < wt msk) :
    0 < ((allMasks e.length).map (fun msk => wt msk * f2 q (maskSum e msk))).sum ↔ (L q ≤ U q e ∨ Lm q ≤ V q e) := by
  rw [sum_mul_pos_iff (allMasks e.length) wt (fun msk => f2 q (maskSum e msk))
        (fun x hx => hw x (length_of_mem_allMasks _ _ hx))]
  rw [← T1M_core q hq e]
  constructor
  · rintro ⟨x, hx, hp⟩; exact ⟨x, length_of_mem_allMasks _ _ hx, hp⟩
  · rintro ⟨x, hx, hp⟩; exact ⟨x, mem_allMasks _ _ hx, hp⟩

/-! ### B2: the selection weights are i.i.d. Bernoulli(a/b) masses (numerator form) -/

/-- **B2.** `weight a b msk = a^{#true} · (b−a)^{#false}`. -/
theorem weight_eq_pow (a b : Nat) (msk : List Bool) :
    weight a b msk = a ^ (msk.count true) * (b - a) ^ (msk.count false) := by
  induction msk with
  | nil => rfl
  | cons x xs ih =>
    cases x
    · simp only [weight, ih, List.count_cons]
      simp [Nat.pow_succ, Nat.mul_comm, Nat.mul_assoc, Nat.mul_left_comm]
    · simp only [weight, ih, List.count_cons]
      simp [Nat.pow_succ, Nat.mul_comm, Nat.mul_assoc, Nat.mul_left_comm]

/-- **B2.** Product structure: the weight of a concatenation is the product of the weights. -/
theorem weight_append (a b : Nat) (m1 m2 : List Bool) : weight a b (m1 ++ m2) = weight a b m1 * weight a b m2 := by
  induction m1 with
  | nil => simp [weight]
  | cons x xs ih => cases x <;> simp [weight, ih, Nat.mul_assoc]

/-- **B2.** Marginal of the first coordinate: total weight of masks with `r₁ = 1` is `a · bⁿ`. -/
theorem marginal_true (a b : Nat) (hab : a ≤ b) (n : Nat) :
    ((allMasks n).map (fun m => weight a b (true :: m))).sum = a * b ^ n := by
  rw [← weight_total a b hab n, ← nat_sum_map_mul]; rfl

/-- **B2.** Marginal of the first coordinate: total weight of masks with `r₁ = 0` is `(b − a) · bⁿ`. -/
theorem marginal_false (a b : Nat) (hab : a ≤ b) (n : Nat) :
    ((allMasks n).map (fun m => weight a b (false :: m))).sum = (b - a) * b ^ n := by
  rw [← weight_total a b hab n, ← nat_sum_map_mul]; rfl

/-! ### B3: one-bit Regev decryption identity (integer model) -/

def dot : List Int → List Int → Int
  | x :: xs, y :: ys => x * y + dot xs ys
  | _, _ => 0

/-- `Σ_{r_i = 1} a_i` for vectors of length `n` (the zero vector if nothing is selected). -/
def selVec (n : Nat) : List (List Int) → List Bool → List Int
  | a :: as, true :: ms => List.zipWith (· + ·) a (selVec n as ms)
  | _ :: as, false :: ms => selVec n as ms
  | _, _ => List.replicate n 0

/-- Ciphertext `u = Σ_{r_i=1} a_i` for public-key rows `(a_i, e_i)`. -/
def regevU (n : Nat) (rows : List (List Int × Int)) (r : List Bool) : List Int := selVec n (rows.map Prod.fst) r
/-- Ciphertext `v = Σ_{r_i=1} b_i + μ·h` with `b_i = ⟨a_i, s⟩ + e_i`. -/
def regevV (q : Int) (s : List Int) (rows : List (List Int × Int)) (r : List Bool) (μ : Int) : Int :=
  maskSum (rows.map (fun p => dot p.1 s + p.2)) r + μ * h q
/-- Decryption residue `d = v − ⟨u, s⟩` (integer representative). -/
def regevD (q : Int) (n : Nat) (s : List Int) (rows : List (List Int × Int)) (r : List Bool) (μ : Int) : Int :=
  regevV q s rows r μ - dot (regevU n rows r) s

theorem dot_replicate_zero (n : Nat) (s : List Int) : dot (List.replicate n 0) s = 0 := by
  induction n generalizing s with
  | zero => rfl
  | succ n ih => cases s with
    | nil => rfl
    | cons y ys => simp only [List.replicate_succ, dot, ih, Int.zero_mul, Int.zero_add]

theorem dot_zipWith_add (x y s : List Int) (h : x.length = y.length) :
    dot (List.zipWith (· + ·) x y) s = dot x s + dot y s := by
  induction x generalizing y s with
  | nil => cases y with
    | nil => rfl
    | cons _ _ => simp at h
  | cons a as ih => cases y with
    | nil => simp at h
    | cons b bs => cases s with
      | nil => rfl
      | cons c cs =>
        simp only [List.zipWith_cons_cons, dot]
        rw [ih bs cs (by simpa using h), Int.add_mul]; omega

theorem selVec_length (n : Nat) (as : List (List Int)) (r : List Bool) (h : ∀ a ∈ as, a.length = n) :
    (selVec n as r).length = n := by
  induction as generalizing r with
  | nil => cases r <;> simp [selVec]
  | cons a as ih =>
    cases r with
    | nil => simp [selVec]
    | cons x xs =>
      have ha := h a (List.mem_cons_self a as)
      have hr := ih xs (fun b hb => h b (List.mem_cons_of_mem a hb))
      cases x
      · simp only [selVec]; exact hr
      · simp only [selVec, List.length_zipWith, ha, hr, Nat.min_self]

theorem dot_selVec (n : Nat) (as : List (List Int)) (r : List Bool) (s : List Int) (h : ∀ a ∈ as, a.length = n) :
    dot (selVec n as r) s = maskSum (as.map (fun a => dot a s)) r := by
  induction as generalizing r with
  | nil => cases r <;> simp [selVec, maskSum, dot_replicate_zero]
  | cons a as ih =>
    have hr := fun xs => ih xs (fun b hb => h b (List.mem_cons_of_mem a hb))
    cases r with
    | nil =>
      have e0 : ∀ l : List Int, maskSum l [] = 0 := by
        intro l; induction l with
        | nil => rfl
        | cons y ys ihl => simp only [maskSum, ihl, Int.zero_add]
      simp only [selVec, List.map_cons, maskSum, dot_replicate_zero, e0, Int.zero_add]
    | cons x xs =>
      cases x
      · simp only [selVec, List.map_cons, maskSum, hr xs]; simp
      · simp only [selVec, List.map_cons, maskSum, if_true]
        rw [dot_zipWith_add _ _ _ (by rw [h a (List.mem_cons_self a as),
              selVec_length n as xs (fun b hb => h b (List.mem_cons_of_mem a hb))]), hr xs]

theorem maskSum_add (x y : List Int) (r : List Bool) (h : x.length = y.length) :
    maskSum (List.zipWith (· + ·) x y) r = maskSum x r + maskSum y r := by
  induction x generalizing y r with
  | nil => cases y with
    | nil => simp [maskSum]
    | cons _ _ => simp at h
  | cons a as ih => cases y with
    | nil => simp at h
    | cons b bs =>
      cases r with
      | nil => simp only [List.zipWith_cons_cons, maskSum]; rw [ih bs [] (by simpa using h)]; omega
      | cons t ts =>
        simp only [List.zipWith_cons_cons, maskSum]; rw [ih bs ts (by simpa using h)]
        cases t <;> simp <;> omega

/-- **B3. Noise identity.** For public-key rows `(a_i, e_i)` with all `a_i` of length `n`, any secret `s`, any selection
    `r` and any message `μ`: `v − ⟨u, s⟩ = μ·h + Σ_{r_i=1} e_i` (exact integer equality). -/
theorem regev_noise_identity (q : Int) (n : Nat) (s : List Int) (rows : List (List Int × Int)) (r : List Bool) (μ : Int)
    (hlen : ∀ p ∈ rows, p.1.length = n) :
    regevD q n s rows r μ = μ * h q + maskSum (rows.map Prod.snd) r := by
  unfold regevD regevV regevU
  have hb : rows.map (fun p => dot p.1 s + p.2)
      = List.zipWith (· + ·) ((rows.map Prod.fst).map (fun a => dot a s)) (rows.map Prod.snd) := by
    induction rows with
    | nil => rfl
    | cons p ps ih => simp only [List.map_cons, List.zipWith_cons_cons]; rw [ih (fun x hx => hlen x (List.mem_cons_of_mem p hx))]
  rw [hb, maskSum_add _ _ _ (by simp), dot_selVec n _ r s (by
    intro a ha; simp only [List.mem_map] at ha; obtain ⟨p, hp, rfl⟩ := ha; exact hlen p hp)]
  omega

theorem dec_congr (q x y : Int) (e : x % q = y % q) : dec q x = dec q y := by
  have e1 : (x - h q) % q = (y - h q) % q := by rw [Int.sub_emod, e, ← Int.sub_emod]
  unfold dec; rw [cyc_congr q x y e, cyc_congr q _ _ e1]

/-- **B3.** `f2(S)` = number of decryption failures over the two messages, for the residue `d` of the integer model,
    and the same after reducing `d` modulo q. -/
theorem f2_eq_regev_failures (q : Int) (n : Nat) (s : List Int) (rows : List (List Int × Int)) (r : List Bool)
    (hlen : ∀ p ∈ rows, p.1.length = n) :
    f2 q (maskSum (rows.map Prod.snd) r)
      = (if dec q (regevD q n s rows r 0 % q) ≠ 0 then 1 else 0) + (if dec q (regevD q n s rows r 1 % q) ≠ 1 then 1 else 0) := by
  rw [dec_congr q _ (regevD q n s rows r 0) (Int.emod_emod_of_dvd _ (Int.dvd_refl q)),
      dec_congr q _ (regevD q n s rows r 1) (Int.emod_emod_of_dvd _ (Int.dvd_refl q)),
      regev_noise_identity q n s rows r 0 hlen, regev_noise_identity q n s rows r 1 hlen]
  unfold f2
  rw [Int.zero_mul, Int.zero_add, Int.one_mul, Int.add_comm (h q)]

/-! ### B4, B5, B6 -/

/-- **B4.** `L = ⌈h/2⌉ = (h + 1)/2` (Euclidean division); holds for every integer q, in particular q ≥ 4. -/
theorem L_eq_ceil_half_h (q : Int) : L q = (h q + 1) / 2 := by
  unfold L h; omega

/-- Right-hand side of the step form (Lemma 1). -/
def stepRHS (q s : Int) : Nat :=
  if -L q < s ∧ s < L q then 0 else if s = L q then a2p q else if s = -L q then a2m q else 2

theorem step_form_rhs (q s : Int) (hq : 4 ≤ q) (h1 : -h q ≤ s) (h2 : s ≤ h q) : f2 q s = stepRHS q s :=
  step_form q s hq h1 h2

/-- **B5.** The step form is false beyond `|s| ≤ h`: for q = 4 (h = 2) and s = 3, f2 = 1 but the formula gives 2. -/
theorem step_form_fails_beyond_h : h 4 < 3 ∧ f2 4 3 = 1 ∧ stepRHS 4 3 = 2 ∧ f2 4 3 ≠ stepRHS 4 3 := by decide

/-- **B6.** m = 0: no failure, U = V = 0, and both sides of T1-M are false. -/
theorem T1M_m0 (q : Int) (hq : 4 ≤ q) (a b : Nat) :
    DFRnum q a b [] = 0 ∧ U q [] = 0 ∧ V q [] = 0 ∧ U q [] < L q ∧ V q [] < Lm q := by
  have h1 := L_pos q hq; have h2 := L_le_Lm q
  refine ⟨?_, rfl, rfl, ?_, ?_⟩
  · show ((allMasks 0).map (fun msk => weight a b msk * f2 q (maskSum [] msk))).sum = 0
    have hz : f2 q 0 = 0 := f2_zero_window q 0 hq (by omega) (by omega)
    simp [allMasks, maskSum, hz]
  · show (0 : Int) < L q; omega
  · show (0 : Int) < Lm q; omega

end Phase30
