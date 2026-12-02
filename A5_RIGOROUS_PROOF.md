# Removing assumption A5: rigorous enclosures for exp, π, √, erfc and ln (Phase 29.2; corrected in Phase 29.3)

> Phase-29.3 changes: §3 (square root) rewritten after AUD29.2-01 — the Phase-29.2 code raised `ValueError` for arguments
> ≥ 2^(2p+10); §6 (atanh remainder) re-indexed after AUD29.2-02 — the Phase-29.2 text was ambiguous/incorrect as written,
> the code was correct; §2 now names the squaring helper. The Phase-29.2 version of this file is kept in git (69d2755).

Code: `src/rigorous_interval.py`; used by `dgauss_bracket`, `rgauss_bracket`, `_erfc_bracket`, `_pi_bracket` in
`src/certified.py` (the Phase-18 versions are kept as `*_phase18`). This document is the proof the code relies on. It was written
and checked by an AI system; **it has not been checked by a human and is not formally verified.**

## 0. What A5 was and why it failed
A5 said: the rounding allowances in the Phase-18 `_erfc_bracket` dominate the accumulated rounding error. That was a heuristic.
The Phase-29.2 audit point is **confirmed**: in the continued-fraction branch, `(-(y*y)).exp()` is evaluated in a round-half-even
context of P = prec + 40 digits. The product y·y is rounded to P digits, i.e. it carries an absolute error up to ½·10^{⌊log10 y²⌋+1−P},
which becomes a relative error of the same size in exp(−y²); `_widen` only covers the rounding of `exp` itself (10^{1−P}) and the
CF allowance is 4(N+2)·10^{1−P}. For y = 500.1234567890… (173 significant digits, prec = 120, P = 160) the rounding of y² is
≈ 5·10^{−155} relative, ~10× the allowance: the reference value lies 3.0·10⁻¹⁵⁵ (relative) **below** the computed lower bound
(`phase29_2/erfc_reproduce.json`). The π bracket (“10·K ulps”) and the series allowance were heuristic in the same way.

## 1. Arithmetic model (assumption A1 only)
All numbers are Python `Fraction`s (exact rationals). An interval [a, b] is a pair of rationals. After an operation the exact result
endpoints are rounded **outward** to p significant bits: `rd(x) = ⌊x·2^s⌋/2^s`, `ru(x) = ⌈x·2^s⌉/2^s` with s = p − 1 − ⌊log2|x|⌋,
computed by integer floor division (`_ilog2` is exact: it corrects the bit-length estimate by one integer comparison).
* **Lemma 1.1.** rd(x) ≤ x ≤ ru(x), both dyadic, ru(x) − rd(x) ≤ 2^{1−p}|x|. (Floor/ceiling of an exact rational.)
* **Lemma 1.2 (inclusion).** For intervals A, B and ∘ ∈ {+, −, ×, ÷} (0 ∉ B for ÷), the returned interval contains a∘b for all
  a ∈ A, b ∈ B. Proof: + and − are monotone in each argument; for × and ÷ the extreme values of a bilinear (resp. a/b on a box
  with b of fixed sign) function on a box are attained at corners; the code takes min/max over the four corners, exactly, then
  rounds outward (Lemma 1.1).
Nothing else is assumed: no IEEE-754, no `decimal`, no libm.

## 2. exp(−a), a ≥ 0 rational (fact E)
Choose k ≥ 0 minimal with t = a/2^k ≤ ½ (exact). For 0 ≤ t ≤ ½ the terms t^j/j! of e^{−t} = Σ(−t)^j/j! strictly decrease (ratio t/(j+1) < 1),
so by the alternating series theorem e^{−t} lies between any two consecutive partial sums S_{j−1}, S_j. The code encloses each term
and each partial sum by Lemma 1.2 and returns the hull of the enclosures of S_{j−1} and S_j once the last term is < 2^{−(pw+8)};
hence the result contains e^{−t}. Then e^{−a} = (e^{−t})^{2^k}; for a positive interval [l, h], x ↦ x² is increasing, so
[rd(l²), ru(h²)] contains the square of every point (helper `_square_pos`; the upper end must be rounded **up** — rounding it
down is a real defect: x = 1 + 2^{1−p} has p bits, x² = 1 + 2^{2−p} + 2^{2−2p} has 2p − 1 bits and rd(x²) < x²). Induction over the k squarings gives an enclosure of e^{−a}. ∎
Working precision pw = p + 2k + 24 (each squaring at most doubles relative width) affects only the width, never validity.
For an interval argument [α, β] ⊂ [0, ∞): e^{−x} is decreasing, so [lo(e^{−β}), hi(e^{−α})] encloses it.

