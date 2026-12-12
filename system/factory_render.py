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
PART_MAT = {"torso": "PAINT", "head": "ACCENT", "upper": "PAINT", "fore": "PAINT", "thigh": "FRAME", "shin": "PAINT", "wheel": "RUBBER"}
U = 0.01          # mm -> Blender units


MATS = ["BASE", "RUBBER", "CHROME", "GLASS", "LED", "FRAME", "TAIL", "EYE", "ACCENT", "STEEL"]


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


def build_scene(P, classes, standing, scheme, res, spp, yaw=None, cam_k=None, lens=70):
    """cam_k = (dx, dy, dz, target_z) as multiples of the robot height (standing) or the vehicle span."""
    import bpy, kit
    from mathutils import Matrix
    kit.reset()
    pal = kit.palette(scheme)
    if standing:
        rot = Matrix.Rotation(math.radians(yaw or 0), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X")
    else:
        rot = Matrix.Rotation(math.radians(215 if yaw is None else yaw), 4, "Z")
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
        h = max(w.z for w in W) - zmin
        k = cam_k or (0.85, -2.5, 0.62, 0.52)
    else:
        h = span
        k = cam_k or (0.78, -1.4, 0.62, 0.1)
    cam = kit.studio((0, 0, h * k[3]), (h * k[0], h * k[1], h * k[2]), lens=lens, res=res, samples=spp)
    return cam


STEP_POSES = [("1_vehicle", {}, False, "Truck"), ("2_head", {"head": 180}, False, "Flip the head out"),
              ("3_arms", {"head": 180, "sh_L": -35, "sh_R": -35, "el_L": -30, "el_R": -30}, False, "Swing the arms"),
              ("4_legs", {"head": 180, "hip_L": -20, "hip_R": -20, "kn_L": 45, "kn_R": 45}, False, "Bend the legs"),
              ("5_robot", {"head": 180}, True, "Stand it up")]
HERO_POSE = {"head": 180, "sh_L": -25, "el_L": -45, "sh_R": 20, "el_R": -15}   # asymmetric arms, fists visible
STEP_CAM = (1.0, -1.45, 0.5, 0.1)
STAND_CAM = (0.75, -2.3, 0.55, 0.47)


def render_set(family, name, scale=1.0, clear=0.30, res=1400, spp=96, schemes=("red", "blue", "olive", "white", "black")):
    """Owner/listing image set from the REAL print geometry: robot hero, vehicle hero (front 3/4), vehicle rear 3/4,
    4 transformation steps, colour-idea sheet and one contact sheet. Writes renders into system/out/factory/<name>/set/."""
    import bpy
    from PIL import Image
    parts, joints, _ = F.make(family, scale, clear)
    wheels, zones = [], []
    if family == "pickup":
        import shell_t01
        wheels = [(p, x0 * scale, x1 * scale, y * scale, z * scale, r * scale) for p, x0, x1, y, z, r in shell_t01.WHEELS]
        zones = [(p, m) + tuple(v * scale for v in b) for p, m, *b in shell_t01.ZONES]
    classes = {n: tri_classes(m.to_mesh(), n, wheels, zones) for n, m in parts.items()}
    out = os.path.join(HERE, "out", "factory", name, "set")
    os.makedirs(out, exist_ok=True)
    robot = S.pose(parts, joints, HERO_POSE)
    stand = S.pose(parts, joints, F.POSES["robot_stand"])
    veh = S.pose(parts, joints, {})
    files = {}

    def shot(key, P, standing, scheme, r, sp, yaw=None, cam_k=None, lens=70):
        build_scene(P, classes, standing, scheme, r, sp, yaw, cam_k, lens)
        f = os.path.join(out, f"{name}_{key}.png")
        bpy.context.scene.render.filepath = f
        bpy.ops.render.render(write_still=True)
        files[key] = f

    shot("robot_hero", robot, True, schemes[0], (res, res), spp, yaw=-25, cam_k=(0.6, -2.35, 0.42, 0.47))
    shot("vehicle_hero", veh, False, schemes[0], (res, int(res * 0.7)), spp, yaw=200, cam_k=(1.25, -1.5, 0.45, 0.06))
    sr = max(600, res // 2)
    for key, ang, standing, _ in STEP_POSES:
        P = S.pose(parts, joints, ang)
        shot("step_" + key, P, standing, schemes[0], (sr, sr), max(32, spp // 3), yaw=(-25 if standing else 205),
             cam_k=(STAND_CAM if standing else STEP_CAM))
    for sc in schemes:
        shot("color_" + sc, stand, True, sc, (sr, sr), max(32, spp // 3), yaw=-18, cam_k=(0.6, -2.35, 0.42, 0.47))
    # contact sheets
    def sheet(keys, cols, fname, numbers=False, captions=None):
        from PIL import ImageDraw, ImageFont
        ims = [Image.open(files[k]).convert("RGB") for k in keys]
        w, h = ims[0].size
        rows = (len(ims) + cols - 1) // cols
        S_ = Image.new("RGB", (w * cols, h * rows), (24, 26, 30))
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", max(18, w // 12))
        except OSError:
            font = ImageFont.load_default()
        for i, im in enumerate(ims):
            im = im.resize((w, h))
            if numbers:
                d = ImageDraw.Draw(im)
                r = max(16, w // 14)
                d.ellipse([w // 28, w // 28, w // 28 + 2 * r, w // 28 + 2 * r], fill=(150, 10, 20))
                d.text((w // 28 + r, w // 28 + r), str(i + 1), fill=(255, 215, 120), font=font, anchor="mm")
                if captions:
                    f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", max(14, w // 18)) if hasattr(font, "path") else font
                    d.rectangle([0, h - h // 9, w, h], fill=(20, 22, 26))
                    d.text((w // 2, h - h // 18), captions[i], fill=(240, 240, 240), font=f2, anchor="mm")
            S_.paste(im, ((i % cols) * w, (i // cols) * h))
        p = os.path.join(out, fname); S_.save(p, quality=92); files[fname] = p
    sheet(["step_" + k for k, _, _, _ in STEP_POSES], len(STEP_POSES), f"{name}_steps.jpg", numbers=True,
          captions=[c for _, _, _, c in STEP_POSES])
    sheet(["color_" + sc for sc in schemes], len(schemes), f"{name}_colors.jpg")
    return files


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
    ap.add_argument("--set", action="store_true", help="full owner/listing image set")
    a = ap.parse_args()
    if a.set:
        print(render_set(a.family, a.name, a.scale, res=a.res, spp=a.spp))
    else:
        print(render(a.family, a.name, a.scale, res=a.res, spp=a.spp, scheme=a.scheme))
