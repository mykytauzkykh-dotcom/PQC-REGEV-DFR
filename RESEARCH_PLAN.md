# RESEARCH PLAN — MATHCRYPT_PQC_RESEARCH

Author: Mykyta Uzkykh, Student Researcher, Kharkiv Private Lyceum "Kharkiv Collegium", Kharkiv, Ukraine (ORCID 0009-0001-7704-8083).
Predecessor: MATHCRYPT 6.0 (Zenodo DOI 10.5281/zenodo.24540765). That project and MATHCRYPT 7.0 are **not modified** by this work.
Status: draft v0.1, 2026-11-30, prepared with AI assistance (Claude). **Awaiting the author's approval of the main direction.**

> Educational and research implementation. Not intended for production cryptographic use.

## 1. Origin of the project

The project develops eight directions suggested informally, in private correspondence, by an external researcher in lattice cryptography. That message was itself partly AI-assisted.
- The researcher is **not** a co-author, supervisor, reviewer or partner, and has not endorsed the project.
- He is not named in project files until he gives explicit permission.
- The recommended readings were [Regev2010survey] and [FIPS203].

## 2. Aim

Measure, with exact ground truth, how accurately common analytic approximations and simulation methods estimate the decryption-failure probability of Regev's one-bit LWE scheme at small parameters. Use the results to explain, without overclaiming, how noise, modulus, dimension and noise shape control correctness. Explain how this picture extends to Ring/Module-LWE and ML-KEM.

Classification: **methodological and replication study with educational components** (see `NOVELTY_ASSESSMENT.md`).

## 3. Phases and status

| Phase | Content | Status |
|---|---|---|
| 0 | Feasibility, environment, plan, protocol | ✅ drafts complete |
| 1 | Literature review: 50 sources, verification, gap analysis | ✅ drafts complete; author check pending |
| 2 | Novelty, research questions, hypotheses, prior-art table | ✅ drafts complete; **approval pending** |
| 3 | Mathematical foundations and proofs (RQ0, H0, independence from n, moments) | ⏸ waits for approval |
| 4 | Software (modules in `src/`, reference implementations, CLI) | ⏸ |
| 5 | Experiments E1–E10 | ⏸ |
| 6 | Statistical analysis and figures | ⏸ |
| 7 | Verification (unit, property-based, differential, exhaustive, mutation testing) | ⏸ |
| 8 | Interactive laboratory (UK/EN) | ⏸ low priority |
| 9 | Manuscript | ⏸ |
| 10 | Reproducibility package | ⏸ |
| 11 | Independent audit | ⏸ |
| 12 | Author-understanding package; AI log | ⏸ (log started) |

## 4. Order of work after approval

1. Phase 3 first. No research code is written until the correctness condition (RQ0) is proved and the protocol is frozen (v1.0).
2. Phase 4 together with Phase 7. Every module gets tests and an independent reference before it is used in any experiment.
3. Phase 5 runs in the order E5 (exact core), E1–E4, E6, E10, then E7–E9 (educational).
4. Phases 6, 9 and 10 follow. Phase 11 is an audit by a fresh AI session that has not seen the production work, plus the author.
5. Phase 8 (interface) is last. It must never take priority over correctness.

## 5. Decisions needed from the author

1. **Main direction:** C + A with B as a secondary experiment (recommended), or one of options 2–4 in `NOVELTY_ASSESSMENT.md` §5.
2. **Scheme:** Regev's one-bit scheme as the base (recommended), with LP only in E9.
3. **Hypotheses H0–H6:** accept, edit or remove items *before* experiments start.
4. **Source check:** complete the author lists of `SLZ2024` and `CK2026`, and read the full texts of CK2026, FWZ2022, Zhou2026 and Xiao2026 (or ask for summaries) before any novelty wording appears in a manuscript.
5. **Licences** (to be proposed in Phase 10): code under MIT, as in MATHCRYPT; text and data under CC BY 4.0. This is a suggestion only.
