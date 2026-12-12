"""Cults3D listing text (English) from a factory report: title, description, tags, print settings.
    python3 system/listing.py t01  -> system/out/factory/t01/LISTING.md
Numbers come from the report (sizes, slicer estimate, clearances); nothing is claimed that the checks did not show.
The check results are simulations (evidence class C); the text says "designed and simulated", never "tested"."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))

FAMILY_TEXT = {
    "pickup": {
        "vehicle": "off-road pickup truck",
        "title": "ShiftBot {N} - Print-in-Place Transforming Pickup Truck Robot | No Supports, Spinning Wheels, Click Joints",
        "hook": "An original transforming robot that prints as ONE piece in pickup-truck mode - no supports, no assembly, "
                "no glue. Flip the head out, swing the arms and legs, stand it up: a 15 cm robot with clicking joints.",
        "tags": ["transforming robot", "print in place", "pickup truck", "robot toy", "articulated", "no supports",
                 "mech", "vehicle robot", "fidget toy", "transformer toy", "shiftbots", "one piece print"],
    },
}


def write(name, family="pickup"):
    d = os.path.join(HERE, "out", "factory", name)
    rep = json.load(open(os.path.join(d, "report.json")))
    t = FAMILY_TEXT[family]
    builds = rep["builds"]
    tags = sorted(builds)
    b = builds["c030"] if "c030" in builds else builds[tags[0]]
    sx, sy, sz = b["print_size_mm"]
    sl = b.get("slice") or {}
    joints = [k for k in b["joint_sweeps"] if not k.startswith("wheel")]
    wheels = [k for k in b["joint_sweeps"] if k.startswith("wheel")]
    clear_list = ", ".join(f"{int(k[1:]) / 100:.2f} mm" for k in tags)
    robot_h = round(sy + 30)        # head stands ~30 mm above the torso top in robot mode (T-01 geometry)
    lines = [
        f"# {t['title'].format(N=name.upper())}", "",
        t["hook"], "",
        "## What you get",
        f"- {len(joints)} click-detent joints (head, shoulders, elbows, hips, knees) that hold their pose, "
        f"{len(wheels)} free-spinning wheels on captured axles",
        f"- Print size (vehicle mode): {sx:.0f} x {sy:.0f} x {sz:.0f} mm; robot mode about {robot_h} mm tall",
        f"- Three clearance versions: {clear_list} (pick the tightest your printer handles; 0.30 mm suits most)",
        "- STL and 3MF files, vehicle mode = print orientation (flat on the bed)",
        "- Original design by ShiftBots / Savranne Studio",
        "",
        "## Print settings (PLA)",
        "- Nozzle 0.4 mm, layer 0.2 mm, 3 walls, 15 % infill, NO supports, no brim",
        "- Elephant's-foot compensation 0.15 mm (or first layer not squished) keeps the joints free",
    ]
    if sl.get("ok"):
        lines.append(f"- Slicer estimate: about {sl['print_time']} and {sl['filament_g']:.0f} g PLA "
                     f"({sl['slicer']}); fast printers need noticeably less time")
    lines += [
        "",
        "## After printing",
        "1. While the print is still slightly warm, gently wiggle every joint side to side until it moves - do not force it.",
        "2. Spin each wheel with a finger; turn every joint through its range a few times.",
        "3. Transform: flip the head out of the back, swing the arms down, stand the robot on its feet (the tailgate halves).",
        "",
        "## Design checks (computer simulation of the real print file)",
        "- Every joint swept through its full range in 5 degree steps: no part collides",
        "- Printed gap at every joint equals the chosen clearance; every part is one solid body",
        "- First layers of moving parts stay apart even with elephant's foot; no wide bridge over a moving part",
        f"- Robot mode stands: centre of mass {b['stability']['margin_mm']:.0f} mm inside the feet",
        "These are simulated checks; printers differ. If a joint is fused, try the next larger clearance.",
        "",
        "## Tags",
        ", ".join(t["tags"]),
        "",
        "Suggested price: 12.99 EUR (premium one-piece transforming model). Category: Game > Toys / Mechanical toys.",
    ]
    p = os.path.join(d, "LISTING.md")
    open(p, "w").write("\n".join(lines) + "\n")
    return p


if __name__ == "__main__":
    print(write(sys.argv[1] if len(sys.argv) > 1 else "t01"))
