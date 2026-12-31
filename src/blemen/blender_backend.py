"""Render a crystal with Blender Cycles or EEVEE in a dedicated background process."""
from __future__ import annotations

from .palette import DEFAULT_PALETTE, symbol_color
from .polyhedra import hull_edges

from pathlib import Path

import numpy as np
from ase import Atoms

from .forces import resolve_forces
from .scene import (atom_style, camera_frame, cell_corners,
                    cell_edges as _cell_edges, rotation_matrix as _rotation_matrix)
from .occupancy import resolve_occupancy_per_atom

# Measure wedge angles clockwise from the top of the sphere.
_PIE_START_TURN = 0.75


def _reset_scene(bpy) -> None:
    """Start each render with an empty Blender scene."""
    bpy.ops.wm.read_factory_settings(use_empty=True)


def _new_diffuse_material(bpy, name: str,
                           color: tuple[float, float, float]):
    """Create a matte material without metallic or specular reflections."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is None:
        nodes = mat.node_tree.nodes
        nodes.clear()
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        out = nodes.new("ShaderNodeOutputMaterial")
        mat.node_tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = (
        float(color[0]), float(color[1]), float(color[2]), 1.0)
    bsdf.inputs["Roughness"].default_value = 0.7
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0
    elif "Specular" in bsdf.inputs:
        bsdf.inputs["Specular"].default_value = 0.0
    if "Metallic" in bsdf.inputs:
        bsdf.inputs["Metallic"].default_value = 0.0
    return mat


def _glossy_material(bpy, name: str, color, rough=0.15, spec=0.6, coat=0.3):
    """Create a reflective material with a thin clear coat."""
    mat = _new_diffuse_material(bpy, name, color)
    b = mat.node_tree.nodes.get("Principled BSDF")
    b.inputs["Roughness"].default_value = rough
    for nm in ("Specular IOR Level", "Specular"):
        if nm in b.inputs:
            b.inputs[nm].default_value = spec
            break
    if coat > 0:
        for nm in ("Coat Weight", "Coat"):
            if nm in b.inputs:
                b.inputs[nm].default_value = coat
                break
    return mat


def _polyhedron_material(bpy, name: str, color, alpha: float):
    """Create a translucent material for coordination polyhedra."""
    mat = _new_diffuse_material(bpy, name, color)
    b = mat.node_tree.nodes.get("Principled BSDF")
    b.inputs["Alpha"].default_value = float(alpha)
    b.inputs["Roughness"].default_value = 0.45
    for attr, value in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
        if hasattr(mat, attr):
            try:
                setattr(mat, attr, value)
                break
            except (TypeError, ValueError):
                continue
    return mat


def _add_mesh(bpy, name: str, verts, faces, mat):
    """Create a mesh from vertex coordinates and face indices."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(float(c) for c in v) for v in verts], [],
                     [tuple(int(i) for i in f) for f in faces])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def _add_sphere(bpy, center, radius, mat) -> None:
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=radius,
        location=(float(center[0]), float(center[1]), float(center[2])),
        segments=48, ring_count=24,
    )
    obj = bpy.context.object
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)


def _add_cell_edge(bpy, p0, p1, radius, mat) -> None:
    """Place a cylinder between ``p0`` and ``p1``."""
    p0 = np.asarray(p0, dtype=float)
    p1 = np.asarray(p1, dtype=float)
    vec = p1 - p0
    length = float(np.linalg.norm(vec))
    if length < 1e-9:
        return
    mid = 0.5 * (p0 + p1)
    bpy.ops.mesh.primitive_cylinder_add(
        radius=radius, depth=length,
        location=(float(mid[0]), float(mid[1]), float(mid[2])),
        vertices=12,
    )
    obj = bpy.context.object
    _align_local_z(obj, vec)
    obj.data.materials.append(mat)


def _align_local_z(obj, vec) -> None:
    """Align the local positive Z axis of ``obj`` with ``vec``."""
    vec = np.asarray(vec, dtype=float)
    L = float(np.linalg.norm(vec))
    if L < 1e-9:
        return
    z_hat = vec / L
    z_axis = np.array([0.0, 0.0, 1.0])
    cross = np.cross(z_axis, z_hat)
    n = float(np.linalg.norm(cross))
    if n < 1e-9:
        if z_hat[2] < 0:
            obj.rotation_euler = (np.pi, 0.0, 0.0)
        return
    axis = cross / n
    angle = float(np.arccos(max(-1.0, min(1.0, float(np.dot(z_axis, z_hat))))))
    obj.rotation_mode = "AXIS_ANGLE"
    obj.rotation_axis_angle = (angle, *axis)


