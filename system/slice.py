"""Slice test with the PrusaSlicer CLI (free, `apt-get install prusa-slicer` on Ubuntu 24.04): print time, filament
grams and a check that it slices without supports. Generic PLA profile: 0.4 mm nozzle, 0.2 mm layers, 3 perimeters,
15 % gyroid, no supports, no brim. The numbers go into the listing ("~X h, ~Y g PLA"); they are slicer estimates
(evidence class C), real printers differ by roughly +-20 %.
    python3 system/slice.py model.stl  -> prints json
"""
import json, os, re, subprocess, sys, tempfile

PROFILE = """
nozzle_diameter = 0.4
filament_diameter = 1.75
layer_height = 0.2
first_layer_height = 0.2
perimeters = 3
top_solid_layers = 5
bottom_solid_layers = 4
fill_density = 15%
fill_pattern = gyroid
support_material = 0
brim_width = 0
skirts = 1
filament_density = 1.24
filament_cost = 20
temperature = 210
first_layer_temperature = 215
bed_temperature = 60
bed_shape = 0x0,250x0,250x210,0x210
max_print_height = 210
gcode_flavor = marlin2
perimeter_speed = 60
external_perimeter_speed = 40
infill_speed = 120
travel_speed = 200
first_layer_speed = 20
machine_max_acceleration_extruding = 4000
default_acceleration = 2500
elefant_foot_compensation = 0.15
"""


def slice_stl(stl):
    exe = "prusa-slicer"
    with tempfile.TemporaryDirectory() as d:
        ini = os.path.join(d, "pla.ini")
        open(ini, "w").write(PROFILE)
        out = os.path.join(d, "out.gcode")
        r = subprocess.run([exe, "--export-gcode", "--load", ini, "--center", "125,105", "--output", out, stl],
                           capture_output=True, text=True, timeout=1800)
        if r.returncode != 0 or not os.path.exists(out):
            return {"ok": False, "error": (r.stderr or r.stdout)[-600:]}
        g = open(out, errors="ignore").read()
    t = re.search(r"estimated printing time \(normal mode\) = (.+)", g)
    grams = re.search(r"filament used \[g\] = ([\d.]+)", g)
    mm = re.search(r"filament used \[mm\] = ([\d.]+)", g)
    layers = len(re.findall(r"^;LAYER_CHANGE", g, re.M))
    return {"ok": True, "slicer": "PrusaSlicer 2.7 CLI, generic PLA 0.2 mm (MK3-class speeds), 3 walls, 15% gyroid, no supports",
            "print_time": t.group(1).strip() if t else None, "filament_g": float(grams.group(1)) if grams else None,
            "filament_m": round(float(mm.group(1)) / 1000, 2) if mm else None, "layers": layers}


if __name__ == "__main__":
    print(json.dumps(slice_stl(sys.argv[1]), indent=1))
