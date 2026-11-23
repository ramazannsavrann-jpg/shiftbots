"""Medieval village scatter set (28-32 mm). 1 mm = 0.01 units. FDM friendly."""
import sys, math, os
sys.path.insert(0, "/home/claude/shiftbots/models/terrain"); sys.path.insert(0, "/home/claude/shiftbots/system")
import bpy
import pieces as P
from pieces import mm, M, box, cyl, cut, cut_cyl, prism, _root, painted, groove_ring
from kit import mat

WOOD = painted("wood", (0.11, 0.055, 0.022), (0.05, 0.025, 0.01), 0.7, 40)
WOOD2 = painted("wood2", (0.16, 0.09, 0.04), (0.07, 0.04, 0.015), 0.7, 40)
STONE = painted("stone", (0.15, 0.145, 0.135), (0.07, 0.068, 0.064), 0.85, 25)
IRON = painted("iron", (0.05, 0.05, 0.055), (0.12, 0.09, 0.06), 0.55, 50)
GOLD = mat("goldc", (1.0, 0.766, 0.336), 1.0, 0.3, vary=0.08)
HAY = painted("hay", (0.36, 0.26, 0.08), (0.18, 0.12, 0.035), 0.9, 60)

def planks_box(w, d, h, z0=0, n=5, m=WOOD):
    """crate-style box with plank grooves on all sides."""
    b = box(mm(w, d, h), mm(0, 0, z0 + h / 2), m, 0.006)
    for i in range(1, n):
        z = z0 + i * h / n
        groove_ring(b, w * M, d * M, z * M, 0.7 * M, 0.7 * M)
    return b

