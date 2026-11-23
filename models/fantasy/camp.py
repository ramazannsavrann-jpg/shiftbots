"""Adventurers' camp scatter set (28-32 mm). 1 mm = 0.01 units. FDM friendly."""
import sys, math, random
sys.path.insert(0, "/home/claude/shiftbots/models/fantasy"); sys.path.insert(0, "/home/claude/shiftbots/models/terrain")
sys.path.insert(0, "/home/claude/shiftbots/system")
import bpy
from pieces import mm, M, box, cyl, cut, cut_cyl, prism, _root, painted
from kit import mat, sphere

CANVAS = painted("canvas", (0.45, 0.38, 0.25), (0.22, 0.18, 0.11), 0.9, 30)
CANVAS2 = painted("canvas2", (0.3, 0.06, 0.04), (0.14, 0.03, 0.02), 0.9, 30)
WOOD = painted("cwood", (0.11, 0.055, 0.022), (0.05, 0.025, 0.01), 0.7, 40)
EARTH = painted("cearth", (0.09, 0.07, 0.04), (0.04, 0.03, 0.018), 0.95, 30)
STONE = painted("cstone", (0.12, 0.115, 0.11), (0.05, 0.048, 0.045), 0.85, 25)
IRON = painted("ciron", (0.04, 0.04, 0.045), (0.11, 0.07, 0.04), 0.55, 50)
FIRE = mat("cfire", (1.0, 0.35, 0.05), 0.0, 0.5, emit=(1.0, 0.35, 0.05), estr=6)
WOOL = painted("wool", (0.12, 0.2, 0.3), (0.06, 0.1, 0.15), 0.9, 30)


def tent(x=0, y=0, rz=0, m=CANVAS, L=40, W=32, H=22):
    objs = [box(mm(W + 6, L + 8, 2), mm(0, 0, 1), EARTH, 0.008)]
    t = prism([(a * M, b * M) for a, b in [(-W / 2, 0), (W / 2, 0), (0, H)]], L * M, mm(0, 0, 2), m, 0.006, rot=(0, 0, 90))
    objs.append(t)
    # open door flap: dark triangular recess on the front + folded-back flap
    door = prism([(a * M, b * M) for a, b in [(-7, 0), (7, 0), (0, 14)]], 6 * M, mm(0, -L / 2 + 2, 2), m, 0.0, rot=(0, 0, 90))
    md = t.modifiers.new("door", "BOOLEAN"); md.object = door; md.operation = "DIFFERENCE"; door.hide_render = True; door.hide_viewport = True
    objs.append(prism([(a * M, b * M) for a, b in [(0, 0), (6, 0), (0, 13)]], 1.2 * M, mm(0, -L / 2 - 0.4, 2), m, 0.002, rot=(0, 0, 90)))
    # ridge pole ends, guy ropes as low ridges to stakes
    for sy in (-1, 1):
        objs.append(cyl(1.0 * M, 4 * M, mm(0, sy * (L / 2 + 1), 2 + H - 1), WOOD, "y", 12, 0.001))
        objs.append(box(mm(2.4, 2.4, 8), mm(0, sy * (L / 2 + 1.5), 2 + H - 5), WOOD, 0.002))       # front/back poles
    for sx in (-1, 1):
        for sy in (-1, 1):
            objs.append(cyl(0.9 * M, 4 * M, mm(sx * (W / 2 + 2), sy * (L / 2 - 2), 2 + 2), WOOD, "z", 8, 0.001))
    # seams on the canvas (surface grooves)
    for yy in (-L / 4, 0, L / 4):
        cut(t, mm(W, 0.8, H * 2), mm(0, yy, 2 + 0.6)) if False else None
    return _root("c_tent", objs, x, y, 0, rz)


