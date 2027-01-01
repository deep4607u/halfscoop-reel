#!/usr/bin/env python3
"""Coach template: a human-like mannequin shows wrong form, then three fixes turn it into good form.
Usage: python3 render_reel5.py spec.json out.mp4 [--preview 2,6,12]
  coach  "lift":"SQUAT", "cues":["CHEST UP","HEELS DOWN","CORE TIGHT"],
         t0 (first rep starts), period (seconds per rep), t_cues [c1,c2,c3] (when each fix starts, 0.9 s long)
A faint green ghost shows the target pose behind the figure. Faults are marked in red and turn green when fixed.
"""
import math
import render_reel as rr
import render_reel3  # registers earlier templates and the voice wrapper
from render_reel import W, H, BG, PANEL, EDGE, DIM, WHITE, GRAY, ease, ease_back, mix, center_text, fit_text, \
    rrect, font
from render_reel4 import GREEN, RED

YEL3 = (235, 200, 60)
SKIN = (222, 190, 165)
PANTS = (52, 58, 84)
SHOE = (235, 238, 245)
GY = 1380  # floor
SC = 1.12  # figure scale
AX = 400   # ankle x


def lerp(a, b, t):
    return a + (b - a) * t


def _ik(A, Hh, L1, L2):
    dx, dy = Hh[0] - A[0], Hh[1] - A[1]
    dist = min(max(math.hypot(dx, dy), abs(L1 - L2) + 1), L1 + L2 - 1)
    a = (L1 * L1 - L2 * L2 + dist * dist) / (2 * dist)
    h = math.sqrt(max(L1 * L1 - a * a, 0))
    ux, uy = dx / dist, dy / dist
    nx, ny = -uy, ux
    if nx < 0:
        nx, ny = -nx, -ny
    return (A[0] + ux * a + nx * h, A[1] + uy * a + ny * h)


def pose(depth, f_round, f_lean, f_heel):
    L1, L2, LT = 190 * SC, 210 * SC, 230 * SC
    lift = 30 * SC * depth * f_heel
    A = (AX, GY - 14 - lift)
    top_h = 0.97 * (L1 + L2)
    bot_h = lerp(0.60, 0.66, f_lean) * (L1 + L2)
    Hh = (AX - lerp(95, 55, f_lean) * SC * depth, A[1] - lerp(top_h, bot_h, depth))
    K = _ik(A, Hh, L1, L2)
    phi = math.radians(lerp(6, lerp(38, 66, f_lean), depth))
    S = (Hh[0] + LT * math.sin(phi), Hh[1] - LT * math.cos(phi))
    sx, sy = S[0] - Hh[0], S[1] - Hh[1]
    n = math.hypot(sx, sy)
    px, py = -sy / n, sx / n  # points forward (chest side)
    bulge = 78 * SC * f_round * (0.35 + 0.65 * depth)
    C = ((Hh[0] + S[0]) / 2 - px * bulge, (Hh[1] + S[1]) / 2 - py * bulge)
    tx, ty = S[0] - C[0], S[1] - C[1]
    tn = math.hypot(tx, ty) or 1
    head = (S[0] + tx / tn * 96 * SC, S[1] + ty / tn * 96 * SC)
    heel = (AX - 36 * SC, GY - 12 - lift)
    toe = (AX + 92 * SC, GY - 12)
    bar = (S[0] - 10, S[1] - 14)
    return dict(A=A, K=K, H=Hh, S=S, C=C, head=head, heel=heel, toe=toe, bar=bar,
                el=(S[0] - 44, S[1] + 62), hand=(bar[0] + 22, bar[1] + 8))


