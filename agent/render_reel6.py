#!/usr/bin/env python3
"""Anatomy template: a glowing X-ray skeleton does the lift while the muscles that work light up one by one.
Usage: python3 render_reel6.py spec.json out.mp4 [--preview 2,6,12]
  anatomy  "muscles":["QUADS","GLUTES","HAMSTRINGS","CORE"], "t_m":[3,6,9,12] (when each lights up),
           "t0":0.9 (first rep), "period":2.8, "lift":"SQUAT"
Hologram look: cyan line-art bones with glow, a scan line, glowing muscle shapes and callout labels.
"""
import math
import render_reel as rr
import render_reel3
import render_reel5 as r5
from render_reel import W, H, BG, PANEL, WHITE, GRAY, ease, ease_back, mix, center_text, fit_text, rrect, font

CYAN = (80, 220, 255)
HOT = [(255, 90, 140), (255, 170, 60), (170, 240, 80), (190, 120, 255)]


def _norm(p, q):
    dx, dy = q[0] - p[0], q[1] - p[1]
    n = math.hypot(dx, dy) or 1
    return dx / n, dy / n


def _off(p, q, k):
    """point p and q moved sideways (towards the front of the body) by k pixels"""
    ux, uy = _norm(p, q)
    nx, ny = -uy, ux
    if nx < 0:
        nx, ny = -nx, -ny
    return (p[0] + nx * k, p[1] + ny * k), (q[0] + nx * k, q[1] + ny * k)


def glow_line(d, p, q, w, col, a, glow=1.0):
    for ww, k in ((w + 16, 0.16), (w + 8, 0.3), (w, 1.0)):
        c = mix(BG, col, a * k * glow)
        d.line((p[0], p[1], q[0], q[1]), fill=c, width=int(ww))
        r = ww / 2
        for e in (p, q):
            d.ellipse((e[0] - r, e[1] - r, e[0] + r, e[1] + r), fill=c)


def muscle_shapes(P):
    """name -> (p, q, width) capsules drawn behind the bones"""
    K, Hh, S, C = P["K"], P["H"], P["S"], P["C"]
    qa, qb = _off(K, Hh, 26)
    ha, hb = _off(K, Hh, -26)
    ca, cb = _off(Hh, S, 34)
    gx, gy = Hh[0] - 34, Hh[1] + 6
    return {
        "QUADS": (qa, qb, 78),
        "HAMSTRINGS": (ha, hb, 70),
        "GLUTES": ((gx, gy), (gx - 6, gy + 2), 120),
        "CORE": (ca, cb, 78),
    }


def draw_bones(d, P, a, scan):
    bone = mix(BG, (205, 240, 255), a)
    A, K, Hh, S, head = P["A"], P["K"], P["H"], P["S"], P["head"]
    # legs
    glow_line(d, Hh, K, 24, CYAN, a)
    glow_line(d, K, A, 20, CYAN, a)
    glow_line(d, P["heel"], P["toe"], 14, CYAN, a)
    # pelvis
    cx, cy = Hh
    d.ellipse((cx - 40, cy - 26, cx + 40, cy + 40), outline=mix(BG, CYAN, a), width=8)
    # spine: stacked vertebrae along the curve
    n = 15
    for i in range(n):
        x, y = r5._bez(Hh, P["C"], S, i / (n - 1))
        r = 14 - 5 * (i / (n - 1))
        d.rounded_rectangle((x - r - 3, y - r + 2, x + r + 3, y + r - 2), radius=5,
                            fill=mix(BG, (20, 50, 70), a), outline=mix(BG, CYAN, a), width=4)
    # ribcage: curved ribs from the upper spine, towards the chest
    for u in (0.55, 0.64, 0.73, 0.82, 0.9):
        x, y = r5._bez(Hh, P["C"], S, u)
        x2, y2 = r5._bez(Hh, P["C"], S, min(1, u + 0.05))
        ux, uy = _norm((x, y), (x2, y2))
        nx, ny = -uy, ux
        if nx < 0:
            nx, ny = -nx, -ny
        pts = [(x + nx * s * (60 - 18 * abs(u - 0.75) * 4) + ux * (-12 * s * s), y + ny * s * 60 + uy * (-12 * s * s)) for s in (0, .3, .6, .85, 1.0)]
        d.line(pts, fill=mix(BG, CYAN, a * 0.9), width=6, joint="curve")
    # skull
    d.ellipse((head[0] - 44, head[1] - 46, head[0] + 44, head[1] + 42), outline=mix(BG, CYAN, a), width=8)
    d.line((head[0] + 10, head[1] + 30, head[0] + 52, head[1] + 24), fill=mix(BG, CYAN, a), width=7)
    d.line((S[0], S[1], head[0] - 6, head[1] + 34), fill=mix(BG, CYAN, a), width=10)
    # arm
    glow_line(d, S, P["el"], 14, CYAN, a, 0.8)
    glow_line(d, P["el"], P["hand"], 12, CYAN, a, 0.8)
    # joints
    for p, r in ((Hh, 20), (K, 19), (A, 15), (S, 18)):
        d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=mix(BG, (14, 30, 44), a), outline=bone, width=5)
    bx, by = P["bar"]
    d.ellipse((bx - 40, by - 40, bx + 40, by + 40), outline=mix(BG, GRAY, a), width=7)


