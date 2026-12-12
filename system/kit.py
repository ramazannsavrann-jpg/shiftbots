"""ShiftBots design kit: materials, hard-surface primitives, posable parts, studio.
Each Part is built in its own local frame (origin = pivot) and has a vehicle pose
and a robot pose; pose(t) interpolates between them (t=0 vehicle, t=1 robot)."""
import bpy, bmesh, math
from mathutils import Vector, Euler, Matrix, Quaternion

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------------------------------------------------------------- materials
def _noise_rough(m, base, amt=0.12, scale=60):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = 6
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = max(0.0, base - amt); mr.inputs["To Max"].default_value = base + amt
    nt.links.new(n.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])

def mat(name, col, metal=0.0, rough=0.4, coat=0.0, emit=None, estr=8, vary=0.08, transmission=0.0):
    m = bpy.data.materials.new(name)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if coat:
        b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.02
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = estr
    if transmission:
        b.inputs["Transmission Weight"].default_value = transmission
    if vary: _noise_rough(m, rough, vary)
    return m

def palette(scheme="red"):
    S = {
        "red":   ((0.30, 0.008, 0.012), (1.0, 0.766, 0.336)),   # crimson + gold
        "blue":  ((0.012, 0.05, 0.22), (0.95, 0.35, 0.05)),
        "olive": ((0.06, 0.075, 0.03), (0.75, 0.6, 0.4)),
        "white": ((0.80, 0.81, 0.83), (0.02, 0.5, 0.55)),
        "black": ((0.015, 0.015, 0.017), (0.4, 0.9, 0.05)),
    }
    paint, accent = S[scheme]
    acc_metal = 1.0 if scheme in ("red",) else 0.0
    return dict(
        PAINT=mat("paint", paint, 0.0, 0.32, coat=1.0, vary=0.05),
        ACCENT=mat("accent", accent, acc_metal, 0.28 if acc_metal else 0.35, coat=0.0 if acc_metal else 0.6),
        FRAME=mat("frame", (0.07, 0.075, 0.085), 0.55, 0.38, vary=0.1),        # dark gunmetal (pass 9c: was flat black)
        STEEL=mat("steel", (0.55, 0.56, 0.6), 1.0, 0.3, vary=0.08),        # gunmetal
        CHROME=mat("chrome", (0.95, 0.95, 0.96), 1.0, 0.06, vary=0.02),
        RUBBER=mat("rubber", (0.022, 0.022, 0.022), 0.0, 0.82, vary=0.06),
        GLASS=mat("glass", (0.02, 0.035, 0.05), 0.0, 0.03, vary=0.0, coat=0.0),
        LED=mat("led", (1, 1, 1), 0, 0.1, emit=(1.0, 0.96, 0.9), estr=14, vary=0),
        AMBER=mat("amber", (1, 0.4, 0.02), 0, 0.2, emit=(1, 0.35, 0.02), estr=6, vary=0),
        TAIL=mat("tail", (0.8, 0.02, 0.02), 0, 0.15, emit=(1, 0.03, 0.02), estr=7, vary=0),
        EYE=mat("eye", (0.3, 0.95, 1.0), 0, 0.2, emit=(0.25, 0.85, 1.0), estr=16, vary=0),
        LENS=mat("lens", (0.9, 0.9, 0.95), 0.0, 0.02, vary=0, transmission=0.9),
    )

# ---------------------------------------------------------------- geometry
def _finish(o, m, bevel, seg=3, parent=None):
    o.data.materials.append(m)
    if bevel:
        bv = o.modifiers.new("bevel", "BEVEL"); bv.width = bevel; bv.segments = seg
        bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(30); bv.harden_normals = True
        bv.use_clamp_overlap = True; bv.miter_outer = "MITER_ARC"
    wn = o.modifiers.new("wn", "WEIGHTED_NORMAL"); wn.keep_sharp = True; wn.weight = 50
    for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o