def pose_dl(depth, f_round, f_lean, f_heel):
    """deadlift: round = rounded back, heel = hips too high (stiff legs), lean = bar drifting away from the legs"""
    L1, L2, LT = 190 * SC, 210 * SC, 230 * SC
    A = (AX, GY - 14)
    phi = math.radians(lerp(5, 52, depth))
    Sx = AX + 15 * SC + 95 * SC * f_lean * depth
    hip_h = lerp(0.97, lerp(0.66, 0.86, f_heel), depth) * (L1 + L2)
    Hh = (Sx - LT * math.sin(phi), A[1] - hip_h)
    S = (Hh[0] + LT * math.sin(phi), Hh[1] - LT * math.cos(phi))
    K = _ik(A, Hh, L1, L2)
    sx, sy = S[0] - Hh[0], S[1] - Hh[1]
    n = math.hypot(sx, sy)
    px, py = -sy / n, sx / n
    bulge = 78 * SC * f_round * (0.35 + 0.65 * depth)
    C = ((Hh[0] + S[0]) / 2 - px * bulge, (Hh[1] + S[1]) / 2 - py * bulge)
    tx, ty = S[0] - C[0], S[1] - C[1]
    tn = math.hypot(tx, ty) or 1
    head = (S[0] + tx / tn * 96 * SC, S[1] + ty / tn * 96 * SC)
    hand = (S[0], min(GY - 60, S[1] + 300 * SC))
    return dict(A=A, K=K, H=Hh, S=S, C=C, head=head, heel=(AX - 36 * SC, GY - 12), toe=(AX + 92 * SC, GY - 12),
                bar=hand, el=((S[0] + hand[0]) / 2, (S[1] + hand[1]) / 2), hand=hand)


def pose_pu(depth, f_round, f_lean, f_heel):
    """push-up: round = hips sagging, lean = short range of motion, heel = head dropping"""
    L = 680 * SC
    hx = 780
    depth = depth * lerp(1.0, 0.4, f_lean)
    ah = lerp(330 * SC, 110 * SC, depth)
    S = (hx, GY - 14 - ah)
    T = (hx - math.sqrt(L * L - ah * ah), GY - 14)
    ux, uy = (S[0] - T[0]) / L, (S[1] - T[1]) / L

    def at(sv):
        w = max(0.0, 1 - abs(sv - 450 * SC) / (300 * SC))
        dy = 100 * f_round * SC * w * (0.4 + 0.6 * depth)
        return (T[0] + ux * sv, T[1] + uy * sv + dy)

    A, K, Hh = at(50 * SC), at(240 * SC), at(450 * SC)
    S2 = at(L)
    head = (S[0] + 78 * SC, S[1] + 22 * SC + 60 * SC * f_heel)
    hand = (hx, GY - 14)
    el = ((S[0] + hand[0]) / 2 - 80 * SC * depth, (S[1] + hand[1]) / 2)
    return dict(A=A, K=K, H=Hh, S=S2, C=((Hh[0] + S2[0]) / 2, (Hh[1] + S2[1]) / 2), head=head, heel=A, toe=T,
                bar=None, el=el, hand=hand)


LIFTS = {
    "squat": dict(fn=pose, marks=[("C", "ROUND BACK", -1), ("heel", "HEELS UP", -1), ("S", "FOLDING", 1)]),
    "deadlift": dict(fn=pose_dl, marks=[("C", "ROUND BACK", -1), ("H", "HIPS HIGH", -1), ("hand", "BAR FAR", 1)]),
    "pushup": dict(fn=pose_pu, marks=[("H", "HIPS SAG", -1, 80), ("head", "HEAD DROP", -1, -90), ("S", "SHORT REP", -1)]),
}


def _bez(Hh, C, S, u):
    return ((1 - u) ** 2 * Hh[0] + 2 * u * (1 - u) * C[0] + u * u * S[0],
            (1 - u) ** 2 * Hh[1] + 2 * u * (1 - u) * C[1] + u * u * S[1])


def cap(d, p, q, w, col):
    d.line((p[0], p[1], q[0], q[1]), fill=col, width=int(round(w)))
    r = w / 2
    for c in (p, q):
        d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=col)


