# COVERAGE REPORT

Statement coverage of `src/` by `tests/` (measured with `sys.monitoring`, `tools/line_coverage.py`;
coverage.py was not available). Coverage is one indicator only; it does not show that assertions are strong —
see the mutation-testing results in VERIFICATION_REPORT.md.

**Total: 920/956 statements = 96.2%** (pytest exit code 0)

| file | statements | covered | % | missing lines |
|---|---|---|---|---|
| src/__init__.py | 2 | 2 | 100.0 |  |
| src/analytical_bounds.py | 82 | 74 | 90.2 | 67, 70, 76, 94, 104, 106, 111, 145 |
| src/certified.py | 190 | 185 | 97.4 | 139, 148, 155, 175, 329 |
| src/exact_probability.py | 120 | 120 | 100.0 |  |
| src/lattice_geometry.py | 16 | 16 | 100.0 |  |
| src/lwe.py | 82 | 79 | 96.3 | 64, 95, 109 |
| src/modular_arithmetic.py | 43 | 39 | 90.7 | 41, 47, 53, 62 |
| src/monte_carlo.py | 31 | 31 | 100.0 |  |
| src/noise_distributions.py | 73 | 68 | 93.2 | 48, 74, 93, 133, 160 |
| src/ntt.py | 80 | 78 | 97.5 | 31, 92 |
| src/polynomial_arithmetic.py | 32 | 32 | 100.0 |  |
| src/rare_event.py | 55 | 54 | 98.2 | 92 |
| src/saddlepoint.py | 116 | 108 | 93.1 | 60, 74, 113, 115, 130, 131, 133, 138 |
| src/statistics.py | 34 | 34 | 100.0 |  |
