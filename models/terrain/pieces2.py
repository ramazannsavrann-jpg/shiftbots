"""Sci-Fi Outpost Vol.2: modular walls, cargo container, comms tower, bunker, fuel tank. 1 mm = 0.01 units."""
import sys, math, os
sys.path.insert(0, "/home/claude/shiftbots/models/terrain")
import bpy
import pieces as P
from pieces import (groove_ring, mm, M, box, cyl, cut, cut_cyl, prism, OLIVE, DARKM, METAL, HAZY, HAZK, RUST, GLOW, CONC, _root, _attach)

def _bolts(objs, xs, zs, y, m=METAL, axis="y"):
    for x in xs:
        for z in zs:
            objs.append(cyl(1.3 * M, 2.4 * M, mm(x, y, z), m, axis, 6, 0.0003))

def wall(kind="straight", x=0, y=0, rz=0, L=75, H=45):
    objs = []
    objs.append(box(mm(L, 22, 3), mm(0, 0, 1.5), DARKM, 0.006))                    # foot
    w = box(mm(L - 8, 8, H), mm(0, 0, 3 + H / 2), CONC, 0.008)
    objs.append(w)
    for sx in (-1, 1):
        objs.append(box(mm(8, 12, H + 3), mm(sx * (L / 2 - 4), 0, 3 + (H + 3) / 2), DARKM, 0.008))
        objs.append(box(mm(10, 16, 3), mm(sx * (L / 2 - 4), 0, 3 + H + 3), DARKM, 0.006, taper=(0.8, 0.8)))
        objs.append(box(mm(6, 4, 30), mm(sx * (L / 2 - 4), -7, 3 + 15), DARKM, 0.004, taper=(1, 0.3)))   # buttress
    groove_ring(w, (L - 8) * M, 8 * M, (3 + H * 0.62) * M, 1.2 * M, 0.8 * M)
    if kind == "door":
        cut(w, mm(24, 12, 26), mm(0, 0, 3 + 13))
        cut(w, mm(17, 12, 17), mm(0, 0, 3 + 26), rot=(0, 45, 0))
        objs.append(box(mm(26, 4, 3), mm(0, -4, 3 + 1.5), METAL, 0.002))
        objs.append(box(mm(30, 2.6, 4), mm(0, -4, 3 + 36), HAZK, 0.0005))
        for i in range(5):
            objs.append(box(mm(2.6, 3.0, 4.4), mm(-11 + i * 5.5, -4, 3 + 36), HAZY, 0.0004, rot=(0, 35, 0)))
    elif kind == "window":
        cut(w, mm(40, 12, 6), mm(0, 0, 3 + H * 0.78))
        for i in range(4):
            objs.append(box(mm(1.6, 8, 6.2), mm(-15 + i * 10, 0, 3 + H * 0.78), METAL, 0.0004))
        for i in range(3):
            cut(w, mm(30, 1.2, 1.2), mm(0, -4, 3 + 8 + i * 4))
    else:
        for xx in (-(L - 8) / 4, (L - 8) / 4):
            cut(w, mm((L - 8) / 2 - 8, 1.6, H * 0.45), mm(xx, -4, 3 + H * 0.3))
        objs.append(box(mm(14, 2.6, 4), mm(L / 2 - 20, -4, 3 + H * 0.82), GLOW, 0.0005))
    _bolts(objs, (-(L / 2 - 4), L / 2 - 4), (10, 3 + H - 6), -6)
    return _root(f"wall_{kind}", objs, x, y, 0, rz)

def corner_pillar(x=0, y=0, rz=0, H=48):
    objs = [box(mm(24, 24, 3), mm(0, 0, 1.5), DARKM, 0.006),
            box(mm(18, 18, H + 0.6), mm(0, 0, 2.7 + H / 2), DARKM, 0.008),
            box(mm(22, 22, 4), mm(0, 0, 3 + H + 2), DARKM, 0.006, taper=(0.8, 0.8))]
    for ang in range(4):
        objs.append(box(mm(12, 2.6, 6), mm(0, -9, 3 + H * 0.7), HAZY, 0.0005, rot=(0, 0, 0)))
    objs.append(box(mm(8, 2.6, 4), mm(0, -9, 3 + H * 0.85), GLOW, 0.0005))
    _bolts(objs, (-6, 6), (8, H - 4), -9)
    return _root("corner_pillar", objs, x, y, 0, rz)

