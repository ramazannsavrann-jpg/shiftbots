import sys, os
sys.path.insert(0, "/home/claude/shiftbots/models/fantasy")
import bpy
import dungeon as Dg
from pieces import mm
from kit import studio
for o in list(bpy.data.objects):
    if o.type in ("MESH", "EMPTY"): bpy.data.objects.remove(o, do_unlink=True)
Dg.throne(0, 30, 0); Dg.pillar(-30, 30, 0); Dg.pillar(30, 30, 0); Dg.bookcase(-55, 20, 25)
Dg.weapon_rack(55, 18, -25); Dg.altar(0, -8, 0); Dg.brazier(-28, -10, 0); Dg.brazier(28, -10, 0); Dg.treasure(-12, -38, 0)
studio(mm(0, 5, 15), mm(160, -290, 210), lens=68, res=(int(os.environ.get("RES", 1000)),) * 2,
       samples=int(os.environ.get("SPP", 48)), floor=(0.05, 0.05, 0.055), key=0.3)
bpy.context.scene.render.filepath = "/home/claude/shiftbots/renders/dungeon.png"
bpy.ops.render.render(write_still=True); print("saved")
