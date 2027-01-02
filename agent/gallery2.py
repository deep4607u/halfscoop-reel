"""12 audio-locked looks: every picture shows what the voice is saying at that moment (stills of 'Rule two: add weight')."""
import math, random, sys
from PIL import Image, ImageFilter, ImageChops
import render_reel as rr
from gfx import G, vgrad, radial, lighten, darken
from render_reel import W, H
SS = 2
F = lambda n: rr.font(n)


def head(g, col=(255, 255, 255), sub=(160, 170, 200)):
    g.text((540, 150), "NAYA SAAL, 3 RULES", 86, col)
    g.text((540, 1860), "@halfscoop_3", 34, sub)


def dumbbell(g, cx, cy, s=1.0, col=(230, 235, 245), plate=(60, 70, 100), n=2):
    g.line((cx - 260 * s, cy), (cx + 260 * s, cy), 22 * s, col)
    for side in (-1, 1):
        for i in range(n):
            x = cx + side * (170 + i * 46) * s
            h = (150 - i * 30) * s
            g.rrect((x - 20 * s, cy - h / 2, x + 20 * s, cy + h / 2), 10 * s, fill=plate, outline=lighten(plate, .4), width=3)


def check(g, x, y, r, col):
    g.circ((x, y), r, fill=col)
    g.line((x - r * .45, y), (x - r * .1, y + r * .38), r * .22, (10, 14, 26))
    g.line((x - r * .1, y + r * .38), (x + r * .5, y - r * .38), r * .22, (10, 14, 26))


def s01_karaoke():
    g = G(vgrad([(0, (16, 12, 40)), (1, (6, 6, 18))])); head(g)
    g.text((540, 420), "RULE TWO", 60, (255, 190, 60))
    words = ["Har", "hafte", "thoda", "WEIGHT", "badhao"]
    y = 700
    st = ["done", "done", "done", "now", "next"]
    for w, s in zip(words, st):
        size = 150 if s == "now" else 120
        tw = g.text_w(w, size)
        if s == "now":
            g.rrect((540 - tw / 2 - 40, y - 95, 540 + tw / 2 + 40, y + 95), 40, fill=(255, 190, 60))
            g.text((540, y + 4), w, size, (20, 14, 30))
        else:
            g.text((540, y), w, size, (255, 255, 255) if s == "done" else (90, 96, 130))
        y += 200
    g.rrect((120, 1700, 960, 1730), 15, fill=(40, 44, 80)); g.rrect((120, 1700, 620, 1730), 15, fill=(255, 190, 60))
    return g.out()


def s02_icon():
    g = G(vgrad([(0, (255, 230, 120)), (1, (255, 150, 60))])); head(g, (30, 20, 50), (90, 50, 30))
    g.circ((540, 880), 420, fill=(255, 245, 200))
    dumbbell(g, 540, 900, 1.35, col=(40, 30, 60), plate=(255, 120, 60), n=3)
    for i, (x, y) in enumerate(((800, 560), (860, 640))):
        g.line((x - 40, y), (x + 40, y), 22, (40, 30, 60)); g.line((x, y - 40), (x, y + 40), 22, (40, 30, 60))
    g.text((540, 1330), "A LITTLE MORE", 120, (40, 24, 60))
    g.text((540, 1460), "EVERY WEEK", 120, (255, 255, 255))
    return g.out()


def s03_wave():
    g = G(vgrad([(0, (6, 4, 20)), (1, (30, 8, 60))])); head(g)
    rnd = random.Random(3)
    for i in range(38):
        x = 70 + i * 26
        a = (0.35 + 0.65 * abs(math.sin(i * .5))) * (0.5 + rnd.random() * 0.5)
        h = 420 * a
        col = (255, 60, 160) if 12 < i < 26 else (90, 200, 255)
        g.bloom(lambda L, x=x, h=h, col=col: L.rrect((x - 8, 900 - h, x + 8, 900 + h), 8, fill=col), 14, 0.8)
        g.rrect((x - 8, 900 - h, x + 8, 900 + h), 8, fill=lighten(col, .3))
    g.rrect((80, 1350, 1000, 1590), 40, fill=(16, 14, 40), outline=(255, 60, 160), width=4)
    g.text((540, 1420), "RULE TWO", 46, (255, 60, 160))
    g.text((540, 1512), "ADD WEIGHT", 100, (255, 255, 255))
    return g.out()


