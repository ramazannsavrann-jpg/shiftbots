"""Ammo-crate deck box for 100 double-sleeved cards (commander). Body + telescoping lid, 2 parts, no supports."""
import sys, os, json
sys.path.insert(0, "/home/claude/shiftbots/models/terrain"); sys.path.insert(0, "/home/claude/shiftbots/system")
import bpy, math
import pieces as P
from pieces import groove_ring, mm, M, box, cyl, cut, OLIVE, DARKM, METAL, HAZY, HAZK, _attach
from kit import studio, mat
import printexport as PX

def clear():
    for o in list(bpy.data.objects):
        if o.type in ("MESH", "EMPTY"): bpy.data.objects.remove(o, do_unlink=True)

CW, CD, CH = 72.0, 78.0, 98.0        # cavity (x, y, z)
WALL, FLOOR = 3.5, 2.5
OW, OD = CW + 2 * WALL, CD + 2 * WALL # 79 x 85
H = FLOOR + CH                        # 100.5 body height
STEP_Z, LIDW, CLR = 78.0, 1.6, 0.25
SW, SD = OW - 2 * (LIDW + CLR), OD - 2 * (LIDW + CLR)

def body():
    objs = []
    low = box(mm(OW, OD, STEP_Z), mm(0, 0, STEP_Z / 2), OLIVE, 0.01)
    up = box(mm(SW, SD, H - STEP_Z + 1), mm(0, 0, STEP_Z - 1 + (H - STEP_Z + 1) / 2), OLIVE, 0.004)
    objs += [low, up]
    cav = mm(CW, CD, CH + 5)
    cut(low, cav, mm(0, 0, FLOOR + (CH + 5) / 2)); cut(up, cav, mm(0, 0, FLOOR + (CH + 5) / 2))
    cut(up, mm(30, OD + 4, 14), mm(0, 0, H))                                       # finger notch front/back
    # ribs and corner guards
    for sx in (-1, 1):
        for sy in (-1, 1):
            objs.append(box(mm(7, 7, STEP_Z), mm(sx * (OW / 2 - 2.5), sy * (OD / 2 - 2.5), STEP_Z / 2), DARKM, 0.006))
    for z in (14, 64):
        groove_ring(low, OW * M, OD * M, z * M, 1.4 * M, 0.9 * M)
    for sx in (-1, 1):
        cut(low, mm(3, 40, 12), mm(sx * OW / 2, 0, 44))                             # handle recesses
        objs.append(box(mm(2.6, 30, 4), mm(sx * (OW / 2 - 0.8), 0, 44), METAL, 0.002))
    objs.append(box(mm(40, 2.6, 7), mm(0, -OD / 2, 34), HAZK, 0.0005))
    for i in range(6):
        objs.append(box(mm(3, 3.0, 7.6), mm(-15 + i * 6, -OD / 2, 34), HAZY, 0.0004, rot=(0, 35, 0)))
    objs.append(box(mm(30, 2.6, 10), mm(0, -OD / 2, 52), DARKM, 0.002))             # stencil plate
    for sx in (-1, 1):
        objs.append(box(mm(8, 2.6, 10), mm(sx * 26, -OD / 2, 72), METAL, 0.002))    # latch keepers
    r = bpy.data.objects.new("deckbox_body", None); bpy.context.collection.objects.link(r)
    for o in objs: _attach(o, r)
    return r

def lid(flip=True):
    objs = []
    LH = H - STEP_Z + 3.0
    shell = box(mm(OW, OD, LH), mm(0, 0, LH / 2), OLIVE, 0.01)
    cut(shell, mm(SW + 2 * CLR, SD + 2 * CLR, LH), mm(0, 0, LH / 2 - 3.0))         # skirt cavity, 3 mm top plate
    objs.append(shell)
    for sx in (-1, 1):
        for sy in (-1, 1):
            objs.append(box(mm(7, 7, LH), mm(sx * (OW / 2 - 2.5), sy * (OD / 2 - 2.5), LH / 2), DARKM, 0.006))
    for i in range(3):
        cut(shell, mm(OW - 16, 3, 1.6), mm(0, -20 + i * 20, LH))                      # top grooves (flat top prints on bed)
    for sx in (-1, 1):
        objs.append(box(mm(8, 2.6, 12), mm(sx * 26, -OD / 2, 8), METAL, 0.002))     # latches
    objs.append(box(mm(24, 2.6, 6), mm(0, -OD / 2, 12), HAZY, 0.0005))
    r = bpy.data.objects.new("deckbox_lid", None); bpy.context.collection.objects.link(r)
    for o in objs: _attach(o, r)
    return r, LH

OUT = "/home/claude/shiftbots/models/deckbox"
rep = {}
if os.environ.get("EXPORT", "1") == "1":
    clear(); b = body(); rep["body"] = PX.export_root(b, f"{OUT}/deckbox_body.stl")
    clear(); l, LH = lid(); l.rotation_euler = (math.pi, 0, 0)
    rep["lid"] = PX.export_root(l, f"{OUT}/deckbox_lid_print_upside_down.stl")
    json.dump(rep, open(f"{OUT}/report.json", "w"), indent=1); print(rep)
if os.environ.get("RENDER", "1") == "1":
    clear()
    b1 = body(); b1.location = mm(-55, 0, 0)
    l1, LH = lid(); l1.location = mm(-55, 0, STEP_Z - 0.0 + 0)                       # closed: lid sits on step
    b2 = body(); b2.location = mm(55, 0, 0); b2.rotation_euler = (0, 0, math.radians(-20))
    cards = box(mm(70, 72, 92), mm(55, 0, FLOOR + 46), mat("cards", (0.05, 0.08, 0.25), 0.0, 0.35, vary=0.05), 0.002)
    cards.rotation_euler = (0, 0, math.radians(-20))
    l2, _ = lid(); l2.location = mm(120, -60, 0)
    studio(mm(25, -10, 45), mm(330, -520, 360), lens=70, res=(int(os.environ.get("RES", 1000)),) * 2,
           samples=int(os.environ.get("SPP", 48)), floor=(0.06, 0.062, 0.068), key=0.6)
    bpy.context.scene.render.filepath = "/home/claude/shiftbots/renders/deckbox.png"
    bpy.ops.render.render(write_still=True); print("saved")
