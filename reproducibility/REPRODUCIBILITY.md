# REPRODUCIBILITY

| Item | Where |
|---|---|
| Software versions | `ENVIRONMENT.md`, `requirements.txt`, `data/metadata/*.json` (env block) |
| Seeds | root 20261130; `experiments/common.py::rng_for` (SeedSequence spawn keys per experiment/configuration/replicate) |
| Code version per dataset | `git_commit` in each `data/metadata/*.json` |
| Raw data integrity | `sha256` in each metadata file; `SHA256SUMS.txt` for the whole package |
| Raw data policy | write-once (`write_raw` refuses to overwrite) |
| Reproduction check | `make experiments-key` / `make experiments-all` + `tools/compare_reproduction.py` |

Verified on 2026-11-30: E4, E7 and E9 re-run into a fresh directory were **bit-identical** to the originals
(timing columns excluded). Monte Carlo and IS results are deterministic given the seeds on the same NumPy version;
other NumPy versions may change random streams (results then agree statistically, not bit-wise).

Commands:
```bash
make install && make test
make experiments-all          # ~15-25 min, 2 cores
make analysis figures dashboard paper checksums
```
