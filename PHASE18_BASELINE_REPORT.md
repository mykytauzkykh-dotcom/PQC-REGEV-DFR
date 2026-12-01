# Phase 18 — Baseline report

Date: 1 December 2026. Branch `research/phases18-23`, created from `research/phases13-17` tip `aa301b0`.
Full log: `phase18_23/PHASE18_REPRODUCTION_LOG.txt`.

| Check | Result |
|---|---|
| SHA-256 of the uploaded `MATHCRYPT_PQC_RESEARCH_PHASE17.zip` | `3418e8d073a660a96e5c5cdfb45cd6a4e92125645395eb96a12bcb7b4a23c96d` — equals the value recorded at the end of Phase 17 |
| Unpacked archive vs. workspace | `diff -rq` (excluding caches): no differences |
| `git fsck --full` | exit 0, no errors |
| `master` | `f45a8c1a53f43cb148e5ca99403eac02e23bc445` — unchanged since Phase 12 |
| `SHA256SUMS.txt` of Phase 17 | all entries OK |
| Raw data vs. `data/metadata/*.json` SHA-256 | 14 of 14 match |
| Environment | Python 3.13.18, numpy 2.5.3, scipy 1.18.1, pandas 3.0.5, matplotlib 3.11.2; 2-CPU Xeon 2.10 GHz |
| Tools NOT available | python-flint (Arb), gmpy2 (MPFR), mpmath, sympy, hypothesis, Lean 4. Network installs are disabled in this workspace, so none could be added. |
| Test suite at Phase-17 state | 806 collected, 806 passed, 0 failed, 0 errors, 0 skipped, 29.0 s |
| `REVISED_MANUSCRIPT.pdf` vs. its LaTeX | uploaded PDF identical (SHA-256 `d5bfe9ff…0596`) to the workspace PDF; a fresh build from `REVISED_MANUSCRIPT.tex` gives identical extracted text (0 differing lines) |

After the Phase-18 fixes: 852 collected, 852 passed, 0 skipped (`PHASE18_TEST_RESULTS.json`).
