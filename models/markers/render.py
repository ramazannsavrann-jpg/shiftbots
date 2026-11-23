import sys, os, math
sys.path.insert(0, "/home/claude/shiftbots/system")
import bpy
from kit import reset, mat, studio
reset()
S = 0.01; D = "/home/claude/shiftbots/models/markers/stl"
G = mat("gun", (0.06, 0.065, 0.07), 0.6, 0.4, vary=0.15)
Y = mat("hazard", (0.8, 0.5, 0.02), 0.0, 0.45, vary=0.1)
ST = mat("stone", (0.18, 0.17, 0.15), 0.0, 0.85, vary=0.2)
GR = mat("moss", (0.12, 0.2, 0.05), 0.0, 0.8, vary=0.15)
for style, row, m in (("scifi", 0.26, (G, Y)), ("fantasy", -0.26, (ST, GR))):
    for n in range(1, 7):
        bpy.ops.wm.stl_import(filepath=f"{D}/marker_{style}_{n}.stl")
        o = bpy.context.object; o.scale = (S, S, S); o.location = ((n - 3.5) * 0.46, row, 0)
        o.data.materials.append(m[0] if n % 2 else m[1])
        bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
studio((0, 0, 0), (0.5, -3.9, 3.5), lens=70, res=(int(os.environ.get("RES", 1000)),) * 2, samples=int(os.environ.get("SPP", 48)),
       floor=(0.05, 0.05, 0.055), key=0.4)
bpy.context.scene.render.filepath = "/home/claude/shiftbots/renders/markers.png"
bpy.ops.render.render(write_still=True); print("saved")
