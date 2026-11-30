# RUN LOG (chronological)

- 2026-11-30: first `python3 -m experiments.run E1 E2` crashed in `dist_label` (formatting bug) while
  writing the first row; **no raw data were written**. Fixed the bug; restarted E1 from scratch with the same
  seeds (the same seeds are used by design, so the restarted run is identical to what the first run would
  have produced).
- 2026-11-30: E8 (timing) ran concurrently with E6 on the second core; absolute times may include some contention. Only ratios/scaling are interpreted.
- 2026-11-30: E1–E10 completed (see data/metadata/*.json for timestamps, seeds, git commit 3052a9d...).
- 2026-11-30: Phase 6 analysis flagged E3b q=3079 (Holm-rejected). Post hoc diagnostic D1 run with new seed streams
  (`experiments/diagnostic_d1.py`, data/raw/D1_E3b_q3079_diagnostic.csv): numerical value confirmed, MC re-runs consistent.
  Original raw E3b data not modified.
- 2026-11-30: analysis verdict logic for H1–H5 revised to follow the pre-registered wording exactly (an earlier draft
  of the analysis script used extra ad hoc thresholds); the hypotheses themselves were not changed.