def campfire(x=0, y=0, rz=0):
    objs = [cyl(13 * M, 2 * M, mm(0, 0, 1), EARTH, "z", 48, 0.006)]
    for k in range(10):
        a = 2 * math.pi * k / 10
        objs.append(box(mm(4.5, 3.5, 3.6), mm(math.cos(a) * 9.5, math.sin(a) * 9.5, 2 + 1.5), STONE, 0.01, rot=(0, 0, math.degrees(a))))
    for k in range(4):                                         # logs leaning in (<= 45 deg)
        a = math.radians(k * 90 + 20)
        lg = cyl(1.4 * M, 11 * M, (0, 0, 0), WOOD, "z", 12, 0.002)
        lg.rotation_euler = (0, math.radians(-40), a)
        lg.location = mm(math.cos(a) * 2.8, math.sin(a) * 2.8, 2 + 4)
        objs.append(lg)
    objs.append(cyl(4.5 * M, 9 * M, mm(0, 0, 2 + 4.5), FIRE, "z", 12, 0.001, r2=0.3 * M))
    for k in range(3):
        a = math.radians(k * 120)
        objs.append(cyl(2.2 * M, 6 * M, mm(math.cos(a) * 3, math.sin(a) * 3, 2 + 3), FIRE, "z", 10, 0.001, r2=0.2 * M))
    return _root("c_campfire", objs, x, y, 0, rz)


def cook_pot(x=0, y=0, rz=0):
    objs = [cyl(12 * M, 2 * M, mm(0, 0, 1), EARTH, "z", 48, 0.006)]
    top = mm(0, 0, 2 + 26)
    for k in range(3):                                         # tripod legs (<= 30 deg from vertical)
        a = math.radians(k * 120 + 30)
        lg = cyl(1.0 * M, 27 * M, (0, 0, 0), WOOD, "z", 10, 0.001)
        lg.rotation_euler = (0, math.radians(20), a + math.pi)
        lg.location = mm(math.cos(a) * 4.6, math.sin(a) * 4.6, 2 + 12.7)
        objs.append(lg)
    objs.append(cyl(0.4 * M, 12 * M, mm(0, 0, 2 + 18), IRON, "z", 8, 0.0))         # chain
    pot = cyl(4.0 * M, 7 * M, mm(0, 0, 2 + 9), IRON, "z", 32, 0.002, r2=5.5 * M)   # widens upward
    objs.append(pot)
    objs.append(cyl(3.6 * M, 3 * M, mm(0, 0, 2 + 4), IRON, "z", 24, 0.002))         # pot rests on embers
    objs.append(cyl(4.0 * M, 2.6 * M, mm(0, 0, 2 + 1.3), FIRE, "z", 16, 0.001))
    return _root("c_cook_pot", objs, x, y, 0, rz)


def bedrolls(x=0, y=0, rz=0):
    objs = [box(mm(30, 24, 1.6), mm(0, 0, 0.8), EARTH, 0.006)]
    for i, m in enumerate((WOOL, CANVAS2)):
        yy = -6 + i * 12
        objs.append(box(mm(22, 9, 2.2), mm(2, yy, 1.6 + 1.1), m, 0.01))
        roll = cyl(3.2 * M, 9 * M, mm(-10, yy, 1.6 + 2.6), m, "y", 24, 0.004)
        objs.append(roll)
        objs.append(box(mm(3, 9, 3.6), mm(-10, yy, 1.6 + 1.8), m, 0.004))           # fills under the roll (no overhang)
    objs.append(box(mm(6, 5, 4), mm(11, 0, 1.6 + 2), CANVAS, 0.012))                # pack
    return _root("c_bedrolls", objs, x, y, 0, rz)


def signpost(x=0, y=0, rz=0):
    objs = [cyl(9 * M, 2 * M, mm(0, 0, 1), EARTH, "z", 48, 0.006)]
    objs.append(box(mm(3.2, 3.2, 36), mm(0, 0, 2 + 18), WOOD, 0.003))
    for (z, a, d) in ((32, 20, 1), (26, -25, -1), (20, 60, 1)):
        arm = prism([(u * M, v * M) for u, v in [(0, 0), (13, 0), (16, 2.5), (13, 5), (0, 5)]], 1.6 * M, (0, 0, 0), WOOD, 0.002,
                    rot=(0, 0, 0))
        arm.rotation_euler = (0, 0, math.radians(a + (0 if d > 0 else 180)))
        arm.location = mm(0, 0, z - 2.5)
        objs.append(arm)
    objs.append(prism([(a * M, b * M) for a, b in [(-2, 0), (2, 0), (0, 2)]], 3.2 * M, mm(0, 0, 38), WOOD, 0.002))
    return _root("c_signpost", objs, x, y, 0, rz)


