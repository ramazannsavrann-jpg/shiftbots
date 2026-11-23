"""Sci-Fi Outpost terrain set (28-32 mm tabletop scale). 1 mm = 0.01 units."""
import sys, math, os
sys.path.insert(0, "/home/claude/shiftbots/system")
import bpy
from mathutils import Vector
from kit import groove_ring, reset, mat, studio, box, cyl, cut, cut_cyl, prism, sphere

reset()
M = 0.01
def painted(name, c1, c2, rough, scale=55, metal=0.0):
    m = mat(name, c1, metal, rough, vary=0.18)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 8
    n.inputs["Roughness"].default_value = 0.65
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    mix = tuple(c1[i] * 0.55 + c2[i] * 0.45 for i in range(3))
    ramp.color_ramp.elements[0].position = 0.25; ramp.color_ramp.elements[0].color = (*mix, 1)
    ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (*c1, 1)
    nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m
OLIVE_ = mat("olive", (0.09, 0.1, 0.06), 0.0, 0.55, vary=0.15)
OLIVE = painted("olivew", (0.075, 0.085, 0.045), (0.035, 0.032, 0.025), 0.6)
METAL = mat("metal", (0.55, 0.56, 0.58), 1.0, 0.42, vary=0.15)
DARKM = painted("darkm", (0.04, 0.043, 0.048), (0.02, 0.02, 0.02), 0.5, 70)
HAZY = painted("hazy", (0.62, 0.4, 0.02), (0.15, 0.1, 0.03), 0.5, 40)
HAZK = mat("hazard_k", (0.02, 0.02, 0.02), 0.0, 0.5, vary=0.1)
RUST = painted("rustw", (0.2, 0.065, 0.02), (0.06, 0.03, 0.015), 0.8, 70)
CONC = painted("concw", (0.2, 0.195, 0.185), (0.09, 0.085, 0.08), 0.85, 30)
GLOW = mat("glow", (0.2, 1, 0.5), 0, 0.3, emit=(0.2, 1.0, 0.45), estr=10, vary=0)

def _attach(o, root):
    o.parent = root
    for md in o.modifiers:
        if md.type == 'BOOLEAN' and md.object:
            md.object.parent = root

def mm(*v): return tuple(x * M for x in v)

# ---------------- ground tile (concrete slabs + grate)
tile = box(mm(150, 100, 4), mm(0, 0, 2), CONC, 0.01)
for x in (-25, 25):
    cut(tile, mm(1.2, 110, 3), mm(x, 0, 4))
cut(tile, mm(160, 1.2, 3), mm(0, 10, 4))
for i in range(9):
    cut(tile, mm(2, 26, 3), mm(48 + i * 3.4, -28, 4))
box(mm(34, 30, 1.2), mm(61.6, -28, 1.8), DARKM, 0.002)

# ---------------- barricade wall (60 x 12 x 30)
def barricade(x, y, rz, L=60):
    import mathutils
    objs = []
    w = prism([(a * M, b * M) for a, b in [(-6, 0), (6, 0), (6, 26), (2, 30), (-4, 30), (-7, 22)]], L * M, mm(0, 0, 4), OLIVE, 0.008)
    objs.append(w)
    for zz in (12, 22):
        cut(w, mm(70, 2.0, 1.2), mm(0, -6.5 - (zz - 12) * 0.03, 4 + zz))
    for xx in ((-15, 15) if L > 40 else (0,)):
        cut(w, mm(1.2, 2.4, 40), mm(xx, -6.6, 20)); cut(w, mm(1.2, 2.0, 40), mm(xx, 6.0, 20))
    for i in range(4):
        cut(w, mm(10, 3, 1.2), mm(0, -7, 4 + 5 + i * 2.2))
    for sx in (-1, 1):
        objs.append(box(mm(8, 16, 30), mm(sx * (L / 2 + 1), 0, 19), DARKM, 0.006, taper=(0.8, 0.7)))
        for zz in (10, 26):
            objs.append(cyl(1.3 * M, 1.0 * M, mm(sx * (L / 2 + 1), -(8 - 2.4 * zz / 30) - 0.3, 4 + zz), METAL, "y", 6, 0.0005))
    objs.append(box(mm(L - 10, 0.8, 5), mm(0, -6.9, 4 + 17), HAZK, 0.0008))
    for i in range(int((L - 14) / 5.5) + 1):
        objs.append(box(mm(2.6, 0.9, 5.4), mm(-(L - 16) / 2 + i * 5.5, -7.0, 4 + 17), HAZY, 0.0005, rot=(0, 35, 0)))
    objs.append(box(mm(6, 1, 2), mm(min(18, L / 2 - 6), -5.8, 30), GLOW, 0.0008))
    root = bpy.data.objects.new("barricade", None); bpy.context.collection.objects.link(root)
    for o in objs: _attach(o, root)
    root.location = mm(x, y, 0); root.rotation_euler = (0, 0, math.radians(rz))
    return root

