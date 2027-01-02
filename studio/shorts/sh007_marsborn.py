"""Short 007 - What If You Were Born on Mars?
Look: FELT AND STITCH (a hand-sewn baby quilt that came alive). Fuzzy felt pieces with soft shadows, running stitches,
patchwork skies, yarn, wooden and plastic buttons as moons and planets, puffy felt letters sewn on wool strips.
Rust, butterscotch and cream against teal; the sunset turns the quilt blue.
Hero ("you", born on Mars): curly chestnut hair, teal jumpsuit with a mustard star, mustard boots - always (grows up,
same clothes). Grandma: grey bun, round glasses, plum cardigan."""
import math
import random

import cairocffi as cairo
import numpy as np

from ..draw import H, W, lerp, note_text, seg, subscribe_button
from ..scenes import cue, scene

PI, TAU = math.pi, 2 * math.pi
RUST = (0.76, 0.34, 0.21)
BRICK = (0.60, 0.23, 0.17)
BUTTER = (0.94, 0.70, 0.42)
PEACH = (0.97, 0.82, 0.64)
CREAM = (0.98, 0.94, 0.84)
TEAL = (0.10, 0.52, 0.54)
DTEAL = (0.06, 0.34, 0.39)
MUST = (0.95, 0.72, 0.18)
CORAL = (0.95, 0.42, 0.36)
PLUM = (0.47, 0.25, 0.47)
SKY = (0.38, 0.68, 0.88)
BLUE = (0.20, 0.44, 0.74)
NAVY = (0.11, 0.15, 0.33)
LEAF = (0.45, 0.68, 0.34)
SKIN = (0.90, 0.67, 0.50)
HAIR = (0.40, 0.21, 0.13)
DARK = (0.17, 0.11, 0.12)
GREY = (0.80, 0.80, 0.84)


def mix(a, b, k):
    k = min(1.0, max(0.0, k))
    return tuple(lerp(x, y, k) for x, y in zip(a, b))


def dk(c, k=.3):
    return mix(c, DARK, k)


def lt(c, k=.3):
    return mix(c, CREAM, k)


def spring(u, c, d=.10):
    """0 -> 1 with a soft overshoot, starts a hair before the word."""
    x = (u - c + .015) / d
    if x <= 0:
        return 0.001
    return 1 - math.exp(-5.2 * x) * math.cos(6.2 * x) if x < 3 else 1.0


# ------------------------------------------------------------------------------------------------ felt
_TEX = None


def tex():
    """Wool fibres: short curly strokes, light and dark, tiles seamlessly."""
    global _TEX
    if _TEX is None:
        n = 420
        sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, n, n)
        c = cairo.Context(sf)
        rnd = random.Random(7)
        for i in range(5200):
            x, y, g, L = rnd.uniform(0, n), rnd.uniform(0, n), rnd.uniform(0, TAU), rnd.uniform(8, 26)
            b = g + rnd.uniform(-1.5, 1.5)
            c.set_source_rgba(*((1, 1, 1, .085) if i % 2 else (.10, .03, .05, .075)))
            c.set_line_width(rnd.uniform(1.2, 2.6))
            for ox in (-n, 0, n):
                for oy in (-n, 0, n):
                    if -30 < x + ox < n + 30 and -30 < y + oy < n + 30:
                        c.move_to(x + ox, y + oy)
                        c.rel_curve_to(L * .4 * math.cos(g), L * .4 * math.sin(g), L * .7 * math.cos(b), L * .7 * math.sin(b), L * math.cos(b), L * math.sin(b))
                        c.stroke()
        _TEX = cairo.SurfacePattern(sf)
        _TEX.set_extend(cairo.EXTEND_REPEAT)
    return _TEX


def inset(ctx, d):
    """The current path pulled inwards by d -> list of outlines (for the stitches)."""
    subs, cur = [], []
    for kind, p in ctx.copy_path_flat():
        if kind == cairo.PATH_MOVE_TO:
            if len(cur) > 2:
                subs.append(cur)
            cur = [p]
        elif kind == cairo.PATH_LINE_TO:
            cur.append(p)
        elif len(cur) > 2:
            subs.append(cur)
            cur = []
    if len(cur) > 2:
        subs.append(cur)
    out = []
    for s in subs:
        a = np.array(s + [s[0]], float)
        q = np.hypot(*np.diff(a, axis=0).T)
        keep = np.r_[True, q > 1e-6]
        a = a[keep]
        q = np.hypot(*np.diff(a, axis=0).T)
        L = q.sum()
        if L < 8 * d or len(a) < 4:
            continue
        m = int(min(240, max(16, L / 9)))
        at = np.r_[0, np.cumsum(q)]
        w = np.linspace(0, L, m, endpoint=False)
        x, y = np.interp(w, at, a[:, 0]), np.interp(w, at, a[:, 1])
        area = np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)
        tx, ty = np.roll(x, -1) - np.roll(x, 1), np.roll(y, -1) - np.roll(y, 1)
        for _ in range(2):
            tx = tx + .5 * (np.roll(tx, 1) + np.roll(tx, -1))
            ty = ty + .5 * (np.roll(ty, 1) + np.roll(ty, -1))
        n = np.hypot(tx, ty) + 1e-9
        sg = 1 if area > 0 else -1
        out.append(list(zip(x - ty / n * d * sg, y + tx / n * d * sg)))
    return out


def sew(ctx, pts, col, w=5, dash=(17, 12), closed=True, a=1.0):
    """Running stitch along the points: thread with a tiny shadow."""
    ctx.save()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_dash(dash)
    for o, c, al in ((2.5, DARK, .28 * a), (0, col, a)):
        ctx.new_path()
        ctx.move_to(pts[0][0] + o * .5, pts[0][1] + o)
        for p in pts[1:]:
            ctx.line_to(p[0] + o * .5, p[1] + o)
        if closed:
            ctx.close_path()
        ctx.set_source_rgba(*c, al)
        ctx.set_line_width(w)
        ctx.stroke()
    ctx.restore()


def felt(ctx, f, col, st=None, sh=9, ins=15, sw=5, a=1.0, fuzz=True, fade=None):
    """One felt piece: soft shadow, fibres, fuzzy rim, stitches inside the edge. f = points or f(ctx)."""
    fn = f if callable(f) else (lambda c: blob(c, f))
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if sh:
        for k in (1.0, .62, .3):
            ctx.save()
            ctx.translate(sh * .45 * k, sh * k)
            ctx.new_path()
            fn(ctx)
            ctx.restore()
            ctx.set_source_rgba(*DARK, .13 * a)
            ctx.set_line_width(sh * .7 * (1.2 - k))
            ctx.fill_preserve()
            ctx.stroke()
    ctx.new_path()
    fn(ctx)
    if fade:
        lg = cairo.LinearGradient(*fade[:4])
        lg.add_color_stop_rgba(0, *col, a)
        lg.add_color_stop_rgba(1, *fade[4], a)
        ctx.set_source(lg)
    else:
        ctx.set_source_rgba(*col, a)
    if fuzz:
        ctx.fill_preserve()
        ctx.save()
        ctx.set_dash((1, 8))
        ctx.set_line_width(7)
        ctx.stroke_preserve()
        ctx.restore()
        ctx.set_source_rgba(*dk(col, .55), .22 * a)
        ctx.set_line_width(3)
        ctx.stroke_preserve()
    else:
        ctx.fill_preserve()
    ctx.set_source(tex())
    if a > .99:
        ctx.fill_preserve()
    if st:
        for p in inset(ctx, ins):
            sew(ctx, p, st, sw, a=a)
    ctx.new_path()


def blob(ctx, pts, closed=True):
    n = len(pts)
    g = (lambda i: pts[i % n]) if closed else (lambda i: pts[min(n - 1, max(0, i))])
    ctx.move_to(*pts[0])
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
        ctx.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, *p2)
    if closed:
        ctx.close_path()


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


def box(x, y, w, h, r=22):
    def f(c):
        q = min(r, w / 2, h / 2)
        c.new_sub_path()
        c.arc(x + w - q, y + q, q, -PI / 2, 0)
        c.arc(x + w - q, y + h - q, q, 0, PI / 2)
        c.arc(x + q, y + h - q, q, PI / 2, PI)
        c.arc(x + q, y + q, q, PI, 1.5 * PI)
        c.close_path()
    return f


def star(x, y, r, rot=0.0, n=5, q=.5):
    def f(c):
        for i in range(2 * n):
            g = rot - PI / 2 + i * PI / n
            rr = r if i % 2 == 0 else r * q
            (c.move_to if i == 0 else c.line_to)(x + rr * math.cos(g), y + rr * math.sin(g))
        c.close_path()
    return f


def dot(ctx, x, y, r, col, a=1.0):
    ctx.new_path()
    ell(x, y, r)(ctx)
    ctx.set_source_rgba(*col, a)
    ctx.fill()


def yarn(ctx, pts, w, col, sh=6, curve=True):
    """Twisted wool thread."""
    ctx.save()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)

    def p(o=0):
        ctx.new_path()
        q = [(x + o * .5, y + o) for x, y in pts]
        if curve and len(q) > 2:
            blob(ctx, q, False)
        else:
            ctx.move_to(*q[0])
            for z in q[1:]:
                ctx.line_to(*z)
    if sh:
        p(sh)
        ctx.set_source_rgba(*DARK, .25)
        ctx.set_line_width(w)
        ctx.stroke()
    p()
    ctx.set_source_rgb(*col)
    ctx.set_line_width(w)
    ctx.stroke_preserve()
    ctx.set_dash((w * .25, w * .75))
    ctx.set_line_cap(cairo.LINE_CAP_BUTT)
    ctx.set_source_rgba(*dk(col, .4), .45)
    ctx.set_line_width(w * .9)
    ctx.stroke()
    ctx.restore()


