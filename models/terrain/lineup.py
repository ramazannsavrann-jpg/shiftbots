import sys, os
sys.path.insert(0, "/home/claude/shiftbots/models/terrain")
import bpy, math
import pieces as P
from kit import studio, cyl, mat
for o in list(bpy.data.objects):
    if o.type in ("MESH", "EMPTY"): bpy.data.objects.remove(o, do_unlink=True)
# floor plate under all
P.barricade(-40, 30, 0, 60); P.barricade(35, 30, 0, 32)
P.crate(-62, -5, 0, 10, 25); P.crate(-30, -5, 0, -8, 18); P.crate_damaged(-2, -5, 0, 15, 25)
P.barrel(25, -5, 0); P.barrel_damaged(48, -5, 0); P.barrel_stack(70, 22, -10)
P.generator(-50, -45, 10); P.ammo_box(-15, -40, -15); P.vent_tile(20, -42, 0)
cyl(12.5 * P.M, 3.2 * P.M, P.mm(60, -40, 1.6), mat("base", (0.03, 0.03, 0.03), 0.0, 0.5, vary=0.05), "z", 48, 0.004)
studio(P.mm(5, -5, 8), P.mm(140, -260, 200), lens=70, res=(int(os.environ.get("RES", 1100)),) * 2,
       samples=int(os.environ.get("SPP", 80)), floor=(0.06, 0.062, 0.068), key=0.6)
bpy.context.scene.render.filepath = os.environ.get("OUT", "/home/claude/shiftbots/renders/terrain_lineup.png")
bpy.ops.render.render(write_still=True); print("saved")