def box(size, loc, m, bevel=0.006, taper=(1, 1), shear=(0, 0), rot=(0, 0, 0), parent=None, seg=3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    o = bpy.context.object
    for v in o.data.vertices:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
        if v.co.z > 0:
            v.co.x *= taper[0]; v.co.y *= taper[1]; v.co.x += shear[0]; v.co.y += shear[1]
    o.data.transform(Euler([math.radians(a) for a in rot]).to_matrix().to_4x4())
    o.location = loc
    return _finish(o, m, bevel, seg, parent)

def prism(profile_yz, width, loc, m, bevel=0.006, parent=None, rot=(0, 0, 0), top_inset=0.0):
    """Extrude a (y,z) side profile along X (centered). top_inset narrows the upper half (tumblehome)."""
    me = bpy.data.meshes.new("prism"); bm = bmesh.new(); h = width / 2
    zmin = min(z for _, z in profile_yz); zmax = max(z for _, z in profile_yz)
    def hx(z):
        f = (z - zmin) / max(zmax - zmin, 1e-6)
        return h - top_inset * max(0.0, f - 0.5) * 2
    a = [bm.verts.new((-hx(z), y, z)) for y, z in profile_yz]
    b = [bm.verts.new((hx(z), y, z)) for y, z in profile_yz]
    n = len(profile_yz)
    bm.faces.new(a[::-1]); bm.faces.new(b)
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.transform(Euler([math.radians(x) for x in rot]).to_matrix().to_4x4())
    o = bpy.data.objects.new("prism", me); bpy.context.collection.objects.link(o); o.location = loc
    return _finish(o, m, bevel, 3, parent)

def cyl(r, depth, loc, m, axis="z", verts=48, bevel=0.002, parent=None, r2=None):
    rot = {"x": (0, math.pi / 2, 0), "y": (math.pi / 2, 0, 0), "z": (0, 0, 0)}[axis]
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=(0, 0, 0))
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=depth, location=(0, 0, 0))
    o = bpy.context.object
    o.data.transform(Euler(rot).to_matrix().to_4x4()); o.location = loc
    return _finish(o, m, bevel, 2, parent)

def sphere(r, loc, m, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=loc)
    o = bpy.context.object; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o

