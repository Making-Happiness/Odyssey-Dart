"""Odyssey's app icon, rebuilt from the owner's reference image.

The black mark (ring + home dot, with its soft shading and shadow) is lifted
straight from the reference. The mint tile with its lime corner arcs is
redrawn so it can be any size and bleed past the edges, which Android's
adaptive icons need (each launcher cuts its own shape).

Usage (from the project root): py tool/icon/make_icon.py tool/icon/reference.webp . [preview.png]
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

REF, ROOT = sys.argv[1], pathlib.Path(sys.argv[2])
PREVIEW = sys.argv[3] if len(sys.argv) > 3 else None

# The reference tile, in image pixels.
TX0, TY0, TW, TH = 121, 118, 1010, 974


def norm(x, y):
    return ((x - TX0) / TW, (y - TY0) / TH)


def circle3(p1, p2, p3):
    (x1, y1), (x2, y2), (x3, y3) = p1, p2, p3
    d = 2 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
    ux = ((x1**2 + y1**2) * (y2 - y3) + (x2**2 + y2**2) * (y3 - y1) + (x3**2 + y3**2) * (y1 - y2)) / d
    uy = ((x1**2 + y1**2) * (x3 - x2) + (x2**2 + y2**2) * (x1 - x3) + (x3**2 + y3**2) * (x2 - x1)) / d
    return ux, uy, math.hypot(x1 - ux, y1 - uy)


# Arc edges measured on the reference, as tile coordinates (0..1).
TL_LIME = circle3(norm(593, 118), norm(121, 386), norm(350, 329))
_tl_c = TL_LIME[:2]
TL_PALE = (_tl_c[0], _tl_c[1], math.hypot(norm(780, 118)[0] - _tl_c[0], norm(780, 118)[1] - _tl_c[1]))
BR_DEEP = circle3(norm(771, 1092), norm(1131, 828), norm(932, 911))
BR_LIGHT = circle3(norm(673, 1092), norm(1131, 683), norm(1313 - 689 * 0.7071, 1347 - 689 * 0.7071))

BG_A = np.array([247, 249, 244.0])   # top right
BG_B = np.array([240, 245, 233.0])   # bottom left
TL_DEEP = np.array([186, 246, 52.0])
TL_EDGE = np.array([206, 251, 96.0])
TL_PALE_C = np.array([238, 250, 214.0])
BR_DEEP_C = np.array([168, 236, 30.0])
BR_DEEP_EDGE = np.array([180, 241, 52.0])
BR_LIGHT_C = np.array([214, 248, 150.0])


def background(size, inset):
    """The tile's surface, `size` px square. The tile's own square (0..1)
    sits `inset` of the way in from each side; outside it the design
    simply carries on, so it can be cropped to any launcher shape."""
    ss = 3
    n = size * ss
    span = 1 - 2 * inset
    idx = (np.arange(n) + 0.5) / n
    u = (idx - inset) / span
    U, V = np.meshgrid(u, u)
    img = np.zeros((n, n, 3))
    # Background: a soft diagonal fade.
    t = np.clip((V - U + 1) / 2, 0, 1)[..., None]
    img[:] = BG_A * (1 - t) + BG_B * t

    def disc(c):
        return np.hypot(U - c[0], V - c[1])

    # Top left: pale band, then lime that lightens towards its edge.
    d = disc(TL_PALE)
    img[d < TL_PALE[2]] = TL_PALE_C
    d = disc(TL_LIME)
    inside = d < TL_LIME[2]
    k = np.clip((d - (TL_LIME[2] - 0.14)) / 0.14, 0, 1)[..., None] ** 1.5
    lime = TL_DEEP * (1 - k) + TL_EDGE * k
    img[inside] = lime[inside]
    # Bottom right: light lime ring around deep lime.
    d = disc(BR_LIGHT)
    img[d < BR_LIGHT[2]] = BR_LIGHT_C
    d = disc(BR_DEEP)
    inside = d < BR_DEEP[2]
    k = np.clip((d - (BR_DEEP[2] - 0.12)) / 0.12, 0, 1)[..., None] ** 1.5
    deep = BR_DEEP_C * (1 - k) + BR_DEEP_EDGE * k
    img[inside] = deep[inside]
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGB')
    return out.resize((size, size), Image.LANCZOS)


def lift_mark():
    """The mark from the reference, with an alpha channel. Only the mark's
    own shape (plus a narrow margin for its soft shadow) is taken, so none
    of the lime around it comes along."""
    ref_img = Image.open(REF).convert('RGB')
    ref = np.asarray(ref_img).astype(float)
    x0, y0, x1, y1 = 290, 280, 960, 920
    crop = ref[y0:y1, x0:x1]
    lum = crop @ np.array([0.299, 0.587, 0.114])
    core = Image.fromarray(((lum < 110) * 255).astype(np.uint8), 'L')
    # The shadow reaches a little past the edge; fade out over that margin.
    reach = core.filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(6))
    reach = np.asarray(reach).astype(float) / 255
    bg = np.array([245, 248, 240.0])
    bg_l = bg @ np.array([0.299, 0.587, 0.114])
    ink = 24.0
    a = np.clip((bg_l - lum) / (bg_l - ink), 0, 1) * reach
    sat = crop.max(2) - crop.min(2)
    a[(sat > 28) & (lum > 110)] = 0  # lime, not shadow
    a[a < 0.03] = 0
    safe = np.maximum(a, 1e-4)[..., None]
    rgb = np.clip((crop - (1 - a[..., None]) * bg) / safe, 0, 255)
    rgba = np.dstack([rgb, a * 255]).astype(np.uint8)
    mark = Image.fromarray(rgba, 'RGBA')
    box = mark.getbbox()
    global MARK_OFFSET
    MARK_OFFSET = (x0 + box[0], y0 + box[1])
    return mark.crop(box)


MARK = lift_mark()
# Where the mark sits on the reference tile: centre and width, as tile units.
_bb = (290, 280)
MARK_W = MARK.width / TW
MARK_C = norm(MARK_OFFSET[0] + MARK.width / 2, MARK_OFFSET[1] + MARK.height / 2)


def place_mark(canvas, size, inset, scale=1.0, solid=False):
    span = 1 - 2 * inset
    w = round(MARK_W * span * size * scale)
    h = round(MARK.height / MARK.width * w)
    m = MARK.resize((w, h), Image.LANCZOS)
    if solid:  # one flat colour, no shadow (for themed icons)
        alpha = m.getchannel('A').point(lambda v: 255 if v > 150 else 0)
        alpha = alpha.filter(ImageFilter.GaussianBlur(0.6))
        m = Image.new('RGBA', m.size, (0, 0, 0, 255))
        m.putalpha(alpha)
    cx = (inset + MARK_C[0] * span) * size
    cy = (inset + MARK_C[1] * span) * size
    canvas.alpha_composite(m, (round(cx - w / 2), round(cy - h / 2)))
    return canvas


def rounded(img, radius_frac=0.225):
    size = img.width
    ss = 4
    mask = Image.new('L', (size * ss, size * ss), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, size * ss - 1, size * ss - 1], radius=radius_frac * size * ss, fill=255)
    mask = mask.resize((size, size), Image.LANCZOS)
    out = img.convert('RGBA')
    out.putalpha(mask)
    return out


def tile_icon(size):
    """The finished square icon with rounded corners (legacy Android, web)."""
    bg = background(size, 0).convert('RGBA')
    return rounded(place_mark(bg, size, 0))


def full_bleed(size, inset):
    bg = background(size, inset).convert('RGBA')
    return place_mark(bg, size, inset)


res = ROOT / 'android/app/src/main/res'
densities = {'mdpi': 1, 'hdpi': 1.5, 'xhdpi': 2, 'xxhdpi': 3, 'xxxhdpi': 4}
ADAPTIVE_INSET = 18 / 108  # the launcher shows the middle 72dp of 108dp
for folder, k in densities.items():
    d = res / f'mipmap-{folder}'
    tile_icon(round(48 * k)).save(d / 'ic_launcher.png')
    a = round(108 * k)
    background(a, ADAPTIVE_INSET).save(d / 'ic_launcher_background.png')
    fg = Image.new('RGBA', (a, a), (0, 0, 0, 0))
    place_mark(fg, a, ADAPTIVE_INSET).save(d / 'ic_launcher_foreground.png')
    mono = Image.new('RGBA', (a, a), (0, 0, 0, 0))
    place_mark(mono, a, ADAPTIVE_INSET, solid=True).save(d / 'ic_launcher_monochrome.png')

web = ROOT / 'web'
tile_icon(32).save(web / 'favicon.png')
tile_icon(192).save(web / 'icons/Icon-192.png')
tile_icon(512).save(web / 'icons/Icon-512.png')
full_bleed(192, 0.1).save(web / 'icons/Icon-maskable-192.png')
full_bleed(512, 0.1).save(web / 'icons/Icon-maskable-512.png')

if PREVIEW:
    ref = Image.open(REF).convert('RGB').crop((TX0, TY0, TX0 + TW, TY0 + TH)).resize((400, 400))
    ours = tile_icon(400)
    circle = full_bleed(400, ADAPTIVE_INSET)
    m = Image.new('L', (400, 400), 0)
    ImageDraw.Draw(m).ellipse([400 / 6, 400 / 6, 400 * 5 / 6, 400 * 5 / 6], fill=255)
    circ = Image.new('RGBA', (400, 400), (0, 0, 0, 0))
    circ.paste(circle, (0, 0), m)
    circ = circ.crop((66, 66, 334, 334)).resize((300, 300), Image.LANCZOS)
    small = tile_icon(48).resize((96, 96), Image.NEAREST)
    sheet = Image.new('RGBA', (1300, 440), (30, 30, 30, 255))
    sheet.paste(ref, (20, 20))
    sheet.alpha_composite(ours, (440, 20))
    sheet.alpha_composite(circ, (860, 20))
    sheet.alpha_composite(small, (1180, 20))
    sheet.alpha_composite(tile_icon(48), (1200, 140))
    sheet.save(PREVIEW)
print('icons written; mark', MARK.size)
