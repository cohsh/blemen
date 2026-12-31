"""Recreate the full 3D table with illustrative colours and heights."""
import argparse
from pathlib import Path

from blemen import render_table

# Symbol, relative value and linear RGB. These values are decorative.
TILES = {
    "H": (0.55, (0.58, 0.3, 1.0)),
    "Be": (0.36, (0.36, 0.32, 1.0)),
    "Sc": (0.12, (0.29, 0.28, 1.0)),
    "Ti": (0.22, (0.16, 0.4, 1.0)),
    "V": (0.40, (0.1, 0.55, 1.0)),
    "Cr": (0.58, (0.08, 0.72, 1.0)),
    "Mn": (0.78, (0.12, 0.82, 0.84)),
    "Fe": (1.00, (0.1, 0.96, 0.69)),
    "Co": (0.81, (0.35, 0.93, 0.42)),
    "Ni": (0.56, (0.63, 0.93, 0.2)),
    "Cu": (0.34, (0.87, 0.89, 0.17)),
    "Zn": (0.16, (1.0, 0.77, 0.1)),
    "B": (0.20, (1.0, 0.63, 0.16)),
    "C": (0.41, (1.0, 0.48, 0.14)),
    "N": (0.65, (1.0, 0.3, 0.11)),
    "O": (0.87, (1.0, 0.14, 0.16)),
    "F": (0.36, (1.0, 0.2, 0.4)),
    "He": (0.15, (1.0, 0.25, 0.54)),
}

# Match the colour above each lanthanide, with a lower peak at Gd.
for symbol, above, value in zip(
    "La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu".split(),
    "Sc Ti V Cr Mn Fe Co Ni Cu Zn B C N O F".split(),
    (0.08, 0.12, 0.18, 0.26, 0.37, 0.49, 0.60, 0.68,
     0.60, 0.49, 0.37, 0.26, 0.18, 0.12, 0.08),
    strict=True,
):
    TILES[symbol] = value, TILES[above][1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    render_table(args.output, values={k: v for k, (v, _) in TILES.items()},
                 color={k: rgb for k, (_, rgb) in TILES.items()},
                 size=(1920, 1200), tilt_deg=26, az_deg=0)


if __name__ == "__main__":
    main()
