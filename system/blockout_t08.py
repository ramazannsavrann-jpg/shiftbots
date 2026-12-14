"""T-08 blockout: sports-car robot, multi-part kit (owner 2026-12-14: single-piece print-in-place dropped,
Transformers-style resemblance accepted, target = retail-figure quality).
Look-test only: curved subdivision-surface car body + robot built from the same panel language (hood chest,
front-fender shoulders with wheels, rear-quarter calves with wheels, roof/door back kibble). No print joints yet.
Run:  python3 system/blockout_t08.py --name t08a --res 900 --spp 40 [--only car,robot,duo]
"""
import argparse, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy, bmesh
from mathutils import Matrix, Vector

U = 0.01  # Blender units per mm (same as render_pro)

# ------------------------------------------------------------------ materials
MATS = {}


def _mat(name, col, rough=0.4, metal=0.0, coat=0.0, emit=None, estr=8.0, trans=0.0, ior=1.45):
    m = bpy.data.materials.new(name)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.08
    if trans:
        b.inputs["Transmission Weight"].default_value = trans
        b.inputs["IOR"].default_value = ior
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = estr
    MATS[name] = m
    return m


def materials(scheme):
    paint = {"crimson": (0.34, 0.018, 0.024), "white": (0.78, 0.78, 0.76), "yellow": (0.75, 0.48, 0.03)}[scheme]
    _mat("PAINT", paint, 0.36, 0.25, 1.0)
    _mat("FRAME", (0.045, 0.047, 0.052), 0.42, 0.6)           # gunmetal inner frame
    _mat("DARK", (0.012, 0.012, 0.014), 0.55, 0.0)            # grilles, skirts, vents
    _mat("STEEL", (0.6, 0.6, 0.62), 0.22, 1.0)
    _mat("RIM", (0.10, 0.10, 0.11), 0.28, 0.9)
    _mat("RUBBER", (0.016, 0.016, 0.018), 0.82)
    _mat("GLASS", (0.004, 0.006, 0.009), 0.0, 0.0, 1.0)
    _mat("LIGHT", (0.9, 0.9, 0.9), 0.1, 0.0, 0.0, emit=(1.0, 0.72, 0.32), estr=10.0)   # amber DRL / visor
    _mat("TAIL", (0.3, 0.0, 0.0), 0.1, 0.0, 0.0, emit=(1.0, 0.05, 0.03), estr=8.0)
    _mat("ACCENT", (0.75, 0.42, 0.04), 0.35, 0.3, 0.5)         # brake calipers / small accent


# ------------------------------------------------------------------ object helpers (all coordinates in mm)
ALL = []


def _link(o, coll):
    bpy.context.collection.objects.link(o)
    coll.append(o)
    ALL.append(o)
    return o


def _mesh_obj(name, verts, faces, mat, coll, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.validate()
    me.materials.append(MATS[mat])
    me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons))
    return _link(bpy.data.objects.new(name, me), coll)


def rbox(coll, x0, x1, y0, y1, z0, z1, mat, bev=1.0, seg=3, name="box"):
    v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = _mesh_obj(name, v, f, mat, coll)
    if bev > 0:
        b = o.modifiers.new("bev", "BEVEL"); b.width = min(bev, (x1 - x0) / 2.2, (y1 - y0) / 2.2, (z1 - z0) / 2.2)
        b.segments = seg; b.limit_method = "ANGLE"; b.harden_normals = False
    return o


def wedge(coll, pts_bottom, pts_top, mat, bev=0.8, seg=2, name="wedge"):
    """Prism between two 4-point loops (bottom, top), both counter-clockwise from above."""
    v = list(pts_bottom) + list(pts_top)
    n = len(pts_bottom)
    f = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    o = _mesh_obj(name, v, f, mat, coll)
    if bev > 0:
        b = o.modifiers.new("bev", "BEVEL"); b.width = bev; b.segments = seg; b.limit_method = "ANGLE"
    return o


