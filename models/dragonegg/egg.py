"""Dragon Egg Box (Savranne Studio): scaled egg that opens into a base and a lid (friction sleeve),
with a claw stand. All parts print without supports (egg base flattened at the 45-deg line).
Units mm."""
import json, math, os
import numpy as np
from manifold3d import Manifold as M
import trimesh

R, ZS = 32.0, 1.32          # egg radius and vertical stretch
SEG = 128
WALL = 2.2
CLR = 0.25                  # sleeve clearance
SPLIT = 0.15 * R * ZS       # split height above the centre
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stl"); os.makedirs(OUT, exist_ok=True)


def egg_solid(r, zs, skew=0.18):
    """Prolate sphere, slightly fatter at the bottom (egg shape)."""
    m = M.sphere(r, SEG).scale([1, 1, zs])
    def warp(v):
        z = v[2] / (r * zs)
        k = 1.0 - skew * z * 0.5
        return [v[0] * k, v[1] * k, v[2]]
    return m.warp(warp)


def surface_z_radius(z):
    """Radius of the outer egg at height z (from the same formula)."""
    t = z / (R * ZS)
    if abs(t) >= 1: return 0.0
    return R * math.sqrt(1 - t * t) * (1.0 - 0.18 * t * 0.5)


outer = egg_solid(R, ZS)
inner = egg_solid(R - WALL, (R * ZS - WALL) / (R - WALL))
# scale rows: overlapping teardrop scales pointing down (like real dragon eggs)
scales = []
zmin, zmax = -0.70 * R * ZS, 0.93 * R * ZS
rows = 18
for k in range(rows):
    z = zmin + (zmax - zmin) * (k + 0.5) / rows
    rr = surface_z_radius(z)
    if rr < 4: continue
    n = max(6, int(2 * math.pi * rr / 8.2))
    for i in range(n):
        a = 2 * math.pi * (i + 0.5 * (k % 2)) / n
        nrm = np.array([math.cos(a), math.sin(a), 0.0])
        p = np.array([rr * math.cos(a), rr * math.sin(a), z])
        # true surface normal of the (prolate) egg: tilt the scale disc to sit flat on the surface
        nz = (z / (R * ZS) ** 2) * R
        tilt = math.degrees(math.atan2(nz, 1.0))                                  # >0 upper half: normal points up
        n3 = np.array([math.cos(a) * math.cos(math.radians(tilt)), math.sin(a) * math.cos(math.radians(tilt)), math.sin(math.radians(tilt))])
        top = M.sphere(1.0, 16).scale([1.6, 3.6, 3.6]).rotate([0, -tilt, 0])     # thin along its normal
        top = top.rotate([0, 0, math.degrees(a)]).translate((p - n3 * 0.35).tolist())
        rt = surface_z_radius(z - 4.6)
        tip = M.sphere(0.5, 8).translate([rt * math.cos(a) - nrm[0] * 0.1, rt * math.sin(a) - nrm[1] * 0.1, z - 4.6])
        scales.append(M.batch_hull([top, tip]))
shell = M.batch_boolean([outer] + scales, __import__("manifold3d").OpType.Add)
cut_bottom = -0.70 * R * ZS
big = 400
keep = M.cube([big, big, big]).translate([-big / 2, -big / 2, cut_bottom])
shell = (shell ^ keep) - inner
# split into base and lid with a sleeve on the base
sleeve_h = 7.0
rin = surface_z_radius(SPLIT) - WALL
below = M.cube([big, big, big]).translate([-big / 2, -big / 2, SPLIT - big])
above = M.cube([big, big, big]).translate([-big / 2, -big / 2, SPLIT])
base = shell ^ below
SO = rin + 1.0                     # sleeve outer radius reaches 1 mm into the wall -> fused to the base
sleeve = (M.cylinder(sleeve_h + 1, SO, SO - 0.6, SEG).translate([0, 0, SPLIT - 1])
          - M.cylinder(sleeve_h + 3, rin - 0.6, rin - 1.2, SEG).translate([0, 0, SPLIT - 2]))
base = base + (sleeve ^ outer)
lid = shell ^ above
lid = lid - M.cylinder(sleeve_h + 0.4, SO + CLR, SO - 0.6 + CLR, SEG).translate([0, 0, SPLIT - 0.01])
# floor inside the base (flat print surface already closed by the cut)
floor = M.cylinder(WALL, surface_z_radius(cut_bottom) + 1, surface_z_radius(cut_bottom) + 1, SEG).translate([0, 0, cut_bottom])
base = base + (floor ^ (outer ^ keep))
# claw stand: ring with 3 claws curling up (claws lean in <= 40 deg)
ring_r = surface_z_radius(cut_bottom) + 3
stand = M.cylinder(5, ring_r + 7, ring_r + 5, SEG) - M.cylinder(12, ring_r - 1.5, ring_r - 1.5, SEG).translate([0, 0, -1])
for i in range(3):
    a = math.radians(i * 120 + 30)
    c = np.array([math.cos(a), math.sin(a), 0])
    pts = [c * (ring_r + 5) + [0, 0, 2], c * (ring_r + 5.5) + [0, 0, 12], c * (ring_r + 3.5) + [0, 0, 20], c * (ring_r + 0.5) + [0, 0, 25]]
    rad = [3.6, 3.0, 2.2, 0.6]
    for p0, p1, r0, r1 in zip(pts, pts[1:], rad, rad[1:]):
        stand = stand + M.batch_hull([M.sphere(r0, 16).translate(p0.tolist()), M.sphere(r1, 16).translate(p1.tolist())])
stand = stand ^ M.cube([big, big, big]).translate([-big / 2, -big / 2, 0])
# clearance between egg (sitting in the stand) and claws
egg_in_stand = (outer ^ keep).translate([0, 0, -cut_bottom + 1.5])
stand = stand - egg_in_stand.scale([1.012, 1.012, 1.0])
# lid printed upside down: opening on the bed
lid_print = lid.rotate([180, 0, 0])
lid_print = lid_print.translate([0, 0, -lid_print.bounding_box()[2]])
base_print = base.translate([0, 0, -cut_bottom])
rep = {}
for name, m in (("egg_base", base_print), ("egg_lid", lid_print), ("egg_stand", stand)):
    mm = m.to_mesh(); t = trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts))
    parts = t.split(only_watertight=False)
    if len(parts) > 1:                       # drop slivers cut off by the split plane
        rep[name + "_dropped_mm3"] = [round(float(abs(p.volume)), 2) for p in sorted(parts, key=lambda p: -abs(p.volume))[1:6]]
        t = max(parts, key=lambda p: abs(p.volume))
    t.export(f"{OUT}/{name}.stl")
    rep[name] = {"watertight": bool(t.is_watertight), "bodies": len(t.split(only_watertight=False)),
                 "size_mm": [round(float(x), 1) for x in t.extents], "volume_cm3": round(float(t.volume) / 1000, 1)}
# assembled preview
asm = stand + base.translate([0, 0, -cut_bottom + 1.5]) + lid.translate([0, 0, -cut_bottom + 1.5])
mm = asm.to_mesh(); trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts)).export(f"{OUT}/_assembled.stl")
fit = (base ^ lid).volume()
rep["base_lid_overlap_mm3"] = round(fit, 3)
json.dump(rep, open(f"{OUT}/report.json", "w"), indent=1); print(json.dumps(rep))
