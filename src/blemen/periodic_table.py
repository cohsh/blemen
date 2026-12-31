"""Bevelled, illuminated periodic-table tiles with raised element symbols."""
from __future__ import annotations

import math
from pathlib import Path

from ase.utils.ptable import ptable

from .blender_backend import _begin_scene, _configure_png, _glossy_material, _write_png

# ASE uses rows 9 and 10 for the two detached series.
PT_LAYOUT = {a.symbol: (round(float(a.x)), round(float(-a.y))) for a in ptable(spacing=1.0)}
DEFAULT_SIZE = (1100, 620)
DEFAULT_TILT = 38.0
DEFAULT_AZIMUTH = 0.0
DEFAULT_WINDOW = "full"
DEFAULT_SUPERSAMPLE = 2
DEFAULT_SAMPLES = 48

DARK_TILE = (0.14, 0.15, 0.17)
WARM = (1.0, 0.72, 0.30)


def _base_for(elem: str, color) -> tuple:
    """Return the colour of an active tile, using the default for unspecified elements."""
    if isinstance(color, dict):
        return tuple(color.get(elem, WARM))
    if color is not None:
        return tuple(color)
    return WARM


def _window_elements(active: set[str], window: str, pad: int = 1) -> list[str]:
    """Return the full table or the padded rectangle enclosing the active elements."""
    if window != "auto" or not active:
        return list(PT_LAYOUT)
    gs = [PT_LAYOUT[e][0] for e in active]
    ps = [PT_LAYOUT[e][1] for e in active]
    g0, g1, p0, p1 = min(gs) - pad, max(gs) + pad, min(ps) - pad, max(ps) + pad
    return [e for e, (g, p) in PT_LAYOUT.items() if g0 <= g <= g1 and p0 <= p <= p1]


def build_cells(values=None, highlight=None, color=None, window=DEFAULT_WINDOW, pad=1):
    """Return element, column, row, activation, RGB and height input for each tile.

    Values are clamped to [0, 1]. A highlighted symbol without a value
    receives full height. A supplied zero remains lit at base height.
    """
    if window not in ("auto", "full") or not isinstance(pad, int) or pad < 0:
        raise ValueError("Choose full or auto with non-negative integer padding")
    values = {} if values is None else values
    if isinstance(highlight, str):
        highlight = [highlight]
    active = set(values).union(() if highlight is None else highlight)
    colors = set(color) if isinstance(color, dict) else set()
    unknown = (active | colors) - PT_LAYOUT.keys()
    if unknown:
        raise ValueError("Unknown element symbol " + ", ".join(sorted(map(str, unknown))))
    cells = []
    for elem in _window_elements(active, window, pad):
        g, p = PT_LAYOUT[elem]
        enabled = elem in active
        value = float(values.get(elem, enabled))
        if not math.isfinite(value):
            raise ValueError(f"Non-finite value for {elem}")
        base = _base_for(elem, color) if enabled else DARK_TILE
        if len(base) != 3 or not all(0 <= v <= 1 for v in base):
            raise ValueError("Expected three colour components in [0, 1]")
        cells.append(dict(elem=elem, g=g, p=p, active=enabled, base=list(base),
                          value=max(0.0, min(1.0, value))))
    return cells


def _height(cell, base, maximum):
    return base + math.sqrt(cell["value"]) * (maximum - base)


_LIGHT_DIR = (-0.30, -0.50, 0.81)


def _beveled_cube(bpy, bmesh, name, cx, cy, sx, sy, sz, bevel=0.05):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.scale = (sx, sy, sz)
    ob.location = (cx, cy, sz / 2)
    bev = ob.modifiers.new("bev", "BEVEL")
    bev.width = bevel
    bev.segments = 3
    me.shade_smooth()
    return ob