def _times(spec):
    return float(spec.get("t0", 0.9)), float(spec.get("period", 2.8)), [float(x) for x in spec.get("t_m", [3, 6, 9, 12])]


def anatomy_draw(img, d, t, spec, D, es, st):
    t0, per, tm = _times(spec)
    a = 1 - 0.55 * ease((t - es) / 0.4)
    depth = 0.0
    if t >= t0:
        depth = (1 - math.cos(2 * math.pi * (t - t0) / per)) / 2
    k = ease_back((t - 0.3) / 0.5)
    # blueprint grid
    for gx in range(0, W, 90):
        d.line((gx, 500, gx, 1400), fill=mix(BG, (30, 46, 64), 0.25 * a), width=2)
    for gy in range(500, 1401, 90):
        d.line((0, gy, W, gy), fill=mix(BG, (30, 46, 64), 0.25 * a), width=2)
    d.rectangle((60, r5.GY, 900, r5.GY + 10), fill=mix(BG, (44, 80, 100), a))
    if k <= 0:
        return
    P = r5.pose(depth, 0, 0, 0)
    shapes = muscle_shapes(P)
    names = spec.get("muscles", ["QUADS", "GLUTES", "HAMSTRINGS", "CORE"])
    # muscles behind the bones
    for i, nm in enumerate(names):
        if nm not in shapes:
            continue
        p, q, w = shapes[nm]
        on = ease((t - tm[i]) / 0.5) if i < len(tm) else 0
        col = HOT[i % len(HOT)]
        pulse = 0.75 + 0.25 * math.sin(t * 6 + i) if on > 0 else 0
        base = mix(BG, col, a * (0.10 + 0.0))
        glow_line(d, p, q, w, col, a, 0.18 + 0.82 * on * pulse) if on > 0 else glow_line(d, p, q, w, col, a, 0.08)
    draw_bones(d, P, a, 0)
    # callouts
    lx = 700
    ly = 600
    shown = []
    for i, nm in enumerate(names):
        if nm in shapes and i < len(tm):
            on = ease_back((t - tm[i]) / 0.4)
            if on > 0.01:
                p, q, w = shapes[nm]
                shown.append((my_ := (p[1] + q[1]) / 2, i, nm, on, p, q))
    shown.sort()
    slots = []
    for slot, (my, i, nm, on, p, q) in enumerate(shown):
        col = HOT[i % len(HOT)]
        mx = (p[0] + q[0]) / 2
        ty = ly + slot * 140
        d.line((mx, my, lx - 10, ty + 34), fill=mix(BG, col, a * 0.8), width=4)
        d.ellipse((mx - 9, my - 9, mx + 9, my + 9), fill=mix(BG, col, a))
        rrect(d, (lx, ty, lx + 330, ty + 68), 18, mix(BG, (14, 22, 34), a), mix(BG, col, a), 4)
        d.text((lx + 165, ty + 36), nm, font=font(fit_text(d, nm, 44, 300)), fill=mix(BG, WHITE, a), anchor="mm")
    # scan line
    sy = 520 + ((t * 260) % 880)
    for j in range(6):
        d.line((0, sy - j * 3, W, sy - j * 3), fill=mix(BG, CYAN, a * 0.22 * (1 - j / 6)), width=3)
    # badge
    rrect(d, (240, 405, 840, 515), 30, mix(BG, PANEL, a), mix(BG, CYAN, a), 6)
    center_text(d, W // 2, 430, spec.get("badge", "WHAT'S WORKING"), 66, mix(BG, CYAN, a), max_w=540)


def anatomy_events(spec, D, es, st):
    t0, per, tm = _times(spec)
    ev = [("whoosh", 0.05), ("pop", 0.6), ("swap", es), ("done", tm[-1] + 0.3)]
    ev += [("pop", x) for x in tm]
    n = int((es - t0) / per)
    ev += [("rep", t0 + (i + 0.5) * per) for i in range(n)]
    return ev


rr.TEMPLATES.update({
    "anatomy": dict(base=render_reel3._base, draw=anatomy_draw, events=anatomy_events, duration=18),
})

if __name__ == "__main__":
    rr.main()
