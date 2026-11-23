"""Grey multi-view renders of a finished figure print file (the real STL), mid-grey resin, rim-lit.
usage: NAME=x STL=path python3 system/fig_views.py -> renders/fig_<name>_v_{front,back,side,top,scale}.png
env: RES (default 1300), SPP (default 40), VIEWS (comma list)"""
import bpy, os, sys, math
sys.path.insert(0, "/home/claude/shiftbots/system")
from kit import mat, studio
NAME = os.environ["NAME"]; STL = os.environ["STL"]
RES = int(os.environ.get("RES", 1300)); SPP = int(os.environ.get("SPP", 40)); U = 0.01
VIEWS = os.environ.get("VIEWS", "front,back,side,top,scale").split(",")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.stl_import(filepath=STL)
pr = bpy.context.object; pr.scale = (U, U, U); bpy.ops.object.transform_apply(scale=True)
pr.data.materials.append(mat("resin", (0.22, 0.22, 0.215), 0.0, 0.5, vary=0.02))
bpy.ops.object.shade_auto_smooth(angle=math.radians(50))
bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
h = pr.dimensions.z; w = max(pr.dimensions.x, pr.dimensions.y)
pr.location = (0, 0, h / 2)
# scale reference: 25 mm coin next to the base
bpy.ops.mesh.primitive_cylinder_add(radius=12.5 * U, depth=1.9 * U, vertices=96, location=(w * 0.45 + 0.2, -0.25, 0.95 * U))
coin = bpy.context.object; coin.data.materials.append(mat("coin", (0.78, 0.6, 0.32), 1.0, 0.3))
dist = max(h, w) * 2.6
studio((0, 0, h * 0.48), (dist * 0.55, -dist * 0.85, h * 0.75), lens=70, res=(RES, RES), samples=SPP,
       floor=(0.3, 0.31, 0.33), key=0.45)
bpy.context.scene.view_settings.exposure = float(os.environ.get("EXPO", -0.6))
sc = bpy.context.scene; sc.render.threads_mode = "AUTO"
cam = sc.camera
rot = {"front": 0, "back": 180, "side": -90, "top": 25, "scale": 0}
for v in VIEWS:
    pr.rotation_euler = (0, 0, math.radians(rot[v]))
    coin.hide_render = v != "scale"
    if v == "top":
        cam.location = (dist * 0.3, -dist * 0.55, h * 2.0)
    elif v == "scale":
        cam.location = (dist * 0.75, -dist * 0.95, h * 0.9)
    else:
        cam.location = (dist * 0.55, -dist * 0.85, h * 0.75)
    from mathutils import Vector
    tgt = Vector((0.12 if v == "scale" else 0, 0, h * 0.45))
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.dof.focus_distance = (tgt - cam.location).length
    sc.render.filepath = f"/home/claude/shiftbots/renders/fig_{NAME}_v_{v}.png"
    bpy.ops.render.render(write_still=True); print("saved", v, flush=True)
