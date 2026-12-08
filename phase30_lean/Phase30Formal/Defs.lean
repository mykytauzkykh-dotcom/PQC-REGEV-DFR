/-
Phase 30 formal verification — definitions (literal model of revision 3, Lean 4 core only, no Mathlib).
Integers are `Int`; `/` and `%` on `Int` are Euclidean division/remainder (`Int.ediv`, `Int.emod`) in Lean 4 core,
so for `0 < q` the remainder `x % q` lies in `[0, q-1]`.
-/
namespace Phase30

/-- `h = floor(q/2)`. -/
def h (q : Int) : Int := q / 2

/-- Cyclic distance `|x|_q = min(r, q - r)` with `r = x mod q ∈ [0, q-1]`. -/
def cyc (q x : Int) : Int := min (x % q) (q - x % q)

/-- Decoder: outputs 0 iff `|d|_q < |d - h|_q`; ties decode as 1. -/
def dec (q d : Int) : Int := if cyc q d < cyc q (d - h q) then 0 else 1

/-- Doubled failure weight for equiprobable bits: `[Dec(s) ≠ 0] + [Dec(s+h) ≠ 1]`. -/
def f2 (q s : Int) : Nat := (if dec q s ≠ 0 then 1 else 0) + (if dec q (s + h q) ≠ 1 then 1 else 0)

/-- `L = floor((q-2)/4) + 1`. -/
def L (q : Int) : Int := (q - 2) / 4 + 1

/-- `L₋ = L + 1` if `q ≡ 1 (mod 4)`, else `L`. -/
def Lm (q : Int) : Int := if q % 4 = 1 then L q + 1 else L q

/-- `2α₊` by residue class: (1, 1, 2, 1) for q ≡ 0, 1, 2, 3 (mod 4). -/
def a2p (q : Int) : Nat := if q % 4 = 2 then 2 else 1

/-- `2α₋` by residue class: (1, 0, 2, 2) for q ≡ 0, 1, 2, 3 (mod 4). -/
def a2m (q : Int) : Nat := if q % 4 = 0 then 1 else if q % 4 = 1 then 0 else 2

/-- Centred representative of `x mod q` in `[-h, h]`, choosing `+h` when `q` is even and the remainder is `h`. -/
def cent (q x : Int) : Int := if x % q ≤ h q then x % q else x % q - q

/-- Positive part sum `U` and negative part sum `V` of a list. -/
def posSum : List Int → Int
  | [] => 0
  | x :: xs => max x 0 + posSum xs

def negSum : List Int → Int
  | [] => 0
  | x :: xs => max (-x) 0 + negSum xs

/-- Sum of the coordinates selected by a mask (positions, so multiplicities are kept).
    Missing mask entries count as unselected. -/
def maskSum : List Int → List Bool → Int
  | [], _ => 0
  | x :: xs, [] => 0 + maskSum xs []
  | x :: xs, b :: bs => (if b then x else 0) + maskSum xs bs

end Phase30
