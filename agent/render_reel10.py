#!/usr/bin/env python3
"""lyric: the picture follows the voice word by word. looks: karaoke | food | wave.
Crazy hook in the first 1.5 s (flash, shake, RGB split), loud sound effects, follow card at the end.
spec: look, words [[ [text, t, emph], ...] per sentence], hook [big, small], title, end_title, end_sub,
      foods [[name, t], ...] (food look), sips [t...] (wave look), voice_file (for the loudness envelope)"""
import math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageChops
import render_reel as rr
import render_reel3  # noqa
from render_reel import W, H, ease, font, SR
from gfx import G, vgrad, radial, lighten, darken

BOX = (0, 430, W, 1830)
YEL = (255, 200, 40)
_ENV = {}


def env_at(spec, t):
    p = spec.get("voice_file")
    if not p:
        return 0.5
    if p not in _ENV:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
        n = 8000 // 30
        k = len(x) // n
        e = np.sqrt((x[:k * n].reshape(k, n) ** 2).mean(1))
        _ENV[p] = np.clip(e / (np.percentile(e, 95) + 1e-6), 0, 1.2)
    e = _ENV[p]
    i = int(t * 30)
    return float(e[i]) if 0 <= i < len(e) else 0.0


# ------------------------------------------------------------------ extra sound effects
def _mk_sfx():
    _orig = rr.sfx

    def sfx(kind, rng):
        t = rr._t
        if kind == "boom":
            tt = t(0.9)
            f = 38 + 160 * np.exp(-tt * 14)
            y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 4.2)
            y += 0.6 * rr._noise(rng, len(tt)) * np.exp(-tt * 18)
            return np.tanh(y * 2.2) * 0.95
        if kind == "riser":
            tt = t(1.1)
            n = rr._noise(rng, len(tt))
            n = n - np.convolve(n, np.ones(12) / 12, "same") * (1 - tt / 1.1)
            f = 200 + 2600 * (tt / 1.1) ** 2
            s = np.sin(2 * np.pi * np.cumsum(f) / SR)
            return (0.5 * s + 0.5 * n) * (tt / 1.1) ** 1.5 * 0.8
        if kind == "glitch":
            tt = t(0.35)
            y = np.zeros(len(tt))
            r = np.random.RandomState(int(rng.randint(0, 9999)))
            i = 0
            while i < len(tt):
                L = int(SR * r.uniform(0.01, 0.05))
                f = r.choice([300, 700, 1500, 3100])
                seg = np.sign(np.sin(2 * np.pi * f * np.arange(L) / SR)) * r.uniform(0.2, 0.6)
                y[i:i + L] = seg[:len(y[i:i + L])]
                i += L + int(SR * r.uniform(0.0, 0.02))
            return y * np.exp(-tt * 5) * 0.8
        if kind == "zap":
            ph, tt = rr._sweep(3200, 200, 0.22)
            return np.sign(ph) * 0.5 * np.exp(-tt * 12) + 0.3 * ph
        if kind == "scratch":
            tt = t(0.3)
            f = 400 + 700 * np.sin(2 * np.pi * 9 * tt)
            saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
            return saw * np.exp(-tt * 9) * 0.6 + 0.25 * rr._noise(rng, len(tt)) * np.exp(-tt * 14)
        if kind == "airhorn":
            tt = t(0.9)
            vib = 1 + 0.01 * np.sin(2 * np.pi * 7 * tt)
            y = 0
            for f in (392, 466, 587):
                y = y + (2 * ((np.cumsum(f * vib) / SR) % 1) - 1)
            env = np.minimum(1, tt / 0.03) * np.exp(-np.maximum(tt - 0.45, 0) * 7)
            return np.tanh(y * 0.5) * env * 0.7
        if kind == "ding":
            tt = t(0.7)
            return (np.sin(2 * np.pi * 1568 * tt) + 0.5 * np.sin(2 * np.pi * 2349 * tt)) * np.exp(-tt * 7) * 0.4
        if kind == "laser":
            ph, tt = rr._sweep(2400, 500, 0.18)
            return ph * np.exp(-tt * 10) * 0.6
        return _orig(kind, rng)
    rr.sfx = sfx
    rr.SFX_GAIN.update({"boom": 1.0, "riser": 0.7, "glitch": 0.7, "zap": 0.6, "scratch": 0.7, "airhorn": 0.8, "ding": 0.6, "laser": 0.6})


