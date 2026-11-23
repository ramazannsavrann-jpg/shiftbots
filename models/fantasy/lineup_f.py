import sys, os
sys.path.insert(0, "/home/claude/shiftbots/models/fantasy")
import bpy
import pieces_f as F
from pieces import mm
from kit import studio
for o in list(bpy.data.objects):
    if o.type in ("MESH", "EMPTY"): bpy.data.objects.remove(o, do_unlink=True)
F.ruin_wall(-50, 45, 0); F.fence(25, 45, 0); F.well(65, 15, 20)
F.table(-25, 10, 5); F.bench(-25, -6, 5); F.crate(-62, 8, 15); F.barrel(15, 10, 0); F.barrel(30, 0, 0)
F.chest(-5, -32, -10); F.hay_bales(40, -35, 25); F.crate(-50, -30, -20)
studio(mm(5, 5, 15), mm(180, -300, 220), lens=70, res=(int(os.environ.get("RES", 1000)),) * 2,
       samples=int(os.environ.get("SPP", 48)), floor=(0.12, 0.1, 0.07), key=0.42)
bpy.context.scene.render.filepath = "/home/claude/shiftbots/renders/medieval_village.png"
bpy.ops.render.render(write_still=True); print("saved")
