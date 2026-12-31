"""Short 005 - What If Earth Had Rings Like Saturn?
Look: 16-BIT PIXEL ART. The whole film is drawn on a 180 x 320 pixel screen (6x bigger on the phone): dithered skies,
chunky lettering, sprites with a dark outline. Indigo, magenta, peach, mint and gold. Hero ("you"): red cap, green jacket,
blue backpack, with a corgi. The rings are not painted by eye: every sky pixel is a ray from the real latitude (Quito 0,
New York 40.7, Alaska 64.5 degrees) to the ring plane over the equator, with the Earth's real shadow on them."""
import functools
import math
import random

import cairocffi as cairo
import numpy as np
from PIL import Image, ImageDraw

from ..draw import W, lerp, note_text, seg, subscribe_button
from ..scenes import cue, scene

PI, TAU = math.pi, 2 * math.pi
PW, PH, Z = 180, 320, 6
INK = (24, 16, 44)
NAVY = (30, 28, 82)
INDIGO = (62, 44, 128)
PLUM = (122, 52, 140)
PINK = (226, 92, 138)
PEACH = (255, 168, 120)
GOLD = (255, 210, 84)
CREAM = (255, 244, 214)
MINT = (120, 226, 176)
TEALD = (30, 110, 116)
SKY = (92, 180, 240)
PALE = (190, 232, 250)
RED = (226, 54, 62)
GREEN = (70, 170, 92)
DGREEN = (32, 96, 78)
SNOW = (236, 246, 255)
WHITE = (255, 255, 255)
NIGHT = (NAVY, INDIGO, PLUM)
DUSK = (NAVY, INDIGO, PLUM, PINK, PEACH)
DAY = ((60, 140, 226), SKY, (140, 210, 246), PALE)
WINTER = ((120, 160, 206), (160, 194, 226), (204, 222, 240))