_mk_sfx()


# ------------------------------------------------------------------ helpers
def sentence_at(words, t):
    cur = 0
    for i, s in enumerate(words):
        if t >= s[0][1] - 0.05:
            cur = i
    return cur


def wrap(g, ws, size, maxw=920):
    lines, cur, w = [], [], 0
    for x in ws:
        tw = g.text_w(x[0], size) + 26
        if cur and w + tw > maxw:
            lines.append(cur)
            cur, w = [], 0
        cur.append(x)
        w += tw
    if cur:
        lines.append(cur)
    return lines


def draw_words(g, ws, t, cy, size, accent, gap=1.0):
    lines = wrap(g, ws, size)
    lh = size * 1.18
    y = cy - (len(lines) - 1) * lh / 2
    for ln in lines:
        tw = [g.text_w(w[0], size) for w in ln]
        total = sum(tw) + 26 * (len(ln) - 1)
        x = 540 - total / 2
        for w, wd in zip(ln, tw):
            spoken = t >= w[1]
            nxt = min([q[1] for q in ws if q[1] > w[1]] or [w[1] + 0.7])
            now = spoken and t < nxt
            cx = x + wd / 2
            if now:
                k = 1 + 0.12 * math.exp(-(t - w[1]) * 10)
                g.rrect((cx - wd * k / 2 - 18, y - size * 0.62, cx + wd * k / 2 + 18, y + size * 0.62), 26, fill=accent)
                g.text((cx, y + 4), w[0], size * k, (20, 14, 30))
            else:
                col = (255, 255, 255) if spoken else (84, 90, 124)
                if spoken and w[2]:
                    col = accent
                g.text((cx, y + 4), w[0], size, col)
            x += wd + 26
        y += lh


def sparkle_bg(g, t, e, col, seed=1):
    rnd = random.Random(seed)
    for _ in range(26):
        x, y0, sp = rnd.randint(0, W), rnd.randint(430, 1830), rnd.uniform(40, 160)
        y = 430 + (y0 - 430 - t * sp) % 1400
        g.circ((x, y), 2 + rnd.random() * 3, fill=tuple(int(c * 0.6) for c in col))


# ------------------------------------------------------------------ looks
def look_karaoke(g, t, spec, es, e):
    words = spec["words"]
    accent = tuple(spec.get("accent_rgb", YEL))
    i = sentence_at(words, t)
    sz = 150 if len(words[i]) <= 4 else (128 if len(words[i]) <= 7 else 106)
    draw_words(g, words[i], t, 1080, sz, accent)
    prog = min(1, t / max(es, 1))
    g.rrect((120, 1700, 960, 1726), 13, fill=(40, 44, 80))
    g.rrect((120, 1700, 120 + 840 * prog, 1726), 13, fill=accent)


def dumbbell(g, cx, cy, s, col=(230, 235, 245), plate=(255, 120, 60), n=2):
    g.line((cx - 260 * s, cy), (cx + 260 * s, cy), 22 * s, col)
    for side in (-1, 1):
        for i in range(n):
            x = cx + side * (170 + i * 46) * s
            h = (150 - i * 30) * s
            g.rrect((x - 20 * s, cy - h / 2, x + 20 * s, cy + h / 2), 10 * s, fill=plate, outline=lighten(plate, .4), width=3)


def pop(t, t0, span=0.35):
    u = (t - t0) / span
    if u < 0:
        return 0
    if u >= 1:
        return 1
    return 1 + 0.35 * math.sin(u * math.pi) * (1 - u) * 2 - (1 - u) ** 3 * 1.0 + (1 - u) ** 3


FOOD_COL = {"DAAL": (255, 190, 60), "PANEER": (250, 240, 215), "ANDE": (255, 250, 235), "DAHI": (235, 240, 255), "CHICKEN": (230, 150, 90)}


