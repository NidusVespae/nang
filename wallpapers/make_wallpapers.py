"""Generate the 囊 (锦囊, "brocade pouch") home and lock screen wallpapers.

1080x2400 (Galaxy A71 5G). Requires Pillow and the Noto Serif CJK font
(Debian/Ubuntu: `fonts-noto-cjk`). Writes both PNGs next to this script.

    python3 make_wallpapers.py
"""
import math
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

W, H = 1080, 2400
S = 2  # supersample factor
SW, SH = W * S, H * S

INK = (10, 9, 14)
OXBLOOD = (30, 10, 14)
GOLD = (201, 162, 84)
GOLD_DIM = (120, 92, 44)
VERMILION = (142, 30, 28)
VERM_DARK = (78, 14, 16)

FONT = os.environ.get("NANG_FONT", "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc")
FONT_IDX = 2  # SC face


def s(v):
    return v * S


def font(size):
    return ImageFont.truetype(FONT, s(size), index=FONT_IDX)


def bezier(p0, p1, p2, p3, n=60):
    pts = []
    for i in range(n + 1):
        t = i / n
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        pts.append((s(x), s(y)))
    return pts


def background():
    col = Image.new("RGB", (1, SH))
    px = col.load()
    for y in range(SH):
        t = y / SH
        px[0, y] = tuple(int(INK[i] + (OXBLOOD[i] - INK[i]) * t**1.6) for i in range(3))
    return col.resize((SW, SH))


