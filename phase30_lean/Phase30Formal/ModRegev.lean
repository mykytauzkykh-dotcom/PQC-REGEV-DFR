/-
Phase 30.29 — SB3(i): explicit modular one-bit Regev scheme with enforced dimensions.

Fresh definitions (the SemanticBridge definitions `dot`, `selVec`, `regevD`, `regev_noise_identity`, `dec_congr` are
reused unchanged, not redefined). Parameters: modulus q ≥ 4, dimension n, number of samples m; a full key consists of the
public matrix A (m rows of length n), the secret s (length n) and the noise e (length m); a ciphertext is produced from a
selection mask r (length m) and a bit μ ∈ {0,1}. All arithmetic of the scheme is reduced modulo q:
  b_i = (⟨a_i, s⟩ + e_i) mod q,  u = (Σ_{r_i=1} a_i) mod q (coordinatewise),  v = (Σ_{r_i=1} b_i + μ·h) mod q,
  Dec = dec_q((v − ⟨u, s⟩) mod q).
Main results: the modular decryption equals the integer decoder applied to `μ·h + Σ_{r_i=1} e_i` (for both bits), so the
number of failures over the two bits is `f2 q (Σ_{r_i=1} e_i)`, and the DFR numerator computed through the modular scheme
equals `DFRnum q a b e` for every well-formed A and s. Scope: a fixed full key (A, s, e); no statement about
public-key-only conditioning, about any implementation, or about security.
-/
import Phase30Formal.SemanticBridge
import Phase30Formal.PerKey

namespace Phase30

/-- Well-formed dimensions of one key and one encryption: every row of A has length n, `s` has length n,
    `A`, `e` and `r` have length m. (`s.length = n` is part of the definition of the scheme; the identity below does not
    need it, but it is enforced so that `⟨a_i, s⟩` is a genuine length-n inner product.) -/
structure WF (n m : Nat) (A : List (List Int)) (s e : List Int) (r : List Bool) : Prop where
  rows : ∀ a ∈ A, a.length = n
  slen : s.length = n
  alen : A.length = m
  elen : e.length = m
  rlen : r.length = m

/-- Coordinatewise reduction modulo q. -/
def modv (q : Int) (x : List Int) : List Int := x.map (fun t => t % q)

/-- Public key `b_i = (⟨a_i, s⟩ + e_i) mod q`, computed row by row (lengths are equal under `WF`). -/
def pkB (q : Int) (A : List (List Int)) (s e : List Int) : List Int :=
  List.zipWith (fun a ei => (dot a s + ei) % q) A e

/-- Ciphertext `u = (Σ_{r_i=1} a_i) mod q`. -/
def ctU (q : Int) (n : Nat) (A : List (List Int)) (r : List Bool) : List Int := modv q (selVec n A r)

/-- Ciphertext `v = (Σ_{r_i=1} b_i + μ·h) mod q`. -/
def ctV (q : Int) (A : List (List Int)) (s e : List Int) (r : List Bool) (μ : Int) : Int :=
  (maskSum (pkB q A s e) r + μ * h q) % q

/-- Decryption `dec_q((v − ⟨u, s⟩) mod q)`. -/
def decMod (q : Int) (n : Nat) (A : List (List Int)) (s e : List Int) (r : List Bool) (μ : Int) : Int :=
  dec q ((ctV q A s e r μ - dot (ctU q n A r) s) % q)

/-- Failure indicator of the modular scheme for bit μ. -/
def failMod (q : Int) (n : Nat) (A : List (List Int)) (s e : List Int) (r : List Bool) (μ : Int) : Nat :=
  if decMod q n A s e r μ ≠ μ then 1 else 0

theorem dot_emod (q : Int) (x s : List Int) : dot (modv q x) s % q = dot x s % q := by
  induction x generalizing s with
  | nil => cases s <;> rfl
  | cons a as ih =>
    cases s with
    | nil => rfl
    | cons y ys =>
      simp only [modv, List.map_cons, dot] at ih ⊢
      rw [Int.add_emod, ih ys, Int.mul_emod, Int.emod_emod_of_dvd _ (Int.dvd_refl q), ← Int.mul_emod,
        ← Int.add_emod]

theorem maskSum_emod (q : Int) (x : List Int) (r : List Bool) : maskSum (modv q x) r % q = maskSum x r % q := by
  induction x generalizing r with
  | nil => rfl
  | cons a as ih =>
    cases r with
    | nil =>
      simp only [modv, List.map_cons, maskSum] at ih ⊢
      rw [Int.add_emod, ih [], ← Int.add_emod]
    | cons t ts =>
      simp only [modv, List.map_cons, maskSum] at ih ⊢
      rw [Int.add_emod, ih ts]
      cases t
      · simp
      · simp only [if_true]; rw [Int.emod_emod_of_dvd _ (Int.dvd_refl q), ← Int.add_emod]

theorem pkB_eq (q : Int) (A : List (List Int)) (s e : List Int) (hl : A.length = e.length) :
    pkB q A s e = modv q ((List.zip A e).map (fun p => dot p.1 s + p.2)) := by
  induction A generalizing e with
  | nil => rfl
  | cons a as ih =>
    cases e with
    | nil => simp at hl
    | cons ei es =>
      simp only [pkB, List.zipWith_cons_cons, List.zip_cons_cons, List.map_cons, modv] at ih ⊢
      rw [ih es (by simpa using hl)]

/-- **SB3(i), core.** Under well-formed dimensions the modular residue `(v − ⟨u,s⟩) mod q` equals
    `(μ·h + Σ_{r_i=1} e_i) mod q`. -/
