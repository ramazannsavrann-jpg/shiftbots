import bpy, bmesh, math
from mathutils import Vector

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def mat(name, col, metal=0.0, rough=0.4, coat=0.0, emit=None, estr=8):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.03
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = estr
    return m

SCHEMES = {
    "blue":   ((0.01, 0.045, 0.19), 0.45, 0.32, (0.8, 0.11, 0.0)),
    "red":    ((0.25, 0.006, 0.008), 0.35, 0.3, (0.8, 0.55, 0.12)),
    "olive":  ((0.05, 0.065, 0.025), 0.05, 0.6, (0.45, 0.32, 0.16)),
    "white":  ((0.78, 0.8, 0.83), 0.05, 0.3, (0.0, 0.45, 0.5)),
    "black":  ((0.012, 0.012, 0.014), 0.5, 0.35, (0.35, 0.8, 0.02)),
}
def palette():
    import os
    pc, pm, pr, ac = SCHEMES[os.environ.get("SCHEME", "blue")]
    return dict(
        PAINT=mat("paint", pc, pm, pr, coat=1.0 if pr < 0.5 else 0.2),
        PAINT2=mat("paint_white", (0.75, 0.77, 0.8), 0.1, 0.35, coat=1.0),
        ORANGE=mat("orange", ac, 0.6 if os.environ.get("SCHEME")=="red" else 0.15, 0.3, coat=0.8),
        GUN=mat("gunmetal", (0.045, 0.048, 0.055), 0.95, 0.32),
        DARK=mat("dark", (0.012, 0.012, 0.014), 0.3, 0.5),
        CHROME=mat("chrome", (0.85, 0.86, 0.88), 1.0, 0.08),
        RUBBER=mat("rubber", (0.018, 0.018, 0.018), 0.0, 0.75),
        GLASS=mat("glass", (0.01, 0.025, 0.04), 0.9, 0.04),
        EYE=mat("eye", (0.3, 0.9, 1.0), 0, 0.2, emit=(0.25, 0.85, 1.0), estr=12),
        LAMP=mat("lamp", (1, 0.97, 0.9), 0, 0.1, emit=(1, 0.93, 0.8), estr=10),
        TAIL=mat("tail", (0.9, 0.05, 0.02), 0, 0.2, emit=(1, 0.05, 0.02), estr=6),
    )

def _finish(o, m, bevel, seg=3):
    o.data.materials.append(m)
    if bevel:
        bv = o.modifiers.new("bevel", "BEVEL"); bv.width = bevel; bv.segments = seg
        bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(35); bv.harden_normals = True
    wn = o.modifiers.new("wn", "WEIGHTED_NORMAL"); wn.keep_sharp = True
    for p in o.data.polygons: p.use_smooth = True
    return o

def box(size, loc, m, bevel=0.006, taper=(1, 1), shear=0.0, rot=(0, 0, 0), name="part", seg=3):
    """taper scales top face (x,y); shear moves top face in +y (forward lean = negative)."""
    from mathutils import Euler
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    o = bpy.context.object; o.name = name
    for v in o.data.vertices:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
        if v.co.z > 0:
            v.co.x *= taper[0]; v.co.y *= taper[1]; v.co.y += shear
    o.data.transform(Euler([math.radians(a) for a in rot]).to_matrix().to_4x4())
    o.location = loc
    return _finish(o, m, bevel, seg)

def prism(profile_yz, width, loc, m, bevel=0.006, axis_x=True, top_scale=1.0, name="prism"):
    """Extrude a polygon given in (y,z) along X by width (centered)."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    h = width / 2
    a = [bm.verts.new((-h, y, z)) for y, z in profile_yz]
    b = [bm.verts.new((h, y, z)) for y, z in profile_yz]
    n = len(profile_yz)
    bm.faces.new(a[::-1]); bm.faces.new(b)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.normal_update(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = loc
    return _finish(o, m, bevel)

def cyl(r, depth, loc, m, rot=(0, 0, 0), verts=48, bevel=0.003, name="cyl", r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc,
                                            rotation=[math.radians(a) for a in rot])
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=depth, location=loc,
                                        rotation=[math.radians(a) for a in rot])
    o = bpy.context.object; o.name = name
    return _finish(o, m, bevel, 2)

def sphere(r, loc, m, name="ball"):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=loc)
    o = bpy.context.object; o.name = name
    o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return o

def cut(target, cutter_size, loc, rot=(0, 0, 0)):
    """Boolean panel line / recess."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    c = bpy.context.object; c.scale = cutter_size
    c.rotation_euler = [math.radians(a) for a in rot]
    c.display_type = "WIRE"; c.hide_render = True
    mod = target.modifiers.new("cut", "BOOLEAN"); mod.object = c; mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    # keep bevel/weighted normal after boolean
    names = [md.name for md in target.modifiers]
    bpy.context.view_layer.objects.active = target
    for nm in ("bevel", "wn"):
        if nm in names:
            bpy.ops.object.modifier_move_to_index(modifier=nm, index=len(target.modifiers) - 1)
    return c

def bolt(loc, normal_rot, m, r=0.006):
    return cyl(r, 0.004, loc, m, rot=normal_rot, verts=6, bevel=0.001, name="bolt")