def cut(target, size, loc, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    c = bpy.context.object
    for v in c.data.vertices:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    c.data.transform(Euler([math.radians(a) for a in rot]).to_matrix().to_4x4())
    c.location = loc; c.parent = target.parent
    c.hide_render = True; c.hide_viewport = True; c.display_type = "WIRE"
    md = target.modifiers.new("cut", "BOOLEAN"); md.object = c; md.operation = "DIFFERENCE"; md.solver = "EXACT"
    _move_last(target, ("bevel", "wn"))
    return c

def cut_cyl(target, r, depth, loc, axis="x"):
    rot = {"x": (0, math.pi / 2, 0), "y": (math.pi / 2, 0, 0), "z": (0, 0, 0)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r, depth=depth, location=(0, 0, 0))
    c = bpy.context.object; c.data.transform(Euler(rot).to_matrix().to_4x4()); c.location = loc
    c.parent = target.parent; c.hide_render = True; c.hide_viewport = True
    md = target.modifiers.new("cutc", "BOOLEAN"); md.object = c; md.operation = "DIFFERENCE"; md.solver = "EXACT"
    _move_last(target, ("bevel", "wn"))
    return c

def _move_last(o, names):
    for nm in names:
        if nm in o.modifiers:
            with bpy.context.temp_override(object=o):
                bpy.ops.object.modifier_move_to_index(modifier=nm, index=len(o.modifiers) - 1)

def wheel(P, loc, r, w, side, parent, spokes=6, rim_mat=None):
    """Off-road wheel along X axis: tread-block tire, sidewall, multi-spoke rim, disc, caliper. side=+1/-1 outer face."""
    L = Vector(loc); out = L + Vector((side * (w / 2), 0, 0))
    t = cyl(r * 0.93, w, L, P["RUBBER"], "x", 64, 0.01, parent)
    cut_cyl(t, r * 0.63, w + 0.02, L)
    n = 30
    for row in (-1, 1):
        for i in range(n):
            a = 2 * math.pi * (i + (0.5 if row > 0 else 0)) / n
            c = Vector((row * w * 0.24, math.cos(a) * r * 0.965, math.sin(a) * r * 0.965))
            box((w * 0.44, r * 0.13, r * 0.075), L + c, P["RUBBER"], 0.003,
                rot=(math.degrees(a) - 90 + (8 * row), 0, 0), parent=parent, seg=2)
    rm = rim_mat or P["ACCENT"]
    rim = cyl(r * 0.62, 0.014, out - Vector((side * 0.009, 0, 0)), rm, "x", 64, 0.002, parent)
    lip = cyl(r * 0.64, 0.006, out - Vector((side * 0.003, 0, 0)), P["CHROME"], "x", 64, 0.001, parent)
    cut_cyl(lip, r * 0.6, 0.02, out - Vector((side * 0.003, 0, 0)))
    for i in range(spokes):
        a = 2 * math.pi * i / spokes + math.pi / spokes
        p = out - Vector((side * 0.009, -math.cos(a) * r * 0.36, -math.sin(a) * r * 0.36))
        cut(rim, (0.04, r * 0.3, r * 0.17), p, rot=(math.degrees(a) + 90, 0, 0))
    cyl(r * 0.55, w * 0.7, L, P["FRAME"], "x", 48, 0.002, parent)                       # barrel
    cyl(r * 0.44, 0.006, out - Vector((side * 0.022, 0, 0)), P["STEEL"], "x", 48, 0.001, parent)  # disc
    box((0.02, r * 0.22, r * 0.36), out - Vector((side * 0.03, r * 0.3, -r * 0.12)), P["ACCENT"], 0.004, parent=parent)
    cyl(r * 0.13, 0.016, out + Vector((side * 0.002, 0, 0)), P["CHROME"], "x", 6, 0.002, parent)
    for i in range(6):
        a = 2 * math.pi * i / 6
        cyl(0.005, 0.01, out + Vector((side * 0.004, math.cos(a) * r * 0.2, math.sin(a) * r * 0.2)), P["STEEL"], "x", 6, 0.0, parent)

# ---------------------------------------------------------------- posable parts
class Part:
    registry = []
    def __init__(self, name, vehicle, robot, delay=0.0, span=1.0, lift=0.0):
        """vehicle/robot = (loc, rot_deg). delay/span shape the transformation timing; lift arcs the path."""
        self.root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(self.root)
        self.v, self.r, self.delay, self.span, self.lift = vehicle, robot, delay, span, lift
        Part.registry.append(self)
    def pose(self, t):
        u = min(1.0, max(0.0, (t - self.delay) / max(self.span, 1e-6)))
        u = u * u * (3 - 2 * u)
        l0, l1 = Vector(self.v[0]), Vector(self.r[0])
        q0 = Euler([math.radians(a) for a in self.v[1]]).to_quaternion()
        q1 = Euler([math.radians(a) for a in self.r[1]]).to_quaternion()
        loc = l0.lerp(l1, u) + Vector((0, 0, self.lift * math.sin(math.pi * u)))
        self.root.location = loc
        self.root.rotation_mode = "QUATERNION"; self.root.rotation_quaternion = q0.slerp(q1, u)

def pose_all(t):
    for p in Part.registry: p.pose(t)

# ---------------------------------------------------------------- studio
def studio(target, cam_loc, lens=85, res=(1400, 1400), samples=160, floor=(0.13, 0.135, 0.15), key=1.0):
    sc = bpy.context.scene
    prof = [(-8, 0), (3.2, 0)] + [(3.2 + math.sin(math.radians(90 * i / 14)) * 1.6,
                                    1.6 - math.cos(math.radians(90 * i / 14)) * 1.6) for i in range(1, 15)] + [(4.8, 8)]
    me = bpy.data.meshes.new("cyc"); bm = bmesh.new()
    rows = [[bm.verts.new((x, y, z)) for y, z in prof] for x in (-10, 10)]
    for i in range(len(prof) - 1):
        bm.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]))
    bm.to_mesh(me); bm.free()
    cyc = bpy.data.objects.new("cyc", me); bpy.context.collection.objects.link(cyc)
    cyc.data.materials.append(mat("floor", floor, 0, 0.38, vary=0.05))
    for p in cyc.data.polygons: p.use_smooth = True
    tgt = Vector(target)
    def area(loc, energy, sx, sy, col=(1, 1, 1)):
        bpy.ops.object.light_add(type="AREA", location=loc)
        l = bpy.context.object; l.data.energy = energy; l.data.color = col
        l.data.shape = "RECTANGLE"; l.data.size = sx; l.data.size_y = sy
        l.rotation_euler = (tgt - l.location).to_track_quat("-Z", "Y").to_euler()
    area((2.4, -2.4, 2.8), 520 * key, 2.2, 1.4, (1, 0.97, 0.94))        # key softbox
    area((-2.8, -1.6, 1.5), 120 * key, 2.6, 2.6, (0.82, 0.9, 1.0))      # fill
    area((-1.4, 2.6, 2.3), 620, 0.5, 2.4, (1, 0.8, 0.6))          # warm rim strip
    area((1.8, 2.3, 1.2), 300, 0.4, 2.0, (0.6, 0.8, 1.0))         # cool rim strip
    area((0, 0, 3.4), 160 * key, 3.5, 1.2)                               # top strip (paint reflection)
    w = bpy.data.worlds.new("w"); sc.world = w
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.04, 0.045, 0.055, 1)
    bpy.ops.object.camera_add(location=cam_loc)
    cam = bpy.context.object; cam.data.lens = lens
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.dof.use_dof = True; cam.data.dof.focus_distance = (tgt - cam.location).length
    cam.data.dof.aperture_fstop = 8.0
    sc.camera = cam
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples
    sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
    return cam

def groove_ring(target, w, d, z, h=0.8, depth=0.9, cx=0.0, cy=0.0):
    """Surface groove around a w x d (units) box at height z: four face strips, never a full slab."""
    t2 = depth * 2
    cut(target, (w + 0.02, t2, h), (cx, cy - d / 2, z)); cut(target, (w + 0.02, t2, h), (cx, cy + d / 2, z))
    cut(target, (t2, d + 0.02, h), (cx - w / 2, cy, z)); cut(target, (t2, d + 0.02, h), (cx + w / 2, cy, z))