def food_icon(g, name, cx, cy, s):
    c = FOOD_COL.get(name, (255, 255, 255))
    if name == "ANDE":
        g.circ((cx, cy + 4 * s), 70 * s, fill=(255, 255, 245))
        g.circ((cx, cy + 4 * s), 32 * s, fill=(255, 190, 40))
    elif name == "PANEER":
        for i in range(3):
            g.rrect((cx - 62 * s + i * 26 * s, cy - 40 * s + (i % 2) * 22 * s, cx - 2 * s + i * 26 * s, cy + 20 * s + (i % 2) * 22 * s), 8 * s, fill=c, outline=(200, 190, 160), width=3)
    elif name in ("DAAL", "DAHI"):
        g.poly([(cx - 80 * s, cy - 10 * s), (cx + 80 * s, cy - 10 * s), (cx + 55 * s, cy + 60 * s), (cx - 55 * s, cy + 60 * s)], fill=(60, 66, 100))
        g.rrect((cx - 70 * s, cy - 40 * s, cx + 70 * s, cy - 6 * s), 16 * s, fill=c)
    else:
        g.line((cx - 40 * s, cy + 40 * s), (cx + 10 * s, cy - 10 * s), 24 * s, (240, 236, 225))
        g.circ((cx + 30 * s, cy - 30 * s), 58 * s, fill=c)
        g.circ((cx + 16 * s, cy - 44 * s), 20 * s, fill=lighten(c, .4))


def look_food(g, t, spec, es, e):
    words = spec["words"]
    accent = tuple(spec.get("accent_rgb", YEL))
    i = sentence_at(words, t)
    foods = spec["foods"]
    f0 = foods[0][1]
    # top picture
    if t < words[1][0][1] - 0.05:  # sentence 1: dumbbell with protein label
        s = 1.0 + 0.05 * e
        dumbbell(g, 540, 760, 1.25 * s, plate=(255, 120, 60), n=3)
        g.text((540, 1010), "PROTEIN", 150, accent)
    elif t < f0 - 0.2:  # sentence 2: plate
        g.circ((540, 820), 300, fill=(240, 240, 250)); g.circ((540, 820), 240, fill=(210, 214, 235))
        k = pop(t, words[1][3][1])
        g.rrect((540 - 200 * k, 780 - 60 * k, 540 + 200 * k, 780 + 60 * k), 40, fill=accent)
        if k > 0.1:
            g.text((540, 784), "PROTEIN", 80 * k, (20, 14, 30))
        g.text((540, 1200), "EVERY MEAL", 110, (255, 255, 255))
    elif t < words[3][0][1] - 0.1:  # foods
        for n, (nm, ft) in enumerate(foods):
            k = pop(t, ft)
            if k <= 0:
                continue
            col, row = n % 3, n // 3
            cx, cy = 230 + col * 310, 620 + row * 330
            g.rrect((cx - 135 * k, cy - 130 * k, cx + 135 * k, cy + 130 * k), 34, fill=(34, 38, 74), outline=accent if t - ft < 0.5 else (70, 76, 120), width=5)
            food_icon(g, nm, cx, cy - 20, k)
            g.text((cx, cy + 90 * k), nm, 54 * k, (255, 255, 255))
    elif t < words[4][0][1] - 0.1:  # supplement vs food
        ka, kb = pop(t, words[3][0][1]), pop(t, spec["food_first_t"])
        g.rrect((90, 620, 480, 1080), 40, fill=(40, 44, 80))
        g.rrect((190, 720 - 20, 380, 960), 24, fill=(120, 126, 160)); g.rrect((180, 690, 390, 740), 14, fill=(90, 96, 130))
        g.text((285, 1010), "LATER", 70, (150, 156, 190))
        glow = 1 + 0.04 * e
        g.rrect((540, 600, 990 * 1, 1100), 40, fill=accent if kb > 0.1 else (60, 64, 100))
        g.circ((765, 840), 150 * max(kb, 0.2), fill=(255, 255, 255))
        g.circ((765, 840), 110 * max(kb, 0.2), fill=(255, 230, 160))
        g.text((765, 1040), "KHANA FIRST", 62, (20, 14, 30))
    else:  # question
        g.text((540, 700), "?", 520 + 40 * e, accent)
        for n, (nm, ft) in enumerate(foods):
            food_icon(g, nm, 130 + n * 205, 1110, 0.7)
    # caption strip
    ws = words[i]
    g.rrect((50, 1440, 1030, 1720), 40, fill=(16, 18, 40, 230) if g.im.mode == "RGBA" else (16, 18, 40))
    draw_words(g, ws, t, 1580, 66 if len(ws) > 6 else 80, accent)


