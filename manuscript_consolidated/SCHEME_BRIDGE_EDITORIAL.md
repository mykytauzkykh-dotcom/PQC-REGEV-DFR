# Editorial copy; original 30.29 source remains frozen.

# Phase 30.29 — finite scheme bridge (SB3(i), SB2) and the F01–F07 mapping

Status words as in `PHASE30_29_ERRATA_AND_REAL_BRIDGE.md`. Existing `SemanticBridge` definitions are unchanged; the new
definitions are in `Phase30Formal/ModRegev.lean` and `Phase30Formal/Reconcile.lean`, frozen in `FrozenSpec.lean`, and every
new theorem is restated in `Acceptance.lean` and listed in `scripts/AxiomAudit.lean`.

## 1. SB3(i): explicit modular one-bit Regev (item B5)

**Definitions (ModRegev).** q ≥ 4 where used, n, m natural numbers.
* `WF n m A s e r`: every row of A has length n; `s.length = n`; `A.length = m`; `e.length = m`; `r.length = m`. These are
  hypotheses of the main theorems, not side remarks.
* `pkB q A s e` = (⟨a_i,s⟩ + e_i) mod q (row by row; `zipWith` is used only under `A.length = e.length`).
* `ctU q n A r` = (Σ_{r_i=1} a_i) mod q coordinatewise; `ctV q A s e r μ` = (Σ_{r_i=1} b_i + μ·h) mod q.
* `decMod q n A s e r μ` = Dec_q((v − ⟨u,s⟩) mod q), with Dec_q = the existing `dec` (Definition 1 of Phase 29.3: 0 iff
  |d|_q < |d−h|_q, ties → 1); `failMod` = [decMod ≠ μ].

**Theorems (FORMAL).**
| Lean | Statement |
|---|---|
| `dot_emod`, `maskSum_emod` | reduction mod q commutes with ⟨·,s⟩ and with selected sums (mod q) |
| `modRes_eq` | WF ⇒ (v − ⟨u,s⟩) mod q = (μh + Σ_{r_i=1} e_i) mod q (uses the unchanged `regev_noise_identity`) |
| `decMod_eq` | WF ⇒ decMod = dec_q(μh + Σ_{r_i=1} e_i) (uses the unchanged `dec_congr`) |
| `failMod_bits`, `failMod_f2` | WF ⇒ per bit failMod = `fbit`; failMod(0) + failMod(1) = f2(Σ_{r_i=1} e_i) |
| `DFRnum_modular` | fixed full key (A, s, e) with rows of length n, \|s\| = n, \|A\| = \|e\| = m: Σ_r weight(r)·(failMod 0 + failMod 1) = `DFRnum q a b e`; the right side does not depend on A, s |
| `decMod_bit`, `ctU_range` | decryption is a bit; ciphertext coordinates lie in [0, q) |
| `modRegev_example` | a kernel-evaluated well-formed instance (q = 8, n = 2, m = 3) |
| `dot_truncates` | records that `dot` truncates on malformed input; a guard, not evidence |

**Scope.** Both bits; message-averaged and fixed-bit; fixed full key; any integer A, s (uniformity of A, s is not used and
not needed for these identities). Not covered: public-key-only conditioning Pr[fail | A, b]; any implementation, encoding,
or sampler; security. The match "this model = the scheme of the Phase 29.3 manuscript" was checked by the AI against
`RESEARCH_MANUSCRIPT_REVISED.tex` l. 62–104 (decoder, h = ⌊q/2⌋, selection, uniform bit, noise identity); a **human
comparison remains required** (H-checklist). SB3 is therefore **CHECKED for the finite model; manuscript-equivalence: human
review pending**.

## 2. SB2: finite idealised sampler space (item B6)

**Model (Reconcile).** Outcome (k, r, μ): key noise k ∈ supp(d)^m with weight w_k from `keys d m` (i.i.d. atoms: product
built by `extend`, `sumK_extend`); mask r ∈ {0,1}^m with weight `weight a b r` = a^{#1}(b−a)^{#0} (`weight_eq_pow`,
independent Bernoulli(a/b) coordinates: `weight_append`, `marginal_true/false`); bit μ ∈ {0,1} with weight 1 each.
Unnormalised expectation `EXP d a b m F`. Optionally a finite weighted list `pub` of pairs (A, s) (the secret s is not public) (e.g. A, s uniform
over ℤ_q, written as a list), multiplied in as an independent factor.

