"""Palette lookups and per-atom radii."""
from __future__ import annotations

import numpy as np
import pytest

from blemen.palette import (
    SLIDE_OVERRIDES,
    palette_colors,
    slide_radii,
)


def test_palette_jmol_uses_ase_table():
    from ase.data.colors import jmol_colors
    Z = np.array([6, 7, 8])
    out = palette_colors(Z, "jmol")
    np.testing.assert_array_equal(out, jmol_colors[Z])


def test_palette_slide_collapses_lanthanides_to_gold():
    Z = np.array([57, 58, 59])
    out = palette_colors(Z, "slide")
    gold = np.array(SLIDE_OVERRIDES["lanthanide"])
    for row in out:
        np.testing.assert_array_almost_equal(row, gold)


def test_palette_unknown_raises():
    with pytest.raises(ValueError, match="unknown palette"):
        palette_colors(np.array([1]), "unknown-palette")


def test_slide_radii_proportional_to_covalent():
    from ase.data import covalent_radii
    Z = np.array([1, 6, 8, 26])
    r = slide_radii(Z, scale=0.55)
    np.testing.assert_array_almost_equal(r, covalent_radii[Z] * 0.55)
