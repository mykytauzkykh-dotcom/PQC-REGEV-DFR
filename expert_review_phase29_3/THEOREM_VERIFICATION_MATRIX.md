# Theorem verification matrix (Phase 24)

Numbering as in the Phase-23 manuscript. "Proof re-checked" = re-derived line by line by the AI (Claude); **no human has checked any
proof**; nothing is formally verified. Computational evidence: `PHASE24_TEST_RESULTS.json` (script `phase24_29/p24_adversarial.py`,
criteria fixed in `phase24_29/PLAN.md` §A before running), second reference implementation `REFERENCE_V2/ref2.py` (brute force over all
(e, r, μ), no shared code with `src/`).

| # | Statement | Necessary assumptions | Proof status | Computational status | Implementation link | Verdict |
|---|---|---|---|---|---|---|
| Def 1 | Decoder, ties → 1 | q ≥ 4 | — | ref2 vs production: all residues, q = 4…2000, 0 mismatches | `lwe.decode` | definition |
| Lemma 2 | C₀ = {−a₀..b₀}, residue table | q ≥ 4, ties → 1 | re-checked (representative interval [−c+1, h]; uses h − c ∈ {0, −1}) | q = 4…2000, both tie rules (ties → 0: (k,k),(k,k),(k,k),(k+1,k)), 0 violations | `lwe.correct_region_bounds` | holds |
| Thm 3 | d − μh ≡ ⟨r, e⟩ | ring identity | re-checked | E10 end-to-end MC (earlier phases) | `lwe.py` | holds |
| Thm 4(a) | supp χ ⊆ [−B,B], mB ≤ M* ⇒ DFR = 0 | none beyond the support bound; any law (also asymmetric, sparse, δ₀) | re-checked (two inequalities a₀+b₀+1 ≤ c and h ≥ 2b₀+1 verified for all q mod 4) | 1126 cases incl. asymmetric/sparse/δ₀, 0 violations | `lwe.perfect_correctness_bound` | holds |
| Thm 4(b) | full support [−B,B] and mB ≥ M*+1 ⇒ DFR ≥ ½P(S = M*+1) > 0 | χ(k) > 0 ∀ \|k\| ≤ B | re-checked | 288 cases, 0 violations | `lwe.perfectly_correct` (general decision: 1850 cases agree with brute force) | holds |
| Remark after Thm 4 | "or at least that ±(M*+1) is attainable" | — | **false for the minus sign** | +(M*+1) attainable ⇒ DFR > 0: 566 cases, 0 violations; −(M*+1) attainable ⇒ DFR > 0: **6 counterexamples**, all q ≡ 1 (mod 4) | — | **corrected**: only +(M*+1) suffices; −(M*+1) suffices when q ≢ 1 (mod 4) |
| Remark | ties → 0 gives the same threshold | — | not proved | checked q ≤ 4000 (Phase 13) — the Phase-23 text said 10⁴ in one place and 4000 in another | — | **corrected** wording (4000) |
| Thm 5 | DFR = ½P(S ∉ C₀) + ½P(S + h ∈ C₀) | independence of r, e, μ; any law | re-checked | 238 cases incl. asymmetric laws, exact equality with brute force | `ep.dfr_exact` | holds |
| Lemma 6 | Var X = σ²/2, kurt X = 2 kurt χ, excess(S) = (kurt X − 3)/m | **E χ = 0** and σ > 0 (symmetry not needed) | re-checked | mean-zero laws: holds; non-zero mean (asym {0,1}): Var X ≠ σ²/2 — outside hypothesis, as expected; δ₀ excluded (σ = 0) | — | holds; hypothesis sharpened |
| Lemma 7 | DFR(e) depends only on (T, multiset \|eᵢ\|) | none (any law; symmetry of ε only) | re-checked | 72 (law, q) groups incl. asymmetric laws, all keys m ≤ 5: 0 violations | `perkey.perkey_law` (enumeration needs symmetric law: documented) | holds (sufficient, not minimal) |
| Prop 8 | q even ⇒ f(−s) = f(s), DFR(−e) = DFR(e) | q even | re-checked | 4148 keys, 0 violations; odd q: 158 counterexamples found (q = 5…11) | — | holds; odd-q failure confirmed |
| Prop 9 | moments via k-fold coupling; complexity O(m q^k 2^k \|supp\|) | finite support (or truncation) | re-checked; complexity count: states q^k × r-patterns 2^k × values \|supp\| per step | k = 1, 2 vs brute force over all keys: 16 cases, ≤ 10⁻¹² rel.; zero condition: 6666 keys, 0 violations | `perkey.moments_modq` (k = 2 only, float64) | holds |
| Prop 10 | IS weight e^{mK(θ)}/cosh(θS), unbiased, finite variance | **law of X symmetric** (K(−θ) = K(θ)), finite support, θ real | re-checked | symmetric laws: exact 60-digit expectation = DFR; asymmetric laws: the cosh formula is **not** dP/dQ (expectation 0.632 vs 0.469) — outside hypothesis, confirms the hypothesis is needed | `rare_event.is_estimate` (used only with symmetric laws) | holds |
| Prop 11 | union bound with four half-lines; Hoeffding, Chernoff θ ≥ 0 | X symmetric, \|X\| ≤ B; Hoeffding needs mean 0 | re-checked; the containment is now **proved for all q** (smallest positive S with S + h ∈ C₀ is c − a₀ = ⌊c/2⌋ + 1, largest negative is b₀ − h = −⌊h/2⌋ − 1) instead of "checked residue class by residue class" | containment q = 4…2000, 0 violations; the four thresholds are attained (constants best possible) | `saddlepoint.log_dfr_bound`; certified version for exact laws | holds |
| Num. §1–10 | interval soundness, error recurrence, brackets | A1–A5 | see `PHASE25_NUMERICAL_AUDIT.md` | — | `src/certified.py` | conditional on A1–A5 |

Test-procedure note: the first run reported one violation for S8 (uniform law); it was a test artefact (the reference value was
computed in Python's default 28-digit decimal context, difference 3.5·10⁻²⁹ for every θ). The criterion was not changed; the reference
value is now computed at 60 digits, as the comparison intended. Both runs are recorded in `phase24_29/p24_run_log.txt`.
