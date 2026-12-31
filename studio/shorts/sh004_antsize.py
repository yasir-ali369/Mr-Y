"""Short 004 - What If You Shrank to the Size of an Ant?
Look: CLAYMATION. Everything is a lump of plasticine: puffy shapes with a soft light from the top left, dented surface,
12 pictures a second like real stop motion, a macro kitchen with giant breakfast things. Pistachio, raspberry, tangerine,
cobalt and butter. Hero ("you"): girl with a dark top bun, yellow T-shirt, cobalt overalls, raspberry boots - always."""
import functools
import math
import random

import cairocffi as cairo
import numpy as np

from ..draw import H, W, lerp, note_text, seg, subscribe_button
from ..scenes import cue, scene

PI, TAU = math.pi, 2 * math.pi
PIST = (0.66, 0.82, 0.52)
MOSS = (0.36, 0.60, 0.36)
RASP = (0.88, 0.20, 0.42)
TANG = (0.98, 0.56, 0.18)
COB = (0.18, 0.36, 0.78)
BUTTER = (0.99, 0.86, 0.45)
MILK = (0.99, 0.96, 0.89)
WOOD = (0.86, 0.62, 0.40)
COCO = (0.33, 0.17, 0.13)
SKIN = (0.93, 0.68, 0.50)
HAIR = (0.20, 0.12, 0.13)
AQUA = (0.36, 0.74, 0.95)
ICE = (0.76, 0.92, 1.0)
ANT = (0.62, 0.20, 0.14)
DARK = (0.12, 0.07, 0.10)
WHT = (1, 1, 1)


def mix(a, b, k):
    return tuple(lerp(x, y, k) for x, y in zip(a, b))


# ------------------------------------------------------------------------------------------------ clay
def clay(ctx, f, col, h=16, sh=14, a=1.0, gloss=0.0):
    """One lump: shadow on what is behind, colour, dark side bottom right, light side top left. f(ctx) builds the path."""
    if sh:
        for k in (1.0, 0.66, 0.33):
            ctx.save()
            ctx.translate(sh * 0.55 * k, sh * k)
            ctx.new_path()
            f(ctx)
            ctx.restore()
            ctx.set_source_rgba(0.10, 0.05, 0.10, 0.11 * a)
            ctx.fill()
    ctx.new_path()
    f(ctx)
    ctx.set_source_rgba(*col, a)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    for i in (1, 2, 3, 4):
        d = h * i / 4
        for sg, cc, al in ((-1, mix(col, (0.10, 0.02, 0.16), 0.75), 0.17), (1, WHT, 0.13)):
            ctx.new_path()
            ctx.rectangle(-9000, -9000, 18000, 18000)
            ctx.save()
            ctx.translate(sg * d * 0.75, sg * d)
            f(ctx)
            ctx.restore()
            ctx.set_source_rgba(*cc, al * a)
            ctx.fill()
    ctx.restore()
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    ctx.new_path()
    if gloss:
        ctx.save()
        f(ctx)
        ctx.clip()
        ctx.restore()


def ell(x, y, rx, ry=None, rot=0.0):
    ry = rx if ry is None else ry

    def f(c):
        c.save()
        c.translate(x, y)
        c.rotate(rot)
        c.scale(max(0.01, rx), max(0.01, ry))
        c.new_sub_path()
        c.arc(0, 0, 1, 0, TAU)
        c.close_path()
        c.restore()
    return f


def box(x, y, w, h, r):
    def f(c):
        c.new_sub_path()
        c.arc(x + w - r, y + r, r, -PI / 2, 0)
        c.arc(x + w - r, y + h - r, r, 0, PI / 2)
        c.arc(x + r, y + h - r, r, PI / 2, PI)
        c.arc(x + r, y + r, r, PI, 1.5 * PI)
        c.close_path()
    return f


def lump(pts):
    """Smooth closed blob through the middle of the edges."""
    def f(c):
        m = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(pts, pts[1:] + pts[:1])]
        c.move_to(*m[-1])
        for p, e, q in zip(pts, m, [m[-1]] + m[:-1]):
            c.curve_to(q[0] + (p[0] - q[0]) * .67, q[1] + (p[1] - q[1]) * .67, e[0] + (p[0] - e[0]) * .67, e[1] + (p[1] - e[1]) * .67, *e)
        c.close_path()
    return f


def noodle(ctx, pts, w, col, sh=8, a=1.0):
    """Rolled clay sausage: arms, legs, antennae."""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for dx, dy, ww, cc, al in ((sh * .55, sh, w, (0.10, 0.05, 0.10), 0.25), (0, 0, w, mix(col, (0.10, 0.02, 0.16), 0.36), 1),
                               (-w * .06, -w * .07, w * .80, col, 1), (-w * .16, -w * .18, w * .22, mix(col, WHT, 0.45), 0.7)):
        ctx.set_line_width(max(0.5, ww))
        ctx.set_source_rgba(*cc, al * a)
        ctx.move_to(pts[0][0] + dx, pts[0][1] + dy)
        if len(pts) == 3:
            (x0, y0), (x1, y1), (x2, y2) = pts
            ctx.curve_to(x0 + (x1 - x0) * .9 + dx, y0 + (y1 - y0) * .9 + dy, x2 + (x1 - x2) * .9 + dx, y2 + (y1 - y2) * .9 + dy, x2 + dx, y2 + dy)
        else:
            for p in pts[1:]:
                ctx.line_to(p[0] + dx, p[1] + dy)
        ctx.stroke()


_TEX = None