def cyl(coll, axis, c, r, length, mat, n=48, bev=0.6, seg=2, name="cyl"):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r, depth=length)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(MATS[mat])
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = _link(bpy.data.objects.new(name, me), coll)
    rot = {"x": Matrix.Rotation(math.pi / 2, 4, "Y"), "y": Matrix.Rotation(math.pi / 2, 4, "X"), "z": Matrix.Identity(4)}[axis]
    o.matrix_world = Matrix.Translation(Vector(c)) @ rot
    if bev > 0:
        b = o.modifiers.new("bev", "BEVEL"); b.width = bev; b.segments = seg; b.limit_method = "ANGLE"
    o.data.set_sharp_from_angle(angle=math.radians(40))
    return o


def wheel(coll, c, r, w, side):
    """Low-profile tyre + 10-spoke rim + caliper. side=+1 rim faces +X, -1 faces -X."""
    x, y, z = c
    cyl(coll, "x", c, r, w, "RUBBER", n=64, bev=r * 0.16, seg=4, name="tyre")
    face = x + side * (w / 2 - 0.4)
    cyl(coll, "x", (face + side * 0.1, y, z), r * 0.74, 1.2, "RIM", n=64, bev=0.3, name="rim_lip")
    cyl(coll, "x", (face + side * 0.5, y, z), r * 0.66, 0.4, "DARK", n=48, bev=0, name="rim_well")
    # spokes
    for i in range(10):
        a = 2 * math.pi * i / 10
        ca, sa = math.cos(a), math.sin(a)
        L, th = r * 0.62, 1.15
        p0 = Vector((face + side * 0.9, y, z))
        o = rbox(coll, -0.55, 0.55, -th / 2, th / 2, 0, L, "RIM", bev=0.3, seg=2, name="spoke")
        o.matrix_world = Matrix.Translation(p0) @ Matrix.Rotation(a, 4, "X")
    cyl(coll, "x", (face + side * 1.1, y, z), r * 0.17, 1.6, "RIM", n=24, bev=0.3, name="hub")
    cal = rbox(coll, -1.3, 1.3, -2.2, 2.2, r * 0.32, r * 0.55, "ACCENT", bev=0.5, name="caliper")
    cal.matrix_world = Matrix.Translation(Vector((face + side * 0.2, y, z))) @ Matrix.Rotation(math.radians(35), 4, "X")


# ------------------------------------------------------------------ car body: lofted subdivision cage
#            y,     w,   zb,   zs,   zt,   wr       (mm, front = -Y, ground z = 0)
STATIONS = [(-92, 31, 10.0, 15.5, 16.5, 25),
            (-86, 38, 7.5, 22.0, 22.5, 33),
            (-72, 41, 6.5, 37.0, 28.0, 33),
            (-52, 41, 6.5, 36.0, 28.5, 32),
            (-32, 40, 6.5, 26.5, 30.0, 31),
            (-14, 40, 6.5, 27.0, 39.0, 27),
            (4, 41, 6.5, 27.5, 42.5, 25),
            (22, 42, 6.5, 28.0, 41.0, 25),
            (40, 43, 6.5, 28.5, 34.5, 30),
            (58, 44, 7.0, 38.0, 31.0, 34),
            (76, 42, 8.0, 36.5, 29.0, 33),
            (90, 36, 10.5, 25.5, 26.5, 30)]
CABIN = (-32, 40)          # station y range of the greenhouse


def ring(w, zb, zs, zt, wr):
    half = [(0, zb), (0.80 * w, zb), (w, zb + 0.30 * (zs - zb)), (w, zb + 0.75 * (zs - zb)), (0.95 * w, zs),
            (wr, zs + 0.70 * (zt - zs)), (0.55 * wr, zt), (0, zt + 0.4)]
    return half + [(-x, z) for x, z in half[-2:0:-1]]   # 14 points, CCW seen from +Y


