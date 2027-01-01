"""Short 006 - What If a Whale Swallowed You?
Look: JAPANESE WOODBLOCK PRINT (ukiyo-e technique, own pictures). Ink key-lines that swell at the lower right, flat colours
printed a hair out of register, bokashi colour fades, striped swells with curling foam, wood grain over everything.
Prussian blue, pale aqua, rice paper, vermilion, ochre. Hero ("you"): snorkeler with a long black ponytail, ochre mask,
vermilion wetsuit with a paper-white belt, ochre fins - always."""
import math
import random

import cairocffi as cairo
import numpy as np

from ..draw import H, W, lerp, note_text, seg, subscribe_button
from ..scenes import cue, scene

PI, TAU = math.pi, 2 * math.pi
INK = (0.06, 0.08, 0.17)
PAPER = (0.96, 0.91, 0.79)
PRUS = (0.07, 0.22, 0.42)
DEEP = (0.05, 0.12, 0.27)
SEA = (0.19, 0.46, 0.62)
PALE = (0.64, 0.82, 0.82)
VERM = (0.86, 0.25, 0.16)
OCH = (0.92, 0.67, 0.24)
ROSE = (0.93, 0.60, 0.50)
MEAT = (0.66, 0.20, 0.22)
WINE = (0.33, 0.08, 0.16)
SKIN = (0.97, 0.80, 0.64)
MOSS = (0.52, 0.60, 0.28)


def mix(a, b, k):
    k = min(1.0, max(0.0, k))
    return tuple(lerp(x, y, k) for x, y in zip(a, b))


def pop(u, c, d=0.08):
    return seg(u, c - 0.02, c + d)


# ------------------------------------------------------------------------------------------------ the print technique
def trace(ctx, pts, closed=True):
    """Smooth curve through the points."""
    n = len(pts)
    g = (lambda i: pts[i % n]) if closed else (lambda i: pts[min(n - 1, max(0, i))])
    ctx.move_to(*pts[0])
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
        ctx.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, *p2)
    if closed:
        ctx.close_path()


def cut(ctx, f, col, w=6, a=1.0, fade=None, off=True):
    """One printed shape. f = points or f(ctx). Ink line (heavier at the lower right) + colour block a hair out of register.
    fade = (x0, y0, x1, y1, colour2) = bokashi."""
    fn = f if callable(f) else (lambda c: trace(c, f))
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if w:
        ctx.save()
        ctx.translate(w * .45, w * .6)
        ctx.new_path()
        fn(ctx)
        ctx.set_source_rgba(*INK, a)
        ctx.fill()
        ctx.restore()
    ctx.new_path()
    fn(ctx)
    if fade:
        lg = cairo.LinearGradient(*fade[:4])
        lg.add_color_stop_rgba(0, *col, a)
        lg.add_color_stop_rgba(1, *fade[4], a)
        ctx.set_source(lg)
    else:
        ctx.set_source_rgba(*col, a)
    ctx.fill()
    if w:
        ctx.new_path()
        fn(ctx)
        ctx.set_source_rgba(*INK, a)
        ctx.set_line_width(w * .7)
        ctx.stroke()


def ell(x, y, rx, ry=None, rot=0.0):
    ry = rx if ry is None else ry

    def f(c):
        c.save()
        c.translate(x, y)
        c.rotate(rot)
        c.scale(max(.01, rx), max(.01, ry))
        c.new_sub_path()
        c.arc(0, 0, 1, 0, TAU)
        c.close_path()
        c.restore()
    return f


def rect(x, y, w, h, r=10):
    def f(c):
        c.new_sub_path()
        c.arc(x + w - r, y + r, r, -PI / 2, 0)
        c.arc(x + w - r, y + h - r, r, 0, PI / 2)
        c.arc(x + r, y + h - r, r, PI / 2, PI)
        c.arc(x + r, y + r, r, PI, 1.5 * PI)
        c.close_path()
    return f


def brush(ctx, pts, w, col=INK, a=1.0, tip=0.0):
    """Brush stroke: thin - fat - thin."""
    s = []
    n = len(pts)
    for i in range(n - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(n - 1, i + 2)]
        for j in range(8):
            q = j / 8
            s.append(tuple(.5 * (2 * p1[k] + (p2[k] - p0[k]) * q + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * q * q + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * q ** 3) for k in (0, 1)))
    s.append(pts[-1])
    L, R = [], []
    m = len(s) - 1
    for i, (x, y) in enumerate(s):
        ax, ay = s[max(0, i - 1)]
        bx, by = s[min(m, i + 1)]
        d = math.hypot(bx - ax, by - ay) or 1
        r = w / 2 * max(tip, math.sin(PI * (i / m)) ** .6 if 0 < i < m else tip)
        L.append((x - (by - ay) / d * r, y + (bx - ax) / d * r))
        R.append((x + (by - ay) / d * r, y - (bx - ax) / d * r))
    ctx.new_path()
    ctx.move_to(*L[0])
    for p in L[1:] + R[::-1]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(*col, a)
    ctx.fill()


def limb(ctx, pts, w, col):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for ww, c, d in ((w + 8, INK, 1.5), (w, col, 0)):
        ctx.new_path()
        ctx.move_to(pts[0][0] + d, pts[0][1] + d)
        if len(pts) == 3:
            (x0, y0), (x1, y1), (x2, y2) = pts
            ctx.curve_to(lerp(x0, x1, .85) + d, lerp(y0, y1, .85) + d, lerp(x2, x1, .85) + d, lerp(y2, y1, .85) + d, x2 + d, y2 + d)
        else:
            for p in pts[1:]:
                ctx.line_to(p[0] + d, p[1] + d)
        ctx.set_line_width(ww)
        ctx.set_source_rgb(*c)
        ctx.stroke()


_TEX = None


def grain(ctx):
    """Wood grain and rice-paper fibres over the whole print."""
    global _TEX
    if _TEX is None:
        rng = np.random.default_rng(6)
        h, w = H // 2, W // 2
        yy, xx = np.mgrid[0:h, 0:w].astype(float)
        warp = 26 * np.sin(xx / 150 + 1) + 14 * np.sin(xx / 61 + yy / 210) + 9 * np.sin(yy / 47 + xx / 240)
        for kx, ky, r in ((150, 260, 95), (420, 720, 120)):                        # two knots in the block
            d = np.hypot((xx - kx) / 2.4, yy - ky)
            warp += 62 * np.exp(-(d / r) ** 2) * np.sign(yy - ky + .5)
        g = np.sin((yy + warp) * .62) * .6 + np.sin((yy + warp) * 1.9 + 2) * .4
        line = np.clip(g - .35, 0, 1) * 34
        sp = rng.random((h, w))
        light = (sp > .985) * 42
        px = np.zeros((h, w, 4), np.uint8)
        dark = np.clip(line * (.6 + .4 * rng.random((h, w))), 0, 40).astype(np.uint8)
        px[..., 3] = np.maximum(dark, light).astype(np.uint8)
        for c, v in enumerate((.25, .14, .10)):
            px[..., c] = np.where(light > dark, light, dark * v).astype(np.uint8)
        _TEX = cairo.ImageSurface.create_for_data(bytearray(px.tobytes()), cairo.FORMAT_ARGB32, w, h, w * 4)
    ctx.save()
    ctx.scale(2, 2)
    ctx.set_source_surface(_TEX, 0, 0)
    ctx.paint()
    ctx.restore()


def bokashi(ctx, stops, y0=0, y1=H):
    lg = cairo.LinearGradient(0, y0, 0, y1)
    for q, c in stops:
        lg.add_color_stop_rgb(q, *c)
    ctx.set_source(lg)
    ctx.rectangle(-900, -900, W + 1800, H + 1800)
    ctx.fill()