def lattice(alpha=34, step=90):
    """Brocade diamond lattice with small four-petal knots at intersections."""
    layer = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    st = int(s(step))
    col = GOLD + (alpha,)
    for k in range(-SH // st - 2, SW // st + SH // st + 3):
        x0 = k * st
        d.line([(x0, 0), (x0 + SH, SH)], fill=col, width=s(1))
        d.line([(x0, 0), (x0 - SH, SH)], fill=col, width=s(1))
    r = s(5)
    for i in range(-1, SW // st + 2):
        for j in range(-1, 2 * SH // st + 3):
            cx = i * st + (st // 2 if j % 2 else 0)
            cy = j * st // 2
            if (i + j) % 2:
                continue
            for dx, dy in ((r, 0), (-r, 0), (0, r), (0, -r)):
                d.ellipse([cx + dx - r // 2, cy + dy - r // 2, cx + dx + r // 2, cy + dy + r // 2],
                          fill=GOLD + (alpha + 20,))
    return layer


def vignette(strength=170):
    mask = Image.new("L", (SW, SH), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse([-SW * 0.35, -SH * 0.2, SW * 1.35, SH * 1.2], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(s(160)))
    dark = Image.new("RGBA", (SW, SH), (0, 0, 0, strength))
    dark.putalpha(ImageChops.invert(mask).point(lambda v: v * strength // 255))
    return dark


def pouch_layer(cx, top, scale=1.0):
    """Brocade pouch tied with a gold cord. Coordinates in 1080-space."""
    def P(x, y):
        return (cx + x * scale, top + y * scale)

    layer = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))

    # Body outline
    left = bezier(P(-75, 140), P(-125, 215), P(-305, 300), P(-285, 480))
    left += bezier(P(-285, 480), P(-268, 615), P(-150, 690), P(0, 690))
    right = [(s(2 * cx) - x, y) for x, y in reversed(left)]
    body = left + right

    # Ruffled top above the neck
    rl = bezier(P(-75, 140), P(-110, 105), P(-175, 60), P(-168, 0))
    rr = [(s(2 * cx) - x, y) for x, y in reversed(rl)]
    wave = []
    n = 80
    for i in range(n + 1):
        t = i / n
        x = -168 + 336 * t
        y = -14 * math.sin(t * math.pi * 6) - 6
        wave.append((s(cx + x * scale), s(top + y * scale)))
    ruffle = rl + wave + rr

    mask = Image.new("L", (SW, SH), 0)
    md = ImageDraw.Draw(mask)
    md.polygon(body, fill=255)
    md.polygon(ruffle, fill=255)

    # Fill: vermilion with soft left-side highlight
    fill = Image.new("RGBA", (SW, SH), VERM_DARK + (255,))
    hl = Image.new("L", (SW, SH), 0)
    hd = ImageDraw.Draw(hl)
    hx, hy = P(-80, 360)
    hd.ellipse([s(hx - 230 * scale), s(hy - 300 * scale), s(hx + 200 * scale), s(hy + 280 * scale)], fill=255)
    hl = hl.filter(ImageFilter.GaussianBlur(s(90 * scale)))
    bright = Image.new("RGBA", (SW, SH), VERMILION + (255,))
    fill = Image.composite(bright, fill, hl)

    # Brocade pattern inside the pouch
    pat = lattice(alpha=70, step=46 * scale)
    fill = Image.alpha_composite(fill, pat)

    layer.paste(fill, (0, 0), mask)

    d = ImageDraw.Draw(layer)
    # Gold outlines
    d.line(body + [body[0]], fill=GOLD + (255,), width=s(4), joint="curve")
    d.line(ruffle + [ruffle[0]], fill=GOLD + (255,), width=s(4), joint="curve")
    # Ruffle fold lines
    for fx in (-110, -55, 0, 55, 110):
        a = P(fx * 0.45, 135)
        b = P(fx, 10)
        d.line([(s(a[0]), s(a[1])), (s(b[0]), s(b[1]))], fill=GOLD_DIM + (200,), width=s(2))

    # Cord around the neck
    n0, n1 = P(-92, 132), P(92, 150)
    d.rounded_rectangle([s(n0[0]), s(n0[1]), s(n1[0]), s(n1[1])], radius=s(8), fill=GOLD + (255,))
    # Knot
    k = P(0, 141)
    kr = 24 * scale
    d.ellipse([s(k[0] - kr), s(k[1] - kr), s(k[0] + kr), s(k[1] + kr)], fill=GOLD + (255,),
              outline=GOLD_DIM + (255,), width=s(3))
    # Hanging cords and tassels
    for side in (-1, 1):
        pts = bezier(k, P(side * 40, 200), P(side * 95, 250), P(side * 120, 330), n=40)
        d.line(pts, fill=GOLD + (255,), width=s(5), joint="curve")
        tx, ty = P(side * 120, 330)
        bead = 12 * scale
        d.ellipse([s(tx - bead), s(ty - bead), s(tx + bead), s(ty + bead)], fill=GOLD + (255,))
        tl = 95 * scale
        tw = 26 * scale
        d.polygon([(s(tx - 8 * scale), s(ty + bead)), (s(tx + 8 * scale), s(ty + bead)),
                   (s(tx + tw), s(ty + bead + tl)), (s(tx - tw), s(ty + bead + tl))], fill=GOLD + (235,))
        for f in range(-3, 4):
            fx = tx + f * tw / 3.5
            d.line([(s(tx + f * 2 * scale), s(ty + bead + 10 * scale)), (s(fx), s(ty + bead + tl))],
                   fill=GOLD_DIM + (255,), width=s(1))

    # Medallion with 囊
    m = P(0, 470)
    mr = 92 * scale
    d.ellipse([s(m[0] - mr), s(m[1] - mr), s(m[0] + mr), s(m[1] + mr)], fill=VERM_DARK + (255,),
              outline=GOLD + (255,), width=s(5))
    ir = mr - 14 * scale
    d.ellipse([s(m[0] - ir), s(m[1] - ir), s(m[0] + ir), s(m[1] + ir)], outline=GOLD_DIM + (255,), width=s(2))
    f = font(int(104 * scale))
    d.text((s(m[0]), s(m[1])), "囊", font=f, fill=GOLD + (255,), anchor="mm")

    # Soft drop shadow
    shadow = mask.filter(ImageFilter.GaussianBlur(s(30)))
    sh = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    sh.putalpha(shadow.point(lambda v: v * 150 // 255))
    sh = ImageChops.offset(sh, 0, s(24))
    return Image.alpha_composite(sh, layer)


def caption(img, y, title, sub):
    d = ImageDraw.Draw(img)
    d.text((s(W // 2), s(y)), title, font=font(60), fill=GOLD + (255,), anchor="mm")
    d.text((s(W // 2), s(y + 82)), sub, font=font(34), fill=GOLD_DIM + (255,), anchor="mm")
    # thin rule with diamond
    yy = s(y + 40)
    d.line([(s(W // 2 - 150), yy), (s(W // 2 - 18), yy)], fill=GOLD_DIM + (255,), width=s(1))
    d.line([(s(W // 2 + 18), yy), (s(W // 2 + 150), yy)], fill=GOLD_DIM + (255,), width=s(1))
    r = s(6)
    cx = s(W // 2)
    d.polygon([(cx, yy - r), (cx + r, yy), (cx, yy + r), (cx - r, yy)], fill=GOLD + (255,))


def make_lock():
    img = background().convert("RGBA")
    img = Image.alpha_composite(img, lattice(alpha=26))
    img = Image.alpha_composite(img, vignette())
    img = Image.alpha_composite(img, pouch_layer(cx=540, top=1120, scale=1.0))
    caption(img, 1940, "锦 囊", "临 危 方 启")
    return img.resize((W, H), Image.LANCZOS).convert("RGB")


def make_home():
    img = background().convert("RGBA")
    img = Image.alpha_composite(img, lattice(alpha=20))
    wm = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(wm)
    d.text((s(W // 2), s(1150)), "囊", font=font(760), fill=GOLD + (22,), anchor="mm")
    img = Image.alpha_composite(img, wm)
    img = Image.alpha_composite(img, vignette(strength=200))
    return img.resize((W, H), Image.LANCZOS).convert("RGB")


OUT = os.path.dirname(os.path.abspath(__file__))


if __name__ == "__main__":
    make_lock().save(os.path.join(OUT, "nang_lock.png"), optimize=True)
    make_home().save(os.path.join(OUT, "nang_home.png"), optimize=True)
    print("ok")
