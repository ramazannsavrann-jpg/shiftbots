"""Haunted crypt dice tower (matches the graveyard set). One piece, no supports."""
import sys, os, math, json, random
sys.path.insert(0, "/home/claude/shiftbots/models/fantasy"); sys.path.insert(0, "/home/claude/shiftbots/models/terrain")
sys.path.insert(0, "/home/claude/shiftbots/system")
import bpy
import pieces_f as F
import graveyard as G
from pieces import mm, M, box, cyl, cut, prism, _attach
from kit import studio, mat
import printexport as PX

for o in list(bpy.data.objects):
    if o.type in ("MESH", "EMPTY"): bpy.data.objects.remove(o, do_unlink=True)
random.seed(3)
W, D, H, T = 68, 68, 150, 3.0
TL = 78
STONE, WOOD, WOOD2, IRON = G.STONE, G.STONE, G.IRON, G.IRON
EARTH = G.EARTH
objs = []
shell = box(mm(W, D, H), mm(0, 0, H / 2), STONE, 0.01)
cut(shell, mm(W - 2 * T - 4, D - 2 * T - 4, H), mm(0, 0, H / 2 + 6))               # walls 5 mm (room for block grooves)
cut(shell, mm(46, 10, 34), mm(0, -D / 2, 6 + 17))
cut(shell, mm(32.5, 10, 32.5), mm(0, -D / 2, 6 + 34), rot=(0, 45, 0))
objs.append(shell)
# stone block courses: all joint cutters merged into ONE object and one fast MANIFOLD boolean
import bmesh
bm = bmesh.new()
def add_cut(sx, sy, sz, x, y, z):
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r["verts"]:
        v.co.x = v.co.x * sx + x; v.co.y = v.co.y * sy + y; v.co.z = v.co.z * sz + z
for z in range(12, int(H), 6):
    add_cut(W + 0.2, 1.6, 0.8, 0, -D / 2, z); add_cut(W + 0.2, 1.6, 0.8, 0, D / 2, z)
    add_cut(1.6, D + 0.2, 0.8, -W / 2, 0, z); add_cut(1.6, D + 0.2, 0.8, W / 2, 0, z)
for row, z in enumerate(range(9, int(H) - 3, 6)):
    off = 7 if row % 2 else 0
    for k in range(-3, 4):
        x = k * 14 + off
        if abs(x) < W / 2 - 3:
            for fx, fy, rz in ((x, -D / 2, 0), (x, D / 2, 0), (-W / 2, x, 90), (W / 2, x, 90)):
                if fy == -D / 2 and abs(fx) < 26 and z < 64: continue
                if rz == 0: add_cut(0.8, 2.4, 5.2, fx, fy, z)
                else: add_cut(2.4, 0.8, 5.2, fx, fy, z)
me = bpy.data.meshes.new("joints"); bm.to_mesh(me); bm.free()
for v in me.vertices: v.co *= M
jo = bpy.data.objects.new("joints", me); bpy.context.collection.objects.link(jo); jo.hide_render = True; jo.hide_viewport = True
md = shell.modifiers.new("joints", "BOOLEAN"); md.object = jo; md.operation = "DIFFERENCE"; md.solver = "EXACT"; md.use_self = True
with bpy.context.temp_override(object=shell):
    for nm in ("bevel", "wn"):
        bpy.ops.object.modifier_move_to_index(modifier=nm, index=len(shell.modifiers) - 1)
# ramps (same proven geometry as the sci-fi tower, cavity 58 mm)
CW = W - 2 * T - 4
def ramp(zc, toward_front, L=50):
    a = 45 if toward_front else -45; yc = 11.5 if toward_front else -11.5
    return box(mm(CW + 2, L, 3), mm(0, yc, zc), WOOD, 0.0, rot=(a, 0, 0))
for z, f in ((128, True), (88, False), (50, True)):
    objs.append(ramp(z, f))
objs.append(prism([(y * M, z * M) for y, z in [(-29, 5), (29, 5), (29, 22), (-29, 7)]], (CW + 2) * M, (0, 0, 0), WOOD, 0.0))
# crenellations
for sx in range(-2, 3):
    for side in ((sx * 13, -D / 2 + 3, 0), (sx * 13, D / 2 - 3, 0), (-W / 2 + 3, sx * 13, 90), (W / 2 - 3, sx * 13, 90)):
        x, y, rz = side
        if abs(sx) == 2 and rz == 90: continue
        objs.append(box(mm(8, 6, 6) if rz == 0 else mm(6, 8, 6), mm(x, y, H + 3), STONE, 0.006))
        objs.append(prism([(a * M, b * M) for a, b in [(-4, 0), (4, 0), (0, 5)]], 6 * M, mm(x, y, H + 6), STONE, 0.004, rot=(0, 0, 90 if rz == 0 else 0)))
