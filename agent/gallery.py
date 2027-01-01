"""Ten high-end template looks, drawn with gfx.py. Preview stills only.
python3 gallery.py out_dir
"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import gfx
from gfx import G, W, H, SS, vgrad, radial, mixc, lighten, darken
import render_reel as rr
import render_reel5 as r5

SKIN = (228, 188, 156)


def pose(depth=0.62, dx=70):
    P = r5.pose(depth, 0, 0, 0)
    out = {}
    for k, v in P.items():
        out[k] = (v[0] + dx, v[1]) if v is not None else None
    return out


def torso_pts(P, n=8):
    return [r5._bez((P["H"][0], P["H"][1]), (P["C"][0], P["C"][1]), (P["S"][0], P["S"][1]), i / n) for i in range(n + 1)]


def tube_figure(g, P, shirt, pants, skin=SKIN, rim=None, plate=True, chrome=False):
    g.tube(P["heel"], P["toe"], 34, (235, 238, 245), rim)
    g.tube(P["A"], P["K"], 58, pants, rim)
    g.tube(P["K"], P["H"], 76, pants, rim)
    g.tube(P["H"], P["S"], 104, shirt, rim)
    g.tube(P["S"], P["el"], 38, skin, rim)
    g.tube(P["el"], P["hand"], 32, skin, rim)
    g.tube(P["S"], P["head"], 32, skin, rim)
    hc = P["head"]
    g.circ(darken(hc, 0) if False else hc, 50, fill=darken(skin, 0.65))
    g.circ(hc, 46, fill=skin)
    g.circ((hc[0] - 12, hc[1] - 14), 22, fill=lighten(skin, 0.3))
    g.circ((hc[0] + 16, hc[1] - 6), 6, fill=(30, 30, 40))
    if plate:
        b = P["bar"]
        g.circ(b, 48, fill=(20, 22, 32))
        g.circ(b, 40, fill=(52, 58, 76))
        g.circ((b[0] - 8, b[1] - 8), 16, fill=(90, 100, 128))
        g.circ(b, 8, fill=(240, 200, 60))


def fitsize(g, text, size, maxw=940):
    while size > 40 and g.text_w(text, size) > maxw:
        size -= 4
    return size


def headline(g, text, sub=None, y=240, col=(255, 255, 255), size=130, stroke=None, glow=None):
    size = fitsize(g, text, size)
    f = rr.font(int(size * SS))
    if glow:
        g.bloom(lambda L: L.d.text((W * SS / 2, y * SS), text, font=f, fill=glow, anchor="mm"), 18, 1.2)
    kw = {}
    if stroke:
        kw = dict(stroke_width=int(stroke[0] * SS), stroke_fill=stroke[1])
    g.d.text((W * SS / 2, y * SS), text, font=f, fill=col, anchor="mm", **kw)
    if sub:
        g.d.text((W * SS / 2, (y + size * 0.78) * SS), sub, font=rr.font(int(48 * SS)), fill=(200, 210, 230), anchor="mm", **kw)


def handle(g, col=(200, 200, 215)):
    g.text((W / 2, 1860), "@halfscoop_3", 34, col)


def sparkles(g, n, box, col, seed=1, rmax=5):
    rnd = random.Random(seed)
    pts = [(rnd.uniform(box[0], box[2]), rnd.uniform(box[1], box[3]), rnd.uniform(2, rmax)) for _ in range(n)]

    def fn(L):
        for x, y, r in pts:
            L.circ((x, y), r, fill=col)
    g.bloom(fn, 7, 1.3)
    for x, y, r in pts:
        g.circ((x, y), r * 0.6, fill=(255, 255, 255))


# ------------------------------------------------------------------ 1 neon studio
def s1_neon():
    g = G(vgrad([(0, (30, 10, 58)), (0.6, (10, 6, 26)), (1, (4, 4, 10))]))
    sz = g.im.size
    cone = g.blank()
    cone.poly([(500, 0), (580, 0), (900, 1400), (120, 1400)], fill=(255, 255, 255))
    cb = cone.im.filter(ImageFilter.GaussianBlur(60 * SS)).point(lambda v: int(v * 0.32))
    g.add(ImageChops.multiply(cb, Image.new("RGB", sz, (150, 110, 255))))
    # floor
    g.poly([(0, 1380), (W, 1380), (W, H), (0, H)], fill=(14, 10, 30))
    for i in range(0, 12):
        y = 1380 + i * i * 4.2 + i * 6
        g.line((0, y), (W, y), 2, (60, 30, 110), cap=False)
    P = pose(0.6, 80)
    g.bloom(lambda L: L.d.ellipse((150 * SS, 1350 * SS, 930 * SS, 1420 * SS), outline=(0, 230, 255), width=10 * SS), 16, 1.4)
    g.d.ellipse((150 * SS, 1350 * SS, 930 * SS, 1420 * SS), outline=(170, 250, 255), width=3 * SS)
    # reflection
    lay = g.blank()
    tube_figure(lay, P, (70, 60, 120), (34, 34, 70), rim=(255, 70, 180))
    refl = lay.im.transpose(Image.FLIP_TOP_BOTTOM)
    shift = int((2 * 1380 - H) * SS)
    refl = ImageChops.offset(refl, 0, shift).filter(ImageFilter.GaussianBlur(5 * SS)).point(lambda v: int(v * 0.35))
    mask = Image.new("L", sz, 0)
    ImageDraw.Draw(mask).rectangle((0, 1382 * SS, W * SS, H * SS), fill=255)
    g.im.paste(ImageChops.add(g.im, refl), (0, 0), mask)
    g.d = ImageDraw.Draw(g.im)
    tube_figure(g, P, (70, 60, 120), (34, 34, 70), rim=(255, 70, 180))
    g.bloom(lambda L: tube_figure(L, P, (0, 0, 0), (0, 0, 0), rim=(255, 70, 180), plate=False), 10, 1.0)
    sparkles(g, 40, (60, 500, 1020, 1350), (120, 200, 255), seed=3)
    headline(g, "SQUAT FORM", "NEON STUDIO", 250, glow=(255, 60, 170))
    handle(g)
    return g.out()


# ------------------------------------------------------------------ 2 hologram anatomy
def s2_holo():
    g = G(vgrad([(0, (4, 16, 30)), (1, (2, 6, 14))]))
    R = 46
    for row in range(-1, 40):
        for col in range(-1, 16):
            cx = col * R * 1.5 * 1.0 + 0
            cy = row * R * 0.866 * 2 * 0.5 * 1.0 + (R * 0.866 if col % 2 else 0)
            pts = [(cx + R * 0.95 * math.cos(math.radians(60 * k)), cy + R * 0.95 * math.sin(math.radians(60 * k))) for k in range(6)]
            g.d.line([(x * SS, y * SS) for x, y in pts + [pts[0]]], fill=(10, 34, 52), width=SS)
    P = pose(0.55, 70)
    cy = (0, 225, 255)

    def bones(L, w=8):
        for a, b in (("heel", "toe"), ("A", "K"), ("K", "H")):
            L.line(P[a], P[b], w, cy)
        pts = torso_pts(P, 14)
        for p in pts:
            L.circ(p, 14, outline=cy, width=4)
        for p, q in zip(pts, pts[1:]):
            L.line(p, q, 6, cy)
        L.line(P["S"], P["el"], 6, cy)
        L.line(P["el"], P["hand"], 6, cy)
        L.circ(P["head"], 48, outline=cy, width=6)
        L.circ(P["H"], 30, outline=cy, width=6)
        for j in ("K", "A", "S"):
            L.circ(P[j], 18, outline=cy, width=5)
        L.circ(P["bar"], 44, outline=cy, width=5)

    # muscles as glows
    def muscles(L):
        ux, uy = P["H"][0] - P["K"][0], P["H"][1] - P["K"][1]
        L.line((P["K"][0] + 20, P["K"][1]), (P["H"][0] + 24, P["H"][1]), 70, (255, 60, 120))
        L.circ((P["H"][0] - 34, P["H"][1] + 6), 62, fill=(255, 150, 40))
        L.line((P["H"][0] + 30, P["H"][1] - 20), (P["S"][0] + 30, P["S"][1] + 30), 70, (150, 90, 255))
        L.line((P["K"][0] - 22, P["K"][1]), (P["H"][0] - 22, P["H"][1]), 56, (120, 240, 80))
    g.bloom(muscles, 34, 1.5)
    g.bloom(bones, 12, 1.4)
    bones(g)
    for i, (nm, col, pt) in enumerate((("QUADS", (255, 60, 120), P["K"]), ("GLUTES", (255, 150, 40), P["H"]), ("CORE", (150, 90, 255), P["S"]))):
        ty = 620 + i * 150
        g.line((pt[0] + 40, pt[1]), (700, ty + 34), 3, darken(col, 0.2))
        g.circ((pt[0] + 40, pt[1]), 8, fill=col)
        g.rrect((700, ty, 1020, ty + 68), 16, fill=(8, 20, 34), outline=col, width=4)
        g.text((860, ty + 36), nm, 42, (255, 255, 255))
    for ring in range(3):
        g.bloom(lambda L, r=ring: L.d.ellipse(((260 - r * 60) * SS, (1385 - r * 12) * SS, (700 + r * 60) * SS, (1425 + r * 12) * SS), outline=cy, width=6 * SS), 8, 0.9)
    sparkles(g, 60, (40, 450, 1040, 1400), (0, 220, 255), seed=8, rmax=4)
    headline(g, "SQUAT: WHAT WORKS", "HOLOGRAM SCAN", 250, col=(200, 250, 255), glow=(0, 190, 255), size=120)
    handle(g)
    return g.out()


# ------------------------------------------------------------------ 3 blueprint
def s3_blue():
    bg = (12, 44, 98)
    g = G(bg=bg)
    for x in range(0, W, 30):
        g.line((x, 0), (x, H), 1, (22, 62, 124) if x % 150 else (40, 96, 170), cap=False)
    for y in range(0, H, 30):
        g.line((0, y), (W, y), 1, (22, 62, 124) if y % 150 else (40, 96, 170), cap=False)
    P = pose(0.62, 60)
    white = (235, 245, 255)

    def limb(p, q, w):
        g.line(p, q, w + 8, white)
        g.line(p, q, w, bg)
    limb(P["heel"], P["toe"], 24)
    limb(P["A"], P["K"], 50)
    limb(P["K"], P["H"], 68)
    limb(P["H"], P["S"], 96)
    limb(P["S"], P["el"], 30)
    limb(P["el"], P["hand"], 24)
    g.circ(P["head"], 52, fill=white)
    g.circ(P["head"], 44, fill=bg)
    g.circ(P["bar"], 46, outline=white, width=6)
    for j in ("H", "K", "A", "S"):
        g.circ(P[j], 13, fill=white)
        g.circ(P[j], 26, outline=(120, 200, 255), width=3)
    # centre line and dimension lines
    for y in range(500, 1400, 30):
        g.line((P["A"][0], y), (P["A"][0], y + 16), 3, (120, 200, 255), cap=False)
    kx, ky = P["K"]
    hx, hy = P["H"]
    ang1 = math.degrees(math.atan2(hy - ky, hx - kx))
    ang2 = math.degrees(math.atan2(P["A"][1] - ky, P["A"][0] - kx))
    g.arc((kx - 90, ky - 90, kx + 90, ky + 90), min(ang1, ang2) % 360 if False else (ang1 % 360), (ang2 % 360) if (ang2 % 360) > (ang1 % 360) else (ang2 % 360) + 360, (255, 220, 90), 5)
    # dimension line on thigh
    def dim(p, q, off, label):
        dx, dy = q[0] - p[0], q[1] - p[1]
        n = math.hypot(dx, dy)
        nx, ny = -dy / n * off, dx / n * off
        a, b = (p[0] + nx, p[1] + ny), (q[0] + nx, q[1] + ny)
        g.line(a, b, 3, (255, 220, 90))
        g.line(p, a, 2, (255, 220, 90), cap=False)
        g.line(q, b, 2, (255, 220, 90), cap=False)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        g.rrect((mx - 70, my - 22, mx + 70, my + 22), 8, fill=bg, outline=(255, 220, 90), width=2)
        g.text((mx, my + 2), label, 28, (255, 220, 90))
    dim(P["K"], P["H"], -110, "THIGH")
    dim(P["A"], P["K"], 100, "SHIN")
    for (txt, pt, y) in (("KNEES TRACK OVER TOES", P["K"], 640), ("CHEST UP, BRACE CORE", P["S"], 760), ("WEIGHT MID-FOOT", P["A"], 880)):
        g.line((pt[0] + 40, pt[1]), (690, y + 30), 2, white)
        g.rrect((690, y, 1040, y + 62), 6, fill=bg, outline=white, width=3)
        g.text((865, y + 33), txt, 26, white)
    g.rrect((560, 1470, 1040, 1700), 0, outline=white, width=4)
    g.line((560, 1560), (1040, 1560), 3, white, cap=False)
    g.line((800, 1560), (800, 1700), 3, white, cap=False)
    g.text((800, 1515), "SQUAT  -  SIDE VIEW", 40, white)
    g.text((680, 1630), "SHEET 01", 34, white)
    g.text((920, 1630), "HALFSCOOP", 34, white)
    headline(g, "SQUAT BLUEPRINT", "TECHNICAL DRAWING", 250, col=white, size=120)
    handle(g, white)
    return g.out()


# ------------------------------------------------------------------ 4 pop art
def s4_pop():
    g = G(bg=(255, 206, 20))
    for i in range(36):
        a0 = i * 10
        if i % 2 == 0:
            g.poly([(540, 1000)] + [(540 + 2600 * math.cos(math.radians(a)), 1000 + 2600 * math.sin(math.radians(a))) for a in (a0, a0 + 10)], fill=(255, 150, 20))
    step = 36
    for y in range(0, H, step):
        for x in range(0, W, step):
            r = 2 + 11 * (1 - y / H) ** 1.4
            off = step / 2 if (y // step) % 2 else 0
            g.circ((x + off, y), r, fill=(235, 60, 40))
    P = pose(0.6, 60)
    ink = (10, 10, 14)

    def limb(p, q, w, col):
        g.line(p, q, w + 16, ink)
        g.line(p, q, w, col)
    limb(P["heel"], P["toe"], 30, (250, 250, 250))
    limb(P["A"], P["K"], 56, (30, 90, 220))
    limb(P["K"], P["H"], 74, (30, 90, 220))
    limb(P["H"], P["S"], 102, (235, 35, 50))
    limb(P["S"], P["el"], 38, (255, 205, 160))
    limb(P["el"], P["hand"], 32, (255, 205, 160))
    g.circ(P["head"], 58, fill=ink)
    g.circ(P["head"], 48, fill=(255, 205, 160))
    g.circ((P["head"][0] + 18, P["head"][1] - 6), 8, fill=ink)
    g.circ(P["bar"], 54, fill=ink)
    g.circ(P["bar"], 42, fill=(70, 70, 90))
    # burst
    cx, cy = 790, 640
    pts = []
    for i in range(32):
        r = 240 if i % 2 == 0 else 150
        pts.append((cx + r * math.cos(math.radians(i * 11.25)), cy + r * math.sin(math.radians(i * 11.25))))
    g.poly([(x + 10, y + 12) for x, y in pts], fill=ink)
    g.poly(pts, fill=(255, 255, 255))
    g.d.text((cx * SS, (cy + 6) * SS), "POW!", font=rr.font(150 * SS), fill=(235, 35, 50), anchor="mm", stroke_width=8 * SS, stroke_fill=ink)
    # bubble
    g.rrect((80, 1450, 640, 1620), 40, fill=ink)
    g.rrect((70, 1440, 630, 1610), 40, fill=(255, 255, 255), outline=ink, width=8)
    g.poly([(430, 1600), (520, 1600), (470, 1690)], fill=ink)
    g.poly([(442, 1598), (508, 1598), (470, 1668)], fill=(255, 255, 255))
    g.text((350, 1525), "KNEES OUT!", 100, ink)
    g.d.text((W * SS / 2, 230 * SS), "SQUAT FORM", font=rr.font(150 * SS), fill=(255, 255, 255), anchor="mm", stroke_width=12 * SS, stroke_fill=ink)
    g.d.text((W * SS / 2, 385 * SS), "POP ART COMIC", font=rr.font(60 * SS), fill=ink, anchor="mm")
    handle(g, ink)
    return g.out()


# ------------------------------------------------------------------ 5 sunset silhouette
def s5_sunset():
    g = G(vgrad([(0, (22, 10, 54)), (0.32, (110, 28, 100)), (0.52, (255, 104, 60)), (0.66, (255, 196, 90)), (0.67, (18, 10, 24)), (1, (8, 6, 14))]))
    sz = g.im.size
    sun = (540 * SS, 1180 * SS)
    g.add(radial(sz, sun[0], sun[1], 900 * SS, (255, 150, 60), 0.9))
    g.circ((540, 1180), 230, fill=(255, 236, 170))
    g.circ((540, 1180), 190, fill=(255, 250, 220))
    for i, (col, base, amp, ph) in enumerate(((  (70, 24, 80), 1290, 90, 0.0), ((40, 16, 56), 1330, 70, 1.3))):
        pts = [(0, H)] + [(x, base - amp * (0.5 + 0.5 * math.sin(x / 140 + ph)) * (0.6 + 0.4 * math.sin(x / 57 + ph))) for x in range(0, W + 30, 30)] + [(W, H)]
        g.poly(pts, fill=col)
    g.poly([(0, 1380), (W, 1380), (W, H), (0, H)], fill=(10, 6, 16))
    P = pose(0.58, 70)
    g.bloom(lambda L: tube_figure(L, P, (255, 120, 40), (255, 120, 40), skin=(255, 120, 40), plate=False), 16, 0.9)
    dark = (12, 8, 20)
    tube_figure(g, P, dark, dark, skin=dark, rim=(255, 150, 60), plate=False)
    b = P["bar"]
    g.circ(b, 50, fill=dark)
    g.circ(b, 46, outline=(255, 150, 60), width=4)
    # lens flare and dust
    for k, (fx, fy, r) in enumerate(((760, 1060, 40), (900, 980, 22), (300, 1280, 30))):
        g.bloom(lambda L, fx=fx, fy=fy, r=r: L.circ((fx, fy), r, fill=(255, 180, 90)), 14, 0.8)
    sparkles(g, 50, (0, 700, W, 1380), (255, 200, 120), seed=5, rmax=4)
    headline(g, "GOLDEN HOUR LIFT", "SUNSET SILHOUETTE", 250, col=(255, 244, 220), glow=(255, 120, 60), size=120)
    handle(g, (255, 220, 190))
    return g.out()


# ------------------------------------------------------------------ 6 glass infographic
def glass(g, box, rad=36, tint=(255, 255, 255), alpha=0.16):
    x0, y0, x1, y1 = [int(v * SS) for v in box]
    crop = g.im.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(28 * SS))
    tintim = Image.new("RGB", crop.size, tint)
    crop = Image.blend(crop, tintim, alpha)
    m = Image.new("L", crop.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, crop.size[0] - 1, crop.size[1] - 1), radius=rad * SS, fill=255)
    g.im.paste(crop, (x0, y0), m)
    g.d = ImageDraw.Draw(g.im)
    g.rrect(box, rad, outline=(255, 255, 255), width=2)
    g.rrect((box[0] + 2, box[1] + 2, box[2] - 2, box[1] + 60), rad, outline=None)


def s6_glass():
    g = G(vgrad([(0, (16, 18, 48)), (1, (6, 8, 22))]))
    sz = g.im.size
    for (cx, cy, r, col) in ((200, 420, 700, (255, 60, 150)), (900, 1500, 800, (0, 200, 255)), (700, 900, 600, (140, 80, 255))):
        g.add(radial(sz, cx * SS, cy * SS, r * SS, col, 0.75))
    P = pose(0.58, 95)
    fig = g.blank()
    tube_figure(fig, P, (225, 232, 255), (200, 210, 240), skin=(235, 240, 255), rim=(255, 255, 255), plate=False)
    g.bloom(lambda L: tube_figure(L, P, (120, 140, 255), (120, 140, 255), skin=(120, 140, 255), plate=False), 20, 0.9)
    tube_figure(g, P, (228, 234, 255), (196, 206, 244), skin=(236, 240, 255), rim=(255, 255, 255), plate=True)
    glass(g, (60, 470, 470, 660))
    g.text((265, 525), "TODAY'S LIFT", 34, (220, 230, 255))
    g.text((265, 595), "SQUAT", 84, (255, 255, 255))
    glass(g, (60, 1440, 1020, 1740))
    rows = (("QUADS", (255, 90, 150)), ("GLUTES", (255, 170, 70)), ("CORE", (140, 120, 255)))
    for i, (nm, col) in enumerate(rows):
        y = 1490 + i * 80
        g.text((100, y + 22), nm, 38, (255, 255, 255), anchor="lm")
        g.rrect((340, y, 980, y + 44), 22, fill=(255, 255, 255))
        g.rrect((344, y + 4, 976, y + 40), 18, fill=(30, 36, 70))
        g.bloom(lambda L, y=y, col=col: L.rrect((344, y + 4, 976, y + 40), 18, fill=col), 12, 0.7)
        g.rrect((344, y + 4, 976, y + 40), 18, fill=col)
        g.text((960, y + 22), "ACTIVE", 24, (20, 20, 40), anchor="rm")
    headline(g, "GLASS STATS", "FROSTED INFOGRAPHIC", 250, size=130)
    handle(g)
    return g.out()


# ------------------------------------------------------------------ 7 paper cut
def s7_paper():
    g = G(bg=(246, 234, 212))
    layers = ((1020, (248, 190, 140), 70), (1180, (232, 120, 96), 60), (1330, (60, 128, 138), 50), (1500, (34, 78, 98), 40))
    g.circ((760, 980), 190, fill=(255, 214, 150))
    for base, col, amp in layers:
        pts = [(0, H)] + [(x, base + amp * math.sin(x / 150 + base)) for x in range(0, W + 20, 20)] + [(W, H)]
        g.shadow(lambda L, pts=pts: L.poly(pts, fill=(255, 255, 255)), 10, 0.45, (0, -6))
        g.poly(pts, fill=col)
    P = pose(0.6, 70)

    def piece(fn):
        g.shadow(lambda L: fn(L, (255, 255, 255)), 9, 0.5, (8, 12))
        fn(g, None)
    coral, teal, tan = (236, 102, 84), (40, 98, 112), (240, 190, 150)
    pts = torso_pts(P)

    def pcs(L, c):
        L.line(P["heel"], P["toe"], 30, c or (250, 246, 238))
        L.line(P["A"], P["K"], 54, c or teal)
        L.line(P["K"], P["H"], 72, c or teal)
    piece(pcs)

    def tor(L, c):
        L.line(P["H"], P["S"], 100, c or coral)
    piece(tor)

    def arm(L, c):
        L.line(P["S"], P["el"], 36, c or tan)
        L.line(P["el"], P["hand"], 30, c or tan)
        L.circ(P["head"], 48, fill=c or tan)
    piece(arm)
    g.circ(P["head"], 30, fill=(250, 232, 210))
    g.circ((P["head"][0] + 16, P["head"][1] - 6), 6, fill=(60, 40, 40))
    piece(lambda L, c: L.circ(P["bar"], 46, fill=c or (60, 70, 86)))
    for i, (x, y) in enumerate(((180, 620), (880, 700), (120, 900), (940, 520))):
        star = [(x + (30 if k % 2 == 0 else 13) * math.cos(math.radians(k * 36 - 90)), y + (30 if k % 2 == 0 else 13) * math.sin(math.radians(k * 36 - 90))) for k in range(10)]
        g.shadow(lambda L, star=star: L.poly(star, fill=(255, 255, 255)), 5, 0.4, (4, 6))
        g.poly(star, fill=(255, 250, 240))
    g.shadow(lambda L: L.rrect((120, 190, 960, 330), 30, fill=(255, 255, 255)), 10, 0.45, (6, 10))
    g.rrect((120, 190, 960, 330), 30, fill=(255, 250, 240))
    g.text((540, 262), "PAPER CUT SQUAT", 88, (34, 78, 98))
    g.text((540, 360), "LAYERED PAPER LOOK", 40, (34, 78, 98))
    handle(g, (246, 234, 212))
    return g.out()


# ------------------------------------------------------------------ 8 synthwave
def s8_synth():
    g = G(vgrad([(0, (16, 4, 44)), (0.38, (120, 20, 120)), (0.6, (255, 70, 140)), (0.605, (18, 4, 40)), (1, (6, 2, 20))]))
    hz = 1160
    # sun with stripes
    g.circ((540, 930), 300, fill=(255, 220, 90))
    sunim = vgrad([(0, (255, 230, 100)), (1, (255, 60, 150))], g.im.size)
    mask = Image.new("L", g.im.size, 0)
    ImageDraw.Draw(mask).ellipse((240 * SS, 630 * SS, 840 * SS, 1230 * SS), fill=255)
    for i in range(7):
        y0 = (960 + i * 42) * SS
        ImageDraw.Draw(mask).rectangle((0, y0, W * SS, y0 + (4 + i * 5) * SS), fill=0)
    g.im.paste(sunim, (0, 0), mask)
    g.d = ImageDraw.Draw(g.im)
    g.bloom(lambda L: L.circ((540, 930), 300, fill=(255, 80, 150)), 50, 0.5)
    mt = [(0, hz), (90, 1040), (180, 1110), (270, 1000), (380, 1160)]
    mt2 = [(W, hz), (W - 90, 1060), (W - 200, 1120), (W - 300, 1020), (W - 420, 1160)]
    for m in (mt, mt2):
        g.poly(m + [(m[-1][0], hz)], fill=(20, 4, 44))
        g.bloom(lambda L, m=m: [L.line(p, q, 5, (0, 230, 255)) for p, q in zip(m, m[1:])], 8, 1.0)
        [g.line(p, q, 3, (170, 250, 255)) for p, q in zip(m, m[1:])]
    # perspective grid
    def grid(L, w):
        for i in range(0, 15):
            y = hz + (i / 14) ** 2.2 * (H - hz)
            L.line((0, y), (W, y), w, (255, 60, 200), cap=False)
        for i in range(-16, 17):
            L.line((540, hz), (540 + i * 230, H), w, (255, 60, 200), cap=False)
    g.bloom(lambda L: grid(L, 5), 9, 1.1)
    grid(g, 2)
    P = pose(0.58, 80)

    def wire(L, w):
        cy = (0, 240, 255)
        for a, b in (("heel", "toe"), ("A", "K"), ("K", "H"), ("S", "el"), ("el", "hand"), ("S", "head")):
            L.line(P[a], P[b], w, cy)
        pts = torso_pts(P, 5)
        for p, q in zip(pts, pts[1:]):
            L.line(p, q, w, cy)
        L.line(P["H"], P["S"], w, cy)
        L.circ(P["head"], 46, outline=cy, width=w)
        L.circ(P["bar"], 40, outline=(255, 90, 200), width=w)
        for j in ("H", "K", "A", "S"):
            L.circ(P[j], 14, fill=(255, 255, 255))
    g.bloom(lambda L: wire(L, 12), 14, 1.3)
    wire(g, 6)
    headline(g, "SQUAT FORM", "SYNTHWAVE", 250, col=(255, 240, 255), glow=(255, 60, 200), size=140)
    handle(g, (255, 200, 240))
    return g.out()


# ------------------------------------------------------------------ 9 chalkboard
def s9_chalk():
    rnd = np.random.RandomState(4)
    base = np.full((H * SS, W * SS, 3), (34, 54, 50), dtype=np.float32)
    small = rnd.rand(H // 6, W // 6).astype(np.float32)
    big = np.array(Image.fromarray((small * 255).astype(np.uint8)).resize((W * SS, H * SS), Image.BICUBIC).filter(ImageFilter.GaussianBlur(8 * SS)), dtype=np.float32) / 255
    base += (big[:, :, None] - 0.5) * 26
    g = G(Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB"))
    # wooden frame
    for k, col in enumerate(((96, 62, 36), (120, 80, 48), (80, 50, 30))):
        g.rrect((k * 6, k * 6, W - k * 6, H - k * 6), 0, outline=col, width=26 if k == 0 else 10)
    ch = g.blank()
    jr = random.Random(7)

    def cl(p, q, w, col=(245, 245, 235)):
        for _ in range(3):
            a = (p[0] + jr.uniform(-3, 3), p[1] + jr.uniform(-3, 3))
            b = (q[0] + jr.uniform(-3, 3), q[1] + jr.uniform(-3, 3))
            ch.line(a, b, w * jr.uniform(0.7, 1.0), col)

    def cc(c, r, w, col=(245, 245, 235)):
        pts = [(c[0] + (r + jr.uniform(-3, 3)) * math.cos(math.radians(a)), c[1] + (r + jr.uniform(-3, 3)) * math.sin(math.radians(a))) for a in range(0, 370, 12)]
        for p, q in zip(pts, pts[1:]):
            cl(p, q, w, col)
    P = pose(0.62, 60)
    for a, b in (("heel", "toe"), ("A", "K"), ("K", "H"), ("H", "S"), ("S", "el"), ("el", "hand")):
        cl(P[a], P[b], 9)
    cc(P["head"], 46, 8)
    cc(P["bar"], 40, 8)
    yel = (255, 226, 110)
    cc(P["K"], 62, 7, yel)
    cl((P["K"][0] + 56, P["K"][1] - 40), (690, 760), 6, yel)
    ch.d.text((700 * SS, 745 * SS), "KNEES OUT!", font=rr.font(56 * SS), fill=yel, anchor="lm")
    cl((P["S"][0] + 30, P["S"][1]), (690, 920), 6)
    ch.d.text((700 * SS, 905 * SS), "CHEST UP", font=rr.font(56 * SS), fill=(245, 245, 235), anchor="lm")
    cl((P["A"][0] + 40, P["A"][1] - 6), (690, 1300), 6, (150, 230, 255))
    ch.d.text((700 * SS, 1290 * SS), "HEELS DOWN", font=rr.font(56 * SS), fill=(150, 230, 255), anchor="lm")
    cl((100, 1400), (980, 1400), 8)
    for x in range(120, 980, 90):
        cl((x, 1400), (x - 22, 1430), 5)
    ch.d.text((W * SS / 2, 250 * SS), "SQUAT CHALK TALK", font=rr.font(104 * SS), fill=(245, 245, 235), anchor="mm")
    cl((190, 330), (890, 334), 8, yel)
    arr = np.array(ch.im, dtype=np.float32)
    mask = (rnd.rand(H * SS, W * SS) > 0.28).astype(np.float32)
    mask = np.array(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8 * SS)), dtype=np.float32) / 255
    chim = Image.fromarray(np.clip(arr * mask[:, :, None], 0, 255).astype(np.uint8), "RGB")
    g.add(chim.filter(ImageFilter.GaussianBlur(0.6 * SS)))
    g.text((W / 2, 1830), "@halfscoop_3", 34, (210, 214, 206))
    return g.out()


# ------------------------------------------------------------------ 10 isometric gym
def iso(cx, cy, w, d, h, col, g):
    """isometric box, 3 lit faces; w,d along the two floor axes"""
    dx, dy = 0.866, 0.5
    top = [(cx, cy - h), (cx + w * dx, cy - h + w * dy), (cx + w * dx - d * dx, cy - h + w * dy + d * dy), (cx - d * dx, cy - h + d * dy)]
    left = [(cx - d * dx, cy - h + d * dy), (cx + w * dx - d * dx, cy - h + w * dy + d * dy), (cx + w * dx - d * dx, cy + w * dy + d * dy), (cx - d * dx, cy + d * dy)]
    right = [(cx + w * dx, cy - h + w * dy), (cx + w * dx - d * dx, cy - h + w * dy + d * dy), (cx + w * dx - d * dx, cy + w * dy + d * dy), (cx + w * dx, cy + w * dy)]
    g.poly(left, fill=darken(col, 0.35))
    g.poly(right, fill=darken(col, 0.6))
    g.poly(top, fill=lighten(col, 0.12))


def s10_iso():
    g = G(vgrad([(0, (16, 34, 52)), (1, (6, 14, 24))]))
    cx0, cy0 = 540, 1080
    T = 105
    for i in range(7):
        for j in range(7):
            x = cx0 + (i - j) * T * 0.866
            y = cy0 + (i + j) * T * 0.5 - 200
            col = (46, 76, 100) if (i + j) % 2 else (38, 62, 84)
            g.poly([(x, y - T * 0.5), (x + T * 0.866, y), (x, y + T * 0.5), (x - T * 0.866, y)], fill=col)
    # back walls
    g.poly([(540 - 7 * T * 0.866, 880 - 7 * T * 0.5 + 100 - 420), (540, 880 - 420 - 0), (540, 880), (540 - 7 * T * 0.866, 880 - 7 * T * 0.5 + 100)], fill=(28, 52, 74))
    g.poly([(540 + 7 * T * 0.866, 880 - 7 * T * 0.5 + 100 - 420), (540, 880 - 420), (540, 880), (540 + 7 * T * 0.866, 880 - 7 * T * 0.5 + 100)], fill=(22, 42, 62))
    # poster frames on walls
    g.poly([(150, 700), (330, 610), (330, 780), (150, 870)], fill=(255, 120, 90))
    g.poly([(210, 740), (270, 710), (270, 760), (210, 790)], fill=(255, 220, 160))
    g.poly([(930, 700), (750, 610), (750, 780), (930, 870)], fill=(90, 200, 255))
    # rack and plates
    iso(300, 1300, 40, 40, 330, (110, 120, 140), g)
    iso(470, 1380, 40, 40, 330, (110, 120, 140), g)
    for k in range(4):
        iso(800, 1420 - k * 44, 140, 140, 40, (255, 90, 130) if k % 2 else (255, 170, 60), g)
    for k in range(3):
        iso(780, 1250 - k * 40, 100, 100, 36, (90, 220, 255), g)
    # figure (front view, lifting overhead)
    g.shadow(lambda L: L.d.ellipse((330 * SS, 1330 * SS, 640 * SS, 1400 * SS), fill=(255, 255, 255)), 16, 0.6)
    cx = 480
    skin, shirt, pants = SKIN, (255, 90, 130), (50, 64, 112)
    g.tube((cx - 40, 1130), (cx - 48, 1370), 62, pants, (120, 220, 255))
    g.tube((cx + 40, 1130), (cx + 48, 1370), 62, pants, (120, 220, 255))
    g.tube((cx, 1100), (cx, 880), 150, shirt, (120, 220, 255))
    g.tube((cx - 95, 900), (cx - 150, 720), 44, skin, (120, 220, 255))
    g.tube((cx + 95, 900), (cx + 150, 720), 44, skin, (120, 220, 255))
    g.line((cx - 330, 700), (cx + 330, 700), 16, (170, 178, 196))
    for s in (-1, 1):
        g.tube((cx + s * 300, 620), (cx + s * 300, 780), 60, (255, 170, 60), (255, 230, 150))
    g.circ((cx, 790), 62, fill=darken(skin, 0.65))
    g.circ((cx, 790), 57, fill=skin)
    g.circ((cx - 18, 782), 6, fill=(30, 30, 40))
    g.circ((cx + 18, 782), 6, fill=(30, 30, 40))
    g.arc((cx - 24, 790, cx + 24, 820), 20, 160, (30, 30, 40), 4)
    sparkles(g, 24, (60, 500, 1020, 1300), (120, 220, 255), seed=11)
    headline(g, "OVERHEAD DAY", "ISOMETRIC GYM", 250, size=130)
    handle(g)
    return g.out()


SCENES = [("01 Neon studio", s1_neon), ("02 Hologram scan", s2_holo), ("03 Blueprint", s3_blue), ("04 Pop art comic", s4_pop),
          ("05 Sunset silhouette", s5_sunset), ("06 Frosted glass", s6_glass), ("07 Paper cut", s7_paper), ("08 Synthwave", s8_synth),
          ("09 Chalkboard", s9_chalk), ("10 Isometric gym", s10_iso)]

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    only = set(sys.argv[2:])
    for name, fn in SCENES:
        if only and name[:2] not in only:
            continue
        try:
            fn().save(os.path.join(out, name + ".png"))
            print("ok", name)
        except Exception as e:  # keep going so one broken look does not stop the rest
            import traceback
            traceback.print_exc()
            print("FAIL", name, e)