def font(ctx, size):
    ctx.select_font_face("Crimson Text", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(max(1, size))


def plate(ctx, s, x, y, size, k=1.0, red=False, max_w=980, rot=0.0):
    """Title cartouche: a paper strip with a double ink border unrolls from the middle, letters printed on it."""
    if k <= .03:
        return
    font(ctx, size)
    tw = ctx.text_extents(s)[4]
    if tw > max_w - size * .9:
        size *= (max_w - size * .9) / tw
        font(ctx, size)
        tw = ctx.text_extents(s)[4]
    e = min(1, k * 1.25)
    e = e + .10 * math.sin(e * PI)
    w, h = (tw + size * .72), size * 1.12
    bg, fg = (VERM, PAPER) if red else (PAPER, INK)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ww = w * e
    cut(ctx, rect(-ww / 2, -h / 2, ww, h, 8), bg, 8)
    ctx.rectangle(-ww / 2, -h / 2, ww, h)
    ctx.clip()
    ctx.new_path()
    rect(-w / 2 + 9, -h / 2 + 9, w - 18, h - 18, 4)(ctx)
    ctx.set_source_rgba(*fg, .8)
    ctx.set_line_width(2.5)
    ctx.stroke()
    font(ctx, size)
    ctx.move_to(-tw / 2, size * .325)
    ctx.text_path(s)
    ctx.set_source_rgb(*fg)
    ctx.fill_preserve()
    ctx.set_line_width(size * .035)                                                # a little fatter for phones
    ctx.stroke()
    note_text(ctx, s, -tw / 2, -size * .36, tw / 2, size * .36, k)
    ctx.restore()
    ctx.new_path()


def cam(ctx, cx, cy, z, rot=0.0):
    ctx.translate(W / 2, H / 2)
    ctx.rotate(rot)
    ctx.scale(z, z)
    ctx.translate(-cx, -cy)


# ------------------------------------------------------------------------------------------------ sea
def redsun(ctx, x, y, r):
    cut(ctx, ell(x, y, r), VERM, 0, fade=(x, y - r, x, y + r * 1.1, mix(VERM, OCH, .55)))


def clouds(ctx, t, y, col, a=.9, seed=1):
    """Long flat cloud bands with round ends."""
    rnd = random.Random(seed)
    for i in range(4):
        w = rnd.uniform(300, 620)
        x = (rnd.uniform(0, 1700) + t * rnd.uniform(18, 46)) % 1900 - 620
        yy = y + i * 74 + rnd.uniform(-14, 14)
        rect(x, yy, w, 34, 17)(ctx)
        rect(x + w * .22, yy - 30, w * .5, 34, 17)(ctx)
        ctx.set_source_rgba(*col, a)
        ctx.fill()


def swell(ctx, y, amp, L, ph, col, foam=True, stripes=4):
    """One row of waves: leaning crests, pale stripes that follow the water, foam fingers on the crest."""
    def wy(x):
        q = ((x + ph) / L) % 1
        return -amp * (1 - q / .68) ** 1.5 * 1.0 if q < .68 else -amp * ((q - .68) / .32) ** 2.2
    xs = np.arange(-60, W + 70, 12)
    top = [(x, y + wy(x)) for x in xs]

    def f(c):
        c.move_to(-60, H + 60)
        for p in top:
            c.line_to(*p)
        c.line_to(W + 70, H + 60)
        c.close_path()
    cut(ctx, f, col, 7, fade=(0, y - amp, 0, y + 420, mix(col, DEEP, .55)))
    for i in range(stripes):
        ctx.new_path()
        o = 24 + i * 26
        for x in xs:
            ctx.line_to(x, y + wy(x + o * .35) * (1 - .17 * i) + o)
        ctx.set_source_rgba(*mix(PALE, col, .18 * i), .75)
        ctx.set_line_width(8 - 1.4 * i)
        ctx.stroke()
    if foam:
        k0 = int((-60 + ph) // L)
        for k in range(k0, k0 + int(W / L) + 4):
            px = k * L - ph
            py = y - amp
            for j in range(7):                                                      # foam: fingers curling to the left
                q = j / 6
                fx = px - amp * .30 + q * L * .34
                fy = y + wy(fx if fx > px else px + .01) - 4 + (amp * .20 * (1 - q * 3) if q < .33 else 0)
                r = amp * (.15 - .07 * q)
                cut(ctx, ell(fx, fy, r * 1.15, r), PAPER, 4)
            for j in range(4):
                brush(ctx, [(px - 6 + j * 9, py - 2), (px - amp * (.28 + .05 * j), py + amp * .05 * j), (px - amp * (.44 + .03 * j), py + amp * (.20 + .11 * j))], amp * .09, PAPER)
            for j in range(4):
                a = k * 2.1 + j * 1.7
                ell(px - amp * (.5 + .22 * math.cos(a)), py - amp * (.10 + .28 * abs(math.sin(a + ph * .01))), 4 + j)(ctx)
                ctx.set_source_rgb(*PAPER)
                ctx.fill()


def under(ctx, t, top=SEA, mid=PRUS, low=DEEP, speed=1.0, y0=0, fish=True):
    """Under water: bokashi blue, flowing printed lines, small ochre fish."""
    bokashi(ctx, ((0, top), (.55, mid), (1, low)), y0, H)
    for i in range(17):
        yy = y0 + 70 + i * 118 + 10 * math.sin(t + i)
        x = (i * 397 - t * speed * (70 + 9 * (i % 5))) % (W + 700) - 500
        L = 210 + 60 * (i % 4)
        brush(ctx, [(x + j * L / 5, yy + 13 * math.sin(j * 1.25 + i + t * 1.5)) for j in range(6)], 9, mix(PALE, mid, .25), .5)
    if fish:
        for i in range(7):
            x = (i * 311 + t * speed * (-95 - 12 * (i % 3))) % (W + 300) - 150
            yy = y0 + 260 + (i * 487) % 1350 + 14 * math.sin(t * 2 + i)
            minnow(ctx, x, yy, .8 + .14 * (i % 3), t + i)


def minnow(ctx, x, y, s, t, col=OCH):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(-s, s)
    w = 8 * math.sin(t * 11)
    cut(ctx, [(-34, 0), (-60, -18 + w), (-54, w * .6), (-60, 18 + w)], mix(col, VERM, .4), 4)
    cut(ctx, [(40, 0), (10, -18), (-38, -3), (-38, 3), (10, 17)], col, 4)
    ell(24, -4, 3.5)(ctx)
    ctx.set_source_rgb(*INK)
    ctx.fill()
    ctx.restore()


def bubbles(ctx, x, y, n, t, spread=60, rise=420, r=15, a=1.0, seed=0):
    rnd = random.Random(seed)
    for i in range(n):
        q = (t * rnd.uniform(.45, .8) + rnd.random()) % 1
        bx = x + rnd.uniform(-spread, spread) + 16 * math.sin(t * 4 + i)
        rr = r * rnd.uniform(.5, 1.3) * (.6 + .5 * q)
        cut(ctx, ell(bx, y - rise * q, rr), PALE, 4, a * min(1, (1 - q) * 3) * min(1, q * 8))
        ell(bx - rr * .3, y - rise * q - rr * .3, rr * .25)(ctx)
        ctx.set_source_rgba(*PAPER, a * (1 - q))
        ctx.fill()


def splash(ctx, x, y, k, s=1.0):
    """Crown of water fingers, k = 0..1."""
    if not 0 < k < 1:
        return
    for i in range(11):
        g = -PI * (.10 + .8 * i / 10)
        r = s * (90 + 330 * math.sin(k * PI * .6)) * (.75 + .25 * math.sin(i * 2.3))
        ex, ey = x + r * math.cos(g), y + r * math.sin(g) + 420 * s * k * k
        brush(ctx, [(x + 40 * s * math.cos(g), y), (x + r * .55 * math.cos(g), y + r * .72 * math.sin(g)), (ex, ey)], 40 * s * (1 - k * .6), PAPER, 1, .3)
        cut(ctx, ell(ex, ey, 17 * s * (1 - .5 * k)), PAPER, 4)


# ------------------------------------------------------------------------------------------------ you
def ik(x0, y0, x1, y1, a, bend):
    d = max(1.0, math.hypot(x1 - x0, y1 - y0))
    if d > 2 * a:
        x1, y1, d = x0 + (x1 - x0) * 2 * a / d, y0 + (y1 - y0) * 2 * a / d, 2 * a
    m = math.sqrt(max(0.0, a * a - d * d / 4))
    return (x0 + x1) / 2 - bend * m * (y1 - y0) / d, (y0 + y1) / 2 + bend * m * (x1 - x0) / d, x1, y1


def you(ctx, x, y, s, t, hands=None, feet=None, face="smile", rot=0.0, look=(0, 0), swim=0.0, sx=1.0, sy=1.0, flip=1, wave=False, diver=False):
    """(x, y) = belly; about 4 * s tall, hands/feet in own units (100 = s). swim = kick speed. diver = the lobster diver
    of 2021 (indigo suit, short hair, tank)."""
    suit, trim = (PRUS, OCH) if diver else (VERM, PAPER)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s / 100 * flip * sx, s / 100 * sy)
    br = 3 * math.sin(t * 4)
    k = math.sin(t * swim) if swim else 0
    feet = feet or ([(-20 + 30 * k, 172), (20 - 30 * k, 172)] if swim else [(-34 + br, 168), (34 - br, 168)])
    hands = hands or [(-96, 4 + 3 * br), (96, 4 - 3 * br)]
    if wave:
        hands = [hands[0], (96 + 18 * math.sin(t * 11), -196)]
    for sd, (fx, fy) in zip((-1, 1), feet):
        kx, ky, fx, fy = ik(sd * 20, 52, fx, fy, 62, -sd)
        g = math.atan2(fy - ky, fx - kx)
        ctx.save()                                                                  # fin
        ctx.translate(fx, fy)
        ctx.rotate(g - PI / 2 + .3 * math.sin(t * (swim or 2) - 1 + (0 if sd < 0 else PI)))
        cut(ctx, [(-15, -12), (15, -12), (36, 84), (16, 76), (0, 92), (-16, 76), (-36, 84)], OCH, 6)
        for q in (-1, 0, 1):
            brush(ctx, [(q * 5, 6), (q * 13, 40), (q * 18, 74)], 5)
        ctx.restore()
        limb(ctx, [(sd * 20, 52), (kx, ky), (fx, fy)], 34, suit)
    if diver:
        cut(ctx, rect(-66, -74, 40, 126, 18), OCH, 6)
    hy = -128 + br
    if not diver:                                                                   # ponytail streams behind
        w = 20 * math.sin(t * 5)
        brush(ctx, [(-8, hy - 44), (-64, hy - 74), (-112, hy - 40 + w * .4), (-138, hy + 20 + w), (-176, hy + 62 - w)], 46, INK, 1, .12)
        brush(ctx, [(-30, hy - 56), (-84, hy - 56), (-120, hy - 8 + w * .7), (-148, hy + 42 + w)], 7, mix(PRUS, PALE, .3))

    def arm(i):
        sd = -1 if i == 0 else 1
        ex, ey, ax, ay = ik(sd * 40, -56, *hands[i], 54, sd)
        limb(ctx, [(sd * 40, -56), (ex, ey), (ax, ay)], 27, suit)
        cut(ctx, ell(ax, ay, 18), SKIN, 5)
    arm(0)
    cut(ctx, [(-46, -72), (0, -82), (46, -72), (42, -10), (38, 58), (0, 70), (-38, 58), (-42, -10)], suit, 7, fade=(0, -60, 0, 130, mix(suit, INK, .45)))
    cut(ctx, [(-40, 14), (0, 22), (40, 14), (40, 32), (0, 40), (-40, 32)], trim, 4)
    brush(ctx, [(0, -78), (3, -40), (0, 12)], 6)
    for i in (-1, 1):
        brush(ctx, [(i * 30, -52), (i * 25, -24), (i * 28, 2)], 5)
    arm(1)
    puff = face == "hold"
    for sd in (-1, 1):
        cut(ctx, ell(sd * 54, hy + 8, 10, 14), SKIN, 5)
    cut(ctx, [(-52, hy - 20), (-36, hy - 54), (0, hy - 62), (36, hy - 54), (52, hy - 20), (54 + 9 * puff, hy + 20), (32, hy + 52), (0, hy + 60), (-32, hy + 52), (-54 - 9 * puff, hy + 20)], SKIN, 7)
    hair = [(-56, hy - 6), (-54, hy - 46), (-24, hy - 74), (22, hy - 74), (54, hy - 46), (56, hy - 6), (44, hy - 30), (16, hy - 42), (-16, hy - 30), (-44, hy - 30)]
    cut(ctx, hair, INK, 3)
    brush(ctx, [(-34, hy - 50), (-6, hy - 64), (26, hy - 58)], 6, mix(PRUS, PALE, .35))
    cut(ctx, rect(-50, hy - 30, 100, 50, 20), OCH, 6)                               # mask
    cut(ctx, rect(-41, hy - 23, 82, 36, 14), mix(PALE, PAPER, .6), 4)
    brush(ctx, [(28, hy - 20), (34, hy - 8), (30, hy + 6)], 7, PAPER)
    big = {"wow": 1.25, "scared": 1.2}.get(face, 1.0)
    blink = (t % 2.7) < .12 and face not in ("wow", "scared")
    for sd in (-1, 1):
        ex, ey = sd * 19 + 2 * look[0], hy - 5
        if blink or face == "bliss":
            brush(ctx, [(ex - 11, ey + 2), (ex, ey - 5), (ex + 11, ey + 2)], 6, INK, 1, .3)
        else:
            cut(ctx, ell(ex, ey, 11 * big, 12 * big), (1, 1, .97), 3)
            ell(ex + 5 * look[0], ey + 5 * look[1], 6)(ctx)
            ctx.set_source_rgb(*INK)
            ctx.fill()
    for sd in (-1, 1):
        brush(ctx, [(sd * 8, hy - 36 + (4 if face == "grit" else -2)), (sd * 20, hy - 42), (sd * 36, hy - 37 + (-4 if face == "grit" else 4))], 7, INK if diver else PAPER)
    my = hy + 36
    lip = (.55, .08, .12)
    if face in ("wow", "scared"):
        cut(ctx, ell(0, my + 2, 14, 15 + 2 * math.sin(t * 15)), lip, 4)
    elif face == "grit":
        cut(ctx, rect(-19, my - 7, 38, 15, 5), (1, 1, .97), 4)
        for i in (-1, 0, 1):
            brush(ctx, [(i * 10, my - 6), (i * 10, my), (i * 10, my + 7)], 3)
    elif puff:
        for sd in (-1, 1):
            ell(sd * 38, my - 4, 17 + 2 * math.sin(t * 7), 15)(ctx)
            ctx.set_source_rgba(*VERM, .42)
            ctx.fill()
        brush(ctx, [(-9, my + 5), (0, my), (9, my + 5)], 7, INK, 1, .4)
    else:
        cut(ctx, [(-19, my - 7), (0, my - 3), (19, my - 7), (11, my + 9), (0, my + 13), (-11, my + 9)], lip, 4)
    ctx.restore()


# ------------------------------------------------------------------------------------------------ whales (facing right, 1000 units long)
def rotp(p, c, a):
    dx, dy = p[0] - c[0], p[1] - c[1]
    return c[0] + dx * math.cos(a) - dy * math.sin(a), c[1] + dx * math.sin(a) + dy * math.cos(a)


def _swimmer(t, beat, amp):
    def b(p):
        q = max(0.0, (430 - p[0]) / 1000)
        return p[0], p[1] + amp * q * q * math.sin(t * beat + p[0] / 260)
    return b


def flukes(ctx, b, t, beat, col, x=-500, s=1.0):
    k = math.cos(t * beat + x / 260)
    for sd in (1, -1):
        h = sd * s * (62 + 46 * k * sd)
        cut(ctx, [b(p) for p in ((x + 30, 0), (x - 20, h * .5), (x - 96, h * 1.5), (x - 128, h * 1.62), (x - 100, h * .7), (x - 62, 4))], col, 7)


def humpback(ctx, x, y, s, t, mouth=0.0, rot=0.0, flip=1, beat=3.0, eye=(0, 0), mirror=1):
    """Long white flippers, knobs on the head, grooved throat. mouth 0..1."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s * flip, s * mirror)
    b = _swimmer(t, beat, 90)
    top, bel = PRUS, mix(PAPER, PALE, .35)
    hg = (170, 10)
    up, dn = -.30 * mouth, .62 * mouth
    flukes(ctx, b, t, beat, top)
    cut(ctx, [b(p) for p in ((60, 74), (20, 130), (-70, 218), (-150, 262 + 20 * math.sin(t * beat)), (-160, 236), (-96, 158), (-40, 84))], mix(bel, PALE, .4), 6)   # far flipper
    body = [(210, -116), (60, -128), (-90, -116), (-160, -112), (-205, -140), (-236, -98), (-380, -50), (-510, -16), (-510, 18), (-360, 44), (-180, 86), (20, 124), (170, 132), (230, 60), (230, -40)]
    cut(ctx, [b(p) for p in body], top, 9, fade=(0, -120, 0, 120, SEA))
    if mouth > .03:                                                                  # inside of the mouth
        a, c = rotp((470, 0), hg, up), rotp((486, 24), hg, dn)
        cut(ctx, [hg, rotp((330, -14), hg, up), a, ((a[0] + c[0]) / 2 - 90 * mouth, (a[1] + c[1]) / 2), c, rotp((330, 40), hg, dn)], MEAT, 6, fade=(480, 0, 200, 0, WINE))
        for i in range(10):                                                          # baleen hangs from the upper jaw
            bx = 220 + i * 25
            brush(ctx, [rotp((bx, -8), hg, up), rotp((bx - 4, 20), hg, up), rotp((bx - 10, 30 + 56 * mouth), hg, up)], 15, OCH, 1, .3)
    low = [(140, 10), (260, 26), (400, 16), (496, 4), (486, 60), (400, 112 + 40 * mouth), (260, 142 + 50 * mouth), (120, 138)]
    lp = [rotp(p, hg, dn) for p in low]
    cut(ctx, lp, bel, 9)
    ctx.save()
    trace(ctx, lp)
    ctx.clip()
    for i in range(7):                                                               # throat grooves
        o = 30 + i * 17
        brush(ctx, [rotp(p, hg, dn) for p in ((480, o * .55 + 4), (380, o), (260, o + 14), (110, o + 16))], 6, PRUS)
    ctx.restore()
    for i in range(5):
        brush(ctx, [b(p) for p in ((150, 74 + i * 12), (40, 78 + i * 11), (-90, 72 + i * 7), (-190, 62 + i * 4))], 5, bel, .8)
    uj = [rotp(p, hg, up) for p in ((130, -118), (260, -104), (400, -58), (496, -8), (470, 12), (330, 14), (190, 26), (130, 10))]
    cut(ctx, uj, top, 9, fade=(300, -110, 300, 40, SEA))
    cut(ctx, [b(p) for p in ((140, -112), (190, -112), (210, -50), (196, 20), (140, 20))], mix(top, SEA, .35), 0)
    for i, (kx, ky) in enumerate(((270, -76), (320, -66), (370, -48), (420, -28), (300, -40), (350, -24), (400, -8))):
        cut(ctx, ell(*rotp((kx, ky), hg, up), 9 - i % 3), mix(SEA, PALE, .3), 3)
    cut(ctx, ell(176, -6, 19, 16), PAPER, 5)
    ell(181 + 4 * eye[0], -5 + 4 * eye[1], 9)(ctx)
    ctx.set_source_rgb(*INK)
    ctx.fill()
    brush(ctx, [(146, -24), (174, -34), (206, -20)], 7)
    fl = 26 * math.sin(t * beat * .8)
    cut(ctx, [b(p) for p in ((110, 70), (70, 150), (-20, 250 + fl), (-96, 318 + fl), (-120, 300 + fl), (-76, 220 + fl * .6), (-10, 120), (20, 62))], bel, 8)   # near flipper
    for i in range(4):
        cut(ctx, ell(*b((62 - 38 * i, 176 + 40 * i + fl * .3 * i)), 8), mix(bel, PALE, .5), 3)
    ctx.restore()


def sperm(ctx, x, y, s, t, mouth=0.0, rot=0.0, flip=1, beat=3.0, eye=(0, 0), happy=False, mirror=1):
    """Square giant head (a third of the whale), thin lower jaw with teeth, wrinkled back."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s * flip, s * mirror)
    b = _swimmer(t, beat, 90)
    top, lt = mix(PRUS, INK, .25), mix(SEA, PRUS, .25)
    hg, dn = (196, 96), .55 * mouth
    flukes(ctx, b, t, beat, top, s=1.1)
    if mouth > .03:
        c = rotp((420, 96), hg, dn)
        cut(ctx, [(190, 84), (420, 78), c, rotp((300, 110), hg, dn)], MEAT, 5, fade=(430, 0, 200, 0, WINE))
    jaw = [rotp(p, hg, dn) for p in ((180, 84), (300, 92), (410, 88), (440, 98), (410, 116), (300, 126), (180, 130))]
    cut(ctx, jaw, mix(PAPER, ROSE, .35), 7)
    for i in range(8):
        tx = 240 + i * 24
        cut(ctx, [rotp(p, hg, dn) for p in ((tx - 7, 92), (tx, 92 - 26 * min(1, .25 + mouth)), (tx + 7, 92))], PAPER, 3)
    body = [(486, -110), (360, -150), (180, -146), (20, -132), (-130, -116), (-196, -130), (-246, -92), (-300, -84), (-340, -60), (-510, -18), (-510, 20), (-330, 54), (-120, 100), (60, 134), (190, 124), (230, 86), (430, 82), (496, 40), (506, -50)]
    cut(ctx, [b(p) for p in body], top, 10, fade=(0, -140, 0, 130, lt))
    for i in range(9):                                                               # prune-like wrinkles
        xx = 60 - i * 46
        brush(ctx, [b(p) for p in ((xx, -70 + i * 3), (xx - 46, -62 + i * 4), (xx - 84, -74 + i * 5))], 6, PALE, .6)
        brush(ctx, [b(p) for p in ((xx - 10, -12 + i * 2), (xx - 50, -4 + i * 2), (xx - 92, -14 + i * 2))], 6, PALE, .55)
    for i in range(3):                                                               # squid scars on the head
        ell(330 + 48 * i, -84 + 22 * (i % 2), 15, 13)(ctx)
        ctx.set_source_rgba(*PALE, .75)
        ctx.set_line_width(4)
        ctx.stroke()
    brush(ctx, [(216, 78), (330, 74), (440, 76), (488, 50)], 8, INK)
    cut(ctx, ell(206, 42, 19, 16), PAPER, 5)
    if happy:
        ell(206, 42, 20, 17)(ctx)
        ctx.set_source_rgb(*lt)
        ctx.fill()
        brush(ctx, [(186, 46), (206, 32), (226, 46)], 9, INK, 1, .3)
    else:
        ell(211 + 5 * eye[0], 43 + 4 * eye[1], 9)(ctx)
        ctx.set_source_rgb(*INK)
        ctx.fill()
        brush(ctx, [(178, 26), (206, 14), (238, 26)], 8)
    fl = 16 * math.sin(t * beat)
    cut(ctx, [b(p) for p in ((120, 80), (100, 150 + fl), (40, 206 + fl), (4, 196 + fl), (14, 140), (50, 84))], top, 7)
    ctx.restore()


def squid(ctx, x, y, s, t, rot=0.0, scared=1.0):
    """Giant squid swimming to the right (arms trail to the left)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    for i in range(8):
        o = (i - 3.5) * 13
        L = 250 if i in (0, 7) else 170
        brush(ctx, [(-60, o * .7), (-60 - L * .35, o * 1.5 + 18 * math.sin(t * 7 + i)), (-60 - L * .7, o * 1.9 + 28 * math.sin(t * 7 + i - 1)), (-60 - L, o * 2.1 + 34 * math.sin(t * 7 + i - 2))], 25, INK, 1, .4)
        brush(ctx, [(-60, o * .7), (-60 - L * .35, o * 1.5 + 18 * math.sin(t * 7 + i)), (-60 - L * .7, o * 1.9 + 28 * math.sin(t * 7 + i - 1)), (-58 - L, o * 2.1 + 34 * math.sin(t * 7 + i - 2))], 17, mix(VERM, ROSE, .35), 1, .2)
    f = 14 * math.sin(t * 9)
    for sd in (-1, 1):
        cut(ctx, [(190, sd * 8), (130, sd * (70 + f)), (90, sd * 30)], mix(VERM, ROSE, .2), 6)
    cut(ctx, [(216, 0), (150, -36), (30, -48), (-20, -40), (-20, 40), (30, 48), (150, 36)], VERM, 7, fade=(0, -50, 0, 60, mix(VERM, WINE, .5)))
    cut(ctx, [(-10, -36), (-60, -38), (-76, 0), (-60, 38), (-10, 36)], mix(VERM, ROSE, .3), 6)
    cut(ctx, ell(-42, -6, 24, 24), PAPER, 5)
    ell(-48, -6 + 3 * math.sin(t * 9), 10)(ctx)
    ctx.set_source_rgb(*INK)
    ctx.fill()
    for i in range(5):
        ell(30 + i * 30, 10 * math.sin(i * 2), 7)(ctx)
        ctx.set_source_rgba(*PAPER, .5)
        ctx.fill()
    ctx.restore()


def flesh(ctx, t, a=MEAT, b=WINE, n=13):
    """Living wall: rows of soft folds that breathe."""
    bokashi(ctx, ((0, a), (1, b)))
    for i in range(n):
        y = i * H / (n - 1) + 16 * math.sin(t * 2 + i)
        pts = [(-80 + j * 210, y + 34 * math.sin(j * 1.3 + i * .9 + t * 1.4)) for j in range(7)]
        brush(ctx, pts, 46, mix(a, ROSE, .30), .55)
        brush(ctx, [(p[0], p[1] + 24) for p in pts], 11, INK, .8)


def kelp(ctx, x, y, h, t, col=MOSS):
    pts = [(x + 34 * (j / 6) * math.sin(t * 1.5 + j * .8 + x), y - h * j / 6) for j in range(7)]
    for j in range(1, 7):
        sd = 1 if j % 2 else -1
        px, py = pts[j]
        cut(ctx, [(px, py), (px + sd * 40, py - 34), (px + sd * 76, py - 30), (px + sd * 40, py - 4)], col, 4)
    brush(ctx, pts, 18, mix(col, INK, .4), 1, .4)


def printed(fn):
    def g(ctx, u, t, line):
        ctx.save()
        fn(ctx, u, t, line)
        ctx.restore()
        ctx.new_path()
        grain(ctx)
    g.__name__ = fn.__name__
    g.__doc__ = fn.__doc__
    g.__wrapped__ = fn
    return g


# ------------------------------------------------------------------------------------------------ scenes
def jaws(ctx, x, y, o, t, s=1.0):
    """A whale's open mouth seen from above the throat, coming up from below: two huge lips, baleen, dark throat."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    w = 130 + 245 * o
    cut(ctx, [(-w, -80), (0, -30 - 60 * o), (w, -80), (w * 1.02, 500), (0, 900), (-w * 1.02, 500)], MEAT, 8, fade=(0, -60, 0, 560, WINE))
    cut(ctx, ell(0, 430, 130 * (.5 + .5 * o), 190), INK, 0)
    for i in range(4):
        brush(ctx, [(-w * .8, 130 + i * 90), (0, 210 + i * 78 + 14 * math.sin(t * 4 + i)), (w * .8, 130 + i * 90)], 14, INK, .7)
    for sd in (-1, 1):
        for i in range(9):
            bx, by = sd * (w - 6), -40 + i * 62
            brush(ctx, [(bx, by), (bx - sd * 60, by + 20), (bx - sd * (100 + 26 * o), by + 58 + 5 * math.sin(t * 6 + i))], 32, OCH, 1, .3)
        lip = [(sd * (w - 24), -150), (sd * (w + 24), -214), (sd * (w + 108), -120), (sd * (w + 190), 200), (sd * (w + 230), 700), (sd * (w + 200), 1300), (sd * (w - 30), 1300), (sd * (w + 6), 600), (sd * (w - 4), 200)]
        cut(ctx, lip, PRUS if sd < 0 else mix(PAPER, PALE, .35), 10, fade=(sd * w, 0, sd * (w + 220), 0, SEA if sd < 0 else PALE))
        for i in range(6):
            if sd < 0:
                cut(ctx, ell(-(w + 62 + 13 * i), -90 + i * 92, 18), mix(SEA, PALE, .35), 4)
            else:
                brush(ctx, [(w + 40 + i * 26, -130 + i * 26), (w + 74 + i * 26, 260), (w + 84 + i * 26, 1200)], 10, PRUS)
    ctx.restore()


@scene
@printed
def sh6_hook(ctx, u, t, line):
    """You float in the blue, cheeks full of air. Something huge opens below you; the giant mouth rises around you."""
    k0, k1, k2, k3 = cue(line, "giant", .2), cue(line, "opened", .4), cue(line, "right", .6), cue(line, "swallow", .8)
    o = seg(u, k1 - .04, k1 + .12)
    rise = seg(u, k0 - .1, k3)
    sh = 7 * o * math.sin(t * 31)
    cam(ctx, W / 2 + sh, H / 2 + sh * .6, 1.0 + .06 * math.sin(t * .9) * .4 + .10 * seg(u, k3 - .05, 1))
    under(ctx, t, PALE, SEA, DEEP, 1.0 + 2 * o)
    for i in range(5):                                                               # light from above
        brush(ctx, [(200 + i * 190, -60), (170 + i * 190 + 30 * math.sin(t + i), 340), (110 + i * 190, 820)], 60, PAPER, .22)
    x, y = 540 + 30 * math.sin(t * 1.7), 760 + 16 * math.sin(t * 2.3)
    r = lerp(.25, 1, rise)                                                           # the shadow before the mouth
    ell(540, lerp(1700, 1380, rise), 760 * r, 420 * r)(ctx)
    ctx.set_source_rgba(*INK, .55)
    ctx.fill()
    close = seg(u, k3 + .06, 1.0)
    my = lerp(1700, 1010, seg(u, -.04, k1)) - 110 * close
    jaws(ctx, 540, my, o * (1 - .30 * close), t, 1.0)
    if u < k0 - .03:
        you(ctx, x, y, 170, t, face="hold", look=(math.sin(t * 3) * .5, .1), swim=6, hands=[(-110, -20 + 16 * math.sin(t * 5)), (110, -20 - 16 * math.sin(t * 5))])
        bubbles(ctx, x + 40, y - 300, 5, t, 50, 300, 16)
    if o > .2:                                                                       # the water is sucked towards the throat
        for i in range(10):
            q = (t * 1.3 + i * .31) % 1
            g = -PI * (.04 + .92 * (i * 7 % 10) / 9)
            a, b = 720 * (1 - q) + 150, 720 * (1 - q) + 330
            ox, oy = 540, my + 420
            brush(ctx, [(ox + b * math.cos(g), oy + b * math.sin(g)), (ox + (a + b) / 2 * math.cos(g + .10), oy + (a + b) / 2 * math.sin(g + .10)), (ox + a * math.cos(g + .24), oy + a * math.sin(g + .24))], 15, PAPER, .75 * o * math.sin(q * PI))
    if u >= k0 - .03:
        f = "hold" if u < k1 else "scared"
        you(ctx, x, y + 60 * o + 90 * seg(u, k2, 1), 170, t, face=f, look=(0, 1) if u < k2 + .1 else (0, 0), swim=6 + 10 * o, rot=.10 * math.sin(t * 9) * o,
            hands=[(-116, -30 + 50 * math.sin(t * 14) * o), (116, -30 - 50 * math.sin(t * 14) * o)] if u < k3 else [(-74, -140), (74, -140)])
    bubbles(ctx, 540, 1750, 14, t * 1.5, 480, 1300, 24, o, 3)
    if u < k1 - .03:
        plate(ctx, "HOLD YOUR BREATH!", W / 2, 240, 118, seg(u, -.06, .05), True, rot=-.02)
    elif u < k3 - .05:
        if u < k2 - .06:
            plate(ctx, "UH OH...", W / 2, 240, 150, pop(u, k1), rot=.02)
        else:
            plate(ctx, "RIGHT UNDER YOU!", W / 2, 240, 122, pop(u, k2 - .04, .05), True, rot=-.02)
    else:
        plate(ctx, "COULD IT", W / 2, 225, 120, pop(u, k3 - .04), rot=-.01)
        plate(ctx, "SWALLOW YOU?", W / 2, 385, 150, pop(u, k3), True, rot=.015)


@scene
@printed
def sh6_fist(ctx, u, t, line):
    """Humpback glides in and opens wide (ten feet); cut inside the mouth: the throat is a hole as small as your fist."""
    k0, k1, k2, k3 = cue(line, "relax", .15), cue(line, "ten", .35), cue(line, "throat", .6), cue(line, "fist", .85)
    if u < k2 - .05:
        cam(ctx, W / 2, H / 2, 1.0 + .05 * u)
        under(ctx, t, PALE, SEA, PRUS, 1.6)
        for i in range(3):
            kelp(ctx, (60, 960, 1030)[i], 1990, (760, 620, 900)[i], t + i)
        m = seg(u, k1 - .09, k1 + .02)
        hx = lerp(-320, 420, seg(u, -.12, k0 + .06)) + 18 * math.sin(t)
        humpback(ctx, hx, 900 + 18 * math.sin(t * 1.6), 1.06, t, m, rot=-.04 + .03 * math.sin(t * 1.3), eye=(1, 0))
        you(ctx, 690 + 10 * math.sin(t * 2), 1440, 120, t, face="wow" if u < k0 or m > .3 else "smile", look=(-.9, -.8), swim=7, flip=-1,
            hands=[(-96, -10), (96, -10)] if m < .3 else [(-70, -130), (70, -130)])
        bubbles(ctx, 715, 1230, 5, t, 30, 360, 14)
        if m > .05:                                                                  # measure: 10 feet
            yy0, yy1 = 900 - 130 * m, 900 + 330 * m
            for c, w in ((INK, 18), (VERM, 10)):
                ctx.set_source_rgb(*c)
                ctx.set_line_width(w)
                for p in (((985, yy0), (985, yy1)), ((950, yy0), (1020, yy0)), ((950, yy1), (1020, yy1))):
                    ctx.move_to(*p[0])
                    ctx.line_to(*p[1])
                ctx.stroke()
        if u < k1 - .05:
            plate(ctx, "HUMPBACK? RELAX!", W / 2, 240, 116, seg(u, k0 - .16, k0), rot=-.02)
        else:
            plate(ctx, "MOUTH: 10 FEET", W / 2, 240, 128, pop(u, k1, .05), True, rot=.015)
        return
    z = lerp(1.0, 1.42, seg(u, k3 - .10, k3 + .08))
    ctx.save()
    cam(ctx, lerp(540, 590, seg(u, k3 - .1, k3 + .08)), lerp(960, 905, seg(u, k3 - .1, k3 + .08)), z)
    bokashi(ctx, ((0, WINE), (.5, MEAT), (1, WINE)))
    for i in range(7):                                                               # ribs of the palate towards the throat
        q = 1 - i / 7
        cut(ctx, ell(620, 880, 120 + 760 * q, 110 + 980 * q), mix(WINE, ROSE, .25 + .09 * i + .03 * math.sin(t * 3 + i)), 7)
    for sd in (-1, 1):                                                               # baleen curtain
        for i in range(11):
            bx = 540 + sd * (190 + 40 * i)
            L = 330 + 58 * i
            brush(ctx, [(bx, -60), (bx + 8 * math.sin(t * 3 + i), L * .5), (bx - sd * 18 + 14 * math.sin(t * 3 + i), L)], 46, INK, 1, .5)
            brush(ctx, [(bx, -60), (bx + 8 * math.sin(t * 3 + i), L * .5), (bx - sd * 18 + 14 * math.sin(t * 3 + i), L - 6)], 36, mix(OCH, INK, .12 * (i % 3)), 1, .4)
    tg = 12 * math.sin(t * 2.6)
    cut(ctx, [(-120, 1500 + tg), (220, 1270 + tg), (560, 1200 + tg), (900, 1280 + tg), (1220, 1480 + tg), (1220, 2200), (-120, 2200)], ROSE, 9, fade=(0, 1200, 0, 1900, MEAT))
    brush(ctx, [(560, 1230 + tg), (545, 1480), (560, 1900)], 20, WINE, .7)
    push = .5 + .5 * math.sin(t * 9)
    hr = 47 + 2 * math.sin(t * 5)
    cut(ctx, ell(740, 860, hr + 34, hr + 32), ROSE, 7)
    cut(ctx, ell(740, 860, hr, hr), INK, 0)
    fit = seg(u, k3 - .08, k3)
    hx = lerp(52, 78, max(fit, push * .4))
    you(ctx, 460, 1010 + tg * .5, 215, t, face="grit" if u < k3 else "wow", look=(1, -.1), feet=[(-44, 164), (40, 168)], rot=.05 * push,
        hands=[(-84, 10), (hx + 52, -72)])
    ctx.restore()
    if u > k3 - .03:
        ell(0, 0, 1)
        g = pop(u, k3, .06)
        for i in range(10):
            a = i * TAU / 10 + t * .6
            cx, cy = W / 2 + (740 - 590) * z, H / 2 + (860 - 905) * z
            brush(ctx, [(cx + 122 * math.cos(a), cy + 122 * math.sin(a)), (cx + 150 * math.cos(a), cy + 150 * math.sin(a)), (cx + (150 + 56 * g) * math.cos(a), cy + (150 + 56 * g) * math.sin(a))], 15, PAPER)
    if u < k3 - .05:
        plate(ctx, "BUT THE THROAT...", W / 2, 240, 118, pop(u, k2 - .03), rot=-.015)
    else:
        plate(ctx, "FIST SIZE!", W / 2, 240, 170, pop(u, k3 - .03, .06), True, rot=.02)


@scene
@printed
def sh6_capecod(ctx, u, t, line):
    """Cape Cod in cross-section: diver over the sand, the humpback sweeps him up, the clock runs, he is spat into the sky."""
    k0, k1, k2, k3 = cue(line, "lobster", .25), cue(line, "scooped", .5), cue(line, "thirty", .65), cue(line, "spat", .88)
    sy = 700
    bokashi(ctx, ((0, PAPER), (.55, mix(PAPER, ROSE, .5)), (1, ROSE)), 0, sy)
    redsun(ctx, 250, 560, 105)
    clouds(ctx, t, 470, mix(PAPER, PALE, .5), .9, 3)
    cut(ctx, [(560, 740), (680, 640), (830, 610), (980, 625), (1150, 600), (1200, 760)], mix(OCH, PAPER, .45), 7)
    for i in range(9):
        brush(ctx, [(640 + i * 52, 660 - 6 * (i % 3)), (648 + i * 52, 630), (668 + i * 52 + 5 * math.sin(t * 2 + i), 606 - 5 * (i % 3))], 9, MOSS)
    cut(ctx, [(930, 625), (942, 450), (994, 450), (1006, 625)], PAPER, 6)            # lighthouse
    cut(ctx, rect(938, 498, 60, 32, 2), VERM, 4)
    cut(ctx, rect(934, 560, 68, 32, 2), VERM, 4)
    cut(ctx, rect(944, 412, 48, 38, 4), OCH if int(t * 2) % 2 else PAPER, 5)
    cut(ctx, [(934, 414), (968, 380), (1002, 414)], INK, 3)
    swell(ctx, sy, 46, 420, t * 90, SEA, True, 2)
    bb = 12 * math.sin(t * 2.2)
    ctx.save()                                                                       # boat
    ctx.translate(770, sy - 14 + bb)
    ctx.rotate(.04 * math.sin(t * 2.2 + 1))
    cut(ctx, rect(-40, -104, 96, 74, 6), PAPER, 6)
    cut(ctx, rect(-26, -92, 34, 30, 4), PALE, 4)
    cut(ctx, [(-160, -36), (0, -28), (170, -46), (130, 34), (-120, 34)], VERM, 7)
    brush(ctx, [(-148, -10), (0, -4), (156, -18)], 9, PAPER)
    ctx.restore()

    def sea(c):                                                                      # water in front
        c.move_to(-60, H + 60)
        for j in range(0, 29):
            c.line_to(-60 + j * 44, sy + 56 + 11 * math.sin(j * .8 + t * 3))
        c.line_to(W + 180, H + 60)
        c.close_path()
    cut(ctx, sea, SEA, 7, fade=(0, sy, 0, 1700, PRUS))
    ctx.save()
    sea(ctx)
    ctx.clip()
    for i in range(9):
        x = (i * 397 - t * (70 + 9 * (i % 5))) % (W + 700) - 500
        yy = sy + 150 + i * 92
        brush(ctx, [(x + j * 50, yy + 12 * math.sin(j * 1.25 + i + t * 1.5)) for j in range(6)], 9, PALE, .5)
    ctx.restore()
    cut(ctx, [(-90, 1720), (200, 1660), (560, 1700), (860, 1650), (1180, 1690), (1180, 2100), (-90, 2100)], mix(OCH, PAPER, .25), 8, fade=(0, 1650, 0, 1920, OCH))
    for i, kx in enumerate((70, 1000)):
        kelp(ctx, kx, 1730, 480 + 90 * i, t + i)
    for i in range(2):                                                               # lobsters
        lx, ly = (700, 850)[i] + 16 * math.sin(t * 2 + i), (1640, 1700)[i]
        for sd in (-1, 1):
            cut(ctx, [(lx - 34, ly + sd * 8), (lx - 78, ly + sd * 30), (lx - 98, ly + sd * (20 + 7 * math.sin(t * 9))), (lx - 70, ly + sd * 12)], VERM, 4)
            for j in range(3):
                brush(ctx, [(lx - 10 + j * 18, ly), (lx - 14 + j * 18, ly + 24), (lx - 22 + j * 18 + 5 * math.sin(t * 12 + j), ly + 34)], 6, WINE)
        cut(ctx, [(lx - 46, ly), (lx, ly - 20), (lx + 56, ly - 8), (lx + 78, ly - 18), (lx + 78, ly + 18), (lx + 56, ly + 8), (lx, ly + 20)], VERM, 5)
    gone = k1 + .05
    a = seg(u, k0 - .1, gone)
    if u < k3 - .08:
        q = seg(u, gone, k3 - .08)
        wx, wy = (lerp(-760, 130, a), lerp(1560, 1330, a)) if u < gone else (lerp(130, 330, q), lerp(1330, 1120, q))
        ro = lerp(-.28, -.05, a) if u < gone else lerp(-.05, -.95, q)
        m = seg(u, k1 - .18, k1 - .04) * (1 - seg(u, k1 + .03, k1 + .09))
        if u < gone:
            you(ctx, 560 + 8 * math.sin(t * 2), 1390, 104, t, diver=True, face="smile" if u < k1 - .1 else "scared", look=(-1 if u > k1 - .2 else 1, .5), swim=6, rot=.14 * math.sin(t * 2),
                hands=[(-90, 30), (96, 40)] if u < k1 - .1 else [(-80, -130), (80, -130)])
            bubbles(ctx, 590, 1230, 6, t, 30, 420, 15)
        humpback(ctx, wx, wy, 1.12, t, m, rot=ro, beat=6, eye=(.5, .4))
    else:
        q = seg(u, k3 - .08, k3)
        p = min(1.0, max(0.0, (u - k3) / max(.05, 1 - k3)))
        humpback(ctx, 300, lerp(1180, 900, q) + 60 * p, .95, t, .25 + .75 * seg(u, k3 - .03, k3 + .02), rot=-1.22 + .10 * math.sin(t * 22) * (1 - p), beat=5)
        for sx_ in (130, 560):
            splash(ctx, sx_, sy + 90, .12 + .8 * p, .62)
        dx, dy = lerp(520, 830, p), 600 - 95 * math.sin(p * PI * .85) + 60 * p
        for i in range(8):
            g = max(0.0, p - .035 * (i + 1))
            cut(ctx, ell(lerp(520, 830, g) + 9 * math.sin(i * 3), 600 - 95 * math.sin(g * PI * .85) + 60 * g + 7 * math.cos(i * 5), 17 - i * 1.5), PAPER, 4)
        you(ctx, dx, dy, 92, t, diver=True, face="scared", rot=p * 5.2, hands=[(-90, -130), (90, -120)], feet=[(-70, 150), (70, 150)])
    if u < k1 - .06:
        plate(ctx, "CAPE COD, 2021", W / 2, 235, 124, seg(u, -.06, .04), rot=-.015)
    elif u < k2 - .03:
        plate(ctx, "SCOOPED UP!", W / 2, 235, 150, pop(u, k1 - .03, .06), True, rot=.02)
    elif u < k3 - .03:
        n = int(30 * seg(u, k2 - .02, k2 + .12) + .5)
        plate(ctx, f"{n} SECONDS", W / 2, 235, 150, pop(u, k2 - .02, .05), rot=-.01)
    else:
        plate(ctx, "SPAT OUT!", W / 2, 235, 176, pop(u, k3 - .01, .05), True, rot=-.03)


@scene
@printed
def sh6_sperm(ctx, u, t, line):
    """Deep water. The square-headed giant glides out of the dark, chases a giant squid and sucks it in, arms last."""
    k0, k1, k2, k3 = cue(line, "one", .15), cue(line, "sperm", .4), cue(line, "gulps", .6), cue(line, "whole", .92)
    dz = seg(u, k1 - .03, k1 + .1)
    cam(ctx, W / 2, H / 2, lerp(1.06, 1.0, dz), .012 * math.sin(t * 2))
    under(ctx, t, PRUS, DEEP, mix(DEEP, INK, .4), 2.4, fish=False)
    for i in range(26):                                                              # marine snow
        x = (i * 173 - t * (150 + 9 * (i % 6))) % (W + 80) - 40
        ell(x, (i * 311 + t * 20) % H, 4 + i % 3)(ctx)
        ctx.set_source_rgba(*PALE, .5)
        ctx.fill()
    hx = lerp(-900, 130, seg(u, -.05, k1)) + 16 * math.sin(t * 2)
    gulp = seg(u, k2 - .02, k3 - .03)
    m = seg(u, k2 - .14, k2) * (1 - seg(u, k3 - .05, k3 + .02))
    wy = 930 + 20 * math.sin(t * 1.5)
    qx, qy = 880 + 24 * math.sin(t * 2.4), 1060 + 30 * math.sin(t * 3.1)
    sc = 1.15
    jawx, jawy = hx + 235 * sc, wy + 128 * sc
    if gulp < 1:
        g = gulp * gulp
        x, y = lerp(qx, jawx, g), lerp(qy, jawy, min(1, gulp * 1.6))
        ctx.save()
        if gulp > 0:                                                                 # only what is still outside of the mouth
            ctx.rectangle(hx + 205 * sc, 0, 2400, H)
            ctx.clip()
        # the squid goes in tip first, arms flapping behind
        squid(ctx, x, y, .95 * lerp(1, .62, g), t * (1 + gulp), rot=lerp(-.15, PI + .1, seg(u, k2 - .12, k2 + .03)))
        ctx.restore()
    sperm(ctx, hx, wy, sc, t, m, rot=.02 * math.sin(t * 2), beat=4, eye=(1, .5))
    bulge = seg(u, k3 - .05, 1)
    if 0 < bulge < 1:                                                                # the lump travels down
        bx = lerp(hx + 200, hx - 260, bulge)
        cut(ctx, [(bx - 110, wy + 120 - 40 * bulge), (bx, wy + 200 - 50 * bulge), (bx + 110, wy + 130 - 40 * bulge), (bx, wy + 90)], mix(SEA, PRUS, .4), 7)
    bubbles(ctx, jawx + 120, jawy, int(8 * m) + 2, t * 1.4, 90, 520, 17, 1, 5)
    if u < k1 - .04:
        you(ctx, 850 + 12 * math.sin(t * 2), 1400, 110, t, face="wow", look=(-1, -.8), swim=8, flip=-1)
        plate(ctx, "ONE WHALE COULD", W / 2, 240, 122, seg(u, 0, .09), rot=-.02)
    elif u < k2 - .03:
        you(ctx, lerp(850, 1400, seg(u, k1 - .04, k1 + .10)), 1400, 110, t, face="scared", look=(-1, -.8), swim=18, flip=-1, rot=.9)
        plate(ctx, "SPERM WHALE", W / 2, 240, 152, pop(u, k1 - .02), True, rot=.015)
    else:
        e = seg(u, k2 - .03, k2 + .10)                                               # you peek back in from below
        you(ctx, 760, lerp(2250, 1530, e) + 10 * math.sin(t * 2), 150, t, face="wow" if u < k3 - .05 else "scared", look=(-.7, -1), swim=8, flip=-1,
            hands=[(-90, 0), (90, 0)] if u < k3 - .05 else [(-70, -135), (70, -135)])
        plate(ctx, "GIANT SQUID?", W / 2, 230, 130, pop(u, k2 - .01), rot=-.02)
        plate(ctx, "SWALLOWED WHOLE!", W / 2, 385, 112, pop(u, k3 - .03, .05), True, rot=.01)


@scene
@printed
def sh6_slide(ctx, u, t, line):
    """Down the throat: soft rings rush past, the light of the mouth shrinks away, then only your little lamp is left; air runs out."""
    k0, k1, k2 = cue(line, "slide", .2), cue(line, "pitch", .45), cue(line, "air", .75)
    cx, cy = 540 + 60 * math.sin(t * 1.1), 860 + 50 * math.cos(t * .9)
    bokashi(ctx, ((0, WINE), (1, WINE)))
    n = 11
    off = (t * .55) % 1
    for i in range(n, -1, -1):                                                       # rings fly outwards past you
        q = (i + off) / n
        r = 50 * 34 ** q
        k = int(i - math.floor(t * .55)) % 3
        pts = []
        for j in range(14):
            g = j * TAU / 14
            rr = r * (1 + .07 * math.sin(j * 2.1 + k * 2 + t * 2))
            pts.append((lerp(cx, 540, q) + rr * math.cos(g), lerp(cy, 960, q) + rr * 1.15 * math.sin(g)))
        cut(ctx, pts, mix(WINE, (ROSE, MEAT, mix(MEAT, ROSE, .5))[k], .25 + .75 * q), max(3, 10 * q))
    cut(ctx, ell(cx, cy, 46, 54), INK, 0)
    drk = seg(u, k1 - .06, k1 + .05)
    rot = -.5 + .55 * math.sin(t * 2.1)
    x, y = 540 + 90 * math.sin(t * 2.0), 1010 + 50 * math.sin(t * 2.9)
    s = lerp(220, 190, seg(u, 0, k1))
    for i in range(7):                                                               # speed lines
        g = i * TAU / 7 + .3
        q = (t * 1.5 + i * .37) % 1
        a, b = 300 + 700 * q, 420 + 860 * q
        brush(ctx, [(540 + a * math.cos(g), 960 + a * math.sin(g)), (540 + (a + b) / 2 * math.cos(g), 960 + (a + b) / 2 * math.sin(g)), (540 + b * math.cos(g), 960 + b * math.sin(g))], 16, PAPER, .7 * (1 - drk))
    if drk > 0:                                                                      # darkness with the glow of your lamp
        rg = cairo.RadialGradient(x, y - 60, 190, x, y - 60, 640)
        rg.add_color_stop_rgba(0, *INK, 0)
        rg.add_color_stop_rgba(.55, *INK, .62 * drk)
        rg.add_color_stop_rgba(1, *mix(INK, DEEP, .4), .93 * drk)
        ctx.set_source(rg)
        ctx.paint()
    air = 1 - seg(u, k2 - .12, .97)
    you(ctx, x, y, s, t, face="scared" if u < k1 - .04 else ("wow" if u < k2 - .08 else "hold"), rot=rot, look=(math.sin(t * 4), .2),
        hands=[(-104, -150 + 30 * math.sin(t * 8)), (104, -150 - 30 * math.sin(t * 8))] if u < k2 - .08 else [(-40, -84), (40, -84)], feet=[(-60 + 16 * math.sin(t * 9), 150), (60 + 16 * math.sin(t * 9), 150)])
    if drk > 0:                                                                      # lamp on the mask
        lx, ly = x + 1.78 * s * math.sin(rot), y - 1.78 * s * math.cos(rot)
        for r, al in ((110, .18), (64, .3)):
            ell(lx, ly, r + 6 * math.sin(t * 6))(ctx)
            ctx.set_source_rgba(*OCH, al * drk)
            ctx.fill()
        cut(ctx, ell(lx, ly, 22), mix(OCH, PAPER, .6), 5, drk)
    if u > k2 - .14:                                                                 # air gauge empties
        g = pop(u, k2 - .12)
        gx, gy, gw = 170, 1420, 740
        cut(ctx, rect(gx, gy, gw * g, 96, 20), PAPER, 9)
        if air > .02 and g > .5:
            cut(ctx, rect(gx + 16, gy + 16, max(50, (gw - 32) * air * g), 64, 14), mix(VERM, SEA, air), 4)
        bubbles(ctx, x + 80, y - 240, int(9 * air), t, 60, 420, 20)
    if u < k1 - .05:
        plate(ctx, "DOWN YOU GO!", W / 2, 240, 150, pop(u, k0 - .08), True, rot=-.03)
    elif u < k2 - .05:
        plate(ctx, "PITCH BLACK", W / 2, 240, 156, pop(u, k1 - .02), rot=.02)
    else:
        plate(ctx, "NO AIR!", W / 2, 240, 190, pop(u, k2 - .02, .05), True, rot=-.02)


@scene
@printed
def sh6_mash(ctx, u, t, line):
    """First the map of the whale with four stomachs lighting up; then you stand in number one and thick muscle walls knead you."""
    k0, k1, k2, k3 = cue(line, "one", .2), cue(line, "four", .4), cue(line, "muscle", .65), cue(line, "dough", .9)
    if u < k2 - .12:
        under(ctx, t, SEA, PRUS, DEEP, 1.3)
        q = seg(u, k0, k1 + .1)
        ctx.save()
        cam(ctx, lerp(560, 470, q), lerp(960, 905, q), lerp(1.0, 1.38, q))
        bw = 14 * math.sin(t * 1.6)
        sperm(ctx, 560, 900 + bw, 1.05, t, .05, beat=2.4, eye=(.3, .3))
        cs = ((520, 905, 100, 84), (370, 915, 62, 54), (268, 905, 46, 40), (190, 895, 36, 30))
        way = [(930, 1000), (800, 975), (700, 930), (610, 905)]
        brush(ctx, [(x, y + bw) for x, y in way], 74, INK, 1, .7)
        brush(ctx, [(x, y + bw) for x, y in way], 62, ROSE, 1, .7)
        for i, (sx, sy, rx, ry) in enumerate(cs):
            on = pop(u, k0 - .05) if i == 0 else pop(u, k1 - .08 + .035 * i, .05)
            z = .9 + .14 * on + .04 * math.sin(t * 5 + i)
            cut(ctx, ell(sx, sy + bw, rx * z, ry * z), mix(WINE, VERM if i == 0 else ROSE, .25 + .6 * on), 7)
        yp = seg(u, -.02, k0 + .04) * 2.999                                          # you slide into number one
        j = int(yp)
        g = yp - j
        end = (522, 908)
        pp = way[1:] + [end]
        p0, p1 = pp[j], pp[min(3, j + 1)]
        you(ctx, lerp(p0[0], p1[0], g), lerp(p0[1], p1[1], g) + bw, 33, t, face="wow", rot=-1.4 * (1 - seg(u, k0 - .1, k0 + .06)) + .2 * math.sin(t * 5), hands=[(-90, -120), (90, -120)])
        for i, (sx, sy, rx, ry) in enumerate(cs):
            on = pop(u, k0 - .03, .05) if i == 0 else pop(u, k1 - .08 + .035 * i, .05)
            if on > .05:
                ty = 700 - 18 * (i % 2) * 0 + bw
                brush(ctx, [(sx, ty + 30), (sx + 3, (ty + sy) / 2), (sx, sy + bw - ry * .8)], 9, PAPER, on, .5)
                cut(ctx, ell(sx, ty, 41 * on), VERM if i == 0 else PAPER, 6)
                fs = 66 * on
                font(ctx, fs)
                lab = str(i + 1)
                tw = ctx.text_extents(lab)[4]
                ctx.set_source_rgb(*(PAPER if i == 0 else INK))
                ctx.move_to(sx - tw / 2, ty + fs * .32)
                ctx.show_text(lab)
                note_text(ctx, lab, sx - tw / 2, ty - fs * .33, sx + tw / 2, ty + fs * .33, on)
        ctx.restore()
        if u < k1 - .05:
            plate(ctx, "STOMACH NO. 1", W / 2, 240, 140, seg(u, .0, .10), True, rot=-.015)
        else:
            plate(ctx, "OUT OF FOUR!", W / 2, 240, 150, pop(u, k1 - .03), rot=.02)
        return
    flesh(ctx, t)
    sq = (.5 - .5 * math.cos((u * line["_d"] - (k2 - .12) * line["_d"]) * 5.2)) * seg(u, k2 - .12, k2 + .02)
    sq = max(sq, seg(u, k3 - .10, k3) * (.90 + .10 * math.sin(t * 16)))
    for sd in (-1, 1):                                                               # the muscle walls
        w = lerp(70, 385, sq)
        ex = 540 - sd * 560
        pts = [(ex - sd * 260, -120)] + [(ex + sd * (w * (.62 + .38 * math.sin(PI * j / 8) ** 1.5) + 26 * math.sin(j * 1.7 + t * 2)), -60 + j * 255) for j in range(9)] + [(ex - sd * 260, 2100)]
        cut(ctx, pts, ROSE, 11, fade=(ex + sd * w, 0, ex - sd * 120, 0, MEAT))
        ctx.save()
        trace(ctx, pts)
        ctx.clip()
        for j in range(15):                                                          # muscle fibres
            y = j * 140 - 40
            brush(ctx, [(ex - sd * 40, y - 40), (ex + sd * w * .45, y + 20 * sq), (ex + sd * w * .96, y - 18)], 20, WINE, .8)
            brush(ctx, [(ex - sd * 40, y + 10), (ex + sd * w * .4, y + 60), (ex + sd * w * .86, y + 40)], 13, PAPER, .45)
        ctx.restore()
    fx = lambda i: (i * 260 + 120) % 900 + 90                                        # noqa: E731
    for i in range(3):                                                               # fish and a squid arm get kneaded too
        minnow(ctx, lerp(fx(i), 540, .4 * sq), 1430 + 70 * i, 1.5, t * 2 + i, (OCH, PALE, MOSS)[i])
    you(ctx, 540 + 10 * math.sin(t * 20) * sq, 960 + 30 * sq, 232, t, face="grit" if sq > .35 else "scared", sx=1 - .48 * sq, sy=1 + .16 * sq, rot=.10 * math.sin(t * 2.6),
        hands=[(-120, -90), (120, -90)], feet=[(-44, 160), (44, 160)], look=(math.sin(t * 5), 0))
    if sq > .7:
        for i in range(6):
            a = -PI * (.15 + .14 * i)
            brush(ctx, [(540 + 250 * math.cos(a), 640 + 190 * math.sin(a)), (540 + 290 * math.cos(a), 640 + 220 * math.sin(a)), (540 + 345 * math.cos(a), 640 + 260 * math.sin(a))], 17, OCH)
    if u < k3 - .06:
        plate(ctx, "THICK MUSCLE", W / 2, 240, 146, pop(u, k2 - .06), rot=-.02)
    else:
        plate(ctx, "MASHED LIKE DOUGH!", W / 2, 240, 112, pop(u, k3 - .04, .05), True, rot=.02)


@scene
@printed
def sh6_acid(ctx, u, t, line):
    """Stomach two: a green-gold acid lake rises and fizzes; a fish dives in and comes up as bones; you balance on a squid beak."""
    k0, k1, k2 = cue(line, "two", .15), cue(line, "acid", .4), cue(line, "squid", .85)
    ACID, GOLD = (.74, .76, .20), (.93, .80, .28)
    flesh(ctx, t, mix(MEAT, OCH, .18), WINE)
    for i in range(6):                                                               # drips from the ceiling
        q = (t * .7 + i * .29) % 1
        x = 110 + i * 176
        cut(ctx, [(x - 30, 430), (x, 470 + 40 * math.sin(q * PI)), (x + 30, 430), (x, 380)], ACID, 5)
        cut(ctx, ell(x, 490 + 760 * q * q, 11, 18), ACID, 4)
    cut(ctx, [(-90, -60), (1170, -60), (1170, 430), (900, 470), (640, 420), (360, 465), (120, 420), (-90, 450)], mix(MEAT, WINE, .4), 9)
    lvl = lerp(1600, 1265, seg(u, .0, k1 + .1)) + 8 * math.sin(t * 2)
    x, y = 360 + 26 * math.sin(t * 1.3), lvl - 232
    tl = .11 * math.sin(t * 2.4)
    ctx.save()                                                                       # raft = a squid beak
    ctx.translate(x, lvl - 6 + 10 * math.sin(t * 2.4))
    ctx.rotate(tl)
    cut(ctx, [(-210, -34), (-60, -58), (110, -50), (220, -96), (190, 20), (60, 66), (-120, 50)], mix(INK, OCH, .25), 8)
    brush(ctx, [(-170, -18), (0, -34), (170, -56)], 12, OCH, .6)
    ctx.restore()
    you(ctx, x - 6, y - 60, 158, t, face="scared" if u > k1 - .05 else "wow", look=(.8, .8), rot=tl * .8,
        hands=[(-118, -60 + 60 * math.sin(t * 7)), (118, -60 - 60 * math.sin(t * 7))], feet=[(-46, 128), (46, 128)])
    p = (u - k1 + .02) / max(.05, k2 - k1)                                           # fish in, bones out
    fx = 830
    if p < .35:
        fy = lerp(700, lvl + 60, max(0, p + .35) / .7 if p > -.35 else 0) if p > -.35 else 700 + 20 * math.sin(t * 5)
        minnow(ctx, fx, fy, 2.5, t * 1.5, PALE)
    elif p > .45:
        fy = lvl - 210 * math.sin(min(1.0, (p - .45) / .5) * PI * .62)
        ctx.save()
        ctx.translate(fx, fy)
        ctx.rotate(-.35 + .1 * math.sin(t * 5))
        brush(ctx, [(110, 0), (0, -6), (-120, 4)], 15, INK, 1, .5)
        brush(ctx, [(110, 0), (0, -6), (-120, 4)], 9, PAPER, 1, .5)
        for i in range(6):
            bx, h = 60 - i * 30, 50 - 5 * i
            for w, c in ((15, INK), (9, PAPER)):
                brush(ctx, [(bx + 8, -h), (bx, 0), (bx + 8, h)], w, c, 1, .4)
        cut(ctx, [(70, -38), (120, -24), (150, 4), (116, 26), (70, 30)], PAPER, 6)
        cut(ctx, ell(104, -4, 11), INK, 0)
        cut(ctx, [(-112, 0), (-160, -42), (-146, 2), (-160, 42)], PAPER, 5)
        ctx.restore()

    def pool(c):
        c.move_to(-60, H + 60)
        for j in range(29):
            c.line_to(-60 + j * 44, lvl + 13 * math.sin(j * .9 + t * 3.4))
        c.line_to(W + 180, H + 60)
        c.close_path()
    cut(ctx, pool, GOLD, 9, fade=(0, lvl, 0, 1900, mix(MOSS, ACID, .3)))
    for i in range(5):
        brush(ctx, [(-60 + j * 200, lvl + 52 + i * 58 + 14 * math.sin(j + i * 1.3 + t * 2.4)) for j in range(7)], 12, mix(PAPER, ACID, .35), .6)
    for i in range(22):                                                              # fizz
        q = (t * (.6 + .05 * (i % 5)) + i * .137) % 1
        bx = (i * 197) % 1080
        r = 12 + 5 * (i % 4)
        cut(ctx, ell(bx + 9 * math.sin(t * 5 + i), lerp(1900, lvl - 14, q), r * (.5 + .6 * q)), mix(PAPER, GOLD, .5), 4, min(1, (1 - q) * 6))
    for i in range(4):                                                               # fumes
        q = (t * .4 + i / 4) % 1
        sx = 170 + i * 250
        brush(ctx, [(sx + 24 * math.sin(j * 1.6 + t * 2 + i), lvl - 30 - 260 * q - j * 50) for j in range(5)], 20, mix(PAPER, ACID, .4), .7 * (1 - q))
    if u < k1 - .05:
        plate(ctx, "STOMACH NO. 2", W / 2, 240, 140, seg(u, .0, .12), rot=-.015)
    elif u < k2 - .05:
        plate(ctx, "ACID!", W / 2, 240, 210, pop(u, k1 - .02, .06), True, rot=-.03 + .012 * math.sin(t * 18))
    else:
        plate(ctx, "MELTS A SQUID", W / 2, 240, 140, pop(u, k2 - .04), rot=.02)


@scene
@printed
def sh6_time(ctx, u, t, line):
    """A giant hourglass with you inside on the sand; the guesses DAYS and HOURS are struck out, MINUTES is stamped."""
    k0, k1, k2 = cue(line, "last", .25), cue(line, "guess", .5), cue(line, "minutes", .85)
    bokashi(ctx, ((0, PAPER), (.45, OCH), (1, mix(VERM, OCH, .35))))
    for i in range(24):                                                              # turning rays = time flies
        g = i * TAU / 24 + t * .22
        ctx.move_to(540, 1000)
        ctx.arc(540, 1000, 1500, g, g + TAU / 48)
        ctx.close_path()
        ctx.set_source_rgba(*PAPER, .30)
        ctx.fill()
    clouds(ctx, t * 3, 480, PAPER, .8, 8)
    wob = .035 * math.sin(t * 2.2)
    ctx.save()
    ctx.translate(540, 1020)
    ctx.rotate(wob)
    for sd in (-1, 1):
        cut(ctx, rect(-350, sd * 540 - 40, 700, 80, 18), PRUS, 9)
        cut(ctx, rect(sd * 320 - 20, -510, 40, 1020, 14), SEA, 7)
    glass = [(-262, -500), (262, -500), (270, -300), (150, -110), (34, 0), (150, 110), (270, 300), (262, 500), (-262, 500), (-270, 300), (-150, 110), (-34, 0), (-150, -110), (-270, -300)]
    cut(ctx, glass, mix(PALE, PAPER, .45), 10)
    ctx.save()
    trace(ctx, glass)
    ctx.clip()
    left = 1 - seg(u, .02, .96)
    ty = lerp(-70, -330, left)
    cut(ctx, lambda c: (c.move_to(-300, ty), c.curve_to(-120, ty + 10, -50, ty + 60, 0, ty + 74), c.curve_to(50, ty + 60, 120, ty + 10, 300, ty), c.line_to(300, 10), c.line_to(-300, 10), c.close_path()), OCH, 6)
    for i in range(16):                                                              # falling sand
        q = (t * 2.2 + i / 16) % 1
        ell(7 * math.sin(i * 2.7 + t * 20), 10 + 470 * q, 8)(ctx)
        ctx.set_source_rgb(*mix(OCH, VERM, .25))
        ctx.fill()
    h = lerp(40, 190, 1 - left)
    cut(ctx, [(-330, 530), (-200, 510 - h * .5), (0, 500 - h), (200, 510 - h * .5), (330, 530)], OCH, 6)
    ctx.restore()
    sd = -1
    you(ctx, sd * 30, 330 - h * .55, 96, t, face="hold" if u < k2 - .03 else "scared", look=(.2, -.9), rot=.06 * math.sin(t * 5),
        hands=[(-44, -84), (44, -84)] if u < k1 else [(-96, -60 + 24 * math.sin(t * 13)), (96, -60 - 24 * math.sin(t * 13))])
    for sd in (-1, 1):                                                               # shine on the glass
        brush(ctx, [(-214, sd * 440), (-226, sd * 320), (-150, sd * 170)], 20, PAPER, .9)
    ctx.restore()
    if u < k1 - .05:
        plate(ctx, "HOW LONG?", W / 2, 240, 176, seg(u, 0, .1), True, rot=-.02)
    elif u < k2 - .04:
        plate(ctx, "TAKE A GUESS", W / 2, 240, 150, pop(u, k1 - .02), rot=.015)
    gap = k2 - k1
    if k1 - .02 < u < k2 - .02:
        for i, (s, yy, at) in enumerate((("DAYS?", 720, k1 + .02), ("HOURS?", 1330, k1 + gap * .36))):
            e = pop(u, at, .05)
            plate(ctx, s, W / 2, yy, 150, e, rot=(-.05, .04)[i])
            x = seg(u, at + gap * .30, at + gap * .42)
            if x > 0:
                brush(ctx, [(200, yy + 50), (540, yy - 6), (200 + 680 * max(.05, x), yy + 50 - 104 * x)], 44, VERM, 1, .3)
    if u > k2 - .04:
        e = pop(u, k2 - .01, .05)
        plate(ctx, "JUST", W / 2, 225, 110, e, rot=-.01)
        plate(ctx, "MINUTES!", W / 2, 400, 210, e, True, rot=-.03 + .01 * math.sin(t * 20) * (1 - seg(u, k2, 1)))


def tinywhale(ctx, x, y, s, t, col=PRUS, man=False):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    w = 7 * math.sin(t * 5)
    cut(ctx, [(-56, 0), (-84, -22 + w), (-76, w), (-84, 20 + w)], col, 4)
    cut(ctx, [(62, -24), (20, -34), (-30, -18), (-62, -3), (-62, 5), (-20, 22), (30, 26), (62, 14)], col, 5)
    brush(ctx, [(24, 16), (44, 14), (60, 8)], 5, PAPER)
    ell(20, 2, 5)(ctx)
    ctx.set_source_rgb(*PAPER)
    ctx.fill()
    for j in (-1, 0, 1):
        brush(ctx, [(14, -36), (14 + j * 8, -54), (14 + j * 20, -62 + 5 * abs(j))], 7, PALE)
    ctx.restore()


@scene
@printed
def sh6_never(ctx, u, t, line):
    """A scroll unrolls: real cases 0. Then a sea full of little whales, row after row; only one is red: a billion to one."""
    k0, k1, k2, k3 = cue(line, "good", .05), cue(line, "no", .35), cue(line, "odds", .65), cue(line, "billion", .8)
    if u < k2 - .04:
        bokashi(ctx, ((0, PALE), (.6, PAPER), (1, mix(PAPER, ROSE, .5))))
        redsun(ctx, 800, 520, 120)
        clouds(ctx, t * 2, 420, PAPER, .95, 5)
        swell(ctx, 1560, 90, 560, t * 120, SEA, True, 3)
        o = seg(u, .0, k1 - .02)
        h = lerp(60, 760, o)
        cut(ctx, rect(190, 560, 700, h, 4), PAPER, 8, fade=(0, 560, 0, 560 + h, mix(PAPER, OCH, .25)))
        for yy in (560, 560 + h):
            cut(ctx, rect(150, yy - 32, 780, 64, 30), PRUS, 8)
            for xx in (136, 944):
                cut(ctx, ell(xx, yy, 26, 36), OCH, 6)
        z = pop(u, k1 - .02, .05)
        if z > .02:
            fs = 470 * (2.0 - z)
            font(ctx, fs)
            tw = ctx.text_extents("0")[4]
            ctx.move_to(540 - tw / 2, 1040 + fs * .325)
            ctx.text_path("0")
            ctx.set_source_rgba(*VERM, z)
            ctx.fill()
            note_text(ctx, "0", 540 - tw / 2, 1040 - fs * .33, 540 + tw / 2, 1040 + fs * .33, z)
            for i in range(14):                                                      # confetti petals
                q = min(1.0, max(0.0, (u - k1) * 2.6))
                g = i * TAU / 14
                if 1040 + (200 + 360 * q) * math.sin(g) + 260 * q * q < 850:
                    continue
                cut(ctx, ell(540 + (200 + 420 * q) * math.cos(g), 1040 + (200 + 360 * q) * math.sin(g) + 260 * q * q, 17, 10, t * 5 + i), (OCH, ROSE, SEA)[i % 3], 4, z)
        if o > .55:
            e = pop(u, k0 + .10)
            font(ctx, 74)
            for s, yy in (("PEOPLE EATEN BY", 690), ("SPERM WHALES", 776)):
                tw = ctx.text_extents(s)[4]
                ctx.set_source_rgba(*INK, e)
                ctx.move_to(540 - tw / 2, yy)
                ctx.show_text(s)
                note_text(ctx, s, 540 - tw / 2, yy - 52, 540 + tw / 2, yy + 4, e)
        jump = abs(math.sin(t * 6)) if u > k1 - .02 else 0
        swell(ctx, 1700, 70, 470, -t * 90 + 100, PRUS, True, 2)
        you(ctx, 890 - 8 * math.sin(t), 1440 - 46 * jump, 122, t, face="wow" if u < k1 else "smile", look=(-.9, -.6), hands=[(-90, -150 - 12 * jump), (90, -150 - 12 * jump)] if u > k1 - .02 else None)
        plate(ctx, "GOOD NEWS!", W / 2, 240, 168, seg(u, .0, .08), True, rot=-.02)
        return
    bokashi(ctx, ((0, SEA), (1, PRUS)))
    z = lerp(1.9, 1.0, seg(u, k2 - .06, k3 + .02))
    ctx.save()
    cam(ctx, 540, 965, z)
    for r in range(-1, 11):
        for c in range(-2, 7):
            x = 140 + c * 200 + (r % 2) * 100 + 12 * math.sin(t * 2 + r)
            y = 200 + r * 170 + 8 * math.sin(t * 3 + c)
            one = r == 4 and c == 2
            if not one:
                tinywhale(ctx, x, y, .98, t + r + c, (PALE, mix(PALE, SEA, .35), PAPER)[(r + c) % 3] if False else mix(PALE, SEA, .25 * ((r + c) % 3)))
    x, y = 540, 880
    e = pop(u, k3 - .03, .06)
    for i in range(16):
        g = i * TAU / 16 + t * .5
        brush(ctx, [(x + 130 * math.cos(g), y + 130 * math.sin(g)), (x + 165 * math.cos(g), y + 165 * math.sin(g)), (x + (175 + 50 * e) * math.cos(g), y + (175 + 50 * e) * math.sin(g))], 16, PAPER, e)
    cut(ctx, ell(x, y, 124 * e + 1), OCH, 8, e)
    tinywhale(ctx, x, y, 1.0 + .45 * e + .05 * math.sin(t * 6), t * 1.5, mix(PALE, VERM, e))
    ctx.restore()
    if u < k3 - .05:
        plate(ctx, "THE ODDS?", W / 2, 240, 170, seg(u, k2 - .08, k2 - .01), rot=-.02)
    else:
        plate(ctx, "A BILLION TO ONE", W / 2, 240, 128, pop(u, k3 - .03, .05), True, rot=.015)


@scene
@printed
def sh6_end(ctx, u, t, line):
    """Sunset: the whale leaps in a slow arc behind the waves, you ride the front swell and wave; question, comment, subscribe."""
    k0, k1, k2, kb = cue(line, "swim", .2), cue(line, "whales", .35), cue(line, "comment", .5), cue(line, "subscribe", .72)
    bokashi(ctx, ((0, mix(PALE, SEA, .3)), (.3, PAPER), (.62, ROSE), (1, OCH)), 0, 1150)
    redsun(ctx, 790, 800, 175)
    clouds(ctx, t * 2, 690, mix(PAPER, ROSE, .2), .95, 11)
    swell(ctx, 1070, 62, 500, t * 80, mix(SEA, PALE, .35), True, 2)
    L = line["_d"]
    p = min(1.0, max(0.0, (t + .1) / (L * .62)))                                     # one big leap
    a = lerp(-1.05, .95, p)
    wx, wy = lerp(40, 860, p), 1180 - 470 * math.sin(p * PI) + 330 * max(0, t - L * .62)
    sperm(ctx, wx, wy, .66, t, .12, rot=a, beat=3, happy=True)
    if p < .25:
        splash(ctx, 190, 1120, .1 + p * 3.4, .9)
    if p > .84:
        splash(ctx, 900, 1120, min(.95, (p - .84) * 2.0 + .05 + max(0, t - L * .62) * .5), 1.15)
    swell(ctx, 1230, 88, 640, -t * 130, SEA, True, 3)
    bob = 22 * math.sin(t * 2.6)
    you(ctx, 480 + 24 * math.sin(t * 1.3), 1230 + bob, 138, t, face="smile", wave=True, look=(.3, -.4), rot=.07 * math.sin(t * 2.1), feet=[(-40, 170), (40, 170)])
    swell(ctx, 1385, 80, 720, t * 170 + 150, PRUS, True, 4)
    swell(ctx, 1640, 60, 820, -t * 210, mix(PRUS, DEEP, .5), True, 3)
    plate(ctx, "WOULD YOU SWIM", W / 2, 220, 120, seg(u, -.04, .07), rot=-.01)
    plate(ctx, "WITH WHALES?", W / 2, 375, 146, pop(u, k1 - .03), True, rot=.015)
    plate(ctx, "COMMENT BELOW", W / 2, 540, 82, pop(u, k2 - .02))
    if u > kb - .04:
        ctx.save()
        ctx.translate(W / 2, 1478)
        ctx.scale(1.5, 1.5)
        subscribe_button(ctx, 0, 0, seg(u, kb - .04, 1.0))
        ctx.restore()


@scene
def thumb_sh6(ctx, th):
    """Cover: you over the giant open mouth."""
    t = 1.2
    under(ctx, t, PALE, SEA, DEEP)
    jaws(ctx, 540, 1000, 1.0, t, 1.0)
    you(ctx, 540, 850, 200, t, face="scared", look=(0, 1), hands=[(-118, -140), (118, -140)], feet=[(-60, 150), (60, 150)])
    bubbles(ctx, 540, 1800, 12, t, 460, 1200, 22, 1, 3)
    plate(ctx, "SWALLOWED", W / 2, 225, 168, 1, True, rot=-.02)
    plate(ctx, "BY A WHALE?", W / 2, 400, 150, 1, rot=.015)
    grain(ctx)