def mirror_x(objs):
    out = []
    for o in objs:
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.duplicate(linked=False)
        d = bpy.context.object
        d.location.x = -o.location.x
        d.rotation_euler.y = -o.rotation_euler.y
        d.rotation_euler.z = -o.rotation_euler.z
        d.scale.x = -o.scale.x if False else o.scale.x
        # true mirror of geometry
        for v in d.data.vertices: v.co.x = -v.co.x
        d.data.flip_normals()
        for md in d.modifiers:
            if md.type == "BOOLEAN" and md.object:
                c = md.object.copy(); bpy.context.collection.objects.link(c)
                c.location.x = -c.location.x
                c.rotation_euler.y = -c.rotation_euler.y; c.rotation_euler.z = -c.rotation_euler.z
                md.object = c
        out.append(d)
    return out

def wheel(loc, r, w, P, axis="x", spokes=5, side=1):
    """Detailed wheel: tire w/ sidewall, multi-spoke rim, brake disc, caliper."""
    rot = (0, 90, 0) if axis == "x" else (90, 0, 0)
    ax = Vector((1, 0, 0)) if axis == "x" else Vector((0, 1, 0))
    L = Vector(loc)
    parts = []
    t = cyl(r, w, L, P["RUBBER"], rot, 64, 0.012, "tire"); parts.append(t)
    out = L + ax * side * (w / 2 - 0.004)
    rim = cyl(r * 0.68, 0.012, out, P["CHROME"], rot, 64, 0.002, "rim"); parts.append(rim)
    barrel = cyl(r * 0.6, w * 0.8, L, P["GUN"], rot, 48, 0.002, "barrel"); parts.append(barrel)
    disc = cyl(r * 0.5, 0.006, out - ax * side * 0.012, P["CHROME"], rot, 48, 0.001, "disc"); parts.append(disc)
    # spokes (cut windows in rim face)
    for i in range(spokes):
        a = 2 * math.pi * i / spokes + math.pi / spokes
        rr = r * 0.42
        if axis == "x":
            p = out + Vector((0, math.cos(a) * rr, math.sin(a) * rr))
            c = cut(rim, (0.05, r * 0.32, r * 0.16), p, rot=(math.degrees(a) + 90, 0, 0))
        else:
            p = out + Vector((math.cos(a) * rr, 0, math.sin(a) * rr))
            c = cut(rim, (r * 0.32, 0.05, r * 0.16), p, rot=(0, -math.degrees(a) + 90, 0))
    hub = cyl(r * 0.14, 0.02, out + ax * side * 0.004, P["ORANGE"], rot, 32, 0.002, "hub"); parts.append(hub)
    # caliper
    if axis == "x":
        cp = box((0.022, r * 0.28, r * 0.5), out - ax * side * 0.016 + Vector((0, -r * 0.36, r * 0.1)), P["ORANGE"], 0.004)
    else:
        cp = box((r * 0.5, 0.022, r * 0.28), out - ax * side * 0.016 + Vector((-r * 0.36, 0, r * 0.1)), P["ORANGE"], 0.004)
    parts.append(cp)
    return parts

def studio(target, cam_loc, lens=70, res=1100, samples=128, dof=None, floor_col=(0.16, 0.17, 0.19)):
    sc = bpy.context.scene
    # infinity curve backdrop
    prof = [(-6, 0), (3.0, 0)]
    for i in range(1, 13):
        a = math.radians(90 * i / 12)
        prof.append((3.0 + math.sin(a) * 1.2, 1.2 - math.cos(a) * 1.2))
    prof.append((4.2, 6))
    me = bpy.data.meshes.new("cyc"); bm = bmesh.new()
    rows = []
    for x in (-8, 8):
        rows.append([bm.verts.new((x, y, z)) for y, z in prof])
    for i in range(len(prof) - 1):
        bm.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]))
    bm.to_mesh(me); bm.free()
    cyc = bpy.data.objects.new("cyc", me); bpy.context.collection.objects.link(cyc)
    cyc.data.materials.append(mat("floor", floor_col, 0, 0.42))
    for p in cyc.data.polygons: p.use_smooth = True
    tgt = Vector(target)
    def area(loc, energy, size, col=(1, 1, 1), sx=None):
        bpy.ops.object.light_add(type="AREA", location=loc)
        l = bpy.context.object; l.data.energy = energy; l.data.color = col
        l.data.shape = "RECTANGLE"; l.data.size = size; l.data.size_y = sx or size
        l.rotation_euler = (tgt - l.location).to_track_quat("-Z", "Y").to_euler()
    area((2.2, -2.0, 2.6), 380, 1.6, (1, 0.97, 0.93))          # key
    area((-2.6, -1.4, 1.4), 90, 2.4, (0.8, 0.88, 1.0))         # fill
    area((-1.2, 2.4, 2.2), 520, 0.6, (1, 0.82, 0.62), 2.0)     # warm rim
    area((1.6, 2.0, 1.0), 260, 0.5, (0.6, 0.8, 1.0), 1.8)      # cool rim
    area((0, -0.4, 3.2), 120, 3.0)                             # top soft
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.055, 0.065, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    bpy.ops.object.camera_add(location=cam_loc)
    cam = bpy.context.object; cam.data.lens = lens
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    if dof:
        cam.data.dof.use_dof = True; cam.data.dof.focus_distance = (tgt - cam.location).length
        cam.data.dof.aperture_fstop = dof
    sc.camera = cam
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.resolution_x = sc.render.resolution_y = res
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
    return cam
