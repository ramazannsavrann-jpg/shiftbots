import sys, os, json
sys.path.insert(0, "/home/claude/shiftbots/models/fantasy"); sys.path.insert(0, "/home/claude/shiftbots/system")
import bpy
import pieces_f as F
import printexport as PX
OUT = "/home/claude/shiftbots/models/fantasy/stl"; os.makedirs(OUT, exist_ok=True)
rep = {}
for name, fn in F.PIECESF:
    for o in list(bpy.data.objects):
        if o.type in ("MESH", "EMPTY"): bpy.data.objects.remove(o, do_unlink=True)
    root = fn()
    for o in list(bpy.data.objects):
        if o.parent is None and o is not root and o.type == "MESH": o.parent = root
    rep[name] = PX.export_root(root, f"{OUT}/{name}.stl"); print(name, rep[name])
json.dump(rep, open(f"{OUT}/report.json", "w"), indent=1)
