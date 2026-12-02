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
