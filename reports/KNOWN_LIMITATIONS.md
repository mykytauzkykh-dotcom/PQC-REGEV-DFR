# KNOWN LIMITATIONS

1. **Toy parameters, no security.** q ≤ 4093, m ≤ 2264. No security estimate is made or implied.
2. **One scheme.** Results concern Regev's one-bit scheme with subset-sum randomness. Kyber/ML-KEM decryption
   noise has a different structure (products of CBD polynomials, compression); numbers do not transfer.
3. **Approximations are evaluated, not proved.** Normal and saddlepoint approximations have no error bounds here.
4. **Rare per-key events under-sampled.** 1000 keys per η underestimate DFR_avg by orders of magnitude for η ≤ 2
   (E5b); per-key CV values there are unreliable.
5. **Direct MC range.** Direct Monte Carlo was used only for DFR ≥ ~2·10⁻⁵ (cap 2·10⁷ trials).
6. **FFT path for E3b** has a heuristic (not rigorous) error estimate; it was cross-checked against the rigorous
   direct path at q ≤ 1031 and at q = 3079 (D1).
7. **NTT timings** are pure Python, measured partly while E6 ran on the other core; only ratios/scaling are used.
8. **Incomplete NTT (q = 3329)** is verified only against schoolbook multiplication — not against FIPS 203 test
   vectors; no conformance claim.
9. **Pre-registration wording** was imperfect for H1, H4, H5 (see HYPOTHESIS_RESULTS.md and Amendment H-A1).
10. **Same author of code and checks.** Tests, references and the audit were produced by the same AI system;
    independent human (and ideally expert) review is still required.
11. **Literature read at abstract level** for most recent DFR papers; the related-work comparison may miss details.
12. **No formal verification** (Lean 4 unavailable).
13. **Environment**: missing SymPy, mpmath, Hypothesis, SageMath; property tests use a seeded custom harness.
