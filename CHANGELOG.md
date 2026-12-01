# CHANGELOG

## 0.2.0 — 2026-12-01 (branch `research/phases13-17`; not published)
**Phase 13 — external audit remediation** (`PHASE13_EXTERNAL_AUDIT_RESPONSE.md`)
- Verdicts for P13-01 … P13-14 with counterexamples and regression tests (`tests/test_phase13_regressions.py`, `tests/test_certified.py`).
- New `src/certified.py`: corrected float error recurrence (measured Gaussian pmf error) and integer interval arithmetic;
  `dfr_float` now uses the corrected bound (legacy formula kept as `dfr_float_legacy_bound`).
- New `src/saddlepoint.py`: log-domain normal / Lugannani–Rice hybrid / CC1 / CC2 / summed-SPMF approximations and
  Hoeffding / Chernoff bounds; lattice-span and degeneracy validation.
- `src/rare_event.py`: integrand ESS documented, Kish ESS and log-domain estimate added.
- `src/statistics.py`: stable zero-failure bound; `conf` validation; exact Wilson endpoints at k = 0 and k = n (found in Phase 15).
- `src/lwe.py`: `perfectly_correct(support, m, q)` exact decision procedure.
- E3b q = 3079 reanalysis (certified value; three new generators; sampler GOF). Two underflowed E5 configurations restored (131, not 129).
- Exact law of the per-key DFR (η = 1, 2); the "factor ≈ 1200" replaced by its sampling distribution.
**Phase 14** — literature review of eight priority sources with access status; novelty matrix.
**Phase 15** — independent reference implementation (standard library only) with differential tests; baseline
reproduction 13/13 bit-identical; post-fix reproduction; certification of all 118 float values; expanded mutation testing;
coverage 96.2 % with 804 passing tests (tests + independent reference).
**Phase 16** — revised manuscript (original kept), corrected theory texts, author guides v0.2 (UK/EN), dashboard
corrections card and in-browser log-domain importance-sampling module, AI-use disclosure, author contribution checklist.
**Phase 17** — publication-readiness report and remaining blockers. Nothing published or submitted.
Original raw data, hypotheses (H3 included) and verdicts are unchanged.

## 0.1.0 — 2026-11-30 (preprint draft; not published)
- Phases 0–2: feasibility, literature review (51 verified sources), novelty assessment, pre-registered hypotheses.
- Phase 3: theorems (decoding region, noise identity, exact perfect-correctness threshold, exact DFR formula, moments,
  truncation/rounding bounds, IS unbiasedness).
- Phase 4: research code (`src/`), independent references (`reference/`), CLI experiment runner.
- Phase 5–6: experiments E1–E10 + post-hoc diagnostic D1; statistical analysis; 11 figures; hypothesis verdicts
  (H0, H2a, H2b, H6 supported; H1, H4 partially; H3, H5 refuted).
- Phase 7: 76 tests, 96.5 % statement coverage, mutation score 0.80 → 1.00.
- Phase 8: bilingual (UK/EN) interactive laboratory.
- Phase 9: manuscript (LaTeX/PDF/DOCX/MD).
- Phase 10–12: reproducibility package, self-audit, author education package, AI contribution log.

## Pre-history
- 2026-11-29: checkpoint 1 (Phase 0 partial, Phase 1 sources).
- 2026-11-30 12:22: checkpoint 2 (Phases 0–2 drafts).