# gate: wooden arch frame + iron studs
for sx in (-1, 1):
    objs.append(box(mm(5, 4, 34), mm(sx * 25, -D / 2 - 0.5, 6 + 17), WOOD2, 0.004))
objs.append(box(mm(56, 4, 5), mm(0, -D / 2 - 0.5, 3), STONE, 0.004))
for sx in (-1, 1):
    objs.append(box(mm(5, 4, 30), mm(sx * 12, -D / 2 - 0.5, 6 + 34 + 4), WOOD2, 0.004, rot=(0, -sx * 45, 0)))
# arrow slits + banner board
for z in (90, 120):
    cut(shell, mm(3, 10, 14), mm(0, -D / 2, z))
objs.append(box(mm(5, 2.6, 26), mm(0, D / 2, 100), STONE, 0.004)); objs.append(box(mm(18, 2.6, 5), mm(0, D / 2, 106), STONE, 0.004))
BONE = G.painted("bone2", (0.55, 0.5, 0.4), (0.25, 0.22, 0.16), 0.7, 40)
from kit import sphere
objs.append(sphere(4.2 * M, mm(0, -D / 2 - 1.2, 66), BONE))
objs.append(box(mm(5, 3.4, 3.2), mm(0, -D / 2 - 2.0, 61.8), BONE, 0.004))
for sx in (-1, 1):
    cut(objs[-2], mm(1.8, 3, 1.8), mm(sx * 1.6, -D / 2 - 4.9, 66.4))
# courtyard tray: cobbles + low wall
tray = box(mm(W, TL, 4), mm(0, -D / 2 - TL / 2 + 2, 2), EARTH, 0.008)
objs.append(tray)
for i in range(7):
    for j in range(5):
        cut(tray, mm(9 + random.uniform(-1, 1), 0.7, 1.2), mm(-27 + j * 13.5 + (6 if i % 2 else 0), -D / 2 - 8 - i * 10, 4))
    cut(tray, mm(W - 6, 0.7, 1.2), mm(0, -D / 2 - 3 - i * 10, 4)) if False else None
for sx in (-1, 1):
    objs.append(box(mm(4, TL, 12), mm(sx * (W / 2 - 2), -D / 2 - TL / 2 + 2, 6), STONE, 0.006))
objs.append(box(mm(W, 4, 12), mm(0, -D / 2 - TL + 4, 6), STONE, 0.006))
for sx in (-1, 1):
    objs.append(box(mm(8, 8, 18), mm(sx * (W / 2 - 2), -D / 2 - TL + 4, 9), STONE, 0.006))
    objs.append(box(mm(2.6, 2.6, 12), mm(sx * (W / 2 - 2), -D / 2 - TL + 4, 18 + 6), STONE, 0.003))
    objs.append(box(mm(8, 2.6, 2.6), mm(sx * (W / 2 - 2), -D / 2 - TL + 4, 18 + 8.5), STONE, 0.003))

root = bpy.data.objects.new("crypt_tower", None); bpy.context.collection.objects.link(root)
for o in objs: _attach(o, root)
for o in list(bpy.data.objects):
    if o.parent is None and o is not root and o.type == "MESH" and o.hide_render: o.parent = root

OUT = "/home/claude/shiftbots/models/dicetower"
if os.environ.get("EXPORT", "1") == "1":
    rep = PX.export_root(root, f"{OUT}/crypt_dice_tower.stl")
    json.dump(rep, open(f"{OUT}/report_crypt.json", "w"), indent=1); print("export", rep)
if os.environ.get("RENDER", "1") == "1":
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=10 * M, location=mm(14, -64, 14))
    d20 = bpy.context.object; d20.data.materials.append(mat("d20", (0.35, 0.02, 0.6), 0.0, 0.25, vary=0.02))
    bv = d20.modifiers.new("b", "BEVEL"); bv.width = 0.008; bv.segments = 3
    box(mm(14, 14, 14), mm(-14, -74, 11), mat("d6", (0.85, 0.75, 0.55), 0.0, 0.3, vary=0.02), 0.002, rot=(0, 0, 20))
    studio(mm(0, -25, 60), mm(260, -420, 260), lens=70, res=(int(os.environ.get("RES", 1000)),) * 2,
           samples=int(os.environ.get("SPP", 48)), floor=(0.05, 0.05, 0.055), key=0.35)
    bpy.context.scene.render.filepath = "/home/claude/shiftbots/renders/crypt_dice_tower.png"
    bpy.ops.render.render(write_still=True); print("saved")
