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


def door(path, name="RIDGEBACK", fg=(245, 245, 240, 255), accent=(20, 20, 22, 255)):
    """Side graphic: slanted name + speed slashes (vehicle doors / robot forearms)."""
    W, H = 2048, 512
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k in range(4):                      # speed slashes behind the name
        x0 = 40 + k * 70
        d.polygon([(x0, 400), (x0 + 46, 400), (x0 + 150, 110), (x0 + 104, 110)], fill=accent)
    d.text((340, 250), name, font=_f(FONT_BI, 230), fill=fg, anchor="lm")
    d.text((350, 420), "SHIFTBOTS  //  T-03  ALL-TERRAIN DIVISION", font=_f(FONT_M, 64), fill=fg, anchor="lm")
    im.save(path)


def bed(path, fg=(245, 245, 240, 255)):
    W, H = 1024, 256
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((W // 2, H // 2), "4X4  OFF-ROAD", font=_f(FONT_BI, 150), fill=fg, anchor="mm")
    im.save(path)


def tail(path, fg=(245, 245, 240, 255)):
    """Split tailgate (one panel per foot): '4X4' badge on the left panel, 'RIDGEBACK' on the right; the seam
    between the feet falls in the empty middle of the image (x = 0)."""
    W, H = 2048, 256
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((W // 4 + 20, H // 2), "4X4", font=_f(FONT_BI, 150), fill=fg, anchor="mm")
    d.text((3 * W // 4 - 10, H // 2), "RIDGEBACK", font=_f(FONT_BI, 120), fill=fg, anchor="mm")
    im.save(path)


def tyre(path, fg=(205, 205, 200, 255)):
    """Sidewall lettering, unrolled: u = angle, v = radius (inner -> outer)."""
    W, H = 4096, 256
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    txt = "SHIFTBOTS  TERRA-GRIP  A/T"
    for k in range(2):
        d.text((W // 4 + k * W // 2, H // 2), txt, font=_f(FONT_B, 150), fill=fg, anchor="mm")
    im = im.transpose(Image.FLIP_TOP_BOTTOM)
    im.save(path)


def make_all(out):
    os.makedirs(out, exist_ok=True)
    files = {}
    for k, fn in (("door", door), ("bed", bed), ("tail", tail), ("tyre", tyre)):
        p = os.path.join(out, k + ".png")
        fn(p)
        files[k] = p
    return files


if __name__ == "__main__":
    print(make_all(sys.argv[1] if len(sys.argv) > 1 else "/tmp/decals"))
