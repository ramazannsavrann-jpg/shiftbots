"""Dungeon dressing set (28-32 mm). 1 mm = 0.01 units. FDM friendly: flat bases,
overhangs <= 45 deg, shallow engravings only."""
import sys, math, random
sys.path.insert(0, "/home/claude/shiftbots/models/fantasy"); sys.path.insert(0, "/home/claude/shiftbots/models/terrain")
sys.path.insert(0, "/home/claude/shiftbots/system")
import bpy
from pieces import mm, M, box, cyl, cut, cut_cyl, prism, _root, painted, groove_ring
from kit import mat, sphere

STONE = painted("dstone", (0.09, 0.088, 0.085), (0.035, 0.034, 0.032), 0.85, 25)
WOOD = painted("dwood", (0.11, 0.055, 0.022), (0.05, 0.025, 0.01), 0.7, 40)
IRON = painted("diron", (0.04, 0.04, 0.045), (0.11, 0.07, 0.04), 0.55, 50)
GOLD = mat("dgold", (1.0, 0.766, 0.336), 1.0, 0.3, vary=0.1)
RED = painted("dred", (0.3, 0.02, 0.02), (0.12, 0.01, 0.01), 0.8, 40)
FIRE = mat("dfire", (1.0, 0.35, 0.05), 0.0, 0.5, emit=(1.0, 0.35, 0.05), estr=6)
BOOK = [painted(f"bk{i}", c, tuple(x * 0.5 for x in c), 0.8, 40) for i, c in
        enumerate(((0.25, 0.04, 0.03), (0.04, 0.12, 0.06), (0.05, 0.06, 0.2), (0.25, 0.17, 0.05)))]


def throne(x=0, y=0, rz=0):
    objs = [box(mm(30, 28, 4), mm(0, 0, 2), STONE, 0.006), box(mm(26, 24, 3), mm(0, 0, 5.5), STONE, 0.006)]
    objs.append(box(mm(18, 16, 9), mm(0, -1, 7 + 4.5), STONE, 0.006))                  # seat block
    objs.append(box(mm(16, 14, 1.6), mm(0, -1.5, 16.6), RED, 0.006))                   # cushion
    back = box(mm(20, 5, 30), mm(0, 7.5, 7 + 15), STONE, 0.006)
    objs.append(back)
    objs.append(prism([(a * M, b * M) for a, b in [(-10, 0), (10, 0), (0, 8)]], 5 * M, mm(0, 7.5, 37), STONE, 0.004, rot=(0, 0, 90)))
    for sx in (-1, 1):
        objs.append(box(mm(4, 16, 13), mm(sx * 10, -1, 7 + 6.5), STONE, 0.006))          # armrests
        objs.append(sphere(2.6 * M, mm(sx * 10, -8, 7 + 13.5), GOLD))
        objs.append(cyl(1.6 * M, 8 * M, mm(sx * 9, 7.5, 37 + 4), STONE, "z", 24, 0.003, r2=0.3 * M))  # spires
    objs.append(box(mm(12, 1.6, 18), mm(0, 4.6, 7 + 15), RED, 0.004))                   # back banner
    objs.append(prism([(a * M, b * M) for a, b in [(-4, 0), (4, 0), (0, 5)]], 2 * M, mm(0, 4.4, 33), GOLD, 0.002, rot=(0, 0, 90)))
    return _root("d_throne", objs, x, y, 0, rz)


def altar(x=0, y=0, rz=0):
    objs = [box(mm(34, 22, 3), mm(0, 0, 1.5), STONE, 0.006)]
    body = box(mm(28, 16, 16), mm(0, 0, 3 + 8), STONE, 0.006)
    objs.append(body)
    for z in (8, 14):
        groove_ring(body, 28 * M, 16 * M, z * M, 0.8 * M, 0.7 * M)
    objs.append(box(mm(28, 16, 3), mm(0, 0, 19 + 1.5), STONE, 0.006, taper=(32 / 28, 20 / 16)))   # 45 deg top
    cut(body, mm(10, 1.4, 6), mm(0, -8, 3 + 6))                                          # rune panel
    objs.append(box(mm(5, 3, 1.2), mm(0, -8.2, 3 + 6), RED, 0.002, rot=(0, 45, 0)))
    for sx in (-1, 1):
        objs.append(cyl(1.8 * M, 7 * M, mm(sx * 11, 4, 21.5 + 3.5), mm and painted("cand", (0.6, 0.55, 0.45), (0.3, 0.27, 0.2), 0.7), "z", 24, 0.002))
        objs.append(cyl(0.9 * M, 2.2 * M, mm(sx * 11, 4, 28.3 + 1.1), FIRE, "z", 12, 0.001, r2=0.1 * M))
    objs.append(box(mm(10, 6, 1.6), mm(0, -1, 22.5), GOLD, 0.003))                       # open tome
    objs.append(cyl(3.2 * M, 1.4 * M, mm(4, 4, 22.5), GOLD, "z", 32, 0.002))              # chalice base
    objs.append(cyl(0.8 * M, 4 * M, mm(4, 4, 25.1), GOLD, "z", 16, 0.001))
    objs.append(cyl(1.0 * M, 3 * M, mm(4, 4, 28.5), GOLD, "z", 24, 0.002, r2=2.6 * M))    # cup widens up (45 deg)
    return _root("d_altar", objs, x, y, 0, rz)


