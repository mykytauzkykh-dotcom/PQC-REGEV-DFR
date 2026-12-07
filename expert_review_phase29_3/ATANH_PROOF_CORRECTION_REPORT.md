# atanh remainder: proof correction report (Phase 29.3, audit point AUD29.2-02)

Audit point raised by another AI system (relayed by the author); not a human review.
**Classification: documentation imprecision (incorrect as literally written) — not a mathematical error in the algorithm and not a
software defect.** Verdict: **CONFIRMED** for the text, **REFUTED** for the code.

## 1. What the Phase-29.2 texts said
* `A5_RIGOROUS_PROOF.md` §6: "atanh(z) = Σ z^{2k+1}/(2k+1) has positive terms and tail after n terms ≤ z^{2n+3}/((2n+3)(1 − z²))".
* Docstring of `_atanh_exact`: "[S_n, S_n + tail] … tail ≤ z^(2n+3)/((2n+3)(1 − z^2))" without saying what S_n contains.
Read with "n terms" = k = 0, …, n − 1, the bound z^{2n+3}/(2n+3) is the bound for n + 1 terms and is **too small**: e.g. z = 1/3, n = 3:
z⁹/(9·(8/9)) ≈ 6.4·10⁻⁶ < R₃ ≈ 7.15·10⁻⁵ (the correct bound gives 7.35·10⁻⁵) (test `test_atanh_wrong_index_would_be_too_small`).

## 2. Correct statement
R_n := Σ_{k≥n} z^{2k+1}/(2k+1) ≤ (1/(2n+1)) Σ_{k≥n} z^{2k+1} = z^{2n+1}/((2n+1)(1 − z²)) after the n terms k = 0, …, n − 1, and
≤ z^{2n+3}/((2n+3)(1 − z²)) after the n + 1 terms k = 0, …, n.

## 3. What the code does (unchanged)
```python
s = 0; t = z; k = 0
while True:
    s += t / (2k+1)          # adds term k
    k += 1                   # now s = sum of the first k terms (indices 0..k-1)
    t = t * z * z            # t = z^(2k+1)
    tail = t / ((2k+1)(1 - z^2))   # = z^(2n+1)/((2n+1)(1-z^2)) with n = k terms summed  -> first (correct) form
    if tail < eps: return s, s + tail
```
So the code uses the correct bound. Verified exactly in `test_atanh_tail_bound_indexing` (z ∈ {0, 1/1000, 1/7, 1/3, 1/2, 9/10, 99/100}:
the returned tail equals z^{2n+1}/((2n+1)(1 − z²)) with n reconstructed from the returned partial sum, and the enclosure contains a much
longer partial sum plus its own bound). A mutant implementing the "2n+3 after n terms" reading is killed.

## 4. Domain
`ln_interval` writes x = m·2^e with 1 ≤ m < 2, so z = (m − 1)/(m + 1) ∈ [0, 1/3) and ln 2 uses z = 1/3: negative arguments never occur;
`_atanh_exact` is specified for 0 ≤ z < 1 only. Dependent computations: `ln_interval`, `log10_interval` (extreme-value log10 brackets).
They were recomputed (`phase29_3/extremes_rerun.log`): unchanged.

## 5. Changes
`A5_RIGOROUS_PROOF.md` §6 rewritten with explicit indexing; docstring of `_atanh_exact` clarified. No code change.
