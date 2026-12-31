"""Background and label colours for rendered figures.

Each theme pairs a linear RGB background (``bg``, 0 to 1) with an RGB
label colour (``fg``, 0 to 255)."""
from __future__ import annotations

THEMES: dict[str, dict] = {
    "white": {"bg": (1.0, 1.0, 1.0), "fg": (20, 20, 20)},
    "black": {"bg": (0.0, 0.0, 0.0), "fg": (232, 234, 238)},
    "dark": {"bg": (0.035, 0.043, 0.059), "fg": (232, 234, 238)},
    "slate": {"bg": (0.105, 0.107, 0.112), "fg": (236, 236, 238)},
    "light": {"bg": (0.965, 0.969, 0.975), "fg": (23, 26, 33)},
    "paper": {"bg": (0.975, 0.966, 0.948), "fg": (35, 32, 26)},
}


def resolve_theme(name: str) -> dict:
    """Look up a theme by name, using the white theme for unknown names."""
    return THEMES.get(name, THEMES["white"])
