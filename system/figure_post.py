"""AI figure GLB -> printable STL + studio renders.
usage: NAME=beer_belly_man HEIGHT=120 python3 system/figure_post.py
Outputs: figures/out/<name>/<name>.stl, renders/fig_<name>_grey.png, _color.png, report.json"""
import bpy, bmesh, os, sys, math, json
sys.path.insert(0, "/home/claude/shiftbots/system")
from kit import mat, studio

NAME = os.environ["NAME"]; H = float(os.environ.get("HEIGHT", 120)); VOX = float(os.environ.get("VOX", 0.3))
RES = int(os.environ.get("RES", 1000)); SPP = int(os.environ.get("SPP", 64))
D = f"/home/claude/shiftbots/figures/out/{NAME}"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f"{D}/model.glb")
objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for o in objs: o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
if len(objs) > 1: bpy.ops.object.join()
src = bpy.context.view_layer.objects.active
bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
# scale to target height (mm, 1 unit = 1 mm here), centre, feet at z=0
U = 0.01   # scene unit per mm (kit convention)
zs = [v.co.z for v in src.data.vertices]; s = H * U / (max(zs) - min(zs))
src.scale = (s, s, s); bpy.ops.object.transform_apply(scale=True)
bb = [v.co for v in src.data.vertices]
mnx, mny, mnz = (min(c[i] for c in bb) for i in range(3)); mxx, mxy = (max(c[i] for c in bb) for i in range(2))
for v in src.data.vertices:
    v.co.x -= (mnx + mxx) / 2; v.co.y -= (mny + mxy) / 2; v.co.z -= mnz
color_obj = src
# printable: solid watertight STL made by system/solidify.py (voxel flood fill), imported for the grey render
import subprocess, trimesh
PITCH = os.environ.get("PITCH", "0.5")
# 1) detailed closed shell from Blender voxel remesh (keeps surface detail)
sh = src.copy(); sh.data = src.data.copy(); bpy.context.collection.objects.link(sh)
bpy.ops.object.select_all(action="DESELECT"); sh.select_set(True); bpy.context.view_layer.objects.active = sh
md = sh.modifiers.new("vox", "REMESH"); md.mode = "VOXEL"; md.voxel_size = float(os.environ.get("VOX", 0.25)) * U
bpy.ops.object.modifier_apply(modifier="vox")
bpy.ops.wm.stl_export(filepath=f"{D}/_shell.stl", export_selected_objects=True, global_scale=100.0)
bpy.data.objects.remove(sh, do_unlink=True)
# 2) solid core (voxel flood fill, eroded so the shell carries the surface)
env = dict(os.environ, ERODE=os.environ.get("ERODE", "2"))
subprocess.run(["python3", "/home/claude/shiftbots/system/solidify.py", f"{D}/model.glb", f"{D}/_core.stl", str(H), PITCH], check=True, env=env)
# 3) union shell + core -> solid and detailed
import manifold3d as mf, numpy as np
def load_mf(f):
    tm = trimesh.load(f); tm.merge_vertices()
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(tm.vertices, np.float32), tri_verts=np.asarray(tm.faces, np.uint32)))
shell, core = load_mf(f"{D}/_shell.stl"), load_mf(f"{D}/_core.stl")
print("shell status", shell.status(), "core status", core.status(), flush=True)
uni = shell + core if shell.status().name == "NoError" else core
mm_ = uni.to_mesh(); t = trimesh.Trimesh(np.asarray(mm_.vert_properties)[:, :3], np.asarray(mm_.tri_verts))
parts = t.split(only_watertight=False); t = max(parts, key=lambda p: abs(p.volume)) if len(parts) > 1 else t
t = t.slice_plane([0, 0, 0.5], [0, 0, 1], cap=True); t.apply_translation([0, 0, -t.bounds[0][2]])
try:
    import fast_simplification
    target = int(os.environ.get("TRIS", 700000))
    if len(t.faces) > target:
        v2, f2 = fast_simplification.simplify(np.asarray(t.vertices, np.float32), np.asarray(t.faces), 1 - target / len(t.faces))
        t2 = trimesh.Trimesh(v2, f2)
        if t2.is_watertight: t = t2
except Exception as e:
    print("simplify skipped", e)
t.export(f"{D}/{NAME}.stl")
rep = {"tris": len(t.faces), "watertight": bool(t.is_watertight), "size_mm": [round(float(x), 1) for x in t.extents],
       "volume_cm3": round(float(t.volume) / 1000, 1), "bodies": len(t.split(only_watertight=False))}
json.dump(rep, open(f"{D}/report.json", "w"), indent=1); print("REPORT", rep)
bpy.ops.wm.stl_import(filepath=f"{D}/{NAME}.stl")
pr = bpy.context.object; pr.scale = (U, U, U)
pr.data.materials.append(mat("resin", (0.62, 0.62, 0.6), 0.0, 0.45, vary=0.03))
bpy.ops.object.shade_auto_smooth(angle=math.radians(50))
# renders (scene units mm -> camera distances in mm)
w = max(rep["size_mm"][:2]) * U; h = rep["size_mm"][2] * U
dist = max(h, w) * 2.6
for i, mode in enumerate(("grey", "color")):
    color_obj.hide_render = mode == "grey"; pr.hide_render = mode == "color"
    if i == 0: studio((0, 0, h * 0.48), (dist * 0.55, -dist * 0.85, h * 0.75), lens=70, res=(RES, RES), samples=SPP,
           floor=(0.3, 0.3, 0.31), key=0.5)
    bpy.context.scene.render.filepath = f"/home/claude/shiftbots/renders/fig_{NAME}_{mode}.png"
    bpy.ops.render.render(write_still=True); print("saved", mode)