def look_wave(g, t, spec, es, e):
    words = spec["words"]
    accent = tuple(spec.get("accent_rgb", (90, 210, 255)))
    i = sentence_at(words, t)
    # glass with rising water
    u = min(1.0, t / max(es, 1))
    level = 0.22 + 0.62 * u
    gx0, gx1, gy0, gy1 = 400, 680, 500, 900
    g.poly([(gx0, gy0), (gx1, gy0), (gx1 - 40, gy1), (gx0 + 40, gy1)], fill=(24, 30, 60))
    wy = gy1 - (gy1 - gy0) * level
    inset = 40 * (wy - gy0) / (gy1 - gy0)
    g.poly([(gx0 + inset, wy + 5 * math.sin(t * 6)), (gx1 - inset, wy + 5 * math.sin(t * 6 + 1)), (gx1 - 40, gy1), (gx0 + 40, gy1)], fill=(70, 170, 255))
    g.line((gx0, gy0), (gx0 + 40, gy1), 8, (190, 215, 255)); g.line((gx1, gy0), (gx1 - 40, gy1), 8, (190, 215, 255))
    for st in spec.get("sips", []):
        if 0 < t - st < 0.8:
            d_ = t - st
            g.circ((540 + 30 * math.sin(st * 9), 380 + d_ * 520), 14 - d_ * 8, fill=(120, 200, 255))
    # waveform from real loudness
    bars = []
    for n in range(41):
        x = 60 + n * 24.5
        a = env_at(spec, t - abs(n - 20) * 0.045)
        h = 30 + 240 * min(1.1, a)
        bars.append((x, h, accent if abs(n - 20) > 5 else (255, 70, 170)))

    def _bars(L):
        for x, h, col in bars:
            L.rrect((x - 8, 1160 - h, x + 8, 1160 + h), 8, fill=col)
    g.bloom(_bars, 12, .8)
    for x, h, col in bars:
        g.rrect((x - 8, 1160 - h, x + 8, 1160 + h), 8, fill=lighten(col, .3))
    ws = words[i]
    g.rrect((50, 1470, 1030, 1740), 40, fill=(16, 18, 40))
    draw_words(g, ws, t, 1605, 66 if len(ws) > 6 else 80, (255, 70, 170))


LOOKS = {"karaoke": look_karaoke, "food": look_food, "wave": look_wave}
BGS = {"karaoke": [(0, (18, 10, 44)), (1, (6, 6, 18))], "food": [(0, (28, 16, 50)), (1, (8, 6, 20))], "wave": [(0, (6, 10, 34)), (1, (20, 8, 50))]}


def lyric_base(spec, st):
    return vgrad(BGS[spec.get("look", "karaoke")], (W, H))