def _emission_material(bpy, name: str, color, strength: float = 4.0):
    """Create an emissive material for the arrows."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (color[0], color[1], color[2], 1.0)
    em.inputs["Strength"].default_value = float(strength)
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def _add_arrow(bpy, base, tip, shaft_radius, head_radius, mat,
               head_frac: float = 0.34,
               head_range: tuple[float, float] = (0.18, 1.4)) -> None:
    """Draw an arrow with a cylindrical shaft and a conical head."""
    base = np.asarray(base, dtype=float)
    tip = np.asarray(tip, dtype=float)
    vec = tip - base
    L = float(np.linalg.norm(vec))
    if L < 1e-6:
        return
    d = vec / L
    head_len = min(max(head_frac * L, head_range[0]), head_range[1], L * 0.9)
    shaft_len = max(L - head_len, 1e-4)
    neck = base + d * shaft_len
    shaft_mid = 0.5 * (base + neck)
    bpy.ops.mesh.primitive_cylinder_add(
        radius=shaft_radius, depth=shaft_len,
        location=(float(shaft_mid[0]), float(shaft_mid[1]), float(shaft_mid[2])),
        vertices=16,
    )
    sh = bpy.context.object
    _align_local_z(sh, vec)
    bpy.ops.object.shade_smooth()
    sh.data.materials.append(mat)
    head_mid = neck + d * (head_len * 0.5)
    bpy.ops.mesh.primitive_cone_add(
        radius1=head_radius, radius2=0.0, depth=head_len,
        location=(float(head_mid[0]), float(head_mid[1]), float(head_mid[2])),
        vertices=20,
    )
    hd = bpy.context.object
    _align_local_z(hd, vec)
    bpy.ops.object.shade_smooth()
    hd.data.materials.append(mat)


def _resolve_engine(name: str, version) -> str:
    """Resolve the two supported Blender engines."""
    key = str(name).lower()
    if key == "cycles":
        return "CYCLES"
    if key in {"eevee", "blender_eevee", "blender_eevee_next"}:
        return "BLENDER_EEVEE_NEXT" if (4, 2) <= version[:2] < (5, 0) else "BLENDER_EEVEE"
    raise ValueError("Choose Blender Cycles or EEVEE")


def _rim_glow(mat, glow_color, strength=45.0):
    """Use the Fresnel factor to increase emission towards the rim of the sphere."""
    b = mat.node_tree.nodes.get("Principled BSDF")
    for nm in ("Emission Color", "Emission"):
        if nm in b.inputs:
            b.inputs[nm].default_value = (*glow_color, 1.0)
            break
    if "Emission Strength" in b.inputs:
        nt = mat.node_tree
        fr = nt.nodes.new("ShaderNodeFresnel")
        fr.inputs["IOR"].default_value = 1.5
        mlt = nt.nodes.new("ShaderNodeMath")
        mlt.operation = "MULTIPLY"
        mlt.inputs[1].default_value = float(strength)
        nt.links.new(fr.outputs["Fac"], mlt.inputs[0])
        nt.links.new(mlt.outputs["Value"], b.inputs["Emission Strength"])
    return mat


def _pie_material(bpy, name, colors, fracs, rough=0.22, spec=0.65):
    """Map cumulative site fractions to angular sectors with a constant colour ramp."""

    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = rough
    for nm in ("Specular IOR Level", "Specular"):
        if nm in bsdf.inputs:
            bsdf.inputs[nm].default_value = spec
            break
    tc = nt.nodes.new("ShaderNodeTexCoord")
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "RADIAL"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "CONSTANT"
    while len(cr.elements) > 1:
        cr.elements.remove(cr.elements[-1])
    # Coincident colour stops can change order, so skip zero-width wedges.
    nz = [(colors[k], float(fracs[k])) for k in range(len(fracs))
          if float(fracs[k]) > 1e-6]
    if not nz:
        nz = [(colors[0], 1.0)]
    cr.elements[0].position = 0.0
    cr.elements[0].color = (nz[0][0][0], nz[0][0][1], nz[0][0][2], 1)
    acc, prev = nz[0][1], 0.0
    for col, fr in nz[1:]:
        pos = min(max(acc, prev + 5e-4), 0.999)
        e = cr.elements.new(pos)
        e.color = (col[0], col[1], col[2], 1)
        prev = pos
        acc += fr
    nt.links.new(tc.outputs["Object"], grad.inputs["Vector"])
    roll = nt.nodes.new("ShaderNodeMath")
    roll.operation = "SUBTRACT"
    roll.inputs[0].default_value = _PIE_START_TURN
    wrap = nt.nodes.new("ShaderNodeMath")
    wrap.operation = "WRAP"
    wrap.inputs[1].default_value = 1.0
    wrap.inputs[2].default_value = 0.0
    nt.links.new(grad.outputs["Fac"], roll.inputs[1])
    nt.links.new(roll.outputs["Value"], wrap.inputs[0])
    nt.links.new(wrap.outputs["Value"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def _glow_material(bpy, name, base_rgb, glow_color, style="glow",
                   strength=45.0, glossy=False):
    """Highlight a solid atom with rim emission or a uniform colour."""
    mat = (_glossy_material(bpy, name, base_rgb) if glossy
           else _new_diffuse_material(bpy, name, base_rgb))
    if style == "color":
        b = mat.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (*glow_color, 1.0)
        for nm in ("Emission Color", "Emission"):
            if nm in b.inputs:
                b.inputs[nm].default_value = (*glow_color, 1.0)
                break
        if "Emission Strength" in b.inputs:
            b.inputs["Emission Strength"].default_value = 1.2
        return mat
    return _rim_glow(mat, glow_color, strength)


def _glow_sprite(bpy, bmesh, name, loc, radius, color, cam_rot,
                 strength=2.6, falloff=1.6, hole=0.5):
    """Create a camera-facing halo with a transparent centre and radial falloff."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in
          ((-1.0, -1.0, 0), (1.0, -1.0, 0), (1.0, 1.0, 0), (-1.0, 1.0, 0))]
    bm.faces.new(vs)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = cam_rot
    ob.scale = (float(radius), float(radius), 1.0)
    m = bpy.data.materials.new(name + "m")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emis = nt.nodes.new("ShaderNodeEmission")
    emis.inputs["Strength"].default_value = strength
    emis.inputs["Color"].default_value = (color[0], color[1], color[2], 1)
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    length = nt.nodes.new("ShaderNodeVectorMath")
    length.operation = "LENGTH"
    nt.links.new(tc.outputs["Object"], length.inputs[0])
    one_minus = nt.nodes.new("ShaderNodeMath")
    one_minus.operation = "SUBTRACT"
    one_minus.inputs[0].default_value = 1.0
    ramp = nt.nodes.new("ShaderNodeMath")
    ramp.operation = "DIVIDE"
    ramp.inputs[1].default_value = max(1e-3, 1.0 - hole)
    ramp.use_clamp = True
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = falloff
    gate = nt.nodes.new("ShaderNodeMath")
    gate.operation = "GREATER_THAN"
    gate.inputs[1].default_value = hole
    alpha = nt.nodes.new("ShaderNodeMath")
    alpha.operation = "MULTIPLY"
    for source, target, socket in (
        (length, one_minus, 1), (one_minus, ramp, 0), (ramp, pw, 0),
        (length, gate, 0), (pw, alpha, 0), (gate, alpha, 1),
    ):
        nt.links.new(source.outputs["Value"], target.inputs[socket])
    nt.links.new(alpha.outputs["Value"], mix.inputs[0])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emis.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    for attr, val in (("surface_render_method", "BLENDED"),
                      ("blend_method", "BLEND"),
                      ("show_transparent_back", False),
                      ("use_backface_culling", False)):
        try:
            setattr(m, attr, val)
        except Exception:
            pass
    ob.data.materials.append(m)
    return ob


