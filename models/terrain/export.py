"""Export every Sci-Fi Outpost piece as a watertight, printable STL (mm) and report checks."""
import sys, os, math, json
sys.path.insert(0, "/home/claude/shiftbots/models/terrain")
import bpy, numpy as np
import manifold3d as m3
import pieces as P

OUT = "/home/claude/shiftbots/models/terrain/stl"
os.makedirs(OUT, exist_ok=True)

def clear():
    for o in list(bpy.data.objects):
        if o.type in ("MESH", "EMPTY"):
            bpy.data.objects.remove(o, do_unlink=True)

def descendants(o):
    out = []
    for c in o.children:
        out.append(c); out += descendants(c)
    return out

def to_manifold(obj, dg):
    ev = obj.evaluated_get(dg); me = ev.to_mesh()
    me.calc_loop_triangles()
    v = np.array([obj.matrix_world @ vv.co for vv in me.vertices], dtype=np.float32) * 100.0
    f = np.array([t.vertices[:] for t in me.loop_triangles], dtype=np.uint32)
    ev.to_mesh_clear()
    mesh = m3.Mesh(v, f); mesh.merge()
    return m3.Manifold(mesh)

ONLY = os.environ.get('ONLY')
PIECES = [
    ("barricade_long", lambda: P.barricade(0, 0, 0, 60)),
    ("barricade_short", lambda: P.barricade(0, 0, 0, 32)),
    ("crate_large", lambda: P.crate(0, 0, 0, 0, 25)),
    ("crate_small", lambda: P.crate(0, 0, 0, 0, 18)),
    ("crate_damaged", lambda: P.crate_damaged(0, 0, 0, 0, 25)),
    ("barrel", lambda: P.barrel(0, 0, 0)),
    ("barrel_damaged", lambda: P.barrel_damaged(0, 0, 0)),
    ("barrel_stack", lambda: P.barrel_stack(0, 0, 0)),
    ("generator", lambda: P.generator(0, 0, 0)),
    ("ammo_box", lambda: P.ammo_box(0, 0, 0)),
    ("vent_tile", lambda: P.vent_tile(0, 0, 0)),
]

report = {}
for name, fn in PIECES:
    if ONLY and name != ONLY: continue
    clear()
    root = fn()
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    parts = [o for o in descendants(root) if o.type == "MESH" and not o.hide_render]
    solid = None; bad = []
    for o in parts:
        mf = to_manifold(o, dg)
        if len([c for c in mf.decompose() if c.volume() > 1.0]) > 1: bad.append("split:" + o.name)
        if mf.status() != m3.Error.NoError or mf.volume() <= 0:
            bad.append(o.name); continue
        solid = mf if solid is None else solid + mf
    comps = sorted(solid.decompose(), key=lambda m: -m.volume())
    dropped = [round(c.volume(), 1) for c in comps[1:]]
    solid = comps[0]
    bb = solid.bounding_box()
    solid = solid.translate((0, 0, -bb[2]))
    mesh = solid.to_mesh()
    import trimesh
    tm = trimesh.Trimesh(mesh.vert_properties[:, :3], mesh.tri_verts)
    pieces_n = len(tm.split(only_watertight=False))
    tm.export(f"{OUT}/{name}.stl")
    n = tm.face_normals; c = tm.triangles_center
    down = (n[:, 2] < -0.71) & (c[:, 2] > 0.3)
    report[name] = dict(dropped_fragments_mm3=dropped, manifold_ok=solid.status() == m3.Error.NoError, genus=solid.genus(), size_mm=[round(x, 1) for x in tm.extents], watertight=bool(tm.is_watertight),
                        bodies=pieces_n, skipped=bad, volume_cm3=round(tm.volume / 1000, 2),
                        overhang_area_mm2=round(float(tm.area_faces[down].sum()), 1))
    print(name, report[name])
json.dump(report, open(f"{OUT}/report.json", "w"), indent=1)