def log_seat(x=0, y=0, rz=0):
    objs = [box(mm(30, 12, 1.6), mm(0, 0, 0.8), EARTH, 0.006)]
    lg = cyl(4.5 * M, 26 * M, mm(0, 0, 1.6 + 3.6), WOOD, "x", 24, 0.004)
    objs.append(lg)
    objs.append(box(mm(26, 6, 3.6), mm(0, 0, 1.6 + 1.8), WOOD, 0.004))             # flat underside, no overhang
    for k in range(5):
        cut(lg, mm(0.6, 12, 12), mm(-10 + k * 5, 0, 1.6 + 3.6), rot=(0, 0, 0)) if False else None
    objs.append(cyl(3.0 * M, 0.8 * M, mm(13.2, 0, 1.6 + 3.6), painted("ring", (0.25, 0.15, 0.07), (0.15, 0.08, 0.03), 0.8, 40), "x", 24, 0.001))
    objs.append(box(mm(1.2, 1.6, 8), mm(-6, -3, 1.6 + 8 + 4), IRON, 0.001, rot=(0, 20, 0)) if False else box(mm(4, 3, 3), mm(8, -4.5, 1.6 + 1.5), STONE, 0.006))
    return _root("c_log_seat", objs, x, y, 0, rz)


def supply_cart(x=0, y=0, rz=0):
    objs = [box(mm(40, 26, 2), mm(0, 0, 1), EARTH, 0.006)]
    bed = box(mm(30, 18, 10), mm(-2, 0, 2 + 6 + 5), WOOD, 0.004)
    objs.append(bed)
    cut(bed, mm(26, 14, 10), mm(-2, 0, 2 + 6 + 7))
    for sy in (-1, 1):                                          # wheels standing on the ground
        w = cyl(7.5 * M, 2.4 * M, mm(-2, sy * 10.4, 2 + 7.5), WOOD, "y", 32, 0.003)
        objs.append(w)
        objs.append(cyl(1.8 * M, 3.4 * M, mm(-2, sy * 10.6, 2 + 7.5), IRON, "y", 16, 0.001))
    objs.append(box(mm(28, 14, 6.4), mm(-2, 0, 2 + 3.2), WOOD, 0.003))            # solid chassis under the bed (no overhang)
    objs.append(box(mm(15, 3, 2.4), mm(18.5, 0, 2 + 6.2), WOOD, 0.002, rot=(0, 40, 0)))      # tongue down to the ground (40 deg)
    objs.append(box(mm(3, 10, 2), mm(23.5, 0, 2 + 1.6), WOOD, 0.002))                         # cross bar resting on the ground
    # cargo: sacks + barrel
    objs.append(box(mm(9, 7, 6), mm(-8, -3, 9.8 + 3), CANVAS, 0.015))
    objs.append(box(mm(9, 7, 5), mm(-8, 4, 9.8 + 2.5), CANVAS, 0.015))
    objs.append(cyl(4 * M, 9 * M, mm(4, 0, 9.8 + 4.5), WOOD, "z", 24, 0.003))
    return _root("c_supply_cart", objs, x, y, 0, rz)


PIECESC = [("tent_canvas", lambda: tent()), ("tent_red", lambda: tent(m=CANVAS2, L=34, W=28, H=20)), ("campfire", campfire),
           ("cook_pot", cook_pot), ("bedrolls", bedrolls), ("signpost", signpost), ("log_seat", log_seat), ("supply_cart", supply_cart)]
