#!/usr/bin/env python3
"""sunset: animated golden-hour silhouette; the sun sets across three rules and ends at night.
spec: title, cues[3], t_cues[3], t0, period"""
import math, random
from PIL import Image, ImageChops, ImageFilter, ImageDraw
import render_reel as rr
import render_reel3  # noqa
from gfx import G, vgrad, radial, darken
from gallery import tube_figure, pose
from render_reel import W, H, ease

BOX = (0, 430, W, 1830)
DAY = [(0, (70, 110, 210)), (0.35, (150, 150, 220)), (0.55, (255, 190, 120)), (0.68, (255, 225, 150)), (0.681, (24, 16, 20)), (1, (10, 8, 14))]
SUN = [(0, (22, 10, 54)), (0.35, (110, 28, 100)), (0.55, (255, 104, 60)), (0.68, (255, 196, 90)), (0.681, (18, 10, 24)), (1, (8, 6, 14))]
NIGHT = [(0, (4, 6, 22)), (0.35, (10, 12, 44)), (0.55, (26, 24, 74)), (0.68, (44, 40, 100)), (0.681, (6, 6, 16)), (1, (4, 4, 10))]
CARD = ((255, 190, 90), (255, 130, 90), (150, 160, 255))
_BASE = vgrad(DAY, (W, H))


def _lerp(a, b, u):
    return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))


def sky_stops(u):
    A, B, k = (DAY, SUN, u / 0.5) if u < 0.5 else (SUN, NIGHT, (u - 0.5) / 0.5)
    return [(p, tuple(int(c) for c in _lerp(ca, cb, k))) for (p, ca), (_, cb) in zip(A, B)]


def base(spec, st):
    return _BASE