def button(ctx, x, y, r, col, rot=0.0, holes=4, thread=CREAM):
    """A sewn-on button."""
    for k in (1, .5):
        dot(ctx, x + 4 * k, y + 9 * k, r, DARK, .16)
    dot(ctx, x, y, r, dk(col, .28))
    dot(ctx, x, y - r * .05, r * .95, col)
    rg = cairo.RadialGradient(x - r * .35, y - r * .45, r * .1, x, y, r)
    rg.add_color_stop_rgba(0, 1, 1, 1, .42)
    rg.add_color_stop_rgba(.6, 1, 1, 1, 0)
    rg.add_color_stop_rgba(1, *DARK, .18)
    ell(x, y, r * .95)(ctx)
    ctx.set_source(rg)
    ctx.fill()
    ell(x, y, r * .70)(ctx)
    ctx.set_source_rgba(*dk(col, .5), .45)
    ctx.set_line_width(r * .05 + 1)
    ctx.stroke()
    hs = [(x + r * .24 * math.cos(rot + PI / 4 + i * TAU / holes), y + r * .24 * math.sin(rot + PI / 4 + i * TAU / holes)) for i in range(holes)]
    for h in hs:
        dot(ctx, *h, r * .11, dk(col, .75))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgb(*thread)
    ctx.set_line_width(r * .09 + 1)
    for i in range(holes // 2):
        ctx.move_to(*hs[i])
        ctx.line_to(*hs[i + holes // 2])
        ctx.stroke()


# ------------------------------------------------------------------------------------------------ patchwork + landscape
def quilt(ctx, pal, size=216, dx=0.0, dy=0.0, seed=1, flip=None, y1=H):
    """Patchwork cloth. pal = colours; flip(i, j) -> (k, pal2) turns single patches over to a second palette."""
    rnd = random.Random(seed)
    i0, j0 = math.floor(dx / size), math.floor(dy / size)
    cols, rows = int(W / size) + 3, int(y1 / size) + 3
    for j in range(j0 - 1, j0 + rows):
        for i in range(i0 - 1, i0 + cols):
            r = random.Random(i * 7919 + j * 104729 + seed)
            x, y = i * size - dx, j * size - dy
            q = (j + .5 - j0) / rows
            n = len(pal)
            c = pal[min(n - 1, max(0, int(q * n + r.uniform(-.55, .55))))]
            c = mix(c, r.choice((CREAM, DARK)), r.uniform(0, .07))
            sx = 1.0
            if flip:
                k, pal2 = flip(i, j, x + size / 2, y + size / 2)
                if k > 0:
                    m = len(pal2)
                    c2 = mix(pal2[min(m - 1, max(0, int(q * m + r.uniform(-.55, .55))))], r.choice((CREAM, DARK)), r.uniform(0, .07))
                    sx = abs(math.cos(k * PI))
                    c = c2 if k > .5 else c
            if sx < .995:
                ctx.rectangle(x, y, size, size)
                ctx.set_source_rgb(*dk(c, .5))
                ctx.fill()
            ctx.rectangle(x + size / 2 * (1 - sx), y - .5, size * sx + 1, size + 1)
            ctx.set_source_rgb(*c)
            ctx.fill()
            if r.random() < .22:                                                     # little printed pattern
                ctx.save()
                ctx.rectangle(x + size / 2 * (1 - sx), y, size * sx, size)
                ctx.clip()
                for a in range(4):
                    for b in range(4):
                        dot(ctx, x + size * (a + .5) / 4, y + size * (b + .5 * (1 + a % 2 * .0)) / 4, 7, lt(c, .35), .8)
                ctx.restore()
    ctx.rectangle(0, 0, W, y1)
    ctx.set_source(tex())
    ctx.fill()
    for i in range(i0 - 1, i0 + cols):                                               # seams
        x = i * size - dx
        for o, c, a, w in ((0, DARK, .22, 6), (3, CREAM, .18, 2)):
            ctx.move_to(x + o, 0)
            ctx.line_to(x + o, y1)
            ctx.set_source_rgba(*c, a)
            ctx.set_line_width(w)
            ctx.stroke()
        sew(ctx, [(x + 14, -(dy % 29)), (x + 14, y1)], CREAM, 4, closed=False, a=.55)
    for j in range(j0 - 1, j0 + rows):
        y = j * size - dy
        ctx.move_to(0, y)
        ctx.line_to(W, y)
        ctx.set_source_rgba(*DARK, .22)
        ctx.set_line_width(6)
        ctx.stroke()
        sew(ctx, [(-(dx % 29), y + 14), (W + 40, y + 14)], CREAM, 4, closed=False, a=.55)


DAY = [mix(BUTTER, RUST, .25), BUTTER, PEACH, PEACH, BUTTER]
NIGHT = [NAVY, mix(NAVY, PLUM, .35), mix(NAVY, BLUE, .4), mix(PLUM, CORAL, .35)]


def hills(ctx, y, amp, L, ph, col, st=None, seed=0, sh=14):
    def f(c):
        c.move_to(-80, H + 120)
        for i in range(0, 33):
            x = -80 + i * 40
            c.line_to(x, y + amp * math.sin((x + ph) / L + seed) + amp * .4 * math.sin((x + ph) / L * 2.3 + seed * 2))
        c.line_to(W + 200, H + 120)
        c.close_path()
    felt(ctx, f, col, None, sh=-sh)
    if st:
        for o in (22, 64, 118):
            sew(ctx, [(x, y + o + amp * math.sin((x + ph) / L + seed) + amp * .4 * math.sin((x + ph) / L * 2.3 + seed * 2)) for x in range(-60 - int(ph % 29), W + 80, 30)], st, 5, closed=False, a=.8 - o * .004)


def rocks(ctx, y, ph, seed=3, n=6, col=BRICK):
    rnd = random.Random(seed)
    for i in range(n):
        x = (rnd.uniform(0, W + 300) - ph) % (W + 300) - 150
        s = rnd.uniform(28, 62)
        felt(ctx, [(x - s, y + 10), (x - s * .7, y - s * .5), (x, y - s * .8), (x + s * .8, y - s * .4), (x + s, y + 12)], mix(col, RUST, rnd.random() * .5), lt(col, .4), 7, 11, 4)


def dome(ctx, x, y, r, t, light=1.0):
    """Mars home: a see-through dome with a tiny garden."""
    def f(c):
        c.new_sub_path()
        c.arc(x, y, r, PI, TAU)
        c.close_path()
    felt(ctx, f, lt(TEAL, .55), CREAM, 10, 16, 5, .86)
    felt(ctx, box(x - r * .22, y - r * .48, r * .44, r * .50, r * .2), mix(DTEAL, MUST, .75 * light), DTEAL, 5, 10, 4)
    for s in (-1, 1):
        for k in range(3):
            g = -PI / 2 + (k - 1) * .6
            felt(ctx, ell(x + s * r * .58 + 26 * math.cos(g), y - 30 + 26 * math.sin(g), 24, 12, g + .08 * math.sin(t * 3 + k)), LEAF, None, 4)
    felt(ctx, box(x - r * 1.08, y - 16, r * 2.16, 38, 18), CREAM, CORAL, 8, 11, 4)


def puff(ctx, x, y, k, s=1.0, col=PEACH):
    """Dust: cotton balls flying apart."""
    if 0 < k < 1:
        for i in range(9):
            g = PI + PI * i / 8
            r = s * (60 + 190 * k ** .6)
            felt(ctx, ell(x + r * math.cos(g), y + r * .34 * math.sin(g) - 30 * k, s * 40 * (1 - k) * (.7 + .3 * math.sin(i * 2)) + 1), col, None, 5)


def stars(ctx, t, n=16, y1=900, seed=5, a=1.0):
    rnd = random.Random(seed)
    for i in range(n):
        x, y = rnd.uniform(40, W - 40), rnd.uniform(140, y1)
        k = .8 + .25 * math.sin(t * 4 + i * 1.9)
        felt(ctx, star(x, y, rnd.uniform(13, 27) * k, .3 * math.sin(t + i)), (MUST, CREAM, PEACH)[i % 3], None, 4, a=a)


# ------------------------------------------------------------------------------------------------ letters
def strip(ctx, s, x, y, size, k=1.0, bg=CREAM, fg=TEAL, st=None, max_w=1000, rot=0.0, btn=True):
    """Title: wool strip with stitches, puffy felt letters, a button on each end. Swings down on a thread."""
    if k <= .03:
        return
    ctx.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    pad = size * (1.15 if btn else .7)
    ctx.set_font_size(size)
    tw = ctx.text_extents(s)[4]
    if tw + pad > max_w:
        size *= max_w / (tw + pad)
        pad = size * (1.15 if btn else .7)
        ctx.set_font_size(size)
        tw = ctx.text_extents(s)[4]
    w, h = tw + pad, size * 1.42
    ctx.save()
    ctx.translate(x, y - (1 - min(1, k)) * 90)
    ctx.rotate(rot + (1 - k) * .22)
    z = lerp(.55, 1, min(1.12, k))
    ctx.scale(z, z)
    felt(ctx, box(-w / 2, -h / 2, w, h, size * .34), bg, st or mix(bg, fg, .55), 12, size * .12, 4.5)
    if btn:
        for sd in (-1, 1):
            button(ctx, sd * (w / 2 - size * .31), 0, size * .145, MUST if bg != MUST else CORAL, .3)
    ctx.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    cx = -tw / 2
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for i, ch in enumerate(s):
        adv = ctx.text_extents(ch)[4]
        if ch != " ":
            for o, c, a, lw in ((size * .055, DARK, .30, .09), (0, fg, 1, .065)):
                ctx.new_path()
                ctx.move_to(cx + o * .4, size * .35 + o)
                ctx.text_path(ch)
                ctx.set_source_rgba(*c, a)
                ctx.set_line_width(size * lw)
                ctx.fill_preserve()
                ctx.stroke()
            ctx.move_to(cx, size * .35)
            ctx.text_path(ch)
            ctx.set_source(tex())
            ctx.fill()
        cx += adv
    note_text(ctx, s, -tw / 2, -size * .38, tw / 2, size * .38, k)
    ctx.restore()
    ctx.new_path()


def label(ctx, s, x, y, size, k=1.0, bg=CREAM, fg=DARK, rot=0.0):
    strip(ctx, s, x, y, size, k, bg, fg, rot=rot, btn=False)


# ------------------------------------------------------------------------------------------------ dolls
def tube(ctx, pts, w, col, st=None):
    ctx.save()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    (x0, y0), (x1, y1), (x2, y2) = pts

    def p(o=0):
        ctx.new_path()
        ctx.move_to(x0 + o * .4, y0 + o)
        ctx.curve_to(lerp(x0, x1, .8) + o * .4, lerp(y0, y1, .8) + o, lerp(x2, x1, .8) + o * .4, lerp(y2, y1, .8) + o, x2 + o * .4, y2 + o)
    for o, c, a, ww in ((6, DARK, .22, w), (0, dk(col, .25), 1, w + 3), (0, col, 1, w)):
        p(o)
        ctx.set_source_rgba(*c, a)
        ctx.set_line_width(ww)
        ctx.stroke()
    p()
    ctx.set_source(tex())
    ctx.set_line_width(w)
    ctx.stroke()
    if st:
        p()
        ctx.set_dash((9, 9))
        ctx.set_line_width(3.2)
        ctx.set_source_rgb(*st)
        ctx.stroke()
    ctx.restore()


def joint(x0, y0, x1, y1, a, bend):
    d = max(1.0, math.hypot(x1 - x0, y1 - y0))
    if d > 2 * a:
        x1, y1, d = x0 + (x1 - x0) * 2 * a / d, y0 + (y1 - y0) * 2 * a / d, 2 * a
    m = math.sqrt(max(0.0, a * a - d * d / 4))
    return (x0 + x1) / 2 - bend * m * (y1 - y0) / d, (y0 + y1) / 2 + bend * m * (x1 - x0) / d, x1, y1


def face_(ctx, t, face="smile", look=(0, 0), old=False):
    """Bead eyes, pink cheeks, embroidered mouth; head radius 60 around (0, 0)."""
    blink = (t * .9 + .2) % 2.9 < .11 or face == "sleep"
    lx, ly = look[0] * 7, look[1] * 6
    big = 1.28 if face in ("wow", "scared") else 1
    for s in (-1, 1):
        dot(ctx, s * 36, 18, 13, CORAL, .42)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        if blink:
            ctx.new_path()
            ctx.arc(s * 23 + lx, -2 + ly, 10, .2, PI - .2)
            ctx.set_source_rgb(*DARK)
            ctx.set_line_width(5)
            ctx.stroke()
        else:
            dot(ctx, s * 23 + lx, -2 + ly, 11.5 * big, DARK)
            dot(ctx, s * 23 + lx * 1.3 - 4, -6 + ly * 1.3, 4 * big, CREAM)
        bw = {"wow": -9, "scared": -8, "worried": -3, "sick": -2}.get(face, -2)
        ctx.new_path()
        tilt = {"scared": 7, "worried": 7, "sick": 6, "grit": -7}.get(face, 0)
        ctx.move_to(s * 13 + lx * .5, -25 + bw - tilt)
        ctx.line_to(s * 32 + lx * .5, -24 + bw + tilt)
        ctx.set_source_rgb(*(GREY if old else dk(HAIR, .2)))
        ctx.set_line_width(5.5)
        ctx.stroke()
    ctx.set_source_rgb(*dk(CORAL, .45))
    ctx.set_line_width(5)
    mx = lx * .7
    ctx.new_path()
    if face in ("wow", "laugh"):
        if face == "wow":
            ell(mx, 31, 11, 14 + 2 * math.sin(t * 9))(ctx)
        else:
            ctx.arc(mx, 20, 20, 0, PI)
            ctx.close_path()
        ctx.fill()
        dot(ctx, mx, 37 if face == "wow" else 33, 6, CORAL)
    elif face in ("scared", "grit", "sick"):
        for i in range(7):
            ctx.line_to(mx - 18 + i * 6, 30 + (4 if i % 2 else -4))
        ctx.stroke()
    elif face in ("sad", "worried"):
        ctx.arc(mx, 42, 14, PI + .4, TAU - .4)
        ctx.stroke()
    elif face == "sleep":
        ell(mx, 30, 6, 6 + 3 * math.sin(t * 2))(ctx)
        ctx.fill()
    else:
        ctx.arc(mx, 14, 20, .5, PI - .5)
        ctx.stroke()


def curls(ctx, t, part, n=9, r=60):
    """Yarn curls around the head."""
    if part == "back":
        for i in range(n + 3):
            g = PI * .86 + (PI * 1.28) * i / (n + 2)
            felt(ctx, ell((r + 6) * math.cos(g), (r + 6) * math.sin(g) - 6, 25), dk(HAIR, .15), None, 4)
    else:
        for i in range(6):
            g = PI * 1.14 + PI * .72 * i / 5
            x, y = (r - 9) * math.cos(g), (r - 9) * math.sin(g) - 8 + 1.5 * math.sin(t * 5 + i)
            felt(ctx, ell(x, y, 20), HAIR, None, 3)
            ctx.new_path()
            for j in range(18):
                q = j / 17
                ctx.line_to(x + 15 * q * math.cos(q * 11 + i), y + 15 * q * math.sin(q * 11 + i))
            ctx.set_source_rgba(*lt(HAIR, .28), .9)
            ctx.set_line_width(3)
            ctx.stroke()


def head(ctx, x, y, s, t, face="smile", look=(0, 0), rot=0.0, hat=False, helmet=False, green=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    sk = mix(SKIN, LEAF, green)
    if helmet:
        felt(ctx, ell(0, -4, 104), CREAM, TEAL, 8, 9, 5)
        dot(ctx, 0, -4, 86, mix(DTEAL, NAVY, .25))
        ctx.save()
        ctx.scale(.84, .84)
    curls(ctx, t, "back")
    for sd in (-1, 1):
        felt(ctx, ell(sd * 58, 4, 12, 15), sk, None, 3)
    felt(ctx, ell(0, 0, 60, 57), sk, None, 6)
    curls(ctx, t, "front")
    face_(ctx, t, face, look)
    if hat:
        felt(ctx, lambda c: (c.move_to(-36, -56), c.line_to(36, -56), c.line_to(4, -146), c.close_path()), CORAL, CREAM, 5, 11, 4)
        felt(ctx, ell(4, -148, 15), MUST, None, 4)
    if helmet:
        ctx.restore()
        ctx.new_path()
        ell(0, -4, 86)(ctx)
        ctx.set_source_rgba(*SKY, .14)
        ctx.fill()
        ctx.new_path()
        ctx.arc(0, -4, 73, PI * 1.08, PI * 1.38)
        ctx.set_source_rgba(1, 1, 1, .75)
        ctx.set_line_width(10)
        ctx.stroke()
    ctx.restore()


def kid(ctx, x, y, s, t, g=.35, hands=None, feet=None, face="smile", look=(0, 0), rot=0.0, sx=1.0, sy=1.0, hat=False,
        suit=False, hrot=0.0, green=0.0, walk=0.0, helmet=None):
    """You. (x, y) = ground between the boots, 1 unit = s px; g = 0 little .. 1 tall teenager (only longer limbs).
    hands = offsets from the shoulders' middle; feet = offsets from (x, y)."""
    LG, TR, AR = 62 + 84 * g, 92 + 40 * g, 74 + 46 * g
    body, trim, boot = (CREAM, TEAL, GREY) if suit else (TEAL, MUST, MUST)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s * sx, s * sy)
    br = 2.5 * math.sin(t * 3.6)
    hip, sho = -LG - 8, -LG - TR + 14 + br
    w = math.sin(t * walk) if walk else 0
    feet = feet or [(-26 + 34 * w, -8 - 18 * max(0, math.cos(t * walk)) * bool(walk)), (26 - 34 * w, -8 - 18 * max(0, -math.cos(t * walk)) * bool(walk))]
    hands = hands or [(-AR * .78, AR * .62 + br * 2), (AR * .78, AR * .62 - br * 2)]
    for sd, (fx, fy) in zip((-1, 1), feet):
        kx, ky, fx, fy = joint(sd * 20, hip, fx, fy, LG * .53, -sd * .6)
        tube(ctx, [(sd * 20, hip), (kx, ky), (fx, fy)], 36, body)
        felt(ctx, ell(fx + sd * 7, fy + 1, 31, 18), boot, None, 5)
    arms = []
    for sd, (hx, hy) in zip((-1, 1), hands):
        ex, ey, ax, ay = joint(sd * 36, sho + 18, hx, sho + hy, AR * .53, sd)
        arms.append((sd, ex, ey, ax, ay))

    def arm(a):
        sd, ex, ey, ax, ay = a
        tube(ctx, [(sd * 36, sho + 18), (ex, ey), (ax, ay)], 29, body)
        felt(ctx, ell(ax, ay, 18), GREY if suit else SKIN, None, 5)
    arm(arms[0])
    if suit:
        felt(ctx, box(-62, sho + 4, 124, 88, 22), GREY, TEAL, 6, 10, 4)
    felt(ctx, [(-38, sho + 2), (0, sho - 6), (38, sho + 2), (46, (sho + hip) / 2), (44, hip + 14), (0, hip + 24), (-44, hip + 14), (-46, (sho + hip) / 2)], body, trim if suit else lt(TEAL, .5), 8, 10, 4)
    felt(ctx, star(0, sho + 46, 27, .12 * math.sin(t * 2)), MUST, None, 4)
    arm(arms[1])
    head(ctx, 0, sho - 48 + br * .5, 1.0, t, face, look, hrot + .03 * math.sin(t * 2.2), hat, suit if helmet is None else helmet, green)
    ctx.restore()


def bundle(ctx, x, y, s, t, face="smile", look=(0, 0), rot=0.0, arm=None):
    """Newborn you: swaddled in teal with the mustard star."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    if arm:
        tube(ctx, [(38, 40), (lerp(38, arm[0], .5) + 16, lerp(40, arm[1], .5)), arm], 27, TEAL)
        felt(ctx, ell(*arm, 16), SKIN, None, 4)
    felt(ctx, [(-58, 4), (0, -14), (58, 4), (70, 74), (44, 150), (0, 176), (-44, 150), (-70, 74)], TEAL, lt(TEAL, .5), 11, 12, 4.5)
    sew(ctx, [(-52, 40), (10, 84), (58, 130)], lt(TEAL, .5), 4.5, closed=False)
    felt(ctx, star(0, 96, 30, .1), MUST, None, 4)
    felt(ctx, ell(0, -42, 74, 72), lt(TEAL, .22), CREAM, 7, 8, 4)
    dot(ctx, 0, -38, 60, DARK, .25)
    felt(ctx, ell(0, -38, 57, 54), SKIN, None, 3)
    for i in range(3):
        cx, cy = -16 + i * 17, -84 + 5 * abs(i - 1)
        felt(ctx, ell(cx, cy, 15), HAIR, None, 2)
        ctx.new_path()
        ctx.arc(cx, cy, 7, 0, 4.4)
        ctx.set_source_rgb(*lt(HAIR, .3))
        ctx.set_line_width(3)
        ctx.stroke()
    ctx.save()
    ctx.translate(0, -36)
    face_(ctx, t, face, look)
    ctx.restore()
    ell(0, -42, 98)(ctx)                                                             # glass bubble: a baby needs air on Mars
    ctx.set_source_rgba(*SKY, .17)
    ctx.fill_preserve()
    ctx.set_source_rgba(*CREAM, .9)
    ctx.set_line_width(6)
    ctx.stroke()
    ctx.arc(0, -42, 82, PI * 1.08, PI * 1.36)
    ctx.set_source_rgba(1, 1, 1, .8)
    ctx.set_line_width(10)
    ctx.stroke()
    ctx.restore()


def marsball(ctx, x, y, r, t, rot=0.0):
    """Planet Mars: rust felt, sewn-on darker patches, white polar cap."""
    felt(ctx, ell(x, y, r), RUST, None, 16, fade=(x - r, y - r, x + r, y + r, mix(RUST, BRICK, .8)))
    ctx.save()
    ell(x, y, r * .985)(ctx)
    ctx.clip()
    for i, (a, d, rx, ry) in enumerate(((.4, .45, .34, .16), (2.2, .55, .30, .20), (3.9, .35, .42, .13), (5.2, .66, .26, .15), (1.2, .78, .3, .12))):
        g = a + rot
        felt(ctx, ell(x + r * d * math.cos(g), y + r * d * math.sin(g), r * rx, r * ry, g * .5), mix(BRICK, RUST, .25 * (i % 3)), lt(RUST, .4), 5, max(5, r * .03), max(2.5, r * .012))
    felt(ctx, ell(x + r * .05, y - r * 1.02, r * .48, r * .2), CREAM, GREY, 5, max(5, r * .03), max(2.5, r * .012))
    ctx.restore()
    ctx.new_path()
    for p in [[(x + r * .93 * math.cos(q * TAU / 60), y + r * .93 * math.sin(q * TAU / 60)) for q in range(60)]]:
        sew(ctx, p, lt(RUST, .45), max(3, r * .013), (max(8, r * .05), max(7, r * .04)))


def earthball(ctx, x, y, r, t, rot=0.0):
    felt(ctx, ell(x, y, r), BLUE, None, 14, fade=(x - r, y - r, x + r, y + r, mix(BLUE, NAVY, .45)))
    ctx.save()
    ell(x, y, r * .985)(ctx)
    ctx.clip()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(r, r)
    for p in ([(-.75, -.55), (-.35, -.72), (-.08, -.5), (-.28, -.25), (-.36, -.02), (-.55, -.12), (-.8, -.25)],
              [(-.34, .05), (-.08, .16), (-.12, .42), (-.28, .78), (-.38, .45)],
              [(.18, -.1), (.42, -.2), (.68, 0), (.52, .3), (.4, .58), (.28, .25)], [(.2, -.55), (.55, -.72), (.9, -.4), (.7, -.25), (.35, -.3)]):
        ctx.save()
        ctx.scale(1 / r, 1 / r)
        felt(ctx, [(a * r, b * r) for a, b in p], LEAF, lt(LEAF, .5), 5, max(4, r * .05), max(2.5, r * .02))
        ctx.restore()
    ctx.restore()
    for i in range(3):
        a = t * .35 + i * 2.1
        cx, cy = x + r * .72 * math.cos(a), y + r * (.5 * i - .5) * .8
        felt(ctx, box(cx - r * .28, cy - r * .06, r * .56, r * .13, r * .065), CREAM, None, 4)


def rocket(ctx, x, y, s, t, rot=0.0, fire=True, crew=True):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    if fire:
        for i, (c, q) in enumerate(((CORAL, 1), (MUST, .68), (CREAM, .36))):
            L = (170 + 30 * math.sin(t * 27 + i)) * q
            felt(ctx, [(-34 * q - 4, 118), (34 * q + 4, 118), (20 * q + 9 * math.sin(t * 19), 118 + L * .6), (0, 118 + L), (-20 * q + 9 * math.sin(t * 19), 118 + L * .6)], c, None, 5)
    for sd in (-1, 1):
        felt(ctx, [(sd * 46, 20), (sd * 104, 92), (sd * 96, 140), (sd * 40, 104)], CORAL, CREAM, 6, 10, 4)
    felt(ctx, [(0, -170), (52, -92), (64, 20), (44, 118), (-44, 118), (-64, 20), (-52, -92)], CREAM, TEAL, 10, 12, 5)
    felt(ctx, ell(0, -40, 40), TEAL, MUST, 5, 8, 4)
    ctx.save()
    ell(0, -40, 31)(ctx)
    ctx.clip()
    ctx.set_source_rgb(*lt(SKY, .3))
    ctx.paint()
    if crew:
        head(ctx, 0, -32, .42, t, "smile")
    ctx.restore()
    ctx.restore()


# ------------------------------------------------------------------------------------------------ scenes
@scene
def sh7_hook(ctx, u, t, line):
    """A parcel sails down on a cloth parachute and lands on Mars: it is you, a baby. You look around, then reach for the
    little blue button far up in the sky: Earth."""
    kb, km, kl, kc, ke = cue(line, "born", .15), cue(line, "mars", .25), cue(line, "life", .5), cue(line, "could", .65), cue(line, "earth", .9)
    z = lerp(1.0, 1.10, seg(u, km, kl)) - .10 * seg(u, kc - .06, kc + .06)
    quilt(ctx, NIGHT, 216, 20 * t, -6 * t, 2)
    stars(ctx, t, 15, 1000)
    ctx.save()
    ctx.translate(W / 2, 1300)
    ctx.scale(z, z)
    ctx.translate(-W / 2, -1300)
    e = spring(u, kc, .07)                                                           # Earth, a far-away button
    ex, ey, er = 800, 640, 30 + 62 * e
    for i in range(12):
        g = i * TAU / 12 + t * .6
        r0 = er + 18 + 10 * math.sin(t * 5)
        ctx.move_to(ex + r0 * math.cos(g), ey + r0 * math.sin(g))
        ctx.line_to(ex + (r0 + 30 * e) * math.cos(g), ey + (r0 + 30 * e) * math.sin(g))
        ctx.set_source_rgba(*MUST, e)
        ctx.set_line_width(8)
        ctx.stroke()
    if e > .25:
        earthball(ctx, ex, ey, er, t, .1 * math.sin(t))
    else:
        button(ctx, ex, ey, er, SKY)
    hills(ctx, 1330, 60, 260, 40, mix(BRICK, PLUM, .35), lt(BRICK, .25), 1)
    marsy = 1530
    hills(ctx, marsy, 34, 420, 300, RUST, lt(RUST, .45), 4)
    rocks(ctx, marsy + 70, 30, 4, 6)
    d = min(1.0, (t + .55) / max(.3, kb * line["_d"] + .55))                          # descent
    land = seg(u, kb, kb + .04)
    by = lerp(800, marsy - 190, d ** 1.25)
    hop = abs(math.sin(min(1, max(0, (u - kb) / .09)) * PI)) * 70 if u > kb else 0
    sw = .20 * math.sin(t * 3.1) * (1 - land)
    if land < 1 or u < kb + .25:                                                     # parachute, then it slides away
        q = seg(u, kb + .01, kb + .22)
        px, py, pr = 540 + 620 * q + 60 * sw, by - 350 + 260 * q, sw + 1.2 * q
        if q < 1:
            ctx.save()
            ctx.translate(px, py)
            ctx.rotate(pr)
            for sd in (-250, -95, 95, 250):
                yarn(ctx, [(sd, 20), (sd * .2, 270)], 7, CREAM, 3, False)
            for i in range(6):
                a0, a1 = PI + i * PI / 6, PI + (i + 1) * PI / 6

                def gore(c, a0=a0, a1=a1):
                    c.move_to(0, -215)
                    c.curve_to(190 * math.cos(a0), -200, 275 * math.cos(a0), -90, 275 * math.cos(a0), 26)
                    c.curve_to(lerp(275 * math.cos(a0), 275 * math.cos(a1), .3), -8, lerp(275 * math.cos(a0), 275 * math.cos(a1), .7), -8, 275 * math.cos(a1), 26)
                    c.curve_to(275 * math.cos(a1), -90, 190 * math.cos(a1), -200, 0, -215)
                felt(ctx, gore, (CORAL, CREAM)[i % 2], None, 7)
            ctx.restore()
    look = (0, .2) if u < kl - .03 else ((.9 * math.sin(t * 2.4), -.1) if u < kc - .02 else (.8, -.9))
    fc = "wow" if u < kb or u > ke - .03 else ("laugh" if u < kl else "smile")
    reach = (150 + 8 * math.sin(t * 7), -120 - 10 * math.sin(t * 7)) if u > kc - .01 else None
    bundle(ctx, 540, by - hop, 1.5, t, fc, look, sw + .05 * math.sin(t * 2.5) * land, reach)
    puff(ctx, 540, marsy + 40, seg(u, kb, kb + .12) * .999, 1.5)
    if u > kl - .02:                                                                 # questions bubble up around the baby
        for i, (qx, qy, c) in enumerate(((205, 1130, CORAL), (270, 830, MUST), (110, 940, TEAL))):
            k = spring(u, kl + i * .035, .06) * (1 - seg(u, kc - .02, kc + .04))
            if k > .05:
                ctx.save()
                ctx.translate(qx, qy + 12 * math.sin(t * 3 + i))
                ctx.scale(k, k)
                felt(ctx, ell(0, 0, 66), CREAM, c, 8, 11, 5)
                strip_letter(ctx, "?", 0, 0, 96, c, .15 * math.sin(t * 3 + i))
                ctx.restore()
    ctx.restore()
    if u < kl - .03:
        strip(ctx, "SURPRISE!" if u < kb - .02 else "BORN ON MARS", W / 2, 245, 128, spring(u + .2, 0, .1) if u < kb - .02 else spring(u, kb, .08), CREAM, CORAL, rot=-.02)
    elif u < kc - .02:
        strip(ctx, "YOUR LIFE THERE?", W / 2, 245, 116, spring(u, kl - .02, .07), MUST, DTEAL, rot=.015)
    else:
        strip(ctx, "AND COULD YOU", W / 2, 225, 104, spring(u, kc, .07), CREAM, DTEAL, rot=-.01)
        strip(ctx, "VISIT EARTH?", W / 2, 400, 128, spring(u, ke - .08, .07), CORAL, CREAM, rot=.015)


def strip_letter(ctx, s, x, y, size, col, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    tw = ctx.text_extents(s)[4]
    ctx.move_to(-tw / 2, size * .36)
    ctx.text_path(s)
    ctx.set_source_rgb(*col)
    ctx.set_line_width(size * .05)
    ctx.fill_preserve()
    ctx.stroke()
    ctx.restore()
    ctx.new_path()


@scene
def sh7_bounce(ctx, u, t, line):
    """Inside the dome you hop on a big kitchen scale: 60 pounds on Earth, 23 on Mars. Then you bounce to the ceiling."""
    kl, kg, kt, kb = cue(line, "light", .15), cue(line, "gravity", .3), cue(line, "third", .5), cue(line, "bounce", .88)
    D = line["_d"]
    k = seg(u, kb - .05, kb + .02)
    camy = -240 * seg(u, kb - .03, kb + .07)
    quilt(ctx, [PEACH, BUTTER, mix(BUTTER, RUST, .3)], 216, 0, camy * .5, 3)
    ctx.save()
    ctx.translate(0, -camy)
    for i in range(5):                                                               # dome ribs and a window on the red desert
        x = 40 + i * 250
        yarn(ctx, [(x, 1500), (lerp(x, 540, .12), 900), (lerp(x, 540, .5), 180), (540, -300)], 15, CREAM)
    felt(ctx, ell(250, 760, 150), DTEAL, CREAM, 8, 12, 5)
    ctx.save()
    ell(250, 760, 124)(ctx)
    ctx.clip()
    ctx.set_source_rgb(*BUTTER)
    ctx.paint()
    felt(ctx, [(60, 820), (190, 770), (330, 815), (420, 790), (420, 960), (60, 960)], RUST, lt(RUST, .4), 4, 12, 4)
    button(ctx, 300, 700, 24, CREAM)
    ctx.restore()
    for i in range(3):                                                               # hanging plants swing
        x = 700 + i * 130
        sw = 12 * math.sin(t * 1.8 + i)
        yarn(ctx, [(x, 420 - 400), (x + sw, 560 + 40 * (i % 2))], 6, DTEAL, 3, False)
        for j in range(5):
            g = .5 + j * .55
            felt(ctx, ell(x + sw + 44 * math.cos(g), 590 + 40 * (i % 2) + 30 * math.sin(g), 30, 14, g), LEAF, None, 4)
        felt(ctx, box(x + sw - 36, 548 + 40 * (i % 2), 72, 48, 14), CORAL, CREAM, 6, 9, 4)
    hills(ctx, 1500, 0, 300, 0, TEAL, lt(TEAL, .5))
    dialx, dialy = 540, 1400
    press = 10 * math.sin(t * 7) * (1 - k) * .4
    felt(ctx, box(300, 1330, 480, 200, 50), CORAL, CREAM, 14, 15, 6)                 # the scale
    felt(ctx, box(270, 1290 + press * .5, 540, 52, 24), CREAM, CORAL, 9, 13, 5)
    felt(ctx, ell(dialx, dialy + 30, 92), CREAM, None, 6)
    v = lerp(60, 23, seg(u, kg - .02, kt)) if u > kg - .05 else 60 * min(1, .4 + t * 2)
    for i in range(13):
        g = PI + i * PI / 12
        ctx.move_to(dialx + 78 * math.cos(g), dialy + 54 + 78 * math.sin(g))
        ctx.line_to(dialx + 62 * math.cos(g), dialy + 54 + 62 * math.sin(g))
        ctx.set_source_rgb(*DARK)
        ctx.set_line_width(4)
        ctx.stroke()
    g = PI + PI * v / 72 * (1 - k) + .03 * math.sin(t * 15)
    yarn(ctx, [(dialx, dialy + 54), (dialx + 68 * math.cos(g), dialy + 54 + 68 * math.sin(g))], 10, CORAL, 3, False)
    dot(ctx, dialx, dialy + 54, 11, DARK)
    ta = (u - kb + .03) * D                                                          # one long slow jump
    jy = 0.0
    if ta > 0:
        q = min(1.0, ta / (max(.5, (1 - kb + .03) * D) * 1.25))
        jy = 1120 * 4 * q * (1 - q) * .72
    small = 46 * abs(math.sin(t * 4.2)) if kl - .02 < u < kg - .02 else 0
    up = ta > 0
    kid(ctx, 540, 1296 + press - jy - small, 1.72, t, .3, face="laugh" if up else ("wow" if kt - .02 < u else "smile"), look=(0, .8) if up else ((0, 1) if u > kg - .03 else (0, 0)),
        hands=[(-96, -84 + 18 * math.sin(t * 9)), (96, -84 - 18 * math.sin(t * 9))] if up or small else None, feet=[(-44, -22 - 12 * math.sin(t * 6)), (48, -6 + 12 * math.sin(t * 6))] if up else None, rot=.13 * math.sin(t * 2.2) if up else 0)
    if up:
        for sd in (-1, 1):
            sew(ctx, [(540 + sd * 150, 1280 - i * 60) for i in range(max(2, int(jy / 62)))], CREAM, 11, (26, 26), False)
        puff(ctx, 540, 1290, min(.999, max(0, ta * 1.5)), 1.4, CREAM)
    ctx.restore()
    if u < kg - .04:
        strip(ctx, "YOU'RE LIGHT!", W / 2, 245, 132, spring(u, .02, .1), CREAM, TEAL, rot=-.02)
    elif u < kb - .05:
        a = spring(u, kg - .03, .08)
        label(ctx, "ON EARTH: 60 LB", W / 2, 225, 88, a, CREAM, BLUE, -.01)
        label(ctx, "ON MARS: 23 LB", W / 2, 375, 108, spring(u, kt - .06, .08), RUST, CREAM, .01)
    else:
        strip(ctx, "BOUNCE!", W / 2, 260, 170, spring(u, kb - .02, .08), MUST, CORAL, rot=.03 * math.sin(t * 8))


@scene
def sh7_taller(ctx, u, t, line):
    """Growth chart on the wall: you stretch from a small kid to a teenager and end up above your Earth outline."""
    k1, k2, k3, k4 = cue(line, "theory", .15), cue(line, "grow", .45), cue(line, "inches", .8), cue(line, "taller", .9)
    quilt(ctx, [mix(TEAL, CREAM, .55), mix(TEAL, CREAM, .68), mix(SKY, CREAM, .6)], 216, 0, 0, 9)
    for i in range(7):                                                               # bunting
        x = 70 + i * 160
        y = 560 + 46 * math.sin(i / 6 * PI) + 6 * math.sin(t * 3 + i)
        felt(ctx, lambda c, x=x, y=y: (c.move_to(x - 48, y), c.line_to(x + 48, y), c.line_to(x + 8 * math.sin(t * 3 + x), y + 88), c.close_path()), (CORAL, MUST, CREAM)[i % 3], DTEAL, 6, 11, 4)
    yarn(ctx, [(-20, 555), (270, 590), (540, 604), (810, 590), (1100, 555)], 9, DTEAL)
    hills(ctx, 1500, 0, 300, 0, BUTTER, CREAM)
    felt(ctx, box(84, 700, 150, 800, 20), MUST, None, 10)                            # measuring tape
    for i in range(27):
        y = 1480 - i * 29
        ctx.move_to(234, y)
        ctx.line_to(234 - (74 if i % 5 == 0 else 38), y)
        ctx.set_source_rgb(*DARK)
        ctx.set_line_width(6 if i % 5 == 0 else 3.5)
        ctx.stroke()
    g = lerp(.0, 1.02, seg(u, k2 - .12, k3 + .02))
    wob = .05 * math.sin(t * 16) * seg(u, k2 - .12, k2) * (1 - seg(u, k3, k4))
    S = 1.78

    def topy(gg):
        return 1500 - S * (62 + 84 * gg + 92 + 40 * gg - 14 + 48 + 76)
    ge = .86
    ey = topy(ge)
    ctx.save()                                                                       # the you that grew up on Earth: chalk outline
    ctx.translate(800, 0)
    ctx.push_group()
    kid(ctx, 0, 1500, S, .8, ge)
    pat = ctx.pop_group()
    for o, c, a in ((10, DARK, .25), (0, mix(BLUE, CREAM, .30), 1)):
        ctx.save()
        ctx.translate(o * .4, o)
        ctx.set_source_rgba(*c, a)
        ctx.mask(pat)
        ctx.restore()
    ctx.restore()
    label(ctx, "EARTH YOU", 800, 1410, 52, spring(u, .04, .08), CREAM, BLUE)
    kid(ctx, 470, 1500, S, t, g, face="wow" if k2 - .1 < u < k3 else ("laugh" if u >= k3 else "smile"), look=(.9, -.3) if u > k3 - .05 else (0, -.6), sx=1 - wob, sy=1 + wob,
        hands=[(-120, -60 + 12 * math.sin(t * 7)), (112, -70 + 12 * math.sin(t * 7))] if u > k3 - .02 else None)
    ky = topy(g)
    yarn(ctx, [(84, ky), (610, ky)], 12, CORAL, 5, False)
    e = spring(u, k3, .07)
    if e > .05:
        yarn(ctx, [(590, ey), (1000, ey)], 10, BLUE, 5, False)
        yarn(ctx, [(590, ky), (1000, ky)], 10, CORAL, 5, False)
        for sd, yy in ((1, ky), (-1, ey)):
            felt(ctx, lambda c, yy=yy, sd=sd: (c.move_to(660, yy), c.line_to(640, yy + sd * 22), c.line_to(680, yy + sd * 22), c.close_path()), CORAL, None, 3)
    if u < k3 - .05:
        strip(ctx, "ONE THEORY SAYS...", W / 2, 245, 108, spring(u, max(0, k1 - .1), .09), CREAM, DTEAL, rot=-.015)
    else:
        strip(ctx, "INCHES TALLER!", W / 2, 245, 128, spring(u, k3 - .03, .07), CORAL, CREAM, rot=.02)


@scene
def sh7_birthday(ctx, u, t, line):
    """Solar system of buttons: Earth laps Mars while the day counter runs to 687. Then the cake: 18 years, only 9 candles."""
    kb, kd, ky, kn, kd2, ke, k9 = cue(line, "birthdays", .02), cue(line, "bad", .14), cue(line, "mars", .25), cue(line, "six", .36), cue(line, "seven", .62), cue(line, "eighteen", .78), cue(line, "nine", .95)
    if u < ke - .055:
        quilt(ctx, NIGHT, 216, 8 * t, 0, 6)
        stars(ctx, t, 14, 1700, 8)
        cx, cy = 540, 990
        for r, c in ((270, SKY), (430, RUST)):
            sew(ctx, [(cx + r * math.cos(a * TAU / 90), cy + r * math.sin(a * TAU / 90)) for a in range(90)], lt(c, .35), 7, (22, 18))
        for i in range(14):                                                          # yarn sun
            g = i * TAU / 14 + t * .5
            felt(ctx, ell(cx + 122 * math.cos(g), cy + 122 * math.sin(g), 42, 17, g), (MUST, CORAL)[i % 2], None, 5)
        felt(ctx, ell(cx, cy, 104), MUST, CORAL, 9, 16, 6)
        sad = u > kd - .02
        ctx.save()
        ctx.translate(cx, cy)
        ctx.scale(1.25, 1.25)
        face_(ctx, t, "sad" if sad and u < ky else "smile", (.3 * math.sin(t * 2), 0))
        ctx.restore()
        p = seg(u, ky - .04, kd2)
        p = lerp((u - ky + .04) / max(.05, kd2 - ky + .04), p, .5) if u > ky - .04 else 0
        p = min(1, max(0, p))
        gm = -PI / 2 + TAU * p
        gea = -PI / 2 + TAU * p * 687 / 365.25
        earthball(ctx, cx + 270 * math.cos(gea), cy + 270 * math.sin(gea), 52, t, t)
        marsball(ctx, cx + 430 * math.cos(gm), cy + 430 * math.sin(gm), 66 + 8 * math.sin(t * 5), t, t)
        ctx.save()                                                                   # start / finish flag
        ctx.translate(cx + 92, cy - 480)
        yarn(ctx, [(0, 70), (0, -40)], 9, CREAM, 4, False)
        felt(ctx, [(0, -40), (90, -34 + 8 * math.sin(t * 8)), (84, 14 + 8 * math.sin(t * 8)), (0, 14)], CORAL, CREAM, 5, 9, 4)
        ctx.restore()
        if u < ky - .05:
            strip(ctx, "BIRTHDAYS?" if u < kd - .02 else "BAD NEWS...", W / 2, 245, 132, spring(u + .1, 0, .08) if u < kd - .02 else spring(u, kd, .07), CORAL if u < kd - .02 else PLUM, CREAM, rot=-.02)
        else:
            strip(ctx, "1 MARS YEAR =", W / 2, 225, 100, spring(u, ky - .03, .07), CREAM, RUST, rot=-.01)
            n = int(round(687 * p))
            strip(ctx, f"{n} DAYS", W / 2, 385, 140, spring(u, ky, .07), MUST, DTEAL)
        return
    quilt(ctx, [mix(CORAL, CREAM, .55), mix(CORAL, CREAM, .42), mix(PLUM, CREAM, .5)], 216, 0, 0, 12)
    for i in range(16):                                                              # confetti
        x = (i * 173 + 20 * math.sin(t * 2 + i)) % W
        y = (i * 331 + t * 330) % 1500 + 100
        felt(ctx, box(x - 13, y - 9, 26, 18, 5), (TEAL, MUST, CREAM, SKY)[i % 4], None, 4)
    kid(ctx, 540, 1480, 1.95, t, .9, face="sad" if u < k9 - .02 else "worried", look=(0, .9), hat=True, hands=[(-118, 50), (118, 50)])
    felt(ctx, box(-60, 1480, W + 120, 520, 20), CREAM, CORAL, 16, 26, 7)             # table
    yb = 1470
    for w, h, y, c, s in ((740, 170, yb - 150, RUST, CREAM), (560, 140, yb - 274, CREAM, CORAL)):   # cake
        felt(ctx, box(540 - w / 2, y, w, h, 34), c, s, 12, 20, 6)
    drip = [(540 - 372 + i * 62, yb - 140 + (34 if i % 2 else 78)) for i in range(13)]
    felt(ctx, lambda c: (c.move_to(168, yb - 156), blob_line(c, drip), c.line_to(912, yb - 156), c.close_path()), lt(CORAL, .35), None, 7)
    for i in range(7):
        button(ctx, 240 + i * 100, yb - 26, 20, (MUST, TEAL, CREAM)[i % 3], i)
    span = max(.02, min(.15, k9 - ke))
    for i in range(9):
        k = spring(u, ke + .02 + (span - .02) * i / 9, .05)
        if k > .05:
            x = 540 + (i - 4) * 58
            hh = 104 * k
            felt(ctx, box(x - 13, yb - 268 - hh, 26, hh + 4, 9), (TEAL, MUST, CORAL)[i % 3], CREAM, 5, 9, 3.5)
            felt(ctx, [(x, yb - 334 - hh + 8 * math.sin(t * 13 + i)), (x + 17, yb - 296 - hh), (x, yb - 276 - hh), (x - 17, yb - 296 - hh)], MUST, None, 4)
            dot(ctx, x, yb - 292 - hh, 7, CORAL)
    strip(ctx, "AGE 18 ON EARTH", W / 2, 225, 100, spring(u, ke - .03, .05), CREAM, BLUE, rot=-.012)
    strip(ctx, "ONLY 9 BIRTHDAYS!", W / 2, 385, 116, spring(u, k9 - .03, .035), CORAL, CREAM, rot=.012)


def blob_line(c, pts):
    for a, b in zip(pts, pts[1:]):
        mx = (a[0] + b[0]) / 2
        c.curve_to(mx, a[1], mx, b[1], *b)


def grandma(ctx, x, y, s, t, face="smile", look=(0, 0), phone=True, up=0.0):
    """Grandma in her armchair (y = seat)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    felt(ctx, box(-150, -270, 300, 330, 70), MUST, CREAM, 12, 18, 5)
    felt(ctx, [(-62, -96), (0, -108), (62, -96), (84, 10), (72, 70), (-72, 70), (-84, 10)], PLUM, lt(PLUM, .5), 7, 12, 4)
    for i in range(3):
        button(ctx, 0, -62 + i * 38, 9, CREAM)
    hy = -160 + 4 * math.sin(t * 2) + (10 if face == "sleep" else 0)
    felt(ctx, ell(0, hy - 78, 36), GREY, None, 5)
    ctx.save()
    ctx.translate(0, hy)
    ctx.rotate(.13 if face == "sleep" else .03 * math.sin(t * 2.6))
    felt(ctx, ell(0, -10, 68, 64), GREY, None, 6)
    felt(ctx, ell(0, 4, 58, 54), SKIN, None, 3)
    felt(ctx, [(-58, -8), (-46, -50), (0, -66), (46, -50), (58, -8), (24, -36), (-24, -36)], GREY, None, 2)
    face_(ctx, t + 1, face, look, True)
    for sd in (-1, 1):
        ctx.new_path()
        ell(sd * 24, 0, 22)(ctx)
        ctx.set_source_rgb(*CORAL)
        ctx.set_line_width(5)
        ctx.stroke()
    ctx.move_to(-4, 0)
    ctx.line_to(4, 0)
    ctx.stroke()
    ctx.restore()
    tube(ctx, [(-58, -80), (-96, -10), (-66, 34)], 30, PLUM)
    hx, hyy = lerp(66, 74, up), lerp(34, hy + 22, up)
    tube(ctx, [(58, -80), (118, -30), (hx, hyy)], 30, PLUM)
    if phone:
        handset(ctx, hx, hyy, .9, lerp(1.5, .1, up))
    felt(ctx, ell(hx, hyy, 17), SKIN, None, 4)
    felt(ctx, ell(-66, 34, 17), SKIN, None, 4)
    for sd in (-1, 1):
        felt(ctx, box(sd * 150 - 38, -70, 76, 150, 34), dk(MUST, .1), CREAM, 8, 13, 5)
    felt(ctx, box(-160, 52, 320, 70, 26), dk(MUST, .1), CREAM, 8, 14, 5)
    ctx.restore()


def handset(ctx, x, y, s, rot):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    felt(ctx, box(-20, -52, 40, 104, 14), DARK, None, 5)
    felt(ctx, box(-14, -42, 28, 74, 6), SKY, None, 0)
    ctx.restore()


@scene
def sh7_call(ctx, u, t, line):
    """Top: Grandma's living room on Earth. Bottom: you on Mars with a phone. A felt envelope with HI! crawls up the yarn
    while the clock runs 22 minutes and Grandma falls asleep."""
    k0, k1, k2, k3, k4 = cue(line, "grandma", .08), cue(line, "hi", .35), cue(line, "take", .5), cue(line, "minutes", .8), cue(line, "arrive", .92)
    quilt(ctx, [lt(SKY, .45), lt(SKY, .35), lt(SKY, .45)], 216, 0, 0, 21, y1=1010)
    felt(ctx, box(-40, 934, W + 80, 120, 10), dk(BUTTER, .18), CREAM, 8, 20, 5)
    slp = k2 - .02 < u < k3 + .02
    ctx.save()                                                                       # rocking chair
    ctx.translate(760, 930)
    ctx.rotate(.05 * math.sin(t * 2.6))
    ctx.translate(-760, -930)
    grandma(ctx, 760, 830, 1.12, t, "sleep" if slp else ("laugh" if u > k3 else "smile"), (-.5, .5), True, seg(u, k3, k3 + .07) if u > k2 else 0)
    ctx.restore()
    if slp:
        for i in range(3):
            q = (t * .6 + i / 3) % 1
            ctx.save()
            ctx.translate(880 + 90 * q, 590 - 110 * q)
            strip_letter(ctx, "Z", 0, 0, 40 + 50 * q, BLUE, .2)
            ctx.restore()
    ctx.save()                                                                       # Mars half
    ctx.rectangle(0, 1010, W, H)
    ctx.clip()
    ctx.translate(0, 1010)
    quilt(ctx, [lt(BUTTER, .35), lt(BUTTER, .5), lt(CORAL, .6)], 216, 0, 0, 5, y1=910)     # your room inside the dome
    felt(ctx, box(560, 90, 440, 360, 90), DTEAL, CREAM, 10, 15, 6)
    ctx.save()
    box(596, 126, 368, 288, 62)(ctx)
    ctx.clip()
    ctx.set_source_rgb(*BUTTER)
    ctx.paint()
    button(ctx, 680 + 4 * t, 200, 30, CREAM)
    felt(ctx, [(540, 330), (680, 290), (830, 325), (1000, 285), (1000, 520), (540, 520)], mix(RUST, BUTTER, .3), lt(RUST, .4), 4, 12, 4)
    dome(ctx, 840, 372, 74, t)
    felt(ctx, [(540, 392), (760, 366), (1000, 390), (1000, 520), (540, 520)], RUST, lt(RUST, .4), 4, 12, 4)
    for i in range(3):
        x = 560 + (i * 190 + t * 150) % 480
        sew(ctx, [(x, 230 + i * 40), (x + 70, 226 + i * 40)], CREAM, 6, (18, 12), False)
    ctx.restore()
    hills(ctx, 530, 0, 420, 10, TEAL, lt(TEAL, .45), 3)
    ctx.restore()
    yarn(ctx, [(x, 1010 + 7 * math.sin(x / 50)) for x in range(-40, W + 80, 40)], 26, CREAM, 9)
    kid(ctx, 300, 1560, 1.35, t, .4, face="laugh" if u < k2 - .02 else ("worried" if u < k3 else "wow"), look=(.5, -.9), hands=[(-84, 60), (76, -46)])
    handset(ctx, 300 + 74 * 1.35, 1560 - 1.35 * (62 + 84 * .4 + 92 + 16 - 14 + 46), 1.05, .12)
    path = [(430, 1290), (530, 1160), (470, 1010), (520, 880), (690, 800)]
    if u > k0 - .04:
        q = seg(u, k0 - .04, k0 + .1)
        sew(ctx, curve_pts(path, q), CORAL, 9, (24, 20), False)
    p = (u - k1) / max(.05, k3 - k1)
    if 0 <= p < 1.02:
        x, y = curve_pts(path, 1, 60)[min(59, int(p * 59))]
        ctx.save()
        ctx.translate(x, y + 7 * math.sin(t * 9))
        ctx.rotate(.09 * math.sin(t * 7))
        z = spring(u, k1, .05) * 1.05
        ctx.scale(z, z)
        felt(ctx, box(-82, -54, 164, 108, 16), CREAM, CORAL, 11, 11, 5)
        strip_letter(ctx, "HI!", 0, 2, 78, CORAL)
        ctx.restore()
    if True:                                                                         # the clock on the wall
        e = 1 + .12 * math.sin(PI * seg(u, k2 - .05, k2 + .05)) + .02 * math.sin(t * 12)
        ctx.save()
        ctx.translate(235, 640)
        ctx.scale(e, e)
        felt(ctx, ell(0, 0, 138), CREAM, TEAL, 12, 13, 6)
        m = 22 * seg(u, k2, k3 + .02)
        ctx.move_to(0, 0)
        ctx.arc(0, 0, 102, -PI / 2, -PI / 2 + TAU * m / 60 + .001)
        ctx.close_path()
        ctx.set_source_rgba(*CORAL, .55)
        ctx.fill()
        for i in range(12):
            g = i * TAU / 12
            dot(ctx, 100 * math.cos(g), 100 * math.sin(g), 7, DTEAL)
        g = -PI / 2 + TAU * m / 60
        yarn(ctx, [(0, 0), (88 * math.cos(g), 88 * math.sin(g))], 12, CORAL, 4, False)
        yarn(ctx, [(0, 0), (54 * math.cos(g / 12 - .3), 54 * math.sin(g / 12 - .3))], 12, DTEAL, 4, False)
        button(ctx, 0, 0, 16, MUST)
        ctx.restore()
    if u > k3:                                                                       # Grandma finally hears it
        k = spring(u, k3 + .04, .06)
        if k > .05:
            ctx.save()
            ctx.translate(500, 480)
            ctx.scale(k, k)
            felt(ctx, [(-130, -60), (0, -78), (130, -60), (140, 20), (150, 88), (70, 62), (-130, 56)], CREAM, PLUM, 10, 13, 5)
            strip_letter(ctx, "HELLO?", 0, -6, 62, PLUM, .03 * math.sin(t * 6))
            ctx.restore()
    if u < k2 - .03:
        strip(ctx, "CALL GRANDMA!", W / 2, 245, 128, spring(u + .06, 0, .09), CREAM, PLUM, rot=-.015)
    else:
        strip(ctx, f"{int(round(22 * seg(u, k2, k3 + .02)))} MINUTES...", W / 2, 245, 116, spring(u, k2 - .01, .07), CORAL, CREAM, rot=.01)


def curve_pts(pts, q=1.0, n=40):
    out = []
    m = len(pts) - 1
    for i in range(n):
        a = min(.9999, i / (n - 1) * max(.02, q)) * m
        k = int(a)
        f = a - k
        p = [pts[min(m, max(0, k + d))] for d in (-1, 0, 1, 2)]
        out.append(tuple(.5 * (2 * p[1][j] + (p[2][j] - p[0][j]) * f + (2 * p[0][j] - 5 * p[1][j] + 4 * p[2][j] - p[3][j]) * f * f + (3 * p[1][j] - p[0][j] - 3 * p[2][j] + p[3][j]) * f ** 3) for j in (0, 1)))
    return out


@scene
def sh7_sunset(ctx, u, t, line):
    """Dusty butterscotch day; the button Sun sinks, and patch after patch of the quilt sky flips over to blue."""
    kd, ks, kt, kb = cue(line, "dusty", .18), cue(line, "sunset", .6), cue(line, "turns", .78), cue(line, "blue", .9)
    sy = lerp(620, 1235, seg(u, ks - .14, kb + .05))
    sx = lerp(700, 640, u)

    def flip(i, j, x, y):
        d = math.hypot(x - sx, y - 1235) / 1500
        return min(1.0, max(0.0, (u - (kt - .13) - d * .12) / .07)), [NAVY, BLUE, mix(BLUE, SKY, .5), SKY, lt(SKY, .5)]
    quilt(ctx, DAY, 216, 14 * t, 0, 5, flip)
    bl = seg(u, kt - .10, kb)
    for i in range(18):                                                              # sun rays as stitches
        g = i * TAU / 18 + t * .25
        r0 = 128 + 9 * math.sin(t * 4 + i)
        sew(ctx, [(sx + r0 * math.cos(g), sy + r0 * math.sin(g)), (sx + (r0 + 86) * math.cos(g), sy + (r0 + 86) * math.sin(g))], mix(CREAM, lt(SKY, .6), bl), 11, (26, 16), False)
    button(ctx, sx, sy, 100, mix(MUST, lt(SKY, .8), bl), t * .3, 4, mix(CORAL, BLUE, bl))
    for i in range(9):                                                               # dust: wool tufts blow past
        x = (i * 211 + t * (210 + 30 * (i % 4))) % (W + 400) - 200
        y = 560 + (i * 157) % 640 + 16 * math.sin(t * 2 + i)
        c = mix(mix(RUST, PEACH, .5), lt(BLUE, .4), bl)
        felt(ctx, box(x - 90, y, 180 + 20 * (i % 3), 26, 13), c, None, 5, a=.8)
    hills(ctx, 1250, 60, 240, 30 * t, mix(mix(RUST, BUTTER, .35), mix(BLUE, PLUM, .6), bl * .75), lt(RUST, .4), 1)
    hills(ctx, 1380, 44, 330, 55 * t + 200, mix(RUST, PLUM, bl * .55), lt(RUST, .4), 3)
    gy = 1520
    hills(ctx, gy, 14, 520, 80 * t, mix(BRICK, NAVY, bl * .45), lt(BRICK, .35), 2)
    rocks(ctx, gy + 120, 80 * t, 6, 5)
    kid(ctx, 330, gy + 18, 1.55, t, .55, face="smile" if u < kt - .04 else "wow", look=(.9, -.5), walk=7 if u < ks - .05 else 0, suit=True,
        hands=[(-100, 40), (112, -66 + 10 * math.sin(t * 6))] if u > ks - .05 else None)
    if u < ks - .1:
        strip(ctx, "DUSTY RED SKY", W / 2, 245, 128, spring(u, max(0, kd - .14), .09), CREAM, RUST, rot=-.015)
    elif u < kt - .04:
        strip(ctx, "BUT AT SUNSET...", W / 2, 245, 116, spring(u, ks - .08, .08), MUST, BRICK, rot=.015)
    else:
        strip(ctx, "IT TURNS BLUE!", W / 2, 245, 134, spring(u, kt, .08), CREAM, BLUE, rot=-.02 + .01 * math.sin(t * 9))


@scene
def sh7_outside(ctx, u, t, line):
    """You run for the door with a ball; the suit pieces fly in and the helmet plops on; outside the air gauge is empty and the
    yarn thermometer drops to -67 F."""
    ko, ks, kn, ka, k6, kz = cue(line, "outside", .15), cue(line, "spacesuit", .25), cue(line, "on", .38), cue(line, "no", .5), cue(line, "sixty", .68), cue(line, "zero", .9)
    out = u > ka - .10
    if not out:
        quilt(ctx, [lt(TEAL, .5), lt(TEAL, .62), lt(TEAL, .5)], 216, 0, 0, 14)
        felt(ctx, ell(790, 1040, 330, 420), GREY, DTEAL, 12, 22, 7)                   # airlock door, window on the desert
        felt(ctx, ell(790, 960, 190), DTEAL, CREAM, 7, 13, 5)
        ctx.save()
        ell(790, 960, 158)(ctx)
        ctx.clip()
        ctx.set_source_rgb(*BUTTER)
        ctx.paint()
        felt(ctx, [(600, 1010), (740, 960), (880, 1005), (980, 980), (980, 1160), (600, 1160)], RUST, lt(RUST, .4), 4, 12, 4)
        button(ctx, 850, 880, 30, CREAM)
        ctx.restore()
        for i in range(6):
            g = i * TAU / 6
            button(ctx, 790 + 292 * math.cos(g), 1040 + 380 * math.sin(g), 22, MUST, g)
        hills(ctx, 1490, 0, 300, 0, mix(TEAL, DTEAL, .4), lt(TEAL, .4))
        on = seg(u, ks, kn)
        full = u > kn - .01
        x = lerp(150, 430, seg(u, 0, ko + .04))
        hop = 60 * math.sin(PI * seg(u, kn - .02, kn + .07))
        kid(ctx, x, 1500 - hop, 1.95, t, .45, face="laugh" if u < ks else ("wow" if not full else "smile"), look=(.8, 0), walk=13 if u < ko + .03 else 0, suit=on > .55, helmet=full,
            sx=1 + .12 * math.sin(PI * seg(u, kn - .03, kn + .05)))
        bx = lerp(330, 690, seg(u, 0, ko + .05))
        by = 1440 - abs(math.sin(t * 5)) * 190
        felt(ctx, ell(bx, by, 56), CORAL, CREAM, 9, 12, 5)
        felt(ctx, star(bx, by, 30, t * 3), MUST, None, 3)
        if 0 < on < 1 or (ks - .1 < u < kn):                                         # suit parts
            q = seg(u, ks - .08, ks + .05)
            r = lerp(620, 90, q)
            if q < .98:
                for i in range(4):
                    g = .6 + i * PI / 2 + q * 2
                    felt(ctx, ((box(x + r * math.cos(g) - 46, 1180 + r * math.sin(g) - 60, 92, 120, 30)) if i % 2 else ell(x + r * math.cos(g), 1180 + r * math.sin(g), 44, 30)), CREAM, TEAL, 8, 11, 5)
            hy = lerp(470, 1090, seg(u, ks, kn) ** 2)
            if u < kn - .01:
                felt(ctx, ell(x, hy, 176), CREAM, TEAL, 12, 18, 7)
                dot(ctx, x, hy, 142, mix(DTEAL, SKY, .35))
        strip(ctx, "PLAY OUTSIDE?" if u < ks - .03 else "SPACESUIT ON!", W / 2, 245, 128, spring(u + .06, 0, .08) if u < ks - .03 else spring(u, ks - .01, .07), CREAM if u < ks - .03 else MUST, CORAL if u < ks - .03 else DTEAL, rot=-.015)
        return
    cold = seg(u, k6 - .06, kz)
    quilt(ctx, [mix(c, lt(SKY, .5), cold * .55) for c in DAY], 216, 30 * t, 0, 5)
    hills(ctx, 1260, 54, 250, 40 * t, mix(RUST, BUTTER, .35), lt(RUST, .4), 2)
    dome(ctx, 250, 1330, 170, t)
    hills(ctx, 1500, 16, 430, 0, RUST, lt(RUST, .45), 3)
    rocks(ctx, 1640, 0, 9, 5)
    for i in range(10):                                                              # thin wind
        x = (i * 190 + t * 620) % (W + 500) - 250
        sew(ctx, [(x, 620 + i * 83), (x + 70, 612 + i * 83), (x + 150, 624 + i * 83)], CREAM, 8, (22, 16), False, .75)
    shv = 7 * math.sin(t * 48) * cold
    kid(ctx, 480 + shv, 1520, 1.9, t, .45, face="wow" if u < k6 - .05 else "scared", look=(.9, -.1), suit=True, hands=[(-20, 62), (24, 50)] if cold > .3 else [(-104, -40), (108, -60)])
    e = spring(u, ka - .10, .07)
    if u < k6 - .04:                                                                 # air gauge
        ctx.save()
        ctx.translate(850, 860)
        ctx.scale(e, e)
        felt(ctx, ell(0, 0, 160), CREAM, TEAL, 12, 15, 6)
        for a0, a1, c in ((PI, 1.25 * PI, CORAL), (1.25 * PI, 1.6 * PI, MUST), (1.6 * PI, TAU, LEAF)):
            ctx.new_path()
            ctx.arc(0, 24, 96, a0, a1)
            ctx.set_source_rgb(*c)
            ctx.set_line_width(30)
            ctx.set_line_cap(cairo.LINE_CAP_BUTT)
            ctx.stroke()
        g = lerp(TAU - .3, PI + .07, seg(u, ka - .05, ka + .05)) + .03 * math.sin(t * 20)
        yarn(ctx, [(0, 24), (100 * math.cos(g), 24 + 100 * math.sin(g))], 13, DARK, 4, False)
        button(ctx, 0, 24, 20, CORAL)
        strip_letter(ctx, "AIR", 0, 88, 58, DTEAL)
        ctx.restore()
        strip(ctx, "ALMOST NO AIR!", W / 2, 245, 128, spring(u, ka - .11, .06), CORAL, CREAM, rot=.015)
    else:
        k = spring(u, k6 - .05, .07)                                                 # thermometer
        ctx.save()
        ctx.translate(890, 560)
        ctx.scale(k, k)
        felt(ctx, box(-62, 0, 124, 720, 62), CREAM, BLUE, 12, 14, 6)
        felt(ctx, ell(0, 690, 92), CREAM, BLUE, 10, 13, 6)
        dot(ctx, 0, 690, 62, mix(CORAL, BLUE, cold))
        yl = lerp(120, 600, cold)
        yarn(ctx, [(0, 690), (0, yl)], 34, mix(CORAL, BLUE, cold), 0, False)
        for i in range(10):
            ctx.move_to(50, 90 + i * 54)
            ctx.line_to(28, 90 + i * 54)
            ctx.set_source_rgb(*DARK)
            ctx.set_line_width(5)
            ctx.stroke()
        ctx.restore()
        for i in range(12):                                                          # snow-white frost stars
            x, y = (i * 167 + 40 * math.sin(t + i)) % W, (i * 263 + t * 180) % 1300 + 300
            felt(ctx, star(x, y, 26 * cold + 1, t + i, 6, .35), CREAM, None, 4)
        strip(ctx, f"{int(round(lerp(60, -67, cold)))}°F", W / 2, 260, 190, spring(u, k6 - .04, .06), CREAM, BLUE, rot=.012 * math.sin(t * 20))


@scene
def sh7_visit(ctx, u, t, line):
    """Your rocket lands on green Earth; you step out, and gravity squashes you under big felt weights: x 2.6."""
    kv, kc, kw, k2, kh, km = cue(line, "visit", .08), cue(line, "careful", .25), cue(line, "weigh", .45), cue(line, "two", .65), cue(line, "half", .78), cue(line, "much", .92)
    quilt(ctx, [SKY, lt(SKY, .25), lt(SKY, .45), lt(SKY, .6)], 216, 0, 0, 31)
    for i in range(4):
        x = (i * 330 + t * 40) % (W + 400) - 200
        for j in range(3):
            felt(ctx, ell(x + j * 62, 560 + 90 * (i % 3) - 20 * (j == 1), 62 + 12 * (j == 1)), CREAM, None, 6)
    shake = 10 * math.sin(t * 60) * max(0, 1 - abs(u - kw - .03) / .03) if u > kw else 0
    ctx.save()
    ctx.translate(0, shake)
    hills(ctx, 1300, 50, 260, 60, mix(LEAF, SKY, .25), lt(LEAF, .4), 1)
    for i in range(4):
        x = 90 + i * 300
        felt(ctx, box(x - 14, 1250, 28, 120, 8), HAIR, None, 4)
        felt(ctx, ell(x, 1210 + 5 * math.sin(t * 2 + i), 78, 88), mix(LEAF, DTEAL, .25), lt(LEAF, .4), 8, 14, 5)
    hills(ctx, 1480, 14, 420, 10, LEAF, lt(LEAF, .5), 3)
    p = seg(u, -.06, kv + .1)
    rx, ry = lerp(1000, 850, p), lerp(300, 1260, p)
    rocket(ctx, rx, ry, 1.75, t, lerp(.35, 0, p), u < kv + .1, u < kv + .08)
    puff(ctx, rx, 1500, seg(u, kv + .05, kv + .22) * .999, 1.6, CREAM)
    if u > kv + .08:                                                                 # you step out and...
        x = lerp(840, 420, seg(u, kv + .08, kw - .04))
        sq = spring(u, kw + .01, .07)
        q = .34 * sq * (1 + .05 * math.sin(t * 14))
        kid(ctx, x, 1510, 1.85, t, .5, face="smile" if u < kc else ("worried" if u < kw else "grit"), look=(-.6, 0) if u < kw else (0, .6), walk=9 if u < kw - .05 else 0, sx=1 + q * .55, sy=1 - q,
            hands=[(-92, 96), (92, 96)] if sq > .3 else None, feet=[(-62, -8), (62, -8)] if sq > .3 else None)
        top = 1510 - 1.85 * 350 * (1 - q)
        for i, kk in enumerate((kw, k2, kh)):                                        # weights drop on your head
            d = seg(u, kk - .05, kk + .015)
            if d > 0:
                hgt = (118, 118, 78)[i]
                yy = top + 40 - sum((118, 118, 78)[:i + 1]) * .98
                yy = lerp(yy - 1100, yy, d * d)
                wd = (300, 250, 170)[i]
                ctx.save()
                ctx.translate(x + 7 * math.sin(t * 9 + i) * (1 if d >= 1 else 0), yy)
                felt(ctx, [(-wd * .40, 0), (wd * .40, 0), (wd * .52, hgt), (-wd * .52, hgt)] if False else (lambda c, wd=wd, hgt=hgt: (c.move_to(-wd * .40, 0), c.line_to(wd * .40, 0), c.line_to(wd * .52, hgt), c.line_to(-wd * .52, hgt), c.close_path())), (PLUM, DTEAL, CORAL)[i], CREAM, 10, 13, 5)
                strip_letter(ctx, ("1x", "1x", "0.6x")[i], 0, hgt / 2, 62 if i < 2 else 44, CREAM)
                ctx.restore()
    ctx.restore()
    if u < kc - .04:
        strip(ctx, "VISIT EARTH?", W / 2, 245, 140, spring(u + .06, 0, .09), CREAM, BLUE, rot=-.015)
    elif u < kw - .04:
        strip(ctx, "CAREFUL!", W / 2, 245, 160, spring(u, kc - .01, .07), CORAL, CREAM, rot=.03 * math.sin(t * 14))
    elif u < k2 - .04:
        strip(ctx, "YOUR WEIGHT...", W / 2, 245, 124, spring(u, kw - .02, .07), CREAM, PLUM, rot=-.012)
    else:
        strip(ctx, "2.6x THE WEIGHT!", W / 2, 245, 142, spring(u, k2 - .02, .07), CORAL, CREAM, rot=.012)


def germ(ctx, x, y, r, t, col, seed=0):
    for i in range(10):
        g = i * TAU / 10 + .2 * math.sin(t * 4 + seed)
        yarn(ctx, [(x + r * .8 * math.cos(g), y + r * .8 * math.sin(g)), (x + r * 1.35 * math.cos(g + .1 * math.sin(t * 8 + i)), y + r * 1.35 * math.sin(g + .1 * math.sin(t * 8 + i)))], 9, col, 3, False)
        dot(ctx, x + r * 1.38 * math.cos(g + .1 * math.sin(t * 8 + i)), y + r * 1.38 * math.sin(g + .1 * math.sin(t * 8 + i)), 9, lt(col, .3))
    felt(ctx, ell(x, y, r), col, lt(col, .5), 8, 10, 4)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(r / 62, r / 62)
    face_(ctx, t + seed, "laugh", (.4 * math.sin(t * 2 + seed), 0))
    ctx.restore()


@scene
def sh7_germs(ctx, u, t, line):
    """An X-ray cloth shows your thin bones cracking; then grinning felt germs crowd in; then home again on Mars at night."""
    kb, kw, kg, ks, km, kh, kf = cue(line, "bones", .05), cue(line, "weak", .2), cue(line, "germs", .4), cue(line, "sick", .58), cue(line, "mars", .72), cue(line, "home", .85), cue(line, "forever", .93)
    he = cue(line, "harmless", .28)
    if u < he - .015:
        quilt(ctx, [NAVY, mix(NAVY, DTEAL, .5), NAVY], 216, 0, 0, 17)
        for i in range(3):
            y = (t * 420 + i * 700) % 2100 - 100
            ctx.rectangle(0, y, W, 26)
            ctx.set_source_rgba(*SKY, .20)
            ctx.fill()
        felt(ctx, [(330, 1960), (270, 1560), (170, 1370), (210, 1100), (290, 890), (540, 840), (790, 890), (870, 1100), (910, 1370), (810, 1560), (750, 1960)], mix(TEAL, NAVY, .35), lt(TEAL, .4), 10, 18, 5)
        felt(ctx, ell(540, 690, 150, 142), mix(TEAL, NAVY, .2), lt(TEAL, .4), 8, 15, 5)
        bone = CREAM
        felt(ctx, ell(540, 680, 104, 100), bone, None, 5)                             # skull
        for s in (-1, 1):
            dot(ctx, 540 + s * 38, 680, 24 + 2 * math.sin(t * 5), NAVY)
        sew(ctx, [(500, 736), (580, 736)], NAVY, 7, (12, 9), False)
        for i in range(9):
            felt(ctx, box(520, 842 + i * 62, 40, 46, 14), bone, None, 4)
        k = seg(u, kw - .04, kw + .03)
        for i in range(5):
            for s in (-1, 1):
                dy = 26 * k * (i % 2) * s
                yarn(ctx, [(540 + s * 20, 900 + i * 74), (540 + s * 140, 880 + i * 74 + dy), (540 + s * (190 - i * 10), 950 + i * 74 + dy)], 24, bone, 5)
        felt(ctx, [(430, 1400), (540, 1440), (650, 1400), (676, 1480), (590, 1530), (540, 1500), (490, 1530), (404, 1480)], bone, None, 6)
        for s in (-1, 1):
            yarn(ctx, [(540 + s * 78, 1540), (540 + s * 92, 1960)], 44, bone, 6, False)
        for s in (-1, 1):                                                            # arms that break
            j = 30 * k
            yarn(ctx, [(540 + s * 215, 930), (540 + s * 258, 1100)], 36, bone, 6, False)
            yarn(ctx, [(540 + s * (258 + j), 1126 + j * .6), (540 + s * (232 + j * 1.6), 1320 + j)], 36, bone, 6, False)
            if k > .1:
                for q in range(6):
                    g = q * TAU / 6 + .3
                    sew(ctx, [(540 + s * 262 + 52 * math.cos(g), 1112 + 52 * math.sin(g)), (540 + s * 262 + (52 + 56 * k) * math.cos(g), 1112 + (52 + 56 * k) * math.sin(g))], CORAL, 12, (60, 1), False)
        strip(ctx, "YOUR BONES?" if u < kw - .05 else "MAY BE TOO WEAK", W / 2, 245, 124, spring(u + .06, 0, .06) if u < kw - .05 else spring(u, kw - .04, .05), CREAM if u < kw - .05 else CORAL, DTEAL if u < kw - .05 else CREAM, rot=.012)
        return
    if u < km - .055:
        quilt(ctx, [lt(LEAF, .5), lt(LEAF, .4), lt(MUST, .4)], 216, 0, 0, 23)
        hills(ctx, 1520, 14, 420, 0, LEAF, lt(LEAF, .5), 3)
        sick = seg(u, ks - .06, ks + .04)
        sn = math.exp(-((u - ks - .03) / .02) ** 2)
        kid(ctx, 540 + 5 * math.sin(t * 30) * sick, 1540, 2.2, t, .5, face="worried" if u < ks - .04 else "sick", look=(.8 * math.sin(t * 5), -.3), green=.32 * sick, hrot=-.1 + .3 * sn, hands=[(-60, -20), (60, -20)] if u < ks else [(-30, 70), (34, 60)])
        q = spring(u, kg - .05, .10)
        for i, (gx, gy, r, c) in enumerate(((170, 820, 74, CORAL), (915, 760, 66, PLUM), (150, 1200, 60, PLUM), (930, 1150, 78, CORAL), (270, 560, 52, TEAL), (790, 530, 54, MUST), (880, 1440, 56, TEAL), (190, 1470, 58, MUST))):
            d = 1 - q + .05 * math.sin(t * 3 + i) - .10 * sick
            germ(ctx, lerp(gx, gx + (gx - 540) * 1.6, d), lerp(gy, gy + (gy - 1000) * .6, d) + 12 * math.sin(t * 4 + i * 2), r * 1.1, t, c, i * 1.3)
        strip(ctx, "HARMLESS GERMS?" if u < ks - .05 else "YOU COULD GET SICK", W / 2, 245, 112, spring(u, he, .05) if u < ks - .05 else spring(u, ks - .04, .05), CREAM, CORAL if u < ks - .05 else dk(LEAF, .35), rot=-.012)
        return
    quilt(ctx, NIGHT, 216, 8 * t, 0, 6)
    stars(ctx, t, 16, 1000, 12)
    ex, ey = 800, 660 - 20 * u
    earthball(ctx, ex, ey, 70, t, t * .3)
    hills(ctx, 1250, 60, 260, 20, mix(BRICK, PLUM, .4), lt(BRICK, .2), 1)
    k = spring(u, kh - .06, .08)
    dome(ctx, 540, 1470, 330 * (.9 + .1 * k), t, 1)
    hills(ctx, 1480, 14, 430, 0, RUST, lt(RUST, .45), 3)
    kid(ctx, 300, 1580, 1.55, t, .6, face="smile", look=(.8, -.9), suit=True, hands=[(-90, 60), (106, -84 + 16 * math.sin(t * 8))])
    for i in range(5):                                                               # hearts of smoke from the chimney
        q = (t * .35 + i / 5) % 1
        hx, hy, hr = 660 + 60 * math.sin(q * 5 + i), 1130 - 420 * q, 34 * (1 - q * .4)
        felt(ctx, lambda c, hx=hx, hy=hy, hr=hr: (c.move_to(hx, hy + hr), c.curve_to(hx - hr * 1.8, hy - hr * .3, hx - hr * .8, hy - hr * 1.4, hx, hy - hr * .4), c.curve_to(hx + hr * .8, hy - hr * 1.4, hx + hr * 1.8, hy - hr * .3, hx, hy + hr), c.close_path()), CORAL, None, 5, a=1 - q * .6)
    strip(ctx, "HOME SWEET MARS", W / 2, 245, 114, spring(u, km - .03, .06), CREAM, RUST, rot=-.012)
    strip(ctx, "FOREVER?", W / 2, 410, 124, spring(u, kf - .03, .05), CORAL, CREAM, rot=.02)


@scene
def sh7_end(ctx, u, t, line):
    """A baby mobile turns: Earth on one side, Mars on the other, you swing on the star between them and point at both."""
    kb, ke, km, kc, ks = cue(line, "so", .0), cue(line, "earth", .1), cue(line, "mars", .2), cue(line, "comment", .52), cue(line, "subscribe", .75)
    quilt(ctx, [mix(PLUM, CREAM, .25), mix(PLUM, CORAL, .4), mix(CORAL, BUTTER, .5), BUTTER], 216, 12 * t, 0, 41)
    stars(ctx, t, 12, 1700, 15)
    tip = .10 * math.sin(t * 1.7) + .12 * (spring(u, km, .12) - spring(u, ke, .12) * (1 - seg(u, km - .04, km)))
    yarn(ctx, [(540, -20), (540, 640)], 12, CREAM, 5, False)
    ctx.save()
    ctx.translate(540, 640)
    ctx.rotate(tip)
    felt(ctx, box(-400, -20, 800, 40, 20), HAIR, BUTTER, 10, 12, 4)
    ctx.restore()
    for sd, nm, kk in ((-1, "EARTH", ke), (1, "MARS", km)):
        ax, ay = 540 + sd * 340 * math.cos(tip), 640 + sd * 340 * math.sin(tip)
        bx, by = ax + 24 * math.sin(t * 1.9 + sd), ay + 300
        yarn(ctx, [(ax, ay), (bx, by - 120)], 9, CREAM, 4, False)
        e = spring(u, kk - .01, .08)
        r = 128 + 34 * e * (1 - seg(u, kk + .12, kk + .3))
        (earthball if sd < 0 else marsball)(ctx, bx, by, r, t, .2 * math.sin(t))
        if u > kk - .03:
            label(ctx, nm + "?", bx, by + 215, 76, e, CREAM, BLUE if sd < 0 else RUST, .03 * sd)
    sx, sy = 540 + 26 * math.sin(t * 1.7), 1320
    for sd in (-1, 1):
        yarn(ctx, [(540, 660), (sx + sd * 96, sy)], 8, CREAM, 4, False)
    felt(ctx, box(sx - 130, sy - 14, 260, 42, 20), MUST, CORAL, 9, 12, 4)             # swing seat
    lk = -.9 if u < km - .02 else .9
    ctx.save()
    kid(ctx, sx, sy + 78, 1.24, t, .35, face="laugh" if u > kc else "smile", look=(lk if u < kc else 0, -.5), rot=.07 * math.sin(t * 1.7), feet=[(-34 + 12 * math.sin(t * 4), 20), (34 + 12 * math.sin(t * 4), 20)],
        hands=[(-96, -70 if ke - .03 < u < km - .03 or u > kc else 40), (96, -70 + 14 * math.sin(t * 10) if u > km - .03 else 40)])
    ctx.restore()
    strip(ctx, "BORN ON", W / 2, 220, 110, spring(u, max(0, kb - .12), .07), CREAM, PLUM, rot=-.012)
    strip(ctx, "EARTH OR MARS?", W / 2, 385, 128, spring(u, ke - .03, .07), CORAL, CREAM, rot=.012)
    if u > kc - .02:
        strip(ctx, "COMMENT BELOW", W / 2, 545, 84, spring(u, kc, .07), MUST, DTEAL)
    if u > ks - .04:
        ctx.save()
        ctx.translate(W / 2, 1492)
        ctx.scale(1.45, 1.45)
        subscribe_button(ctx, 0, 0, seg(u, ks - .04, 1.0))
        ctx.restore()


@scene
def thumb_sh7(ctx, th):
    """Cover: baby you on Mars, Earth far away."""
    t = 1.25
    quilt(ctx, NIGHT, 216, 30, 0, 2)
    stars(ctx, t, 16, 1100)
    earthball(ctx, 850, 690, 110, t, .2)
    hills(ctx, 1330, 60, 260, 40, mix(BRICK, PLUM, .35), lt(BRICK, .25), 1)
    hills(ctx, 1500, 34, 420, 300, RUST, lt(RUST, .45), 4)
    rocks(ctx, 1580, 30, 4, 6)
    bundle(ctx, 480, 1180, 2.3, t, "wow", (.8, -.8), -.04, (150, -110))
    strip(ctx, "BORN ON", W / 2, 245, 150, 1, CREAM, CORAL, rot=-.02)
    strip(ctx, "MARS?", W / 2, 465, 200, 1, CORAL, CREAM, rot=.02)