def s04_chat():
    g = G(vgrad([(0, (18, 24, 44)), (1, (8, 10, 24))])); head(g)
    msgs = [("Rule one: show up", 0), ("Rule two: add a little weight each week", 1), ("...", 2)]
    y = 420
    for t, k in msgs:
        w = max(300, g.text_w(t, 52) + 90)
        x1 = 1000; x0 = x1 - w
        col = (40, 200, 120) if k < 2 else (60, 66, 100)
        g.rrect((x0, y, x1, y + 130), 50, fill=col if k < 2 else (60, 66, 100))
        g.text((x0 + 45, y + 65), t, 52, (255, 255, 255), anchor="lm")
        g.text((x1, y + 160), "Coach  seen" if k < 2 else "typing", 28, (110, 120, 160), anchor="rm")
        y += 260
    g.circ((180, 1300), 70, fill=(255, 190, 60)); g.text((180, 1302), "C", 80, (20, 14, 30))
    g.rrect((80, 1560, 1000, 1700), 70, fill=(24, 28, 56), outline=(60, 70, 120), width=3)
    g.text((140, 1630), "Reply...", 50, (100, 110, 150), anchor="lm")
    return g.out()


def s05_road():
    g = G(vgrad([(0, (40, 60, 130)), (1, (10, 14, 40))])); head(g)
    pts = [(200, 1650), (820, 1380), (260, 1080), (800, 780), (340, 520)]
    for p, q in zip(pts, pts[1:]):
        g.line(p, q, 90, (30, 34, 60)); g.line(p, q, 8, (255, 220, 100), cap=False)
    nodes = [((820, 1380), "1 SHOW UP", True), ((260, 1080), "2 ADD WEIGHT", None), ((800, 780), "3 SLEEP", False)]
    for (x, y), t, st in nodes:
        col = (60, 220, 140) if st else ((255, 190, 60) if st is None else (90, 96, 140))
        g.circ((x, y), 64, fill=col)
        if st: check(g, x, y, 40, (255, 255, 255))
        g.text((x, y + 110), t, 48, (255, 255, 255))
    g.circ((260, 1010), 30, fill=(255, 255, 255)); g.line((260, 1040), (260, 1110), 18, (255, 255, 255))
    return g.out()


def s06_cards():
    g = G(vgrad([(0, (30, 16, 50)), (1, (8, 6, 20))])); head(g)
    for i, (t, col, rot) in enumerate((("3  SLEEP", (150, 160, 255), -6), ("1  SHOW UP", (255, 190, 90), 5), ("2  ADD WEIGHT", (255, 120, 90), -2))):
        cx, cy = 540 + rot * 10, 900 + (i - 2) * 60
        pts = [(-380, -380), (380, -380), (380, 380), (-380, 380)]
        a = math.radians(rot)
        rp = [(cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)) for x, y in pts]
        g.shadow(lambda L, rp=rp: L.poly(rp, fill=(255, 255, 255)), 24, .6, (0, 20))
        g.poly(rp, fill=col)
        if i == 2:
            dumbbell(g, cx, cy - 40, 1.0, col=(30, 20, 50), plate=(30, 20, 50), n=2)
            g.text((cx, cy + 250), t, 90, (30, 20, 50))
    return g.out()


def s07_bars():
    g = G(vgrad([(0, (8, 24, 40)), (1, (4, 10, 20))])); head(g)
    g.text((540, 400), "ADD A LITTLE EACH WEEK", 62, (120, 230, 200))
    for i, h in enumerate((300, 380, 470, 580)):
        x = 180 + i * 220
        g.rrect((x - 80, 1500 - h, x + 80, 1500), 22, fill=(60, 220, 170) if i < 3 else (255, 190, 60))
        g.text((x, 1570), "WEEK %d" % (i + 1), 42, (200, 220, 230))
    g.line((150, 1500), (930, 1500), 6, (80, 100, 120))
    dumbbell(g, 850, 780, .5, col=(230, 235, 245), plate=(255, 190, 60), n=3)
    return g.out()


def s08_notebook():
    g = G(vgrad([(0, (250, 244, 225)), (1, (236, 226, 200))]))
    for y in range(300, 1800, 90): g.line((0, y), (W, y), 3, (160, 190, 230), cap=False)
    g.line((140, 0), (140, H), 5, (230, 120, 120), cap=False)
    g.text((540, 170), "NAYA SAAL, 3 RULES", 86, (30, 40, 90))
    rows = [("1. show up", True), ("2. add weight", False), ("3. sleep", None)]
    y = 540
    for t, done in rows:
        col = (30, 40, 90) if done is not None else (170, 170, 190)
        g.text((200, y), t, 110, col, anchor="lm")
        if done: g.line((190, y + 38), (190 + g.text_w(t, 110), y + 38), 10, (40, 160, 90))
        if done is False:
            w = g.text_w(t, 110)
            g.line((190, y + 50), (190 + w, y + 40), 14, (255, 190, 60))
            g.circ((190 + w + 70, y), 40, outline=(230, 60, 60), width=8)
        y += 260
    g.text((540, 1860), "@halfscoop_3", 34, (120, 110, 100))
    return g.out()


