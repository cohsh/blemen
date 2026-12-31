"""Write idealized structures for the examples in a new output directory."""
from __future__ import annotations

import argparse
from pathlib import Path

from ase.build import bulk
from ase.io import write
from ase.spacegroup import crystal


def salt_cell():
    return bulk("NaCl", "rocksalt", a=5.64, cubic=True)


def perovskite():
    return crystal(
        ["K", "Mg", "F"],
        basis=[(0, 0, 0), (0.5, 0.5, 0.5), (0.5, 0.5, 0)],
        spacegroup=221,
        cellpar=[4, 4, 4, 90, 90, 90],
    )


def prepare(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=False)
    salt = salt_cell()
    write(output / "salt.cif", salt)
    fluoride = perovskite()
    write(output / "fluoride.cif", fluoride)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    prepare(parser.parse_args().directory)