_F = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!?.,'-+=:", (
    "7E1111117E 7F49494936 3E41414122 7F4141221C 7F49494941 7F09090901 3E4149497A 7F0808087F 00417F4100 2040413F01 "
    "7F08142241 7F40404040 7F020C027F 7F0408107F 3E4141413E 7F09090906 3E4151215E 7F09192946 4649494931 01017F0101 "
    "3F4040403F 1F2040201F 3F4038403F 6314081463 0708700807 6151494543 3E5149453E 00427F4000 4261514946 2141454B31 "
    "1814127F10 2745454539 3C4A494930 0171090503 3649494936 064949291E 00005F0000 0201510906 0000606000 0050300000 "
    "0000050300 0808080808 08083E0808 1414141414 0036360000").split()))
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
BAY = np.tile(BAYER, (PH // 4, PW // 4))


def mix(a, b, k):
    return tuple(int(round(lerp(x, y, max(0, min(1, k))))) for x, y in zip(a, b))


# ------------------------------------------------------------------------------------------------ the pixel screen
class Screen:
    def __init__(self, col=INK, mode="RGB"):
        self.im = Image.new(mode, (PW, PH), col)
        self.d = ImageDraw.Draw(self.im)
        self.notes = []

    def rect(self, x, y, w, h, c):
        x, y, w, h = int(round(x)), int(round(y)), int(round(w)), int(round(h))
        if w > 0 and h > 0:
            self.d.rectangle((x, y, x + w - 1, y + h - 1), fill=c)

    def disc(self, x, y, r, c, ry=None):
        ry = r if ry is None else ry
        if r >= .5 and ry >= .5:
            self.d.ellipse((round(x - r), round(y - ry), round(x + r), round(y + ry)), fill=c)

    def line(self, pts, c, w=1):
        pts = [(int(round(a)), int(round(b))) for a, b in pts]
        self.d.line(pts, fill=c, width=w)
        if w > 2:
            for a, b in pts:
                self.d.ellipse((a - w // 2, b - w // 2, a - w // 2 + w - 1, b - w // 2 + w - 1), fill=c)

    def poly(self, pts, c):
        self.d.polygon([(int(round(a)), int(round(b))) for a, b in pts], fill=c)

    def arr(self):
        return np.asarray(self.im).copy()

    def put(self, a):
        self.im.paste(Image.fromarray(a.astype(np.uint8)))

    def sky(self, cols, y0=0, y1=PH):
        """Dithered gradient, only the colours of the palette (no smooth blends)."""
        a = self.arr()
        yy = np.arange(PH)[:, None] * np.ones((1, PW))
        v = np.clip((yy - y0) / (y1 - y0), 0, .9999) * (len(cols) - 1) * 2          # one in-between colour per step
        pal = []
        for p, q in zip(cols, cols[1:]):
            pal += [p, mix(p, q, .5)]
        pal = np.array(pal + [cols[-1]])
        i = np.floor(v).astype(int)
        i = np.minimum(i + ((v - i) > BAY * .98 + .01), len(pal) - 1)
        m = (yy >= y0) & (yy < y1)
        a[m] = pal[i][m]
        self.put(a)

    def tint(self, c, k, y0=0, y1=PH):
        if k > 0:
            a = self.arr().astype(float)
            a[y0:y1] = a[y0:y1] * (1 - k) + np.array(c) * k
            self.put(a)

    def dither(self, c, k, y0=0, y1=PH, x0=0, x1=PW):
        """Cover a part k (0..1) of the pixels with a colour in the dither pattern."""
        a = self.arr()
        m = BAY < k
        m[:y0], m[y1:], m[:, :x0], m[:, x1:] = False, False, False, False
        a[m] = c
        self.put(a)

    def stamp(self, lay, x=0, y=0, out=INK, flip=False):
        """Paste an RGBA layer with a one-pixel dark outline round it."""
        im = lay.im.transpose(Image.FLIP_LEFT_RIGHT) if flip else lay.im
        a = np.asarray(im)[..., 3] > 0
        if out is not None:
            o = np.zeros_like(a)
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                o |= np.roll(a, (dy, dx), (0, 1))
            m = Image.fromarray(((o & ~a) * 255).astype(np.uint8))
            self.im.paste(Image.new("RGB", (PW, PH), out), (int(round(x)), int(round(y))), m)
        self.im.paste(im.convert("RGB"), (int(round(x)), int(round(y))), Image.fromarray((a * 255).astype(np.uint8)))

    def text(self, s, y, c=CREAM, z=2, k=1.0, cx=90, shade=None, bob=0.0):
        """Chunky letters typed in one after the other; y = top."""
        if k <= 0.02:
            return
        while len(s) * 6 * z - z > 172 and z > 1:
            z -= 1
        w = len(s) * 6 * z - z
        x0 = int(round(cx - w / 2))
        n = max(1, int(round(len(s) * min(1, k * 1.25))))
        for dx, dy, col in [(a * z, b * z, INK) for a in (-1, 0, 1) for b in (-1, 0, 1, 2)] + [(0, z, shade or mix(c, INK, .5)), (0, 0, c)]:
            for i, ch in enumerate(s[:n]):
                if ch in _F:
                    yy = y + (round(bob * math.sin(i * .9 + bob * 9)) if bob else 0) + (-2 if i == n - 1 and n < len(s) else 0)
                    for q in range(5):
                        b = int(_F[ch][q * 2:q * 2 + 2], 16)
                        for r in range(7):
                            if b >> r & 1:
                                xx, y2 = x0 + (i * 6 + q) * z + dx, yy + r * z + dy
                                self.d.rectangle((xx, y2, xx + z - 1, y2 + z - 1), fill=col)
        self.notes.append((s, x0, y, x0 + w, y + 7 * z, k))


def layer():
    return Screen((0, 0, 0, 0), "RGBA")


def show(ctx, sc, after=None):
    a = np.empty((PH, PW, 4), np.uint8)
    a[..., :3] = np.asarray(sc.im)[..., ::-1]
    a[..., 3] = 255
    s = cairo.ImageSurface.create_for_data(bytearray(a.tobytes()), cairo.FORMAT_ARGB32, PW, PH, PW * 4)
    ctx.save()
    ctx.scale(Z, Z)
    ctx.set_source_surface(s, 0, 0)
    ctx.get_source().set_filter(cairo.FILTER_NEAREST)
    ctx.paint()
    ctx.restore()
    for n, x0, y0, x1, y1, k in sc.notes:
        note_text(ctx, n, x0 * Z, y0 * Z, x1 * Z, y1 * Z, k)


def pixels(fn):
    @functools.wraps(fn)
    def g(ctx, u, t, line):
        sc = Screen()
        fn(sc, u, t, line)
        show(ctx, sc)
        kb = getattr(sc, "button", None)
        if kb is not None:
            ctx.save()
            ctx.translate(W / 2, 1500)
            ctx.scale(1.5, 1.5)
            subscribe_button(ctx, 0, 0, kb)
            ctx.restore()
    return g


def pop(u, c, d=0.09):
    return seg(u, c - 0.02, c + d)


# ------------------------------------------------------------------------------------------------ the rings (real geometry)
RIN, ROUT = 1.75, 2.75                                    # in Earth radii: ~3,000 to ~6,900 miles up (inside the Roche limit)
_rs = np.random.default_rng(12)
_BAND = np.clip(np.convolve(_rs.random(80), np.ones(3) / 3, "same") * 1.5 - .12, 0.18, 1.0)
for _g in (26, 27, 53, 66):                               # gaps, like Saturn's
    _BAND[_g] = 0.0
RPAL = np.array([(96, 72, 104), (150, 110, 122), (204, 154, 134), (240, 200, 156), (255, 236, 200)])


@functools.lru_cache(None)
def view(lat, facing, half, top, h):
    """Rays of a 180 x h picture (bottom row = horizon). Returns ring radius per pixel (0 = no ring) and the points."""
    f = math.radians(lat)
    O, up = np.array([math.cos(f), 0, math.sin(f)]), np.array([math.cos(f), 0, math.sin(f)])
    north, east = np.array([-math.sin(f), 0, math.cos(f)]), np.array([0, 1.0, 0])
    F, R = (-north, -east) if facing == "S" else (east, -north)
    az = np.radians(np.linspace(-half, half, PW))[None, :]
    al = np.radians(np.linspace(top, 0, h))[:, None]
    d = np.cos(al)[..., None] * (np.cos(az)[..., None] * F + np.sin(az)[..., None] * R) + np.sin(al)[..., None] * up
    dz = d[..., 2]
    if lat == 0:                                          # on the equator we see the ring edge-on: one thin line
        m = np.abs(np.arange(PW) - PW / 2 + .5)[None, :] * np.ones((h, 1)) < 1.6
        return np.where(m, 1.9, 0.0), d
    k = np.where(np.abs(dz) > 1e-6, -O[2] / np.where(np.abs(dz) > 1e-6, dz, 1), -1)
    P = O + k[..., None] * d
    r = np.hypot(P[..., 0], P[..., 1])
    return np.where((k > 0) & (r > RIN) & (r < ROUT), r, 0.0), P


def rings(sc, lat, y1, h, half=62, top=34, facing="S", hour=None, k=1.0, day=0.0, reveal=1.0, t=0.0, bright=1.0):
    """Paint the rings on the sky rows y1-h..y1. hour = hours from midnight (Earth's shadow); day 0..1 = paler in daylight."""
    r, P = view(lat, facing, half, top, h)
    a = sc.arr()
    b = a[y1 - h:y1]
    v = np.zeros_like(r)
    on = r > 0
    v[on] = _BAND[np.minimum(79, ((r[on] - RIN) / (ROUT - RIN) * 80).astype(int))]
    bay = BAY[:h]
    if lat == 0:
        v[on] = 1.0
    xx, yy = np.meshgrid(np.arange(PW), np.arange(h))
    tw = ((xx * 7 + yy * 13 + int(t * 6) * 5) % 97 == 0) * .35                       # rocks glitter
    lum = np.clip(v * bright + tw * on, 0, 1)
    if hour is not None and lat:
        g = math.radians(180 + hour * 15)
        S = np.array([math.cos(g), math.sin(g), 0.12])
        S /= np.linalg.norm(S)
        ps = P @ S
        perp = np.linalg.norm(P - ps[..., None] * S, axis=-1)
        dark = (ps < 0) & (perp < 1.0)
        lum = np.where(dark, lum * .12, lum)
    i = np.clip(np.floor(lum * 4.6 + (bay - .5) * .9), 0, 4).astype(int)
    col = RPAL[i].astype(float)
    see = on & (v > bay * .5 * (1 - v) + .02) & (np.arange(PW)[None, :] < reveal * PW + 6 * bay)
    kk = np.full(r.shape, k * (1 - .45 * day))
    if hour is not None and lat:
        kk[dark] *= .38
    kk = kk[see][:, None]
    b[see] = b[see] * (1 - kk) + (col * (1 - .4 * day) + np.array(WHITE) * .4 * day)[see] * kk
    a[y1 - h:y1] = b
    sc.put(a)


# ------------------------------------------------------------------------------------------------ globe
_LAND = {
    "na": [(-168, 66), (-140, 70), (-95, 72), (-80, 62), (-60, 52), (-68, 44), (-81, 30), (-90, 30), (-97, 22), (-83, 9), (-105, 20), (-122, 36), (-130, 54)],
    "gl": [(-55, 60), (-20, 72), (-30, 83), (-65, 80)],
    "sa": [(-80, 8), (-60, 10), (-35, -6), (-42, -23), (-58, -38), (-70, -55), (-76, -30), (-81, -5)],
    "af": [(-17, 15), (-8, 34), (10, 37), (33, 31), (51, 11), (40, -10), (33, -28), (19, -35), (10, -4), (8, 5)],
    "eu": [(-10, 37), (-3, 50), (8, 58), (12, 66), (30, 71), (100, 77), (175, 68), (140, 54), (121, 32), (108, 12), (100, 14), (90, 22), (78, 8), (70, 22), (56, 26), (45, 13), (34, 30), (24, 37)],
    "au": [(114, -22), (131, -12), (143, -12), (153, -28), (145, -39), (117, -35)], "an": [(-180, -72), (180, -72), (180, -90), (-180, -90)]}


@functools.lru_cache(None)
def landmap(old=False):
    im = Image.new("L", (360, 180), 0)
    d = ImageDraw.Draw(im)
    if old:                                               # 466 million years ago: other continents (schematic)
        for pts in ([(-40, 28), (30, 22), (70, -8), (60, -50), (0, -78), (-60, -50), (-70, -10)], [(-140, 24), (-104, 18), (-98, -14), (-134, -22), (-152, 2)],
                    [(110, 32), (150, 26), (148, 2), (116, 4)], [(-28, -20), (-4, -26), (-14, -48)]):
            d.polygon([(x + 180, 90 - y) for x, y in pts], fill=1)
    else:
        for pts in _LAND.values():
            d.polygon([(x + 180, 90 - y) for x, y in pts], fill=1)
    return np.asarray(im)


def globe(sc, cx, cy, r, spin, tilt=16, old=False, ring=0.0, t=0.0, light=(-.55, -.45), dot=None, rin=1.35, rout=2.25, flat=0.0):
    """Pixel planet; spin = longitude in front (degrees); ring 0..1 grows round it. dot = (lat, lon) marker."""
    tl = math.radians(tilt)

    def half(front):
        if ring <= 0:
            return
        yy, xx = np.mgrid[0:PH, 0:PW]
        ex, ey = xx - cx, (yy - cy) / max(.05, math.sin(tl))
        q = np.hypot(ex, ey) / r
        m = (q > rin) & (q < rin + (rout - rin)) & ((yy >= cy) == front)
        g = (np.arctan2(ey, ex) + PI) / TAU
        m &= g < ring
        v = _BAND[np.clip(((q - rin) / (rout - rin) * 79), 0, 79).astype(int)]
        v = np.where(((xx * 5 + yy * 11 + int(t * 8) * 7) % 41) == 0, 1.0, v)
        if not front:
            v = np.where(np.abs(ex - r * .55) < r * .55, v * .4, v)                    # the planet's shadow
        m &= v > BAY * .35
        a = sc.arr()
        a[m] = RPAL[np.clip(np.floor(v * 4.6 + (BAY - .5) * .9), 0, 4).astype(int)][m]
        sc.put(a)
    half(False)
    R = int(r)
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1] / r
    inside = xx ** 2 + yy ** 2 <= 1
    zz = np.sqrt(np.clip(1 - xx ** 2 - yy ** 2, 0, 1))
    Y, Zz = -yy * math.cos(tl) + zz * math.sin(tl), yy * math.sin(tl) + zz * math.cos(tl)
    la = np.degrees(np.arcsin(np.clip(Y, -1, 1)))
    lo = (np.degrees(np.arctan2(xx, Zz)) + spin + 180) % 360
    land = landmap(old)[np.clip((90 - la).astype(int), 0, 179), lo.astype(int) % 360] > 0
    sh = xx * light[0] + yy * light[1] + zz * .72
    by, bx = np.mgrid[0:2 * R + 1, 0:2 * R + 1]
    lv = np.clip(np.floor((sh + .25) * 3.2 + (BAYER[by % 4, bx % 4] - .5) * .9), 0, 3).astype(int)
    sea = np.array([(24, 30, 84), (34, 78, 160), (52, 128, 214), (110, 190, 246)])
    lan = np.array([(28, 60, 70), (52, 124, 84), (104, 184, 92), (180, 224, 122)]) if not old else np.array([(60, 40, 66), (132, 84, 72), (196, 138, 84), (236, 192, 118)])
    col = np.where(land[..., None], lan[lv], sea[lv])
    col = np.where((np.abs(la) > 74)[..., None] & (lv > 0)[..., None], np.array(SNOW), col)
    a = sc.arr()
    x0, y0 = int(round(cx)) - R, int(round(cy)) - R
    ys, xs = np.nonzero(inside)
    X, Yy = xs + x0, ys + y0
    ok = (X >= 0) & (X < PW) & (Yy >= 0) & (Yy < PH)
    a[Yy[ok], X[ok]] = col[ys[ok], xs[ok]]
    sc.put(a)
    half(True)
    if dot:
        x, y, vis = where(cx, cy, r, spin, tilt, *dot)
        if vis:
            b = 2 + int(t * 4) % 2
            sc.rect(x - b - 1, y - b - 1, 2 * b + 3, 2 * b + 3, INK)
            sc.rect(x - b, y - b, 2 * b + 1, 2 * b + 1, RED)
            sc.rect(x - 1, y - 1, 2, 2, WHITE)


def where(cx, cy, r, spin, tilt, lat, lon):
    la, lo, tl = math.radians(lat), math.radians(lon - spin), math.radians(tilt)
    X, Y, q = math.cos(la) * math.sin(lo), math.sin(la), math.cos(la) * math.cos(lo)
    return cx + r * X, cy - r * (Y * math.cos(tl) - q * math.sin(tl)), Y * math.sin(tl) + q * math.cos(tl) > 0


def card(sc, x, y, k, lat, lon, t):
    """Little map window: the planet with its rings and a blinking "you are here"."""
    if k <= 0:
        return
    w, h = 58, int(44 * min(1, k * 1.3))
    sc.rect(x - 2, y - 2, w + 4, h + 4, INK)
    sc.rect(x - 1, y - 1, w + 2, h + 2, CREAM)
    sub = Screen(NAVY)
    for i in range(12):
        sub.rect((i * 37) % 56 + 1, (i * 23) % 42 + 1, 1, 1, WHITE)
    globe(sub, 29, 22, 13, lon + 18 * math.sin(t * 1.3), 14, ring=1.0, t=t, dot=(lat, lon), rin=1.3, rout=2.1)
    sc.im.paste(sub.im.crop((0, 0, w, h)), (int(x), int(y)))


# ------------------------------------------------------------------------------------------------ sprites
def stars(sc, t, n=60, y1=200, seed=2, k=1.0):
    r = random.Random(seed)
    for i in range(n):
        x, y, b = r.randrange(PW), r.randrange(y1), r.random()
        if b < k and math.sin(t * 3 + i * 2.1) > -.75:
            sc.rect(x, y, 1, 1, WHITE if b < .5 else PEACH)
            if i % 13 == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    sc.rect(x + dx, y + dy, 1, 1, mix(INDIGO, WHITE, .5))


def person(sc, x, y, t, back=False, walk=0.0, arms=None, face="smile", cap=RED, shirt=GREEN, pants=(58, 70, 140), skin=(240, 186, 144), hair=(74, 40, 40),
           scarf=None, shiver=0.0, pack=True, flip=False, up=False):
    """About 50 pixels tall; (x, y) = feet. arms = ((lx, ly), (rx, ry)) hands from the shoulders."""
    L = layer()
    X, Y = 90, 200
    b = int(round(math.sin(t * 4) * .8))
    if walk:
        b = -int(abs(math.sin(t * walk)) * 2)
    for sd in (-1, 1):
        st = 7 * math.sin(t * walk + (0 if sd > 0 else PI)) if walk else sd * 2
        lf = 3 * max(0, math.cos(t * walk + (0 if sd > 0 else PI))) if walk else 0
        L.line([(X + sd * 3.5, Y - 17), (X + sd * 3 + st * .6, Y - 9 - lf), (X + sd * 2 + st, Y - 3 - lf)], pants if sd > 0 else mix(pants, INK, .25), 6)
        L.rect(X + sd * 2 + st - 3, Y - 3 - lf, 8, 3, CREAM)
    arms = arms or ((-5, 13 + b), (5, 13 - b))
    sh = Y - 32 + b

    def arm(i):
        sd = (-1, 1)[i]
        hx, hy = arms[i]
        x0, y0 = X + sd * 8, sh + 2
        ex, ey = x0 + hx * .5 + sd * 2, y0 + hy * .5 + 1
        L.line([(x0, y0), (ex, ey), (x0 + hx, y0 + hy)], mix(shirt, INK, .22 if sd < 0 else .1), 5)
        L.rect(x0 + hx - 2, y0 + hy - 2, 5, 5, skin)
    if not back:
        arm(0)
    L.rect(X - 8, sh - 1, 17, 19, shirt)
    L.rect(X + 5, sh - 1, 4, 19, mix(shirt, INK, .22))
    L.rect(X - 8, sh + 14, 17, 2, mix(shirt, INK, .3))
    if back and pack:
        L.rect(X - 7, sh + 1, 15, 15, (48, 104, 200))
        L.rect(X - 7, sh + 1, 15, 4, (92, 156, 236))
        L.rect(X - 4, sh + 9, 9, 5, (34, 70, 150))
        L.rect(X - 1, sh + 10, 3, 1, GOLD)
    elif not back:
        L.rect(X, sh, 1, 16, mix(shirt, CREAM, .5))
        if pack:
            for q in (-6, 5):
                L.rect(X + q, sh - 1, 2, 12, (48, 104, 200))
    if back:
        arm(0)
    arm(1)
    hy = sh - 15 + (1 if up else 0)
    L.rect(X - 7, hy + 1, 15, 13, skin)
    L.rect(X - 6, hy, 13, 15, skin)
    if back:
        L.rect(X - 7, hy + 1, 15, 9, hair)
        L.rect(X - 8, hy - 3, 17, 7, cap)
        L.rect(X - 6, hy - 5, 13, 3, cap)
        L.rect(X - 6, hy - 5, 13, 1, mix(cap, WHITE, .4))
        L.rect(X - 2, hy + 1, 5, 2, hair)
    else:
        L.rect(X + 5, hy + 1, 3, 12, mix(skin, INK, .15))
        L.rect(X - 7, hy + 1, 2, 7, hair)
        L.rect(X + 6, hy + 1, 2, 7, hair)
        L.rect(X - 7, hy - 3, 15, 6, cap)
        L.rect(X - 5, hy - 5, 11, 3, cap)
        L.rect(X - 5, hy - 5, 11, 1, mix(cap, WHITE, .4))
        L.rect(X - 10, hy + 2, 15, 2, mix(cap, INK, .3))
        if (t % 2.6) < .12:
            L.rect(X - 4, hy + 7, 3, 1, INK)
            L.rect(X + 2, hy + 7, 3, 1, INK)
        else:
            for q in (-4, 2):
                L.rect(X + q, hy + 5, 3, 4, WHITE)
                L.rect(X + q + (0 if up else 1), hy + (5 if up else 6), 2, 2, INK)
        if face == "wow":
            L.rect(X - 1, hy + 10, 4, 4, (120, 24, 50))
        elif face == "brr":
            L.rect(X - 3, hy + 11, 7, 2, WHITE)
            for q in range(-3, 4, 2):
                L.rect(X + q, hy + 11 + int(t * 14) % 2, 1, 1, INK)
        else:
            L.rect(X - 2, hy + 11, 5, 2, (120, 24, 50))
            L.rect(X - 3, hy + 10, 1, 1, (120, 24, 50))
            L.rect(X + 3, hy + 10, 1, 1, (120, 24, 50))
    if scarf:
        L.rect(X - 8, sh - 3, 17, 4, scarf)
        L.rect(X + 4 + round(math.sin(t * 9)), sh, 4, 12, mix(scarf, INK, .2))
    dx = round(1.4 * math.sin(t * 60)) * shiver
    sc.stamp(L, x - X + dx if not flip else x - (PW - 1 - X) + dx, y - Y, flip=flip)


def dog(sc, x, y, t, flip=False, up=False, run=False, coat=(226, 142, 66), sit=False):
    L = layer()
    X, Y = 90, 200
    for i, q in enumerate((-7, -4, 5, 8)):
        o = 2 * math.sin(t * 16 + i * 1.7) if run else 0
        L.rect(X + q + o, Y - 5, 3, 5, WHITE)
    L.rect(X - 10, Y - 13, 21, 9, coat)
    L.rect(X - 6, Y - 6, 14, 2, WHITE)
    w = round(2.4 * math.sin(t * 15))
    L.line([(X - 10, Y - 11), (X - 13 + w * .4, Y - 15), (X - 13 + w, Y - 18)], coat, 3)
    hy = Y - 21 - (2 if up else 0)
    L.rect(X + 6, hy, 12, 10, coat)
    L.rect(X + 13, hy + 4, 8, 5, WHITE)
    L.rect(X + 19, hy + 4, 2, 2, INK)
    L.rect(X + 13, hy + 2, 2, 2, INK)
    for q in (6, 13):
        L.rect(X + q, hy - 4, 3, 5, coat)
        L.rect(X + q + 1, hy - 3, 1, 3, PINK)
    L.rect(X + 7, hy + 9, 6, 2, RED)
    if math.sin(t * 7) > 0:
        L.rect(X + 15, hy + 9, 3, 3, PINK)
    sc.stamp(L, x - X if not flip else x - (PW - 1 - X), y - Y, flip=flip)


def ridge(sc, y, amp, col, seed, step=6, shift=0.0, snow=None):
    """Mountain range as a height line (stepped, pixel style)."""
    r = random.Random(seed)
    p = [r.random() * TAU for _ in range(4)]
    a = []
    for x in range(PW):
        q = x + shift
        v = .5 * abs(math.sin(q * .021 + p[0])) + .3 * abs(math.sin(q * .047 + p[1])) + .14 * abs(math.sin(q * .11 + p[2])) + .06 * math.sin(q * .31 + p[3])
        a.append(y - amp * v)
    for x, h in enumerate(a):
        sc.rect(x, h, 1, PH - h, col)
        if snow:
            sc.rect(x, h, 1, max(0, (y - h) * .42 - amp * .10 + 3 * math.sin(x * 1.3)), snow)
            if x > 1 and a[x] > a[x - 2]:
                sc.rect(x, h + 2, 1, max(0, (y - h) * .3 - amp * .1), mix(snow, col, .45))


def tower(sc, x, y, w, h, col, seed, t, lit=GOLD, k=1.0):
    sc.rect(x, y - h, w, h + 40, col)
    sc.rect(x + w - 2, y - h, 2, h + 40, mix(col, INK, .3))
    r = random.Random(seed)
    for yy in range(int(y - h) + 4, int(y) - 2, 5):
        for xx in range(int(x) + 2, int(x + w) - 3, 4):
            v = r.random()
            if v < .55 * k and not (v < .04 and int(t * 2) % 2):
                sc.rect(xx, yy, 2, 3, lit)
            else:
                sc.rect(xx, yy, 2, 3, mix(col, INK, .22))


def house(sc, x, y, wall, roof, t, lit=True):
    sc.rect(x - 1, y - 27, 38, 28, INK)
    sc.rect(x, y - 26, 36, 27, wall)
    sc.rect(x + 30, y - 26, 6, 27, mix(wall, INK, .22))
    for i in range(12):
        sc.rect(x - 4 + i * 1.8, y - 27 - i, 44 - i * 3.6, 1, roof if i % 3 else mix(roof, WHITE, .25))
    sc.rect(x + 15, y - 13, 8, 14, mix(roof, INK, .4))
    sc.rect(x + 21, y - 7, 1, 1, GOLD)
    for q in (4, 25):
        sc.rect(x + q - 1, y - 21, 9, 9, INK)
        sc.rect(x + q, y - 20, 7, 7, GOLD if lit else PALE)
        sc.rect(x + q + 3, y - 20, 1, 7, INK)


def bark(sc, s, x, y, k):
    if k > 0:
        w = len(s) * 6 + 5
        sc.rect(x - 1, y - 1, w + 2, 15, INK)
        sc.rect(x, y, w, 13, CREAM)
        sc.rect(x + 4, y + 13, 4, 3, CREAM)
        n = len(sc.notes)
        sc.text(s, y + 3, RED, 1, 1, x + w / 2 + .5, shade=RED)
        del sc.notes[n:]


# ------------------------------------------------------------------------------------------------ scenes
@scene
@pixels
def sh5_hook(sc, u, t, line):
    """Your street at dusk: the corgi barks, you look up, and the rings switch on across the whole sky."""
    k0, k1, k2 = cue(line, "rings", .35), cue(line, "saturn", .5), cue(line, "see", .75)
    on = seg(u, k0 - .03, k0 + .16)
    sc.sky(DUSK, 0, 224)
    stars(sc, t, 80, 170, 2)
    if on > 0:
        rings(sc, 36.0, 206, 134, 64, 38, reveal=on, t=t)
        if on < 1:                                                                    # bright head of the growing arch
            r, _ = view(36.0, "S", 64, 38, 134)
            x = min(PW - 1, int(on * PW))
            ys = np.nonzero(r[:, x])[0]
            if len(ys):
                y = 72 + int(ys.mean())
                for q in range(16):
                    g = q * TAU / 16 + t * 6
                    sc.line([(x + 5 * math.cos(g), y + 5 * math.sin(g)), (x + (13 + 6 * (q % 2)) * math.cos(g), y + (13 + 6 * (q % 2)) * math.sin(g))], (WHITE, GOLD)[q % 2])
                sc.disc(x, y, 6, WHITE)
        sc.dither(CREAM, .3 * (1 - seg(u, k0, k0 + .05)) if u > k0 - .02 else 0, 0, 206)
    ridge(sc, 214, 16, (70, 40, 110), 5)
    house(sc, -8, 226, (214, 120, 120), (120, 50, 90), t)
    house(sc, 42, 224, (110, 150, 190), (60, 60, 120), t)
    house(sc, 98, 225, (232, 180, 120), (150, 70, 70), t)
    house(sc, 150, 226, (130, 180, 150), (50, 90, 100), t)
    sc.rect(0, 226, PW, 100, (62, 110, 90))
    sc.rect(0, 238, PW, 90, (84, 78, 120))
    sc.rect(0, 238, PW, 2, (150, 140, 170))
    for i in range(6):
        sc.rect(i * 36 - (t * 0) - 6, 286, 20, 3, GOLD)
    for x in (30, 146):                                                               # street lamps
        sc.rect(x, 190, 2, 48, INK)
        sc.rect(x - 4, 188, 10, 3, INK)
        sc.rect(x - 3, 191, 8, 3, GOLD if int(t * 11) % 13 else PEACH)
    hop = 5 * abs(math.sin(t * 8)) if u < k0 + .05 else 2 * abs(math.sin(t * 5))
    dog(sc, 128, 266 - hop, t, flip=True, up=True)
    lk = u > .06
    pt = seg(u, k0 + .02, k0 + .1)
    person(sc, 76, 270, t, back=True, up=lk, arms=((lerp(-5, -12, pt), lerp(13, -19 + 2 * math.sin(t * 6), pt)), (5, 13)) if u < k1 else ((-12, -19 + 2 * math.sin(t * 6)), (12, -19 - 2 * math.sin(t * 6))))
    if u < k0 + .06:
        bark(sc, "WOOF!", 118, 222 - hop, u > .05 and int(t * 3) % 3 < 2)
    if u < k0 - .02:
        sc.text("LOOK UP!", 34, GOLD, 3, seg(u, -.04, .07), bob=1.2)
    elif u < k2 - .06:
        sc.text("EARTH HAS", 28, CREAM, 2, pop(u, k0))
        sc.text("RINGS!", 47, GOLD, 4, pop(u, k0 + .03))
    else:
        sc.text("WHAT WOULD", 28, CREAM, 2, pop(u, k2 - .04))
        sc.text("YOU SEE?", 47, GOLD, 3, pop(u, k2))


@scene
@pixels
def sh5_line(sc, u, t, line):
    """Ecuador: volcanoes, a llama; one thin bright line climbs from the horizon straight up over your head."""
    k0, k1, k2 = cue(line, "ecuador", .1), cue(line, "thin", .5), cue(line, "straight", .72)
    sc.sky((NAVY, (40, 70, 140), TEALD, MINT, CREAM), 0, 214)
    stars(sc, t, 50, 130, 7)
    g = seg(u, k1 - .06, k2 + .12)
    if g > 0:
        a = sc.arr()
        top = int(212 - 212 * g)
        for x, c in ((86, .35), (87, .7), (88, 1), (89, 1), (90, 1), (91, .7), (92, .35)):
            for y in range(top, 212):
                if c == 1 or BAYER[y % 4, x % 4] < c * .8:
                    a[y, x] = RPAL[4] if c == 1 and (y + int(t * 20)) % 23 else WHITE if c == 1 else RPAL[3]
        sc.put(a)
        if g < 1:
            for q in range(12):
                b = q * TAU / 12 + t * 7
                sc.line([(89, top), (89 + 11 * math.cos(b), top + 11 * math.sin(b))], (WHITE, GOLD)[q % 2])
            sc.disc(89, top, 4, WHITE)
    ridge(sc, 220, 34, (52, 96, 128), 3, shift=t * 1.5)
    for cx, h, w, c in ((40, 74, 60, (70, 82, 120)), (150, 60, 56, (60, 72, 110))):   # volcanoes with snow caps
        sc.poly([(cx - w, 222), (cx - 7, 222 - h), (cx + 7, 222 - h), (cx + w, 222)], c)
        sc.poly([(cx + 1, 222 - h), (cx + 7, 222 - h), (cx + w, 222), (cx + w * .4, 222)], mix(c, INK, .25))
        sc.poly([(cx - 7 - w * .2, 222 - h * .76), (cx - 7, 222 - h), (cx + 7, 222 - h), (cx + 7 + w * .2, 222 - h * .76), (cx + 6, 222 - h * .68), (cx, 222 - h * .8), (cx - 7, 222 - h * .66)], SNOW)
        for i in range(4):
            q = (t * .3 + i / 4) % 1
            sc.disc(cx + 14 * q + 3 * math.sin(t + i), 220 - h - 30 * q, 2 + 6 * q, mix(CREAM, TEALD, .3 + .5 * q))
    ridge(sc, 236, 14, DGREEN, 9, shift=t * 3)
    sc.rect(0, 236, PW, 90, GREEN)
    r = random.Random(4)
    for i in range(70):
        x, y = r.randrange(PW), r.randrange(238, 318)
        sc.rect(x, y - (int(t * 3 + i) % 2), 1, 3, (110, 206, 110) if i % 3 else DGREEN)
        if i % 11 == 0:
            sc.rect(x - 1, y - 2, 3, 3, (PINK, GOLD)[i % 2])
    L = layer()                                                                       # llama
    X, Y = 90, 200
    for q in (-9, -5, 5, 9):
        L.rect(X + q, Y - 11, 3, 11, (222, 200, 170))
    L.rect(X - 11, Y - 24, 25, 14, CREAM)
    L.rect(X - 9, Y - 25, 14, 9, PINK)
    for q in (-7, -3, 1):
        L.rect(X + q, Y - 25, 2, 9, GOLD)
    nb = round(math.sin(t * 3))
    L.rect(X + 9, Y - 42 + nb, 6, 22 - nb, CREAM)
    L.rect(X + 8, Y - 46 + nb, 13, 8, CREAM)
    L.rect(X + 9, Y - 51 + nb, 2, 6, CREAM)
    L.rect(X + 13, Y - 51 + nb, 2, 6, CREAM)
    L.rect(X + 14, Y - 44 + nb, 2, 2, INK)
    L.rect(X + 18, Y - 41 + nb + int(t * 5) % 2, 3, 1, INK)
    sc.stamp(L, 142 - X, 266 - Y, flip=True)
    q = seg(u, k2 - .04, k2 + .06)
    person(sc, 52, 270, t, back=True, up=True, arms=((-5, 13), (lerp(6, 11, q), lerp(12, -20 + 2 * math.sin(t * 6), q))))
    dog(sc, 84, 272, t, up=True)
    card(sc, 116, 104, pop(u, k0), -.2, -78.5, t)
    if u < k1 - .03:
        sc.text("ECUADOR", 30, GOLD, 3, pop(u, k0))
        sc.text("ON THE EQUATOR", 56, CREAM, 2, pop(u, cue(line, "equator", .3)))
    else:
        sc.text("ONE THIN LINE", 30, GOLD, 2, pop(u, k1))
        sc.text("STRAIGHT UP!", 50, CREAM, 2, pop(u, k2))


@scene
@pixels
def sh5_newyork(sc, u, t, line):
    """New York from the river: the skyline lights up while a giant arch grows from the left side of the sky to the right."""
    k0, k1, k2, k3 = cue(line, "york", .15), cue(line, "arch", .4), cue(line, "one", .6), cue(line, "other", .92)
    sc.sky((NAVY, INDIGO, (96, 60, 150), (210, 96, 130), GOLD), 0, 216)
    stars(sc, t, 60, 150, 11)
    rings(sc, 40.7, 208, 134, 68, 33, reveal=lerp(.03, 1, seg(u, k1 - .05, k2 + .12)), t=t)
    for i in range(3):                                                                # clouds
        x = (i * 80 + t * (5 + i * 2)) % 240 - 40
        for dx, w in ((0, 34), (6, 20), (-6, 28)):
            sc.rect(x + dx, 176 + i * 9 - (dx > 0) * 3, w, 3, (244, 150, 140))
    r = random.Random(3)
    x = -4
    while x < PW:                                                                     # far row
        w, h = r.randrange(9, 17), r.randrange(26, 60)
        tower(sc, x, 222, w, h, (90, 54, 130), x, t, (240, 150, 130), .8)
        x += w + 1
    near = (44, 34, 92)
    for i, (x, w, h) in enumerate(((-6, 22, 50), (18, 16, 74), (36, 20, 58), (58, 13, 88), (112, 18, 70), (132, 15, 94), (149, 20, 60), (170, 16, 78))):
        tower(sc, x, 226, w, h, near, i + 50, t, GOLD, .4 + .6 * seg(u, 0, .3))
    tower(sc, 78, 226, 26, 74, near, 77, t)                                            # the tall stepped tower
    tower(sc, 82, 152, 18, 24, near, 78, t)
    tower(sc, 86, 128, 10, 14, near, 79, t)
    sc.rect(90, 96, 2, 20, near)
    sc.rect(90, 94, 2, 2, RED if int(t * 3) % 2 else CREAM)
    sc.rect(0, 226, PW, 60, (40, 52, 120))                                             # river with reflections
    for i in range(90):
        xx, yy = r.randrange(PW), r.randrange(228, 262)
        w = 3 + int(3 * math.sin(t * 4 + i))
        sc.rect(xx, yy, w, 1, (GOLD, PINK, (110, 120, 200))[i % 3])
    bx = (t * 16) % 230 - 30                                                           # ferry
    sc.rect(bx - 1, 233, 34, 9, INK)
    sc.rect(bx, 234, 32, 7, (255, 140, 60))
    sc.rect(bx + 5, 228, 20, 6, CREAM)
    for q in range(4):
        sc.rect(bx + 7 + q * 5, 230, 2, 2, INK)
    sc.rect(0, 262, PW, 60, (70, 60, 110))                                             # promenade
    sc.rect(0, 262, PW, 2, (150, 130, 180))
    for i in range(12):
        sc.rect(i * 16 + 2, 252, 2, 11, INK)
    sc.rect(0, 251, PW, 2, INK)
    sw = lerp(-14, 14, seg(u, k2 - .05, k3))
    person(sc, 62, 292, t, back=True, up=True, arms=((-5, 13), (5, 13)) if u < k1 else ((sw, -21), (5, 13)) if u < k3 else ((-14, -16), (14, -16)))
    dog(sc, 104, 293, t, up=True)
    card(sc, 116, 112 - 6, pop(u, k0) * (1 - seg(u, k1 - .08, k1)), 40.7, -74, t)
    if u < k1 - .02:
        sc.text("NEW YORK", 30, GOLD, 3, pop(u, k0))
    else:
        sc.text("A GIANT ARCH!", 30, GOLD, 2, pop(u, k1))
        sc.text("SIDE TO SIDE", 50, CREAM, 2, pop(u, k2))


@scene
@pixels
def sh5_alaska(sc, u, t, line):
    """Alaska: aurora, snowy peaks, a moose. The rings are only a flat glowing hump on the horizon; an arrow has to help."""
    k0, k1, k2 = cue(line, "alaska", .2), cue(line, "barely", .5), cue(line, "horizon", .85)
    sc.sky(((16, 20, 60), NAVY, (44, 60, 130), (90, 110, 170)), 0, 226)
    stars(sc, t, 90, 190, 21)
    a = sc.arr()                                                                      # aurora curtains
    for x in range(PW):
        for n, c in enumerate(((60, 220, 160), (150, 90, 210))):
            yy = 104 + n * 22 + 13 * math.sin(x * .045 + t * .9 + n) + 6 * math.sin(x * .11 - t * 1.4)
            h = 26 + 10 * math.sin(x * .3 + t * 2)
            for y in range(max(0, int(yy - h)), int(yy)):
                if BAYER[y % 4, x % 4] < .75 * (1 - (yy - y) / h):
                    a[y, x] = c
    sc.put(a)
    pk = seg(u, 0.0, .2)
    rings(sc, 64.5, 222 + int(9 * (1 - pk)), 60, 62, 11, t=t, bright=1.25)
    ridge(sc, 240, 24, (150, 170, 214), 2, snow=None, shift=30)
    for cx, h, w in ((8, 92, 52), (176, 104, 58)):                                      # peaks frame the hump
        sc.poly([(cx - w, 240), (cx, 240 - h), (cx + w, 240)], (92, 104, 164))
        sc.poly([(cx, 240 - h), (cx + w, 240), (cx + w * .2, 240)], (66, 74, 136))
        sc.poly([(cx - w * .36, 240 - h * .64), (cx, 240 - h), (cx + w * .36, 240 - h * .64), (cx + w * .16, 240 - h * .7), (cx, 240 - h * .58), (cx - w * .16, 240 - h * .72)], SNOW)
    sc.rect(0, 236, PW, 90, SNOW)
    for i in range(26):
        sc.rect((i * 53) % PW, 242 + (i * 17) % 76, 9, 1, (190, 212, 238))
    for x, s in ((20, 1.0), (38, .7), (160, .9)):                                       # pines
        for q in range(4):
            sc.poly([(x, 246 - 46 * s + q * 8 * s), (x - (6 + q * 3) * s, 246 - 30 * s + q * 9 * s), (x + (6 + q * 3) * s, 246 - 30 * s + q * 9 * s)], (34, 84, 92))
            sc.rect(x - 2 * s, 246 - 46 * s + q * 8 * s + 2, 4 * s, 2, SNOW)
    L = layer()                                                                       # moose
    X, Y = 90, 200
    br = (112, 72, 60)
    nb = round(1.5 * math.sin(t * 2))
    for q in (-12, -7, 6, 11):
        L.rect(X + q, Y - 17, 4, 17, mix(br, INK, .25))
    L.rect(X - 14, Y - 32, 31, 17, br)
    L.rect(X + 4, Y - 36, 13, 10, br)
    L.rect(X + 14, Y - 42 + nb, 14, 10, br)
    L.rect(X + 24, Y - 39 + nb, 9, 8, mix(br, CREAM, .2))
    L.rect(X + 20, Y - 39 + nb, 2, 2, INK)
    for sd in (0, 1):
        ax = X + 14 + sd * 8
        L.rect(ax - 7 + sd * 5, Y - 50 + nb, 12, 4, (232, 204, 150))
        for q in range(3):
            L.rect(ax - 7 + sd * 5 + q * 5, Y - 56 + nb, 2, 7, (232, 204, 150))
    sc.stamp(L, 128 - X, 270 - Y, flip=True)
    person(sc, 58, 274, t, back=u < k1, up=False, face="wow", scarf=GOLD, shirt=(70, 120, 190), cap=RED,
           arms=((-5, 13), (5, 13)) if u < k1 else ((-15, -4 + 2 * math.sin(t * 9)), (15, -4 - 2 * math.sin(t * 9))))
    if u > k1 - .02:
        y = 176 + 5 * abs(math.sin(t * 7))
        for c, o in ((INK, 2), (RED, 0)):
            sc.rect(87 - o, y - 14 - o, 6 + 2 * o, 14 + o, c)
            sc.poly([(78 - o * 1.6, y - o * .4), (102 + o * 1.6, y - o * .4), (90, y + 13 + o * 1.4)], c)
    r = random.Random(8)
    for i in range(60):                                                               # snowfall
        x0, y0, v = r.randrange(PW), r.randrange(PH), r.uniform(18, 44)
        sc.rect((x0 + 8 * math.sin(t + i)) % PW, (y0 + t * v) % PH, 1 + i % 2, 1 + i % 2, WHITE)
    card(sc, 6, 128 - 20, pop(u, min(k0, .08)) * (1 - seg(u, k1 - .06, k1)), 64.5, -165, t)
    if u < k1 - .02:
        sc.text("ALASKA", 30, GOLD, 4, pop(u, min(k0, .06)))
    else:
        sc.text("BARELY THERE!", 30, GOLD, 2, pop(u, k1))
        sc.text("PEEK-A-BOO", 50, CREAM, 2, pop(u, k2))


@scene
@pixels
def sh5_midnight(sc, u, t, line):
    """Time-lapse in the park: the Sun sets, the clock runs to midnight, the rings stay; Earth's shadow slides over them."""
    k0, k1, k2 = cue(line, "never", .1), cue(line, "midnight", .5), cue(line, "twilight", .85)
    q = seg(u, .0, k1 + .02)
    hr = lerp(-7, 0, q) + 1.6 * seg(u, k1 + .02, 1.1)
    day = max(0.0, min(1.0, (-hr - 4.6) / 2.0))
    cols = [mix(mix(n, g, .30 * seg(u, k1, k2)), d, day) for n, g, d in zip((NAVY, (44, 40, 112), INDIGO, (104, 66, 150)), (INDIGO, PLUM, PINK, PEACH), DAY)]
    sc.sky(cols, 0, 222)
    stars(sc, t, 80, 180, 31, 1 - day)
    if hr < -5.2:                                                                     # setting Sun, on the right (west)
        sy = lerp(110, 236, (hr + 7) / 1.9)
        sc.disc(150, sy, 15, (255, 226, 120))
        sc.disc(150, sy, 11, CREAM)
    rings(sc, 38.0, 212, 132, 64, 36, hour=hr, day=day, t=t, bright=1.15)
    ridge(sc, 226, 14, mix((60, 44, 110), DGREEN, day), 14)
    glow = seg(u, k1, k2)
    gr = mix(mix((30, 58, 82), (92, 112, 120), glow * .6), GREEN, day)
    for x, s in ((14, 1.1), (166, 1.0), (140, .7)):
        sc.rect(x - 2, 214, 4, 24, mix((60, 40, 70), INK, .2))
        for dx, dy, rr in ((0, -14, 15), (-11, -4, 11), (11, -5, 11), (0, -24, 10)):
            sc.disc(x + dx * s + math.sin(t * 1.5 + dy), 212 + dy * s, rr * s, mix(gr, INK, .18 if dx else .05))
    sc.rect(0, 234, PW, 90, gr)
    for i in range(50):
        sc.rect((i * 41) % PW, 238 + (i * 29) % 80, 1, 2, mix(gr, CREAM, .25))
    sc.poly([(80, 236), (100, 236), (150, 320), (30, 320)], mix(gr, CREAM, .3))
    L = layer()                                                                       # town clock
    L.rect(120, 176, 5, 66, (70, 60, 100))
    L.rect(114, 238, 17, 5, (70, 60, 100))
    L.disc(122, 170, 18, (90, 80, 130))
    L.disc(122, 170, 15, CREAM)
    for i in range(12):
        g = i * TAU / 12
        L.rect(122 + 12.5 * math.sin(g), 170 - 12.5 * math.cos(g), 1, 1, INK)
    for ln, g, c, w in ((8, hr / 12 * TAU, INK, 2), (12, hr * TAU, RED, 1)):
        L.line([(122, 170), (122 + ln * math.sin(g), 170 - ln * math.cos(g))], c, w)
    sc.stamp(L)
    read = u > k2 - .05
    person(sc, 62, 276, t, back=not read, up=not read, face="wow", arms=((-5, 13), (5, 13)) if not read else ((-14, -15 + 2 * math.sin(t * 8)), (14, -15 - 2 * math.sin(t * 8))))
    dog(sc, 96, 278, t, up=True)
    for i in range(10):                                                               # fireflies
        if day < .3 and math.sin(t * 4 + i * 2) > 0:
            sc.rect(20 + (i * 47) % 140 + 5 * math.sin(t + i), 216 + (i * 13) % 40 + 4 * math.cos(t * 1.3 + i), 2, 2, GOLD)
    if u > k1 + .10:
        sc.text("EARTH'S SHADOW", 128, PALE, 1, pop(u, k1 + .12), cx=92)
    if u < k1 - .03:
        sc.text("THEY NEVER SET", 30, GOLD, 2, pop(u, k0))
    else:
        sc.text("MIDNIGHT", 28, CREAM, 3, pop(u, k1))
        sc.text("= TWILIGHT!", 54, GOLD, 2, pop(u, k2))


def chunk(sc, x, y, r, cols, seed, rot):
    rnd = random.Random(seed)
    p = [(x + r * rnd.uniform(.7, 1.1) * math.cos(i * TAU / 7 + rot), y + r * rnd.uniform(.7, 1.1) * math.sin(i * TAU / 7 + rot)) for i in range(7)]
    sc.poly([(a + (1 if a > x else -1), b + (1 if b > y else -1)) for a, b in p], INK)
    sc.poly(p, cols[1])
    sc.poly([(x + (a - x) * .72 - r * .16, y + (b - y) * .72 - r * .2) for a, b in p], cols[2])
    if r > 5:
        sc.rect(x + r * .1, y + r * .15, r * .3, r * .25, cols[0])
        sc.rect(x - r * .4, y - r * .5, r * .3, max(1, r * .15), WHITE if cols is not ROCK else (232, 190, 150))


ICEC = ((90, 150, 220), (150, 212, 250), (222, 244, 255))
ROCK = ((74, 46, 54), (132, 88, 76), (182, 128, 98))


@scene
@pixels
def sh5_rock(sc, u, t, line):
    """Saturn's icy lumps tumble past; then our Sun flares up, the ice hisses away into steam and brown rocks take over."""
    k0, k1, k2 = cue(line, "ice", .2), cue(line, "sun", .6), cue(line, "rock", .92)
    m = seg(u, k1 - .12, k1 + .08)
    sc.sky(((16, 14, 48), NAVY, (52, 36, 104)), 0, PH)
    stars(sc, t, 120, 319, 41)
    if m < 1:                                                                         # Saturn slides away
        cx, cy = 116 + 160 * m, 128 - 10 * m
        for front in (False, True):
            yy, xx = np.mgrid[0:PH, 0:PW]
            e = np.hypot(xx - cx, (yy - cy + (xx - cx) * .25) / .28) / 30
            hit = (e > 1.3) & (e < 2.3) & ((yy - cy + (xx - cx) * .25 >= 0) == front)
            a = sc.arr()
            v = _BAND[np.clip((e - 1.3) * 79, 0, 79).astype(int)]
            hit &= v > .1
            a[hit] = np.array([(120, 150, 200), (180, 214, 244), (236, 248, 255)])[np.clip((v * 3).astype(int), 0, 2)][hit]
            sc.put(a)
            if not front:
                for q in range(-30, 31):
                    w = math.sqrt(max(0, 900 - q * q))
                    sc.rect(cx - w, cy + q, 2 * w, 1, ((244, 208, 140), (226, 176, 110), (250, 224, 170))[(q + 30) // 7 % 3])
                    sc.rect(cx + w * .5, cy + q, w * .5, 1, (176, 126, 96))
    if m > 0:                                                                         # our Sun, close
        sx, sy = -10 - 60 * (1 - m), 110
        for i in range(14):
            g = i * TAU / 14 + t * .5
            L = 74 + 10 * math.sin(t * 6 + i * 2)
            sc.poly([(sx + 50 * math.cos(g - .12), sy + 50 * math.sin(g - .12)), (sx + L * m * math.cos(g), sy + L * m * math.sin(g)), (sx + 50 * math.cos(g + .12), sy + 50 * math.sin(g + .12))], (255, 150, 60))
        sc.disc(sx, sy, 54, GOLD)
        sc.disc(sx, sy, 46, (255, 236, 150))
    r = random.Random(6)
    for i in range(34):                                                               # the ring itself, from inside
        z = r.uniform(.35, 1.25)
        x = (r.uniform(0, 240) - t * 26 * z) % 240 - 30
        y = 178 + (i % 9) * 11 + r.uniform(-8, 8) + 3 * math.sin(t * 2 + i)
        rr = 4 + 10 * z * r.uniform(.5, 1)
        melt = seg(u, k1 - .06 + i * .003, k1 + .10 + i * .003)
        new = seg(u, k2 - .16 + i * .004, k2 + i * .003)
        if melt < 1 and rr * (1 - melt) > 1:
            chunk(sc, x, y, rr * (1 - melt), ICEC, i, t * (1 + i % 3) * (.6 if i % 2 else -.6))
        if 0 < melt < 1 or (melt >= 1 and new < .4):
            for q in range(3):
                e = (t * 1.3 + q / 3 + i * .1) % 1
                sc.disc(x + 5 * math.sin(i + q) + 16 * e, y - 26 * e, 3.4 * (1 - e), mix(PALE, INDIGO, e))
        if new > 0:
            chunk(sc, x, y, rr * new * (1 + .25 * math.sin(new * PI)), ROCK, i, t * (1 + i % 3) * (.5 if i % 2 else -.5))
    kc = min(cue(line, "close", .5), k1 - .08)
    if u < kc - .02:
        sc.text("SATURN: ICE", 30, PALE, 2, pop(u, min(k0, .12)))
    elif u < k2 - .03:
        sc.text("TOO CLOSE TO", 28, CREAM, 2, pop(u, kc, .06))
        sc.text("THE SUN!", 47, GOLD, 3, pop(u, k1 - .02, .05))
    else:
        sc.text("EARTH: ROCK!", 30, PEACH, 2, pop(u, k2 - .01, .05))


@scene
@pixels
def sh5_winter(sc, u, t, line):
    """Winter: the low Sun slides behind the rings, a shadow falls over the snow, the thermometer drops, you shiver."""
    k0, k1, k2 = cue(line, "winter", .3), cue(line, "block", .5), cue(line, "colder", .92)
    q = seg(u, .02, k1 + .06)
    dim = seg(u, k1 - .06, k1 + .1)
    sc.sky([mix(c, (70, 80, 136), .75 * dim) for c in WINTER], 0, 220)
    sx, sy = lerp(24, 90, q), lerp(92, 122, q)
    for i in range(12):
        g = i * TAU / 12 + t * .7
        ln = (32 + 3 * math.sin(t * 7 + i)) * (1 - .8 * dim)
        sc.line([(sx + 18 * math.cos(g), sy + 18 * math.sin(g)), (sx + ln * math.cos(g), sy + ln * math.sin(g))], GOLD, 2)
    sc.disc(sx, sy, 15, (255, 232, 130))
    sc.disc(sx, sy, 11, CREAM)
    rings(sc, 40.0, 216, 140, 64, 35, day=.55 * (1 - dim), t=t, bright=lerp(1, .55, dim))
    if q > .6:                                                                        # only a weak glow gets through the rocks
        a = sc.arr()
        yy, xx = np.mgrid[0:PH, 0:PW]
        d = np.hypot(xx - sx, yy - sy)
        a[(d < 13) & (BAY < .42 + .06 * math.sin(t * 5))] = (255, 214, 130)
        a[(d >= 13) & (d < 24) & (BAY < .16)] = (236, 170, 130)
        sc.put(a)
    ridge(sc, 226, 22, mix((150, 176, 214), (76, 86, 140), dim), 17, snow=mix(SNOW, (130, 146, 196), dim))
    g0 = mix(SNOW, (120, 138, 192), .85 * dim)
    sc.rect(0, 226, PW, 100, g0)
    if 0 < dim < 1:                                                                   # the shadow edge runs over the snow
        sc.rect(0, 226, PW * dim, 100, mix(SNOW, (110, 128, 186), .9))
    for i in range(30):
        sc.rect((i * 53) % PW, 232 + (i * 19) % 84, 8, 1, mix(g0, (130, 160, 210), .4))
    L = layer()                                                                       # snowman
    mlt = 0
    L.disc(140, 262, 15, WHITE)
    L.disc(140, 241, 11, WHITE)
    L.disc(140, 225, 8, WHITE)
    L.rect(133, 214, 15, 3, INK)
    L.rect(135, 205, 11, 9, (60, 50, 90))
    L.rect(135, 211, 11, 2, RED)
    L.rect(136, 223, 2, 2, INK)
    L.rect(141, 223, 2, 2, INK)
    L.line([(139, 227), (131, 228)], (255, 140, 50), 2)
    for y in (237, 242, 247):
        L.rect(139, y, 2, 2, INK)
    w = 3 * math.sin(t * 5)
    L.line([(150, 240), (160, 232 + w)], (110, 70, 50), 2)
    sc.stamp(L)
    person(sc, 62, 276, t, face="wow" if dim < .4 else "brr", up=dim < .4, shirt=(70, 120, 190), scarf=GOLD, shiver=dim, arms=((-5, 13), (5, 13)) if dim < .4 else ((5, 9), (-5, 11)))
    dog(sc, 100, 278, t, up=dim < .4)
    lvl = lerp(.78, .16, seg(u, k1, k2 + .02))                                         # thermometer
    T = layer()
    T.rect(13, 176, 9, 56, CREAM)
    T.disc(17, 236, 8, CREAM)
    T.disc(17, 236, 5, mix(SKY, RED, lvl))
    T.rect(16, 180 + 50 * (1 - lvl), 3, 52 * lvl + 4, mix(SKY, RED, lvl))
    for i in range(6):
        T.rect(20, 182 + i * 8, 2, 1, INK)
    sc.stamp(T)
    r = random.Random(9)
    for i in range(int(20 + 70 * dim)):
        x0, y0, v = r.randrange(PW), r.randrange(PH), r.uniform(26, 60)
        sc.rect((x0 - t * 22 * dim + 8 * math.sin(t + i)) % PW, (y0 + t * v) % PH, 1 + i % 2, 1 + i % 2, WHITE)
    if u < k0 - .03:
        sc.text("BAD NEWS?", 30, RED, 3, seg(u, -.03, .08))
    elif u < k2 - .05:
        sc.text("RINGS BLOCK", 28, CREAM, 2, pop(u, k0 if u < k1 else k0))
        sc.text("THE SUN!", 47, GOLD, 3, pop(u, k1))
    else:
        sc.text("COLDER", 28, PALE, 3, pop(u, k2 - .02))
        sc.text("WINTERS", 54, PALE, 3, pop(u, k2))


@scene
@pixels
def sh5_ancient(sc, u, t, line):
    """The year counter races back 466 million years: an asteroid comes too close to old Earth, breaks up and becomes a ring."""
    k0, k1, k2 = cue(line, "may", .25), cue(line, "ring", .5), cue(line, "four", .6)
    sc.sky(((14, 10, 40), (40, 22, 84), (92, 34, 100)), 0, PH)
    stars(sc, t, 130, 319, 51)
    cx, cy, r = 90, 172, 36
    br = k0 - .02                                                                     # moment of the break-up
    ring = seg(u, br, k1 + .14)
    ap = min(1.0, max(0.0, u / max(.02, br)))
    globe(sc, cx, cy, r, t * 26, 22, old=True, ring=ring, t=t, rin=1.42, rout=2.32)
    if ap < 1:
        x, y = lerp(200, cx - 66, ap ** 1.2), lerp(66, cy - 8, ap ** 1.2) + 20 * math.sin(ap * PI)
        cr = 13 + (1.5 * math.sin(t * 40) if ap > .75 else 0)
        for i in range(8):
            sc.disc(x + 9 + i * 5, y - 5 - i * 3 + 2 * math.sin(t * 9 + i), 6 - i * .7, mix(PEACH, PLUM, i / 8))
        chunk(sc, x, y, cr, ROCK, 5, -t * 2)
        if ap > .7:                                                                   # cracks
            for g in (.4, 2.3, 4.1):
                sc.line([(x, y), (x + 7 * math.cos(g), y + 7 * math.sin(g)), (x + 13 * math.cos(g + .3), y + 13 * math.sin(g + .3))], GOLD)
    elif ring < 1:                                                                    # pieces stream along the orbit
        rd = random.Random(2)
        for i in range(46):
            g = PI + ring * TAU * rd.uniform(.5, 1.06)
            q = r * rd.uniform(1.5, 2.3)
            y = cy + q * math.sin(g) * math.sin(math.radians(22))
            x = cx + q * math.cos(g)
            if not (y < cy and math.hypot(x - cx, y - cy) < r):
                chunk(sc, x, y, rd.uniform(1.5, 5) * (1.3 - ring), ROCK, i, t * 3 + i)
        if u < br + .06:
            f = seg(u, br, br + .06)
            for q in range(16):
                g = q * TAU / 16
                sc.line([(cx - 66 + 12 * f * math.cos(g), cy - 8 + 12 * f * math.sin(g)), (cx - 66 + 34 * f * math.cos(g), cy - 8 + 34 * f * math.sin(g))], (WHITE, GOLD)[q % 2], 2)
    yrs = 466 * seg(u, .0, k2 + .1)                                                    # time machine panel
    sc.rect(20, 262 - 22, 140, 20, INK)
    sc.rect(21, 263 - 22, 138, 18, (46, 36, 90))
    for i in range(17):
        sc.rect(24 + i * 8, 254, 6, 3, MINT if i / 17 < yrs / 466 else (70, 58, 120))
    sc.text(f"-{int(yrs)} MILLION YEARS", 243, MINT, 1, 1)
    if u < k0 - .02:
        sc.text("CRAZY PART...", 30, GOLD, 2, seg(u, -.02, .08))
    elif u < k2 - .02:
        sc.text("EARTH MAY HAVE", 28, CREAM, 2, pop(u, k0))
        sc.text("HAD A RING!", 48, GOLD, 2, pop(u, min(k1, k0 + .10), .05))
    else:
        sc.text("466 MILLION", 28, GOLD, 2, pop(u, k2))
        sc.text("YEARS AGO", 48, CREAM, 2, pop(u, k2 + .08))


@scene
@pixels
def sh5_craters(sc, u, t, line):
    """Ring rocks rain down in a belt: 21 craters pop up one by one, every one of them close to the dashed equator."""
    k0, k1, k2 = cue(line, "twenty", .25), cue(line, "craters", .4), cue(line, "equator", .85)
    sc.sky(((14, 10, 40), (40, 22, 84), (92, 34, 100)), 0, PH)
    stars(sc, t, 100, 319, 61)
    cx, cy, r = 90, 178, 74
    spin = 8 * math.sin(t * .5) + 4
    globe(sc, cx, cy, r, spin, 0, old=True, t=t, light=(-.3, -.35))
    b = pop(u, k2, .12)
    if b > 0:                                                                         # belt 30 deg north to 30 deg south
        a = sc.arr()
        for y in range(int(cy - 37 * b), int(cy + 37 * b) + 1):
            w = math.sqrt(max(0, r * r - (y - cy) ** 2))
            for x in range(max(0, int(cx - w)), min(PW, int(cx + w) + 1)):
                if BAYER[y % 4, x % 4] < .2:
                    a[y, x] = GOLD
        sc.put(a)
        for sg in (-1, 1):
            y = cy + sg * 37 * b
            w = math.sqrt(max(0, r * r - (y - cy) ** 2))
            sc.rect(cx - w, y, 2 * w, 1, GOLD)
    for i in range(24):
        x = cx - r + ((i * 6.6 + t * 9) % (2 * r))
        sc.rect(x, cy, 3, 1, CREAM)
    rd = random.Random(14)
    n = 0
    spots = []
    for i in range(21):
        spots.append((-24 + 48 * ((i * 8) % 21) / 20, -58 + 116 * i / 20))
    rd.shuffle(spots)
    for i, (la, lo) in enumerate(spots):
        h = lerp(k0 - .10, k2 - .06, i / 20)                                           # impact moment
        x, y, vis = where(cx, cy, r, 0, 0, la, lo)
        if u >= h:
            n += 1
            s = 5 * pop(u, h, .03)
            sc.disc(x, y, s + 1, INK, (s + 1) * .72)
            sc.disc(x, y, s, (246, 200, 130), s * .72)
            sc.disc(x, y + .6, s * .62, (110, 52, 60), s * .42)
            f = (u - h) * line["_d"] / .35
            if f < 1:
                for q in range(9):
                    g = q * TAU / 9
                    sc.disc(x + 13 * f * math.cos(g), y + 10 * f * math.sin(g), 2.4 * (1 - f), (GOLD, WHITE)[q % 2])
        else:
            f = 1 - (h - u) * line["_d"] / .55
            if f > 0:
                sx, sy = x + 84 * (1 - f), y - 120 * (1 - f)
                for q in range(7):
                    sc.disc(sx + q * 3, sy - q * 4.3, 3.4 - q * .45, mix(GOLD, RED, q / 6))
                sc.disc(sx, sy, 3, CREAM)
    sc.text(str(max(1, n)) if u > .02 else "0", 28, GOLD, 4, 1.0 if u > .02 else 0)
    if u > k1 - .03:
        sc.text("CRATERS", 62, CREAM, 2, pop(u, k1))
    if u > k2 - .02:
        sc.text("ALL NEAR THE EQUATOR", 80, MINT, 1, pop(u, k2))


@scene
@pixels
def sh5_end(sc, u, t, line):
    """On a hill under the full arch: you and the corgi jump and wave, shooting stars fall; question, comments, subscribe."""
    k0, k1, kb = cue(line, "rings", .25), cue(line, "comment", .45), cue(line, "subscribe", .7)
    sc.sky((NAVY, INDIGO, PLUM, PINK, PEACH, GOLD), 0, 236)
    stars(sc, t, 90, 180, 71)
    rings(sc, 34.0, 224, 142, 62, 40, t=t, bright=1.15)
    for i in range(3):                                                                # ring dust burning up
        q = (t * .7 + i / 3) % 1
        x, y = 170 - 120 * q - i * 14, 84 + 62 * q + i * 16
        for j in range(8):
            sc.rect(x + j * 2, y - j, 2, 1, mix(WHITE, PLUM, j / 8))
    ridge(sc, 236, 26, (110, 56, 130), 23, shift=t * 4)
    ridge(sc, 244, 16, (70, 44, 110), 29, shift=t * 9)
    for x in range(PW):
        h = 236 - 18 * math.cos((x - 90) * .021)
        sc.rect(x, h, 1, 130, (44, 104, 96))
        sc.rect(x, h, 1, 2 + (x * 7) % 3, MINT)
    j = abs(math.sin(t * 5))
    person(sc, 74, 226 - 10 * j, t, face="smile" if j < .7 else "wow", arms=((-11, -16 + 3 * math.sin(t * 12)), (11, -18 - 3 * math.sin(t * 12))))
    dog(sc, 116, 228 - 7 * abs(math.sin(t * 5 + 1)), t, flip=True, up=True)
    for i in range(22):                                                               # confetti
        x = (i * 53 + 9 * math.sin(t * 2 + i)) % PW
        y = (i * 37 + t * (26 + i % 5 * 6)) % 236
        sc.rect(x, y, 2 + int(t * 6 + i) % 2, 2, (GOLD, MINT, PINK, PALE)[i % 4])
    sc.text("WANT RINGS IN", 28, CREAM, 2, seg(u, -.02, .10))
    sc.text("YOUR SKY?", 47, GOLD, 3, pop(u, k0))
    if u > k1 - .03:
        sc.text("COMMENT!", 78, MINT, 2, pop(u, k1))
    if u > kb - .04:
        sc.button = seg(u, kb - .04, 1.0)


@scene
def thumb_sh5(ctx, th):
    """Cover: the giant arch over the street, you and the corgi pointing at it."""
    t = 1.2
    sc = Screen()
    sc.sky(DUSK, 0, 236)
    stars(sc, t, 90, 180, 2)
    rings(sc, 34.0, 224, 142, 62, 40, t=t, bright=1.2)
    ridge(sc, 230, 16, (70, 40, 110), 5)
    house(sc, -8, 238, (214, 120, 120), (120, 50, 90), t)
    house(sc, 142, 238, (130, 180, 150), (50, 90, 100), t)
    sc.rect(0, 238, PW, 90, (62, 110, 90))
    sc.rect(0, 250, PW, 80, (84, 78, 120))
    person(sc, 76, 268, t, back=True, up=True, arms=((-13, -19), (13, -19)))
    dog(sc, 122, 268, t, flip=True, up=True)
    sc.text("WHAT IF EARTH", 28, CREAM, 2)
    sc.text("HAD RINGS?", 48, GOLD, 2)
    show(ctx, sc)
