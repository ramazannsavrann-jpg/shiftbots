"""Haunted graveyard scatter set (28-32 mm). 1 mm = 0.01 units. FDM friendly:
flat bases, overhangs <= 45 deg, shallow (non-through) engravings."""
import sys, math, os, random
sys.path.insert(0, "/home/claude/shiftbots/models/fantasy"); sys.path.insert(0, "/home/claude/shiftbots/models/terrain")
sys.path.insert(0, "/home/claude/shiftbots/system")
import bpy
from pieces import mm, M, box, cyl, cut, cut_cyl, prism, _root, painted
from kit import mat, sphere

STONE = painted("gstone", (0.085, 0.085, 0.08), (0.03, 0.03, 0.028), 0.85, 25)
MOSS = painted("moss", (0.08, 0.11, 0.04), (0.04, 0.05, 0.02), 0.9, 30)
EARTH = painted("earth", (0.09, 0.06, 0.035), (0.04, 0.028, 0.016), 0.95, 30)
WOOD = painted("gwood", (0.1, 0.05, 0.02), (0.045, 0.022, 0.01), 0.7, 40)
IRON = painted("giron", (0.04, 0.04, 0.045), (0.11, 0.07, 0.04), 0.55, 50)
BARK = painted("bark", (0.07, 0.055, 0.045), (0.03, 0.024, 0.02), 0.95, 30)


def engrave_cross(target, x, yface, z, h=8, w=5, d=0.8):
    cut(target, mm(1.4, d * 2, h), mm(x, yface, z))
    cut(target, mm(w, d * 2, 1.4), mm(x, yface, z + h * 0.18))


def engrave_lines(target, x, yface, z0, n=3, w=9, d=0.6):
    for i in range(n):
        cut(target, mm(w - i * 1.5, d * 2, 0.9), mm(x, yface, z0 - i * 2.4))


def plinth(w, d, h=3, m=STONE):
    return box(mm(w, d, h), mm(0, 0, h / 2), m, 0.006)


def stone_round(x=0, y=0, rz=0):
    objs = [plinth(22, 11)]
    slab = box(mm(16, 5, 16), mm(0, 0, 3 + 8), STONE, 0.008)
    top = cyl(8 * M, 5 * M, mm(0, 0, 3 + 16), STONE, "y", 48, 0.008)
    objs += [slab, top]
    engrave_cross(slab, 0, -2.5, 3 + 11, h=9, w=6)
    engrave_lines(top, 0, -2.5, 3 + 17.5, n=1, w=8)
    engrave_lines(slab, 0, -2.5, 3 + 5.5, n=2, w=10)
    cut(slab, mm(0.7, 1.2, 9), mm(5, -2.6, 3 + 6), rot=(0, 25, 0))          # crack
    objs.append(box(mm(9, 3, 2.2), mm(-4, -5.5 + 1.5, 3 + 1.1), MOSS, 0.01))   # moss tuft
    return _root("g_stone_round", objs, x, y, 0, rz)


def stone_cross(x=0, y=0, rz=0):
    objs = [plinth(16, 12, 3), box(mm(10, 8, 4), mm(0, 0, 5), STONE, 0.006)]
    objs.append(box(mm(4.5, 4, 25), mm(0, 0, 7 + 12.5), STONE, 0.004))
    objs.append(box(mm(16, 4, 4.5), mm(0, 0, 7 + 17), STONE, 0.004))
    ring = cyl(6.2 * M, 3.2 * M, mm(0, 0, 7 + 17), STONE, "y", 48, 0.004)
    cut_cyl(ring, 4.6 * M, 6 * M, mm(0, 0, 7 + 17), "y")
    objs.append(ring)
    return _root("g_stone_cross", objs, x, y, 0, rz)