# ------------------------------------------------------------------ hook
def hook_overlay(img, t, spec):
    if t > 1.85:
        return img
    big, small = spec["hook"]
    fade = 1.0 if t < 1.5 else 1 - (t - 1.5) / 0.35
    img = img.convert("RGB")
    dim = Image.new("RGB", img.size, (8, 4, 16))
    img = Image.blend(img, dim, 0.72 * fade)
    d = ImageDraw.Draw(img)
    shift = int(t * 900) % 120
    for band in ((300, 370), (1540, 1610)):
        for x in range(-240 + shift, W + 240, 120):
            d.polygon([(x, band[1]), (x + 60, band[1]), (x + 120, band[0]), (x + 60, band[0])], fill=YEL)
    rnd = random.Random(int(t * 30))
    amp = 16 * math.exp(-t * 2.2) * fade
    ox, oy = rnd.uniform(-amp, amp), rnd.uniform(-amp, amp)
    sc = 1 + 0.55 * math.exp(-t * 10) * math.cos(t * 34)
    size = int(300 * sc)
    while size > 60 and d.textlength(big, font=font(size)) > 960:
        size -= 6
    f = font(size)
    cx, cy = 540 + ox, 900 + oy
    for dx, col in ((-10, (255, 40, 80)), (10, (40, 220, 255))):
        d.text((cx + dx, cy), big, font=f, fill=col, anchor="mm")
    d.text((cx, cy), big, font=f, fill=(255, 255, 255), anchor="mm")
    ssz = 84
    while ssz > 40 and d.textlength(small, font=font(ssz)) > 940:
        ssz -= 4
    d.rounded_rectangle((540 - 480, 1130, 540 + 480, 1260), 30, fill=YEL)
    d.text((540, 1196), small, font=font(ssz), fill=(20, 12, 30), anchor="mm")
    # glitch slices
    if t < 0.9:
        for _ in range(5):
            y = rnd.randint(200, 1700); h = rnd.randint(14, 60); dx = rnd.randint(-70, 70)
            strip = img.crop((0, y, W, y + h)); img.paste(strip, (dx, y))
    if t < 0.14:
        img = Image.blend(img, Image.new("RGB", img.size, (255, 255, 255)), 1 - t / 0.14)
    return img


def lyric_draw(img, d, t, spec, D, es, st):
    x0, y0, x1, y1 = BOX
    ss = 2
    size = (x1 - x0, y1 - y0)
    e = env_at(spec, t)
    look = spec.get("look", "karaoke")
    sky = vgrad(BGS[look], (size[0] * ss, size[1] * ss))
    g = G(sky, ss=ss, origin=(x0, y0))
    pulse = radial(g.im.size, 540 * ss, 800 * ss, (520 + 240 * e) * ss, tuple(spec.get("glow_rgb", (120, 70, 255))), 0.35 + 0.5 * e)
    g.add(pulse)
    sparkle_bg(g, t, e, tuple(spec.get("accent_rgb", YEL)), spec.get("seed", 1))
    if t < es + 0.2:
        LOOKS[look](g, t, spec, es, e)
    region = g.out()
    a = 1 - 0.6 * ease((t - es) / 0.4)
    if a < 1:
        region = Image.blend(Image.new("RGB", size, rr.BG), region, a)
    fade = Image.new("L", size, 255)
    fd = ImageDraw.Draw(fade)
    for yy in range(0, 120):
        fd.line((0, yy, W, yy), fill=int(255 * yy / 120))
    img.paste(region, (0, y0), fade)
    out = hook_overlay(img, t, spec)
    if out is not img:
        img.paste(out)


def lyric_events(spec, D, es, st):
    calm = spec.get("calm")
    ev = [("boom", 0.0), ("glitch", 0.0), ("zap", 0.1), ("whoosh", 1.35)] if calm else [("boom", 0.0), ("glitch", 0.0), ("zap", 0.1), ("scratch", 0.55), ("glitch", 1.05), ("whoosh", 1.35)]
    for si, s in enumerate(spec["words"]):
        if calm:
            if si:
                ev.append(("whoosh", s[0][1] - 0.08))
            for w in s:
                if w[2]:
                    ev.append(("pop", w[1]))
            continue
        if si:
            ev.append(("whoosh", s[0][1] - 0.08))
            ev.append(("scratch" if si % 3 == 0 else "laser", s[0][1] - 0.02))
        for w in s:
            if w[2]:
                ev.append((("zap", "ding", "pop")[int(w[1] * 10) % 3], w[1]))
    for nm, ft in spec.get("foods", []):
        ev.append(("ding", ft))
        ev.append(("pop", ft + 0.02))
    for sp in spec.get("sips", []):
        ev.append(("pop", sp))
        ev.append(("laser", sp + 0.3))
    ev += [("riser", es - 1.0), ("boom", es), ("airhorn", es + 0.05), ("ding", es + 0.5), ("ding", es + 0.9), ("ding", es + 1.3)]
    return [(k, max(0.0, a)) for k, a in ev if a < D - 0.1]


rr.TEMPLATES.update({"lyric": dict(base=lyric_base, draw=lyric_draw, events=lyric_events, duration=16)})