def loft(coll, stations, name, glass=True, xform=None):
    """Closed lofted cage -> subdivision surface. Beltline creased; greenhouse faces get GLASS."""
    rings = [[(x, y, z) for x, z in ring(w, zb, zs, zt, wr)] for y, w, zb, zs, zt, wr in stations]
    n = len(rings[0])
    verts = [p for r in rings for p in r]
    faces, mats = [], []
    for s in range(len(rings) - 1):
        ys = (stations[s][0], stations[s + 1][0])
        for i in range(n):
            j = (i + 1) % n
            faces.append((s * n + i, s * n + j, (s + 1) * n + j, (s + 1) * n + i))
            # half-ring index of the face (mirror-aware)
            isglass = glass and CABIN[0] <= ys[0] and ys[1] <= CABIN[1] and 4 <= i <= 9
            roof = 22 > ys[0] >= -14 and i in (6, 7)
            mats.append(1 if isglass and not roof else 0)
    faces.append(tuple(range(n))[::-1])
    mats.append(0)
    last = (len(rings) - 1) * n
    faces.append(tuple(range(last, last + n)))
    mats.append(0)
    if xform is not None:
        verts = [tuple(xform @ Vector(v)) for v in verts]
        if xform.to_3x3().determinant() < 0:
            faces = [tuple(f[::-1]) for f in faces]
    o = _mesh_obj(name, verts, faces, "PAINT", coll)
    o.data.materials.append(MATS["GLASS"])
    o.data.polygons.foreach_set("material_index", mats)
    # crease the beltline (half-ring index 4 and its mirror 10) along the length
    me = o.data
    cr = me.attributes.new("crease_edge", "FLOAT", "EDGE")
    belt = {4, n - 4}
    vals = []
    for e in me.edges:
        a, b = e.vertices
        ia, ib = a % n, b % n
        vals.append(0.85 if (ia == ib and ia in belt) else 0.0)
    cr.data.foreach_set("value", vals)
    sub = o.modifiers.new("sub", "SUBSURF"); sub.levels = 3; sub.render_levels = 3
    return o


def shell(coll, stations, name, M3, T):
    """Re-use a slice of the car body as a curved armour shell: robot = T + M3 @ car."""
    M = Matrix.Translation(Vector(T)) @ M3.to_4x4()
    return loft(coll, stations, name, glass=False, xform=M)


def bolts(coll, pts, axis="y", r=1.1, h=1.2):
    for p in pts:
        cyl(coll, axis, p, r, h, "STEEL", n=12, bev=0.25, name="bolt")


