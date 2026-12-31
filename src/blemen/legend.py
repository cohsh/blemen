"""Compose an element-colour legend onto an existing crystal PNG."""
from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory

from ase import Atoms

from .palette import slide_radii


def _load_font(size: int):
    from PIL import ImageFont
    return ImageFont.load_default(size=size)


def _legend_icons(numbers, size, *, palette, color_override, material, engine, samples, directory):
    """Render all equal-size legend spheres in one transparent Blender scene."""
    from PIL import Image
    from .blender_backend import render_blender

    count = len(numbers)
    atoms = Atoms(numbers=numbers, positions=[(i, 0, 0) for i in range(count)])
    radii = slide_radii(atoms.numbers)
    scales = {symbol: 0.45 / radius
              for symbol, radius in zip(atoms.get_chemical_symbols(), radii)}
    with TemporaryDirectory(dir=directory) as folder:
        image_path = Path(folder) / "legend.png"
        render_blender(
            atoms, image_path, "0x", engine=engine, samples=samples,
            material=material, palette=palette, color_override=color_override,
            radius_override=scales, frame_edges=[], transparent_bg=True,
            bbox=(-0.5, -0.5, count - 0.5, 0.5), canvas_width=count * size,
        )
        with Image.open(image_path) as image:
            if image.size != (count * size, size):
                raise ValueError("Unexpected Blender legend dimensions")
            return [image.crop((i * size, 0, (i + 1) * size, size)).convert("RGBA")
                    for i in range(count)]


def append_element_legend(png_path: Path, atoms: Atoms, palette: str,
                          position: str = "right", icon_px: int = 64,
                          color_override: dict[str, tuple[float, float, float]] | None = None,
                          extra_symbols: list[str] | None = None,
                          material: str = "matte", *, engine: str = "cycles",
                          samples: int = 128) -> None:
    """Add Blender-rendered element icons and labels to an existing figure.

    Supply the same palette, overrides, material and engine as the structure.
    Extra symbols can represent additional components of partially occupied sites.
    """
    if position not in ("left", "right", "top", "bottom"):
        return
    if icon_px < 4:
        raise ValueError("Legend icons must be at least four pixels wide")
    from PIL import Image, ImageDraw
    import ase.data
    crystal = Image.open(png_path).convert("RGBA")
    cw, ch = crystal.size

    Z_set = set(int(z) for z in atoms.numbers)
    if extra_symbols:
        for s in extra_symbols:
            Z_set.add(int(ase.data.atomic_numbers[s]))
    unique_Z = sorted(Z_set)
    if not unique_Z:
        return
    icons = _legend_icons(
        unique_Z, icon_px, palette=palette, color_override=color_override,
        material=material, engine=engine, samples=samples, directory=Path(png_path).parent,
    )

    icon_text_gap = max(10, icon_px // 5)
    row_gap_v = max(10, icon_px // 4)
    col_gap_h = max(20, icon_px // 2)
    margin = max(12, icon_px // 4)
    font_px = int(icon_px * 0.78)
    font = _load_font(font_px)

    test = Image.new("RGBA", (1, 1))
    td = ImageDraw.Draw(test)
    bboxes = [td.textbbox((0, 0), ase.data.chemical_symbols[Z], font=font)
              for Z in unique_Z]
    label_widths = [b[2] - b[0] for b in bboxes]
    label_heights = [b[3] - b[1] for b in bboxes]
    label_top_offsets = [b[1] for b in bboxes]

    row_h = max(icon_px, max(label_heights)) + row_gap_v

    if position in ("right", "left"):
        strip_w = margin + icon_px + icon_text_gap + max(label_widths) + margin
        strip_h = margin + row_h * len(unique_Z) - row_gap_v + margin
    else:
        entries_w = sum(icon_px + icon_text_gap + lw for lw in label_widths)
        gaps_w = col_gap_h * (len(unique_Z) - 1) if len(unique_Z) > 1 else 0
        strip_w = margin + entries_w + gaps_w + margin
        strip_h = margin + max(icon_px, max(label_heights)) + margin

    strip = Image.new("RGBA", (strip_w, strip_h), (255, 255, 255, 255))
    sd = ImageDraw.Draw(strip)

    vertical_strip = position in ("right", "left")
    x = margin
    r = icon_px // 2
    for k, (number, icon, lw, lh, ltop) in enumerate(zip(
            unique_Z, icons, label_widths, label_heights, label_top_offsets)):
        cy = (margin + k * row_h + row_h // 2 - row_gap_v // 2 if vertical_strip
              else margin + max(icon_px, max(label_heights)) // 2)
        strip.alpha_composite(icon, (x, cy - r))
        tx = x + icon_px + icon_text_gap
        sd.text((tx, cy - lh // 2 - ltop), ase.data.chemical_symbols[number],
                fill=(20, 20, 20, 255), font=font)
        if not vertical_strip:
            x = tx + lw + col_gap_h

    size = (cw + strip_w, max(ch, strip_h)) if vertical_strip else (max(cw, strip_w), ch + strip_h)
    out = Image.new("RGBA", size, "white")
    layers = (crystal, strip) if position in ("right", "bottom") else (strip, crystal)
    offset = 0
    for layer in layers:
        if vertical_strip:
            out.paste(layer, (offset, (out.height - layer.height) // 2))
            offset += layer.width
        else:
            out.paste(layer, ((out.width - layer.width) // 2, offset))
            offset += layer.height
    out.convert("RGB").save(png_path)