## 3. π (fact P) and √ (integer square roots)
π = 16 arctan(1/5) − 4 arctan(1/239) (Machin). arctan(1/n) = Σ (−1)^j/((2j+1)n^{2j+1}) has strictly decreasing terms for n ≥ 2, so
it lies between consecutive partial sums, which are computed **exactly** as rationals; the linear combination is enclosed by Lemma 1.2.
For √ (Phase 29.3): `sqrt_interval([lo, hi])` requires 0 ≤ lo ≤ hi (otherwise `ValueError`) and bounds each end separately,
since √ is increasing. For an exact rational a > 0 let e = ⌊log₂ a⌋ and s = 2p + 8 − e rounded **up** to an even integer;
s may be negative. Then a·2^s ≥ 2^{2p+8}, and with N₋ = ⌊a·2^s⌋, N₊ = ⌈a·2^s⌉ (exact integer floor/ceiling of a rational):
  ⌊√N₋⌋·2^{−s/2} ≤ √(a·2^s)·2^{−s/2} = √a ≤ ⌈√N₊⌉·2^{−s/2},
because N₋ ≤ a2^s ≤ N₊, √ is increasing, `isqrt` returns ⌊√N⌋ exactly and ⌈√N⌉ = ⌊√N⌋ + [⌊√N⌋² < N], and 2^{−s/2} is an exact
dyadic factor (s even; for s < 0 it is the integer 2^{|s|/2}). a = 0 gives 0 exactly. The result is then rounded outward to p bits.
**Width.** N₋ ≥ 2^{2p+8} gives √N₋ ≥ 2^{p+4}; the floor of a·2^s changes √ by a relative factor ≤ 2^{−(2p+9)}, the floor of the root by
< 1, i.e. relative ≤ 2^{−(p+4)}; the same for the upper end; outward rounding adds ≤ 2^{1−p} at each end. Hence for a point interval
the relative width is ≤ 2^{2−p} + 2^{−(p+2)} < 2^{3−p}. (The mechanical change s := max(0, s) would also be valid and at least as
precise — for a ≥ 2^{2p+8} it uses N = a itself — but it does integer square roots of numbers with up to log₂ a bits; the even
signed scale keeps N at about 2p + 8 bits.) **Previous defect:** the Phase-29.2 code used one non-negative scale computed from
hi and evaluated `1 << s`, which raised `ValueError: negative shift count` for log₂ hi ≥ 2p + 10, and for very wide intervals lost
precision at the lower end (never invalid). In the study √ is applied only to π and 2 (log₂ = 1), so no earlier result was affected.

## 4. erfc(y), 0 < y ≤ 8: power series (fact S)
√π/2 · erf(y) = Σ_{k≥0} (−1)^k t_k with t_k = y^{2k+1}/(k!(2k+1)) > 0.
t_{k+1}/t_k = y²(2k+1)/((k+1)(2k+3)) < y²/(k+1) ≤ 1 for k + 1 ≥ y². So from index k₀ = ⌊y²⌋ + 1 on the tail is alternating with
decreasing terms, and the full sum lies between S_{n−1} and S_n for every n ≥ k₀. The code stops only when n ≥ k₀ (and the term is
below 2^{−(pw+8)}), returns the hull of the two enclosures, multiplies by the enclosure of 2/√π (§3) and subtracts from 1. ∎
Cancellation (largest term ≈ e^{y²}, result ≈ e^{−y²}) only widens the interval; the working precision pw = p + 3y² + 40 bits keeps
the final relative width near 2^{−p} for y ≤ 8 (tested). Validity does not depend on pw.

## 5. erfc(y), y > 8: continued fraction (fact C) — proof without a convergence theorem
Let iⁿerfc denote the repeated integrals: i^{−1}erfc(y) = (2/√π)e^{−y²}, i⁰erfc = erfc, iⁿerfc(y) = ∫_y^∞ i^{n−1}erfc(t) dt.
For real y all of them are **positive** (integrals of positive functions). They satisfy (DLMF 7.18.7, integration by parts)
  2n·iⁿerfc(y) = i^{n−2}erfc(y) − 2y·i^{n−1}erfc(y),  n ≥ 1.
Put ρ_n = i^{n−1}erfc(y)/iⁿerfc(y) > 0. Dividing the recurrence by i^{n−1}erfc gives ρ_{n−1} = 2y + 2n/ρ_n, and with T_n := ρ_n/2 > 0:
  T_{n−1} = y + (n/2)/T_n,  n ≥ 1;  T_0 = ρ_0/2 = e^{−y²}/(√π·erfc(y)).