| Lean | Statement |
|---|---|
| `EXP_one` | normalisation: total mass = 2·b^m·W^m (so probabilities = weight / (2 b^m W^m), positive denominator for b, W > 0) |
| `EXP_factor` | independence: E[G(k)H(r)M(μ)] = E[G]·E[H]·E[M] (unnormalised) |
| `EXP_fail` | E[fbit(μ, Σ_{r_i=1} k_i)] = Σ_k w_k DFRnum(k), i.e. failure probability = E_e DFR(e) |
| `EXP_fail_modular`, `EXP_pub_modular` | the same with failures computed by the modular scheme, for every well-formed (A, s), and after averaging over any finite law of (A, s): (Σ w_pub)·Σ_k w_k DFRnum(k) |
| `weight_half` | Regev's ρ = 1/2 (a = 1, b = 2): every mask has weight 1 |
| `jmass_add_compl`, `keys_total`, `weight_total` | normalisation of the key and mask marginals |

**What remains a modelling assumption (OPEN, not provable inside the model).** That an actual random-number generator,
sampler code, or runtime produces exactly these independent laws (exact Bernoulli(ρ), exact χ, a uniform bit, independence
between key generation and encryption). Nothing here assumes that code or deployed systems sample ideally. Real ρ: §3 of
`PHASE30_29_ERRATA_AND_REAL_BRIDGE.md` (ORDINARY). Regev's scheme uses ρ = 1/2; the Bernoulli(ρ) model is a generalisation.

## 3. F01–F07 mapping (item B7)

The F-list is the EasyCrypt obligation list of the 30.3–30.10 ChatGPT sketches (`RegevSpec.ec`, `RegevProbability.ec`;
titles in `phase30_closure/deliverables/FORMAL_PROOF_STATUS.md`). Those files were never run and EasyCrypt is not installed;
**no Lean theorem is claimed to be the EasyCrypt statement**. "Lean analogue" means a Lean theorem about the finite model
above that states the same mathematics.

| ID | Obligation (title) | Lean analogue | Status (30.29) |
|---|---|---|---|
| F01 | Euclidean remainder range, distance, periodicity, symmetry | `emod_cases`, `cyc_congr`, `f2_congr`, `cent_range`, `dec_congr`, `dot_emod`, `maskSum_emod` | PARTIAL (no min-over-multiples / general symmetry lemma of the EasyCrypt form) |
| F02a/b | decoder = arc characterisation, bits 0/1 | `dec0_region`, `dec1_region`, `bit0_iff`, `bit1_iff` (window \|s\| ≤ h) | PARTIAL (global arc form not stated) |
| F03 | noise identity d − μh = ⟨r,e⟩ mod q lifted to sums | `regev_noise_identity`, `modRes_eq`, `decMod_eq`, `failMod_f2` | Lean analogue CHECKED (integer and modular model, WF dimensions); EasyCrypt program semantics OPEN |
| F04a | mB ≤ M*: every key decrypts correctly | `threshold_zero` | Lean analogue CHECKED (scope B ≤ h) |
| F04b | mB > M*: a failing key exists | `threshold_attained` | Lean analogue CHECKED for the deterministic witness (key (B,…,B)); the specific r = all-ones/μ = 0 witness of the sketch not restated |
| F04c | average DFR ≥ ½Pr(S = M*+1) > 0 under full support | `F04c_bound` (atoms in [−B,B], mB ≤ h: J[S = L] ≤ Σ_k w_k DFRnum, i.e. E DFR ≥ ½Pr[S = L]); `F04c_pos` (χ(1) > 0, L ≤ m ⇒ Pr[S = L] > 0) | Lean analogue CHECKED (finite rational ρ; S unconditional, M*+1 = L); EasyCrypt OPEN |
| F05 | normalised residue distributions, convolution | `keys_total`, `weight_total`, `sumK_extend`, `coef_spec`, `thin_sum`, `EXP_one` | Lean analogue CHECKED for the finite model; link to a sampling procedure = modelling assumption (§2) |
| F06 | decoder equivalence, message-weighted failure identity | `f2_eq_fbits`, `failMod_bits`, `DFRnum_modular`, `EXP_fail` | Lean analogue CHECKED |
| F07 | fixed-noise convolution, sign flip, Markov; full-key vs public-key conditioning | fixed-noise convolution: `wmass` = Σ_r weight·[S ∈ ·] with `coef_spec`/`thin_sum`; sign flip: `wmass_neg`, `jmass_sym`; Markov: `markov_keys`, `markov_DFR` (T·W[DFRnum ≥ T] ≤ Σ_k w_k DFRnum, i.e. Pr_e[DFR(e) ≥ t] ≤ E DFR / t) | PARTIAL: latent-noise / full-key parts CHECKED; **public-key-only (posterior) conditioning not formalised and not studied** |

**Conditioning, precisely.** DFR(e) conditions on the latent noise e of key generation; by `DFRnum_modular` this equals the
failure probability conditional on the full key (A, s, e) for every well-formed A, s. The public-key posterior
E[DFR(e) | A, b] averages DFR over e given (A, b); nothing here is about it. **Markov scope:** `markov_DFR` bounds the
fraction (under the key law d^m) of keys whose latent-noise DFR is ≥ t; it is not a bound conditional on a public key and
not a bound for a fixed key.