def cargo_container(x=0, y=0, rz=0, L=64, W=26, H=28):
    objs = []
    c = box(mm(L, W, H), mm(0, 0, H / 2), RUST, 0.006)
    objs.append(c)
    n = int((L - 10) / 3.2)
    for i in range(n):
        xx = -L / 2 + 5 + i * 3.2
        for sy in (-1, 1):
            cut(c, mm(1.4, 1.2, H - 6), mm(xx, sy * W / 2, H / 2))
    for sx in (-1, 1):
        for sy in (-1, 1):
            for zz in (0, H):
                objs.append(box(mm(4, 4, 4), mm(sx * (L / 2 - 1.5), sy * (W / 2 - 1.5), max(2, min(zz, H - 2))), DARKM, 0.004))
    for sx in (-1, 1):
        objs.append(box(mm(1.6, W - 6, H - 6), mm(sx * L / 2, 0, H / 2), RUST, 0.004))
    for yy in (-5, 5):
        objs.append(box(mm(2.4, 1.6, H - 6), mm(L / 2 + 0.6, yy, H / 2), METAL, 0.001))
    objs.append(box(mm(16, 2.4, 6), mm(-L / 4, -W / 2, H * 0.62), HAZY, 0.0005))
    cut(c, mm(L - 8, W - 8, 1.6), mm(0, 0, H))
    return _root("cargo_container", objs, x, y, 0, rz)

def comms_tower(x=0, y=0, rz=0):
    objs = [box(mm(34, 34, 10), mm(0, 0, 5), DARKM, 0.008, taper=(0.85, 0.85))]
    for i in range(4):
        groove_ring(objs[0], 34 * M * (1 - 0.15 * (3 + i * 2) / 10), 34 * M * (1 - 0.15 * (3 + i * 2) / 10), (3 + i * 2) * M, 1.0 * M, 0.7 * M)
    objs.append(cyl(5 * M, 72 * M, mm(0, 0, 10 + 36), METAL, "z", 32, 0.002))
    for z in (24, 44, 64):
        objs.append(cyl(7 * M, 3 * M, mm(0, 0, z), DARKM, "z", 32, 0.002))
    objs.append(box(mm(30, 3, 3), mm(0, 0, 70), DARKM, 0.002))
    for sx in (-1, 1):
        objs.append(cyl(1.2 * M, 14 * M, mm(sx * 14, 0, 77), METAL, "z", 12, 0.0005))
    # dish: cone tilted 40 deg (support free), attached to mast
    objs.append(box(mm(4, 14, 4), mm(0, -8, 50), DARKM, 0.002))                       # arm
    objs.append(cyl(3 * M, 9 * M, mm(0, -15, 50 + 2 + 4.5), OLIVE, "z", 48, 0.003, r2=12 * M))  # dish, 45 deg, faces up
    dish = objs[-1]
    inner = cyl(1.0 * M, 8.0 * M, mm(0, -15, 50 + 2 + 9 - 4.0 + 0.3), DARKM, "z", 48, 0.0, r2=10.6 * M)   # bowl, 1.5 mm wall
    inner.hide_render = True; inner.hide_viewport = True
    md = dish.modifiers.new("bowl", "BOOLEAN"); md.object = inner; md.operation = "DIFFERENCE"; md.solver = "EXACT"
    with bpy.context.temp_override(object=dish):
        for nm in ("bevel", "wn"):
            if nm in dish.modifiers: bpy.ops.object.modifier_move_to_index(modifier=nm, index=len(dish.modifiers) - 1)
    objs.append(cyl(0.8 * M, 12 * M, mm(0, -15, 58.6), METAL, "z", 12, 0.0003))
    objs.append(sphere_glow := cyl(2.4 * M, 3 * M, mm(0, 0, 83.5), GLOW, "z", 24, 0.0008))
    objs.append(box(mm(12, 2.6, 5), mm(0, -17 + 1.2, 5), HAZY, 0.0005))
    return _root("comms_tower", objs, x, y, 0, rz)