Hence erfc(y) = e^{−y²}/(√π K) with K = T_0, and for every N ≥ 1, K = Φ_1∘Φ_2∘…∘Φ_N(T_N) where Φ_n(t) = y + (n/2)/t.
Each Φ_n is strictly decreasing on (0, ∞) and maps (0, ∞) into (y, ∞); T_N = Φ_{N+1}(T_{N+1}) ∈ (y, ∞). The composition
G = Φ_1∘…∘Φ_N is monotone on (y, ∞], so K = G(T_N) lies between G(y) and G(∞) = Φ_1∘…∘Φ_{N−1}(y). These are exactly the
code's `cf(N)` and `cf(N−1)`. **So K ∈ hull(cf(N−1), cf(N)) for every N ≥ 1**, which the code evaluates by Lemma 1.2. ∎
Convergence of the continued fraction is needed only for the bracket to become narrow (the code doubles N until the relative
width is below 2^{−(p+4)}, or stops at N = 2¹⁷ with a valid but wider bracket). e^{−y²} uses §2 with y² enclosed exactly, which
removes the defect of §0.

## 6. ln and log10 (used for the extreme-value brackets)
x = m·2^e with 1 ≤ m < 2 (exact). ln m = 2 atanh(z), z = (m − 1)/(m + 1) ∈ [0, ⅓) (never negative, so no negative-argument case
arises); ln 2 = 2 atanh(⅓). With atanh(z) = Σ_{k≥0} z^{2k+1}/(2k+1), the remainder after the first **n** terms (k = 0, …, n − 1) is
  R_n = Σ_{k≥n} z^{2k+1}/(2k+1) ≤ (1/(2n+1)) Σ_{k≥n} z^{2k+1} = z^{2n+1} / ((2n+1)(1 − z²)),
and after the terms k = 0, …, n (n + 1 terms) it is ≤ z^{2n+3}/((2n+3)(1 − z²)). `_atanh_exact` returns [S, S + z^{2n+1}/((2n+1)(1−z²))]
with S the sum of the first n terms — the first form. (The Phase-29.2 text said "tail after n terms ≤ z^{2n+3}/((2n+3)(1 − z²))",
which is the bound for n + 1 terms; read literally it is too small. The code was not affected.) Partial sums and tails are exact
rationals; log10 x = ln x / ln 10 by Lemma 1.2. ∎

## 7. Gaussian brackets built on §1–5
* D_{ℤ,σ}: ρ(x) = e^{−x²/(2σ²)} with σ = the exact binary value of the float width, so the argument is an exact rational (§2).
  Tail: for t = τ + 1, Σ_{x≥t} ρ(x) ≤ ρ(t)/(1 − e^{−t/σ²}) because ρ(x+1)/ρ(x) = e^{−(2x+1)/(2σ²)} ≤ e^{−t/σ²} for x ≥ t.
* round(N(0, s²)): P(0) = 1 − erfc(1/(2s√2)), P(±k) = ½[erfc((2k−1)/(2s√2)) − erfc((2k+1)/(2s√2))], outside mass
  erfc((2τ+1)/(2s√2)); s√2 is enclosed by §3 and erfc is decreasing, so its bounds are taken at the opposite ends of the argument
  interval.
* Normalisation: untruncated p(x) ∈ [ρ_lo/(Z_hi + T_hi), ρ_hi/Z_lo], truncated p_W(x) ∈ [ρ_lo/Z_hi, ρ_hi/Z_lo], outside mass ≤ T_hi/Z_lo,
  with exact rational sums and outward rounding. `_finish_bracket` rejects inconsistent inputs (ρ_lo > ρ_hi, Z_lo ≤ 0).

## 8. What remains assumed
* A1 (exact `int`/`Fraction` arithmetic) — the only assumption of §1–7.
* The recurrence and positivity in §5 are classical analysis (DLMF 7.18.7 and the definition of iⁿerfc); we did not re-derive
  DLMF 7.18.7 here beyond the integration-by-parts sketch.
* A2–A3 still apply to the **float route** (`float_dfr_certified`) and to the per-key float sums; A4 (decimal) still applies to
  certified Chernoff bounds (`log_chernoff_certified`) and to the old `log10_bracket`; the interval route for DFR certificates and the
  Gaussian brackets no longer use A4 or A5.
* No formal proof assistant was used (Lean, Coq, Isabelle unavailable). Arb, MPFR, python-flint and mpmath are not installed;
  no comparison with them was possible.
