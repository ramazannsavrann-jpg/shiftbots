"""Repaint a TRELLIS GLB base-colour texture into a clean kit palette (crimson / black / gunmetal / amber).
TRELLIS often washes parts to white; the printed kit is painted anyway, so the render shows the paint scheme.
usage: python3 -I system/ai_repaint.py in.glb out.glb [--white red|grey]"""
import json, struct, sys, io, colorsys
import numpy as np
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
white = "red" if "--white" not in sys.argv else sys.argv[sys.argv.index("--white") + 1]
b = open(src, "rb").read()
L = struct.unpack("<I", b[12:16])[0]; js = json.loads(b[20:20 + L]); bin_hdr = 20 + L
BL = struct.unpack("<I", b[bin_hdr:bin_hdr + 4])[0]; bin0 = bin_hdr + 8; binb = bytearray(b[bin0:bin0 + BL])
PAL = {"red": (172, 14, 22), "black": (22, 22, 25), "metal": (96, 99, 106), "amber": (255, 170, 30)}
for im in js["images"]:
    bv = js["bufferViews"][im["bufferView"]]; o = bv.get("byteOffset", 0); n = bv["byteLength"]
    a = np.asarray(Image.open(io.BytesIO(bytes(binb[o:o + n]))).convert("RGB")).astype(np.float32) / 255
    mx = a.max(-1); mn = a.min(-1); v = mx; s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, bb = a[..., 0], a[..., 1], a[..., 2]
    h = np.zeros_like(v)
    d = np.maximum(mx - mn, 1e-6)
    h = np.where(mx == r, ((g - bb) / d) % 6, np.where(mx == g, (bb - r) / d + 2, (r - g) / d + 4)) * 60
    out = np.zeros_like(a)
    redish = ((h < 22) | (h > 330)) & (s > 0.25)
    amber = (h >= 28) & (h <= 65) & (s > 0.45) & (v > 0.5)
    dark = (v < 0.28) & ~amber
    whiteish = (s < 0.25) & (v > 0.72)
    cls = np.full(v.shape, "metal", dtype=object)
    cls[whiteish] = "red" if white == "red" else "metal"
    cls[redish] = "red"; cls[dark] = "black"; cls[amber] = "amber"
    for k, c in PAL.items():
        m = cls == k
        # keep a little of the original shading so panel detail survives
        shade = np.clip(0.75 + 0.5 * (v - v[m].mean() if m.any() else 0), 0.6, 1.25)[..., None]
        out[m] = (np.array(c, np.float32) / 255 * shade)[m]
    buf = io.BytesIO(); Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(buf, "PNG"); nb = buf.getvalue()
    # replace image bytes: append at end of bin, point bufferView there
    while len(binb) % 4: binb.append(0)
    bv["byteOffset"] = len(binb); bv["byteLength"] = len(nb); binb.extend(nb)
js["buffers"][0]["byteLength"] = len(binb)
for m in js["materials"]:
    m.setdefault("pbrMetallicRoughness", {})["roughnessFactor"] = 0.35
J = json.dumps(js).encode(); J += b" " * ((4 - len(J) % 4) % 4)
while len(binb) % 4: binb.append(0)
out = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(J) + 8 + len(binb)) + struct.pack("<II", len(J), 0x4E4F534A) + J + struct.pack("<II", len(binb), 0x004E4942) + bytes(binb)
open(dst, "wb").write(out); print("ok", dst)
