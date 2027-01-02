#!/usr/bin/env python3
"""bench3d: a real 3D lifter (bench press) on a neon stage, with a camera that moves between angles.
spec: title, cues[3], t_cues[3], t0, period, cam (optional keyframes {t,yaw,pitch,dist,tx,ty,tz}).
Yaw 0 = side view, +90 = from the feet, -90 = from the head. Pitch 90 = straight down."""
import math
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import render_reel as rr
import render_reel3  # noqa
from gfx import G, vgrad, darken
from render_reel import W, H, ease, mix

BOX = (0, 430, W, 1830)
CX, CY, FOCAL = 540, 1130, 1500
CYAN, MAG, AMBER = (60, 230, 255), (255, 70, 180), (255, 190, 60)
SKIN, SHIRT, SHORTS = (226, 178, 146), (44, 48, 104), (26, 28, 48)


def _smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


class Cam:
    def __init__(self, yaw, pitch, dist, target):
        self.yaw, self.pitch, self.dist = math.radians(yaw), math.radians(pitch), dist
        self.t = np.array(target, dtype=float)

    def proj(self, p):
        v = np.asarray(p, dtype=float) - self.t
        cy, sy = math.cos(self.yaw), math.sin(self.yaw)
        x1 = v[0] * cy + v[2] * sy
        z1 = -v[0] * sy + v[2] * cy
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        y2 = v[1] * cp - z1 * sp
        z2 = v[1] * sp + z1 * cp
        depth = self.dist - z2
        s = FOCAL / depth
        return (CX + x1 * s, CY - y2 * s, s, depth)


DEFAULT_CAM = [
    dict(t=0, yaw=0, pitch=8, dist=330, tx=18, ty=56, tz=0),
    dict(t=3.0, yaw=8, pitch=10, dist=320, tx=18, ty=56, tz=0),
    dict(t=4.6, yaw=54, pitch=12, dist=290, tx=-10, ty=30, tz=0),
    dict(t=8.0, yaw=60, pitch=8, dist=260, tx=-12, ty=28, tz=0),
    dict(t=9.4, yaw=-50, pitch=16, dist=250, tx=46, ty=60, tz=0),
    dict(t=11.6, yaw=-56, pitch=14, dist=240, tx=46, ty=62, tz=0),
    dict(t=12.8, yaw=4, pitch=22, dist=300, tx=44, ty=84, tz=0),
    dict(t=14.6, yaw=2, pitch=84, dist=330, tx=30, ty=60, tz=0),
    dict(t=16.2, yaw=-30, pitch=18, dist=340, tx=20, ty=56, tz=0),
    dict(t=20, yaw=-60, pitch=16, dist=340, tx=20, ty=56, tz=0),
]


def cam_at(keys, t):
    k = keys[0]
    if t > keys[0]["t"]:
        k = keys[-1]
        for a, b in zip(keys, keys[1:]):
            if a["t"] <= t <= b["t"]:
                u = _smooth((t - a["t"]) / max(1e-6, b["t"] - a["t"]))
                f = lambda n: a[n] + (b[n] - a[n]) * u
                return Cam(f("yaw"), f("pitch"), f("dist"), (f("tx"), f("ty"), f("tz")))
    return Cam(k["yaw"], k["pitch"], k["dist"], (k["tx"], k["ty"], k["tz"]))


def ik3(a, b, l1, l2, pole):
    a, b, pole = np.array(a, float), np.array(b, float), np.array(pole, float)
    d = b - a
    dist = min(max(np.linalg.norm(d), abs(l1 - l2) + 1e-3), l1 + l2 - 1e-3)
    u = d / (np.linalg.norm(d) or 1)
    aa = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    h = math.sqrt(max(l1 * l1 - aa * aa, 0))
    n = pole - np.dot(pole, u) * u
    n = n / (np.linalg.norm(n) or 1)
    return a + u * aa + n * h


