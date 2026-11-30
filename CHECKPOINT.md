# CHECKPOINT — MATHCRYPT_PQC_RESEARCH

- **Checkpoint created:** 2026-11-29, ~17:30 (Europe/Kyiv), at the author's request (work stopped mid-Phase 1).
- **Author:** Mykyta Uzkykh (ORCID 0009-0001-7704-8083).
- **Prepared by:** AI assistant (Claude) in a cloud sandbox (`/home/claude/MATHCRYPT_PQC_RESEARCH`). Nothing has been checked by the author yet.
- **Existing projects:** MATHCRYPT 6.0 and 7.0 were **not** read, opened or modified.
- **Publications / emails:** none sent, nothing published, nothing pushed to GitHub or Zenodo.

> Educational and research implementation. Not intended for production cryptographic use.

---

## 0. Update 2026-11-30 (checkpoint 2)

Work resumed from checkpoint 1 (commit 9729bd7) after verifying the archive and file SHA-256 sums (all OK). Phases 0, 1 and 2 are now **complete as drafts**. The project is **stopped and waiting for the author's approval** of the main research direction (RESEARCH_PLAN.md §5). No research experiments (E1–E10) have been run. Phases 3–12 have not started.

## 1. Current state in one paragraph

All Phase 0–2 deliverables named in the brief exist. The bibliography is generated from `literature/sources.py` by `literature/build_bibliography.py`: 50 entries, the BibTeX file compiles with 0 warnings, the CSV has 50 rows × 14 columns, and every source key is cited in the Phase 1–2 documents. The recommended main direction is C + A (accuracy of approximations against exact ground truth for Regev's one-bit scheme), with B as a secondary experiment. The recommended classification is a methodological / replication / educational study. The only computation done since checkpoint 1 is an exact one-off moment check, kurt(r·e) = 2·kurt(e), used in HYPOTHESES.md §0.

## 2. Phase status

| Phase | Deliverable | Status |
|---|---|---|
| 0 | ENVIRONMENT.md, FEASIBILITY_REPORT.md, pilot | ✅ done (checkpoint 1) |
| 0 | RESEARCH_PLAN.md, RESEARCH_PROTOCOL.md (v0.1) | ✅ draft; protocol not frozen |
| 1 | literature/sources.py, build_bibliography.py, REFERENCES.bib, LITERATURE_MATRIX.csv, SOURCE_VERIFICATION.md, LITERATURE_REVIEW.md, RESEARCH_GAP_ANALYSIS.md | ✅ draft; author check of the flagged sources pending |
| 2 | NOVELTY_ASSESSMENT.md, RESEARCH_QUESTIONS.md, HYPOTHESES.md, PRIOR_ART_COMPARISON.csv | ✅ draft; **approval pending** |
| 12 | AI_CONTRIBUTION_LOG.md | started (entries up to 2026-11-30) |
| 3–11 | — | ❌ not started (blocked on approval) |

## 3. Problems, risks and open items found

1. **Sandbox limitations:** SymPy, mpmath, Hypothesis, SageMath and Lean 4 are not installed, and package installation is impossible here (no network for pip). Exact arithmetic uses `fractions`/`decimal`; Hypothesis is needed on the author's machine for Phase 7.
2. **Degenerate pilot configuration (design finding, not a bug):** for m=256, CBD(η=2), q=4093 the exact DFR is **exactly 0**, because |Σrᵢeᵢ| ≤ mη = 512 < q/4. The experiment grids must cross the perfect-correctness threshold mη ≈ q/4. The exact boundary still has to be derived in Phase 3.
3. **Rough decision rule in the pilot:** `pilot_benchmark.py` decrypts with `q//4 < d < 3q//4`. This is an approximate rounding region. The exact regions (parity of q, ties) are still to be defined in Phase 3. Do not reuse the pilot code as research code.
4. **Bibliography items that need the author's check before citing:**
   - `SLZ2024` and `CK2026`: author lists incomplete (V1p).
   - `BLPRS2013`: DOI 10.1145/2488608.2488680 was reached, but the page title was not visible, so the DOI field is left empty.
   - `MR2007`: DOI seen only on an aggregator.
   - `Banaszczyk1993`: page range differs between records (625–635 vs 625–636).
   - `KyberSecEst`: the repository itself was not opened; it is known only from a reference in the IETF draft.
   - `Cam2026`: the method is not stated in the abstract; the PDF needs to be read.
   - `FLZ2026`: only the first page was seen.
   - DOIs left empty (not confirmed in-session): Regev2010survey, LPR2010, BGV2012, ADPS2016, Kyber2021spec, Seiler2018, Sadowsky1996, and the ePrint-only items.
5. **Dropped:** Peng 2011 (reproducibility, Science) and Rubino–Tuffin were **not verified**, so they are not in `sources.py`.
6. **Target size:** 50 sources is within the requested 40–60, but the list has not been reviewed for relevance by the author.
7. **Personal correspondence:** the external researcher's suggestions are referred to without his name in all project files. Naming him requires permission (per the brief).
8. `literature/__pycache__/` is an automatic Python cache. It is harmless and excluded from Git via `.gitignore`.

## 4. Commands executed (complete list, in order)

1. Environment check: `nproc; free -h; df -h; python3 --version`; import checks for numpy, scipy, sympy, matplotlib, pytest, hypothesis, mpmath, pandas, networkx, numba, gmpy2, sage, flint; `which sage lean lake pdflatex latexmk pandoc`; `lscpu`.
2. `mkdir -p MATHCRYPT_PQC_RESEARCH/reproducibility/feasibility`; created and ran `python3 pilot_benchmark.py` (seed 20261129) → `pilot_benchmark_results.json`.
3. Inline Python facts check: primality and 2-adic valuation of q−1 for q ∈ {3329, 7681, 12289, 4093}; order of 17 mod 3329 (= 256); MC budget table. Also `pip list`, `pdflatex --version`, `pandoc --version`, `git --version`, and a `pip download sympy` attempt (failed: no network).
4. ~40 WebSearch/WebFetch calls for source verification (the results are captured in `literature/sources.py`, column `via`).
5. `mkdir -p literature`; wrote `literature/sources.py`; `python3 -c "import sources; ..."` → 50 entries, {V2: 33, V1: 15, V1p: 2}.
6. Checkpoint: `sha256sum`, `git init`, `git commit`, `tar`, as recorded in §7.

7. (2026-11-30) `sha256sum -c` on the archive and on SHA256SUMS.txt → all OK.
8. Wrote `literature/build_bibliography.py`; ran `python3 -I build_bibliography.py` → 50 entries. Checked the CSV (50×14) and compiled the .bib with pdflatex + bibtex (0 warnings).
9. One-off exact moment check with `fractions` (kurtosis of r·e) for HYPOTHESES.md §0.
10. Wrote the Phase 0–2 documents listed in §2; ran a citation-key consistency check (all 50 keys cited, no unknown keys).
11. Checkpoint 2: updated SHA256SUMS.txt, made a git commit, built the archive and its .sha256.

## 5. Important files

| Path (relative to `MATHCRYPT_PQC_RESEARCH/`) | Content |
|---|---|
| `CHECKPOINT.md` | this file |
| `ENVIRONMENT.md` | software/hardware record, missing tools, RNG policy |
| `FEASIBILITY_REPORT.md` | pilot measurements, MC budget, risks, verdict |
| `reproducibility/feasibility/pilot_benchmark.py` | timing pilot (not research code) |
| `reproducibility/feasibility/pilot_benchmark_results.json` | raw pilot output |
| `literature/sources.py` | 50 verified sources with fields: key, type, cat, authors, title, venue, year, doi, url, results, methods, relation, limits, ver, via |
| `SHA256SUMS.txt` | checksums of all tracked files |
| `RESEARCH_PLAN.md`, `RESEARCH_PROTOCOL.md` | Phase 0 plan and protocol v0.1 |
| `literature/build_bibliography.py`, `REFERENCES.bib`, `LITERATURE_MATRIX.csv`, `SOURCE_VERIFICATION.md`, `LITERATURE_REVIEW.md`, `RESEARCH_GAP_ANALYSIS.md` | Phase 1 |
| `NOVELTY_ASSESSMENT.md`, `RESEARCH_QUESTIONS.md`, `HYPOTHESES.md`, `PRIOR_ART_COMPARISON.csv` | Phase 2 |
| `AI_CONTRIBUTION_LOG.md` | AI-use log (started) |

## 6. Preliminary Phase 2 notes (not a deliverable; for continuity only)

Prior art found that strongly limits novelty:
- **Direction A** (exact vs approximate vs empirical DFR): already covered for Kyber-like parameters by the Kyber script (`KyberSecEst`), Fang–Wang–Zhao 2022 (key-conditional), Chen–Kadlec et al. 2026 (exact FFT tails vs Hoeffding/Bernstein), and Cam 2026 (fast estimator).
- **Direction B** (distribution shape at equal variance): partly covered by Bhattacharya et al. 2019/389 and Shao et al. 2024/1979; NewHope introduced CBD in place of Gaussians.
- **Direction C** (finite-parameter accuracy): Zhou et al. 2026/1350 (saddlepoint, chi-squared). Toy-parameter, unstructured Regev-scheme ground truth was **not found** in this search, but not finding it does not prove it is absent.
- **Direction D** (rare events): exponential tilting is already used for exact DFR tails (Xiao 2026/2250). An IS-*simulation* validated against exact ground truth for toy LWE was not found.
- **Direction E** (verification): Wang–Wang–Jia 2024 (numerical precision of DFR tests) and Barbosa et al. CCS 2025 (formally verified bounds).

Tentative recommendation, **to be argued in `NOVELTY_ASSESSMENT.md` and approved by the author**: classify the project as a *methodological + replication / educational computational study*. Main direction: C, with A as its method. Accuracy of CLT / Hoeffding / Chernoff / saddlepoint approximations would be measured against exact rational ground truth for Regev's one-bit scheme at toy (n, m, q), including the perfect-correctness threshold and the distribution of per-key DFR. B would be a single controlled secondary experiment (CBD vs discrete Gaussian vs uniform at equal variance). D and E would serve as supporting methods only, with no novelty claims.

## 7. Git and archive

- A local Git repository was initialised in `MATHCRYPT_PQC_RESEARCH/` for this checkpoint only. It has no remote, and nothing was pushed.
- The current commit hash is printed by `git log -1` and recorded in `CHECKPOINT_COMMIT.txt`. It is not written into this file, because this file is part of that commit.
- Checkpoint 1 commit: 9729bd73969af1aedc80296fdffe6193a842c9b4. Checkpoint 2 commit: see CHECKPOINT_COMMIT.txt.
- Archives: `MATHCRYPT_PQC_RESEARCH_checkpoint_2026-11-29.tar.gz` (checkpoint 1) and `..._2026-11-30.tar.gz` (checkpoint 2) (outside the project folder), with its checksum in `MATHCRYPT_PQC_RESEARCH_checkpoint_2026-11-29.tar.gz.sha256`.

## 8. Exact instructions for continuing in a new chat

1. Upload the newest archive `MATHCRYPT_PQC_RESEARCH_checkpoint_2026-11-30.tar.gz` and its `.sha256`, and paste the research brief.
2. State the decision on RESEARCH_PLAN.md §5 (main direction, scheme, hypotheses H0–H6).
3. The assistant should:
   1. verify `sha256sum -c` on the archive and on `SHA256SUMS.txt`;
   2. freeze RESEARCH_PROTOCOL.md as v1.0 and HYPOTHESES.md (any later change goes in an Amendments section);
   3. start Phase 3 (MATHEMATICAL_FOUNDATIONS.md, THEOREMS_AND_PROOFS.md, DERIVATIONS.tex, ASSUMPTIONS_AND_LIMITATIONS.md), beginning with RQ0: the exact rounding regions for even and odd q, wrap-around, the perfect-correctness threshold, and the independence of S from A, s and n;
   4. not write research code before Phase 3 is reviewed.
4. Regenerate the bibliography after any edit of sources.py with `cd literature && python3 -I build_bibliography.py`. SOURCE_VERIFICATION.md embeds the generated table, so it must be re-assembled by hand if sources change.