def s09_comic():
    g = G(vgrad([(0, (255, 236, 160)), (1, (255, 200, 120))])); g.text((540, 150), "NAYA SAAL, 3 RULES", 86, (40, 20, 40)); g.text((540, 1860), "@halfscoop_3", 34, (120, 70, 50))
    for i, (t, on) in enumerate((("SHOW UP", 1), ("ADD WEIGHT", 2), ("SLEEP", 0))):
        y0 = 260 + i * 520
        g.rrect((70, y0, 1010, y0 + 480), 16, fill=(255, 255, 255) if on else (240, 226, 190), outline=(40, 20, 40), width=10)
        if on == 1:
            g.circ((300, y0 + 250), 120, fill=(255, 190, 60)); g.text((300, y0 + 250), "GYM", 60, (40, 20, 40))
            g.text((700, y0 + 240), t, 110, (40, 20, 40))
        if on == 2:
            dumbbell(g, 400, y0 + 240, .9, col=(40, 20, 40), plate=(255, 90, 90), n=2)
            g.text((820, y0 + 90), "+", 120, (230, 60, 60)); g.text((540, y0 + 420), t, 70, (40, 20, 40))
        if on == 0:
            g.text((540, y0 + 240), "???", 200, (190, 170, 130))
    return g.out()


def s10_ring():
    g = G(vgrad([(0, (10, 10, 30)), (1, (4, 4, 12))])); head(g)
    g.add(radial(g.im.size, 540 * SS, 900 * SS, 700 * SS, (60, 80, 255), .5))
    g.arc((190, 390, 890, 1090), 0, 360, (30, 34, 70), 40)
    g.bloom(lambda L: L.arc((190, 390, 890, 1090), -90, 150, (255, 190, 60), 40), 14, .9)
    g.arc((190, 390, 890, 1090), -90, 150, (255, 210, 110), 40)
    g.text((540, 740), "2", 360, (255, 255, 255)); g.text((540, 960), "OF 3", 80, (160, 170, 220))
    g.text((540, 1340), "ADD WEIGHT", 110, (255, 190, 60))
    g.text((540, 1470), "a little, every week", 56, (170, 180, 220))
    return g.out()


def s11_neon():
    g = G(vgrad([(0, (40, 18, 30)), (1, (16, 8, 16))])); head(g, (255, 210, 230))
    for y in range(300, 1800, 70):
        for x in range(-100 if (y // 70) % 2 else 0, W, 200):
            g.rrect((x + 6, y + 6, x + 194, y + 64), 4, fill=(70, 30, 40))
    for t, y, col, on in (("SHOW UP", 560, (90, 230, 255), .35), ("ADD WEIGHT", 940, (255, 70, 150), 1), ("SLEEP", 1320, (150, 150, 255), .35)):
        c = tuple(int(v * (on if on < 1 else 1)) for v in col)
        g.bloom(lambda L, t=t, y=y, c=c: L.text((540, y), t, 170, c), 26, 1.4 if on == 1 else .8)
        g.text((540, y), t, 170, lighten(c, .5) if on == 1 else darken(c, .3))
    return g.out()


def s12_notif():
    g = G(vgrad([(0, (70, 90, 170)), (1, (20, 24, 60))])); g.text((540, 150), "NAYA SAAL, 3 RULES", 86, (255, 255, 255)); g.text((540, 1860), "@halfscoop_3", 34, (190, 200, 240))
    items = [("Rule 1", "Show up. Just get to the gym.", 0), ("Rule 2", "Add a little weight each week.", 1), ("Rule 3", "Sleep enough. You recover asleep.", 2)]
    y = 380
    for t, body, k in items:
        a = 1 if k == 1 else .55
        g.shadow(lambda L, y=y: L.rrect((70, y, 1010, y + 300), 50, fill=(255, 255, 255)), 20, .5, (0, 14))
        g.rrect((70, y, 1010, y + 300), 50, fill=(255, 255, 255) if k == 1 else (214, 220, 240))
        g.rrect((110, y + 45, 240, y + 175), 30, fill=(255, 190, 60) if k == 1 else (150, 160, 200))
        g.text((175, y + 110), str(k + 1), 90, (30, 20, 50))
        g.text((280, y + 90), "HALFSCOOP  now" if k == 1 else "HALFSCOOP", 34, (120, 120, 150), anchor="lm")
        g.text((280, y + 160), t, 64, (20, 20, 40), anchor="lm")
        g.text((280, y + 235), body, 42, (60, 60, 90), anchor="lm")
        y += 380
    return g.out()


SC = [("01", "Karaoke words", s01_karaoke), ("02", "Big icon per line", s02_icon), ("03", "Waveform and line", s03_wave), ("04", "Chat messages", s04_chat),
      ("05", "Road with milestones", s05_road), ("06", "Flash cards", s06_cards), ("07", "Bars rising", s07_bars), ("08", "Notebook", s08_notebook),
      ("09", "Comic panels", s09_comic), ("10", "Progress ring", s10_ring), ("11", "Neon sign", s11_neon), ("12", "Phone notifications", s12_notif)]

if __name__ == "__main__":
    out = sys.argv[1]
    for n, name, fn in SC:
        fn().save("%s/%s_%s.png" % (out, n, name.replace(" ", "_")))
        print("ok", n, name)
