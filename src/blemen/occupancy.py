"""Resolve fractional site occupancies for split spheres in Blender."""
from __future__ import annotations

from ase import Atoms


OccComponents = list[tuple[str, float]]


def parse_occupancy_spec(spec: str) -> dict[str, OccComponents]:
    """Map source symbols to component fractions, as in ``Na=Na:0.65,K:0.35``."""
    out: dict[str, OccComponents] = {}
    for item in spec.split(";"):
        if not item.strip():
            continue
        source, mix = item.split("=", 1)
        source = source.strip()
        components: OccComponents = []
        for part in mix.split(","):
            symbol, fraction = part.split(":")
            components.append((symbol.strip(), float(fraction)))
        if source in out or len(dict(components)) != len(components):
            raise ValueError(f"Repeated source or component at {source} sites")
        out[source] = components
    return out


def occupancy_from_atoms_info(atoms: Atoms) -> dict[int, OccComponents]:
    """Look up CIF occupancy by ASE site kind, then by tag or chemical symbol.

    Symbol matching may be ambiguous for inequivalent sites of the same element.
    """
    info = atoms.info.get("occupancy")
    if not info:
        return {}
    tags = atoms.arrays.get("spacegroup_kinds")
    if tags is None:
        tags = atoms.get_tags()
    syms = atoms.get_chemical_symbols()

    def _take(per_site):
        components = [(str(sym), float(frac)) for sym, frac in per_site.items()]
        if len(components) >= 2 or (len(components) == 1 and components[0][1] != 1.0):
            return components
        return None

    out: dict[int, OccComponents] = {}
    for i, (tag, s) in enumerate(zip(tags, syms)):
        per_site = info.get(str(tag)) or info.get(tag)
        if per_site and s in per_site:
            comp = _take(per_site)
            if comp is not None:
                out[i] = comp
            continue
        for v in info.values():
            if s in v:
                comp = _take(v)
                if comp is not None:
                    out[i] = comp
                break
    return out


def resolve_occupancy_per_atom(
    atoms: Atoms,
    spec: str | dict[str, OccComponents] | None,
) -> dict[int, OccComponents]:
    """Map atom indices to element symbols and site fractions.

    Pass ``'auto'`` to read occupancies from CIF metadata, a string in the
    format accepted by ``parse_occupancy_spec``, or a dictionary keyed by
    element symbol."""
    if not spec:
        return {}
    if isinstance(spec, str) and spec.strip().lower() == "auto":
        return occupancy_from_atoms_info(atoms)
    by_symbol = parse_occupancy_spec(spec) if isinstance(spec, str) else spec
    if not by_symbol:
        return {}
    syms = atoms.get_chemical_symbols()
    out: dict[int, OccComponents] = {}
    for i, s in enumerate(syms):
        if s in by_symbol:
            out[i] = by_symbol[s]
    return out
