/-
Phase 30.27 (part A): finite count law of ternary keys, thinning of the selector, and ternary DFR on counts.
Finite natural weights only. Key atom law `tern wn w0 wp` = weights for −1, 0, +1 (revision 3: wn = wp = a·W, w0 = (1−p)·W).

  * `binom_succ_mul` (I1), `binom_succ_left_mul` (I2), `binom_symm`: binomial identities.
  * `tri m A B = C(m,A)·C(m−A,B)` (multinomial / nested binomial); `tri_succ` (Pascal), `tri_zero`.
  * `cmass_closed`: key mass of {#(+1) = A, #(−1) = B} = tri m A B · wp^A · wn^B · w0^{m−A−B} (0 if A+B > m).
  * `sumK_counts`: a key sum of g(#(+1), #(−1)) is the count sum Σ_{A,B ≤ m} cmass·g.
  * `thin_sum`: Σ_keys Σ_masks weight·G(selected sum) = Σ over keys of the thinned atom law of G(sum)
    (thinned law: r·w at the atom value, plus (s−r)·total at 0); `law_equiv_sum`: merging atoms of equal value.
  * `binom_thm_keys`: Σ_j C(Δ,j) x^j y^{Δ−j} = (x+y)^Δ, obtained from key masses.
-/
import Phase30Formal.PropH

namespace Phase30

/-! ### Binomial identities -/

/-- I1: `C(n,k+1)·(k+1) = C(n,k)·(n−k)`. -/
theorem binom_succ_mul (n : Nat) : ∀ k, binom n (k + 1) * (k + 1) = binom n k * (n - k) := by
  induction n with
  | zero => intro k; simp [binom]
  | succ n ih =>
    intro k
    cases k with
    | zero =>
      rw [binom_succ_succ, binom_zero_right, binom_zero_right]
      have := ih 0; rw [binom_zero_right] at this; simp only [Nat.zero_add, Nat.mul_one, Nat.sub_zero, Nat.one_mul] at this ⊢
      omega
    | succ k =>
      rw [binom_succ_succ, binom_succ_succ, Nat.add_mul, Nat.add_mul]
      have h1 := ih k
      have h2 := ih (k + 1)
      -- C(n,k+1)(k+2) = C(n,k+1)(k+1) + C(n,k+1) = C(n,k)(n-k) + C(n,k+1)
      have e1 : binom n (k + 1) * (k + 1 + 1) = binom n k * (n - k) + binom n (k + 1) := by
        rw [Nat.mul_add, Nat.mul_one, h1]
      have e2 : binom n (k + 1 + 1) * (k + 1 + 1) = binom n (k + 1) * (n - (k + 1)) := h2
      rw [e1, e2]
      by_cases hk : k + 1 ≤ n
      · have : n + 1 - (k + 1) = (n - (k + 1)) + 1 := by omega
        rw [this]
        have : n - k = (n - (k + 1)) + 1 := by omega
        rw [this, Nat.mul_add, Nat.mul_add]; simp only [Nat.mul_one]; omega
      · have hz : binom n (k + 1 + 1) = 0 := binom_eq_zero _ _ (by omega)
        have h0 : n - (k + 1) = 0 := by omega
        rw [h0, Nat.mul_zero, Nat.add_zero]
        by_cases hk2 : k ≤ n
        · have hn : n = k := by omega
          rw [hn]
          have : binom k (k + 1) = 0 := binom_eq_zero _ _ (by omega)
          rw [this]; simp
        · have z1 : binom n k = 0 := binom_eq_zero _ _ (by omega)
          have z2 : binom n (k + 1) = 0 := binom_eq_zero _ _ (by omega)
          rw [z1, z2]; simp

/-- I2: `C(n+1,k)·(n+1−k) = C(n,k)·(n+1)`. -/
theorem binom_succ_left_mul (n k : Nat) : binom (n + 1) k * (n + 1 - k) = binom n k * (n + 1) := by
  cases k with
  | zero => rw [binom_zero_right, binom_zero_right]; simp
  | succ k =>
    rw [binom_succ_succ, Nat.add_mul]
    have h := binom_succ_mul n k
    -- C(n,k)(n-k) + C(n,k+1)(n-k) = C(n,k+1)(k+1) + C(n,k+1)(n-k) = C(n,k+1)(n+1) if k+1 ≤ n
    have e : n + 1 - (k + 1) = n - k := by omega
    rw [e, ← h, ← Nat.mul_add]
    by_cases hk : k + 1 ≤ n
    · have : k + 1 + (n - k) = n + 1 := by omega
      rw [this]
    · have : binom n (k + 1) = 0 := binom_eq_zero _ _ (by omega)
      rw [this]; simp

theorem binom_self (n : Nat) : binom n n = 1 := by
  induction n with
  | zero => rfl
  | succ n ih => rw [binom_succ_succ, ih, binom_eq_zero n (n + 1) (by omega)]

/-- Symmetry `C(n,k) = C(n,n−k)` for k ≤ n. -/
theorem binom_symm (n : Nat) : ∀ k, k ≤ n → binom n k = binom n (n - k) := by
  induction n with
  | zero =>
    intro k hk
    have : k = 0 := by omega
    subst this; rfl
  | succ n ih =>
    intro k hk
    cases k with
    | zero => rw [binom_zero_right, Nat.sub_zero, binom_self]
    | succ k =>
      rw [binom_succ_succ]
      by_cases hkn : k + 1 ≤ n
      · have e : n + 1 - (k + 1) = (n - (k + 1)) + 1 := by omega
        rw [e, binom_succ_succ, ih k (by omega), ih (k + 1) hkn]
        have : n - k = (n - (k + 1)) + 1 := by omega
        rw [this]; omega
      · have hk' : k = n := by omega
        subst hk'
        rw [Nat.sub_self, binom_zero_right, binom_self, binom_eq_zero k (k + 1) (by omega)]

/-! ### Multinomial (nested binomial) coefficient -/

/-- `tri m A B = C(m,A)·C(m−A,B)` = m!/(A! B! (m−A−B)!) when A + B ≤ m. -/
def tri (m A B : Nat) : Nat := binom m A * binom (m - A) B

theorem tri_zero (m A B : Nat) (h : m < A + B) : tri m A B = 0 := by
  unfold tri
  by_cases hA : A ≤ m
  · rw [binom_eq_zero (m - A) B (by omega), Nat.mul_zero]
  · rw [binom_eq_zero m A (by omega), Nat.zero_mul]

/-- Pascal rule by the first coordinate (−1, 0 or +1). -/
theorem tri_succ (m A B : Nat) :
    tri (m + 1) A B = (if B = 0 then 0 else tri m A (B - 1)) + tri m A B + (if A = 0 then 0 else tri m (A - 1) B) := by
  unfold tri
  cases A with
  | zero =>
    simp only [binom_zero_right, Nat.one_mul, Nat.sub_zero, if_pos rfl, Nat.add_zero]
    cases B with
    | zero => simp [binom_zero_right]
    | succ B => rw [binom_succ_succ, if_neg (by omega)]; simp
  | succ A =>
    simp only [Nat.succ_ne_zero, if_false, Nat.add_sub_cancel]
    rw [binom_succ_succ, Nat.add_mul]
    have e1 : m + 1 - (A + 1) = m - A := by omega
    rw [e1]
    by_cases hA : A + 1 ≤ m
    · have e2 : m - A = (m - (A + 1)) + 1 := by omega
      rw [e2]
      generalize m - (A + 1) = n
      have pas : binom (n + 1) B = (if B = 0 then 0 else binom n (B - 1)) + binom n B := by
        cases B with
        | zero => simp [binom_zero_right]
        | succ B => rw [binom_succ_succ, if_neg (by omega), Nat.add_sub_cancel]
      rw [pas, Nat.mul_add]
      generalize binom m A * binom (n + 1) B = X
      by_cases hB : B = 0
      · simp only [hB, if_true, Nat.mul_zero, Nat.zero_add]; omega
      · simp only [hB, if_false, Nat.mul_add]; omega
    · have hz : binom m (A + 1) = 0 := binom_eq_zero _ _ (by omega)
      rw [hz]; simp only [Nat.zero_mul, Nat.zero_add, Nat.add_zero]
      split <;> simp

/-- Ratio identity: `tri m (A+1) (B+1)·(A+1)(B+1) = tri m A B·(m−A−B)(m−A−B−1)`. -/
theorem tri_ratio (m A B : Nat) :
    tri m (A + 1) (B + 1) * ((A + 1) * (B + 1)) = tri m A B * ((m - A - B) * (m - A - B - 1)) := by
  unfold tri
  have h1 := binom_succ_mul m A
  by_cases hA : A + 1 ≤ m
  · obtain ⟨n, hn⟩ : ∃ n, m - (A + 1) = n := ⟨_, rfl⟩
    have eA : m - A = n + 1 := by omega
    rw [hn, eA, show n + 1 - B - 1 = n - B by omega]
    rw [eA] at h1
    have h2 := binom_succ_mul n B
    have h3 := binom_succ_left_mul n B
    calc binom m (A + 1) * binom n (B + 1) * ((A + 1) * (B + 1))
        = (binom m (A + 1) * (A + 1)) * (binom n (B + 1) * (B + 1)) := by ac_rfl
      _ = (binom m A * (n + 1)) * (binom n B * (n - B)) := by rw [h1, h2]
      _ = binom m A * (binom n B * (n + 1)) * (n - B) := by ac_rfl
      _ = binom m A * (binom (n + 1) B * (n + 1 - B)) * (n - B) := by rw [h3]
      _ = binom m A * binom (n + 1) B * ((n + 1 - B) * (n - B)) := by ac_rfl
  · have hz : binom m (A + 1) = 0 := binom_eq_zero _ _ (by omega)
    rw [hz]
    have : m - A - B - 1 = 0 ∨ m - A - B = 0 := by omega
    rcases this with h | h <;> simp [h]

/-! ### Keys are ternary; reduction of key sums to count sums -/

theorem sumK_congr_mem (K : List (Nat × List Int)) (f g : List Int → Nat) (h : ∀ p ∈ K, f p.2 = g p.2) :
    sumK K f = sumK K g := by
  unfold sumK
  exact sum_map_congr K _ _ (fun p hp => by rw [h p hp])

theorem sumK_le_mem (K : List (Nat × List Int)) (f g : List Int → Nat) (h : ∀ p ∈ K, f p.2 ≤ g p.2) :
    sumK K f ≤ sumK K g := by
  unfold sumK
  exact sum_map_le K _ _ (fun p hp => Nat.mul_le_mul_left p.1 (h p hp))

theorem sumK_rsum (K : List (Nat × List Int)) (n : Nat) (F : Nat → List Int → Nat) :
    sumK K (fun k => rsum n (fun i => F i k)) = rsum n (fun i => sumK K (F i)) := by
  induction n with
  | zero => exact sumK_zero K
  | succ n ih => simp only [rsum]; rw [sumK_add, ih]

theorem sumK_mul_left (K : List (Nat × List Int)) (c : Nat) (f : List Int → Nat) :
    sumK K (fun k => c * f k) = c * sumK K f := by
  unfold sumK
  induction K with
  | nil => rfl
  | cons p rest ih => simp only [List.map_cons, List.sum_cons] at ih ⊢; rw [ih, Nat.mul_add]; ac_rfl

theorem keys_tern (wn w0 wp m : Nat) : ∀ p ∈ keys (tern wn w0 wp) m, Tern p.2 := by
  induction m with
  | zero => intro p hp; simp [keys] at hp; subst hp; intro x hx; simp at hx
  | succ m ih =>
    have gen : ∀ K : List (Nat × List Int), (∀ p ∈ K, Tern p.2) → ∀ p ∈ extend (tern wn w0 wp) K, Tern p.2 := by
      intro K
      induction K with
      | nil => intro _ p hp; simp [extend] at hp
      | cons k rest ihK =>
        obtain ⟨w, kk⟩ := k
        intro hK p hp
        simp only [extend, List.mem_append, List.mem_map] at hp
        rcases hp with ⟨x, hx, rfl⟩ | hp
        · intro y hy
          simp only [List.mem_cons] at hy
          rcases hy with rfl | hy
          · simp only [tern, List.mem_cons, List.mem_singleton, List.not_mem_nil, or_false] at hx
            rcases hx with rfl | rfl | rfl <;> simp
          · exact hK (w, kk) (List.mem_cons_self _ _) y hy
        · exact ihK (fun p hp => hK p (List.mem_cons_of_mem _ hp)) p hp
    exact gen (keys (tern wn w0 wp) m) ih

/-- Key mass of the count pair (#(+1), #(−1)) = (A, B). -/
def cmass (wn w0 wp m A B : Nat) : Nat :=
  sumK (keys (tern wn w0 wp) m) (fun k => if k.count 1 = A ∧ k.count (-1) = B then 1 else 0)

theorem cmass_succ (wn w0 wp m A B : Nat) :
    cmass wn w0 wp (m + 1) A B
      = wn * (if B = 0 then 0 else cmass wn w0 wp m A (B - 1)) + w0 * cmass wn w0 wp m A B
        + wp * (if A = 0 then 0 else cmass wn w0 wp m (A - 1) B) := by
  unfold cmass
  simp only [keys]
  rw [sumK_extend]
  generalize keys (tern wn w0 wp) m = K
  simp only [tern, List.map_cons, List.map_nil, List.sum_cons, List.sum_nil, Nat.add_zero, List.count_cons]
  have e1 : sumK K (fun k => if k.count 1 + (if ((-1 : Int) == 1) = true then 1 else 0) = A
        ∧ k.count (-1) + (if ((-1 : Int) == -1) = true then 1 else 0) = B then 1 else 0)
      = (if B = 0 then 0 else sumK K (fun k => if k.count 1 = A ∧ k.count (-1) = B - 1 then 1 else 0)) := by
    by_cases hB : B = 0
    · rw [if_pos hB]
      rw [sumK_congr _ _ (fun _ => 0) (fun k => by rw [if_neg (by simp; omega)])]; exact sumK_zero _
    · rw [if_neg hB]; apply sumK_congr; intro k
      have : ((k.count 1 + (if ((-1 : Int) == 1) = true then 1 else 0) = A
          ∧ k.count (-1) + (if ((-1 : Int) == -1) = true then 1 else 0) = B)
          ↔ (k.count 1 = A ∧ k.count (-1) = B - 1)) := by simp; omega
      by_cases hc : k.count 1 = A ∧ k.count (-1) = B - 1
      · rw [if_pos (this.mpr hc), if_pos hc]
      · rw [if_neg (fun h' => hc (this.mp h')), if_neg hc]
  have e2 : sumK K (fun k => if k.count 1 + (if ((0 : Int) == 1) = true then 1 else 0) = A
        ∧ k.count (-1) + (if ((0 : Int) == -1) = true then 1 else 0) = B then 1 else 0)
      = sumK K (fun k => if k.count 1 = A ∧ k.count (-1) = B then 1 else 0) := by
    apply sumK_congr; intro k; simp
  have e3 : sumK K (fun k => if k.count 1 + (if ((1 : Int) == 1) = true then 1 else 0) = A
        ∧ k.count (-1) + (if ((1 : Int) == -1) = true then 1 else 0) = B then 1 else 0)
      = (if A = 0 then 0 else sumK K (fun k => if k.count 1 = A - 1 ∧ k.count (-1) = B then 1 else 0)) := by
    by_cases hA : A = 0
    · rw [if_pos hA]
      rw [sumK_congr _ _ (fun _ => 0) (fun k => by rw [if_neg (by simp; omega)])]; exact sumK_zero _
    · rw [if_neg hA]; apply sumK_congr; intro k
      have : ((k.count 1 + (if ((1 : Int) == 1) = true then 1 else 0) = A
          ∧ k.count (-1) + (if ((1 : Int) == -1) = true then 1 else 0) = B)
          ↔ (k.count 1 = A - 1 ∧ k.count (-1) = B)) := by simp; omega
      by_cases hc : k.count 1 = A - 1 ∧ k.count (-1) = B
      · rw [if_pos (this.mpr hc), if_pos hc]
      · rw [if_neg (fun h' => hc (this.mp h')), if_neg hc]
  rw [e1, e2, e3]; omega

/-- **Finite joint count mass** (multinomial / nested binomial):
    `W[#(+1) = A, #(−1) = B] = C(m,A)·C(m−A,B)·wp^A·wn^B·w0^{m−A−B}` (zero when A + B > m). -/
theorem cmass_closed (wn w0 wp : Nat) (m : Nat) :
    ∀ A B, cmass wn w0 wp m A B = tri m A B * wp ^ A * wn ^ B * w0 ^ (m - A - B) := by
  induction m with
  | zero =>
    intro A B
    show 1 * (if [].count (1 : Int) = A ∧ [].count (-1 : Int) = B then 1 else 0) + 0 = _
    simp only [List.count_nil]
    cases A with
    | zero => cases B with
      | zero => simp [tri, binom_zero_right]
      | succ B => simp [tri, binom]
    | succ A => simp [tri, binom]
  | succ m ih =>
    intro A B
    rw [cmass_succ, tri_succ]
    by_cases hAB : A + B ≤ m + 1
    · -- every term carries wp^A wn^B w0^(m+1-A-B)
      have tB : wn * (if B = 0 then 0 else cmass wn w0 wp m A (B - 1))
          = (if B = 0 then 0 else tri m A (B - 1)) * wp ^ A * wn ^ B * w0 ^ (m + 1 - A - B) := by
        by_cases hB : B = 0
        · simp [hB]
        · rw [if_neg hB, if_neg hB, ih]
          have eB : B = (B - 1) + 1 := by omega
          have e0 : m + 1 - A - B = m - A - (B - 1) := by omega
          rw [e0]; conv => rhs; rw [eB]
          rw [Nat.pow_succ, Nat.add_sub_cancel]; ac_rfl
      have t0 : w0 * cmass wn w0 wp m A B = tri m A B * wp ^ A * wn ^ B * w0 ^ (m + 1 - A - B) := by
        rw [ih]
        by_cases h' : A + B ≤ m
        · have e0 : m + 1 - A - B = (m - A - B) + 1 := by omega
          rw [e0, Nat.pow_succ]; ac_rfl
        · rw [tri_zero m A B (by omega)]; simp
      have tA : wp * (if A = 0 then 0 else cmass wn w0 wp m (A - 1) B)
          = (if A = 0 then 0 else tri m (A - 1) B) * wp ^ A * wn ^ B * w0 ^ (m + 1 - A - B) := by
        by_cases hA : A = 0
        · simp [hA]
        · rw [if_neg hA, if_neg hA, ih]
          have eA : A = (A - 1) + 1 := by omega
          have e0 : m + 1 - A - B = m - (A - 1) - B := by omega
          rw [e0]; conv => rhs; rw [eA]
          rw [Nat.pow_succ, Nat.add_sub_cancel]; ac_rfl
      rw [tB, t0, tA]; simp only [Nat.add_mul]
    · have z1 : (if B = 0 then 0 else cmass wn w0 wp m A (B - 1)) = 0 := by
        split
        · rfl
        · rw [ih, tri_zero m A (B - 1) (by omega)]; simp
      have z2 : cmass wn w0 wp m A B = 0 := by rw [ih, tri_zero m A B (by omega)]; simp
      have z3 : (if A = 0 then 0 else cmass wn w0 wp m (A - 1) B) = 0 := by
        split
        · rfl
        · rw [ih, tri_zero m (A - 1) B (by omega)]; simp
      have y1 : (if B = 0 then 0 else tri m A (B - 1)) = 0 := by
        split
        · rfl
        · exact tri_zero m A (B - 1) (by omega)
      have y2 : tri m A B = 0 := tri_zero m A B (by omega)
      have y3 : (if A = 0 then 0 else tri m (A - 1) B) = 0 := by
        split
        · rfl
        · exact tri_zero m (A - 1) B (by omega)
      rw [z1, z2, z3, y1, y2, y3]; simp


/-! ### Reduction of key sums to count sums -/

theorem rsum_ind_left (n c : Nat) (g : Nat → Nat) :
    rsum n (fun A => if c = A then g A else 0) = if c < n then g c else 0 := by
  rw [rsum_congr n _ (fun A => if A = c then g A else 0) (fun A _ => by
    dsimp only
    by_cases h : c = A
    · rw [if_pos h, if_pos h.symm]
    · rw [if_neg h, if_neg (fun h' => h h'.symm)])]
  exact rsum_ind n c g

theorem ind2 (n c1 cn : Nat) (h1 : c1 < n) (h2 : cn < n) (G : Nat → Nat → Nat) :
    rsum n (fun A => rsum n (fun B => (if c1 = A ∧ cn = B then 1 else 0) * G A B)) = G c1 cn := by
  rw [rsum_congr n _ (fun A => if c1 = A then G A cn else 0) (fun A _ => by
    dsimp only
    by_cases hA : c1 = A
    · rw [if_pos hA]
      rw [rsum_congr n _ (fun B => if cn = B then G A B else 0) (fun B _ => by
        dsimp only
        by_cases hB : cn = B
        · rw [if_pos ⟨hA, hB⟩, if_pos hB, Nat.one_mul]
        · rw [if_neg (fun h => hB h.2), if_neg hB, Nat.zero_mul])]
      rw [rsum_ind_left, if_pos h2]
    · rw [if_neg hA]
      rw [rsum_congr n _ (fun _ => 0) (fun B _ => by rw [if_neg (fun h => hA h.1), Nat.zero_mul])]
      exact rsum_zero n)]
  rw [rsum_ind_left, if_pos h1]

/-- A key sum of `G(#(+1), #(−1))` equals the count sum `Σ_{A,B ≤ m} W[A,B]·G(A,B)`. -/
theorem sumK_counts (wn w0 wp m : Nat) (G : Nat → Nat → Nat) :
    sumK (keys (tern wn w0 wp) m) (fun k => G (k.count 1) (k.count (-1)))
      = rsum (m + 1) (fun A => rsum (m + 1) (fun B => cmass wn w0 wp m A B * G A B)) := by
  rw [sumK_congr_mem _ _ (fun k => rsum (m + 1) (fun A => rsum (m + 1) (fun B =>
      (if k.count 1 = A ∧ k.count (-1) = B then 1 else 0) * G A B))) (fun p hp => by
    dsimp only
    have hl := keys_length (tern wn w0 wp) m p hp
    have c1 := List.count_le_length (1 : Int) p.2
    have c2 := List.count_le_length (-1 : Int) p.2
    rw [ind2 (m + 1) _ _ (by omega) (by omega)])]
  rw [sumK_rsum]
  apply rsum_congr; intro A _
  rw [sumK_rsum]
  apply rsum_congr; intro B _
  unfold cmass
  rw [Nat.mul_comm, ← sumK_mul_left]
  apply sumK_congr; intro k; rw [Nat.mul_comm]

/-- Marginal mass of #(+1) for a ternary law. -/
theorem count1_mass (wn w0 wp m j : Nat) :
    sumK (keys (tern wn w0 wp) m) (fun k => if k.count 1 = j then 1 else 0)
      = if j ≤ m then binom m j * wp ^ j * (wn + w0) ^ (m - j) else 0 := by
  rw [← pmass_tern]
  unfold pmass
  apply sumK_congr_mem
  intro p hp
  have := (posSum_tern p.2 (keys_tern wn w0 wp m p hp)).1
  rw [this]
  by_cases h : p.2.count 1 = j
  · rw [if_pos h, if_pos (by rw [h])]
  · rw [if_neg h, if_neg (by omega)]

/-- 1-D reduction: a key sum of `g(#(+1))`. -/
theorem sumK_count1 (wn w0 wp m : Nat) (g : Nat → Nat) :
    sumK (keys (tern wn w0 wp) m) (fun k => g (k.count 1))
      = rsum (m + 1) (fun j => (if j ≤ m then binom m j * wp ^ j * (wn + w0) ^ (m - j) else 0) * g j) := by
  rw [sumK_congr_mem _ _ (fun k => rsum (m + 1) (fun j => if k.count 1 = j then g j else 0)) (fun p hp => by
    dsimp only
    have hl := keys_length (tern wn w0 wp) m p hp
    have c1 := List.count_le_length (1 : Int) p.2
    rw [rsum_ind_left, if_pos (by omega)])]
  rw [sumK_rsum]
  apply rsum_congr; intro j _
  rw [← count1_mass, Nat.mul_comm, ← sumK_mul_left]
  apply sumK_congr; intro k
  by_cases h : k.count 1 = j
  · rw [if_pos h, if_pos h]; simp
  · rw [if_neg h, if_neg h]; simp

theorem count_negList (k : List Int) : (negList k).count 1 = k.count (-1) ∧ (negList k).count (-1) = k.count 1 := by
  induction k with
  | nil => simp [negList]
  | cons x xs ih =>
    simp only [negList, List.map_cons, List.count_cons] at ih ⊢
    rw [ih.1, ih.2]
    constructor
    · by_cases hx : x = -1
      · subst hx; simp
      · have : ¬ (-x = 1) := by omega
        simp [hx, this]
    · by_cases hx : x = 1
      · subst hx; simp
      · have : ¬ (-x = -1) := by omega
        simp [hx, this]

/-- Symmetric ternary law: the count pair is exchangeable. -/
theorem cmass_symm (w w0 m A B : Nat) : cmass w w0 w m A B = cmass w w0 w m B A := by
  unfold cmass
  rw [keys_sym _ (tern_sym w w0) m]
  apply sumK_congr; intro k
  rw [(count_negList k).1, (count_negList k).2]
  by_cases h : k.count (-1) = A ∧ k.count 1 = B
  · rw [if_pos h, if_pos ⟨h.2, h.1⟩]
  · rw [if_neg h, if_neg (fun h' => h ⟨h'.2, h'.1⟩)]

/-- Marginal mass of #(−1) for a symmetric ternary law. -/
theorem countm1_mass (w w0 m j : Nat) :
    sumK (keys (tern w w0 w) m) (fun k => if k.count (-1) = j then 1 else 0)
      = if j ≤ m then binom m j * w ^ j * (w + w0) ^ (m - j) else 0 := by
  rw [keys_sym _ (tern_sym w w0) m, ← count1_mass]
  apply sumK_congr; intro k
  rw [(count_negList k).2]

/-! ### Binomial theorem from key masses -/

theorem sum_ind_count1 (wn w0 wp m : Nat) :
    rsum (m + 1) (fun j => sumK (keys (tern wn w0 wp) m) (fun k => if k.count 1 = j then 1 else 0)) = (wn + w0 + wp) ^ m := by
  rw [← sumK_rsum]
  have : total (tern wn w0 wp) = wn + w0 + wp := by simp [tern, total]; omega
  rw [← this, ← keys_total]
  apply sumK_congr_mem
  intro p hp
  have hl := keys_length (tern wn w0 wp) m p hp
  have c1 := List.count_le_length (1 : Int) p.2
  rw [rsum_ind_left, if_pos (by omega)]

/-- `Σ_{j ≤ Δ} C(Δ,j)·x^j·y^{Δ−j} = (x+y)^Δ`. -/
theorem binom_thm (x y n : Nat) : rsum (n + 1) (fun j => binom n j * x ^ j * y ^ (n - j)) = (x + y) ^ n := by
  have h := sum_ind_count1 0 y x n
  rw [show 0 + y + x = x + y by omega] at h
  rw [← h]
  apply rsum_congr; intro j hj
  rw [count1_mass, if_pos (by omega), Nat.zero_add]

/-! ### Thinning: selected sums of i.i.d. coordinates are i.i.d. sums of a thinned law -/

/-- Thinned atom law: an atom (w, x) is kept with weight r·w; the unselected mass (s−r)·W sits at 0. -/
def thin (r s : Nat) (d : List (Nat × Int)) : List (Nat × Int) :=
  d.map (fun p => (r * p.1, p.2)) ++ [((s - r) * total d, 0)]

/-- Inner selector sum of a fixed key. -/
def selSum (r s : Nat) (k : List Int) (G : Int → Nat) : Nat :=
  ((allMasks k.length).map (fun msk => weight r s msk * G (maskSum k msk))).sum

theorem selSum_cons (r s : Nat) (x : Int) (k : List Int) (G : Int → Nat) :
    selSum r s (x :: k) G = r * selSum r s k (fun y => G (x + y)) + (s - r) * selSum r s k G := by
  unfold selSum
  simp only [List.length_cons, allMasks, List.map_append, List.map_map, nat_sum_append]
  congr 1
  · rw [← nat_sum_map_mul]; congr 1; apply List.map_congr_left; intro msk _
    simp only [Function.comp, weight, maskSum, if_true]; rw [Nat.mul_assoc]
  · rw [← nat_sum_map_mul]; congr 1; apply List.map_congr_left; intro msk _
    simp only [Function.comp, weight, maskSum, Bool.false_eq_true, if_false, Int.zero_add]; rw [Nat.mul_assoc]

theorem sumK_mul_add (K : List (Nat × List Int)) (c c' : Nat) (f g : List Int → Nat) :
    sumK K (fun k => c * f k + c' * g k) = c * sumK K f + c' * sumK K g := by
  rw [sumK_add, sumK_mul_left, sumK_mul_left]

theorem list_sum_const_mul (d : List (Nat × Int)) (c : Nat) :
    (d.map (fun p => p.1 * c)).sum = c * total d := by
  unfold total
  induction d with
  | nil => rfl
  | cons p rest ih => simp only [List.map_cons, List.sum_cons] at ih ⊢; rw [ih, Nat.mul_add, Nat.mul_comm]

theorem thin_sum (r s : Nat) (d : List (Nat × Int)) (m : Nat) :
    ∀ G : Int → Nat, sumK (keys d m) (fun k => selSum r s k G) = sumK (keys (thin r s d) m) (fun k => G k.sum) := by
  induction m with
  | zero => intro G; simp [keys, sumK, selSum, allMasks, weight, maskSum]
  | succ m ih =>
    intro G
    simp only [keys]
    rw [sumK_extend, sumK_extend]
    simp only [selSum_cons, List.sum_cons]
    rw [sum_map_congr d _ (fun p => p.1 * (r * sumK (keys d m) (fun k => selSum r s k (fun y => G (p.2 + y))))
        + p.1 * ((s - r) * sumK (keys d m) (fun k => selSum r s k G))) (fun p _ => by rw [sumK_mul_add, Nat.mul_add])]
    rw [sum_map_add]
    have hR : ∀ F : Int → Nat, ((thin r s d).map (fun p => p.1 * F p.2)).sum
        = (d.map (fun p => (r * p.1) * F p.2)).sum + ((s - r) * total d) * F 0 := by
      intro F; simp [thin, List.map_append, nat_sum_append]; rfl
    rw [hR (fun x => sumK (keys (thin r s d) m) (fun k => G (x + k.sum)))]
    congr 1
    · apply sum_map_congr; intro p _
      rw [ih (fun y => G (p.2 + y))]; ac_rfl
    · rw [list_sum_const_mul, ih G]; simp only [Int.zero_add]; ac_rfl

/-- Two atom laws with the same weight per value give the same key sums of any function of the coordinate sum. -/
def LawEq (d d' : List (Nat × Int)) : Prop :=
  ∀ F : Int → Nat, (d.map (fun p => p.1 * F p.2)).sum = (d'.map (fun p => p.1 * F p.2)).sum

theorem law_equiv_sum (d d' : List (Nat × Int)) (hd : LawEq d d') (m : Nat) :
    ∀ G : Int → Nat, sumK (keys d m) (fun k => G k.sum) = sumK (keys d' m) (fun k => G k.sum) := by
  induction m with
  | zero => intro G; rfl
  | succ m ih =>
    intro G
    simp only [keys]
    rw [sumK_extend, sumK_extend]
    simp only [List.sum_cons]
    rw [sum_map_congr d _ (fun p => p.1 * sumK (keys d' m) (fun k => G (p.2 + k.sum))) (fun p _ => by dsimp only; rw [ih (fun y => G (p.2 + y))])]
    exact hd (fun x => sumK (keys d' m) (fun k => G (x + k.sum)))

/-- The thinned ternary law is again ternary: weights r·w at ±1 and V0 = r·w0 + (s−r)·(2w+w0) at 0. -/
theorem total_tern (wn w0 wp : Nat) : total (tern wn w0 wp) = wn + w0 + wp := by
  simp [tern, total]; omega

theorem thin_tern (r s w w0 : Nat) :
    LawEq (thin r s (tern w w0 w)) (tern (r * w) (r * w0 + (s - r) * (w + w0 + w)) (r * w)) := by
  intro F
  simp only [thin, total_tern]
  simp only [tern, List.map_cons, List.map_nil, List.map_append, List.cons_append, List.nil_append,
    List.sum_cons, List.sum_nil, Nat.add_zero]
  rw [Nat.add_mul]; omega

theorem sum_tern (k : List Int) (hk : Tern k) : k.sum = (k.count 1 : Int) - (k.count (-1) : Int) := by
  induction k with
  | nil => simp
  | cons x xs ih =>
    have hx := hk x (List.mem_cons_self _ _)
    have ih' := ih (fun y hy => hk y (List.mem_cons_of_mem _ hy))
    simp only [List.sum_cons, List.count_cons]
    rcases hx with rfl | rfl | rfl <;> simp <;> omega

end Phase30