def draw_figure(d, P, shirt, a):
    bg = lambda c: mix(BG, c, a)
    A, K, Hh, S, C, head = P["A"], P["K"], P["H"], P["S"], P["C"], P["head"]
    cap(d, P["heel"], P["toe"], 34 * SC, bg(SHOE))
    cap(d, P["heel"], A, 40 * SC, bg(SKIN))
    cap(d, A, K, 52 * SC, bg(PANTS))
    cap(d, K, Hh, 66 * SC, bg(PANTS))
    for i in range(26):  # torso as overlapping discs along the spine curve
        u = i / 25
        x, y = _bez(Hh, C, S, u)
        r = SC * (lerp(40, 50, math.sin(u * math.pi * 0.9) if u < 0.5 else 1.0) if u > 0.02 else 38)
        d.ellipse((x - r, y - r, x + r, y + r), fill=bg(shirt))
    cap(d, S, head, 30, bg(SKIN))
    d.ellipse((head[0] - 42, head[1] - 42, head[0] + 42, head[1] + 42), fill=bg(SKIN))
    d.ellipse((head[0] + 8, head[1] - 12, head[0] + 20, head[1] + 0), fill=bg((30, 30, 40)))  # eye, facing right
    el, hand = P["el"], P["hand"]
    cap(d, S, el, 34, bg(SKIN))
    cap(d, el, hand, 28, bg(SKIN))
    if P.get("bar"):
        bx, by = P["bar"]
        d.ellipse((bx - 46, by - 46, bx + 46, by + 46), fill=bg((26, 28, 40)), outline=bg(GRAY), width=7)
        d.ellipse((bx - 10, by - 10, bx + 10, by + 10), fill=bg(rr.YEL))


def draw_ghost(d, P, a):
    col = mix(BG, GREEN, 0.38 * a)
    pts = [P["heel"], P["A"], P["K"], P["H"]]
    for p, q in zip(pts, pts[1:]):
        d.line((p[0], p[1], q[0], q[1]), fill=col, width=8)
    d.line((P["toe"][0], P["toe"][1], P["heel"][0], P["heel"][1]), fill=col, width=8)
    prev = P["H"]
    for i in range(1, 13):
        q = _bez(P["H"], P["C"], P["S"], i / 12)
        d.line((prev[0], prev[1], q[0], q[1]), fill=col, width=8)
        prev = q
    d.line((P["S"][0], P["S"][1], P["head"][0], P["head"][1]), fill=col, width=8)
    h = P["head"]
    d.ellipse((h[0] - 42, h[1] - 42, h[0] + 42, h[1] + 42), outline=col, width=6)


def _marker(d, x, y, label, fault, fixed, t, a, side=1):
    """A red tag while a fault shows, a green tick once it is fixed."""
    if fault > 0.25:
        col = RED
        txt = label
        pulse = 0.5 + 0.5 * math.sin(t * 7)
        r = 20 + 6 * pulse
        d.ellipse((x - r, y - r, x + r, y + r), outline=mix(BG, col, a), width=5)
        fs = 40
    elif fixed > 0:
        col = GREEN
        txt = "OK"
        r = 22
        d.ellipse((x - r, y - r, x + r, y + r), fill=mix(BG, col, a * fixed))
        fs = 44
    else:
        return
    tx = x + side * 60
    anchor = "lm" if side > 0 else "rm"
    wbox = d.textlength(txt, font=font(fs)) + 28
    x0 = tx - 10 if side > 0 else tx - wbox + 10
    rrect(d, (x0, y - 34, x0 + wbox, y + 34), 16, mix(BG, (30, 18, 22) if col == RED else (18, 40, 26), a),
          mix(BG, col, a), 3)
    d.text((x0 + wbox / 2, y + 2), txt, font=font(fs), fill=mix(BG, col, a), anchor="mm")


def _times(spec, es):
    t0 = float(spec.get("t0", 1.2))
    P = float(spec.get("period", 2.8))
    cues = [float(x) for x in spec.get("t_cues", [6.0, 9.0, 12.0])]
    return t0, P, cues


def _faults(t, cues):
    fix = [ease((t - c) / 0.9) for c in cues]
    return 1 - fix[0], 1 - fix[2], 1 - fix[1], fix  # round, lean, heel, fix amounts


