import sys, math, os
sys.path.insert(0, "/home/claude/shiftbots/system")
import bpy
from mathutils import Vector
from kit import reset, mat, studio, cyl, box

reset()
S = 0.01  # 1 mm = 0.01 units (bin ~1.25 units wide)
bpy.ops.wm.stl_import(filepath="/home/claude/shiftbots/models/gridfinity/paint_holder_3x2.stl")
b = bpy.context.object; b.scale = (S, S, S)
pla = mat("pla", (0.045, 0.05, 0.06), 0.0, 0.48, vary=0.08)
b.data.materials.append(pla)
bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
# recessed label area on front
from kit import cut
lb = box((0.6, 0.02, 0.12), (0, -0.4175 + 0.004, 0.33), mat("labelcard", (0.9, 0.88, 0.82), 0.0, 0.6, vary=0.05), 0.003)
# baseplate under it
base = box((1.27, 0.85, 0.05), (0, 0, -0.025), mat("plate", (0.85, 0.32, 0.03), 0.0, 0.45, vary=0.06), 0.004)
# dropper bottles in pockets: 4 x 2 grid, pitch (W-4)/cols
W, D = 3 * 42 - 0.5, 2 * 42 - 0.5
cols, rws = 4, 2
paints = [(0.55, 0.02, 0.03), (0.02, 0.18, 0.5), (0.9, 0.55, 0.02), (0.05, 0.35, 0.08),
          (0.85, 0.85, 0.82), (0.25, 0.04, 0.35), (0.02, 0.02, 0.02), (0.75, 0.3, 0.08)]
body_m = mat("bottle", (0.92, 0.92, 0.9), 0.0, 0.3, vary=0.03)
cap_m = mat("cap", (0.95, 0.95, 0.95), 0.0, 0.25, vary=0.02)
k = 0
for i in range(cols):
    for j in range(rws):
        if (i, j) == (3, 1):
            continue                       # one empty pocket shows the hole
        x = (i - (cols - 1) / 2) * (W - 4) / cols * S
        y = (j - (rws - 1) / 2) * (D - 4) / rws * S
        z0 = 0.07
        cyl(0.125, 0.5, (x, y, z0 + 0.25), body_m, "z", 48, 0.02)
        lab = cyl(0.127, 0.08, (x, y, z0 + 0.445), mat(f"p{k}", paints[k], 0.0, 0.35, vary=0.02), "z", 48, 0.004)
        cyl(0.07, 0.08, (x, y, z0 + 0.54), cap_m, "z", 32, 0.01)
        cyl(0.045, 0.1, (x, y, z0 + 0.62), mat(f"c{k}", paints[k], 0.0, 0.3, vary=0.02), "z", 32, 0.008, r2=0.015)
        k += 1
# one bottle lying in front
o = cyl(0.125, 0.5, (0.35, -0.75, 0.125), body_m, "y", 48, 0.02)
cyl(0.127, 0.22, (0.35, -0.75, 0.125), mat("pl", paints[1], 0.0, 0.35, vary=0.02), "y", 48, 0.004)
cyl(0.07, 0.08, (0.35, -1.04, 0.125), cap_m, "y", 32, 0.01)
studio((0, -0.15, 0.22), (2.3, -3.3, 2.5), lens=85, res=(int(os.environ.get("RES", 1200)),) * 2,
       samples=int(os.environ.get("SPP", 96)), floor=(0.55, 0.53, 0.5))
bpy.context.scene.render.filepath = os.environ.get("OUT", "/home/claude/shiftbots/renders/gf_paint_holder.png")
bpy.ops.render.render(write_still=True)
print("saved")
