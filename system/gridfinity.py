"""Gridfinity bin generator (own implementation of the open Gridfinity spec, build123d).
Pitch 42 mm, bin footprint 41.5 mm per unit, corner r 3.75, height unit 7 mm,
base profile 0.8 (45 deg) + 1.8 vertical + 2.15 (45 deg) = 4.75 mm."""
from build123d import *

P, GAP, R_OUT, HU = 42.0, 0.5, 3.75, 7.0

def _rr(w, d, r, z):
    return Plane.XY.offset(z) * RectangleRounded(w, d, max(r, 0.05))

def base_unit():
    s0 = _rr(35.6, 35.6, 0.8, 0.0)
    s1 = _rr(37.2, 37.2, 1.6, 0.8)
    s2 = _rr(37.2, 37.2, 1.6, 2.6)
    s3 = _rr(41.5, 41.5, 3.75, 4.75)
    return loft([s0, s1], ruled=True) + loft([s1, s2], ruled=True) + loft([s2, s3], ruled=True)

def bin_body(nx, ny, units, wall=1.2, lip=True):
    W, D = nx * P - GAP, ny * P - GAP
    H = units * HU
    body = Pos(0, 0, 4.75) * extrude(RectangleRounded(W, D, R_OUT), H - 4.75)
    for i in range(nx):
        for j in range(ny):
            body += Pos((i - (nx - 1) / 2) * P, (j - (ny - 1) / 2) * P, 0) * base_unit()
    if lip:  # simplified stacking lip: 4.4 mm band with 45 deg inner chamfer
        band = Pos(0, 0, H) * extrude(RectangleRounded(W, D, R_OUT), 4.4)
        inner_top = _rr(W - 2 * 2.6, D - 2 * 2.6, max(R_OUT - 2.6, 0.5), H + 4.4)
        inner_mid = _rr(W - 2 * 2.6, D - 2 * 2.6, max(R_OUT - 2.6, 0.5), H + 2.6)
        inner_bot = _rr(W - 2 * 2.6 - 3.6, D - 2 * 2.6 - 3.6, 0.5, H)
        band -= loft([inner_bot, inner_mid], ruled=True) + Pos(0, 0, H + 2.6) * extrude(
            RectangleRounded(W - 2 * 2.6, D - 2 * 2.6, max(R_OUT - 2.6, 0.5)), 1.81)
        body += band
    return body, W, D, H

def paint_holder(nx=3, ny=2, units=6, bottle_d=26.0, rows=None):
    """Bin with round pockets for 17 ml dropper paint bottles (+0.6 mm clearance)."""
    body, W, D, H = bin_body(nx, ny, units)
    d = bottle_d + 0.6
    cols, rws = rows or (nx * 1, ny * 1)
    cols = int((W - 4) // (d + 2)); rws = int((D - 4) // (d + 2))
    pockets = []
    for i in range(cols):
        for j in range(rws):
            x = (i - (cols - 1) / 2) * (W - 4) / cols
            y = (j - (rws - 1) / 2) * (D - 4) / rws
            pockets.append(Pos(x, y, 7.0) * Cylinder(d / 2, H, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    for p in pockets:
        body -= p
    # finger slots between pockets for lifting bottles
    body -= Pos(0, 0, H - 6) * Box(W - 10, 6, 20, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return body, (cols, rws, d)

if __name__ == "__main__":
    import sys
    b, info = paint_holder(3, 2, 6)
    export_stl(b, "/home/claude/shiftbots/models/gridfinity/paint_holder_3x2.stl")
    export_step(b, "/home/claude/shiftbots/models/gridfinity/paint_holder_3x2.step")
    print("ok", info, b.volume)
