import sys, os
sys.path.insert(0, "/home/claude/shiftbots/models/fantasy")
import bpy
import camp as Cp
from pieces import mm
from kit import studio
for o in list(bpy.data.objects):
    if o.type in ("MESH", "EMPTY"): bpy.data.objects.remove(o, do_unlink=True)
Cp.tent(-32, 30, 15); Cp.tent(30, 34, -20, m=Cp.CANVAS2, L=34, W=28, H=20); Cp.campfire(0, -2, 0); Cp.cook_pot(-30, -12, 0)
Cp.bedrolls(28, -8, 30); Cp.log_seat(0, -28, 0); Cp.signpost(62, 0, 0); Cp.supply_cart(-62, 2, 70)
studio(mm(0, 5, 12), mm(120, -235, 165), lens=66, res=(int(os.environ.get("RES", 1000)),) * 2,
       samples=int(os.environ.get("SPP", 48)), floor=(0.12, 0.1, 0.07), key=0.35)
bpy.context.scene.render.filepath = "/home/claude/shiftbots/renders/camp.png"
bpy.ops.render.render(write_still=True); print("saved")
