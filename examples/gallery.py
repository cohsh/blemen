"""Render the documentation figures in a fresh Blender Python process."""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from ase.build import bulk

from make_inputs import perovskite, salt_cell
from blemen import DEFAULT_PALETTE, VIEW_PRESETS, add_boundary_images, detect_bonds, render_blender
from blemen.scene import atom_style, cell_corners, frame_bounds, rotation_matrix

# The two fluoride images differ only in the Blender render engine.
CASES = ("fluoride-cycles", "fluoride-eevee", "salt", "diamond", "occupancy", "layers")


def scene(name):
    """Return the structure, camera rotation and styling of one example."""
    if name.startswith("fluoride-"):
        atoms = add_boundary_images(perovskite())
        return atoms, VIEW_PRESETS["111-tilt"], dict(
            radius_override={"K": 0.40, "Mg": 0.64},
            color_override={"K": (0.022, 0.155, 0.43), "Mg": (0.88, 0.31, 0.018),
                            "F": (0.015, 0.57, 0.36)},
            bonds=detect_bonds(atoms, "Mg-F:2.1"), polyhedra_spec="Mg-F:6",
            polyhedra_opacity=0.19,
        )
    if name == "salt":
        atoms = add_boundary_images(salt_cell())
        return atoms, VIEW_PRESETS["110-tilt"], dict(
            bg_color=(0.022, 0.032, 0.060),
            color_override={"Na": (0.02, 0.57, 0.55), "Cl": (0.82, 0.91, 1.0)},
            radius_override={"Na": 0.56, "Cl": 0.85},
            bonds=detect_bonds(atoms, "Na-Cl:2.9"), bond_radius=0.084,
        )
    if name == "diamond":
        atoms = add_boundary_images(bulk("C", "diamond", a=3.57, cubic=True))
        return atoms, VIEW_PRESETS["111-tilt"], dict(
            color_override={"C": (0.06, 0.20, 0.39)}, radius_override={"C": 0.55},
            bg_color=(0.88, 0.94, 0.97), bonds=detect_bonds(atoms, "C-C:1.6"),
            bond_radius=0.07, cell_line_radius=0.012,
        )
    if name == "occupancy":
        atoms = add_boundary_images(salt_cell())
        return atoms, VIEW_PRESETS["111-tilt"], dict(
            occupancy_spec="Na=Na:0.65,K:0.35", radius_override={"Na": 0.74, "Cl": 0.65},
            color_override={"Na": (0.015, 0.20, 0.36), "K": (1.0, 0.38, 0.02),
                            "Cl": (0.32, 0.67, 0.58)},
            cell_line_radius=0.024,
        )
    if name == "layers":
        from ase.build import graphene
        atoms = graphene(a=2.46, vacuum=2.0, size=(4, 4, 1))
        return atoms, "46x", dict(
            bonds=detect_bonds(atoms, "C-C:1.5"), bond_radius=0.095,
            radius_override={"C": 0.82}, color_override={"C": (0.11, 0.52, 0.65)},
            bg_color=(0.018, 0.030, 0.062), frame_edges=[],
            highlight_indices=[10], highlight_color=(0.95, 0.36, 0.04),
            glow_strength=6.0,
        )
    raise ValueError("Unknown example")


def render(name, output, width, samples):
    atoms, rotation, options = scene(name)
    engine = "eevee" if name == "fluoride-eevee" else "cycles"
    target = output / (name + ".png")
    points = atoms.positions
    if options.get("frame_edges") is None:
        points = np.vstack([points, cell_corners(atoms.cell)])
    _, radii = atom_style(atoms, DEFAULT_PALETTE, None, options["radius_override"], 0)
    x0, y0, x1, y1 = frame_bounds(points @ rotation_matrix(rotation), radii.max())
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    half = max((x1 - x0) * 5 / 6, y1 - y0) * 0.54
    options["bbox"] = (cx - 1.2 * half, cy - half, cx + 1.2 * half, cy + half)

    render_blender(atoms, target, rotation, material="glossy", engine=engine,
                   canvas_width=width, samples=samples, **options)
    print(f"{name}  {engine}  {len(atoms)} sites  {target.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--case", choices=CASES)
    parser.add_argument("--width", type=int, default=840)
    parser.add_argument("--samples", type=int, default=16)
    args = parser.parse_args()
    for item in ([args.case] if args.case else CASES):
        render(item, args.output, args.width, args.samples)
