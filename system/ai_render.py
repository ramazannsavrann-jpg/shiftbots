"""Studio render of an AI (TRELLIS) GLB with its baked texture, same lighting as T-08 renders.
usage: python3 system/ai_render.py GLB OUTPREFIX [--kind car|robot] [--res 900] [--spp 48] [--coat 0.6]
Writes OUTPREFIX_{hero,side,back}.png"""
import argparse, math, os, sys
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_pro as RP
from blockout_t08 import hdri_world

ap = argparse.ArgumentParser(); ap.add_argument("glb"); ap.add_argument("out")
ap.add_argument("--kind", default="car"); ap.add_argument("--res", type=int, default=900)
ap.add_argument("--spp", type=int, default=48); ap.add_argument("--coat", type=float, default=0.6)
ap.add_argument("--yaw", type=float, default=0.0)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a.glb)
ms = [o for o in bpy.context.scene.objects if o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for o in ms: o.select_set(True)
bpy.context.view_layer.objects.active = ms[0]
if len(ms) > 1: bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
for o in list(bpy.context.scene.objects):
    if o.type != "MESH": bpy.data.objects.remove(o)
ob.rotation_euler.z += math.radians(a.yaw)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
vs = [v.co for v in ob.data.vertices]
lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
size = hi - lo
target = 2.3 if a.kind == "car" else 2.2
s = target / (max(size.x, size.y) if a.kind == "car" else size.z)
c = (lo + hi) / 2
for v in ob.data.vertices:
    v.co = Vector(((v.co.x - c.x) * s, (v.co.y - c.y) * s, (v.co.z - lo.z) * s))
ob.data.update()
bpy.ops.object.shade_auto_smooth(angle=math.radians(40))
for m in ob.data.materials:
    if m and m.use_nodes:
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b:
            b.inputs["Coat Weight"].default_value = a.coat; b.inputs["Coat Roughness"].default_value = 0.08
h = size.z * s; L = max(size.x, size.y) * s
sc = bpy.context.scene
views = {"hero": (35, 0.30), "side": (90, 0.18), "back": (155, 0.30)}
for name, (az, el) in views.items():
    for o in list(sc.objects):
        if o != ob: bpy.data.objects.remove(o)
    d = max(L, h) * 2.35
    cam = (math.sin(math.radians(az)) * d, -math.cos(math.radians(az)) * d, max(h * 0.5, d * el))
    RP.studio((0, 0, h * 0.42), cam, lens=60, res=(a.res, a.res), samples=a.spp)
    for o in sc.objects:
        if o.type == "LIGHT" and abs(o.data.energy - 950) < 1: o.data.energy = 720
    hdri_world(sc)
    sc.render.filepath = f"{a.out}_{name}.png"; bpy.ops.render.render(write_still=True); print("saved", name)