def stone_slanted(x=0, y=0, rz=0):
    objs = [box(mm(24, 30, 3), mm(0, 2, 1.5), EARTH, 0.01)]
    # grave mound
    mound = sphere(1.0, (0, 0, 0), EARTH)
    mound.scale = (10 * M, 12 * M, 3.5 * M); mound.location = mm(0, 5, 3)
    objs.append(mound)
    slab = box(mm(15, 4.5, 20), mm(0, -9, 3 + 9), STONE, 0.008, rot=(-10, 0, 6))
    objs.append(slab)
    top = prism([(a * M, b * M) for a, b in [(-7.5, 0), (7.5, 0), (5, 3), (0, 4.2), (-5, 3)]], 4.5 * M, mm(0, -9 - 0.0, 3 + 19), STONE, 0.006,
                rot=(-10, 0, 96))
    objs.append(top)
    cut(slab, mm(9, 1.6, 0.9), mm(0, -11.3, 3 + 14), rot=(-10, 0, 6))
    cut(slab, mm(7, 1.6, 0.9), mm(0, -11.0, 3 + 11.5), rot=(-10, 0, 6))
    return _root("g_stone_slanted", objs, x, y, 0, rz)


def obelisk(x=0, y=0, rz=0):
    objs = [plinth(18, 18, 3), box(mm(13, 13, 5), mm(0, 0, 5.5), STONE, 0.006)]
    shaft = box(mm(8, 8, 30), mm(0, 0, 8 + 15), STONE, 0.004, taper=(0.72, 0.72))
    objs.append(shaft)
    objs.append(cyl(4.1 * M, 4.6 * M, mm(0, 0, 38 + 2.3), STONE, "z", 4, 0.002, r2=0.05 * M))   # pyramidion
    objs[-1].rotation_euler = (0, 0, math.radians(45))
    engrave_lines(objs[1], 0, -6.5, 8.2, n=1, w=8)
    engrave_cross(shaft, 0, -4.0, 8 + 10, h=8, w=5)
    return _root("g_obelisk", objs, x, y, 0, rz)


def coffin(x=0, y=0, rz=0):
    prof = [(-4, -14), (4, -14), (7, 6), (5, 14), (-5, 14), (-7, 6)]
    body = prism([(0, 0)], 1, mm(0, 0, 0), WOOD) if False else None
    me = None
    objs = []
    # coffin outline extruded in z (lying flat)
    import bmesh
    m = bpy.data.meshes.new("coffin"); bm = bmesh.new()
    lo = [bm.verts.new((px * M, py * M, 0)) for px, py in prof]
    hi = [bm.verts.new((px * M, py * M, 7 * M)) for px, py in prof]
    bm.faces.new(lo[::-1]); bm.faces.new(hi)
    for i in range(len(prof)):
        j = (i + 1) % len(prof)
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bm.to_mesh(m); bm.free()
    o = bpy.data.objects.new("coffin", m); bpy.context.collection.objects.link(o); o.data.materials.append(WOOD)
    bv = o.modifiers.new("bv", "BEVEL"); bv.width = 0.006; bv.segments = 3; bv.limit_method = "ANGLE"
    objs.append(o)
    # lid
    lid_prof = [(px * 0.92, py * 0.95) for px, py in prof]
    m2 = bpy.data.meshes.new("lid"); bm = bmesh.new()
    lo = [bm.verts.new((px * M, py * M, 7 * M)) for px, py in lid_prof]
    hi = [bm.verts.new((px * 0.9 * M, py * 0.95 * M, 9 * M)) for px, py in lid_prof]
    bm.faces.new(lo[::-1]); bm.faces.new(hi)
    for i in range(len(lid_prof)):
        j = (i + 1) % len(lid_prof)
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bm.to_mesh(m2); bm.free()
    o2 = bpy.data.objects.new("lid", m2); bpy.context.collection.objects.link(o2); o2.data.materials.append(WOOD)
    objs.append(o2)
    # plank grooves on the sides (shallow) and a cross on the lid
    for z in (2.4, 4.8):
        cut(o, mm(30, 30, 0.7), mm(0, 0, z)) if False else None
    objs.append(box(mm(1.6, 13, 0.8), mm(0, 2, 9.3), IRON, 0.002))
    objs.append(box(mm(8, 1.6, 0.8), mm(0, 5.5, 9.3), IRON, 0.002))
    for sx in (-1, 1):
        for yy in (-6, 4):
            objs.append(box(mm(1.2, 3.5, 2), mm(sx * (6.6 if yy > 0 else 5.0), yy, 3.5), IRON, 0.002, rot=(0, 0, 0)))
    return _root("g_coffin", objs, x, y, 0, rz)


