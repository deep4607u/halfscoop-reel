#!/usr/bin/env python3
"""Four more looks for the gym channel. Each one has a different kind of human figure.
  front    front-view body silhouette, muscle map lights up group by group
  cartoon  big-head cartoon athlete with speech bubbles (myth / question reels)
  pixel    8-bit hero lifting, XP bar fills, LEVEL UP at the end
  posture  side-view posture check, plumb line and joint dots go from red to green
Usage: python3 render_reel7.py spec.json out.mp4 [--preview 2,6,12]
"""
import math
import render_reel as rr
import render_reel3
import render_reel5 as r5
from render_reel import W, H, BG, PANEL, WHITE, GRAY, ease, ease_back, mix, center_text, fit_text, rrect, font
from render_reel4 import GREEN, RED

CYAN = (80, 220, 255)
PALETTE = [(255, 90, 140), (255, 170, 60), (170, 240, 80), (190, 120, 255), (80, 220, 255)]


def _fade(t, es):
    return 1 - 0.55 * ease((t - es) / 0.4)


def _label(d, x, y, text, col, a, w=330):
    rrect(d, (x, y, x + w, y + 68), 18, mix(BG, (14, 22, 34), a), mix(BG, col, a), 4)
    d.text((x + w / 2, y + 36), text, font=font(fit_text(d, text, 44, w - 30)), fill=mix(BG, WHITE, a), anchor="mm")


def _cap(d, p, q, w, col):
    r5.cap(d, p, q, w, col)