def crate(x, y, z, rz, s=25):
    h = s / 2; objs = []
    c = box(mm(s, s, s), mm(0, 0, h), OLIVE, 0.01)
    objs.append(c)
    for ax in range(3):
        for sgn in (-1, 1):
            if ax == 0: cut(c, mm(3.0, s - 6, s - 6), mm(sgn * h, 0, h))
            if ax == 1: cut(c, mm(s - 6, 3.0, s - 6), mm(0, sgn * h, h))
            if ax == 2 and sgn > 0: cut(c, mm(s - 6, s - 6, 3.0), mm(0, 0, s))
    for sx in (-1, 1):
        for sy in (-1, 1):
            objs.append(box(mm(4.5, 4.5, s), mm(sx * (h - 1.6), sy * (h - 1.6), h), DARKM, 0.006))
    objs.append(box(mm(8, 2.4, 2.4), mm(0, -h + 0.9, s * 0.72), METAL, 0.002))
    objs.append(box(mm(9, 0.6, 3), mm(-4, -h + 1.6, s * 0.4), HAZY, 0.0008))
    for i in range(3):
        objs.append(box(mm(1.2, 0.6, 5), mm(2 + i * 2, -h + 1.6, s * 0.4), HAZK, 0.0005))
    root = bpy.data.objects.new("crate", None); bpy.context.collection.objects.link(root)
    for o in objs: _attach(o, root)
    root.location = mm(x, y, z); root.rotation_euler = (0, 0, math.radians(rz))
    return root

def barrel(x, y, z, m=OLIVE):
    objs = []
    b = cyl(9 * M, 26 * M, mm(0, 0, 13), m, "z", 48, 0.01)
    objs.append(b)
    for zz in (4, 13, 22):
        objs.append(cyl(9.5 * M, 1.6 * M, mm(0, 0, zz), DARKM, "z", 48, 0.003))
    cut_cyl(b, 7.2 * M, 2 * M, mm(0, 0, 26.4), "z")
    objs.append(cyl(1.8 * M, 1.6 * M, mm(4, 0, 26.0), METAL, "z", 6, 0.0005))
    objs.append(cyl(1.0 * M, 1.6 * M, mm(-4.5, 2, 26.0), METAL, "z", 12, 0.0005))
    objs.append(box(mm(8, 0.6, 5), mm(0, -9.1, 17.5), HAZY, 0.0005))
    root = bpy.data.objects.new("barrel", None); bpy.context.collection.objects.link(root)
    for o in objs: _attach(o, root)
    root.location = mm(x, y, z)
    return root

def generator(x, y, rz):
    objs = []
    g = box(mm(34, 22, 18), mm(0, 0, 4 + 9), DARKM, 0.008, taper=(0.92, 0.9))
    objs.append(g)
    for i in range(6):
        cut(g, mm(1.2, 30, 10), mm(-12 + i * 4.8, 0, 4 + 14))
    objs.append(box(mm(14, 21, 5), mm(-8, 0, 4 + 19.5), OLIVE, 0.006))
    for k in range(2):
        objs.append(cyl(2.4 * M, 18 * M, mm(10 + k * 6, 6, 4 + 24), METAL, "z", 24, 0.002))
        objs.append(cyl(3.0 * M, 2 * M, mm(10 + k * 6, 6, 4 + 33), DARKM, "z", 24, 0.002))
    objs.append(cyl(1.8 * M, 30 * M, mm(0, -11.0, 4 + 7), RUST, "x", 24, 0.002))
    objs.append(box(mm(5, 1.2, 3), mm(-8, -10.4, 4 + 12), GLOW, 0.0008))
    root = bpy.data.objects.new("gen", None); bpy.context.collection.objects.link(root)
    for o in objs: _attach(o, root)
    root.location = mm(x, y, 0); root.rotation_euler = (0, 0, math.radians(rz))
    return root