def iron_fence(x=0, y=0, rz=0, L=50):
    objs = [box(mm(L, 7, 4), mm(0, 0, 2), STONE, 0.006)]
    for sx in (-1, 1):
        objs.append(box(mm(6, 7, 26), mm(sx * (L / 2 - 3), 0, 13), STONE, 0.006))
        objs.append(prism([(a * M, b * M) for a, b in [(-3.5, 0), (3.5, 0), (0, 3)]], 6.6 * M, mm(sx * (L / 2 - 3), 0, 26), STONE, 0.004))
    n = 9
    for i in range(n):
        xx = -L / 2 + 8 + i * (L - 16) / (n - 1)
        objs.append(box(mm(1.6, 1.6, 22), mm(xx, 0, 4 + 11), IRON, 0.001))
        objs.append(cyl(1.4 * M, 3 * M, mm(xx, 0, 26 + 0.9), IRON, "z", 8, 0.001, r2=0.05 * M))   # spear tip (overlaps bar)
    for z in (8, 21):
        objs.append(box(mm(L - 12, 1.8, 1.6), mm(0, 0, z), IRON, 0.001))
    return _root("g_iron_fence", objs, x, y, 0, rz)


def dead_tree(x=0, y=0, rz=0):
    random.seed(3)
    objs = [cyl(13 * M, 3 * M, mm(0, 0, 1.5), EARTH, "z", 48, 0.006)]
    for k in range(5):                                         # roots
        a = k * 72 + 15
        objs.append(box(mm(9, 3.2, 3.5), mm(math.cos(math.radians(a)) * 5, math.sin(math.radians(a)) * 5, 3 + 1.2), BARK, 0.008,
                        rot=(0, 0, a), taper=(0.5, 0.6)))
    objs.append(cyl(4.2 * M, 34 * M, mm(0, 0, 3 + 17), BARK, "z", 24, 0.006, r2=2.2 * M))
    # branches climbing at <= 45 deg from vertical
    for (z, a, ln, tilt) in ((16, 20, 20, 42), (22, 160, 18, 40), (27, 260, 15, 38), (32, 80, 12, 32)):
        br = cyl(2.4 * M, ln * M, (0, 0, 0), BARK, "z", 16, 0.003, r2=0.7 * M)
        ax = math.radians(a)
        br.rotation_euler = (0, math.radians(tilt), ax)
        dz = ln / 2 * math.cos(math.radians(tilt)); dr = ln / 2 * math.sin(math.radians(tilt))
        br.location = mm(math.cos(ax) * dr, math.sin(ax) * dr, z + dz)
        objs.append(br)
    for k in range(4):
        cut(objs[-5], mm(0.6, 3, 10), mm(math.cos(k * 1.6) * 3.4, math.sin(k * 1.6) * 3.4, 3 + 8 + k * 5), rot=(0, 0, math.degrees(k * 1.6)))
    return _root("g_dead_tree", objs, x, y, 0, rz)


