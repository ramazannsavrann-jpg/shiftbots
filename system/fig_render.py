"""Render a finished figure: painted-look (AI texture) and printed grey (the real STL).
usage: NAME=x STL=path python3 system/fig_render.py  -> renders/fig_<name>_{color,grey,side}.png"""
import bpy, os, sys, math
sys.path.insert(0, "/home/claude/shiftbots/system")
from kit import mat, studio
NAME = os.environ["NAME"]; STL = os.environ["STL"]; RES = int(os.environ.get("RES", 1000)); SPP = int(os.environ.get("SPP", 64))
D = f"/home/claude/shiftbots/figures/out/{NAME}"; U = 0.01
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.stl_import(filepath=STL)
pr = bpy.context.object; pr.scale = (U, U, U); bpy.ops.object.transform_apply(scale=True)
pr.data.materials.append(mat("resin", (0.6, 0.6, 0.58), 0.0, 0.42, vary=0.03))
bpy.ops.object.shade_auto_smooth(angle=math.radians(50))
dims = pr.dimensions; h = dims.z; w = max(dims.x, dims.y)
bpy.ops.import_scene.gltf(filepath=f"{D}/model.glb")
col = [o for o in bpy.context.selected_objects if o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for o in col: o.select_set(True)
bpy.context.view_layer.objects.active = col[0]
if len(col) > 1: bpy.ops.object.join()
c = bpy.context.view_layer.objects.active
bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM"); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
zs = [v.co.z for v in c.data.vertices]; s = h / (max(zs) - min(zs)); c.scale = (s, s, s); bpy.ops.object.transform_apply(scale=True)
xs = [v.co.x for v in c.data.vertices]; ys = [v.co.y for v in c.data.vertices]; zs = [v.co.z for v in c.data.vertices]
px = [v.co.x for v in pr.data.vertices]; py = [v.co.y for v in pr.data.vertices]
dx = (min(px) + max(px)) / 2 - (min(xs) + max(xs)) / 2; dy = (min(py) + max(py)) / 2 - (min(ys) + max(ys)) / 2
for v in c.data.vertices: v.co.x += dx; v.co.y += dy; v.co.z -= min(zs)
dist = max(h, w) * 2.6
studio((0, 0, h * 0.48), (dist * 0.55, -dist * 0.85, h * 0.75), lens=70, res=(RES, RES), samples=SPP, floor=(0.3, 0.3, 0.31), key=0.5)
cam = bpy.context.scene.camera
for mode in ("color", "grey", "side"):
    c.hide_render = mode == "grey"; pr.hide_render = mode != "grey"
    if mode == "side":
        c.hide_render = False; pr.hide_render = True
        c.rotation_euler = (0, 0, math.radians(-75))
    bpy.context.scene.render.filepath = f"/home/claude/shiftbots/renders/fig_{NAME}_{mode}.png"
    bpy.ops.render.render(write_still=True); print("saved", mode)