def _root(name, objs, x=0, y=0, z=0, rz=0):
    r = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(r)
    for o in objs: _attach(o, r)
    r.location = mm(x, y, z); r.rotation_euler = (0, 0, math.radians(rz)); return r

def crate_damaged(x, y, z, rz, s=25):
    crate(x, y, z, rz, s)
    r = [o for o in bpy.data.objects if o.name.startswith("crate")][-1]
    body = [c for c in r.children if c.type == "MESH"][0]
    cut(body, mm(14, 14, 14), mm(s / 2, -s / 2, s), rot=(20, 15, 35))
    r.name = "crate_damaged"
    return r

def barrel_damaged(x, y, z):
    barrel(x, y, z, RUST)
    r = [o for o in bpy.data.objects if o.name.startswith("barrel")][-1]
    b = [c for c in r.children if c.type == "MESH"][0]
    cut(b, mm(8, 6, 7), mm(7, -7, 16), rot=(10, 20, 40))
    cut_cyl(b, 2.0 * M, 8 * M, mm(-8, 2, 9), "x")
    r.name = "barrel_damaged"
    return r

def barrel_stack(x, y, rz):
    objs = [box(mm(44, 24, 3), mm(0, 0, 1.5), DARKM, 0.004)]
    for i in range(4):
        objs.append(box(mm(44, 3, 2), mm(0, -9 + i * 6, 3.5), OLIVE, 0.002))
    r = _root("barrel_stack", objs, x, y, 0, rz)
    for i, xx in enumerate((-11, 11)):
        b = barrel(0, 0, 0, OLIVE if i == 0 else RUST)
        b.parent = r; b.location = mm(xx, 0, 4.5); b.name = "stack_barrel"
    return r

def ammo_box(x, y, rz):
    objs = []
    b = box(mm(22, 12, 10), mm(0, 0, 5), OLIVE, 0.006)
    objs.append(b)
    cut(b, mm(30, 0.8, 0.8), mm(0, -6, 7.5))
    objs.append(box(mm(22.6, 12.6, 2.4), mm(0, 0, 10.6), DARKM, 0.005))
    for sx in (-1, 1):
        objs.append(box(mm(1.2, 6, 2.4), mm(sx * 11.4, 0, 6.5), METAL, 0.002))
    objs.append(box(mm(6, 0.6, 3), mm(-5, -6.1, 4), HAZY, 0.0005))
    return _root("ammo_box", objs, x, y, 0, rz)

def vent_tile(x, y, rz):
    objs = []
    t = box(mm(40, 40, 3), mm(0, 0, 1.5), DARKM, 0.006)
    objs.append(t)
    for i in range(8):
        cut(t, mm(30, 2.2, 3), mm(0, -14 + i * 4, 3))
    for sx in (-1, 1):
        for sy in (-1, 1):
            objs.append(cyl(1.4 * M, 1.0 * M, mm(sx * 17, sy * 17, 3.2), METAL, "z", 6, 0.0004))
    return _root("vent_tile", objs, x, y, 0, rz)

def scene():
    barricade(-30, -18, 8)
    barricade(38, 22, -25)
    crate(-50, 26, 4, 12); crate(-48, 24, 29, 35); crate(-22, 34, 4, -8)
    barrel(10, -30, 4); barrel(25, -36, 4, RUST); barrel(16, -46, 4)
    generator(48, -12, 15)
    # 25 mm scale base
    cyl(12.5 * M, 3.2 * M, mm(-62, -36, 5.6), mat("base", (0.03, 0.03, 0.03), 0.0, 0.5, vary=0.05), "z", 48, 0.004)
    
    studio(mm(0, 0, 10), mm(150, -230, 175), lens=85, res=(int(os.environ.get("RES", 1200)),) * 2,
           samples=int(os.environ.get("SPP", 96)), floor=(0.06, 0.062, 0.068), key=0.6)
    bpy.context.scene.render.filepath = os.environ.get("OUT", "/home/claude/shiftbots/renders/terrain_outpost.png")
    bpy.ops.render.render(write_still=True)
    print("saved")

if __name__ == "__main__":
    scene()