def _tile_material(bpy, name, base):
    """Vary the tile brightness with the orientation of each face."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    for nm in ("Emission Color", "Emission"):
        if nm in b.inputs:
            b.inputs[nm].default_value = (base[0], base[1], base[2], 1)
            break
    if "Emission Strength" in b.inputs:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        dot = nt.nodes.new("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        dot.inputs[1].default_value = _LIGHT_DIR
        mr = nt.nodes.new("ShaderNodeMapRange")
        nt.links.new(geo.outputs["Normal"], dot.inputs[0])
        nt.links.new(dot.outputs["Value"], mr.inputs["Value"])
        mr.inputs["From Min"].default_value = 0.0
        mr.inputs["From Max"].default_value = 0.81
        mr.inputs["To Min"].default_value = 0.34
        mr.inputs["To Max"].default_value = 1.0
        nt.links.new(mr.outputs["Result"], b.inputs["Emission Strength"])
    return m


def _text_material(bpy, name, block_rgb):
    """Shade the face of a raised symbol dark grey and tint its sides to match the tile."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    inv = nt.nodes.new("ShaderNodeMapRange")
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    side = [min(1.0, x * 0.55) for x in block_rgb]
    nt.links.new(geo.outputs["Normal"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], inv.inputs["Value"])
    inv.inputs["From Min"].default_value = 0.0
    inv.inputs["From Max"].default_value = 1.0
    inv.inputs["To Min"].default_value = 1.0
    inv.inputs["To Max"].default_value = 0.0
    nt.links.new(inv.outputs["Result"], mix.inputs[0])
    mix.inputs[6].default_value = (0.03, 0.03, 0.04, 1)
    mix.inputs[7].default_value = (side[0], side[1], side[2], 1)
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.5
    return m


def _symbol(bpy, text, font, mat):
    cu = bpy.data.curves.new(f"tx{text}", type="FONT")
    cu.body = text
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.size = 1.0
    cu.extrude = 0.05
    if font is not None:
        cu.font = font
    ob = bpy.data.objects.new(f"tx{text}", cu)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def _area_light(bpy, mathutils, name, loc, target, energy, size):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.energy = energy
    ld.size = size
    lo = bpy.data.objects.new(name, ld)
    bpy.context.collection.objects.link(lo)
    lo.location = loc
    d = mathutils.Vector(target) - mathutils.Vector(loc)
    lo.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return lo