def bunker(x=0, y=0, rz=0):
    objs = []
    pts = [(math.cos(math.radians(22.5 + k * 45)) * 27, math.sin(math.radians(22.5 + k * 45)) * 27) for k in range(8)]
    import bmesh
    b = box(mm(48, 48, 18), mm(0, 0, 9), CONC, 0.01, taper=(0.86, 0.86))
    objs.append(b)
    for (cx, cy, sx_, sy_) in ((0, -24, 30, 12), (0, 24, 30, 12), (-24, 0, 12, 30), (24, 0, 12, 30)):
        cut(b, mm(sx_, sy_, 4.5), mm(cx, cy, 12.5))                # firing slits (recessed, do not cut through)
    objs.append(box(mm(44, 44, 4), mm(0, 0, 19.8), CONC, 0.008, taper=(0.8, 0.8)))   # roof slab
    objs.append(box(mm(12, 12, 6), mm(8, 6, 23.5), DARKM, 0.004, taper=(0.8, 0.8)))    # hatch
    objs.append(cyl(2 * M, 10 * M, mm(-10, 8, 26), METAL, "z", 16, 0.001))
    cut(b, mm(14, 10, 12), mm(0, 24, 6))                         # rear door
    objs.append(box(mm(20, 3, 3), mm(0, -23.5, 1.5), HAZK, 0.0005))
    for i in range(4):
        objs.append(box(mm(2.4, 3.4, 3.4), mm(-7 + i * 4.6, -23.5, 1.5), HAZY, 0.0004, rot=(0, 35, 0)))
    return _root("bunker", objs, x, y, 0, rz)

def fuel_tank(x=0, y=0, rz=0):
    objs = [box(mm(30, 30, 4), mm(0, 0, 2), DARKM, 0.006)]
    t = cyl(12 * M, 40 * M, mm(0, 0, 4 + 20), OLIVE, "z", 48, 0.006)
    objs.append(t)
    objs.append(cyl(12 * M, 6 * M, mm(0, 0, 44 + 3), OLIVE, "z", 48, 0.006, r2=7 * M))
    for z in (12, 24, 36):
        objs.append(cyl(12.6 * M, 1.6 * M, mm(0, 0, z), DARKM, "z", 48, 0.002))
    for i in range(9):
        objs.append(box(mm(5, 1.6, 0.9), mm(0, -12.4, 8 + i * 4), METAL, 0.0003))      # ladder rungs
    for sx in (-1, 1):
        objs.append(box(mm(0.9, 1.8, 38), mm(sx * 2.6, -12.4, 25), METAL, 0.0003))
    objs.append(cyl(1.8 * M, 22 * M, mm(13, 6, 15), RUST, "z", 16, 0.001))
    objs.append(box(mm(8, 2.6, 5), mm(5, -11.5, 30), HAZY, 0.0005, rot=(0, 0, 25)))
    objs.append(cyl(2.2 * M, 4 * M, mm(0, 0, 51.5), METAL, "z", 16, 0.001))
    return _root("fuel_tank", objs, x, y, 0, rz)

PIECES2 = [
    ("wall_straight", lambda: wall("straight")),
    ("wall_door", lambda: wall("door")),
    ("wall_window", lambda: wall("window")),
    ("corner_pillar", lambda: corner_pillar()),
    ("cargo_container", lambda: cargo_container()),
    ("comms_tower", lambda: comms_tower()),
    ("bunker", lambda: bunker()),
    ("fuel_tank", lambda: fuel_tank()),
]