def crypt(x=0, y=0, rz=0):
    W, D, H = 46, 40, 30
    objs = [box(mm(W + 8, D + 10, 3), mm(0, -2, 1.5), STONE, 0.008)]
    for i, (w, d) in enumerate(((W + 4, 8), (W, 5))):          # front steps
        objs.append(box(mm(w * 0.5, d, 2 * (i + 1)), mm(0, -D / 2 - 4 + i * 1.5, 3 + (i + 1)), STONE, 0.006))
    body = box(mm(W, D, H), mm(0, 0, 3 + H / 2), STONE, 0.008)
    objs.append(body)
    # stone courses (shallow grooves on the visible faces only)
    for z in range(9, H, 6):
        cut(body, mm(W + 1, 1.4, 0.8), mm(0, -D / 2, 3 + z))
        cut(body, mm(1.4, D + 1, 0.8), mm(-W / 2, 0, 3 + z)); cut(body, mm(1.4, D + 1, 0.8), mm(W / 2, 0, 3 + z))
    # arched door recess (2 mm deep, arch top 45-deg safe as it is a recess)
    cut(body, mm(14, 4, 16), mm(0, -D / 2, 3 + 8))
    cut_cyl(body, 7 * M, 4 * M, mm(0, -D / 2, 3 + 16), "y")
    objs.append(box(mm(13, 1.2, 15.5), mm(0, -D / 2 + 1.6, 3 + 7.75), IRON, 0.002))      # iron door inside recess
    for xx in (-3, 3):
        objs.append(box(mm(0.8, 1.6, 14), mm(xx, -D / 2 + 1.0, 3 + 7.5), IRON, 0.001))
    # columns
    for sx in (-1, 1):
        objs.append(cyl(3 * M, (H - 2) * M, mm(sx * 14, -D / 2 - 2.0, 3 + (H - 2) / 2), STONE, "z", 32, 0.004))
        objs.append(box(mm(7.5, 7.5, 2), mm(sx * 14, -D / 2 - 2.0, 3 + 1), STONE, 0.004))
        objs.append(box(mm(7.5, 7.5, 2), mm(sx * 14, -D / 2 - 2.0, 3 + H - 1), STONE, 0.004))
    # cornice + gabled roof (45 deg)
    objs.append(box(mm(W, D, 3.5), mm(0, 0, 3 + H + 1.75), STONE, 0.006, taper=((W + 6) / W, (D + 6) / D)))   # 45-deg cornice
    roof = prism([(a * M, b * M) for a, b in [(-(D + 6) / 2, 0), ((D + 6) / 2, 0), (0, 13)]], (W + 6) * M, mm(0, 0, 3 + H + 3.5), STONE, 0.008,
                 rot=(0, 0, 0))
    objs.append(roof)
    pedi = prism([(a * M, b * M) for a, b in [(-(W + 6) / 2, 0), ((W + 6) / 2, 0), (0, 10)]], 2 * M, mm(0, -(D + 6) / 2 + 0.5, 3 + H + 3.5), STONE, 0.006,
                 rot=(0, 0, 90))
    objs.append(pedi)
    engrave_cross(pedi, 0, -(D + 6) / 2 - 0.5, 3 + H + 4.2, h=5, w=3.5, d=0.6)
    return _root("g_crypt", objs, x, y, 0, rz)


def bone_pile(x=0, y=0, rz=0):
    random.seed(11)
    objs = [cyl(11 * M, 2.5 * M, mm(0, 0, 1.25), EARTH, "z", 48, 0.006)]
    BONE = painted("bone", (0.55, 0.5, 0.4), (0.25, 0.22, 0.16), 0.7, 40)
    for k in range(7):
        a = random.uniform(0, 360); r = random.uniform(1, 6)
        bx, by = math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r
        b = cyl(0.9 * M, 9 * M, (0, 0, 0), BONE, "x", 12, 0.002)
        b.rotation_euler = (0, 0, math.radians(random.uniform(0, 180)))
        b.location = mm(bx, by, 2.5 + 0.6)
        objs.append(b)
    # skulls: sphere cranium + jaw block, sitting on the base (sunk 1.2 mm)
    for (sx, sy, rot) in ((-2, 1, 20), (4, -3, -30)):
        sk = sphere(3.2 * M, mm(sx, sy, 2.5 + 2.4), BONE)
        objs.append(sk)
        objs.append(box(mm(3.6, 3.2, 2.6), mm(sx + math.cos(math.radians(rot - 90)) * 2.4, sy + math.sin(math.radians(rot - 90)) * 2.4, 2.5 + 1.3),
                        BONE, 0.004, rot=(0, 0, rot)))
    return _root("g_bone_pile", objs, x, y, 0, rz)


PIECESG = [("stone_round", stone_round), ("stone_cross", stone_cross), ("stone_slanted", stone_slanted),
           ("obelisk", obelisk), ("coffin", coffin), ("iron_fence", iron_fence), ("dead_tree", dead_tree),
           ("crypt", crypt), ("bone_pile", bone_pile)]