def _ortho_cam(bpy, center, scale, tilt, az=0.0):
    cam_d = bpy.data.cameras.new("cam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = scale
    cam = bpy.data.objects.new("cam", cam_d)
    bpy.context.collection.objects.link(cam)
    ct, st, ca, sa = math.cos(tilt), math.sin(tilt), math.cos(az), math.sin(az)
    fwd = (-sa * st, ca * st, -ct)
    dist = 60.0
    cam.location = (center[0] - dist * fwd[0], center[1] - dist * fwd[1],
                    center[2] - dist * fwd[2])
    cam.rotation_euler = (tilt, 0.0, az)
    bpy.context.scene.camera = cam
    return cam


def _add_tiles(bpy, bmesh, cells, cell_h, lbl_font, lbl_dim):
    """Create the tiles and return each symbol with its position and tile height."""
    label_objs = []
    materials = {}
    for c in cells:
        g, p = c["g"], c["p"]
        height = cell_h(c)
        ob = _beveled_cube(bpy, bmesh, f"{g}_{p}", g, -p, 0.92, 0.92, height)
        key = (c["active"], tuple(c["base"]))
        if key not in materials:
            if c["active"]:
                surface = _tile_material(bpy, f"pc{g}_{p}", c["base"])
                lettering = _text_material(bpy, f"txm{g}_{p}", c["base"])
            else:
                surface = _glossy_material(bpy, "inactive", c["base"], rough=0.42, spec=0.35, coat=0)
                lettering = lbl_dim
            materials[key] = surface, lettering
        surface, tmat = materials[key]
        ob.data.materials.append(surface)
        tob = _symbol(bpy, c["elem"], lbl_font, tmat)
        label_objs.append((tob, g, -p, height))
    return label_objs


def _fit_symbols(bpy, label_objs):
    """Scale each symbol to fit its tile and position it above the top face."""
    bpy.context.view_layer.update()
    for tob, gx, gy, ztop in label_objs:
        dx, dy = tob.dimensions.x, tob.dimensions.y
        sf = 0.58 / dy if dy > 1e-4 else 0.6
        if dx > 1e-4 and sf * dx > 0.84:
            sf = 0.84 / dx
        tob.scale = (sf, sf, sf)
        tob.location = (gx, gy, ztop + 0.004)


def _frame_table(bpy, mathutils, cells, W, H, tilt, az, th_max):
    """Fit the orthographic camera to the projected grid and add three lights."""
    gs = [c["g"] for c in cells]
    ps = [c["p"] for c in cells]
    cx = (min(gs) + max(gs)) / 2.0
    cy = -(min(ps) + max(ps)) / 2.0
    boxw, boxh = max(gs) - min(gs) + 1, max(ps) - min(ps) + 1
    fill = 0.94
    ct, st, ca, sa = math.cos(tilt), math.sin(tilt), math.cos(az), math.sin(az)
    need_w = boxw * abs(ca) + boxh * abs(sa)
    need_h = (boxw * abs(sa) + boxh * abs(ca)) * ct + (th_max + 0.25) * st
    scale = max(need_w / W, need_h / H) * max(W, H) / fill
    _ortho_cam(bpy, (cx, cy, th_max * 0.42), scale, tilt, az=az)
    _area_light(bpy, mathutils, "key", (cx + 10, cy - 16, 20), (cx, cy, 0), 6000, 14)
    _area_light(bpy, mathutils, "fill", (cx - 16, cy - 6, 12), (cx, cy, 0), 1500, 22)
    _area_light(bpy, mathutils, "rim", (cx, cy + 14, 16), (cx, cy, 0), 900, 18)


def render_table(out_png, values=None, highlight=None, color=None,
                 window=DEFAULT_WINDOW, size=DEFAULT_SIZE, tilt_deg=DEFAULT_TILT,
                 az_deg=DEFAULT_AZIMUTH, label_font=None, supersample=DEFAULT_SUPERSAMPLE,
                 th_base=0.9, th_max=2.0, pad=1, *, engine="eevee", samples=DEFAULT_SAMPLES):
    """Render a transparent PNG with raised tiles and extruded element symbols.

    Supply a mapping from symbols to values in [0, 1], or highlight additional
    symbols at full height. The rise above the base scales with the square
    root of the value. Use one linear RGB triple or a mapping by symbol.
    With window="auto", keep only the selected region plus pad rows and columns.
    Size is the final (width, height) in pixels after supersampling.
    """
    cells = build_cells(values, highlight, color, window, pad)
    if len(size) != 2 or any(not isinstance(v, int) or v < 1 for v in (*size, supersample, samples)):
        raise ValueError("Expected positive integer dimensions, supersampling and samples")
    if not 0 < th_base <= th_max or not math.isfinite(th_max):
        raise ValueError("Invalid tile heights")
    if not 0 <= tilt_deg < 90 or not math.isfinite(az_deg):
        raise ValueError("Use a tilt in [0, 90) and a finite azimuth")
    out = Path(out_png)
    if out.suffix.lower() != ".png":
        raise ValueError("Choose a .png output")
    if label_font is not None and not Path(label_font).is_file():
        raise ValueError("Font file does not exist")
    bpy, bmesh, engine = _begin_scene(engine)
    import mathutils

    scene = bpy.context.scene
    width, height = size
    _configure_png(scene, engine, width * supersample, height * supersample, True, samples)
    if engine != "CYCLES":
        scene.eevee.taa_render_samples = samples
        if hasattr(scene.eevee, "use_shadows"):
            scene.eevee.use_shadows = True
    font = bpy.data.fonts.load(str(Path(label_font).resolve())) if label_font else None
    dim = _glossy_material(bpy, "ldim", (0.52, 0.54, 0.59), rough=0.6, spec=0.35, coat=0.10)
    labels = _add_tiles(bpy, bmesh, cells, lambda cell: _height(cell, th_base, th_max), font, dim)
    _fit_symbols(bpy, labels)
    _frame_table(bpy, mathutils, cells, width, height,
                 math.radians(tilt_deg), math.radians(az_deg), th_max)
    _write_png(bpy, scene, out, size=size if supersample > 1 else None)
    return str(out)
