# OPEN PROBLEMS

1. **LP/Kyber-structure noise.** Repeat the exact benchmark for an LP-style scheme where the noise is
   ⟨e, r⟩ − ⟨s, e₁⟩ + e₂ (products of small variables) — is the saddlepoint still accurate, and where does it fail?
2. **Continuity corrections.** Compare first vs second continuity correction (and Daniels-type lattice corrections)
   near the perfect-correctness threshold.
3. **Exact per-key distribution.** Compute the distribution of DFR(e) over keys exactly (it depends on e through the
   multiset of |eᵢ|) or with importance sampling over keys; settle H4 for small η.
4. **Asymptotics near the threshold.** Derive the leading term of the DFR for mB slightly above M* (it is a
   combinatorial count of extreme configurations) and compare with all approximations.
5. **Multi-bit messages.** Dependence between bit failures sharing the same r (cf. DVV2019) at toy size, exactly.
6. **IS for the per-key estimand** and for compressed ciphertexts.
7. **Formal verification** (Lean 4) of Lemma 3.3 and Theorem 3.5 — they are elementary and a good first formalisation project.
8. **Independent cross-check** of `dfr_exact` with SageMath on the author's machine.