def boolean_cut(o, cutter, coll):
    cutter.hide_render = True
    cutter.display_type = "WIRE"
    m = o.modifiers.new("cut", "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = cutter; m.solver = "EXACT"
    coll.remove(cutter); ALL.remove(cutter)


AXLE_F, AXLE_R, WR, WW = -57.0, 56.0, 16.5, 12.5


def build_car():
    coll = []
    body = loft(coll, STATIONS, "body")
    for ya in (AXLE_F, AXLE_R):
        for sx in (-1, 1):
            boolean_cut(body, cyl(coll, "x", (sx * 47, ya, WR - 0.5), WR + 1.0, 16, "DARK", bev=0, name="arch"), coll)
    # wheels + dark wheel-well liners
    for ya in (AXLE_F, AXLE_R):
        for s in (-1, 1):
            wx = s * (41 - WW / 2 + 0.5)
            wheel(coll, (wx, ya, WR), WR, WW, s)
            cyl(coll, "x", (s * 30, ya, WR + 1), WR + 2.2, 16, "DARK", bev=0, name="liner")
    # front fascia: dark lower grille + splitter + side inlets
    wedge(coll, [(-26, -93.5, 5.5), (26, -93.5, 5.5), (24, -87, 5.5), (-24, -87, 5.5)],
          [(-22, -94.0, 13.0), (22, -94.0, 13.0), (20, -88, 13.0), (-20, -88, 13.0)], "DARK", name="grille")
    rbox(coll, -33, 33, -95, -80, 6.5, 9.5, "FRAME", bev=1.0, name="splitter")
    for s in (-1, 1):
        wedge(coll, [(s * 27, -92.5, 6.0), (s * 37, -88.5, 6.0), (s * 37, -84.5, 6.0), (s * 27, -88.5, 6.0)][:: s],
              [(s * 27, -92.0, 12.5), (s * 36, -88.0, 13.5), (s * 36, -84.0, 13.5), (s * 27, -88.0, 12.5)][:: s], "DARK",
              name="inlet")
        # headlight: thin swept amber blade + dark housing
        wedge(coll, [(s * 18, -91.6, 15.6), (s * 34, -86.6, 19.6), (s * 34, -84.6, 20.0), (s * 18, -89.6, 16.4)][:: s],
              [(s * 18, -91.4, 16.8), (s * 34, -86.4, 21.0), (s * 34, -84.4, 21.4), (s * 18, -89.4, 17.6)][:: s], "DARK",
              bev=0.3, name="lamp_house")
        wedge(coll, [(s * 21, -91.2, 16.6), (s * 33, -86.9, 20.3), (s * 33, -86.2, 20.5), (s * 21, -90.6, 16.8)][:: s],
              [(s * 21, -91.0, 17.4), (s * 33, -86.7, 21.1), (s * 33, -86.0, 21.3), (s * 21, -90.4, 17.6)][:: s], "LIGHT",
              bev=0.2, name="drl")
        # side skirt + door intake + mirror
        rbox(coll, s * 36.5 - 2.4, s * 36.5 + 2.4, -38, 38, 5.0, 11.0, "FRAME", bev=1.0, name="skirt")
        wedge(coll, [(s * 41.2, 30, 11), (s * 41.2, 40, 11), (s * 41.2, 41, 24), (s * 41.2, 33, 24)],
              [(s * 42.2, 30, 11), (s * 42.2, 40, 11), (s * 42.2, 41, 24), (s * 42.2, 33, 24)], "DARK", bev=0.3, name="intake")
        rbox(coll, s * 38 - 1.5, s * 38 + 1.5, -30, -27, 28, 30, "FRAME", bev=0.5, name="mirror_arm")
        rbox(coll, s * 43 - 3.5, s * 43 + 3.5, -31, -25.5, 28.5, 33.5, "PAINT", bev=1.5, name="mirror")
        # tail light + diffuser fins
        wedge(coll, [(s * 12, 90.2, 21.5), (s * 33, 88.0, 23.5), (s * 33, 88.0, 25.0), (s * 12, 90.2, 23.0)][:: s],
              [(s * 12, 91.2, 21.5), (s * 33, 89.0, 23.5), (s * 33, 89.0, 25.0), (s * 12, 91.2, 23.0)][:: s], "TAIL",
              bev=0.2, name="taillight")
        # wing upright
        rbox(coll, s * 26 - 1.2, s * 26 + 1.2, 80, 86, 26, 38, "FRAME", bev=0.6, name="wing_post")
        cyl(coll, "y", (s * 15, 89.5, 14.5), 2.0, 4, "STEEL", n=24, bev=0.3, name="exhaust")
    rbox(coll, -30, 30, 82, 89, 8.0, 13.0, "DARK", bev=0.6, name="diffuser")
    wedge(coll, [(-38, 78, 37.5), (38, 78, 37.5), (38, 90, 39.0), (-38, 90, 39.0)],
          [(-38, 78, 39.2), (38, 78, 39.2), (38, 90, 40.6), (-38, 90, 40.6)], "FRAME", bev=0.5, name="wing")
    for s in (-1, 1):
        rbox(coll, s * 38 - 0.8, s * 38 + 0.8, 76, 92, 35, 43, "FRAME", bev=0.4, name="endplate")
    # hood vents and roof scoop
    for s in (-1, 1):
        for k in range(4):
            rbox(coll, s * (6 + k * 2.6) - 0.6, s * (6 + k * 2.6) + 0.6, -66, -52, 27.4, 28.8, "DARK", bev=0.3, name="vent")
    return coll


# ------------------------------------------------------------------ robot (same panel language)
def build_robot():
    coll, up = [], []
    DZ = 16
    # chest = the car's nose section, rotated so the hood faces forward and the grille points down
    nose = [(y + 72, w * 0.92, zb, zs, zt, wr * 0.92) for y, w, zb, zs, zt, wr in STATIONS[:4]]
    rx = Matrix.Rotation(math.radians(90), 4, "X")      # car +Z -> robot -Y, car -Y -> robot -Z
    place = Matrix.Translation(Vector((0, 14, 160)))
    chest = loft(up, nose, "chest", glass=False, xform=place @ rx)
    # chest fascia: grille at the abdomen, amber eyes-like DRLs at the chest corners
    wedge(up, [(-19, -9.6, 140.6), (19, -9.6, 140.6), (17, -4, 140.6), (-17, -4, 140.6)],
          [(-17, -9.0, 147.5), (17, -9.0, 147.5), (15, -4, 147.5), (-15, -4, 147.5)], "DARK", name="ab_grille")
    for s in (-1, 1):
        wedge(up, [(s * 17, -16.4, 151.5), (s * 30, -14.0, 157.5), (s * 30, -13.0, 157.5), (s * 17, -15.4, 151.5)][:: s],
              [(s * 17, -16.4, 153.0), (s * 30, -14.0, 159.0), (s * 30, -13.0, 159.0), (s * 17, -15.4, 153.0)][:: s],
              "LIGHT", bev=0.2, name="chest_drl")
    rbox(up, -30, 30, -2, 30, 136, 182, "FRAME", bev=3.0, name="torso_core")
    rbox(up, -20, 20, -8, 22, 122, 140, "FRAME", bev=2.5, name="waist")
    bolts(up, [(x, -2.6, z) for x in (-26, 26) for z in (140, 176)])
    for s in (-1, 1):
        cyl(up, "z", (s * 13, -4, 131), 1.4, 14, "STEEL", n=16, bev=0.3, name="waist_piston")
    for s in (-1, 1):
        rbox(up, s * 22 - 3, s * 22 + 3, -6, 8, 124, 136, "DARK", bev=1.0, name="waist_rib")
    # collar + back kibble (roof panel and doors standing up behind the shoulders)
    rbox(up, -16, 16, -4, 16, 180, 188, "FRAME", bev=2.0, name="collar")
    wedge(up, [(-26, 28, 150), (26, 28, 150), (24, 34, 196), (-24, 34, 196)],
          [(-26, 32, 150), (26, 32, 150), (24, 38, 196), (-24, 38, 196)], "PAINT", bev=1.5, name="roof_back")
    wedge(up, [(-20, 33, 158), (20, 33, 158), (18, 37, 190), (-18, 37, 190)],
          [(-20, 33.6, 158), (20, 33.6, 158), (18, 37.6, 190), (-18, 37.6, 190)], "GLASS", bev=0.3, name="rear_glass")
    for s in (-1, 1):
        d = wedge(up, [(s * 38, 20, 160), (s * 46, 20, 160), (s * 50, 26, 205), (s * 42, 26, 205)][:: s],
                  [(s * 38, 26, 160), (s * 46, 26, 160), (s * 50, 32, 205), (s * 42, 32, 205)][:: s], "PAINT", bev=1.6,
                  name="door_wing")
        rbox(up, s * 44 - 2.5, s * 44 + 2.5, 18, 21, 186, 200, "DARK", bev=0.5, name="door_vent")
    hd = []
    # head: helmet with a forward-swept crest, amber visor band, cheek guards
    hc = Vector((0, 4, 202))
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1.0)
    me = bpy.data.meshes.new("helmet"); bm.to_mesh(me); bm.free()
    me.materials.append(MATS["PAINT"]); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    h = _link(bpy.data.objects.new("helmet", me), hd)
    h.matrix_world = Matrix.Translation(hc + Vector((0, -1.5, 1))) @ Matrix.Diagonal((11.0, 12.0, 12.5, 1))
    rbox(hd, -6.8, 6.8, -11.2, 2, 188.5, 198.5, "FRAME", bev=2.5, name="face")
    rbox(hd, -9.0, 9.0, -13.4, -9, 197.5, 203.5, "DARK", bev=1.2, name="brow_band")
    for e in (-1, 1):
        wedge(hd, [(e * 1.6, -13.9, 199.0), (e * 7.4, -13.4, 200.4), (e * 7.4, -12.6, 200.4), (e * 1.6, -13.1, 199.0)][:: e],
              [(e * 1.6, -13.9, 200.4), (e * 7.4, -13.4, 202.2), (e * 7.4, -12.6, 202.2), (e * 1.6, -13.1, 200.4)][:: e],
              "LIGHT", bev=0.2, name="eye")
        wedge(hd, [(e * 7, -6, 207), (e * 9, -6, 207), (e * 9, 4, 207), (e * 7, 4, 207)][:: e],
              [(e * 9.5, 2, 219), (e * 10.5, 2, 219), (e * 11.5, 9, 218), (e * 10.5, 9, 218)][:: e], "PAINT", bev=0.6, name="fin")
    rbox(hd, -2.2, 2.2, -13.0, -9, 203.5, 210, "STEEL", bev=0.6, name="nose_ridge")
    for s in (-1, 1):
        cyl(hd, "x", (s * 10.6, 5, 200), 4.2, 3, "FRAME", n=32, bev=0.6, name="ear")
        wedge(hd, [(s * 6.5, -11.6, 189), (s * 10.5, -8, 189), (s * 10.5, -2, 189), (s * 6.5, -2, 189)][:: s],
              [(s * 6.5, -11.2, 197), (s * 10.5, -8, 198), (s * 10.5, -2, 198), (s * 6.5, -2, 197)][:: s], "PAINT", bev=0.8, name="cheek")
    hcen = Vector((0, 2, 194))
    set_xf(hd, Matrix.Translation(hcen + Vector((0, 0, 5))) @ Matrix.Diagonal((1.4, 1.4, 1.4, 1)) @ Matrix.Translation(-hcen))
    up += hd
    # arms: front fenders as shoulders with the front wheels, gunmetal limbs, door-panel forearm armor, fists
    for s in (-1, 1):
        sx = s * 44
        arm = []
        kx, ky, kz = 0.86, 0.42, 0.82
        M3 = Matrix(((0, 0, s * kx), (ky, 0, 0), (0, kz, 0)))
        shell(arm, STATIONS[2:5], "shoulder", M3, (sx - s * 14 - s * kx * 6.5, 2, 160 + 72 * kz))
        rbox(arm, sx - 8, sx + 8, -16.0, -12, 176.5, 183.5, "DARK", bev=0.8, name="shoulder_lamp_well")
        wedge(arm, [(sx - 7, -16.2, 178), (sx + 7, -16.2, 179.5), (sx + 7, -16.0, 181), (sx - 7, -16.0, 179.5)],
              [(sx - 7, -16.6, 178), (sx + 7, -16.6, 179.5), (sx + 7, -16.4, 181), (sx - 7, -16.4, 179.5)], "LIGHT", bev=0.2,
              name="shoulder_lamp")
        wheel(arm, (sx - s * 2, 30, 172), WR, WW, s)
        cyl(arm, "x", (s * 31, 2, 176), 7.5, 8, "FRAME", n=32, bev=1.0, name="shoulder_joint")
        rbox(arm, sx - 7, sx + 7, -7, 9, 128, 162, "FRAME", bev=2.0, name="upper_arm")
        cyl(arm, "x", (sx, 1, 128), 7.0, 15, "FRAME", n=32, bev=1.0, name="elbow")
        fa0 = len(arm)
        rbox(arm, sx - 8, sx + 8, -8, 10, 98, 128, "FRAME", bev=2.0, name="forearm")
        M3 = Matrix(((0.24, 0, 0), (0, 0, -0.58), (0, 0.72, 0)))
        shell(arm, STATIONS[0:4], "forearm_shell", M3, (sx, 1 + 0.58 * 22, 99 + 0.72 * 92))
        bolts(arm, [(sx + s * 8.6, -4, 104), (sx + s * 8.6, 6, 104)], axis="x")
        cyl(arm, "z", (sx - s * 3, -9.5, 112), 1.6, 18, "STEEL", n=16, bev=0.3, name="piston")
        rbox(arm, sx - 7.5, sx + 7.5, -8, 8, 82, 98, "FRAME", bev=3.0, name="fist")
        for k in range(4):
            rbox(arm, sx - 6.5 + k * 3.4, sx - 4.0 + k * 3.4, -9.6, -6, 89, 97, "FRAME", bev=1.0, name="knuckle")
        if s > 0:   # right arm bent forward at the elbow
            ep = Vector((sx, 1, 128))
            set_xf(arm[fa0:], Matrix.Translation(ep) @ Matrix.Rotation(math.radians(-48), 4, "X") @ Matrix.Translation(-ep))
        piv = Vector((s * 31, 2, 176))
        set_xf(arm, Matrix.Translation(piv) @ Matrix.Rotation(math.radians(-s * 13), 4, "Y") @ Matrix.Translation(-piv))
        up += arm
    # pelvis + legs: rear quarter panels as calves with the rear wheels outside
    rbox(up, -24, 24, -8, 18, 106, 124, "FRAME", bev=3.0, name="hips")
    wedge(up, [(-13, -11, 104), (13, -11, 104), (15, -9, 122), (-15, -9, 122)],
          [(-13, -7, 104), (13, -7, 104), (15, -5, 122), (-15, -5, 122)], "PAINT", bev=1.5, name="crotch")
    for s in (-1, 1):
        lx = s * 19
        lg0 = len(coll)
        cyl(up, "x", (s * 25, 4, 112), 8, 8, "FRAME", n=32, bev=1.0, name="hip_joint")
        rbox(coll, lx - 9, lx + 9, -5, 11, 72, 112 + DZ, "FRAME", bev=2.5, name="thigh")
        M3 = Matrix(((-0.33, 0, 0), (0, 0, -0.86), (0, -0.90, 0)))
        shell(coll, STATIONS[8:12], "thigh_shell", M3, (lx, 3 + 0.86 * 22, 77 + 0.90 * 90))
        bolts(coll, [(lx + s * 14.6, -3, 112), (lx + s * 14.6, 9, 112), (lx + s * 14.6, -3, 86), (lx + s * 14.6, 9, 86)], axis="x")
        cyl(coll, "x", (lx, 3, 70), 9, 21, "FRAME", n=40, bev=1.2, name="knee")
        wedge(coll, [(lx - 9, -13, 66), (lx + 9, -13, 66), (lx + 9, -8, 80), (lx - 9, -8, 80)],
              [(lx - 9, -9, 66), (lx + 9, -9, 66), (lx + 9, -4, 80), (lx - 9, -4, 80)], "PAINT", bev=1.4, name="knee_pad")
        rbox(coll, lx - 8, lx + 8, -5, 11, 18, 64, "FRAME", bev=2.0, name="calf_core")
        M3 = Matrix(((-0.36, 0, 0), (0, 0, -0.98), (0, -0.92, 0)))
        shell(coll, STATIONS[8:12], "calf_shell", M3, (lx, 3 + 0.98 * 22, 18 + 0.92 * 90))
        for k in range(3):
            rbox(coll, lx - 7, lx + 7, -15.0, -12.0, 30 + k * 8, 33 + k * 8, "DARK", bev=0.5, name="shin_vent")
        rbox(coll, lx - 4, lx + 4, -14.4, -11.4, 56, 60, "STEEL", bev=0.6, name="calf_badge")
        wheel(coll, (lx + s * 6, 22, 36), WR, WW, s)
        cyl(coll, "x", (lx - s * 1, 22, 36), 6, 4, "FRAME", n=32, bev=0.8, name="calf_axle")
        rbox(coll, lx - 10, lx + 10, -6, 12, 10, 20, "FRAME", bev=2.0, name="ankle")
        wedge(coll, [(lx - 13, -32, 0), (lx + 13, -32, 0), (lx + 13, 18, 0), (lx - 13, 18, 0)],
              [(lx - 10, -27, 8), (lx + 10, -27, 8), (lx + 11, 14, 13), (lx - 11, 14, 13)], "PAINT", bev=2.2, seg=3, name="foot")
        rbox(coll, lx - 12, lx + 12, -33, -20, 0, 4.5, "FRAME", bev=1.4, name="toe")
        rbox(coll, lx - 12, lx + 12, 12, 21, 0, 5.5, "FRAME", bev=1.4, name="heel")
        rbox(coll, lx - 10.5, lx + 10.5, -28, -26.8, 4.5, 7.5, "LIGHT", bev=0.3, name="toe_lamp")
        hp = Vector((lx, 3, 126))   # stride: left foot forward, right foot back
        set_xf(coll[lg0:], Matrix.Translation(hp) @ Matrix.Rotation(math.radians(-9 if s < 0 else 6), 4, "X") @ Matrix.Translation(-hp))
    set_xf(hd, Matrix.Translation(Vector((0, 2, 200))) @ Matrix.Rotation(math.radians(12), 4, "Z") @ Matrix.Translation(Vector((0, -2, -200))))
    set_xf(up, Matrix.Translation(Vector((0, 0, DZ))) @ Matrix.Rotation(math.radians(7), 4, "Z"))
    return coll + up


