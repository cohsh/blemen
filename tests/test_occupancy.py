"""Check the occupancy inputs and geometry."""
from __future__ import annotations

import pytest

from blemen.occupancy import (
    parse_occupancy_spec,
    resolve_occupancy_per_atom,
)


def test_parse_occupancy_spec_basic():
    out = parse_occupancy_spec("W=W:0.5,Mo:0.5;Zn=Zn:0.7,Mg:0.3")
    assert out == {
        "W": [("W", 0.5), ("Mo", 0.5)],
        "Zn": [("Zn", 0.7), ("Mg", 0.3)],
    }


def test_resolve_per_atom_static_spec_assigns_by_symbol(cubic_perovskite_KMgF3):
    out = resolve_occupancy_per_atom(cubic_perovskite_KMgF3,
                                     "K=K:0.5,Rb:0.5")
    assert len(out) == 1
    components = next(iter(out.values()))
    assert components == [("K", 0.5), ("Rb", 0.5)]


def test_resolve_per_atom_skips_for_empty_spec(cubic_perovskite_KMgF3):
    assert resolve_occupancy_per_atom(cubic_perovskite_KMgF3, None) == {}
    assert resolve_occupancy_per_atom(cubic_perovskite_KMgF3, "") == {}


@pytest.mark.parametrize("spec", ["Na=Na:1;Na=K:1", "Na=Na:0.6,Na:0.4", "Na=Na:0.65,K:"])
def test_reject_invalid_site_specifications(spec):
    with pytest.raises(ValueError):
        parse_occupancy_spec(spec)