def body(t, spec):
    tc = spec["t_cues"]
    retr = _smooth((t - tc[1]) / 0.9)
    t0, per = float(spec.get("t0", 1.2)), float(spec.get("period", 3.6))
    ph = 1.0 if t < t0 else (1 + math.cos(2 * math.pi * (t - t0) / per)) / 2
    J = {"hip": (-5, 58, 0), "chest": (38, 62 + 3 * retr, 0), "head": (72, 60, 0)}
    for s, nm in ((1, "L"), (-1, "R")):
        H_, A_ = (-5, 57, s * 10), (-42, 6, s * 28)
        J["H" + nm], J["A" + nm] = H_, A_
        J["K" + nm] = tuple(ik3(H_, A_, 46, 44, (0.15, 1, s * 0.45)))
        S_ = (46, 62 + 3 * retr, s * (19 - 2.5 * retr))
        J["S" + nm] = S_
        hand = (38 + 10 * ph, 80 + 38 * ph, s * 27)
        J["Hd" + nm] = hand
        J["E" + nm] = tuple(ik3(S_, hand, 31, 31, (-1, -0.1, s * 0.6)))
    J["bar"] = (38 + 10 * ph, 80 + 38 * ph)
    return J


def ring3(c, r, plane="xy", n=22):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        if plane == "xy":
            pts.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2]))
        else:
            pts.append((c[0] + r * math.cos(a), c[1], c[2] + r * math.sin(a)))
    return pts


def build(t, spec, cam):
    J = body(t, spec)
    P = cam.proj
    items = []

    def cap(p, q, r, col, rim=CYAN, minw=6):
        a, b = P(p), P(q)
        w = max(minw, 2 * r * (a[2] + b[2]) / 2)
        items.append(((a[3] + b[3]) / 2, lambda g, a=a, b=b, w=w, col=col, rim=rim: g.tube((a[0], a[1]), (b[0], b[1]), w, col, rim)))

    def ball(c, r, col):
        a = P(c)
        rr_ = r * a[2]

        def f(g, a=a, rr_=rr_, col=col):
            g.circ((a[0], a[1]), rr_ + 3, fill=darken(col, 0.6))
            g.circ((a[0], a[1]), rr_, fill=col)
            g.circ((a[0] - rr_ * 0.3, a[1] - rr_ * 0.3), rr_ * 0.45, fill=(min(255, col[0] + 40), min(255, col[1] + 40), min(255, col[2] + 40)))
        items.append((a[3], f))

    def disc(c, r, col, edge):
        pts = [P(p) for p in ring3(c, r)]
        cc = P(c)

        def f(g, pts=pts, col=col, edge=edge):
            g.poly([(p[0], p[1]) for p in pts], fill=col)
            for p, q in zip(pts, pts[1:] + pts[:1]):
                g.line((p[0], p[1]), (q[0], q[1]), 3, edge, cap=False)
        items.append((cc[3], f))

    for s, nm in ((1, "L"), (-1, "R")):
        cap(J["A" + nm], (J["A" + nm][0] + 16, 3, J["A" + nm][2]), 4.2, (235, 238, 245))
        cap(J["A" + nm], J["K" + nm], 5.2, SHORTS)
        cap(J["K" + nm], J["H" + nm], 7.2, SHORTS)
        cap(J["S" + nm], J["E" + nm], 4.3, SKIN)
        cap(J["E" + nm], J["Hd" + nm], 3.6, SKIN)
        ball(J["Hd" + nm], 3.8, SKIN)
    cap(J["hip"], J["chest"], 15, SHIRT)
    cap(J["SL"], J["SR"], 8.5, SHIRT)
    cap((52, 61, 0), (66, 60, 0), 5.5, SKIN)
    ball(J["head"], 11.5, SKIN)
    bx, by = J["bar"]
    cap((bx, by, -85), (bx, by, 85), 1.5, (200, 206, 220), rim=None, minw=7)
    for s in (1, -1):
        for k in range(2):
            disc((bx, by, s * (60 + k * 5)), 19 - k * 3, (24, 26, 38, 150), MAG)
    for s in (1, -1):
        cap((80, 0, s * 62), (80, 142, s * 62), 2.0, (50, 54, 78), rim=None, minw=5)
    items.sort(key=lambda x: -x[0])
    return J, items


