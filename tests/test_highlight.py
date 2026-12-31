"""Check the highlight inputs and geometry."""
from __future__ import annotations

import pytest

from blemen.highlight import (
    parse_highlight_color,
    parse_highlight_spec,
    resolve_highlighted_indices,
)


def test_parse_highlight_spec_basic():
    out = parse_highlight_spec("Na:0.5,0.5,0.5;Cl:0,0,0")
    assert out == [("Na", 0.5, 0.5, 0.5), ("Cl", 0.0, 0.0, 0.0)]


def test_parse_highlight_color_rejects_non_triples():
    with pytest.raises(ValueError, match="expects 'r,g,b'"):
        parse_highlight_color("1.0,0.5")


def test_resolve_indices_matches_by_symbol_and_frac(cubic_perovskite_KMgF3):
    idx = resolve_highlighted_indices(cubic_perovskite_KMgF3,
                                       "Mg:0.5,0.5,0.5")
    assert len(idx) == 1
    assert cubic_perovskite_KMgF3.get_chemical_symbols()[idx[0]] == "Mg"


def test_resolve_indices_handles_periodic_wrap(cubic_perovskite_KMgF3):
    # Fractional coordinate 1 wraps to 0 at the cell boundary.
    idx = resolve_highlighted_indices(cubic_perovskite_KMgF3,
                                       "K:1.0,0.0,0.0")
    assert len(idx) == 1
    assert cubic_perovskite_KMgF3.get_chemical_symbols()[idx[0]] == "K"


def test_resolve_indices_empty_for_unmatched_symbol(cubic_perovskite_KMgF3):
    assert resolve_highlighted_indices(cubic_perovskite_KMgF3,
                                        "Ne:0.5,0.5,0.5") == []


def test_resolve_indices_respects_tolerance(cubic_perovskite_KMgF3):
    # The y displacement of 0.1 exceeds the default tolerance of 0.05.
    assert resolve_highlighted_indices(cubic_perovskite_KMgF3,
                                        "Mg:0.5,0.6,0.5") == []