# ------------------------------------------------------------------ scene
def set_xf(coll, M):
    for o in coll:
        o.matrix_world = M @ o.matrix_world


def bounds(coll):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in coll:
        e = o.evaluated_get(dg)
        pts += [e.matrix_world @ Vector(c) for c in e.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def drop(coll, at=(0, 0)):
    lo, hi = bounds(coll)
    set_xf(coll, Matrix.Translation(Vector((at[0] - (lo.x + hi.x) / 2, at[1] - (lo.y + hi.y) / 2, -lo.z))))
    return bounds(coll)


def hdri_world(sc, name="studio.exr", strength=0.55):
    """Reflection-only environment: Blender ships CC0 Poly Haven studiolights; the camera still sees the dark backdrop."""
    path = os.path.join(os.path.dirname(bpy.utils.resource_path("LOCAL")), "5.3", "datafiles", "studiolights", "world", name)
    if not os.path.exists(path):
        import glob
        c = glob.glob(os.path.join(os.path.dirname(bpy.__file__), "**", "studiolights", "world", name), recursive=True)
        if not c:
            print("no hdri", name); return
        path = c[0]
    w = sc.world; nt = w.node_tree; N = nt.nodes
    env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(path)
    bg = N["Background"]; out = N["World Output"]
    bg2 = N.new("ShaderNodeBackground"); bg2.inputs[0].default_value = (0.012, 0.013, 0.016, 1)
    nt.links.new(env.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength
    lp = N.new("ShaderNodeLightPath"); mix = N.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(bg.outputs[0], mix.inputs[1]); nt.links.new(bg2.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    print("hdri", path)


def render(kind, out, res, spp, scheme):
    import render_pro as RP
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear(); ALL.clear()
    materials(scheme)
    S = Matrix.Diagonal((U, U, U, 1))
    if kind in ("car", "rear"):
        c = build_car()
        yaw = -38 if kind == "car" else 150
        set_xf(c, Matrix.Rotation(math.radians(yaw), 4, "Z") @ S)
        lo, hi = drop(c)
        h, span = hi.z - lo.z, max(hi.x - lo.x, hi.y - lo.y)
        RP.studio((0, 0, h * 0.42), (span * 1.15, -span * 2.05, span * 0.72), lens=70, res=(res, int(res * 0.66)), samples=spp)
    elif kind == "robot":
        r = build_robot()
        set_xf(r, Matrix.Rotation(math.radians(-22), 4, "Z") @ S)
        lo, hi = drop(r)
        h = hi.z - lo.z
        RP.studio((0, 0, h * 0.5), (h * 0.62, -h * 2.55, h * 0.36), lens=85, res=(res, res), samples=spp)
    else:   # duo hero: car left, robot right
        c = build_car(); r = build_robot()
        set_xf(c, Matrix.Rotation(math.radians(-48), 4, "Z") @ S)
        set_xf(r, Matrix.Rotation(math.radians(-30), 4, "Z") @ S)
        drop(c, at=(-0.5, -1.05)); lo, hi = drop(r, at=(0.55, 0.3))
        h = hi.z - lo.z
        RP.studio((0, 0, h * 0.42), (0.25, -h * 4.1, h * 0.34), lens=60, res=(int(res * 16 / 9), res), samples=spp)
    sc = bpy.context.scene
    hdri_world(sc)
    for o in sc.objects:
        if o.type == "LIGHT" and o.data.energy == 950:
            o.data.energy = 720
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("wrote", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="t08a"); ap.add_argument("--res", type=int, default=600)
    ap.add_argument("--spp", type=int, default=16); ap.add_argument("--only", default="car,robot,rear,duo")
    ap.add_argument("--scheme", default="crimson")
    a = ap.parse_args()
    outd = os.path.join(HERE, "out", "pro", a.name); os.makedirs(outd, exist_ok=True)
    for k in a.only.split(","):
        render(k, os.path.join(outd, f"{a.name}_{k}.png"), a.res, a.spp, a.scheme)