def coach_draw(img, d, t, spec, D, es, st):
    t0, P, cues = _times(spec, es)
    a = 1 - 0.55 * ease((t - es) / 0.4)
    depth = 0.0
    if t >= t0:
        depth = (1 - math.cos(2 * math.pi * (t - t0) / P)) / 2
    fr, fl, fh, fix = _faults(t, cues)
    fault = (fr + fl + fh) / 3
    k = ease_back((t - 0.4) / 0.5)
    # floor
    d.rectangle((60, GY, 900, GY + 12), fill=mix(BG, (44, 50, 68), a))
    for x in range(80, 900, 60):
        d.line((x, GY + 12, x - 24, GY + 40), fill=mix(BG, (34, 38, 52), a), width=4)
    if k <= 0:
        return
    cfg = LIFTS[str(spec.get("lift", "squat")).lower()]
    ghost = cfg["fn"](depth, 0, 0, 0)
    if fault > 0.02:
        draw_ghost(d, ghost, a * min(1.0, fault * 3))
    shirt = mix(YEL3, RED, (fault - 0.5) * 2) if fault > 0.5 else mix(GREEN, YEL3, fault * 2)
    shirt = mix(shirt, (40, 44, 60), 0.3)
    P_ = cfg["fn"](depth, fr, fl, fh)
    draw_figure(d, P_, shirt, a)
    # fault markers (the level only shows while the squat is deep enough to see it)
    dd = min(1.0, depth * 2.2)
    if t >= t0:
        for (key, label, side, *dyy), fa, fx in zip(cfg["marks"], (fr, fh, fl), (fix[0], fix[1], fix[2])):
            if key == "S":
                px_, py_ = P_["S"][0], P_["S"][1] - 70
            elif key == "heel":
                px_, py_ = P_["heel"][0], P_["heel"][1] + 8
            else:
                px_, py_ = P_[key]
            _marker(d, px_, py_ + (dyy[0] if dyy else 0), label, fa * dd, fx, t, a, side=side)
    # status badge
    if t < cues[0]:
        txt, col = "WRONG FORM", RED
    elif t < float(spec.get("t_right", cues[2] + 0.9)):
        txt, col = "FIXING IT...", rr.YEL
    else:
        txt, col = "RIGHT FORM", GREEN
    if t < es + 0.3:
        rrect(d, (240, 405, 840, 515), 30, mix(BG, PANEL, a), mix(BG, col, a), 6)
        center_text(d, W // 2, 430, txt, 70, mix(BG, col, a), max_w=540)
    # cue pill
    labels = spec.get("cues", ["CHEST UP", "HEELS DOWN", "CORE TIGHT"])
    cur = -1
    for i, c in enumerate(cues):
        if t >= c - 0.1:
            cur = i
    if cur >= 0 and t < es:
        kk = ease_back((t - cues[cur] + 0.1) / 0.4)
        if kk > 0:
            y = 1500 + (1 - min(1, kk)) * 80
            rrect(d, (80, y, 1000, y + 130), 30, mix(BG, (22, 40, 28), a), mix(BG, GREEN, a), 5)
            d.ellipse((120, y + 25, 200, y + 105), fill=mix(BG, rr.YEL, a))
            d.text((160, y + 66), str(cur + 1), font=font(64), fill=(14, 14, 20), anchor="mm")
            d.text((240, y + 66), labels[cur], font=font(fit_text(d, labels[cur], 78, 700)),
                   fill=mix(BG, WHITE, a), anchor="lm")


def coach_events(spec, D, es, st):
    t0, P, cues = _times(spec, es)
    ev = [("whoosh", 0.05), ("pop", 0.6), ("swap", es), ("fail", t0 + 0.5 * P), ("done", float(spec.get("t_right", cues[2] + 0.9)))]
    ev += [("pop", c) for c in cues]
    n = int((es - t0) / P)
    ev += [("rep", t0 + (i + 0.5) * P) for i in range(n)]
    return ev


rr.TEMPLATES.update({
    "coach": dict(base=render_reel3._base, draw=coach_draw, events=coach_events, duration=18),
})

if __name__ == "__main__":
    rr.main()
