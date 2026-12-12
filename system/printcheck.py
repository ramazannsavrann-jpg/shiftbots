"""Print-risk checks for print-in-place assemblies (print pose, Z up, bed at z = 0). Evidence class C (geometry only).

first_layer(parts):  the bottom layers of different parts, each grown by the elephant's-foot allowance (EF), must not
                     touch -> otherwise the first layers fuse two parts that should move.
ceilings(parts):     a downward-facing surface that has ANOTHER part less than DEPTH mm below it prints as an overhang
                     or bridge over a thin gap; it sags and fuses. Small strips (pin bottoms, < SPAN_OK mm wide) are the
                     normal print-in-place hinge case; wider zones are reported as risks with their span.
Both return (ok, report). Used by system/factory.py.
"""
from manifold3d import Manifold as M, CrossSection as CS

EF = 0.15          # elephant's foot: first layers bulge ~0.1-0.2 mm outward
Z_FIRST = (0.1, 0.3, 0.5)
DEPTH = 1.2        # look this far below each part's lower surfaces
SPAN_OK = 4.0      # a fused-gap zone narrower than this (both directions) is a normal pin/knuckle strip (pins: 3.6 mm)
SPAN_FAIL = 6.0    # wider than this in both directions = real bridge over a gap -> fail


def _bb(m):
    b = m.bounding_box()
    return b


def _overlap(b1, b2, pad=0.0, dz=0.0):
    return all(b1[i] - pad <= b2[i + 3] and b2[i] <= b1[i + 3] + pad for i in range(2)) and \
        b1[2] - dz <= b2[5] and b2[2] <= b1[5]


def first_layer(parts, ef=EF):
    names = list(parts)
    hits = []
    for z in Z_FIRST:
        sec = {}
        for n in names:
            cs = parts[n].slice(z)
            if cs.area() > 1e-6:
                sec[n] = cs.offset(ef, CS.JoinType.Round if hasattr(CS, "JoinType") else 2)
        ks = list(sec)
        for i in range(len(ks)):
            for k in range(i + 1, len(ks)):
                a = (sec[ks[i]] ^ sec[ks[k]]).area()
                if a > 1e-4:
                    hits.append({"z": z, "parts": [ks[i], ks[k]], "area_mm2": round(a, 3)})
    return len(hits) == 0, {"elephant_foot_mm": ef, "touching": hits}


def ceilings(parts, depth=DEPTH, steps=6):
    names = list(parts)
    bbs = {n: _bb(parts[n]) for n in names}
    risks, strips = [], 0
    for a in names:
        A = parts[a]
        sweep = None
        for k in range(1, steps + 1):
            t = A.translate([0, 0, -depth * k / steps])
            sweep = t if sweep is None else sweep + t
        below = sweep - A
        bb = _bb(below)
        for b in names:
            if b == a or not _overlap(bb, bbs[b]):
                continue
            hit = below ^ parts[b]
            if hit.volume() < 1e-4:
                continue
            for comp in hit.decompose():
                if comp.volume() < 1e-4:
                    continue
                cb = comp.bounding_box()
                ex, ey = cb[3] - cb[0], cb[4] - cb[1]
                span = min(ex, ey)
                if span < SPAN_OK:
                    strips += 1
                    continue
                risks.append({"ceiling": a, "below": b, "span_mm": round(span, 2), "length_mm": round(max(ex, ey), 2),
                              "z": round(cb[5], 2), "xy": [round((cb[0] + cb[3]) / 2, 1), round((cb[1] + cb[4]) / 2, 1)]})
    ok = all(r["span_mm"] <= SPAN_FAIL for r in risks)
    return ok, {"depth_mm": depth, "narrow_strips_ok": strips, "risks": sorted(risks, key=lambda r: -r["span_mm"])}


if __name__ == "__main__":
    import json, os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import factory as F
    parts, joints, _ = F.make("pickup", 1.0, float(os.environ.get("CLEAR", 0.30)), round_r=0)
    print(json.dumps({"first_layer": first_layer(parts)[1], "ceilings": ceilings(parts)[1]}, indent=1))
