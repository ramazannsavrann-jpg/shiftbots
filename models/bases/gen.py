"""Industrial sci-fi textured bases: 4 sizes x 8 textures, FDM friendly (no supports)."""
import math, os, json
import numpy as np
import manifold3d as m3
import trimesh

M, CS = m3.Manifold, m3.CrossSection
OUT = "/home/claude/shiftbots/models/bases/stl"; os.makedirs(OUT, exist_ok=True)
SEG = 96

def base_body(d):
    h = 3.6 if d <= 32 else 4.0
    rb, rt = d / 2, d / 2 - (1.6 if d <= 32 else 2.0)
    return M.cylinder(h, rb, rt, SEG), h, rt

def disk(r): return CS.circle(r, SEG)
def rect(w, h, x=0, y=0, a=0): return CS.square([w, h], True).rotate(a).translate([x, y])
def ext(cs, z0, t): return M.extrude(cs, t).translate([0, 0, z0])

def tread(r, top):
    cs = CS()
    p = 4.2
    for i in range(-12, 13):
        for j in range(-12, 13):
            x, y = i * p, j * p
            if math.hypot(x, y) > r - 1.5: continue
            a = 45 if (i + j) % 2 == 0 else -45
            cs = cs + CS.square([3.2, 0.9], True).rotate(a).translate([x, y])
    return ext(cs, top - 0.01, 0.5), None

def grating(r, top):
    inner = disk(r - 1.4)
    rec = ext(inner, top - 1.0, 2)
    bars = CS()
    n = int((2 * r) // 2.4)
    for i in range(n):
        bars = bars + rect(1.0, 2 * r, -r + 1.2 + i * 2.4, 0)
    bars = bars + rect(2 * r, 1.4, 0, 0)
    return ext(bars ^ inner, top - 1.0, 1.0), rec

def hexmesh(r, top):
    inner = disk(r - 1.4)
    rec = ext(inner, top - 1.0, 2)
    s = 3.0; walls = CS()
    hexo = CS.circle(s, 6); hexi = CS.circle(s - 0.8, 6)
    ring = hexo - hexi
    for i in range(-10, 11):
        for j in range(-10, 11):
            x = i * s * 1.5; y = j * s * math.sqrt(3) + (s * math.sqrt(3) / 2 if i % 2 else 0)
            if math.hypot(x, y) < r + s: walls = walls + ring.translate([x, y])
    return ext(walls ^ inner, top - 1.0, 1.0), rec

def riveted(r, top):
    cuts = ext(rect(0.6, 2 * r, r * 0.25, 0) + rect(2 * r, 0.6, 0, -r * 0.3).rotate(8), top - 0.45, 1)
    add = M()
    for k in range(-6, 7):
        y = k * 2.4
        for x in (r * 0.25 - 1.0, r * 0.25 + 1.0):
            if math.hypot(x, y) < r - 1.2:
                add = add + M.cylinder(0.6, 0.45, 0.3, 16).translate([x, y, top - 0.05])
    return add, cuts

def fan(r, top):
    R = r * 0.62
    rec = ext(disk(R), top - 1.2, 2)
    blades = CS()
    for k in range(7):
        blades = blades + CS.square([R * 0.9, R * 0.22], False).translate([R * 0.12, -R * 0.11]).rotate(k * 360 / 7 + 18)
    hub = disk(R * 0.22)
    add = ext((blades ^ disk(R - 0.6)) + hub, top - 1.2, 0.8) + ext(disk(R + 1.0) - disk(R), top - 0.01, 0.5)
    for k in range(8):
        a = k * math.pi / 4
        add = add + M.cylinder(0.6, 0.45, 0.3, 16).translate([(R + 2.2) * math.cos(a), (R + 2.2) * math.sin(a), top - 0.05])
    return add, rec

def hazard(r, top):
    band = rect(2 * r, r * 0.55, 0, 0)
    chev = CS()
    for i in range(-10, 11):
        chev = chev + CS.square([1.6, r * 0.8], True).rotate(35).translate([i * 3.4, 0])
    add = ext((chev ^ band) ^ disk(r - 1.0), top - 0.01, 0.45) + ext(rect(2 * r, 0.8, 0, r * 0.3) ^ disk(r - 1), top - 0.01, 0.45) \
        + ext(rect(2 * r, 0.8, 0, -r * 0.3) ^ disk(r - 1), top - 0.01, 0.45)
    return add, None

def plates(r, top):
    rng = np.random.default_rng(int(r * 10))
    add = M()
    polys = [[(-r, -r), (r * 0.1, -r), (-r * 0.2, r * 0.15), (-r, r * 0.3)],
             [(r * 0.15, -r), (r, -r), (r, r * 0.2), (-r * 0.1, r * 0.05)],
             [(-r, r * 0.4), (-r * 0.15, r * 0.25), (r, r * 0.35), (r, r), (-r, r)]]
    for k, p in enumerate(polys):
        cs = CS([p]).offset(-0.5, m3.JoinType.Miter) ^ disk(r - 0.8)
        add = add + ext(cs, top - 0.01, 0.4 + 0.35 * k)
    return add, None

def pipes(r, top):
    add = M()
    for y, rr in ((-r * 0.25, 1.6), (r * 0.15, 1.2)):
        p = M.cylinder(2 * r, rr, rr, 32).rotate([0, 90, 0]).translate([-r, y, top - rr * 0.35])
        add = add + p
    for x in (-r * 0.4, r * 0.35):
        add = add + M.cube([2.0, r * 0.9, 1.8], True).translate([x, -r * 0.05, top + 0.5])
    clip = M.cylinder(10, r - 0.9, r - 0.9, SEG).translate([0, 0, top - 2])
    return add ^ clip, None

TEX = dict(tread=tread, grating=grating, hexmesh=hexmesh, riveted=riveted, fan=fan, hazard=hazard, plates=plates, pipes=pipes)
report = {}
for d in (25, 32, 40, 50):
    for name, fn in TEX.items():
        body, h, rt = base_body(d)
        add, cut = fn(rt, h)
        if cut is not None: body = body - cut
        if add is not None: body = body + (add ^ M.cylinder(h + 5, rt - 0.2, rt - 0.2, SEG))
        comps = sorted(body.decompose(), key=lambda m: -m.volume()); body = comps[0]
        me = body.to_mesh(); tm = trimesh.Trimesh(me.vert_properties[:, :3], me.tri_verts, process=False)
        fn_out = f"{OUT}/base_{d}mm_{name}.stl"; tm.export(fn_out)
        report[f"{d}_{name}"] = dict(ok=body.status() == m3.Error.NoError, dropped=len(comps) - 1,
                                     h=round(float(tm.extents[2]), 2))
bad = {k: v for k, v in report.items() if not v["ok"]}
print(len(report), "bases; bad:", bad, "; with dropped parts:", {k: v["dropped"] for k, v in report.items() if v["dropped"]})
json.dump(report, open(f"{OUT}/report.json", "w"), indent=1)
