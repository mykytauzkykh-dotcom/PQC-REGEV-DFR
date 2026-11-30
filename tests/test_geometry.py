import numpy as np
from src import lattice_geometry as lg


def test_nearest_point_is_nearest():
    rng = np.random.default_rng(4)
    for name, B in lg.BASES.items():
        pts = lg.lattice_points(B, 6)
        for _ in range(200):
            x = rng.uniform(-3, 3, 2)
            p = lg.nearest_point(B, x)
            assert np.sum((p - x) ** 2) <= np.min(np.sum((pts - x) ** 2, axis=1)) + 1e-12


def test_babai_can_fail_on_skewed_basis():
    rng = np.random.default_rng(5)
    B = lg.BASES["skewed"]
    diffs = sum(not np.allclose(lg.babai_round(B, x), lg.nearest_point(B, x)) for x in rng.uniform(-3, 3, (500, 2)))
    assert diffs > 0


def test_packing_radius():
    assert abs(lg.packing_radius(lg.BASES["square"]) - 0.5) < 1e-12
