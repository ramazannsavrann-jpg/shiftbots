"""Decal artwork for the premium renderer (PIL, RGBA, transparent background). Original ShiftBots graphics only.
    python3 system/decals.py OUTDIR  -> door.png bed.png tail.png tyre.png
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

FD = "/usr/share/fonts/opentype/inter/"
FONT_BI = FD + "Inter-BlackItalic.otf"
FONT_B = FD + "InterDisplay-Black.otf"
FONT_M = FD + "Inter-SemiBold.otf" if os.path.exists(FD + "Inter-SemiBold.otf") else FONT_B


def _f(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)


TEXT = {"ridgeback": dict(name="RIDGEBACK", sub="SHIFTBOTS  //  T-03  ALL-TERRAIN DIVISION", bed="4X4  OFF-ROAD", tl="4X4", tr="RIDGEBACK", tyre="SHIFTBOTS  TERRA-GRIP  A/T", num=None),
        "sirocco": dict(name="SIROCCO", sub="SHIFTBOTS  //  T-04  DESERT RAID", bed="FLAT-4  AIR-COOLED", tl="04", tr="SIROCCO", tyre="SHIFTBOTS  DUNE-CLAW  X/T", num="04")}
TEXT["sirocco2"] = TEXT["sirocco"]
TEXT["dune"] = dict(name="DUNE RUNNER", sub="SHIFTBOTS  //  T-06  BUGGY DIVISION", bed="ROLL CAGE", tl="06", tr="DUNE", tyre="SHIFTBOTS  DUNE-CLAW  X/T", num="06")
FAMILY = ["ridgeback"]


def door(path, name=None, fg=(245, 245, 240, 255), accent=(20, 20, 22, 255)):
    """Side graphic: slanted name + speed slashes (vehicle doors / robot forearms)."""
    T = TEXT[FAMILY[0]]
    name = name or T["name"]
    W, H = 2048, 512
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x_txt = 340
    if T["num"]:                            # race number roundel (white disc, black number)
        d.ellipse([30, 50, 430, 450], fill=fg)
        d.ellipse([46, 66, 414, 434], outline=accent, width=10)
        d.text((230, 255), T["num"], font=_f(FONT_B, 250), fill=accent, anchor="mm")
        x_txt = 480
        for k in range(3):
            x0 = 1700 + k * 80
            d.polygon([(x0, 400), (x0 + 50, 400), (x0 + 160, 110), (x0 + 110, 110)], fill=(214, 74, 10, 255))
    else:
        for k in range(4):                      # speed slashes behind the name
            x0 = 40 + k * 70
            d.polygon([(x0, 400), (x0 + 46, 400), (x0 + 150, 110), (x0 + 104, 110)], fill=accent)
    d.text((x_txt, 230), name, font=_f(FONT_BI, 220), fill=fg, anchor="lm")
    d.text((x_txt + 10, 410), T["sub"], font=_f(FONT_M, 56), fill=fg, anchor="lm")
    im.save(path)


def bed(path, fg=(245, 245, 240, 255)):
    W, H = 1024, 256
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((W // 2, H // 2), TEXT[FAMILY[0]]["bed"], font=_f(FONT_BI, 120), fill=fg, anchor="mm")
    im.save(path)


def tail(path, fg=(245, 245, 240, 255)):
    """Split tailgate (one panel per foot): '4X4' badge on the left panel, 'RIDGEBACK' on the right; the seam
    between the feet falls in the empty middle of the image (x = 0)."""
    W, H = 2048, 256
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((W // 4 + 20, H // 2), TEXT[FAMILY[0]]["tl"], font=_f(FONT_BI, 150), fill=fg, anchor="mm")
    d.text((3 * W // 4 - 10, H // 2), TEXT[FAMILY[0]]["tr"], font=_f(FONT_BI, 120), fill=fg, anchor="mm")
    im.save(path)


def tyre(path, fg=(205, 205, 200, 255)):
    """Sidewall lettering, unrolled: u = angle, v = radius (inner -> outer)."""
    W, H = 4096, 256
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    txt = TEXT[FAMILY[0]]["tyre"]
    for k in range(2):
        d.text((W // 4 + k * W // 2, H // 2), txt, font=_f(FONT_B, 150), fill=fg, anchor="mm")
    im = im.transpose(Image.FLIP_TOP_BOTTOM)
    im.save(path)


def make_all(out, family=None):
    if family:
        FAMILY[0] = family
    out = os.path.join(out, FAMILY[0])
    os.makedirs(out, exist_ok=True)
    files = {}
    for k, fn in (("door", door), ("bed", bed), ("tail", tail), ("tyre", tyre)):
        p = os.path.join(out, k + ".png")
        fn(p)
        files[k] = p
    return files


if __name__ == "__main__":
    print(make_all(sys.argv[1] if len(sys.argv) > 1 else "/tmp/decals"))