def draw(img, d, t, spec, D, es, st):
    tc = spec["t_cues"]
    x0, y0, x1, y1 = BOX
    ss = 2
    size = (x1 - x0, y1 - y0)
    u = min(1.0, max(0.0, t / (tc[2] + 1.0)))
    u = u * u * (3 - 2 * u)
    sky = vgrad(sky_stops(u), (size[0] * ss, size[1] * ss))
    g = G(sky, ss=ss, origin=(x0, y0))
    sunx, suny = 540, 900 + 500 * u
    sr = 200 - 40 * u
    night = max(0.0, (u - 0.6) / 0.4)
    if night < 1:
        g.add(radial(g.im.size, sunx * ss, (suny - y0) * ss, 900 * ss, (255, 150, 60), 0.9 * (1 - night)))
        g.circ((sunx, suny), sr, fill=(255, 236, 170))
        g.circ((sunx, suny), sr * 0.82, fill=(255, 250, 220))
    if night > 0:
        rnd = random.Random(4)
        for _ in range(70):
            sx, sy = rnd.randint(20, W - 20), rnd.randint(470, 1150)
            tw = 0.5 + 0.5 * math.sin(t * 3 + sx)
            c = int(255 * night * (0.5 + 0.5 * tw))
            if night > 0.25:
                g.circ((sx, sy), 2.2 + 1.5 * tw, fill=(c, c, min(255, c + 20)))
        mx, my = 800, 1500 - 640 * ease(night)
        g.circ((mx, my), 78, fill=(236, 238, 250))
        g.circ((mx + 28, my - 12), 70, fill=(40, 40, 96))
    for col, base_, amp, ph in (((70, 24, 80), 1290, 90, 0.0), ((40, 16, 56), 1330, 70, 1.3)):
        k = 1 - 0.75 * u
        col = tuple(int(c * k + 6) for c in col)
        pts = [(0, H)] + [(x, base_ - amp * (0.5 + 0.5 * math.sin(x / 140 + ph)) * (0.6 + 0.4 * math.sin(x / 57 + ph))) for x in range(0, W + 30, 30)] + [(W, H)]
        g.poly(pts, fill=col)
    g.poly([(0, 1380), (W, 1380), (W, H), (0, H)], fill=(10, 6, 16))
    t0, per = float(spec.get("t0", 1.0)), float(spec.get("period", 3.0))
    fig_a = 1 - ease((t - tc[2] - 0.2) / 0.6) if t > tc[2] else 1.0
    if fig_a > 0.02:
        depth = 0.22 if t < t0 else 0.22 + 0.38 * (1 - math.cos(2 * math.pi * (t - t0) / per)) / 2
        P = pose(depth, 70)
        rim = tuple(int(c) for c in _lerp((255, 150, 60), (120, 130, 255), night))
        dark = (12, 8, 20)
        fl = tuple(int(c * fig_a) for c in (255, 120, 40))
        g.bloom(lambda L: tube_figure(L, P, fl, fl, skin=fl, plate=False), 16, 0.7 * (1 - night) + 0.001)
        tube_figure(g, P, dark, dark, skin=dark, rim=rim, plate=False)
        b = P["bar"]
        extra = ease((t - tc[1] + 0.2) / 0.6) if t > tc[1] - 0.2 else 0
        g.circ(b, 50 + 14 * extra, fill=dark)
        g.circ(b, 46 + 14 * extra, outline=rim, width=4)
        if extra > 0:
            g.circ(b, 34, outline=rim, width=3)
    if t > tc[2] and ease((t - tc[2]) / 0.6) > 0.5:
        for i in range(3):
            ph = (t * 0.5 + i / 3) % 1
            g.text((520 + i * 60 + ph * 20, 1180 - ph * 200 - i * 30), "Z", int(60 + 30 * i), (200, 210, 255), anchor="mm")
    region = g.out()
    labels = spec.get("cues", ["SHOW UP", "ADD WEIGHT", "SLEEP"])
    cur = -1
    for i, c in enumerate(tc):
        if t >= c - 0.1:
            cur = i
    if cur >= 0 and t < es:
        kk = ease((t - tc[cur] + 0.1) / 0.35)
        y = 1560 - y0 + (1 - kk) * 70
        gc = G(Image.new("RGBA", (W * 2, 160 * 2), (0, 0, 0, 0)), ss=2, origin=(0, y))
        gc.rrect((70, y, 1010, y + 130), 30, fill=(12, 10, 24, 225), outline=CARD[cur], width=5)
        gc.circ((140, y + 65), 40, fill=CARD[cur])
        gc.text((140, y + 67), str(cur + 1), 60, (12, 12, 24))
        gc.text((215, y + 67), labels[cur], 70, (255, 255, 255), anchor="lm")
        cs = gc.im.resize((W, 160), Image.LANCZOS)
        region.paste(cs, (0, int(y)), cs.split()[3])
    a = 1 - 0.55 * ease((t - es) / 0.4)
    if a < 1:
        region = Image.blend(Image.new("RGB", size, rr.BG), region, a)
    fade = Image.new("L", size, 255)
    fd = ImageDraw.Draw(fade)
    for yy in range(0, 160):
        fd.line((0, yy, W, yy), fill=int(255 * yy / 160))
    top = img.crop((0, 0, W, y0))
    ref = _BASE.crop((0, 0, W, y0))
    diff = ImageChops.difference(top, ref).convert("L").point(lambda v: 255 if v > 24 else 0).filter(ImageFilter.MaxFilter(3))
    c0 = sky_stops(u)[0][1]
    c1 = tuple(int(v) for v in region.getpixel((W // 2, 160)))
    grad = vgrad([(0, c0), (1, c1)], (W, y0 + 160))
    grad.paste(top, (0, 0), diff)
    img.paste(grad, (0, 0))
    img.paste(region, (0, y0), fade)


def events(spec, D, es, st):
    tc = spec["t_cues"]
    return [("whoosh", 0.05), ("pop", 0.6)] + [e for c in tc for e in (("whoosh", c - 0.6), ("pop", c))] + [("whoosh", es - 2.2), ("swap", es), ("done", es - 0.2)]


rr.TEMPLATES.update({"sunset": dict(base=base, draw=draw, events=events, duration=20)})