# ---------------------------------------------------------------- front muscle map
def front_draw(img, d, t, spec, D, es, st):
    a = _fade(t, es)
    cx = 400
    bob = 5 * math.sin(t * 2.2)
    base = mix(BG, (58, 68, 92), a)
    edge = mix(BG, (110, 124, 160), a)

    def B(p, q, w):
        _cap(d, (p[0], p[1] + bob), (q[0], q[1] + bob), w + 8, edge)
        _cap(d, (p[0], p[1] + bob), (q[0], q[1] + bob), w, base)

    # silhouette
    d.ellipse((cx - 56, 560 + bob, cx + 56, 682 + bob), fill=edge)
    d.ellipse((cx - 50, 566 + bob, cx + 50, 676 + bob), fill=base)
    B((cx, 690), (cx, 730), 50)
    d.polygon([(cx - 170, 740 + bob), (cx + 170, 740 + bob), (cx + 100, 1010 + bob), (cx - 100, 1010 + bob)], fill=edge)
    d.polygon([(cx - 162, 748 + bob), (cx + 162, 748 + bob), (cx + 94, 1004 + bob), (cx - 94, 1004 + bob)], fill=base)
    for s in (-1, 1):
        B((cx + s * 168, 765), (cx + s * 222, 930), 58)
        B((cx + s * 222, 930), (cx + s * 236, 1080), 46)
        B((cx + s * 56, 1030), (cx + s * 66, 1220), 92)
        B((cx + s * 66, 1220), (cx + s * 66, 1385), 66)
    names = spec.get("groups", ["CHEST", "SHOULDERS", "BICEPS", "ABS", "QUADS"])
    tg = [float(x) for x in spec.get("t_g", [2.5, 4.5, 6.5, 8.5, 10.5])]
    active = {}
    for i, nm in enumerate(names):
        on = ease((t - tg[i]) / 0.5) if i < len(tg) else 0
        active[nm] = (on, PALETTE[i % len(PALETTE)])

    def glow(nm):
        on, col = active.get(nm, (0, PALETTE[0]))
        pulse = 0.7 + 0.3 * math.sin(t * 6)
        return mix(mix(BG, (70, 80, 106), a), col, a * (0.15 + 0.85 * on * pulse) if on > 0 else 0.0) if on > 0 else mix(BG, (82, 94, 124), a)

    for s in (-1, 1):  # chest
        x0 = cx + s * 72
        d.ellipse((x0 - 72, 770 + bob, x0 + 72, 860 + bob), fill=glow("CHEST"))
    for s in (-1, 1):  # shoulders
        d.ellipse((cx + s * 172 - 48, 745 + bob, cx + s * 172 + 48, 835 + bob), fill=glow("SHOULDERS"))
    for s in (-1, 1):  # biceps
        _cap(d, (cx + s * 190, 835 + bob), (cx + s * 214, 910 + bob), 42, glow("BICEPS"))
    for r_ in range(3):  # abs
        for s in (-1, 1):
            x0 = cx + s * 30
            y0 = 880 + r_ * 50 + bob
            d.rounded_rectangle((x0 - 24, y0, x0 + 24, y0 + 42), radius=10, fill=glow("ABS"))
    for s in (-1, 1):  # quads
        _cap(d, (cx + s * 58, 1060 + bob), (cx + s * 64, 1190 + bob), 72, glow("QUADS"))
    # callouts
    pos = {"CHEST": (cx + 70, 815), "SHOULDERS": (cx + 172, 790), "BICEPS": (cx + 200, 870),
           "ABS": (cx + 30, 950), "QUADS": (cx + 64, 1125)}
    lx = 690
    shown = [(pos[n][1], i, n) for i, n in enumerate(names) if n in pos and active[n][0] > 0.05]
    shown.sort()
    for slot, (py, i, nm) in enumerate(shown):
        col = active[nm][1]
        ty = 600 + slot * 130
        px, py2 = pos[nm]
        d.line((px, py2 + bob, lx - 8, ty + 34), fill=mix(BG, col, a * 0.8), width=4)
        d.ellipse((px - 9, py2 + bob - 9, px + 9, py2 + bob + 9), fill=mix(BG, col, a))
        _label(d, lx, ty, nm, col, a, 300)
    rrect(d, (240, 405, 840, 515), 30, mix(BG, PANEL, a), mix(BG, CYAN, a), 6)
    center_text(d, W // 2, 430, spec.get("badge", "MUSCLE MAP"), 66, mix(BG, CYAN, a), max_w=540)


# ---------------------------------------------------------------- cartoon coach
def cartoon_draw(img, d, t, spec, D, es, st):
    a = _fade(t, es)
    cx = 440
    acc = rr.ACCENTS[spec.get("accent", "lime")] if hasattr(rr, "ACCENTS") and spec.get("accent") in getattr(rr, "ACCENTS", {}) else (170, 240, 80)
    bob = 22 * abs(math.sin(t * 2.6))
    ink = mix(BG, (10, 10, 16), a)
    skin = mix(BG, (245, 200, 160), a)
    shirt = mix(BG, acc, a)
    pants = mix(BG, (60, 72, 140), a)
    yb = 1020 + bob * 0.4

    def blob(box, fill, w=10):
        x0, y0, x1, y1 = box
        d.ellipse((x0 - w, y0 - w, x1 + w, y1 + w), fill=ink)
        d.ellipse(box, fill=fill)

    def limb(p, q, wd, fill):
        _cap(d, p, q, wd + 20, ink)
        _cap(d, p, q, wd, fill)

    up = 0.5 + 0.5 * math.sin(t * 2.6)
    # legs
    limb((cx - 55, yb + 120), (cx - 70, 1370), 56, pants)
    limb((cx + 55, yb + 120), (cx + 70, 1370), 56, pants)
    blob((cx - 120, 1345, cx - 20, 1400), mix(BG, (240, 240, 250), a), 8)
    blob((cx + 20, 1345, cx + 120, 1400), mix(BG, (240, 240, 250), a), 8)
    # torso
    d.rounded_rectangle((cx - 100 - 10, yb - 120 - 10, cx + 100 + 10, yb + 150 + 10), radius=70, fill=ink)
    d.rounded_rectangle((cx - 100, yb - 120, cx + 100, yb + 150), radius=62, fill=shirt)
    # arms with dumbbells: curl motion
    for s in (-1, 1):
        sh = (cx + s * 105, yb - 70)
        hand = (cx + s * (150 + 30 * up), yb + 90 - 150 * up)
        limb(sh, ((sh[0] + hand[0]) / 2 + s * 40, (sh[1] + hand[1]) / 2 + 60), 46, skin)
        el = ((sh[0] + hand[0]) / 2 + s * 40, (sh[1] + hand[1]) / 2 + 60)
        limb(el, hand, 42, skin)
        d.rounded_rectangle((hand[0] - 50, hand[1] - 16, hand[0] + 50, hand[1] + 16), radius=10, fill=ink)
        d.rounded_rectangle((hand[0] - 62, hand[1] - 40, hand[0] - 32, hand[1] + 40), radius=10, fill=mix(BG, GRAY, a), outline=ink, width=6)
        d.rounded_rectangle((hand[0] + 32, hand[1] - 40, hand[0] + 62, hand[1] + 40), radius=10, fill=mix(BG, GRAY, a), outline=ink, width=6)
        blob((hand[0] - 26, hand[1] - 26, hand[0] + 26, hand[1] + 26), skin, 7)
    # head
    hy = yb - 270
    blob((cx - 118, hy - 118, cx + 118, hy + 118), skin, 10)
    d.pieslice((cx - 118, hy - 126, cx + 118, hy + 60), 180, 360, fill=mix(BG, (40, 30, 30), a))
    blink = 1 if (t % 3.2) > 0.12 else 0.15
    for s in (-1, 1):
        ex = cx + s * 48
        d.ellipse((ex - 26, hy - 24, ex + 26, hy - 24 + 56 * blink), fill=mix(BG, WHITE, a), outline=ink, width=5)
        d.ellipse((ex - 9 + 6, hy - 6, ex + 9 + 6, hy + 12 * blink), fill=ink)
        d.line((ex - 30, hy - 52 - 6 * up, ex + 28, hy - 44 + 6 * up) if s < 0 else (ex - 28, hy - 44 + 6 * up, ex + 30, hy - 52 - 6 * up),
               fill=ink, width=9)
    d.arc((cx - 55, hy + 10, cx + 55, hy + 85), 15, 165, fill=ink, width=9)
    # speech bubble
    bub = spec.get("bubble", ["GYM MYTH?", "REALLY?"])
    tb = [float(x) for x in spec.get("t_b", [1.0, 5.0])]
    idx = 0
    for i, tt in enumerate(tb):
        if t >= tt:
            idx = i
    kk = ease_back((t - tb[idx]) / 0.35)
    if kk > 0.01 and t < es + 0.3:
        txt = bub[min(idx, len(bub) - 1)]
        bx0, by0, bx1, by1 = 120, 440 + (1 - min(1, kk)) * 40, 960, 620
        d.rounded_rectangle((bx0 - 8, by0 - 8, bx1 + 8, by1 + 8), radius=44, fill=ink)
        d.rounded_rectangle((bx0, by0, bx1, by1), radius=38, fill=mix(BG, WHITE, a))
        d.polygon([(cx - 40, by1 - 2), (cx + 40, by1 - 2), (cx - 10, by1 + 60)], fill=ink)
        d.polygon([(cx - 30, by1 - 10), (cx + 30, by1 - 10), (cx - 8, by1 + 42)], fill=mix(BG, WHITE, a))
        d.text((W // 2, (by0 + by1) / 2), txt, font=font(fit_text(d, txt, 84, 760)), fill=ink, anchor="mm")


# ---------------------------------------------------------------- pixel hero
HERO_UP = [
    "....kkkkkk....",
    "...kHHHHHHk...",
    "..kHHHHHHHHk..",
    "..kHssssssHk..",
    "..kssessesssk.",
    "..kssssssssk..",
    "...kssmmsssk..",
    "..gggggggggg..",
    ".sbgbbbbbbgbs.",
    ".sbbbbbbbbbbs.",
    ".sbbbbbbbbbbs.",
    "..bbbbbbbbbb..",
    "..bbbbbbbbbb..",
    "..ppppppppp...",
    "..pppp.pppp...",
    "..pppp.pppp...",
    "..kkkk.kkkk...",
]
HERO_DN = [
    "..............",
    "....kkkkkk....",
    "...kHHHHHHk...",
    "..kHHHHHHHHk..",
    "..kHssssssHk..",
    "..kssessesssk.",
    "..kssssssssk..",
    "...kssmmsssk..",
    "..bbbbbbbbbb..",
    "gggggggggggggg",
    "sbbbbbbbbbbbbs",
    "s.bbbbbbbbbb.s",
    "..bbbbbbbbbb..",
    "..ppppppppp...",
    "..pppp.pppp...",
    "..pppp.pppp...",
    "..kkkk.kkkk...",
]


def pixel_draw(img, d, t, spec, D, es, st):
    a = _fade(t, es)
    u = 22
    cols = {"k": (16, 12, 28), "H": (120, 70, 40), "s": (248, 200, 150), "e": (20, 20, 30), "m": (200, 70, 70),
            "b": (255, 90, 140), "p": (60, 80, 200), "g": (190, 196, 210)}
    per = float(spec.get("period", 1.6))
    up = int((t / per) % 2) == 0
    spr = HERO_UP if up else HERO_DN
    ox = (W - 14 * u) // 2 - 60
    oy = 840 + (0 if up else 22)
    # stars
    for i in range(40):
        sx = (i * 263) % W
        sy = 520 + (i * 137) % 700
        tw = 0.4 + 0.6 * abs(math.sin(t * 2 + i))
        d.rectangle((sx, sy, sx + 8, sy + 8), fill=mix(BG, (200, 190, 255), a * 0.35 * tw))
    for r_, row in enumerate(spr):
        for c, ch in enumerate(row):
            if ch != ".":
                col = cols[ch]
                d.rectangle((ox + c * u, oy + r_ * u, ox + (c + 1) * u - 1, oy + (r_ + 1) * u - 1), fill=mix(BG, col, a))
    # barbell plates on the grey bar
    by = oy + (8 if up else 9) * u + u // 2
    for dx in (-2, 0):
        px = ox - 2 * u + dx * 0 if False else ox - 3 * u
    for px in (ox - 3 * u, ox + 14 * u + u // 2):
        d.rectangle((px, by - 2 * u, px + 2 * u, by + 2 * u), fill=mix(BG, (30, 34, 50), a))
        d.rectangle((px + 4, by - 2 * u + 4, px + 2 * u - 4, by + 2 * u - 4), fill=mix(BG, (90, 100, 130), a))
    # floor tiles
    for i in range(0, W, 60):
        d.rectangle((i, 1280, i + 58, 1338), fill=mix(BG, (70, 50, 120) if (i // 60) % 2 else (54, 40, 100), a))
    # XP bar
    tu = float(spec.get("t_up", 13.0))
    fill = min(1.0, max(0.0, (t - 1.0) / max(1.0, tu - 1.0)))
    d.text((90, 1400), "XP", font=font(52), fill=mix(BG, rr.YEL, a), anchor="lm")
    d.rectangle((190, 1372, 960, 1428), fill=mix(BG, (10, 10, 20), a), outline=mix(BG, WHITE, a), width=6)
    seg = int(fill * 20)
    for i in range(seg):
        d.rectangle((198 + i * 37, 1380, 198 + i * 37 + 31, 1420), fill=mix(BG, (170, 240, 80), a))
    if t >= tu and t < es + 0.3:
        blink = int((t - tu) * 4) % 2 == 0
        rrect(d, (130, 480, 950, 620), 20, mix(BG, (20, 14, 40), a), mix(BG, rr.YEL, a), 8)
        center_text(d, W // 2, 505, "LEVEL UP!" if blink else "LEVEL UP", 96, mix(BG, rr.YEL, a), max_w=740)
    else:
        rrect(d, (130, 480, 950, 620), 20, mix(BG, (20, 14, 40), a), mix(BG, (255, 90, 140), a), 8)
        center_text(d, W // 2, 512, spec.get("badge", "REP QUEST"), 84, mix(BG, (255, 90, 140), a), max_w=740)


# ---------------------------------------------------------------- posture check
def posture_pts(f):
    """f = 0 slouched .. 1 aligned. Returns joint points, ankle fixed."""
    ax, ay = 430, 1330
    kx, ky = ax + 8 * (1 - f) + 2, 1130
    hx, hy = ax - 12 * (1 - f) - 4, 930
    sx, sy = ax + 46 * (1 - f) + 2, 700
    ex, ey = ax + 120 * (1 - f) + 4, 590
    return dict(ankle=(ax, ay), knee=(kx, ky), hip=(hx, hy), shoulder=(sx, sy), ear=(ex, ey))


def posture_draw(img, d, t, spec, D, es, st):
    a = _fade(t, es)
    tf = float(spec.get("t_fix", 7.0))
    f = ease((t - tf) / 1.6)
    P = posture_pts(f)
    ax = P["ankle"][0]
    for gx in range(0, W, 90):  # wall grid
        d.line((gx, 540, gx, 1380), fill=mix(BG, (30, 42, 60), 0.3 * a), width=2)
    for gy in range(540, 1381, 90):
        d.line((0, gy, W, gy), fill=mix(BG, (30, 42, 60), 0.3 * a), width=2)
    d.rectangle((60, 1340, 900, 1352), fill=mix(BG, (44, 60, 84), a))
    skin = mix(BG, (222, 190, 165), a)
    shirt = mix(BG, mix(RED, GREEN, f), a)
    pants = mix(BG, (52, 58, 84), a)
    # body
    _cap(d, (ax - 30, 1334), (ax + 90, 1334), 34, mix(BG, (235, 238, 245), a))
    _cap(d, P["ankle"], P["knee"], 54, pants)
    _cap(d, P["knee"], P["hip"], 70, pants)
    _cap(d, P["hip"], P["shoulder"], 104, shirt)
    _cap(d, P["shoulder"], P["ear"], 34, skin)
    ex, ey = P["ear"]
    d.ellipse((ex - 50, ey - 52, ex + 50, ey + 48), fill=skin)
    d.ellipse((ex + 16, ey - 14, ex + 30, ey), fill=mix(BG, (30, 30, 40), a))
    arm_end = (P["hip"][0] + 6, P["hip"][1] + 40)
    _cap(d, P["shoulder"], (P["shoulder"][0] - 6, 880), 30, skin)
    _cap(d, (P["shoulder"][0] - 6, 880), arm_end, 26, skin)
    # plumb line
    for y in range(540, 1340, 26):
        d.line((ax, y, ax, y + 14), fill=mix(BG, CYAN, a * 0.9), width=4)
    # joint dots + labels
    names = [("ear", "EAR"), ("shoulder", "SHOULDER"), ("hip", "HIP"), ("knee", "KNEE"), ("ankle", "ANKLE")]
    for key, lab in names:
        x, y = P[key]
        off = x - ax
        ok = abs(off) < 14
        col = GREEN if ok else RED
        r = 18 + (4 * math.sin(t * 7) if not ok else 0)
        d.ellipse((x - r, y - r, x + r, y + r), fill=mix(BG, col, a), outline=mix(BG, WHITE, a), width=4)
        if not ok:
            d.line((ax, y, x, y), fill=mix(BG, RED, a), width=5)
        ty = y - 34
        _label(d, 640, ty, lab, col, a, 290)
        d.line((x + r + 6, y, 636, ty + 34), fill=mix(BG, col, a * 0.6), width=3)
    if t < tf:
        txt, col = "SLOUCHED", RED
    elif f < 0.98:
        txt, col = "ALIGNING...", rr.YEL
    else:
        txt, col = "STACKED", GREEN
    rrect(d, (240, 405, 840, 515), 30, mix(BG, PANEL, a), mix(BG, col, a), 6)
    center_text(d, W // 2, 430, txt, 70, mix(BG, col, a), max_w=540)


def _ev(spec, D, es, st):
    return [("whoosh", 0.05), ("pop", 0.6), ("swap", es), ("done", es - 2.0)]


rr.TEMPLATES.update({
    "front": dict(base=render_reel3._base, draw=front_draw, events=_ev, duration=18),
    "cartoon": dict(base=render_reel3._base, draw=cartoon_draw, events=_ev, duration=18),
    "pixel": dict(base=render_reel3._base, draw=pixel_draw, events=_ev, duration=18),
    "posture": dict(base=render_reel3._base, draw=posture_draw, events=_ev, duration=18),
})

if __name__ == "__main__":
    rr.main()