def draw_stage(g, cam):
    P = cam.proj
    for x in range(-200, 201, 40):
        p, q = P((x, 0, -200)), P((x, 0, 200))
        g.line((p[0], p[1]), (q[0], q[1]), 2, (44, 24, 96), cap=False)
    for z in range(-200, 201, 40):
        p, q = P((-200, 0, z)), P((200, 0, z))
        g.line((p[0], p[1]), (q[0], q[1]), 2, (44, 24, 96), cap=False)
    x0, x1, zz, y1, y0 = -50, 90, 16, 46, 38
    corners = lambda y: [(x0, y, -zz), (x1, y, -zz), (x1, y, zz), (x0, y, zz)]
    for xp in (-38, 78):
        for s in (1, -1):
            p, q = P((xp, 0, s * 20)), P((xp, y0, s * 14))
            g.line((p[0], p[1]), (q[0], q[1]), max(6, 5 * p[2]), (40, 44, 64))
    faces = []
    for i in range(4):
        a_, b_ = corners(y0)[i], corners(y0)[(i + 1) % 4]
        c_, d_ = corners(y1)[(i + 1) % 4], corners(y1)[i]
        faces.append([a_, b_, c_, d_])
    faces.append(corners(y0))
    faces.sort(key=lambda f: -np.mean([P(p)[3] for p in f]))
    for f in faces:
        g.poly([(P(p)[0], P(p)[1]) for p in f], fill=(26, 28, 44))
    top = [P(p) for p in corners(y1)]
    g.poly([(p[0], p[1]) for p in top], fill=(38, 42, 66))
    for p, q in zip(top, top[1:] + top[:1]):
        g.line((p[0], p[1]), (q[0], q[1]), 3, CYAN, cap=False)


def highlights(t, spec, cam, J, glow, fg):
    tc = spec["t_cues"]
    P = cam.proj
    pulse = 0.75 + 0.25 * math.sin(t * 7)
    if tc[0] <= t < tc[1] + 0.3:
        k = _smooth((t - tc[0]) / 0.4) * (1 - _smooth((t - tc[1]) / 0.3))
        for nm in ("AL", "AR"):
            A_ = J[nm]
            pts = [P(p) for p in ring3((A_[0] + 6, 0.5, A_[2]), 24, "floor", 28)]
            for p, q in zip(pts, pts[1:] + pts[:1]):
                glow.line((p[0], p[1]), (q[0], q[1]), 9 * k, CYAN)
                fg.line((p[0], p[1]), (q[0], q[1]), 3 * k + 0.5, (210, 252, 255), cap=False)
    if tc[1] <= t < tc[2] + 0.3:
        k = _smooth((t - tc[1]) / 0.4) * (1 - _smooth((t - tc[2]) / 0.3))
        c = P((40, 58, 0))
        glow.circ((c[0], c[1]), 70 * c[2] / 6 * k * pulse, fill=MAG)
        for nm in ("SL", "SR"):
            s_ = P(J[nm])
            glow.circ((s_[0], s_[1]), 16 * k, fill=MAG)
    if tc[2] <= t:
        k = _smooth((t - tc[2]) / 0.4)
        pts3 = [(38 + 10 * u + 1.5 * math.sin(math.pi * u), 80 + 38 * u, 27) for u in np.linspace(0, 1, 18)]
        pts3b = [(x, y, -27) for x, y, z in pts3]
        for path in (pts3, pts3b):
            pp = [P(p) for p in path]
            for p, q in zip(pp, pp[1:]):
                glow.line((p[0], p[1]), (q[0], q[1]), 8 * k, AMBER)
                fg.line((p[0], p[1]), (q[0], q[1]), 2.5 * k + 0.4, (255, 240, 190), cap=False)


def bench_base(spec, st):
    img = vgrad([(0, (26, 10, 54)), (0.55, (10, 6, 26)), (1, (4, 4, 10))], (W, H))
    cone = Image.new("RGB", (W, H), (0, 0, 0))
    ImageDraw.Draw(cone).polygon([(470, 0), (610, 0), (1000, 1500), (80, 1500)], fill=(255, 255, 255))
    cb = cone.filter(ImageFilter.GaussianBlur(70)).point(lambda v: int(v * 0.30))
    return ImageChops.add(img, ImageChops.multiply(cb, Image.new("RGB", (W, H), (150, 110, 255))))