theorem modRes_eq (q : Int) (n m : Nat) (A : List (List Int)) (s e : List Int) (r : List Bool) (μ : Int)
    (wf : WF n m A s e r) :
    (ctV q A s e r μ - dot (ctU q n A r) s) % q = (μ * h q + maskSum e r) % q := by
  have hAe : A.length = e.length := by rw [wf.alen, wf.elen]
  have hrows : ∀ p ∈ List.zip A e, p.1.length = n := by
    intro p hp; exact wf.rows p.1 (List.of_mem_zip hp).1
  have hid := regev_noise_identity q n s (List.zip A e) r μ hrows
  rw [List.map_snd_zip A e (by omega)] at hid
  unfold regevD regevV regevU at hid
  rw [List.map_fst_zip A e (by omega)] at hid
  unfold ctV ctU
  rw [← hid, pkB_eq q A s e hAe]
  rw [Int.sub_emod, Int.emod_emod_of_dvd _ (Int.dvd_refl q), Int.add_emod, maskSum_emod, ← Int.add_emod,
    dot_emod, ← Int.sub_emod]

/-- **SB3(i).** The modular decryption equals the integer decoder at `μ·h + Σ_{r_i=1} e_i`. -/
theorem decMod_eq (q : Int) (n m : Nat) (A : List (List Int)) (s e : List Int) (r : List Bool) (μ : Int)
    (wf : WF n m A s e r) : decMod q n A s e r μ = dec q (μ * h q + maskSum e r) := by
  unfold decMod
  exact dec_congr q _ _ (by rw [modRes_eq q n m A s e r μ wf, Int.emod_emod_of_dvd _ (Int.dvd_refl q)])

/-- **SB3(i), both bits.** Failures of the modular scheme over the two bits = `f2 q (Σ_{r_i=1} e_i)`; per bit it is
    `fbit`. -/
theorem failMod_bits (q : Int) (n m : Nat) (A : List (List Int)) (s e : List Int) (r : List Bool)
    (wf : WF n m A s e r) :
    failMod q n A s e r 0 = fbit q 0 (maskSum e r) ∧ failMod q n A s e r 1 = fbit q 1 (maskSum e r) := by
  unfold failMod fbit
  rw [decMod_eq q n m A s e r 0 wf, decMod_eq q n m A s e r 1 wf, Int.zero_mul, Int.zero_add, Int.add_comm (1 * h q), Int.add_zero]
  exact ⟨rfl, rfl⟩

theorem failMod_f2 (q : Int) (n m : Nat) (A : List (List Int)) (s e : List Int) (r : List Bool)
    (wf : WF n m A s e r) :
    failMod q n A s e r 0 + failMod q n A s e r 1 = f2 q (maskSum e r) := by
  obtain ⟨h0, h1⟩ := failMod_bits q n m A s e r wf
  rw [h0, h1, f2_eq_fbits]

/-- **SB3(i), fixed full key.** For a key with well-formed A (m rows of length n), s (length n) and e (length m), the
    message-averaged failure numerator computed through the modular scheme, summed over all selection masks with weight
    `weight a b`, equals `DFRnum q a b e`. In particular it does not depend on A or s. -/
theorem DFRnum_modular (q : Int) (n m : Nat) (A : List (List Int)) (s e : List Int) (a b : Nat)
    (hrows : ∀ x ∈ A, x.length = n) (hs : s.length = n) (hA : A.length = m) (he : e.length = m) :
    DFRnum q a b e
      = ((allMasks m).map (fun r => weight a b r * (failMod q n A s e r 0 + failMod q n A s e r 1))).sum := by
  unfold DFRnum
  rw [he]
  congr 1
  apply List.map_congr_left
  intro r hr
  rw [failMod_f2 q n m A s e r ⟨hrows, hs, hA, he, length_of_mem_allMasks m r hr⟩]

/-- The modular decryption is a bit. -/
theorem decMod_bit (q : Int) (n : Nat) (A : List (List Int)) (s e : List Int) (r : List Bool) (μ : Int) :
    decMod q n A s e r μ = 0 ∨ decMod q n A s e r μ = 1 := dec_cases q _

/-- Ciphertext coordinates lie in `[0, q)`. -/
theorem ctU_range (q : Int) (hq : 0 < q) (n : Nat) (A : List (List Int)) (r : List Bool) :
    ∀ x ∈ ctU q n A r, 0 ≤ x ∧ x < q := by
  intro x hx
  unfold ctU modv at hx
  obtain ⟨y, -, rfl⟩ := List.mem_map.1 hx
  exact ⟨Int.emod_nonneg y (by omega), Int.emod_lt_of_pos y hq⟩

/-- A concrete well-formed instance, evaluated by the kernel: q = 8, n = 2, m = 3, both bits decrypt correctly for this
    mask and the failure count agrees with `f2`. -/
theorem modRegev_example :
    decMod 8 2 [[1, 2], [3, 5], [7, 0]] [2, 3] [1, 0, -1] [true, false, true] 0 = 0 ∧
    decMod 8 2 [[1, 2], [3, 5], [7, 0]] [2, 3] [1, 0, -1] [true, false, true] 1 = 1 ∧
    failMod 8 2 [[1, 2], [3, 5], [7, 0]] [2, 3] [1, 1, 1] [true, true, true] 0
      + failMod 8 2 [[1, 2], [3, 5], [7, 0]] [2, 3] [1, 1, 1] [true, true, true] 1 = f2 8 3 := by decide

/-- Why the dimension hypotheses are needed: `dot` silently truncates, so on malformed input it is not an inner product of
    the intended length (here a length-2 row against a length-1 secret). Recorded as a guard, not used as evidence. -/
theorem dot_truncates : dot [1, 1] [5] = 5 := by decide

end Phase30
