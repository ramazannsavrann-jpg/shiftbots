import sys, os, json
sys.path.insert(0, "/home/claude/shiftbots/models/fantasy"); sys.path.insert(0, "/home/claude/shiftbots/system")
import bpy
import dungeon as G
import printexport as PX
OUT = "/home/claude/shiftbots/models/fantasy/stl_dungeon"; os.makedirs(OUT, exist_ok=True)
rep = {}
only = os.environ.get("ONLY")
for name, fn in G.PIECESD:
    if only and name != only: continue
    for o in list(bpy.data.objects):
        if o.type in ("MESH", "EMPTY"): bpy.data.objects.remove(o, do_unlink=True)
    root = fn()
    for o in list(bpy.data.objects):
        if o.parent is None and o is not root and o.type == "MESH": o.parent = root
    if name == "bookcase":            # print on its back: shelf openings face up, no bridges
        root.rotation_euler = (-1.5708, 0, 0); bpy.context.view_layer.update()
    r = PX.export_root(root, f"{OUT}/{name}.stl"); rep[name] = r
    print(name, {k: r[k] for k in ("split_parts", "size_mm", "manifold_ok", "components_dropped", "overhang_area_mm2") if k in r})
json.dump(rep, open(f"{OUT}/report.json", "w"), indent=1)
