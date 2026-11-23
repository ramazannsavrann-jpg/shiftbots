import sys, os, math
sys.path.insert(0, "/home/claude/shiftbots/system")
import bpy, mathutils
from kit import reset, mat, studio
reset(); S = 0.01; D = "/home/claude/shiftbots/models/dragonegg/stl"
egg = mat("egg", (0.05, 0.35, 0.28), 0.6, 0.28, coat=0.5, vary=0.12)
bronze = mat("bronze", (0.55, 0.32, 0.12), 1.0, 0.35, vary=0.15)


def imp(name, loc, m, rot=(0, 0, 0)):
    bpy.ops.wm.stl_import(filepath=f"{D}/{name}.stl"); o = bpy.context.object
    o.scale = (S, S, S); o.rotation_euler = [math.radians(a) for a in rot]; o.location = loc
    o.data.materials.append(m); bpy.ops.object.shade_auto_smooth(angle=math.radians(40)); return o


def zmin(o):
    bpy.context.view_layer.update()
    return min((o.matrix_world @ mathutils.Vector(c)).z for c in o.bound_box)


def zmax(o):
    bpy.context.view_layer.update()
    return max((o.matrix_world @ mathutils.Vector(c)).z for c in o.bound_box)


mode = os.environ.get("MODE", "hero")
if mode == "hero":
    imp("egg_stand", (0, 0, 0), bronze)
    b = imp("egg_base", (0, 0, 0.015), egg)
    lid = imp("egg_lid", (0, 0, 0), egg, rot=(180, 0, 0))
    lid.location.z += zmax(b) - zmin(lid) - 7.0 * S     # sleeve (7 mm) hidden inside the lid
    studio((0, 0, 0.42), (0.75, -1.9, 1.05), lens=70, res=(int(os.environ.get("RES", 1000)),) * 2,
           samples=int(os.environ.get("SPP", 48)), floor=(0.08, 0.08, 0.09), key=0.45)
    out = "dragon_egg"
else:
    imp("egg_stand", (-0.8, 0, 0), bronze); imp("egg_base", (0, 0, 0), egg); imp("egg_lid", (0.8, 0, 0), egg)
    studio((0, 0, 0.15), (0.3, -3.6, 1.9), lens=60, res=(int(os.environ.get("RES", 1000)),) * 2,
           samples=int(os.environ.get("SPP", 48)), floor=(0.08, 0.08, 0.09), key=0.45)
    out = "dragon_egg_parts"
bpy.context.scene.render.filepath = f"/home/claude/shiftbots/renders/{out}.png"; bpy.ops.render.render(write_still=True); print("saved", out)
