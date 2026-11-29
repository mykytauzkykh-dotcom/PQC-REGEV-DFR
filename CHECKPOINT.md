# CHECKPOINT — MATHCRYPT_PQC_RESEARCH

- **Checkpoint created:** 2026-11-29, ~17:30 (Europe/Kyiv), at the author's request (work stopped mid-Phase 1).
- **Author:** Mykyta Uzkykh (ORCID 0009-0001-7704-8083).
- **Prepared by:** AI assistant (Claude) in a cloud sandbox (`/home/claude/MATHCRYPT_PQC_RESEARCH`). Nothing has been checked by the author yet.
- **Existing projects:** MATHCRYPT 6.0 and 7.0 were **not** read, opened or modified.
- **Publications / emails:** none sent, nothing published, nothing pushed to GitHub or Zenodo.

> Educational and research implementation. Not intended for production cryptographic use.

---

## 1. Current state in one paragraph

Phase 0 is partly done: the environment is recorded and a feasibility pilot (timing only) was run once. Phase 1 is in progress: a literature search was completed in this session, and 50 sources found during it were recorded with verification levels in `literature/sources.py`. That file is the single source of truth for the bibliography. The generated deliverables (`REFERENCES.bib`, `LITERATURE_MATRIX.csv`, `SOURCE_VERIFICATION.md`, `LITERATURE_REVIEW.md`, `RESEARCH_GAP_ANALYSIS.md`) **have not been created yet**. Phase 2 has not started; preliminary prior-art findings are kept in §6 so they are not lost. No research experiments (E1–E10) have been run, and no manuscript exists.

## 2. Phase status

| Phase | Deliverable | Status |
|---|---|---|
| 0 | `ENVIRONMENT.md` | ✅ Done (sandbox environment; must be re-captured on the author's machine) |
| 0 | `FEASIBILITY_REPORT.md` | ✅ Done (based on the pilot benchmark) |
| 0 | `reproducibility/feasibility/pilot_benchmark.py` + `pilot_benchmark_results.json` | ✅ Run once; timing only, not a research result |
| 0 | `RESEARCH_PLAN.md` | ❌ Not started |
| 0 | `RESEARCH_PROTOCOL.md` | ❌ Not started |
| 1 | Literature search (web) | ✅ Search complete for this round (≈40 searches/fetches) |
| 1 | `literature/sources.py` (50 sources: 33 V2, 15 V1, 2 V1p) | ✅ Written; generator code **not yet written** |
| 1 | `REFERENCES.bib` | ❌ Not generated |
| 1 | `LITERATURE_MATRIX.csv` | ❌ Not generated |
| 1 | `SOURCE_VERIFICATION.md` | ❌ Not written |
| 1 | `LITERATURE_REVIEW.md` | ❌ Not written |
| 1 | `RESEARCH_GAP_ANALYSIS.md` | ❌ Not written |
| 2 | `NOVELTY_ASSESSMENT.md`, `RESEARCH_QUESTIONS.md`, `HYPOTHESES.md`, `PRIOR_ART_COMPARISON.csv` | ❌ Not started (notes in §6) |
| 3–12 | everything else | ❌ Not started. Under the brief they must wait for approval of the research direction. |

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
- Archive: `MATHCRYPT_PQC_RESEARCH_checkpoint_2026-11-29.tar.gz` (outside the project folder), with its checksum in `MATHCRYPT_PQC_RESEARCH_checkpoint_2026-11-29.tar.gz.sha256`.

## 8. Exact instructions for continuing in a new chat

1. Upload `MATHCRYPT_PQC_RESEARCH_checkpoint_2026-11-29.tar.gz` and its `.sha256` file, then paste the original research brief again.
2. Ask: *"Continue MATHCRYPT_PQC_RESEARCH from CHECKPOINT.md. Verify the SHA-256 first. Do not repeat the pilot or the web searches; finish Phase 1 and Phase 2, then stop for approval."*
3. The assistant should then do the following:
   1. `sha256sum -c MATHCRYPT_PQC_RESEARCH_checkpoint_2026-11-29.tar.gz.sha256`; extract; `sha256sum -c SHA256SUMS.txt` inside the folder.
   2. Write `literature/build_bibliography.py`. It reads `sources.py` and generates `REFERENCES.bib` (leaving the DOI out where `doi == ""`), `LITERATURE_MATRIX.csv`, and the verification table for `SOURCE_VERIFICATION.md`. Check that the `.bib` parses (e.g. with `bibtex` on a stub `.tex`) and that the CSV has 50 rows.
   3. Write `LITERATURE_REVIEW.md` and `RESEARCH_GAP_ANALYSIS.md`, using only the `results/methods/relation/limits` fields. Do not add claims that go beyond what was seen.
   4. Finish Phase 0: write `RESEARCH_PLAN.md` and `RESEARCH_PROTOCOL.md`, including estimands (per-key vs key-averaged DFR), CI methods (Wilson, Clopper–Pearson, zero-failure bound), seeds via `SeedSequence`, and the parameter grid crossing mη ≈ q/4.
   5. Phase 2: write `NOVELTY_ASSESSMENT.md`, `RESEARCH_QUESTIONS.md`, `HYPOTHESES.md`, and `PRIOR_ART_COMPARISON.csv`, based on §6.
   6. Optionally start `AI_CONTRIBUTION_LOG.md` (all content so far is AI-generated; author verification is still pending).
   7. **Stop** and present the summary for the author's approval. Do not run E1–E10, do not build the interface, and do not write the manuscript.
4. Optional, if the sources must be re-checked: re-verify only the items listed in §3.4, not the whole list.
