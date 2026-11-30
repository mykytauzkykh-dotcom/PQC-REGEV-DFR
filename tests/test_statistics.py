import numpy as np
import pytest
from src import statistics as st


def test_known_values():
    lo, hi = st.wilson(5, 100)
    assert abs(lo - 0.02154) < 1e-4 and abs(hi - 0.11175) < 1e-4
    lo, hi = st.clopper_pearson(0, 100)
    assert lo == 0 and abs(hi - 0.036217) < 1e-5
    assert abs(st.zero_failure_upper(1000) - (1 - 0.05 ** 0.001)) < 1e-15
    assert st.zero_failure_upper(10**6) == pytest.approx(3e-6, rel=0.01)


def test_cp_contains_wilson_mostly_and_coverage():
    rng = np.random.default_rng(3)
    p, n, cov_w, cov_cp = 0.03, 400, 0, 0
    for _ in range(2000):
        k = rng.binomial(n, p)
        lw, hw = st.wilson(k, n)
        lc, hc = st.clopper_pearson(k, n)
        cov_w += lw <= p <= hw
        cov_cp += lc <= p <= hc
    assert cov_cp / 2000 >= 0.95 and cov_w / 2000 > 0.92


def test_holm():
    assert st.holm([0.01, 0.04, 0.03, 0.2]) == [True, False, False, False]
    assert st.holm([0.001, 0.01, 0.02]) == [True, True, True]


def test_invalid():
    with pytest.raises(ValueError):
        st.wilson(5, 0)
