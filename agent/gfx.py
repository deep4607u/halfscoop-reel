"""High quality drawing kit for the gym reels.
Everything is drawn at 2x and scaled down (smooth edges), with real glow (blur), soft shadows, gradients and tube shading.
Coordinates are always in 1080x1920 reel pixels.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

W, H, SS = 1080, 1920, 2


def hexcol(c):
    return tuple(int(x) for x in c)


def mixc(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def lighten(c, t):
    return mixc(c, (255, 255, 255), t)


def darken(c, t):
    return mixc(c, (0, 0, 0), t)


def vgrad(stops, size=None):
    """vertical gradient image; stops = [(pos 0..1, (r,g,b)), ...]"""
    w, h = size or (W * SS, H * SS)
    ys = np.linspace(0, 1, h)
    out = np.zeros((h, w, 3), dtype=np.float32)
    pos = [s[0] for s in stops]
    for ch in range(3):
        out[:, :, ch] = np.interp(ys, pos, [s[1][ch] for s in stops])[:, None]
    return Image.fromarray(out.astype(np.uint8), "RGB")


def radial(size, cx, cy, r, col, gain=1.0):
    """black image with a soft round light (to be added on top)"""
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
    k = np.clip(1 - dist, 0, 1) ** 2 * gain
    out = np.stack([k * col[0], k * col[1], k * col[2]], axis=2)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB")


class G:
    def __init__(self, im=None, bg=(8, 10, 18), ss=SS, origin=(0, 0), size=None, mode="RGB"):
        self.ss = ss
        self.ox, self.oy = origin
        if im is None:
            sz = size or (W, H)
            im = Image.new(mode, (int(sz[0] * ss), int(sz[1] * ss)), bg if mode == "RGB" else (0, 0, 0, 0))
        self.im = im
        self.d = ImageDraw.Draw(self.im)

    def _p(self, p):
        return ((p[0] - self.ox) * self.ss, (p[1] - self.oy) * self.ss)

    def blank(self):
        return G(Image.new("RGB", self.im.size, (0, 0, 0)), ss=self.ss, origin=(self.ox, self.oy))

    def line(self, p, q, w, col, cap=True):
        a, b = self._p(p), self._p(q)
        self.d.line((a[0], a[1], b[0], b[1]), fill=col, width=max(1, int(w * self.ss)))
        if cap:
            r = w * self.ss / 2
            for e in (a, b):
                self.d.ellipse((e[0] - r, e[1] - r, e[0] + r, e[1] + r), fill=col)

    def poly(self, pts, fill=None, outline=None, width=1):
        self.d.polygon([self._p(p) for p in pts], fill=fill, outline=outline)

    def circ(self, c, r, fill=None, outline=None, width=0):
        x, y = self._p(c)
        r *= self.ss
        self.d.ellipse((x - r, y - r, x + r, y + r), fill=fill, outline=outline, width=int(width * self.ss))

    def rrect(self, box, rad, fill=None, outline=None, width=0):
        b = [(box[0] - self.ox) * self.ss, (box[1] - self.oy) * self.ss, (box[2] - self.ox) * self.ss, (box[3] - self.oy) * self.ss]
        self.d.rounded_rectangle(b, radius=rad * self.ss, fill=fill, outline=outline, width=int(width * self.ss))

    def arc(self, box, a0, a1, col, w):
        b = [(box[0] - self.ox) * self.ss, (box[1] - self.oy) * self.ss, (box[2] - self.ox) * self.ss, (box[3] - self.oy) * self.ss]
        self.d.arc(b, a0, a1, fill=col, width=int(w * self.ss))

    def text(self, xy, s, size, col, anchor="mm", font_fn=None):
        import render_reel as rr
        f = (font_fn or rr.font)(int(size * self.ss))
        self.d.text(self._p(xy), s, font=f, fill=col, anchor=anchor)

    def text_w(self, s, size):
        import render_reel as rr
        return self.d.textlength(s, font=rr.font(int(size * self.ss))) / self.ss

    # --- tube shading: looks like a lit round limb
    def tube(self, p, q, w, col, rim=None):
        self.line(p, q, w + 6, darken(col, 0.65))
        self.line(p, q, w, col)
        dx, dy = q[0] - p[0], q[1] - p[1]
        n = math.hypot(dx, dy) or 1
        nx, ny = -dy / n, dx / n
        if nx > 0:
            nx, ny = -nx, -ny  # light from the left
        o = w * 0.22
        self.line((p[0] + nx * o, p[1] + ny * o), (q[0] + nx * o, q[1] + ny * o), w * 0.38, lighten(col, 0.38))
        if rim:
            self.line((p[0] - nx * w * 0.42, p[1] - ny * w * 0.42), (q[0] - nx * w * 0.42, q[1] - ny * w * 0.42), w * 0.10, rim)

    # --- light effects
    def bloom(self, draw_fn, radius, gain=1.0):
        layer = self.blank()
        draw_fn(layer)
        b = layer.im.filter(ImageFilter.GaussianBlur(radius * self.ss))
        if gain != 1.0:
            b = b.point(lambda v: min(255, int(v * gain)))
        self.im = ImageChops.add(self.im, b)
        self.d = ImageDraw.Draw(self.im)

    def add(self, img):
        self.im = ImageChops.add(self.im, img)
        self.d = ImageDraw.Draw(self.im)

    def shadow(self, draw_fn, radius, opacity=0.5, offset=(0, 0)):
        """soft dark shadow of whatever draw_fn draws (white on black mask)"""
        m = self.blank()
        draw_fn(m)
        mask = m.im.convert("L").filter(ImageFilter.GaussianBlur(radius * self.ss)).point(lambda v: int(v * opacity))
        dark = Image.new("RGB", self.im.size, (0, 0, 0))
        self.im.paste(dark, (int(offset[0] * self.ss), int(offset[1] * self.ss)), mask)
        self.d = ImageDraw.Draw(self.im)

    def out(self):
        w, h = self.im.size
        return self.im.resize((int(w / self.ss), int(h / self.ss)), Image.LANCZOS)