def surface(ctx, t):
    """Thumb dents and grain of the plasticine over the whole picture; changes 6 times a second (hand-made feel)."""
    global _TEX
    if _TEX is None:
        rng = np.random.default_rng(4)
        h, w = H // 3 + 40, W // 3 + 40
        n = np.zeros((h, w))
        for step, amp in ((26, 1.0), (9, 0.7), (3, 0.45)):
            g = rng.standard_normal((h // step + 3, w // step + 3))
            yy, xx = np.mgrid[0:h, 0:w] / step
            y0, x0 = yy.astype(int), xx.astype(int)
            fy, fx = yy - y0, xx - x0
            fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
            n += amp * ((g[y0, x0] * (1 - fx) + g[y0, x0 + 1] * fx) * (1 - fy) + (g[y0 + 1, x0] * (1 - fx) + g[y0 + 1, x0 + 1] * fx) * fy)
        e = np.roll(n, 1, 0) + np.roll(n, 1, 1) - 2 * n                     # light from the top left = relief
        a = np.clip(np.abs(e) * 36, 0, 46).astype(np.uint8)
        px = np.zeros((h, w, 4), np.uint8)
        px[..., 3] = a
        for c in range(3):
            px[..., c] = np.where(e < 0, a, 0)
        _TEX = cairo.ImageSurface.create_for_data(bytearray(px.tobytes()), cairo.FORMAT_ARGB32, w, h, w * 4)
    k = int(t * 6) % 3
    ctx.save()
    ctx.scale(3, 3)
    ctx.set_source_surface(_TEX, -(k * 11 % 23), -(k * 7 % 19))
    ctx.paint_with_alpha(0.8)
    ctx.restore()


def stopmotion(fn):
    """12 pictures a second + the clay surface on top."""
    @functools.wraps(fn)
    def g(ctx, u, t, line):
        tq = int(t * 12 + 0.001) / 12
        fn(ctx, min(1.0, tq / line["_d"]), tq, line)
        surface(ctx, t)
    return g


def font(ctx, size):
    ctx.select_font_face("Archivo Black", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(max(1, size))


def words(ctx, s, x, y, size, col=RASP, k=1.0, t=0.0, max_w=960, rot=0.0):
    """Fat clay letters on a milk-white clay slab, pressed on one after the other. (x, y) = centre."""
    if k <= 0.03:
        return
    font(ctx, size)
    adv = [ctx.text_extents(c)[4] for c in s]
    tot = sum(adv)
    if tot > max_w - size * .5:
        size *= (max_w - size * .5) / tot
        font(ctx, size)
        adv = [ctx.text_extents(c)[4] for c in s]
        tot = sum(adv)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    b = min(1, k * 1.8)
    b *= 1 + 0.18 * math.sin(b * PI)
    ctx.scale(b, b)
    clay(ctx, box(-tot / 2 - size * .28, -size * .62, tot + size * .56, size * 1.24, size * .34), MILK, 14, 16)
    note_text(ctx, s, -tot / 2, -size * .36, tot / 2, size * .36, k)
    cx, n = -tot / 2, len(s)
    for i, c in enumerate(s):
        q = min(1.0, max(0.0, k * 1.9 - 0.9 * i / n))
        if c != " " and q > 0.03:
            z = q * (1 + 0.5 * math.sin(q * PI))
            ctx.save()
            ctx.translate(cx + adv[i] / 2, 0)
            ctx.rotate(0.035 * math.sin(i * 2.4 + int(t * 6)))
            ctx.scale(z, z)
            font(ctx, size)

            def f(cc, c=c, i=i):
                cc.move_to(-adv[i] / 2, size * .345)
                cc.text_path(c)
            clay(ctx, f, col, size * .055, size * .05)
            ctx.restore()
        cx += adv[i]
    ctx.restore()
    ctx.new_path()


def pop(u, c, d=0.09):
    return seg(u, c - 0.02, c + d)


def cam(ctx, cx, cy, z, rot=0.0):
    ctx.translate(W / 2, H / 2)
    ctx.rotate(rot)
    ctx.scale(z, z)
    ctx.translate(-cx, -cy)


# ------------------------------------------------------------------------------------------------ the hero ("you")
def ik(x0, y0, x1, y1, a, bend):
    d = max(1.0, math.hypot(x1 - x0, y1 - y0))
    if d > 2 * a:
        x1, y1, d = x0 + (x1 - x0) * 2 * a / d, y0 + (y1 - y0) * 2 * a / d, 2 * a
    m = math.sqrt(max(0.0, a * a - d * d / 4))
    return (x0 + x1) / 2 - bend * m * (y1 - y0) / d, (y0 + y1) / 2 + bend * m * (x1 - x0) / d, x1, y1


def hero(ctx, x, y, s, t, hands=None, feet=None, face="smile", rot=0.0, look=(0, 0), turn=0.0, walk=0.0, cold=0.0, squash=0.0,
         flip=1, wave=False, sh=10, pivot=0):
    """(x, y) = ground under her boots; about 3.5 * s tall. hands/feet = target points in her own units (100 = s).
    turn -1..1 = which way the face points; pivot = turning point above the ground (for tumbling)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s / 100 * flip * (1 + 0.25 * squash), s / 100 * (1 - 0.35 * squash))
    if rot:
        ctx.translate(0, -pivot)
        ctx.rotate(rot * flip)
        ctx.translate(0, pivot)
    br = 2.5 * math.sin(t * 5)
    if cold:
        ctx.translate(4 * cold * math.sin(t * 47), 0)
    skin = mix(SKIN, (0.42, 0.68, 1.0), 0.72 * cold)
    if walk:
        g = t * walk
        feet = [(sd * 14 + 44 * math.sin(g + (0 if sd > 0 else PI)), -10 - 26 * max(0, math.cos(g + (0 if sd > 0 else PI)))) for sd in (-1, 1)]
        br += 5 * abs(math.sin(g))
        if hands is None:
            hands = [(sd * 34 - 40 * sd * sd * math.sin(g + (0 if sd > 0 else PI)), -120) for sd in (-1, 1)]
    feet = feet or [(-26, -10), (26, -10)]
    hands = hands or [(-72, -120 + br), (72, -120 - br)]
    if wave:
        hands = [hands[0], (92 + 16 * math.sin(t * 13), -292)]
    for sd, (fx, fy) in zip((-1, 1), feet):                                          # legs + boots
        kx, ky, fx, fy = ik(sd * 21, -112 - br, fx, fy - 12, 52, -sd if not walk else -1)
        noodle(ctx, [(sd * 21, -112 - br), (kx, ky), (fx, fy)], 34, COB, sh * .7)
        clay(ctx, ell(fx + 6 * (turn or sd), fy + 9, 27, 17), RASP, 9, sh * .7)
    hx, hy = 0, -272 - br
    clay(ctx, ell(-6 * turn, hy - 66, 28 + math.sin(t * 6), 26), HAIR, 10, sh)       # bun
    clay(ctx, ell(-5 * turn, hy - 8, 68, 66), HAIR, 16, sh)                          # hair behind the head

    def arm(sd):
        ex, ey, ax, ay = ik(sd * 41, -196 - br, *hands[0 if sd < 0 else 1], 52, sd)
        noodle(ctx, [(sd * 41, -196 - br), (ex, ey), (ax, ay)], 26, skin, sh * .7)
        noodle(ctx, [(sd * 41, -196 - br), (lerp(sd * 41, ex, .55), lerp(-196 - br, ey, .55))], 34, BUTTER, 0)
        clay(ctx, ell(ax, ay, 17), skin, 7, sh * .5)
    arm(-1)
    clay(ctx, lump([(-52, -216 - br), (0, -226 - br), (52, -216 - br), (58, -150), (50, -92), (0, -84), (-50, -92), (-58, -150)]), BUTTER, 18, sh)
    clay(ctx, lump([(-40, -176 - br), (0, -180 - br), (40, -176 - br), (58, -138), (54, -84), (0, -76), (-54, -84), (-58, -138)]), COB, 16, 4)
    for sd in (-1, 1):
        noodle(ctx, [(sd * 30, -168 - br), (sd * 32, -214 - br)], 13, COB, 0)
        clay(ctx, ell(sd * 28, -160 - br, 7), BUTTER, 4, 2)
    clay(ctx, box(-20, -140 - br, 40, 30, 9), mix(COB, WHT, 0.18), 6, 3)
    arm(1)
    clay(ctx, ell(0, hy, 60, 57), skin, 20, 5)                                       # head
    clay(ctx, lump([(-62, hy + 2), (-60, hy - 48), (0, hy - 74), (60, hy - 48), (62, hy + 2), (44, hy - 24), (8 + 16 * turn, hy - 40), (-40, hy - 22)]), HAIR, 10, 3)
    fx = 17 * turn
    blink = (t % 2.9) < 0.13 and face not in ("wow", "scared")
    big = {"wow": 1.25, "scared": 1.3}.get(face, 1.0)
    for sd in (-1, 1):
        ex, ey = fx + sd * 23, hy + 2
        if blink or face == "bliss":
            ctx.set_line_width(6)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_source_rgb(*DARK)
            ctx.arc(ex, ey + 5, 11, PI * 1.1, PI * 1.9)
            ctx.stroke()
        else:
            clay(ctx, ell(ex, ey, 15 * big, 17 * big), WHT, 5, 3)
            clay(ctx, ell(ex + 5 * look[0], ey + 6 * look[1], 8), DARK, 3, 0)
            ctx.arc(ex + 5 * look[0] - 3, ey + 6 * look[1] - 3, 2.6, 0, TAU)
            ctx.set_source_rgb(1, 1, 1)
            ctx.fill()
        lift = {"wow": -9, "scared": -8, "mad": 5, "effort": 5}.get(face, 0)
        tilt = {"mad": 6, "effort": 6, "scared": -6}.get(face, 0) * sd
        noodle(ctx, [(ex - 11, ey - 24 + lift + tilt), (ex + 11, ey - 24 + lift - tilt)], 6, HAIR, 0)
        ctx.arc(fx + sd * 40, hy + 24, 10, 0, TAU)
        ctx.set_source_rgba(*RASP, 0.35 * (1 - cold))
        ctx.fill()
    clay(ctx, ell(fx * 1.25, hy + 14, 7, 6), mix(skin, RASP, 0.2), 3, 2)
    my = hy + 33
    if face in ("wow", "yell"):
        q = 1.0 if face == "wow" else 1.35 + 0.25 * math.sin(t * 20)
        clay(ctx, ell(fx, my + 2, 11 * q, 12 * q), (0.45, 0.06, 0.14), 4, 0)
    elif face in ("scared", "effort"):
        clay(ctx, box(fx - 17, my - 6, 34, 13, 5), WHT, 3, 2)
        ctx.set_source_rgba(*DARK, 0.6)
        ctx.set_line_width(2)
        for i in range(-1, 2):
            ctx.move_to(fx + i * 9, my - 5)
            ctx.line_to(fx + i * 9, my + 6)
        ctx.stroke()
    elif face == "chew":
        clay(ctx, ell(fx, my, 13 + 4 * math.sin(t * 22), 7), (0.45, 0.06, 0.14), 3, 0)
        for sd in (-1, 1):
            clay(ctx, ell(fx + sd * 38, my - 4, 15 + 3 * math.sin(t * 22)), skin, 7, 0)
    elif face == "mad":
        noodle(ctx, [(fx - 13, my + 5), (fx, my - 5), (fx + 13, my + 5)], 5, (0.45, 0.06, 0.14), 0)
    else:
        clay(ctx, lambda c: (c.new_sub_path(), c.arc(fx, my - 6, 19, 0.12, PI - 0.12), c.close_path()), (0.45, 0.06, 0.14), 4, 0)
    ctx.restore()


# ------------------------------------------------------------------------------------------------ ant + kitchen things
def ant(ctx, x, y, s, t, flip=1, walk=1.0, col=ANT, mouth=0.0, sniff=0.0, look=(0.6, 0)):
    """Clay ant facing right (flip=-1: left); (x, y) = ground under it, about 2.1 * s tall."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s / 100 * flip, s / 100)
    b = 4 * abs(math.sin(t * 9 * walk)) if walk else 2 * math.sin(t * 4)
    dk = mix(col, DARK, 0.35)
    for far in (True, False):
        for i in range(3):
            g = t * 13 * walk + i * 2.1 + (PI if far else 0)
            hx = -34 + i * 38
            fx = hx + (i - 1) * 62 + (24 * math.sin(g) if walk else 0)
            fy = -4 - (20 * max(0, math.cos(g)) if walk else 0) - (14 if far else 0)
            noodle(ctx, [(hx, -84 - b), ((hx + fx) / 2 + (i - 1) * 18, -140 - b), (fx, fy)], 15, mix(dk, DARK, 0.3) if far else dk, 5)
        if far:
            clay(ctx, ell(-122, -104 - b, 82, 60, -0.18), col, 24, 12)
            for k in range(2):
                ctx.save()
                ell(-122, -104 - b, 82, 60, -0.18)(ctx)
                ctx.clip()
                noodle(ctx, [(-150 + k * 42, -170), (-134 + k * 42, -40)], 12, dk, 0, 0.55)
                ctx.restore()
            clay(ctx, ell(0, -92 - b, 58, 42), col, 18, 10)
    hx, hy = 96 + 10 * sniff, -126 - b + 5 * math.sin(t * 7)
    for k, sd in enumerate((-1, 1)):
        w = 8 * math.sin(t * 8 + k * 1.6)
        noodle(ctx, [(hx + 8 + 14 * k, hy - 38), (hx + 34 + 26 * k, hy - 116), (hx + 92 + 26 * k + w, hy - 104 + w + 26 * sniff)], 11, dk, 5)
    clay(ctx, ell(hx, hy, 56, 50), col, 20, 10)
    for sd in (0, 1):
        o = 0.25 + 0.5 * mouth * abs(math.sin(t * 10))
        noodle(ctx, [(hx + 40, hy + 28 + 8 * sd), (hx + 70, hy + 18 + 26 * sd * (1 + o)), (hx + 66 - 12 * sd, hy + 26 + 20 * sd)], 12, dk, 3)
    clay(ctx, ell(hx + 6, hy - 14, 16, 18), WHT, 5, 3)
    clay(ctx, ell(hx + 34, hy - 14, 13, 16), WHT, 5, 3)
    for ex in (hx + 6, hx + 34):
        clay(ctx, ell(ex + 6 * look[0], hy - 14 + 6 * look[1], 8), DARK, 3, 0)
    ctx.restore()


def cereal(ctx, x, y, r, col=TANG, rot=0.0, sq=1.0, sh=14, front=None):
    """A ring of breakfast cereal. front=True/False draws only the lower/upper half (something can sit in the hole)."""
    ctx.save()
    if front is not None:
        ctx.rectangle(-9000, y if front else -9000, 18000, 9000 + (0 if front else y))
        ctx.clip()

    def f(c):
        ell(x, y, r, r * sq, rot)(c)
        c.save()
        c.translate(x, y)
        c.rotate(rot)
        c.scale(1, sq)
        c.new_sub_path()
        c.arc_negative(0, 0, r * .40, TAU, 0)
        c.close_path()
        c.restore()
    clay(ctx, f, col, r * .2, sh)
    rnd = random.Random(int(r))
    for i in range(9):
        g, q = i * TAU / 9 + rnd.random() * .4 + rot, r * rnd.uniform(.58, .84)
        ctx.arc(x + q * math.cos(g), y + q * math.sin(g) * sq, r * .035, 0, TAU)
        ctx.set_source_rgba(*mix(col, MILK, .6), 0.9)
        ctx.fill()
    ctx.restore()


def mug(ctx, x, y, s, t):
    clay(ctx, lambda c: (box(x + 150 * s, y - 330 * s, 160 * s, 220 * s, 80 * s)(c), c.new_sub_path(), c.arc_negative(x + 220 * s, y - 220 * s, 42 * s, TAU, 0), c.close_path()), RASP, 24 * s, 20 * s)
    clay(ctx, box(x - 200 * s, y - 440 * s, 400 * s, 440 * s, 60 * s), RASP, 46 * s, 26 * s)
    clay(ctx, ell(x, y - 432 * s, 196 * s, 34 * s), mix(RASP, DARK, .35), 12 * s, 0)
    clay(ctx, ell(x, y - 424 * s, 172 * s, 22 * s), COCO, 6 * s, 0)
    for i in range(3):                                                              # steam
        q = (t * .35 + i / 3) % 1
        clay(ctx, ell(x - 90 * s + i * 90 * s + 22 * s * math.sin(t * 3 + i), y - (470 + 190 * q) * s, (22 + 26 * q) * s), MILK, 8 * s, 0, 0.75 * (1 - q))
    clay(ctx, lump([(x, y - 130 * s), (x - 90 * s, y - 210 * s), (x - 84 * s, y - 290 * s), (x - 30 * s, y - 300 * s), (x, y - 262 * s), (x + 30 * s, y - 300 * s), (x + 84 * s, y - 290 * s), (x + 90 * s, y - 210 * s)]), BUTTER, 16 * s, 8 * s)


def berry(ctx, x, y, r):
    clay(ctx, ell(x, y - r, r), (0.30, 0.34, 0.68), r * .4, 14)
    for i in range(5):
        g = -PI / 2 + (i - 2) * .5
        noodle(ctx, [(x, y - r * 1.55), (x + r * .42 * math.cos(g), y - r * 1.55 + r * .3 * math.sin(g))], r * .13, (0.20, 0.22, 0.48), 0)


def sugar(ctx, x, y, s, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    clay(ctx, box(-s / 2, -s, s, s, s * .14), WHT, s * .14, 14)
    ctx.restore()


def crumb(ctx, x, y, s, seed=1, col=WOOD):
    r = random.Random(seed)
    clay(ctx, lump([(x + s * r.uniform(.75, 1.1) * math.cos(i * TAU / 8), y - s * .8 + s * r.uniform(.65, .95) * math.sin(i * TAU / 8)) for i in range(8)]), col, s * .3, s * .14)


def kitchen(ctx, t, y=1180, shift=0.0, wall=PIST, night=0.0):
    """Macro kitchen: pistachio wall, window with moving clouds, shelf with jars (far = paler). y = table edge."""
    wall = mix(wall, (0.20, 0.30, 0.52), night)
    ctx.set_source_rgb(*wall)
    ctx.paint()
    ctx.save()
    ctx.translate(-shift, 0)
    for i in range(-1, 9):                                                          # wall tiles pressed into the clay
        for j in range(8):
            clay(ctx, box(i * 190 + (95 if j % 2 else 0), y - 1300 + j * 170, 178, 158, 26), mix(wall, WHT, 0.07 + .05 * ((i * 3 + j) % 3)), 9, 0)
    wx, wy = 700, y - 800
    clay(ctx, box(wx - 260, wy - 210, 520, 440, 40), MILK, 20, 18)
    ctx.save()
    box(wx - 222, wy - 172, 444, 364, 22)(ctx)
    ctx.clip()
    ctx.set_source_rgb(*mix(AQUA, (0.10, 0.12, 0.30), night))
    ctx.paint()
    clay(ctx, ell(wx + 120, wy - 80, 56), mix(BUTTER, MILK, night), 16, 0)
    for i in range(3):
        cx = wx - 330 + (i * 260 + t * 46) % 700
        for dx, r in ((-44, 34), (0, 48), (46, 32)):
            clay(ctx, ell(cx + dx, wy - 20 + i * 44, r, r * .8), WHT, 12, 0)
    clay(ctx, ell(wx - 120, wy + 240, 260, 130), MOSS, 20, 0)
    ctx.restore()
    noodle(ctx, [(wx, wy - 180), (wx, wy + 200)], 22, MILK, 4)
    clay(ctx, box(-60, y - 470, 460, 34, 14), mix(WOOD, wall, .25), 10, 14)          # shelf
    for i, (c, hh) in enumerate(((TANG, 150), (COB, 118), (RASP, 170))):
        x = 40 + i * 122
        clay(ctx, box(x - 46, y - 470 - hh, 92, hh, 24), mix(c, wall, .3), 18, 10)
        clay(ctx, box(x - 40, y - 494 - hh, 80, 34, 12), mix(MILK, wall, .2), 8, 6)
    ctx.restore()


def table(ctx, y=1180, shift=0.0, col=WOOD):
    clay(ctx, box(-200, y, W + 400, H - y + 300, 40), col, 30, -14)
    for i in range(9):
        yy = y + 46 + i * i * 12 + i * 34
        q = (i * 390 - shift * (1 + i * .16)) % 1500 - 300
        noodle(ctx, [(q, yy), (q + 250, yy + 6), (q + 470, yy)], 7 + i, mix(col, COCO, .20), 0, .7)


def dust(ctx, x, y, k, n=9, s=1.0, col=MILK, seed=2):
    if 0 < k < 1:
        r = random.Random(seed)
        for i in range(n):
            g, q = -PI * r.random(), (60 + 210 * r.random()) * s * (1 - (1 - k) ** 2)
            clay(ctx, ell(x + q * math.cos(g) * 1.3, y + q * math.sin(g) * .7, (34 - 26 * k) * s * r.uniform(.6, 1.2)), col, 8, 5, 1 - k * k)


def drop(ctx, x, y, r, t, wob=1.0, a=0.62, face=False):
    """Water drop resting on the ground at (x, y): wobbling dome, bright edge and highlights."""
    pts = []
    for i in range(14):
        g = i * TAU / 14
        q = r * (1 + .035 * wob * math.sin(g * 3 + t * 9) + .03 * wob * math.sin(g * 2 - t * 7))
        pts.append((x + q * 1.06 * math.cos(g), y - r * .94 + q * .98 * math.sin(g)))
    f = lump(pts)
    for k in (1.0, .5):
        ell(x + 20 * k, y, r * .95, r * .13 * k + 8)(ctx)
        ctx.set_source_rgba(.10, .05, .10, .13)
        ctx.fill()
    f(ctx)
    rg = cairo.RadialGradient(x - r * .2, y - r * 1.2, r * .1, x, y - r * .9, r * 1.1)
    rg.add_color_stop_rgba(0, *mix(ICE, WHT, .4), a * .55)
    rg.add_color_stop_rgba(.75, *AQUA, a)
    rg.add_color_stop_rgba(1, *mix(AQUA, COB, .55), min(1, a + .25))
    ctx.set_source(rg)
    ctx.fill()
    clay(ctx, ell(x - r * .42, y - r * 1.36, r * .20, r * .11, -.6), WHT, 4, 0, .95)
    clay(ctx, ell(x - r * .62, y - r * 1.05, r * .06, r * .09, .2), WHT, 2, 0, .9)
    ctx.set_line_width(r * .05)
    ctx.set_source_rgba(1, 1, 1, .6)
    ctx.arc(x, y - r * .92, r * .82, .25, 1.1)
    ctx.stroke()


# ------------------------------------------------------------------------------------------------ scenes
@scene
@stopmotion
def sh4_hook(ctx, u, t, line):
    """You stand on the kitchen table, shrink with a pop, the camera dives down to you, a real ant walks up beside you."""
    k0, k1, k2, k3 = cue(line, "shrank", .3), cue(line, "ant", .52), cue(line, "could", .6), cue(line, "survive", .8)
    q = seg(u, k0 - .05, k0 + .13)
    z = seg(u, k0 + .10, k1 + .06)
    size = lerp(262, 26, q)
    ctx.save()
    cx, cy, zz = lerp(540, 552, z), lerp(960, 1262, z), lerp(1, 6.6, z ** 1.5)
    ctx.translate(W / 2, lerp(H / 2, 1080, z))
    ctx.scale(zz, zz)
    ctx.translate(-cx, -cy)
    kitchen(ctx, t, 1180)
    table(ctx, 1180)
    mug(ctx, 850, 1250, .62, t)
    clay(ctx, ell(210, 1330, 190, 50), MILK, 18, 16)                                  # plate
    for i, (x, y, c) in enumerate(((140, 1306, TANG), (232, 1322, BUTTER), (290, 1300, RASP))):
        cereal(ctx, x, y, 36, c, i, .8, 8)
    cereal(ctx, 655, 1296, 34, TANG, 0, .82, 6)
    crumb(ctx, 470, 1300, 12, 3)
    crumb(ctx, 612, 1310, 9, 5, BUTTER)
    spin = q * TAU * 2 if q < 1 else 0
    hero(ctx, 548, 1300, size, t, face="wow" if u > .1 else "smile", rot=.10 * math.sin(spin * 2) * (1 - q), look=(0, 1 if u < k1 else -.4),
         hands=[(-100, -230 + 24 * math.sin(t * 16)), (100, -230 - 24 * math.sin(t * 16))] if q < 1 else [(-54, -262), (54, -262)] if u < k2 + .1 else None, sh=6, squash=.4 * math.sin(q * PI * 3) * (q < 1))
    if u > k1 - .1:
        e = seg(u, k1 - .1, k1 + .14)
        ant(ctx, lerp(440, 487, e), 1303, 27, t, 1, 1.0 if e < 1 else 0)
    if 0 < q < 1:
        for i in range(14):
            g = i * TAU / 14
            r = 60 + 420 * q
            clay(ctx, ell(548 + r * math.cos(g), 1000 + 260 * q + r * .9 * math.sin(g), 22 * (1 - q) + 3), (BUTTER, RASP, AQUA)[i % 3], 6, 5)
    ctx.restore()
    if u < k1 - .04:
        words(ctx, "HOLD ON!", W / 2, 250, 150, COB, seg(u, -.03, .08), t, rot=-.03)
    else:
        words(ctx, "ANT SIZE!", W / 2, 250, 160, RASP, pop(u, k1), t, rot=-.03)
    words(ctx, "SURVIVE A DAY?", W / 2, 450, 104, COB, pop(u, k2 + .08), t, rot=.02)


@scene
@stopmotion
def sh4_fall(ctx, u, t, line):
    """Edge of the kitchen table: you slip, tumble down past the table leg, hit the floor - and simply stand up and walk off."""
    k0, k1, k2, k3 = cue(line, "slip", .2), cue(line, "splat", .5), cue(line, "nope", .62), cue(line, "walk", .82)
    f = max(0.0, min(1.0, (u - k0 - .03) / max(.05, k1 - k0 - .05)))
    fl = f ** 1.25
    camy = 1500 * seg(u, k0 + .02, k1)
    kitchen(ctx, t, 1500 - camy * .35, 120)
    ctx.save()
    ctx.translate(0, -camy)
    clay(ctx, box(150, 900, 150, 2100, 40), mix(WOOD, COCO, .15), 34, 24)               # table leg
    for i in range(6):
        noodle(ctx, [(190 + 14 * (i % 2), 1090 + i * 330), (205, 1210 + i * 330), (188 + 20 * (i % 3), 1310 + i * 330)], 9, mix(WOOD, COCO, .4), 0, .7)
    clay(ctx, box(-200, 790, 800, 130, 50), WOOD, 34, 26)                             # table top with the edge on the right
    for x, c in ((90, TANG), (250, RASP)):
        cereal(ctx, x, 740, 66, c, .3, .95)
    fy = 2790
    ctx.set_source_rgb(*mix(MILK, PIST, .25))
    ctx.rectangle(-50, fy - 90, W + 100, 900)
    ctx.fill()
    for i in range(-1, 6):                                                           # checkered floor
        for j in range(4):
            y0, y1 = fy - 90 + j * j * 34 + j * 60, fy - 90 + (j + 1) ** 2 * 34 + (j + 1) * 60
            clay(ctx, box(i * 240 - 60, y0 + 5, 230, y1 - y0 - 10, 18), (RASP if (i + j) % 2 else MILK), 12, 0)
    # hero
    ex = lerp(500, 660, min(1, f * 2.5)) + 110 * max(0, f - .4)
    if f <= 0:
        w = seg(u, .02, k0)
        hero(ctx, lerp(330, 540, w), 796, 104, t, face="scared" if w > .6 else "smile", walk=11 if w < .8 else 0, turn=.7, look=(1, .4),
             hands=[(-92, -240 + 40 * math.sin(t * 19)), (96, -240 - 40 * math.sin(t * 19))] if w >= .8 else None, rot=.32 * seg(u, k0 - .07, k0 + .02), feet=[(-10, -10), (34, -8)])
        clay(ctx, ell(596, 800, 46, 12), RASP, 6, 3)                                   # slippery jam at the edge
    elif f < 1:
        hero(ctx, ex, lerp(796, fy + 40, fl), 104, t, face="scared", rot=.3 + f * TAU * 1.95, pivot=170, look=(0, 1),
             hands=[(-100, -250 + 40 * math.sin(t * 21)), (100, -250 - 40 * math.sin(t * 21))], feet=[(-56, -20 + 20 * math.sin(t * 17)), (56, -20 - 20 * math.sin(t * 17))])
        for i in range(5):
            y = lerp(796, fy, fl) - 420 - i * 60
            noodle(ctx, [(ex - 100 + i * 50, y - 90 * f), (ex - 100 + i * 50, y)], 12, MILK, 0, .8 * min(1, f * 3))
    else:
        up = seg(u, k2 - .03, k2 + .07)
        go = seg(u, k3 - .01, 1.12)
        x = ex + 470 * go
        if up < .5:
            hero(ctx, x, fy + 74, 104, t, face="bliss", rot=PI / 2 * (1 - up), pivot=30, squash=.5 * (1 - seg(u, k1, k1 + .08)), hands=[(-90, -210), (90, -210)], feet=[(-46, -14), (46, -14)])
        else:
            hero(ctx, x, fy + 74 - 90 * math.sin(PI * seg(u, k2 + .02, k2 + .13)), 104, t, face="smile", walk=10 if go > 0 else 0, turn=.8 if go > 0 else 0,
                 hands=None if go > 0 else [(-104, -270), (104, -270)])
        dust(ctx, ex, fy + 70, seg(u, k1 - .01, k1 + .16) if u < k1 + .16 else 1, 11, 1.2)
    ctx.restore()
    if u < k1 - .02:
        words(ctx, "UH OH...", W / 2, 240, 150, COB, seg(u, 0, .1) * (1 - seg(u, k1 - .1, k1 - .03)), t, rot=-.03)
    elif u < k2 - .02:
        words(ctx, "SPLAT?", W / 2, 250, 190, RASP, pop(u, k1, .05), t, rot=.04)
    else:
        words(ctx, "NOPE!", W / 2, 250, 200, MOSS, pop(u, k2, .06), t, rot=-.04)
        words(ctx, "NOT A SCRATCH", W / 2, 470, 96, COB, pop(u, k3), t, rot=.02)


@scene
@stopmotion
def sh4_air(ctx, u, t, line):
    """You float down beside a skyscraper; fat clay air arrows push you up from below; soft landing on both feet."""
    k0, k1, k2 = cue(line, "air", .3), cue(line, "skyscraper", .58), cue(line, "hurt", .85)
    ctx.set_source_rgb(*mix(AQUA, WHT, .15))
    ctx.paint()
    clay(ctx, ell(860, 700, 110), BUTTER, 26, 0)
    drp = 1500 * (t / line["_d"])
    for i in range(7):                                                                # clouds rise past you
        x, y = (i * 397) % 1080, (i * 330 - t * 210) % 2300 - 200
        for dx, r in ((-80, 56), (0, 84), (84, 58)):
            clay(ctx, ell(x + dx, y, r, r * .78), WHT, 20, 12)
    gy = lerp(2700, 1500, seg(u, k2 - .16, k2 + .02))                                  # ground comes up
    ctx.save()
    ctx.translate(0, 0)
    for i in range(6):                                                                # far houses
        hh = 330 + (i * 137) % 260
        clay(ctx, box(330 + i * 150, gy - hh, 138, hh + 400, 18), mix((TANG, PIST, RASP, BUTTER, COB, MOSS)[i], WHT, .35), 20, 10)
    clay(ctx, box(-120, -100, 420, gy + 300, 30), mix(COB, WHT, .25), 40, 26)           # the skyscraper
    for j in range(14):
        yy = (j * 190 - drp) % 2660 - 200
        for i in range(3):
            if yy + 120 < gy - 40:
                clay(ctx, box(-60 + i * 118, yy, 88, 122, 16), BUTTER if (i * 5 + j * 3) % 4 else mix(COB, DARK, .3), 10, 0)
    clay(ctx, box(-100, gy, W + 200, 700, 30), MOSS, 26, 0)
    for i in range(9):
        noodle(ctx, [(i * 130 + 20, gy + 16), (i * 130 + 30 + 8 * math.sin(t * 5 + i), gy - 40)], 14, mix(MOSS, PIST, .5), 3)
    ctx.restore()
    x, y = 665 + 46 * math.sin(t * 1.9), min(gy + 60, 1190 + 26 * math.sin(t * 2.6))
    land = gy < 1510 and u > k2 - .01
    if land:
        x, y = 665, gy + 60
    ka = pop(u, k0) * (1 - seg(u, k2 - .06, k2 + .01))
    if ka > .02:
        for i in range(3):
            q = (t * 1.5 + i / 3) % 1
            ax, ay = x - 170 + i * 170, 1520 - 210 * q
            clay(ctx, lump([(ax, ay - 74), (ax, ay - 74), (ax + 62, ay), (ax + 62, ay), (ax + 24, ay), (ax + 24, ay), (ax + 24, ay + 82), (ax - 24, ay + 82), (ax - 24, ay), (ax - 24, ay), (ax - 62, ay), (ax - 62, ay)]), TANG, 14, 12, ka * math.sin(q * PI))
    if land:
        hero(ctx, x, y, 128, t, face="smile", hands=[(-104, -262 + 20 * math.sin(t * 12)), (104, -262 - 20 * math.sin(t * 12))], squash=.45 * (1 - seg(u, k2, k2 + .07)))
        dust(ctx, x, y, seg(u, k2 - .01, k2 + .14), 9, .9)
    else:
        w = 14 * math.sin(t * 9)
        hero(ctx, x, y, 128, t, face="wow" if u < k0 else "smile", rot=.16 * math.sin(t * 2.3), pivot=170, look=(0, .8),
             hands=[(-104, -248 + w), (104, -248 - w)], feet=[(-60, -34 - w), (60, -34 + w)])
    if u < k1 - .02:
        words(ctx, "AIR SLOWS YOU", W / 2, 250, 112, TANG, pop(u, k0) if u > k0 - .03 else 0, t, rot=-.02)
        words(ctx, "SO LIGHT!", W / 2, 250, 140, COB, seg(u, -.02, .08) if u < k0 - .03 else 0, t, rot=.02)
    else:
        words(ctx, "SKYSCRAPER?", W / 2, 250, 126, COB, pop(u, k1), t, rot=-.02)
        words(ctx, "NO PROBLEM!", W / 2, 440, 118, MOSS, pop(u, k2), t, rot=.02)


@scene
@stopmotion
def sh4_strong(ctx, u, t, line):
    """You grab a cereal ring twice your size, heave it overhead, then spin it on one hand while the counter runs to 70x."""
    k0, k1, k2 = cue(line, "super", .15), cue(line, "seventy", .45), cue(line, "size", .85)
    kitchen(ctx, t, 1290, 60 + t * 14)
    for i in range(12):                                                               # big burst behind the show of strength
        g = i * TAU / 12 + t * .5
        r = 900 * pop(u, k0)
        if r > 20:
            clay(ctx, lump([(540, 860), (540 + r * math.cos(g - .10), 860 + r * math.sin(g - .10)), (540 + r * math.cos(g + .10), 860 + r * math.sin(g + .10))]), BUTTER, 10, 0, .55)
    table(ctx, 1290, t * 30)
    berry(ctx, 960, 1400, 130)
    sugar(ctx, 120, 1410, 210, -.05)
    lift = seg(u, k0 - .02, k0 + .2)
    one = seg(u, k1 - .06, k1 + .04)
    x, y, s = 540, 1500, 132
    bob = 10 * math.sin(t * 8)
    r = 205
    if lift < 1:
        ry = lerp(y - r + 4, y - 3.42 * s - r + 60, lift)
        rx = lerp(x + 150, x, lift)
        cereal(ctx, rx, ry, r, TANG, lift * 1.2)
        hero(ctx, x - 40 * (1 - lift), y, s, t, face="effort", squash=.35 * (1 - lift), turn=.4 * (1 - lift), look=(.6, -.3),
             hands=[(lerp(30, -78, lift), lerp(-150, -292, lift)), (lerp(96, 78, lift), lerp(-150, -292, lift))], feet=[(-44, -10), (44, -10)])
        for i in range(4):
            q = (t * 2 + i / 4) % 1
            clay(ctx, ell(x + (-1) ** i * (90 + 80 * q), y - 430 + 60 * q * q, 11), AQUA, 4, 3, 1 - q)
    else:
        hx = lerp(0, 70, one)
        cereal(ctx, x + hx * s / 100, y - 3.42 * s - r + 60 + bob - 30 * one, r, TANG, 1.2 + max(0, u - k1) * 14, 1)
        hero(ctx, x, y, s, t, face="smile" if one > .5 else "effort", look=(.3 * one, -1),
             hands=[(lerp(-78, -66, one), lerp(-292, -120, one)), (78, -300 + bob * .4)], feet=[(-46, -10), (46, -10)])
    ctx.save()
    if u < k1 - .03:
        words(ctx, "SUPER STRONG!", W / 2, 240, 118, RASP, pop(u, k0), t, rot=-.02)
    else:
        n = int(lerp(1, 70, seg(u, k1 - .02, k1 + .22)))
        words(ctx, f"{n}X STRONGER", W / 2, 240, 128, RASP, pop(u, k1, .04), t if n < 70 else 0, rot=-.02)
        words(ctx, "FOR YOUR SIZE", W / 2, 408, 76, COB, pop(u, k2), t)
    ctx.restore()


def giant(ctx, x, y, s, t, puzzled=0.0):
    """A normal-size man behind the table, seen by you: a mountain of a head with headphones-free, very big ears."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    sk = (0.55, 0.36, 0.26)
    clay(ctx, lump([(-460, 700), (-430, 330), (-150, 240), (150, 240), (430, 330), (460, 700)]), TANG, 50, 20)
    clay(ctx, box(-90, 150, 180, 170, 60), mix(sk, DARK, .15), 30, 0)
    for sd in (-1, 1):
        clay(ctx, ell(sd * 262, 0, 62, 84), sk, 26, 16)
        clay(ctx, ell(sd * 266, 4, 32, 50), mix(sk, DARK, .25), 12, 0)
    clay(ctx, ell(0, 0, 250, 270), sk, 70, 24)
    clay(ctx, lump([(-262, -40), (-280, -210), (-120, -330), (120, -330), (280, -210), (262, -40), (190, -150), (0, -190), (-190, -150)]), DARK, 36, 8)
    for sd in (-1, 1):
        if (t % 2.3) < .16:
            noodle(ctx, [(sd * 95 - 34, -10), (sd * 95 + 34, -10)], 12, DARK, 0)
        else:
            clay(ctx, ell(sd * 95, -14, 46, 50), WHT, 14, 6)
            clay(ctx, ell(sd * 95 + 18 * math.sin(t * 1.7), -16 - 16 * puzzled, 23), DARK, 8, 0)
        noodle(ctx, [(sd * 95 - 46, -92 - 16 * puzzled * (sd > 0)), (sd * 95 + 46, -92 - 30 * puzzled * (sd > 0))], 20, DARK, 3)
    clay(ctx, ell(0, 60, 40, 34), mix(sk, RASP, .15), 14, 8)
    if puzzled > .5:
        noodle(ctx, [(-50, 140), (0, 128), (54, 146)], 15, mix(sk, DARK, .7), 0)
    else:                                                                           # whistling a tune
        clay(ctx, ell(0, 142, 24 + 5 * math.sin(t * 9), 20), mix(DARK, RASP, .2), 6, 0)
    ctx.restore()


@scene
@stopmotion
def sh4_voice(ctx, u, t, line):
    """You yell at a normal-size man; tiny squiggles leave your mouth and crumble long before they reach his ear."""
    k0, k1, k2, k3 = cue(line, "help", .15), cue(line, "high", .5), cue(line, "tiny", .68), cue(line, "nobody", .8)
    kitchen(ctx, t, 1330, 0)
    giant(ctx, 610, 830 + 8 * math.sin(t * 3), 1.12, t, seg(u, k3 - .02, k3 + .05))
    table(ctx, 1330, 0)
    berry(ctx, 1010, 1480, 88)
    x, y, s = 250, 1540, 82
    yell = .02 < u < k3
    hero(ctx, x, y, s, t, face="yell" if yell else "mad", turn=.45, look=(.6, -.9),
         hands=[(-30, -262), (62, -262)] if yell else [(-74, -140), (74, -140)], rot=-.05 + .03 * math.sin(t * 22) * yell)
    mx, my = x + 45, y - 250
    for i in range(6):                                                                # your voice: fast little zigzags
        q = (t * 1.1 + i / 6) % 1
        if not yell and q < .5:
            continue
        reach = lerp(1, .55, seg(u, k1, k2))
        g = -.98
        px, py = mx + 470 * q * reach * math.cos(g), my + 470 * q * reach * math.sin(g)
        w = (26 + 60 * q) * reach
        pts = []
        for j in range(9):
            a = (j - 4) / 4 * w
            b = (10 + 6 * seg(u, k1 - .1, k1)) * (-1) ** j
            pts.append((px + a * math.cos(g + PI / 2) + b * math.cos(g), py + a * math.sin(g + PI / 2) + b * math.sin(g)))
        noodle(ctx, pts, 9, RASP, 3, (1 - q) ** .7)
    if u > k3 - .02:
        kq = pop(u, k3)
        ctx.save()
        ctx.translate(930, 560)
        ctx.scale(kq, kq)
        ctx.rotate(.12 * math.sin(t * 5))
        font(ctx, 190)
        clay(ctx, lambda c: (c.move_to(-60, 66), c.text_path("?")), BUTTER, 14, 12)
        ctx.restore()
    if u < k1 - .03:
        words(ctx, "HELP!", W / 2 - 60, 240, 170, RASP, pop(u, k0), t, rot=-.04 + .02 * math.sin(t * 20))
    else:
        words(ctx, "TOO HIGH", W / 2, 220, 124, COB, pop(u, k1) * (u < k3 - .02), t, rot=-.02)
        words(ctx, "TOO TINY", W / 2, 395, 124, TANG, pop(u, k2) * (u < k3 - .02), t, rot=.02)
        words(ctx, "NOBODY HEARS YOU", W / 2, 240, 100, RASP, pop(u, k3) * (u >= k3 - .02), t)


@scene
@stopmotion
def sh4_drop(ctx, u, t, line):
    """You run to drink; a drop falls from the giant tap and lands in front of you, wobbling, exactly as tall as you are."""
    k0, k1, k2 = cue(line, "careful", .3), cue(line, "drop", .5), cue(line, "big", .8)
    wall = (0.98, 0.76, 0.62)
    kitchen(ctx, t, 1230, 330, wall)
    clay(ctx, box(560, 470, 700, 120, 56), (0.72, 0.78, 0.84), 34, 26)                   # tap
    clay(ctx, box(560, 480, 150, 260, 56), (0.72, 0.78, 0.84), 34, 26)
    clay(ctx, ell(635, 738, 80, 24), (0.45, 0.52, 0.60), 10, 0)
    clay(ctx, ell(900, 440, 66, 46), RASP, 18, 14)
    table(ctx, 1230, 0, (0.80, 0.86, 0.90))
    land = k1 - .02
    f = max(0.0, min(1.0, (u - (k0 - .06)) / (land - k0 + .06)))
    gx, gy, r = 720, 1500, 208
    if f < 1:
        sz = seg(u, .02, k0 - .06)
        yy = lerp(760, gy, f * f)
        k = lerp(.18, .55, sz) + .45 * f
        ctx.save()
        ctx.translate(lerp(635, gx, f), yy)
        ctx.scale(1 - .16 * math.sin(f * PI), 1 + .22 * math.sin(f * PI))
        drop(ctx, 0, 0 if f else r * k * 1.7, r * k, t, .5)
        ctx.restore()
    else:
        im = math.exp(-(u - land) * 16)
        ctx.save()
        ctx.translate(gx, gy)
        ctx.scale(1 + .30 * im * math.cos((u - land) * 60), 1 - .30 * im * math.cos((u - land) * 60))
        drop(ctx, 0, 0, r, t, 1.0)
        ctx.restore()
        dust(ctx, gx, gy, seg(u, land, land + .16), 12, 1.3, AQUA, 6)
    run = seg(u, 0, k0 + .01)
    x = lerp(-60, 330, run)
    s = 118
    if u < k0:
        hero(ctx, x, 1510, s, t, face="smile", walk=13, turn=.8, look=(1, -.6))
    else:
        jolt = math.sin(PI * seg(u, land, land + .1))
        hero(ctx, x - 26 * jolt, 1510 - 40 * jolt, s, t, face="wow", turn=.5, look=(1, -.8 if f < 1 else 0),
             hands=[(-96, -210), (70, -250)] if u < k2 else [(-70, -120), (60, -310 + 8 * math.sin(t * 9))], rot=-.12 * jolt)
    if u > k2 - .03:                                                                  # same-height line
        q = pop(u, k2)
        for i in range(int(16 * q)):
            clay(ctx, ell(190 + i * 46, 1090, 11), RASP, 5, 4)
    if u < k1 - .04:
        words(ctx, "THIRSTY?" if u < k0 - .03 else "CAREFUL!", W / 2, 240, 150, COB if u < k0 - .03 else RASP, seg(u, 0, .08) if u < k0 - .03 else pop(u, k0, .05), t, rot=-.03)
    else:
        words(ctx, "ONE DROP", W / 2, 230, 140, COB, pop(u, k1, .05), t, rot=-.02)
        words(ctx, "= YOUR SIZE!", W / 2, 402, 112, RASP, pop(u, k2), t, rot=.02)


@scene
@stopmotion
def sh4_glue(ctx, u, t, line):
    """One touch and the drop swallows you: you kick inside a wobbling coat of water; two weights show who is heavier."""
    k0, k1, k2, k3 = cue(line, "touch", .02), cue(line, "grabs", .2), cue(line, "glue", .35), cue(line, "weighs", .68)
    wall = (0.98, 0.76, 0.62)
    kitchen(ctx, t, 1130, 420, wall)
    table(ctx, 1130, 0, (0.80, 0.86, 0.90))
    grab = seg(u, k1 - .04, k1 + .10)
    shrink = seg(u, k3 - .16, k3 - .03)
    s = lerp(150, 92, shrink)
    gx, gy = lerp(620, 540, grab), lerp(1500, 1090, shrink)
    hx = lerp(330, gx, grab)
    r = s * lerp(1.7, 2.12, grab)
    pull = 20 * math.sin(t * 12)
    if grab <= 0:
        drop(ctx, gx, gy, r, t)
        hero(ctx, hx, gy + 6, s, t, face="smile", turn=.8, look=(1, 0), hands=[(-70, -130), (lerp(70, 104, seg(u, 0, k1 - .05)), -190)])
    else:
        hero(ctx, hx, gy - 16 * grab, s, t, face="scared" if u < k3 else "effort", turn=.2 * math.sin(t * 3), look=(math.sin(t * 5), -.4),
             hands=[(-92, -230 + pull * 2), (92, -230 - pull * 2)], feet=[(-40 + pull, -14), (40 + pull, -14)], rot=.12 * math.sin(t * 6), pivot=170)
        drop(ctx, gx, gy, r * (1 + .02 * math.sin(t * 12)), t, 1.6, .5)
        for i in range(8):                                                            # bubbles
            q = (t * .8 + i / 8) % 1
            ctx.arc(gx + r * .55 * math.sin(i * 2.3 + t), gy - r * (.35 + 1.3 * q), 7 + 5 * (i % 3), 0, TAU)
            ctx.set_source_rgba(1, 1, 1, .75 * (1 - q))
            ctx.set_line_width(4)
            ctx.stroke()
    if u > k3 - .05:                                                                  # the two weights on a tilting board
        e = pop(u, k3, .10)
        tl = -.17 * seg(u, k3 + .06, k3 + .2) + .008 * math.sin(t * 9)
        px, py = 540, 1500
        clay(ctx, lump([(px, py - 90), (px, py - 90), (px + 90, py + 70), (px + 90, py + 70), (px - 90, py + 70), (px - 90, py + 70)]), RASP, 18, 14, e)
        ctx.save()
        ctx.translate(px, py - 84)
        ctx.rotate(tl)
        clay(ctx, box(-430, -18, 860, 36, 16), WOOD, 12, 12, e)
        for bx, w, lab, c in ((-290, 1.25, "WATER", AQUA), (300, .62, "YOU", BUTTER)):
            yy = -18 - 700 * (1 - e)
            bw, bh = 190 * w, 160 * w
            clay(ctx, box(bx - bw / 2, yy - bh, bw, bh, 34 * w), c, 24 * w, 12)
            noodle(ctx, [(bx - 36 * w, yy - bh), (bx, yy - bh - 50 * w), (bx + 36 * w, yy - bh)], 20 * w, mix(c, DARK, .3), 5)
            fs = 42 * w if lab == "WATER" else 40
            font(ctx, fs)
            tw = ctx.text_extents(lab)[4]
            note_text(ctx, lab, bx - tw / 2, yy - bh / 2 - fs * .36, bx + tw / 2, yy - bh / 2 + fs * .36, e)
            clay(ctx, lambda cc, lab=lab, bx=bx, tw=tw, yy=yy, bh=bh, fs=fs: (cc.move_to(bx - tw / 2, yy - bh / 2 + fs * .36), cc.text_path(lab)), DARK, 3, 0)
        ctx.restore()
    if u < k2 - .03:
        words(ctx, "DON'T TOUCH IT!", W / 2, 240, 116, RASP, seg(u, -.02, .07), t, rot=-.02)
    elif u < k3 - .03:
        words(ctx, "LIKE GLUE!", W / 2, 240, 150, RASP, pop(u, k2, .06), t, rot=.03)
    else:
        words(ctx, "HEAVIER THAN YOU", W / 2, 240, 100, COB, pop(u, k3), t, rot=-.02)


@scene
@stopmotion
def sh4_cold(ctx, u, t, line):
    """You shiver blue while heat leaves your little body; then you sit down opposite your own weight in crumbs and munch."""
    k0, k1, k2, k3 = cue(line, "freezing", .1), cue(line, "heat", .4), cue(line, "own", .7), cue(line, "every", .85)
    n = 1 - seg(u, k2 - .08, k2 + .04)
    kitchen(ctx, t, 1250, 200, PIST, .75 * n)
    table(ctx, 1250, 0, mix(WOOD, (.45, .55, .80), .5 * n))
    if n > .02:
        for i in range(26):                                                           # snow / cold air
            x = (random.Random(i).uniform(0, W) + 60 * math.sin(t * 1.6 + i)) % W
            y = (random.Random(i + 90).uniform(0, 1300) + t * (170 + 13 * (i % 7))) % 1300
            clay(ctx, ell(x, y, 9 + 5 * (i % 3)), WHT, 4, 3, .9 * n)
        s = 172
        x, y = 540 - 700 * (1 - n), 1530
        for i in range(7):                                                            # heat waves leaving the body
            q = (t * .9 + i / 7) % 1
            kh = pop(u, k1)
            g = -PI * (i + .5) / 7
            px, py = x + (190 + 260 * q) * math.cos(g), y - 330 + (190 + 200 * q) * math.sin(g)
            noodle(ctx, [(px + 13 * math.sin(j * 1.9 + t * 9) * -math.sin(g) + j * 26 * math.cos(g), py + 13 * math.sin(j * 1.9 + t * 9) * math.cos(g) + j * 26 * math.sin(g)) for j in range(5)], 14, mix(RASP, TANG, q), 5, kh * (1 - q) * n)
        hero(ctx, x, y, s, t, face="scared", cold=1.0, hands=[(40, -158), (-40, -172)], feet=[(-16, -10), (16, -10)], look=(math.sin(t * 6) * .4, 0))
    if n < .98:
        e = 1 - n
        px, py = 540 + 900 * n, 1480
        done = seg(u, k2 + .05, 1)
        tl = .10 * math.sin(t * 2.2) * (1 - done * .6)
        clay(ctx, lump([(px, py - 100), (px, py - 100), (px + 100, py + 76), (px + 100, py + 76), (px - 100, py + 76), (px - 100, py + 76)]), RASP, 18, 14)
        ctx.save()
        ctx.translate(px, py - 92)
        ctx.rotate(tl)
        clay(ctx, box(-470, -20, 940, 40, 18), WOOD, 12, 12)
        eatk = (t * 2.2) % 1
        hero(ctx, -285, -14, 108, t, face="chew", turn=.6, look=(1, -.2), feet=[(-30, -10), (44, -10)],
             hands=[(-60, -130), (lerp(100, 34, seg(eatk, .2, .6)), lerp(-180, -238, seg(eatk, .2, .6)))])
        crumb(ctx, -285 + lerp(108, 40, seg(eatk, .2, .6)) * 1.08, -14 + lerp(-176, -232, seg(eatk, .2, .6)) * 1.08, 20, 4, TANG)
        for i, (dx, dy, r, c) in enumerate(((-105, 0, 62, WOOD), (0, 0, 72, TANG), (108, 0, 60, BUTTER), (-54, -98, 58, RASP), (56, -100, 60, WOOD), (0, -186, 54, BUTTER))):
            cr = r * pop(u, k2 - .05 + i * .02)
            if cr > 2:
                (crumb(ctx, 285 + dx, -20 + dy, cr, i + 2, c) if i % 2 == 0 else cereal(ctx, 285 + dx, -20 + dy - cr, cr, c, i + t * .3))
        ctx.restore()
        for i in range(3):                                                            # sun and moon run past: every day
            q = (t * .42 + i / 3) % 1
            clay(ctx, ell(-100 + 1280 * q, 760 - 170 * math.sin(q * PI), 62), (BUTTER, MILK)[i % 2], 18, 12, e)
    if u < k2 - .04:
        words(ctx, "FREEZING!" if u < k1 - .03 else "HEAT ESCAPES", W / 2, 240, 142 if u < k1 - .03 else 112, COB if u < k1 - .03 else RASP, seg(u, k0 - .08, k0 + .02) if u < k1 - .03 else pop(u, k1, .06), t, rot=-.02)
    else:
        words(ctx, "EAT YOUR WEIGHT", W / 2, 230, 104, TANG, pop(u, k2), t, rot=-.02)
        words(ctx, "EVERY DAY!", W / 2, 395, 124, RASP, pop(u, k3, .06), t, rot=.02)


@scene
@stopmotion
def sh4_ants(ctx, u, t, line):
    """Lunch time: antennae rise behind the cereal, a line of ants marches in, the first one sniffs you nose to nose."""
    k0, k1, k2 = cue(line, "coming", .2), cue(line, "ants", .5), cue(line, "big", .85)
    kitchen(ctx, t, 1090, 20 + t * 22, (0.98, 0.84, 0.50))
    table(ctx, 1090, t * 46)
    e = seg(u, .01, k1 + .02)
    for i, (dx, yy, s) in enumerate(((330, 1160, 76), (120, 1215, 92), (560, 1240, 96))):  # marching line behind
        ant(ctx, lerp(1500, 420 + dx, e) + 24 * math.sin(t * 2 + i), yy, s, t + i * .3, -1, 1.0, mix(ANT, DARK, .12 * i))
    cereal(ctx, 210, 1330, 128, RASP, .4, .95)
    sn = seg(u, k1 + .06, k1 + .2)
    near = lerp(1560, 800, seg(u, k0 - .16, k1 + .06))
    scare = u > k1 - .04
    hero(ctx, 300, 1530, 134, t, face="chew" if not scare else ("scared" if u < k2 else "wow"), turn=.75, look=(1, 0),
         hands=[(-40, -150), (58, -170)] if not scare else [(-104, -230 + 10 * math.sin(t * 25)), (92, -236)], rot=-.13 * sn, squash=0)
    if not scare:
        crumb(ctx, 366, 1322, 44, 4, WOOD)
    else:
        q = min(1.0, (u - k1 + .04) * 5)
        crumb(ctx, 366 + 90 * q, 1322 - 160 * math.sin(q * PI) + 210 * q, 44, 4, WOOD)
    ant(ctx, near - 26 * sn * math.sin(t * 7), 1540, 205, t, -1, 1.0 if near > 802 else 0, ANT, mouth=1, sniff=sn * (1 + .8 * math.sin(t * 9)), look=(.8, .1))
    if u < k1 - .03:
        words(ctx, "LUNCH GUESTS?", W / 2, 240, 118, COB, pop(u, k0), t, rot=-.02)
    else:
        words(ctx, "ANTS!", W / 2, 240, 210, RASP, pop(u, k1, .06), t, rot=-.04 + .02 * math.sin(t * 20) * (u < k1 + .15))
        words(ctx, "AS BIG AS YOU", W / 2, 455, 100, COB, pop(u, k2), t, rot=.02)


@scene
@stopmotion
def sh4_end(ctx, u, t, line):
    """Friends after all: you ride an ant across the breakfast table and wave; question, comment card, subscribe tap."""
    k0, k1, kb = cue(line, "long", .12), cue(line, "comment", .5), cue(line, "subscribe", .72)
    kitchen(ctx, t, 1010, (t * 60) % 190)
    table(ctx, 1010, t * 330)
    for i, (c, r) in enumerate(((TANG, 84), (RASP, 70), (BUTTER, 92))):                # breakfast things roll by
        x = (i * 560 - t * 250) % 1700 - 300
        cereal(ctx, x, 1040, r, c, -t * 2 + i, .95)
    x, y = 520 + 26 * math.sin(t * 1.5), 1360
    b = 9 * abs(math.sin(t * 9))
    ant(ctx, x, y, 200, t, 1, .8, ANT, look=(.6, -.2))
    hero(ctx, x - 6, y - 226 - b, 104, t, face="smile", wave=True, feet=[(-62, 26), (62, 26)], hands=[(-60, -110), (0, 0)], turn=.2)
    words(ctx, "HOW LONG WOULD", W / 2, 215, 100, COB, seg(u, k0 - .1, k0 + .04), t, rot=-.02)
    words(ctx, "YOU LAST?", W / 2, 385, 160, RASP, pop(u, k0 + .06), t, rot=.02)
    words(ctx, "COMMENT BELOW", W / 2, 560, 74, MOSS, pop(u, k1), t)
    if u > kb - .04:
        ctx.save()
        ctx.translate(W / 2, 1478)
        ctx.scale(1.5, 1.5)
        subscribe_button(ctx, 0, 0, seg(u, kb - .04, 1.0))
        ctx.restore()


@scene
def thumb_sh4(ctx, th):
    """Cover: you hold a giant cereal ring; a curious ant as big as you."""
    t = 1.0
    kitchen(ctx, t, 1290, 60)
    table(ctx, 1290, 0)
    cereal(ctx, 370, 850, 215, TANG, .6)
    hero(ctx, 370, 1540, 150, t, face="wow", look=(1, 0), turn=.4, hands=[(-78, -300), (78, -300)], feet=[(-46, -10), (46, -10)])
    ant(ctx, 830, 1540, 190, t, -1, 0, ANT)
    words(ctx, "WHAT IF YOU WERE", W / 2, 215, 96, COB, 1, t, rot=-.02)
    words(ctx, "ANT SIZE?", W / 2, 400, 170, RASP, 1, t, rot=.02)
    surface(ctx, t)