def _begin_scene(engine):
    """Validate the background process before clearing any scene."""
    try:
        import bpy
        import bmesh
    except ImportError as exc:
        raise RuntimeError("Blemen requires the Blender Python module (bpy).") from exc
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError("Use a fresh background Python process without an open Blender project")
    engine = _resolve_engine(engine, bpy.app.version)
    _reset_scene(bpy)
    return bpy, bmesh, engine


def _configure_png(scene, engine, canvas_width, canvas_height, transparent_bg, samples):
    scene.render.engine = engine
    if engine == "CYCLES":
        scene.cycles.samples = samples
        scene.cycles.use_denoising = True
    scene.render.resolution_percentage = 100
    scene.render.use_stamp = False
    scene.render.resolution_x = canvas_width
    scene.render.resolution_y = canvas_height
    scene.render.film_transparent = bool(transparent_bg)
    scene.render.image_settings.file_format = "PNG"
    if transparent_bg:
        scene.render.image_settings.color_mode = "RGBA"
    try:
        scene.view_settings.view_transform = "Standard"
    except (TypeError, AttributeError):
        pass


def _write_png(bpy, scene, output: Path, *, size=None) -> None:
    """Copy Blender's PNG chunks without text, EXIF or timestamp metadata."""
    import tempfile
    from struct import unpack
    from PIL import Image

    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as directory:
        raw = Path(directory) / "frame.png"
        final = Path(directory) / "figure.png"
        scene.render.filepath = str(raw)
        if "FINISHED" not in bpy.ops.render.render(write_still=True):
            raise RuntimeError("Blender did not complete the render")
        with Image.open(raw, formats=["PNG"]) as image:
            image.verify()
        if size is not None:
            with Image.open(raw) as source:
                resized = source.convert("RGBA").resize(size, Image.Resampling.LANCZOS)
                resized.info.clear()
                resized.save(final)
            final.replace(output)
            return
        with raw.open("rb") as src, final.open("wb") as dst:
            dst.write(src.read(8))
            while True:
                header = src.read(8)
                if len(header) != 8:
                    raise ValueError("Missing PNG chunk")
                length, kind = unpack(">I4s", header)
                block = src.read(length + 4)
                if len(block) != length + 4:
                    raise ValueError("Incomplete PNG chunk")
                if kind not in {b"eXIf", b"tEXt", b"iTXt", b"zTXt", b"tIME"}:
                    dst.write(header)
                    dst.write(block)
                if kind == b"IEND":
                    break
        final.replace(output)


