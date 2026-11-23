"""Sci-Fi Outpost dice tower: one-piece, support-free FDM print. 1 mm = 0.01 units."""
import sys, os, math, json
sys.path.insert(0, "/home/claude/shiftbots/models/terrain"); sys.path.insert(0, "/home/claude/shiftbots/system")
import bpy
import pieces as P
from pieces import groove_ring, mm, M, box, cyl, cut, prism, OLIVE, DARKM, METAL, HAZY, HAZK, RUST, GLOW, _attach
from kit import studio, mat
import printexport as PX

for o in list(bpy.data.objects):
    if o.type in ("MESH", "EMPTY"): bpy.data.objects.remove(o, do_unlink=True)

W, D, H, T = 66, 66, 150, 3.0          # tower outer, wall
TL = 78                                # tray length (front, -y)
objs = []
# ---- tower shell
shell = box(mm(W, D, H), mm(0, 0, H / 2), OLIVE, 0.012)
inner = cut(shell, mm(W - 2 * T, D - 2 * T, H), mm(0, 0, H / 2 + 6))          # open top, 6 mm floor... floor from cut bottom
# exit opening (front, pointed top to avoid bridging)
cut(shell, mm(46, 10, 34), mm(0, -D / 2, 6 + 17))
cut(shell, mm(32.5, 10, 32.5), mm(0, -D / 2, 6 + 34), rot=(0, 45, 0))
objs.append(shell)
# ---- internal ramps (45 deg, alternate), width overlaps side walls
def ramp(zc, toward_front, L=52):
    a = 45 if toward_front else -45
    yc = 12 if toward_front else -12          # high end overlaps the far wall, 24 mm gap at the low end
    return box(mm(W - T, L, 3), mm(0, yc, zc), DARKM, 0.0, rot=(a, 0, 0))
for z, f in ((128, True), (88, False), (50, True)):
    objs.append(ramp(z, f))
objs.append(prism([(y * M, z * M) for y, z in [(-30, 5), (30, 5), (30, 22), (-30, 7)]], (W - T) * M, (0, 0, 0), DARKM, 0.0))
# ---- tray
tray = box(mm(W, TL, 4), mm(0, -D / 2 - TL / 2 + 2, 2), DARKM, 0.008)
objs.append(tray)
for sx in (-1, 1):
    objs.append(box(mm(3, TL, 14), mm(sx * (W / 2 - 1.5), -D / 2 - TL / 2 + 2, 7), OLIVE, 0.006))
objs.append(box(mm(W, 3, 14), mm(0, -D / 2 - TL + 3.5, 7), OLIVE, 0.006, taper=(1, 1)))
for i in range(6):
    objs.append(box(mm(W - 10, 1.0, 0.8), mm(0, -D / 2 - 10 - i * 11, 4.2), METAL, 0.0004))
# ---- exterior detailing
for sx in (-1, 1):
    for sy in (-1, 1):
        objs.append(box(mm(8, 8, H + 2), mm(sx * (W / 2 - 2), sy * (D / 2 - 2), H / 2 + 1), DARKM, 0.008))
        objs.append(box(mm(10, 10, 4), mm(sx * (W / 2 - 2), sy * (D / 2 - 2), H + 3), DARKM, 0.006, taper=(0.8, 0.8)))
for z in (48, 100):
    groove_ring(shell, W * M, D * M, z * M, 1.4 * M, 0.9 * M)                     # horizontal panel lines
for ang in (0, 90, 180, 270):                                                    # recessed panels
    import mathutils
    for zc, hh in ((74, 40), (126, 38)):
        v = mathutils.Matrix.Rotation(math.radians(ang), 3, "Z") @ mathutils.Vector((0, -D / 2, 0))
        cut(shell, mm(*((44, 1.6, hh) if ang in (0, 180) else (1.6, 44, hh))), mm(v.x, v.y, zc))
for k, face in enumerate(("front", "left", "right", "back")):
    rz = {"front": 0, "left": -90, "right": 90, "back": 180}[face]
    grp = []
    if face != "front":
        for i in range(5):
            grp.append(box(mm(26, 2.6, 2.2), mm(0, -D / 2, 66 + i * 5.5), DARKM, 0.0006))
        grp.append(box(mm(30, 2.6, 6), mm(0, -D / 2, 116), HAZK, 0.0006))
        for i in range(5):
            grp.append(box(mm(3, 2.6, 6.6), mm(-11 + i * 5.5, -D / 2, 116), HAZY, 0.0004, rot=(0, 35, 0)))
    else:
        grp.append(box(mm(30, 2.6, 6), mm(0, -D / 2, 116), HAZK, 0.0006))
        for i in range(5):
            grp.append(box(mm(3, 2.6, 6.6), mm(-11 + i * 5.5, -D / 2, 116), HAZY, 0.0004, rot=(0, 35, 0)))
        grp.append(box(mm(16, 2.6, 4), mm(0, -D / 2, 132), GLOW, 0.0006))
        grp.append(box(mm(40, 2.6, 3), mm(0, -D / 2, 52), METAL, 0.0006))
    for sx in (-1, 1):
        for z in (20, 80, 140):
            grp.append(cyl(1.5 * M, 2.8 * M, mm(sx * 22, -D / 2, z), METAL, "y", 6, 0.0003))
    g = bpy.data.objects.new(f"face_{face}", None); bpy.context.collection.objects.link(g)
    for o in grp: o.parent = g
    g.rotation_euler = (0, 0, math.radians(rz))
    objs.append(g)
# side pipes (attached, vertical) on right side
for k in range(2):
    objs.append(cyl(2.6 * M, 120 * M, mm(W / 2 + 1.5, -12 + k * 8, 70), METAL, "z", 24, 0.002))
    for z in (20, 70, 120):
        objs.append(box(mm(5, 8, 3), mm(W / 2 + 0.5, -12 + k * 8, z), DARKM, 0.002))

root = bpy.data.objects.new("dicetower", None); bpy.context.collection.objects.link(root)
for o in objs:
    if o.parent is None: _attach(o, root)
for o in list(bpy.data.objects):
    if o.parent is None and o is not root and o.type == "MESH" and o.hide_render:
        o.parent = root

OUT = "/home/claude/shiftbots/models/dicetower"
if os.environ.get("EXPORT", "1") == "1":
    rep = PX.export_root(root, f"{OUT}/scifi_dice_tower.stl")
    json.dump(rep, open(f"{OUT}/report.json", "w"), indent=1); print("export", rep)
if os.environ.get("RENDER", "1") == "1":
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=10 * M, location=mm(16, -62, 13))
    d20 = bpy.context.object; d20.data.materials.append(mat("d20", (0.6, 0.02, 0.02), 0.0, 0.25, vary=0.02))
    bv = d20.modifiers.new("b", "BEVEL"); bv.width = 0.008; bv.segments = 3
    box(mm(14, 14, 14), mm(-14, -70, 11), mat("d6", (0.9, 0.85, 0.75), 0.0, 0.3, vary=0.02), 0.002, rot=(0, 0, 20))
    studio(mm(0, -25, 60), mm(260, -420, 260), lens=70, res=(int(os.environ.get("RES", 1100)),) * 2,
           samples=int(os.environ.get("SPP", 64)), floor=(0.06, 0.062, 0.068), key=0.6)
    bpy.context.scene.render.filepath = "/home/claude/shiftbots/renders/dice_tower.png"
    bpy.ops.render.render(write_still=True); print("saved")
