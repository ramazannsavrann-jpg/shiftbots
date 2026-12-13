"""Fast design-review views (Workbench, seconds): vehicle and robot from several angles, one contact sheet.
    ROUND=0 python3 system/preview.py [out.png]
Not for the owner - internal shape review only (factory_render.py makes the polished images)."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import factory as F, skeleton as S

COL = {"_": 0, "torso": (0.55, 0.05, 0.06), "head": (0.85, 0.65, 0.25), "upper": (0.7, 0.1, 0.1), "fore": (0.25, 0.25, 0.28),
       "thigh": (0.3, 0.3, 0.33), "shin": (0.7, 0.1, 0.1), "wheel": (0.08, 0.08, 0.08)}


def views(P, standing, tag, out_dir, res=520):
    import bpy
    from mathutils import Matrix, Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"                  # Workbench/EEVEE need a GPU context; Cycles CPU at low samples is quick
    sc.cycles.samples = 12; sc.cycles.use_denoising = True
    sc.view_settings.view_transform = "AgX"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.8, 0.82, 0.85, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); bpy.context.collection.objects.link(sun)
    sun.data.energy = 3.0; sun.rotation_euler = (math.radians(40), math.radians(15), math.radians(30))
    sc.render.resolution_x = res; sc.render.resolution_y = res
    rot = Matrix.Rotation(math.radians(90), 4, "X") if standing else Matrix.Identity(4)
    allv = []
    for n, m in P.items():
        mm = m.to_mesh()
        v = np.asarray(mm.vert_properties)[:, :3] * 0.01
        me = bpy.data.meshes.new(n); me.from_pydata(v.tolist(), [], np.asarray(mm.tri_verts).tolist()); me.validate()
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(30))
        o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o)
        mt = bpy.data.materials.new(n); mt.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*COL[n.split("_")[0]], 1)
        mt.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.45; me.materials.append(mt)
        o.matrix_world = rot
        allv.append(np.array([(rot @ Vector(p)) for p in v[::5]]))
    V = np.vstack(allv)
    c = (V.min(0) + V.max(0)) / 2
    r = np.linalg.norm(V.max(0) - V.min(0)) * 0.62
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); bpy.context.collection.objects.link(cam)
    cam.data.type = "ORTHO"; cam.data.ortho_scale = r * 1.65
    sc.camera = cam
    shots = {"front": (0, 1, 0), "back": (0, -1, 0), "side": (1, 0, 0), "34": (1, 0.9, 0.7), "34b": (-1, -0.9, 0.6), "top": (0, 0, 1)} \
        if not standing else {"front": (0, -1, 0), "back": (0, 1, 0), "side": (1, 0, 0), "34": (0.9, -1, 0.35), "34b": (-0.9, 1, 0.35), "top": (0.0001, -0.0001, 1)}
    files = []
    for k, d in shots.items():
        d = Vector(d).normalized()
        cam.location = Vector(c) + d * r * 3
        cam.rotation_euler = (Vector(c) - cam.location).to_track_quat("-Z", "Y").to_euler()
        f = os.path.join(out_dir, f"pv_{tag}_{k}.png")
        sc.render.filepath = f
        bpy.ops.render.render(write_still=True)
        files.append(f)
    return files


if __name__ == "__main__":
    from PIL import Image
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/preview.png"
    d = os.path.dirname(out) or "."
    parts, joints, _ = F.make(os.environ.get("FAMILY", "pickup"), 1.0, 0.30)
    fs = views(S.pose(parts, joints, {}), False, "veh", d) + views(S.pose(parts, joints, F.POSES["robot_stand"]), True, "rob", d)
    ims = [Image.open(f) for f in fs]
    w, h = ims[0].size
    sheet = Image.new("RGB", (w * 6, h * 2), "white")
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % 6) * w, (i // 6) * h))
    sheet.save(out)
    print(out)