def bookcase(x=0, y=0, rz=0):
    random.seed(5)
    W, D, H = 30, 10, 38
    objs = []
    frame = box(mm(W, D, H), mm(0, 0, H / 2), WOOD, 0.004)
    objs.append(frame)
    shelves = [2.5, 13, 23.5]
    for z0 in shelves:                                         # shelf openings (recesses 6.5 mm deep)
        cut(frame, mm(W - 4, 13, 9), mm(0, -D / 2 - 0.5 + 1, z0 + 4.5 + 0.01))
        xx = -W / 2 + 2.6
        while xx < W / 2 - 3:
            w = random.choice((1.8, 2.2, 2.6, 3.0)); h = random.uniform(6.5, 8.6)
            tilt = 0
            objs.append(box(mm(w - 0.2, 6.2, h), mm(xx + w / 2, 1.2, z0 + h / 2 + 0.02), random.choice(BOOK), 0.002))
            xx += w
    objs.append(box(mm(W + 2, D + 1, 2), mm(0, -0.5, H + 1), WOOD, 0.004))   # back stays flush (prints on its back)
    return _root("d_bookcase", objs, x, y, 0, rz)


def weapon_rack(x=0, y=0, rz=0):
    objs = [box(mm(34, 12, 3), mm(0, 0, 1.5), WOOD, 0.004)]
    for sx in (-1, 1):
        objs.append(box(mm(3, 4, 26), mm(sx * 15, 2, 3 + 13), WOOD, 0.003))
    objs.append(box(mm(33, 3, 3), mm(0, 2, 26), WOOD, 0.003))
    objs.append(box(mm(33, 6, 2), mm(0, 0.5, 4), WOOD, 0.003))
    # spear, sword, axe leaning (bottoms on the base, tops resting on the top bar)
    objs.append(cyl(0.8 * M, 28 * M, mm(-9, 0.4, 3 + 14), WOOD, "z", 12, 0.001))
    objs.append(cyl(1.4 * M, 5 * M, mm(-9, 0.4, 31 + 2.5), IRON, "z", 4, 0.001, r2=0.05 * M))
    objs.append(box(mm(1.6, 0.9, 20), mm(-1, 0.4, 3 + 6 + 10), IRON, 0.001))             # sword blade
    objs.append(box(mm(6, 1.6, 1.4), mm(-1, 0.4, 3 + 6), GOLD, 0.001))                   # guard
    objs.append(cyl(0.8 * M, 5 * M, mm(-1, 0.4, 3 + 3), WOOD, "z", 12, 0.001))
    objs.append(cyl(0.9 * M, 24 * M, mm(8, 0.4, 3 + 12), WOOD, "z", 12, 0.001))          # axe handle
    objs.append(prism([(a * M, b * M) for a, b in [(0, 0), (5.5, -3), (5.5, 3.5), (0, 2)]], 1.0 * M, mm(8, 0.4, 3 + 18), IRON, 0.001,
                      rot=(0, 0, 90)))
    objs.append(cyl(5 * M, 1.8 * M, mm(0, -0.6, 8.2), WOOD, "y", 32, 0.003))              # shield on the front
    objs.append(cyl(1.6 * M, 1.2 * M, mm(0, -1.8, 8.2), IRON, "y", 16, 0.001))
    return _root("d_weapon_rack", objs, x, y, 0, rz)


