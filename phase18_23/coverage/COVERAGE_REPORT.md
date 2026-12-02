# COVERAGE REPORT

Statement coverage of `src/` by `tests/` (measured with `sys.monitoring`, `tools/line_coverage.py`;
coverage.py was not available). Coverage is one indicator only; it does not show that assertions are strong —
see the mutation-testing results in VERIFICATION_REPORT.md.

**Total: 1156/1212 statements = 95.4%** (pytest exit code 0)

| file | statements | covered | % | missing lines |
|---|---|---|---|---|
| src/__init__.py | 2 | 2 | 100.0 |  |
| src/analytical_bounds.py | 82 | 74 | 90.2 | 67, 70, 76, 94, 104, 106, 111, 145 |
| src/certified.py | 326 | 313 | 96.0 | 65, 151, 173, 181, 188, 208, 295, 375, 413, 430, 517, 519, 549 |
| src/exact_probability.py | 136 | 135 | 99.3 | 182 |
| src/lattice_geometry.py | 16 | 16 | 100.0 |  |
| src/lwe.py | 92 | 90 | 97.8 | 108, 122 |
| src/modular_arithmetic.py | 43 | 39 | 90.7 | 41, 47, 53, 62 |
| src/monte_carlo.py | 31 | 31 | 100.0 |  |
| src/noise_distributions.py | 95 | 88 | 92.6 | 50, 100, 102, 105, 111, 131, 198 |
| src/ntt.py | 80 | 78 | 97.5 | 31, 92 |
| src/perkey.py | 57 | 48 | 84.2 | 37, 58, 59, 60, 61, 62, 66, 67, 68 |
| src/polynomial_arithmetic.py | 32 | 32 | 100.0 |  |
| src/rare_event.py | 55 | 54 | 98.2 | 92 |
| src/saddlepoint.py | 128 | 119 | 93.0 | 61, 78, 92, 131, 148, 149, 151, 156, 204 |
| src/statistics.py | 37 | 37 | 100.0 |  |
