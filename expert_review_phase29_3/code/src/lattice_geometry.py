"""Two-dimensional lattice geometry for illustrations (E7).

The pictures illustrate rounding to the nearest lattice point under noise.  They are a geometric
illustration, NOT an exact model of the one-dimensional decoding in Regev's scheme (which is the
1-D lattice qZ/... decoding on the circle Z_q, see Lemma 3.3).

Educational and research implementation. Not intended for production cryptographic use.
"""
from __future__ import annotations

import itertools
from typing import Tuple

import numpy as np

BASES = {
    "square": np.array([[1.0, 0.0], [0.0, 1.0]]),
    "hexagonal": np.array([[1.0, 0.0], [0.5, np.sqrt(3) / 2]]),
    "skewed": np.array([[1.0, 0.0], [0.9, 0.35]]),
}


def lattice_points(basis: np.ndarray, radius: int) -> np.ndarray:
    coeffs = np.array(list(itertools.product(range(-radius, radius + 1), repeat=2)))
    return coeffs @ basis


def nearest_point(basis: np.ndarray, x: np.ndarray, search: int = 3) -> np.ndarray:
    """Exact closest lattice point by local exhaustive search around Babai rounding (fine in 2-D)."""
    c0 = np.rint(np.linalg.solve(basis.T, x))
    best, bd = None, np.inf
    for dx in range(-search, search + 1):
        for dy in range(-search, search + 1):
            p = (c0 + np.array([dx, dy])) @ basis
            d = np.sum((p - x) ** 2)
            if d < bd:
                best, bd = p, d
    return best


def babai_round(basis: np.ndarray, x: np.ndarray) -> np.ndarray:
    """Babai rounding in the given basis (may differ from nearest point for skewed bases)."""
    return np.rint(np.linalg.solve(basis.T, x)) @ basis


def packing_radius(basis: np.ndarray) -> float:
    pts = lattice_points(basis, 3)
    d = np.sqrt((pts ** 2).sum(axis=1))
    return float(d[d > 1e-12].min() / 2)
