"""Tests for background themes."""
from blemen.themes import THEMES, resolve_theme


def test_resolve_known_and_fallback():
    assert resolve_theme("dark")["bg"] == (0.035, 0.043, 0.059)
    assert resolve_theme("unknown-theme") is THEMES["white"]

    for t in THEMES.values():
        assert len(t["bg"]) == 3 and all(0.0 <= c <= 1.0 for c in t["bg"])
        assert len(t["fg"]) == 3 and all(0 <= c <= 255 for c in t["fg"])


def test_dark_is_light_fg():
    assert min(resolve_theme("dark")["fg"]) > 200
    assert max(resolve_theme("light")["fg"]) < 60