def crate(x=0, y=0, rz=0, s=22):
    objs = [planks_box(s, s, s, n=4)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            objs.append(box(mm(3, 3, s), mm(sx * (s / 2 - 1), sy * (s / 2 - 1), s / 2), WOOD2, 0.004))
    for sy in (-1, 1):
        objs.append(box(mm(s * 1.25, 2.4, 3), mm(0, sy * (s / 2), s / 2), WOOD2, 0.003, rot=(0, 45, 0)))   # diagonal brace
    objs.append(box(mm(s - 2, s - 2, 1.4), mm(0, 0, s + 0.4), WOOD2, 0.003))
    return _root("f_crate", objs, x, y, 0, rz)

def barrel(x=0, y=0, rz=0, r=9, h=24):
    objs = []
    b = cyl(r * M, h * M, mm(0, 0, h / 2), WOOD, "z", 48, 0.006)
    objs.append(cyl((r + 1.2) * M, (h * 0.5) * M, mm(0, 0, h / 2), WOOD, "z", 48, 0.006))           # belly
    objs.append(b)
    for z in (3, h - 3):
        objs.append(cyl((r + 0.5) * M, 2 * M, mm(0, 0, z), IRON, "z", 48, 0.002))
    for z in (h * 0.32, h * 0.68):
        objs.append(cyl((r + 1.6) * M, 1.6 * M, mm(0, 0, z), IRON, "z", 48, 0.002))
    for k in range(16):
        a = 2 * math.pi * k / 16
        cut(b, mm(0.6, 3, h + 2), mm(math.cos(a) * r, math.sin(a) * r, h / 2), rot=(0, 0, math.degrees(a)))
    cut_cyl(b, (r - 1.4) * M, 2 * M, mm(0, 0, h), "z")
    return _root("f_barrel", objs, x, y, 0, rz)

def chest(x=0, y=0, rz=0):
    objs = []
    objs.append(planks_box(28, 18, 13, n=3))
    lidp = prism([(a * M, b * M) for a, b in [(-9, 0), (9, 0), (9, 3), (6, 6.5), (0, 8), (-6, 6.5), (-9, 3)]], 28 * M, mm(0, 0, 13), WOOD2, 0.006)
    objs.append(lidp)
    for xx in (-10, 0, 10):
        objs.append(box(mm(2.4, 19, 14), mm(xx, 0, 7), IRON, 0.002))
        objs.append(prism([(a * M, b * M) for a, b in [(-9.6, 0), (9.6, 0), (9.6, 3.2), (6.3, 6.9), (0, 8.5), (-6.3, 6.9), (-9.6, 3.2)]],
                          2.4 * M, mm(xx, 0, 13), IRON, 0.002))
    objs.append(box(mm(5, 2, 6), mm(0, -9.4, 12), GOLD, 0.002))
    return _root("f_chest", objs, x, y, 0, rz)

def table(x=0, y=0, rz=0):
    objs = [box(mm(44, 24, 3), mm(0, 0, 18.5), WOOD2, 0.006)]
    for i in range(1, 4):
        cut(objs[0], mm(0.7, 26, 2), mm(-22 + i * 11, 0, 20))
    for sx in (-1, 1):
        objs.append(box(mm(4, 18, 17), mm(sx * 17, 0, 8.5), WOOD, 0.004, taper=(0.8, 1)))     # trestle legs (solid, no bridging)
        objs.append(box(mm(6, 22, 2.5), mm(sx * 17, 0, 1.25), WOOD, 0.003))
    objs.append(box(mm(34, 3, 3), mm(0, 0, 9), WOOD, 0.003))
    objs.append(cyl(3 * M, 4 * M, mm(8, 4, 22), IRON, "z", 24, 0.001))                         # mug
    return _root("f_table", objs, x, y, 0, rz)

def bench(x=0, y=0, rz=0):
    objs = [box(mm(40, 9, 2.5), mm(0, 0, 10.75), WOOD2, 0.004)]
    for sx in (-1, 1):
        objs.append(box(mm(3, 8, 9.5), mm(sx * 15, 0, 4.75), WOOD, 0.003, taper=(0.8, 1)))
    return _root("f_bench", objs, x, y, 0, rz)

def well(x=0, y=0, rz=0):
    objs = []
    ring = cyl(15 * M, 14 * M, mm(0, 0, 7), STONE, "z", 48, 0.006)
    cut_cyl(ring, 11 * M, 20 * M, mm(0, 0, 10), "z")
    objs.append(ring)
    for k in range(12):
        a = 2 * math.pi * k / 12
        for z in (4.5, 9.5):
            cut(ring, mm(0.8, 6, 0.8), mm(math.cos(a + (0.26 if z > 5 else 0)) * 15, math.sin(a + (0.26 if z > 5 else 0)) * 15, z),
                rot=(0, 0, math.degrees(a)))
        cut(ring, mm(8, 2, 0.8), mm(0, 0, 7), rot=(0, 0, math.degrees(a)))
    objs.append(cyl(12.5 * M, 4 * M, mm(0, 0, 2), STONE, "z", 48, 0.004))                       # solid bottom / water level
    objs.append(cyl(11 * M, 0.6 * M, mm(0, 0, 4.2), mat("water", (0.02, 0.06, 0.08), 0, 0.05, vary=0), "z", 48, 0.0))
    for sx in (-1, 1):                                    # plank gable walls carry the roof (no unsupported overhang)
        gw = box(mm(3, 20, 28.6), mm(sx * 13, 0, 13 + 14.3), WOOD, 0.003, taper=(1, 0.9))
        for zz in (19, 25, 31, 37):
            cut(gw, mm(1.2, 22, 0.6), mm(sx * 14.5, 0, zz))
        objs.append(gw)
    objs.append(prism([(a * M, b * M) for a, b in [(-13, 0), (13, 0), (0, 12)]], 34 * M, mm(0, 0, 41.4), WOOD2, 0.006))
    objs.append(cyl(1.4 * M, 26 * M, mm(0, 0, 33), WOOD, "x", 16, 0.001))
    objs.append(cyl(0.7 * M, 5 * M, mm(0, 0, 30.8), WOOD, "z", 12, 0.0))                          # rope
    objs.append(cyl(3 * M, 4 * M, mm(0, 0, 26.6), WOOD2, "z", 16, 0.001))                         # bucket
    return _root("f_well", objs, x, y, 0, rz)

def fence(x=0, y=0, rz=0, L=50):
    objs = [box(mm(L, 8, 2), mm(0, 0, 1), WOOD, 0.003)]
    n = 6
    for i in range(n):
        xx = -L / 2 + 4 + i * (L - 8) / (n - 1)
        objs.append(box(mm(3, 3, 22), mm(xx, 0, 12), WOOD, 0.003))
        objs.append(prism([(a * M, b * M) for a, b in [(-1.5, 0), (1.5, 0), (0, 2)]], 3 * M, mm(xx, 0, 22.6), WOOD, 0.001, rot=(0, 0, 90)))
    for z in (8, 17):
        objs.append(box(mm(L - 4, 2, 3), mm(0, -2.2, z), WOOD2, 0.002))
    return _root("f_fence", objs, x, y, 0, rz)

def ruin_wall(x=0, y=0, rz=0):
    import random
    random.seed(7)
    objs = [box(mm(60, 14, 3), mm(0, 0, 1.5), STONE, 0.004)]
    heights = [36, 31, 27, 20, 14, 9]
    for col, hh in enumerate(heights):                     # mortar core behind the stones
        objs.append(box(mm(10, 7, hh - 1), mm(-25 + col * 10, 0, 3 + (hh - 1) / 2), STONE, 0.004))
    for row in range(10):
        z = 3 + row * 4 + 2
        xx = -27 + (3 if row % 2 else 0)
        while xx < 27:
            w = random.choice((7, 8, 9, 10))
            w = min(w, 27 - xx)
            if w < 3: break
            col = int((xx + 30) // 10)
            if z < 3 + heights[min(col, 5)]:
                objs.append(box(mm(w - 0.6, 10 + random.uniform(-0.8, 0.8), 4.3), mm(xx + w / 2, random.uniform(-0.6, 0.6), z), STONE, 0.006,
                                rot=(random.uniform(-3, 3), 0, random.uniform(-4, 4))))
            xx += w
    for k in range(5):
        objs.append(box(mm(5, 4, 3), mm(-24 + k * 11 + random.uniform(-2, 2), -6 + random.uniform(-1, 1), 4.5), STONE, 0.005,
                        rot=(0, 0, random.uniform(-30, 30))))
    return _root("f_ruin_wall", objs, x, y, 0, rz)

def hay_bales(x=0, y=0, rz=0):
    objs = []
    for (bx, by, bz) in ((-7, 0, 0), (7, 0, 0), (0, 0, 10)):
        b = box(mm(13, 20, 10), mm(bx, by, bz + 5), HAY, 0.012)
        for yy in (-5, 5):
            objs.append(box(mm(13.6, 1.0, 10.6), mm(bx, yy, bz + 5), WOOD, 0.002))
        objs.append(b)
    return _root("f_hay", objs, x, y, 0, rz)

PIECESF = [("crate", crate), ("barrel", barrel), ("chest", chest), ("table", table), ("bench", bench),
           ("well", well), ("fence", fence), ("ruined_wall", ruin_wall), ("hay_bales", hay_bales)]