def brazier(x=0, y=0, rz=0):
    objs = [cyl(8 * M, 2.5 * M, mm(0, 0, 1.25), STONE, "z", 6, 0.004)]
    for k in range(3):
        a = math.radians(k * 120)
        leg = box(mm(2, 2, 14), mm(math.cos(a) * 3.2, math.sin(a) * 3.2, 2.5 + 7), IRON, 0.002, rot=(0, 0, k * 120))
        objs.append(leg)
    objs.append(cyl(2.0 * M, 3 * M, mm(0, 0, 2.5 + 1.5), IRON, "z", 16, 0.002))
    bowl = cyl(3.5 * M, 6 * M, mm(0, 0, 16.5 + 3), IRON, "z", 32, 0.002, r2=9.5 * M)    # 45 deg bowl
    cut_cyl(bowl, 7.6 * M, 3 * M, mm(0, 0, 22.5), "z")
    objs.append(bowl)
    for k in range(5):                                         # flames
        a = math.radians(k * 72 + 10)
        objs.append(cyl(2.4 * M, 7 * M, mm(math.cos(a) * 3, math.sin(a) * 3, 21 + 3.5), FIRE, "z", 12, 0.001, r2=0.2 * M))
    objs.append(cyl(3.0 * M, 10 * M, mm(0, 0, 21 + 5), FIRE, "z", 12, 0.001, r2=0.2 * M))
    return _root("d_brazier", objs, x, y, 0, rz)


def treasure(x=0, y=0, rz=0):
    random.seed(9)
    objs = [cyl(12 * M, 2 * M, mm(0, 0, 1), STONE, "z", 48, 0.004)]
    mound = sphere(1.0, (0, 0, 0), GOLD); mound.scale = (10 * M, 9 * M, 6 * M); mound.location = mm(0, 0, 2)
    objs.append(mound)
    for k in range(26):                                        # coins lying on the mound
        a = random.uniform(0, 2 * math.pi); r = random.uniform(0, 9)
        zz = 2 + 6 * math.sqrt(max(0, 1 - (r / 10) ** 2)) - 0.6
        objs.append(cyl(1.5 * M, 0.6 * M, mm(math.cos(a) * r, math.sin(a) * r * 0.9, zz), GOLD, "z", 16, 0.001))
    for (gx, gy, c) in ((3, -3, (0.6, 0.0, 0.05)), (-4, 2, (0.0, 0.25, 0.6)), (1, 4, (0.0, 0.5, 0.15))):
        gm = mat(f"gem{gx}", c, 0.0, 0.05, vary=0.02)
        r = math.hypot(gx, gy); zz = 2 + 6 * math.sqrt(max(0, 1 - (r / 10) ** 2))
        objs.append(cyl(1.8 * M, 2.2 * M, mm(gx, gy, zz), gm, "z", 6, 0.001, r2=0.6 * M))
    objs.append(cyl(1.6 * M, 6 * M, mm(-6, -5, 2 + 3), GOLD, "z", 24, 0.002, r2=2.6 * M))      # goblet
    return _root("d_treasure", objs, x, y, 0, rz)


def pillar(x=0, y=0, rz=0):
    objs = [box(mm(18, 18, 3), mm(0, 0, 1.5), STONE, 0.006), box(mm(14, 14, 3), mm(0, 0, 4.5), STONE, 0.006)]
    shaft = cyl(5.5 * M, 34 * M, mm(0, 0, 6 + 17), STONE, "z", 32, 0.004)
    for k in range(12):
        a = 2 * math.pi * k / 12
        cut(shaft, mm(1.0, 1.4, 30), mm(math.cos(a) * 5.5, math.sin(a) * 5.5, 6 + 17), rot=(0, 0, math.degrees(a)))
    objs.append(shaft)
    objs.append(box(mm(11, 11, 3), mm(0, 0, 39.7 + 1.5), STONE, 0.006, taper=(15 / 11, 15 / 11)))
    objs.append(box(mm(15, 15, 2), mm(0, 0, 42.6 + 1), STONE, 0.006))
    # torch sconce (45 deg arm) + flame
    arm = box(mm(1.8, 6, 1.8), mm(0, -6.6, 26), IRON, 0.001, rot=(-45, 0, 0))
    objs.append(arm)
    objs.append(cyl(1.0 * M, 7 * M, mm(0, -9.2, 27.2 + 3.0), WOOD, "z", 12, 0.001, r2=1.6 * M))
    objs.append(cyl(1.8 * M, 5 * M, mm(0, -9.2, 33.6 + 2.4), FIRE, "z", 12, 0.001, r2=0.2 * M))
    # broken rubble at the foot
    objs.append(box(mm(5, 4, 3), mm(7, -7, 3 + 1.5), STONE, 0.005, rot=(0, 0, 30)))
    return _root("d_pillar", objs, x, y, 0, rz)


PIECESD = [("throne", throne), ("altar", altar), ("bookcase", bookcase), ("weapon_rack", weapon_rack),
           ("brazier", brazier), ("treasure", treasure), ("pillar", pillar)]