def bench_draw(img, d, t, spec, D, es, st):
    keys = spec.get("cam") or DEFAULT_CAM
    a = 1 - 0.55 * ease((t - es) / 0.4)
    cam = cam_at(keys, t)
    x0, y0, x1, y1 = BOX
    ss = 2
    size = (x1 - x0, y1 - y0)
    big = (size[0] * ss, size[1] * ss)
    J, items = build(t, spec, cam)
    glow = G(Image.new("RGB", big, (0, 0, 0)), ss=ss, origin=(x0, y0))
    fg = G(size=size, ss=ss, origin=(x0, y0), mode="RGBA")
    stage = G(Image.new("RGB", big, (0, 0, 0)), ss=ss, origin=(x0, y0))
    draw_stage(stage, cam)
    sm = stage.im.convert("L").point(lambda v: 255 if v > 0 else 0)
    ring = [cam.proj(p) for p in ring3((20, 0.2, 0), 120, "floor", 48)]
    for p, q in zip(ring, ring[1:] + ring[:1]):
        glow.line((p[0], p[1]), (q[0], q[1]), 7, CYAN)
    highlights(t, spec, cam, J, glow, fg)
    for _, fn in items:
        fn(fg)
    gl = glow.im.filter(ImageFilter.GaussianBlur(10 * ss)).point(lambda v: min(255, int(v * 1.6)))
    region = img.crop(BOX)
    region.paste(stage.im.resize(size, Image.LANCZOS), (0, 0), sm.resize(size, Image.LANCZOS))
    region = ImageChops.add(region, gl.resize(size, Image.LANCZOS))
    region = ImageChops.add(region, glow.im.resize(size, Image.LANCZOS).point(lambda v: int(v * 0.35)))
    fgs = fg.im.resize(size, Image.LANCZOS)
    region.paste(fgs, (0, 0), fgs.split()[3])
    if a < 1:
        region = Image.blend(Image.new("RGB", size, rr.BG), region, a)
    labels = spec.get("cues", ["FEET PLANTED", "SHOULDER BLADES BACK", "BAR PATH"])
    tc = spec["t_cues"]
    cur = -1
    for i, c in enumerate(tc):
        if t >= c - 0.1:
            cur = i
    if cur >= 0 and t < es:
        k = ease((t - tc[cur] + 0.1) / 0.35)
        y = 1560 - y0 + (1 - k) * 70
        col = (CYAN, MAG, AMBER)[cur]
        gc = G(Image.new("RGBA", (W * ss, 160 * ss), (0, 0, 0, 0)), ss=ss, origin=(0, y))
        gc.rrect((70, y, 1010, y + 130), 30, fill=(12, 14, 30, 235), outline=col, width=5)
        gc.circ((140, y + 65), 40, fill=col)
        gc.text((140, y + 67), str(cur + 1), 60, (12, 12, 24))
        gc.text((215, y + 67), labels[cur], 70 if len(labels[cur]) < 17 else 58, (255, 255, 255), anchor="lm")
        cs = gc.im.resize((W, 160), Image.LANCZOS)
        region.paste(cs, (0, int(y)), cs.split()[3])
    fade = Image.new("L", size, 255)
    fd = ImageDraw.Draw(fade)
    for yy in range(0, 140):
        fd.line((0, yy, W, yy), fill=int(255 * yy / 140))
    img.paste(region, (0, y0), fade)


def bench_events(spec, D, es, st):
    tc = spec["t_cues"]
    return [("whoosh", 0.05), ("pop", 0.6), ("whoosh", tc[0] - 0.6), ("pop", tc[0]), ("whoosh", tc[1] - 0.6), ("pop", tc[1]),
            ("whoosh", tc[2] - 0.6), ("pop", tc[2]), ("whoosh", es - 2.2), ("swap", es), ("done", es - 0.2)]


rr.TEMPLATES.update({"bench3d": dict(base=bench_base, draw=bench_draw, events=bench_events, duration=20)})
