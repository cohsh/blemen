"""Element palettes backed by the Jmol colours supplied by ASE."""
from __future__ import annotations

import numpy as np
from ase.data import atomic_numbers, chemical_symbols, covalent_radii
from ase.data.colors import jmol_colors


DEFAULT_PALETTE = "jmol"
PALETTES = (DEFAULT_PALETTE, "slide")

SLIDE_OVERRIDES: dict[str, tuple[float, float, float]] = {
    "lanthanide": (0.95, 0.78, 0.20),
    "actinide":   (0.85, 0.55, 0.20),
    "oxygen":     (0.86, 0.18, 0.18),
    "hydrogen":   (0.92, 0.92, 0.95),
    "halogen":    (0.45, 0.82, 0.45),
}

_FALLBACK = (0.55, 0.55, 0.65)


def _element_color(Z: int, palette: str, overrides) -> tuple[float, float, float]:
    if overrides and 0 <= Z < len(chemical_symbols):
        symbol = chemical_symbols[Z]
        if symbol in overrides:
            return tuple(overrides[symbol])
    if palette == "slide":
        if 57 <= Z <= 71:
            return SLIDE_OVERRIDES["lanthanide"]
        if 89 <= Z <= 103:
            return SLIDE_OVERRIDES["actinide"]
        if Z == 8:
            return SLIDE_OVERRIDES["oxygen"]
        if Z == 1:
            return SLIDE_OVERRIDES["hydrogen"]
        if Z in (9, 17, 35, 53, 85):
            return SLIDE_OVERRIDES["halogen"]
    return tuple(jmol_colors[Z]) if 0 <= Z < len(jmol_colors) else _FALLBACK


def _check_palette(palette: str) -> None:
    if palette not in PALETTES:
        raise ValueError(f"unknown palette: {palette}")


def palette_colors(numbers: np.ndarray, palette: str = DEFAULT_PALETTE,
                   color_override: dict | None = None) -> np.ndarray:
    """Return the RGB values for an array of atomic numbers."""
    _check_palette(palette)
    return np.array([_element_color(int(z), palette, color_override) for z in numbers],
                    dtype=float).reshape(-1, 3)


def symbol_color(symbol: str, palette: str, overrides=None):
    """Look up one element with the same rules used for a complete scene."""
    _check_palette(palette)
    return _element_color(atomic_numbers[symbol], palette, overrides)


def slide_radii(numbers: np.ndarray, scale: float = 0.55) -> np.ndarray:
    """Return covalent radii in angstroms multiplied by ``scale``."""
    return np.array([covalent_radii[int(Z)] * scale for Z in numbers])


def parse_rgb(spec: str) -> tuple[float, float, float]:
    parts = [float(v) for v in spec.split(",")]
    if len(parts) != 3 or not all(0 <= v <= 1 for v in parts):
        raise ValueError("Colour expects 'r,g,b' in the range 0 to 1")
    return tuple(parts)
