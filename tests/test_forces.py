"""Check the forces inputs and geometry."""
from __future__ import annotations

import numpy as np
import pytest

from blemen.forces import (
    parse_force_color,
    resolve_forces,
)


def test_parse_force_color_basic():
    assert parse_force_color("0.1,0.2,0.3") == (0.1, 0.2, 0.3)


def test_parse_force_color_rejects_non_triples():
    with pytest.raises(ValueError, match="expects 'r,g,b'"):
        parse_force_color("1.0,0.5")


def test_resolve_forces_none_returns_none(cubic_perovskite_KMgF3):
    assert resolve_forces(cubic_perovskite_KMgF3, None) is None


def test_resolve_forces_array_passthrough(cubic_perovskite_KMgF3):
    n = len(cubic_perovskite_KMgF3)
    f = np.ones((n, 3))
    out = resolve_forces(cubic_perovskite_KMgF3, f)
    assert out.shape == (n, 3)
    assert np.allclose(out, 1.0)


def test_resolve_forces_zero_pads_short_array(cubic_perovskite_KMgF3):
    n = len(cubic_perovskite_KMgF3)
    f = np.full((n - 1, 3), 2.0)
    out = resolve_forces(cubic_perovskite_KMgF3, f)
    assert out.shape == (n, 3)
    assert np.allclose(out[-1], 0.0)        # padded row carries no arrow
    assert np.allclose(out[: n - 1], 2.0)


def test_resolve_forces_rejects_bad_shape(cubic_perovskite_KMgF3):
    with pytest.raises(ValueError, match=r"\(N, 3\)"):
        resolve_forces(cubic_perovskite_KMgF3, np.ones((4, 2)))


def test_resolve_forces_rejects_too_many_rows(cubic_perovskite_KMgF3):
    n = len(cubic_perovskite_KMgF3)
    with pytest.raises(ValueError, match="rows but the structure"):
        resolve_forces(cubic_perovskite_KMgF3, np.ones((n + 3, 3)))
