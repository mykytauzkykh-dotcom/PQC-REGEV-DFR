# History of corrections (all found by AI self-checks or relayed AI audits; none by a human so far)

| Phase | Error | Effect | Fix |
|---|---|---|---|
| 13 | normal-approximation tails underflowed to 0 (two configurations silently dropped) | E5 analysis incomplete | log-domain evaluation |
| 13 | "first continuity correction" mislabelled (hybrid variant) | wrong method name, H3 judged on hybrid | CC1/CC2 implemented; H3 verdict unchanged as pre-registered |
| 13 | converse of threshold stated without support assumption | false for sparse supports | full-interval assumption added |
| 18 | float evaluation of the certificate's error recurrence (P18-01) | bound could be too small | exact Fraction bookkeeping |
| 18 | certificates built from repr(σ) instead of the float σ (P18-02) | 595 certificates of the wrong law | rebuilt from exact binary σ |
| 18 | Chernoff with θ < 0 accepted (P18-04) | invalid bounds | θ ≥ 0 enforced |
| 18 | pandas CSV parsing not round-trip (P18-N1) | values perturbed ≤ 9.7·10⁻¹³ | round-trip parsing |
| 18 | interval precision too low for 10⁻³⁵⁸ (P18-N2) | uninformative bracket | automatic precision |
| 21 | saddlepoint root bracket too small for wide Gaussian windows | NaN for many rows | adaptive bracket (A4) |
| 22 | decimal widening ineffective at 28 digits (found by mutation testing) | brackets not widened | explicit precision |
| 24 | remark: "±(M*+1) attainable ⇒ DFR > 0" false for "−" when q ≡ 1 (mod 4) | false remark | corrected |
| 24 | ties→0 check range quoted as 10⁴ and 4000 | inconsistency | 4000 |
| 27 | 2 Gaussian rows NaN (zero-probability atoms at the support edge) | missing rows | CGF on positive atoms |
| 27 | E3b explanation stated too strongly | overclaim | softened |
| 29.1 | docstring of `perfectly_correct` still stated the false ±(M*+1) remark (P29-01, external AI audit) | misleading comment | corrected |
| 29.1 | per-key zero-mass claims not rigorously bounded (P29-02) | status of claims | rigorous bounds; conclusions unchanged |
| 29.1 | reproduction script returned 0 after failures and overwrote historical files (P29-03) | silent failures | rewritten with statuses and tests |
| 29.1 | saddlepoint fix only in an analysis script (P29-04) | library still failed | library CGF fixed |
| 29.1 | abstract claimed every float value certified (P29-05) | overclaim | narrowed |
| 29.1 | table q4 lacked two rows, denominators unclear (P29-06) | inconsistency | new table |
| 29.1 | float-route lower bound ignored truncation (N1, own review) | ≤ m·1.4e-62, no value changed | fixed |
| 29.2 | Phase-18 erfc bracket excluded the true value at y = 500.1234567890… (prec 120) and y = 100.… (prec 80) — heuristic allowance A5 (external AI audit) | invalid routine; no study certificate changed | replaced by proved dyadic interval arithmetic |
| 29.3 | `sqrt_interval` raised ValueError (negative shift) for arguments >= 2^(2p+10) (AUD29.2-01, external AI audit) | unreachable in the study (only sqrt(pi), sqrt(2)) | per-endpoint signed even scale; proof updated |
| 29.3 | proof text stated the atanh remainder with a shifted index (AUD29.2-02) | documentation only; code correct | proof and docstring re-indexed |
| 29.3 | masked squaring mutant (rounding the upper end down) not detected by tests | test gap | direct test of `_square_pos` |
