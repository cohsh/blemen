"""Place element labels in the image margins and connect them to projected atoms."""
from __future__ import annotations

from .palette import DEFAULT_PALETTE

from pathlib import Path

import numpy as np

from .legend import _load_font
from .palette import palette_colors


def _screen_px(render_info):
    """Return pixel coordinates and camera depth for each atom.

    Image rows increase downwards, so projection reverses the vertical axis."""
    xlo, ylo, xhi, yhi = render_info["frame"]
    cw, ch = render_info["canvas"]
    pos = np.asarray(render_info["pos_rot"], float)
    w, h = (xhi - xlo) or 1.0, (yhi - ylo) or 1.0
    px = (pos[:, 0] - xlo) / w * cw
    py = (yhi - pos[:, 1]) / h * ch
    return px, py, pos[:, 2]


def _representatives(render_info):
    """Choose one atom per element for the label leader line.

    Among atoms at or in front of the median depth for each element,
    select the one farthest from the image centre."""
    px, py, pz = _screen_px(render_info)
    nums = np.asarray(render_info["numbers"])
    nums = nums[:len(nums) - render_info.get("n_ghost", 0)]
    cw, ch = render_info["canvas"]
    cx, cy = cw / 2.0, ch / 2.0
    reps = {}
    for z in sorted({int(v) for v in nums if v > 0}):
        idx = np.where(nums == z)[0]
        if not len(idx):
            continue
        depth = pz[idx]
        front = idx[depth >= np.median(depth)]
        if not len(front):
            front = idx
        d2 = (px[front] - cx) ** 2 + (py[front] - cy) ** 2
        k = int(front[int(np.argmax(d2))])
        reps[z] = (float(px[k]), float(py[k]))
    return reps


def append_site_labels(png_path: Path, render_info: dict, palette: str = DEFAULT_PALETTE,
                       color_override: dict | None = None,
                       font_px: int | None = None,
                       text_color: tuple[int, int, int] = (20, 20, 20),
                       bg: tuple[int, int, int] = (255, 255, 255)) -> None:
    """Add one label per element to the margins of the rendered PNG.

    Pass the projection data returned by ``render_blender`` as ``render_info``.
    Use ``bg`` for the margins and ``text_color`` for the labels."""
    from PIL import Image, ImageDraw
    import ase.data

    crystal = Image.open(png_path).convert("RGBA")
    cw, ch = crystal.size
    reps = _representatives(render_info)
    if not reps:
        return

    zs = sorted(reps)
    cmap = palette_colors(np.array(zs), palette, color_override)

    font_px = font_px or max(18, ch // 26)
    font = _load_font(font_px)
    probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    syms = [ase.data.chemical_symbols[z] for z in zs]
    boxes = [probe.textbbox((0, 0), s, font=font) for s in syms]
    label_w = max(b[2] - b[0] for b in boxes)
    dot_r = max(4, font_px // 5)
    pad = max(16, font_px // 2)
    margin = pad + dot_r + pad + label_w + pad

    out = Image.new("RGBA", (cw + 2 * margin, ch), (*bg, 255))
    out.paste(crystal, (margin, 0))
    draw = ImageDraw.Draw(out)


    left = sorted([z for z in zs if reps[z][0] < cw / 2], key=lambda z: reps[z][1])
    right = sorted([z for z in zs if reps[z][0] >= cw / 2], key=lambda z: reps[z][1])

    def _slots(n):
        if n == 0:
            return []
        if n == 1:
            return [ch * 0.5]
        top, bot = ch * 0.12, ch * 0.88
        return [top + (bot - top) * i / (n - 1) for i in range(n)]

    for side, group in (("L", left), ("R", right)):
        for z, ly in zip(group, _slots(len(group))):
            sym = ase.data.chemical_symbols[z]
            k = zs.index(z)
            rgb = tuple(int(255 * c) for c in cmap[k])
            ax, ay = reps[z][0] + margin, reps[z][1]
            tb = probe.textbbox((0, 0), sym, font=font)
            th = tb[3] - tb[1]
            if side == "L":
                tx = pad
                anchor = (margin - pad, ly)
            else:
                tx = cw + margin + pad + dot_r + pad
                anchor = (cw + margin + pad, ly)
            draw.line([anchor, (ax, ay)], fill=(*rgb, 235), width=2)
            draw.ellipse((ax - dot_r, ay - dot_r, ax + dot_r, ay + dot_r),
                         fill=(*rgb, 255), outline=(20, 20, 20, 255), width=2)
            draw.text((tx, ly - th / 2 - tb[1]), sym, fill=(*text_color, 255),
                      font=font)

    out.convert("RGB").save(png_path)