def render_blender(atoms: Atoms, out: Path, rotation: str,
                   canvas_width: int = 1000,
                   palette: str = DEFAULT_PALETTE,
                   color_override: dict | None = None,
                   radius_override: dict | None = None,
                   n_ghost: int = 0,
                   engine: str = "CYCLES",
                   samples: int = 128,
                   cell_line_radius: float = 0.04,
                   frame_edges: list | None = None,
                   bg_color: tuple[float, float, float] = (1.0, 1.0, 1.0),
                   transparent_bg: bool = False,
                   highlight_indices: list[int] | None = None,
                   highlight_color: tuple[float, float, float] = (1.0, 0.5, 0.0),
                   highlight_style: str = "glow",
                   glow_strength: float = 45.0,
                   material: str = "matte",
                   occupancy_spec: str | None = None,
                   grid=None,
                   bonds: list | None = None,
                   bond_radius: float = 0.14,
                   forces=None,
                   force_scale: float = 1.0,
                   force_color: tuple[float, float, float] = (0.30, 0.95, 1.0),
                   force_shaft_radius: float = 0.06,
                   force_head_radius: float = 0.16,
                   force_forward: float = 0.9,
                   force_emission: float = 4.0,
                   polyhedra_spec: str | None = None,
                   polyhedra_opacity: float = 0.55,
                   polyhedra_edge_radius: float = 0.03,
                   polyhedra_colors: dict | None = None,
                   bbox=None, *, occupancies=None, light_scale=1.0) -> dict:
    """Render ``atoms`` to a PNG file and return the camera and atom data for labels.

    Choose ``cycles`` or ``eevee`` with ``engine``. Run each render in a fresh
    background Python process.

    Use ``polyhedra_spec`` to select the central element, neighbouring element
    and coordination number. For example, ``Mg-F:6`` draws a convex hull around
    the six nearest fluorine sites for each magnesium atom. The camera
    includes vertices in adjacent cells.

    Set ``polyhedra_colors`` to override the face colour for each central
    element. Use ``polyhedra_opacity`` to adjust transparency and set
    ``polyhedra_edge_radius`` to zero to omit the edges."""
    if samples <= 0 or canvas_width <= 0:
        raise ValueError("Samples and canvas width must be positive")
    if occupancies is not None and occupancy_spec:
        raise ValueError("Provide either resolved occupancies or an occupancy specification")
    bpy, bmesh, engine = _begin_scene(engine)

    n = len(atoms)
    colors, radii = atom_style(atoms, palette, color_override, radius_override, n_ghost)
    R = _rotation_matrix(rotation)
    pos_rot = atoms.positions @ R
    cell_rot = np.asarray(atoms.get_cell()) @ R

    # Compute the vertices before fitting the camera to the scene.
    polys = []
    if polyhedra_spec:
        from .polyhedra import coordination_hulls, _convex_hull_triangles
        polys = [(ci, symbol, points, _convex_hull_triangles(points))
                 for ci, symbol, points in coordination_hulls(atoms, polyhedra_spec, n_ghost)]

    _extent_pts = [pos_rot]
    if frame_edges is None:
        _extent_pts.append(cell_corners(cell_rot))
    forces_arr = resolve_forces(atoms, forces)
    if forces_arr is not None:
        f_rot = forces_arr @ R
        lengths = np.linalg.norm(f_rot, axis=1)
        moving = lengths >= 1e-9
        bases = pos_rot[moving] + f_rot[moving] * (
            radii[moving] * force_forward / lengths[moving])[:, None]
        tips = bases + f_rot[moving] * force_scale
        _extent_pts.append(tips)
    if polys:
        _extent_pts.append(np.vstack([p[2] for p in polys]) @ R)
    extents = np.vstack(_extent_pts)
    bounds, cx, cy, side, zhi, canvas_height = camera_frame(extents, radii, canvas_width, bbox)
    xlo, ylo, xhi, yhi = bounds

    bg_lum = 0.299 * bg_color[0] + 0.587 * bg_color[1] + 0.114 * bg_color[2]
    edge_v = 0.05 if bg_lum > 0.5 else 0.55
    cell_mat = _new_diffuse_material(bpy, "cell_edge", (edge_v, edge_v, edge_v))
    elem_mats: dict[tuple[int, tuple], object] = {}
    hi_set = set(highlight_indices or ())
    glossy = material != "matte"
    base_mat = _glossy_material if glossy else _new_diffuse_material
    occ_per_atom = (resolve_occupancy_per_atom(atoms, occupancy_spec)
                    if occupancies is None else occupancies)
    glow_targets = []
    for i in range(n):
        is_hi = i in hi_set
        comps = occ_per_atom.get(i)
        if comps:
            ccols = [symbol_color(sym, palette, color_override) for sym, _ in comps]
            pie_kw = {} if glossy else {"rough": 0.7, "spec": 0.0}
            mat = _pie_material(bpy, f"pie{i}", ccols,
                                [f for _, f in comps], **pie_kw)
            if is_hi:
                _rim_glow(mat, highlight_color, glow_strength)
        elif is_hi:
            mat = _glow_material(bpy, f"hi_{i}", tuple(colors[i]),
                                 highlight_color, highlight_style, glow_strength,
                                 glossy=glossy)
        else:
            key = (int(atoms.numbers[i]), tuple(np.round(colors[i], 4)))
            mat = elem_mats.get(key)
            if mat is None:
                mat = base_mat(bpy, f"el_{key[0]}", tuple(colors[i]))
                elem_mats[key] = mat
        if is_hi:
            glow_targets.append((pos_rot[i], float(radii[i])))
        _add_sphere(bpy, pos_rot[i], float(radii[i]), mat)

    # Each half of the bond uses the colour of its nearest atom.
    if bonds:
        bond_mats: dict[tuple, object] = {}
        for i, j in bonds:
            mid = 0.5 * (pos_rot[i] + pos_rot[j])
            for a in (i, j):
                key = tuple(np.round(colors[a], 4))
                bmat = bond_mats.get(key)
                if bmat is None:
                    bmat = base_mat(bpy, f"bond_{a}", tuple(colors[a]))
                    bond_mats[key] = bmat
                _add_cell_edge(bpy, pos_rot[a], mid, bond_radius, bmat)

    if polys:
        face_mats: dict[tuple, object] = {}
        edge_mats: dict[tuple, object] = {}
        for ci, centre, pts, tris in polys:
            col = (tuple(polyhedra_colors[centre]) if polyhedra_colors and centre in polyhedra_colors
                   else tuple(colors[ci]))
            key = tuple(np.round(col, 4))
            fmat = face_mats.get(key)
            if fmat is None:
                fmat = face_mats[key] = _polyhedron_material(bpy, f"poly_{centre}", col,
                                                             polyhedra_opacity)
            verts = pts @ R
            _add_mesh(bpy, f"poly_{centre}_{ci}", verts, tris, fmat)
            if polyhedra_edge_radius > 0:
                emat = edge_mats.get(key)
                if emat is None:
                    emat = edge_mats[key] = _new_diffuse_material(
                        bpy, f"polyedge_{centre}", tuple(0.55 * np.asarray(col)))
                for a, b in hull_edges(pts, tris):
                    _add_cell_edge(bpy, verts[a], verts[b], polyhedra_edge_radius, emat)

    if frame_edges is not None:
        for i, j in frame_edges:
            _add_cell_edge(bpy, pos_rot[i], pos_rot[j], cell_line_radius, cell_mat)
    else:
        edge_list = _cell_edges(cell_rot, grid if grid is not None else (1, 1, 1))
        for p0, p1 in edge_list:
            _add_cell_edge(bpy, p0, p1, cell_line_radius, cell_mat)

    # Keep the arrows in the same coordinate system as the atoms for depth testing.
    if forces_arr is not None:
        arrow_mat = _emission_material(bpy, "force_arrow", force_color,
                                       strength=force_emission)
        for base, tip in zip(bases, tips):
            _add_arrow(bpy, base, tip, force_shaft_radius, force_head_radius,
                       arrow_mat)

    bpy.ops.object.camera_add(
        location=(cx, cy, zhi + side * 3.0),
        rotation=(0.0, 0.0, 0.0),
    )
    camera = bpy.context.object
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = side * 1.0
    camera.data.clip_end = side * 20.0

    # Scale the lights with the scene to keep the exposure consistent.
    light_area = max(side, 1.0)
    light_energy = side * side * 25.0 * light_scale

    def _add_area_light(loc, energy_mult: float, size_mult: float = 1.0):
        bpy.ops.object.light_add(type="AREA", location=loc)
        L = bpy.context.object
        L.data.size = light_area * size_mult
        L.data.energy = light_energy * energy_mult
        L.data.color = (1.0, 1.0, 1.0)
        return L

    _add_area_light((cx + side * 1.5, cy + side * 0.7,
                      zhi + side * 2.0), 1.0, 1.5)
    _add_area_light((cx - side * 1.5, cy - side * 0.7,
                      zhi + side * 2.0), 0.5, 1.5)
    _add_area_light((cx, cy + side * 1.5,
                      zhi + side * 1.0), 0.3, 1.0)

    world = bpy.context.scene.world or bpy.data.worlds.new(name="World")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (*bg_color, 1.0)
    bg.inputs["Strength"].default_value = 1.0
    out_node = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs["Background"], out_node.inputs["Surface"])

    scene = bpy.context.scene
    scene.camera = camera
    _configure_png(scene, engine, canvas_width, canvas_height, transparent_bg, samples)
    if engine != "CYCLES" and glossy:
        try:
            scene.eevee.use_raytracing = True
        except (AttributeError, TypeError):
            pass

    # Positive Z offsets move the glow towards the orthographic camera.
    if highlight_style != "color":
        for gi, (pos, rr) in enumerate(glow_targets):
            sloc = (float(pos[0]), float(pos[1]), float(pos[2]) + rr * 0.3)
            _glow_sprite(bpy, bmesh, f"glow{gi}", sloc, rr * 2.0,
                         highlight_color, (0.0, 0.0, 0.0))

    _write_png(bpy, scene, Path(out))

    # Labels use the same projection and image dimensions as the render.
    return {
        "frame": (float(xlo), float(ylo), float(xhi), float(yhi)),
        "canvas": (int(canvas_width), int(canvas_height)),
        "pos_rot": pos_rot,
        "numbers": np.asarray(atoms.numbers),
        "n_ghost": n_ghost,
    }
