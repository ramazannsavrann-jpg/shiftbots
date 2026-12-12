"""Factory renders: the REAL print geometry (same manifolds the STL comes from), posed, painted, studio-lit.
    python3 system/factory_render.py pickup --name t01 [--scale 1.0] [--res 900] [--spp 64] [--scheme red]
Paint is assigned per triangle in the print pose (tyres/rims from the family's analytic wheel list) and carried
through the pose, because rigid transforms keep the triangle order of a manifold.
"""
import argparse, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import factory as F, skeleton as S

HERE = os.path.dirname(os.path.abspath(__file__))
PART_MAT = {"torso": "PAINT", "head": "ACCENT", "upper": "PAINT", "fore": "FRAME", "thigh": "FRAME", "shin": "PAINT"}
U = 0.01          # mm -> Blender units


MATS = ["BASE", "RUBBER", "CHROME", "GLASS", "LED", "FRAME", "TAIL", "EYE", "ACCENT"]


def tri_classes(mesh, part, wheels, zones=()):
    v = np.asarray(mesh.vert_properties)[:, :3]
    t = np.asarray(mesh.tri_verts)
    c = v[t].mean(1)
    cls = np.zeros(len(t), int)                       # 0 = part material, 1 = rubber, 2 = rim
    for pn, x0, x1, y, z, r in wheels:
        if pn != part:
            continue
        d = np.hypot(c[:, 1] - y, c[:, 2] - z)
        inx = (c[:, 0] > x0 - 0.05) & (c[:, 0] < x1 + 0.05)
        cls[inx & (d <= r + 0.05) & (d > r * 0.66)] = 1
        cls[inx & (d <= r * 0.66)] = 2
    for pn, mat, x0, x1, y0, y1, z0, z1 in zones:
        if pn != part:
            continue
        inside = (c[:, 0] >= x0) & (c[:, 0] <= x1) & (c[:, 1] >= y0) & (c[:, 1] <= y1) & (c[:, 2] >= z0) & (c[:, 2] <= z1)
        cls[inside] = MATS.index(mat)
    return cls


def build_scene(P, classes, standing, scheme, res, spp):
    import bpy, kit
    from mathutils import Matrix
    kit.reset()
    pal = kit.palette(scheme)
    rot = Matrix.Rotation(math.radians(90), 4, "X") if standing else Matrix.Rotation(math.radians(215), 4, "Z")
    objs = []
    zmin = 1e9
    for n, m in P.items():
        mm = m.to_mesh()
        v = np.asarray(mm.vert_properties)[:, :3] * U
        t = np.asarray(mm.tri_verts)
        me = bpy.data.meshes.new(n)
        me.from_pydata(v.tolist(), [], t.tolist())
        me.validate()
        key = PART_MAT[n.split("_")[0]]
        for k in [key] + MATS[1:]:
            me.materials.append(pal[k])
        cl = classes[n]
        if len(cl) == len(me.polygons):
            me.polygons.foreach_set("material_index", cl.tolist())
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=math.radians(32))
        o = bpy.data.objects.new(n, me)
        bpy.context.collection.objects.link(o)
        o.matrix_world = rot
        bpy.context.view_layer.update()
        zmin = min(zmin, min((o.matrix_world @ vv.co).z for vv in me.vertices))
        objs.append(o)
    bpy.context.view_layer.update()
    W = [o.matrix_world @ vv.co for o in objs for vv in list(o.data.vertices)[::7]]
    cx = (min(w.x for w in W) + max(w.x for w in W)) / 2; cy = (min(w.y for w in W) + max(w.y for w in W)) / 2
    span = max(max(w.x for w in W) - min(w.x for w in W), max(w.y for w in W) - min(w.y for w in W))
    for o in objs:
        o.location.z -= zmin; o.location.x -= cx; o.location.y -= cy
    if standing:
        h = 1.32 * (P["torso"].bounding_box()[4] / 132.0)
        cam = kit.studio((0, 0, h * 0.5), (h * 0.95, -h * 2.6, h * 0.85), lens=70, res=res, samples=spp)
    else:
        L = span
        cam = kit.studio((0, 0, 0.1 * L), (L * 0.78, -L * 1.4, L * 0.62), lens=70, res=res, samples=spp)
    return cam


def render(family, name, scale=1.0, clear=0.30, res=900, spp=64, scheme="red"):
    import bpy
    parts, joints, _ = F.make(family, scale, clear)
    wheels, zones = [], []
    if family == "pickup":
        import shell_t01
        wheels = [(p, x0 * scale, x1 * scale, y * scale, z * scale, r * scale) for p, x0, x1, y, z, r in shell_t01.WHEELS]
        zones = [(p, m) + tuple(v * scale for v in b) for p, m, *b in shell_t01.ZONES]
    classes = {n: tri_classes(m.to_mesh(), n, wheels, zones) for n, m in parts.items()}
    out = os.path.join(HERE, "out", "factory", name)
    os.makedirs(out, exist_ok=True)
    files = []
    for view, ang, standing in (("vehicle", {}, False), ("robot", F.POSES["robot_stand"], True)):
        P = S.pose(parts, joints, ang)
        build_scene(P, classes, standing, scheme, (res, res if standing else int(res * 0.75)) if standing else (res, int(res * 0.75)), spp)
        f = os.path.join(out, f"{name}_{view}_{scheme}.png")
        bpy.context.scene.render.filepath = f
        bpy.ops.render.render(write_still=True)
        files.append(f)
    return files


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("family"); ap.add_argument("--name", required=True)
    ap.add_argument("--scale", type=float, default=1.0); ap.add_argument("--res", type=int, default=900)
    ap.add_argument("--spp", type=int, default=64); ap.add_argument("--scheme", default="red")
    a = ap.parse_args()
    print(render(a.family, a.name, a.scale, res=a.res, spp=a.spp, scheme=a.scheme))
