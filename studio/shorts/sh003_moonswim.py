"""Short 003 - What If You Went Swimming on the Moon?
Look: RETRO SPACE-AGE TRAVEL POSTER. No outlines and no paper: smooth colour gradients, violet-to-peach sky, lavender Moon
dunes with long shadows, glowing turquoise water, a glass dome, gold lettering with a long extruded shadow.
Hero ("you"): an ordinary swimmer - yellow swim cap, goggles, navy/white striped swim shirt, coral shorts. Always inside
the dome full of air (nobody is ever in vacuum)."""
import math
import random

import cairocffi as cairo

from ..draw import W, H, lerp, note_text, seg, subscribe_button
from ..scenes import cue, scene

PI, TAU = math.pi, 2 * math.pi
VIO = (0.13, 0.08, 0.30)
MAG = (0.47, 0.17, 0.47)
PEACH = (0.99, 0.66, 0.48)
LAV = (0.74, 0.66, 0.86)
DUSK = (0.36, 0.28, 0.56)
AQUA = (0.28, 0.90, 0.88)
DEEP = (0.03, 0.30, 0.52)
GOLD = (1.0, 0.80, 0.34)
IVORY = (1.0, 0.96, 0.86)
CORAL = (0.98, 0.42, 0.36)
NAVY = (0.12, 0.18, 0.42)
SKIN = (0.93, 0.68, 0.50)
WHT = (1, 1, 1)


def mix(a, b, k):
    return tuple(lerp(x, y, k) for x, y in zip(a, b))


def lin(x0, y0, x1, y1, *stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for i, c in enumerate(stops):
        c = c if len(c) == 4 else (*c, 1)
        g.add_color_stop_rgba(i / max(1, len(stops) - 1), *c)
    return g


def rad(x, y, r, *stops, fx=0.0, fy=0.0):
    g = cairo.RadialGradient(x + fx * r, y + fy * r, 0, x, y, max(1, r))
    for i, c in enumerate(stops):
        c = c if len(c) == 4 else (*c, 1)
        g.add_color_stop_rgba(i / max(1, len(stops) - 1), *c)
    return g


def fillp(ctx, pts, src):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source(src) if not isinstance(src, tuple) else ctx.set_source_rgba(*src)
    ctx.fill()


def ball(ctx, x, y, r, col, hi=0.45, a=1.0):
    """Shaded sphere, light from the upper left."""
    if r < 0.5:
        return
    ctx.new_path()
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_source(rad(x, y, r * 1.02, (*mix(col, WHT, hi), a), (*col, a), (*mix(col, VIO, 0.35), a), fx=-0.35, fy=-0.4))
    ctx.fill()


def tube(ctx, pts, w, col, hi=0.35):
    """Rounded limb with a lit side."""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for ww, c, o in ((w, mix(col, VIO, 0.22), 0), (w * 0.72, col, -w * 0.09), (w * 0.26, mix(col, WHT, hi), -w * 0.22)):
        ctx.set_line_width(ww)
        ctx.set_source_rgb(*c)
        ctx.move_to(pts[0][0] + o, pts[0][1] + o)
        for p in pts[1:]:
            ctx.line_to(p[0] + o, p[1] + o)
        ctx.stroke()


# ------------------------------------------------------------------------------------------------ lettering
def font(ctx, size):
    ctx.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(max(1, size))


def title(ctx, s, x, y, size, k=1.0, c1=IVORY, c2=GOLD, max_w=940, rise=1.0):
    """Poster lettering: gradient fill, long diagonal shadow; slides up out of a mask as k goes 0..1."""
    if k <= 0.02:
        return
    font(ctx, size)
    w = ctx.text_extents(s)[4]
    if w > max_w:
        size *= max_w / w
        font(ctx, size)
        w = ctx.text_extents(s)[4]
    e = 1 - (1 - min(1, k)) ** 3
    bx, by = x - w / 2, y + size * 0.36
    note_text(ctx, s, bx, by - size * 0.74, bx + w, by, k)
    ctx.save()
    ctx.rectangle(0, by - size * 1.05, W, size * 1.55)
    ctx.clip()
    by += (1 - e) * size * 1.3 * rise
    n = int(size * 0.13)
    ctx.set_source_rgba(0.09, 0.05, 0.22, 0.95)
    ctx.set_line_width(size * 0.10)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for i in range(n, -1, -3):
        ctx.move_to(bx + i, by + i)
        ctx.text_path(s)
        ctx.fill_preserve() if i else ctx.fill_preserve()
        ctx.stroke()
    ctx.move_to(bx, by)
    ctx.text_path(s)
    ctx.set_source(lin(0, by - size * 0.72, 0, by, c1, c2))
    ctx.fill()
    ctx.restore()
    ctx.new_path()


def tag(ctx, s, x, y, size, k=1.0, col=CORAL, tc=IVORY):
    """Pill label that opens from the middle."""
    if k <= 0.02:
        return
    font(ctx, size)
    w = ctx.text_extents(s)[4]
    ww, hh = (w + size * 1.3) * k, size * 1.65
    ctx.save()
    ctx.new_path()
    r = min(hh / 2, ww / 2)
    ctx.arc(x + ww / 2 - r, y, r, -PI / 2, PI / 2)
    ctx.arc(x - ww / 2 + r, y, r, PI / 2, 1.5 * PI)
    ctx.close_path()
    ctx.set_source(lin(0, y - hh / 2, 0, y + hh / 2, mix(col, WHT, 0.18), mix(col, VIO, 0.12)))
    ctx.fill_preserve()
    ctx.clip()
    note_text(ctx, s, x - w / 2, y - size * 0.4, x + w / 2, y + size * 0.4, k)
    ctx.move_to(x - w / 2, y + size * 0.36)
    ctx.set_source_rgb(*tc)
    ctx.show_text(s)
    ctx.restore()
    ctx.new_path()


def pop(u, c, d=0.08):
    return seg(u, c - 0.015, c + d)


# ------------------------------------------------------------------------------------------------ the Moon
def earth(ctx, x, y, r, t):
    ctx.set_source(rad(x, y, r * 1.7, (0.5, 0.8, 1, 0.55), (0.5, 0.7, 1, 0.18), (0.5, 0.7, 1, 0)))
    ctx.arc(x, y, r * 1.7, 0, TAU)
    ctx.fill()
    ball(ctx, x, y, r, (0.16, 0.48, 0.86), 0.5)
    ctx.save()
    ctx.arc(x, y, r, 0, TAU)
    ctx.clip()
    for i in range(7):                                                # land and clouds turning slowly
        a = (i * 0.9 + t * 0.10) % TAU - PI
        rnd = random.Random(i)
        cx = x + r * math.sin(a / 2) * 1.2
        cy = y + r * rnd.uniform(-0.6, 0.6)
        ctx.save()
        ctx.translate(cx, cy)
        ctx.rotate(rnd.uniform(-0.5, 0.5))
        ctx.scale(1, 0.62)
        for j in range(3):
            ctx.new_sub_path()
            ctx.arc(rnd.uniform(-.2, .2) * r, rnd.uniform(-.2, .2) * r, r * rnd.uniform(0.13, 0.24), 0, TAU)
        ctx.restore()
        ctx.set_source_rgba(*((0.40, 0.76, 0.46) if i % 2 else (0.52, 0.80, 0.42)), 0.95)
        ctx.fill()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(6):
        cy = y + r * (-0.7 + i * 0.28)
        o = ((i * 0.7 + t * 0.09) % 2.4 - 1.2) * r
        ctx.set_line_width(r * 0.075)
        ctx.set_source_rgba(1, 1, 1, 0.75)
        ctx.move_to(x + o - r * 0.3, cy)
        ctx.curve_to(x + o - r * .1, cy - r * .06, x + o + r * .1, cy + r * .06, x + o + r * .3, cy)
        ctx.stroke()
    ctx.set_source(lin(x - r, y - r, x + r, y + r, (0, 0, 0.1, 0), (0, 0, 0.1, 0.02), (0.03, 0.0, 0.2, 0.75)))
    ctx.paint()
    ctx.restore()


def sky(ctx, t, y1=1200, ex=800, ey=640, er=130, seed=1, dome=True, dy=0.0):
    ctx.set_source(lin(0, 0, 0, y1, (0.07, 0.04, 0.20), VIO, MAG, PEACH))
    ctx.paint()
    rnd = random.Random(seed)
    for i in range(80):
        x, y, s = rnd.uniform(0, W), rnd.uniform(0, y1 * 0.72) + dy * 0.2, rnd.uniform(1.5, 4.5)
        tw = 0.55 + 0.45 * math.sin(t * rnd.uniform(1.5, 4) + i)
        ctx.set_source_rgba(1, 0.96, 0.9, tw)
        if i % 9 == 0:                                                # four-point poster stars
            q = s * 4.2 * (0.7 + 0.3 * tw)
            ctx.move_to(x, y - q)
            for a, b in ((q, 0), (0, q), (-q, 0), (0, -q)):
                ctx.curve_to(x, y, x, y, x + a, y + b)
        else:
            ctx.arc(x, y, s * 0.8, 0, TAU)
        ctx.fill()
    if er:
        earth(ctx, ex, ey + dy, er, t)
    if dome:
        ribs(ctx, W / 2, y1 + dy, 1000, t)


def ribs(ctx, cx, cy, r, t, a=1.0):
    """The glass dome: thin glowing ribs and a sliding reflection."""
    ctx.save()
    ctx.set_line_width(7)
    for i in range(-3, 4):
        ctx.save()
        ctx.translate(cx, cy)
        ctx.scale(max(0.02, abs(i) / 3), 1)
        ctx.new_path()
        ctx.arc(0, 0, r, -PI, -PI / 2) if i < 0 else ctx.arc(0, 0, r, -PI / 2, 0)
        ctx.restore()
        ctx.set_source_rgba(0.85, 0.95, 1, 0.26 * a)
        ctx.stroke()
    for k in (0.38, 0.72):
        ctx.save()
        ctx.translate(cx, cy - r * k)
        ctx.scale(1, 0.12)
        ctx.new_path()
        ctx.arc(0, 0, r * math.sqrt(1 - k * k), 0, PI)
        ctx.restore()
        ctx.set_source_rgba(0.85, 0.95, 1, 0.20 * a)
        ctx.stroke()
    ctx.arc(cx, cy, r, -PI, 0)
    ctx.set_line_width(14)
    ctx.set_source_rgba(0.85, 0.97, 1, 0.55 * a)
    ctx.stroke()
    g = -2.5 + 0.35 * math.sin(t * 0.7)
    for w, dg in ((34, 0.0), (12, 0.12)):
        ctx.arc(cx, cy, r * 0.93, g + dg, g + dg + 0.42 - dg)
        ctx.set_line_width(w)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_source_rgba(1, 1, 1, 0.22 * a)
        ctx.stroke()
    ctx.restore()


def dunes(ctx, y, amp, c1, c2, seed, shift=0.0, h=None, craters=6):
    f = lambda x: y + amp * math.sin((x + shift) * 0.0052 + seed) + amp * 0.4 * math.sin((x + shift) * 0.013 + seed * 3)
    pts = [(-20, H + 20)] + [(x, f(x)) for x in range(-20, W + 40, 20)] + [(W + 20, H + 20)]
    fillp(ctx, pts, lin(0, y - amp, 0, h or y + 520, c1, c2))
    ctx.set_line_width(5)
    ctx.set_source_rgba(1, 0.93, 0.85, 0.65)
    ctx.move_to(*pts[1])
    for p in pts[2:-1]:
        ctx.line_to(*p)
    ctx.stroke()
    rnd = random.Random(int(seed * 10))
    for i in range(craters):
        x = (rnd.uniform(0, W + 500) - shift) % (W + 500) - 250
        yy, r = f(x) + rnd.uniform(40, 260), rnd.uniform(22, 62)
        for dx, col in ((0, mix(c2, VIO, 0.35)), (r * 0.18, mix(c1, WHT, 0.1))):
            ctx.save()
            ctx.translate(x + dx * 0.5, yy + dx * 0.35)
            ctx.scale(1, 0.33)
            ctx.arc(0, 0, r - dx, 0, TAU)
            ctx.restore()
            ctx.set_source_rgba(*col, 0.8)
            ctx.fill()


# ------------------------------------------------------------------------------------------------ water
def surf(x, y, t, amp=14, ph=0.0):
    return y + amp * math.sin(x * 0.0085 + t * 1.5 + ph) + amp * 0.5 * math.sin(x * 0.019 - t * 2.1 + ph * 2)


def water(ctx, y, t, x0=0, x1=W, bot=H, amp=14, a=1.0, back=False):
    """Glowing pool seen from the side: gradient, moving light net, bright surface."""
    xs = [x0 + (x1 - x0) * i / 60 for i in range(61)]
    if back:                                                          # the far edge of the surface, behind the swimmer
        fillp(ctx, [(x0, y + 60)] + [(x, surf(x, y - 26, t, amp, 1.7)) for x in xs] + [(x1, y + 60)], (*mix(AQUA, WHT, 0.25), 0.8 * a))
        return
    ctx.save()
    ctx.new_path()
    ctx.move_to(x0, bot)
    for x in xs:
        ctx.line_to(x, surf(x, y, t, amp))
    ctx.line_to(x1, bot)
    ctx.close_path()
    ctx.set_source(lin(0, y, 0, max(bot, y + 10), (*AQUA, 0.62 * a), (0.10, 0.62, 0.78, 0.80 * a), (*DEEP, 0.95 * a)))
    ctx.fill_preserve()
    ctx.clip()
    for i in range(7):                                                # light shafts
        xx = x0 + (i * 190 + 60 * math.sin(t * 0.7 + i)) % (x1 - x0 + 200) - 60
        fillp(ctx, [(xx, y - 30), (xx + 70, y - 30), (xx - 60, y + 760), (xx - 230, y + 760)], lin(0, y, 0, y + 720, (1, 1, 1, 0.20 * a), (1, 1, 1, 0)))
    ctx.set_line_width(4)
    for j in range(5):                                                # light net
        yy = y + 70 + j * j * 34 + j * 50
        ctx.set_source_rgba(0.85, 1, 1, (0.34 - 0.06 * j) * a)
        ctx.move_to(x0, yy)
        for i in range(1, 41):
            xx = x0 + (x1 - x0) * i / 40
            ctx.line_to(xx, yy + 16 * math.sin(xx * 0.017 + t * 2 + j * 2) * math.sin(xx * 0.006 - t + j))
        ctx.stroke()
    ctx.restore()
    ctx.set_line_width(9)
    ctx.set_source_rgba(1, 1, 1, 0.85 * a)
    ctx.move_to(xs[0], surf(xs[0], y, t, amp))
    for x in xs[1:]:
        ctx.line_to(x, surf(x, y, t, amp))
    ctx.stroke()


def bubbles(ctx, x, y, t, n=12, spread=60, rise=420, seed=0, a=1.0, r=13):
    rnd = random.Random(seed)
    for i in range(n):
        q = (t * rnd.uniform(0.35, 0.7) + rnd.random()) % 1
        bx = x + rnd.uniform(-spread, spread) + 16 * math.sin(t * 5 + i)
        by, br = y - rise * q, rnd.uniform(0.35, 1) * r * (0.6 + 0.6 * q)
        ctx.set_source_rgba(1, 1, 1, 0.22 * a * (1 - q * 0.5))
        ctx.arc(bx, by, br, 0, TAU)
        ctx.fill_preserve()
        ctx.set_line_width(2.5)
        ctx.set_source_rgba(1, 1, 1, 0.8 * a * (1 - q * 0.6))
        ctx.stroke()
        ctx.arc(bx - br * .35, by - br * .35, br * .2, 0, TAU)
        ctx.fill()


def drop(ctx, x, y, r, vy=0.0, a=1.0):
    """Water drop, stretched along its flight."""
    k = min(0.6, abs(vy))
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1 - 0.35 * k, 1 + 0.6 * k)
    ctx.arc(0, 0, r, 0, TAU)
    ctx.set_source(rad(0, 0, r, (1, 1, 1, a), (0.55, 0.97, 0.98, a), (0.10, 0.62, 0.80, a), fx=-0.3, fy=-0.35))
    ctx.fill()
    ctx.restore()


def crown(ctx, x, y, q, h, spread, n=40, seed=3, r=17):
    """A splash: drops thrown up at time q=0, back down at q=1 (parabolas), peak height h."""
    if not 0 < q < 1.25:
        return
    rnd = random.Random(seed)
    for i in range(int(n * 1.6)):
        g = rnd.uniform(-1, 1)
        hh = h * rnd.uniform(0.35, 1.0) * (1 - 0.35 * abs(g))
        d = math.sqrt(hh / h)                                         # lower drops land sooner
        p = q / d
        if p > 1:
            continue
        drop(ctx, x + spread * g * p, y - 4 * hh * p * (1 - p), r * (0.28 + 0.62 * rnd.random() ** 1.6), (1 - 2 * p) * 0.8)
    wob = seg(q, 0, 0.12) * (1 - seg(q, 0.35, 0.7))                   # thin water sheet at the start
    if wob > 0:
        for sd in (-1, 1):
            ctx.move_to(x + sd * 40, y + 10)
            ctx.curve_to(x + sd * 90, y - h * .10 * wob, x + sd * (80 + spread * .3), y - h * .28 * wob, x + sd * (110 + spread * .45), y - h * .36 * wob)
            ctx.curve_to(x + sd * (110 + spread * .35), y - h * .15 * wob, x + sd * 220, y - 20, x + sd * 230, y + 10)
            ctx.close_path()
            ctx.set_source_rgba(0.75, 0.99, 1, 0.75)
            ctx.fill()


def duck(ctx, x, y, s, t, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s / 50, s / 50)
    ctx.save()
    ctx.scale(1.35, 0.85)
    ball(ctx, 0, 0, 40, (1.0, 0.82, 0.20))
    ctx.restore()
    fillp(ctx, [(-40, -14), (-74, -38), (-52, 10)], (1.0, 0.78, 0.18, 1))
    ball(ctx, 32, -42, 27, (1.0, 0.82, 0.20))
    fillp(ctx, [(54, -48), (84, -38), (54, -30)], (0.98, 0.45, 0.2, 1))
    ctx.set_source_rgb(0.1, 0.06, 0.2)
    ctx.arc(41, -48, 4.5, 0, TAU)
    ctx.fill()
    ctx.set_source_rgba(0.9, 0.62, 0.1, 0.8)
    ctx.set_line_width(5)
    ctx.arc(-8, -2, 18, 0.2, 2.4)
    ctx.stroke()
    ctx.restore()


# ------------------------------------------------------------------------------------------------ the swimmer
POSE = {   # (upper, lower) of: back arm, front arm, back leg, front leg. 0 = down along the body, PI = straight over the head
    "stand": ((0.15, 0.25), (-0.15, 0.1), (0.05, 0.0), (-0.08, -0.05)),
    "dive": ((PI - 0.12, PI), (PI + 0.05, PI), (0.08, 0.0), (-0.02, -0.05)),
    "tuck": ((0.9, 1.7), (0.8, 1.6), (1.9, -0.3), (1.75, -0.4)),
    "joy": ((2.4, 2.9), (-2.4, -2.9), (0.45, -0.2), (-0.35, -0.9)),
    "float": ((1.25, 1.5), (-1.25, -1.5), (0.25, 0.1), (-0.25, -0.1)),
}


def swimmer(ctx, x, y, s, t, pose="stand", rot=0.0, kick=0.0, run=0.0, stroke=0.0, fins=None, face="smile", flip=1, wave=0.0, cap=GOLD, shirt=NAVY, skin=SKIN):
    """(x, y) = the hips; about 3.2 * s tall, looks to the right (flip=-1: left). fins: None, "small", "mono"."""
    ba, fa, bl, fl = [list(p) for p in POSE[pose]]
    b = 0.05 * math.sin(t * 3)
    ba[0] += b
    fa[0] -= b
    if kick:                                                          # flutter kick
        for p, ph in ((bl, 0), (fl, PI)):
            p[0] += kick * 0.38 * math.sin(t * 15 + ph)
            p[1] += kick * 0.5 * math.sin(t * 15 + ph - 0.9)
    if run:
        r = t * run
        for leg, ph in ((bl, 0), (fl, PI)):
            leg[0], leg[1] = 0.35 + 0.95 * math.sin(r + ph), 0.35 + 0.95 * math.sin(r + ph) - 0.75 - 0.55 * math.cos(r + ph)
        for arm, ph in ((ba, PI), (fa, 0)):
            arm[0] = 0.9 * math.sin(r + ph)
            arm[1] = arm[0] + 1.35
    if stroke:                                                        # breaststroke pull
        q = 0.5 + 0.5 * math.sin(t * stroke)
        ba, fa = [lerp(PI, 1.2, q), lerp(PI, 1.9, q)], [lerp(PI, 1.0, q), lerp(PI, 1.7, q)]
    if wave:
        fa = [-2.3, -2.8 + 0.5 * math.sin(t * 9)]
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(flip * s / 100, s / 100)

    def leg(p, sx, dark):
        k = (sx + 54 * math.sin(p[0]), 10 + 54 * math.cos(p[0]))
        f = (k[0] + 56 * math.sin(p[1]), k[1] + 56 * math.cos(p[1]))
        c = mix(skin, VIO, 0.18) if dark else skin
        tube(ctx, [(sx, 10), k, f], 27, c)
        m = (sx + (k[0] - sx) * .62, 10 + (k[1] - 10) * .62)
        tube(ctx, [(sx, 6), m], 36, mix(CORAL, VIO, 0.18) if dark else CORAL)
        a = p[1]
        if fins == "small":
            tip = (f[0] + 74 * math.cos(a * .6) + 10 * math.sin(a), f[1] + 14 - 60 * math.sin(a * .6))
            n = (0.0, 1.0)
            fillp(ctx, [(f[0] - 10, f[1] - 4), (tip[0], tip[1] - 14), (tip[0] + 10, tip[1] + 12), (f[0] - 14, f[1] + 18)], lin(f[0], f[1], tip[0], tip[1], mix(GOLD, CORAL, .4), GOLD))
        elif fins != "mono":
            tube(ctx, [f, (f[0] + 24 * math.cos(a * .8), f[1] + 6 - 20 * math.sin(a * .8))], 20, c)
        return f

    def arm(p, sx, dark):
        e = (sx + 56 * math.sin(p[0]), -92 + 56 * math.cos(p[0]))
        h = (e[0] + 60 * math.sin(p[1]), e[1] + 60 * math.cos(p[1]))
        c = mix(skin, VIO, 0.18) if dark else skin
        tube(ctx, [(sx, -92), e, h], 20, c)
        tube(ctx, [(sx, -92), (sx + (e[0] - sx) * .7, -92 + (e[1] + 92) * .7)], 27, mix(shirt, VIO, 0.3) if dark else mix(shirt, WHT, .06))
        ball(ctx, h[0], h[1], 13, c)
    arm(ba, 14, True)
    f1 = leg(bl, 8, True)
    f2 = leg(fl, -8, False)
    if fins == "mono":                                                # one big dolphin tail
        fx, fy = (f1[0] + f2[0]) / 2, (f1[1] + f2[1]) / 2
        sw = 24 * math.sin(t * 9)
        ctx.new_path()
        ctx.move_to(fx - 24, fy - 26)
        ctx.curve_to(fx - 30, fy + 30, fx - 110, fy + 50, fx - 128 + sw, fy + 128)
        ctx.curve_to(fx - 60 + sw, fy + 92, fx - 20 + sw, fy + 92, fx + sw, fy + 104)
        ctx.curve_to(fx + 20 + sw, fy + 92, fx + 60 + sw, fy + 92, fx + 128 + sw, fy + 128)
        ctx.curve_to(fx + 110, fy + 50, fx + 30, fy + 30, fx + 24, fy - 26)
        ctx.close_path()
        ctx.set_source(lin(fx, fy - 20, fx, fy + 120, (0.10, 0.55, 0.62), AQUA, IVORY))
        ctx.fill()
    ctx.new_path()                                                    # body: striped swim shirt
    ctx.move_to(-30, -104)
    ctx.curve_to(-40, -60, -34, -20, -27, 16)
    ctx.line_to(27, 16)
    ctx.curve_to(33, -20, 42, -60, 30, -104)
    ctx.curve_to(12, -114, -12, -114, -30, -104)
    ctx.close_path()
    ctx.save()
    ctx.set_source(lin(-38, 0, 38, 0, mix(shirt, WHT, 0.22), shirt, mix(shirt, VIO, 0.5)))
    ctx.fill_preserve()
    ctx.clip()
    for i in range(4):
        ctx.rectangle(-50, -90 + i * 25, 100, 10)
    ctx.set_source_rgba(1, 1, 1, 0.92)
    ctx.fill()
    ctx.rectangle(-50, -4, 100, 30)
    ctx.set_source_rgb(*CORAL)
    ctx.fill()
    ctx.restore()
    ctx.new_path()
    arm(fa, -16, False)
    tube(ctx, [(2, -108), (3, -120)], 22, mix(skin, VIO, .12))        # neck
    hx, hy = 6, -152 + 1.5 * math.sin(t * 3)                          # head
    ball(ctx, hx, hy, 40, skin, 0.3)
    ball(ctx, hx + 40, hy + 6, 7, skin, 0.3)                          # nose
    ctx.save()
    ctx.translate(hx, hy)
    ctx.rotate(-0.16)
    ctx.new_path()
    ctx.arc(0, -3, 43, PI, TAU)
    ctx.curve_to(43, 8, -43, 14, -43, -3)
    ctx.close_path()
    ctx.set_source(rad(0, -8, 48, mix(cap, WHT, .5), cap, mix(cap, CORAL, .45), fx=-.35, fy=-.5))
    ctx.fill()
    ctx.set_line_width(5)
    ctx.set_source_rgba(1, 1, 1, 0.75)
    ctx.arc(0, 0, 33, PI * 1.15, PI * 1.6)
    ctx.stroke()
    ctx.restore()
    ctx.set_line_width(8)                                             # goggles
    ctx.set_source_rgb(*NAVY)
    ctx.move_to(hx - 40, hy - 4)
    ctx.line_to(hx + 34, hy + 0)
    ctx.stroke()
    blink = (t % 2.9) < 0.1
    for ex, r in ((29, 12), (4, 14)):
        ctx.save()
        ctx.translate(hx + ex, hy + 1)
        ctx.scale(0.9, 1)
        ctx.arc(0, 0, r, 0, TAU)
        ctx.restore()
        ctx.set_source(lin(hx + ex - r, hy - r, hx + ex + r, hy + r, (0.92, 1, 1), (0.62, 0.92, 0.98)))
        ctx.fill_preserve()
        ctx.set_line_width(5)
        ctx.set_source_rgb(*CORAL)
        ctx.stroke()
        ctx.set_source_rgb(0.1, 0.07, 0.2)
        if blink:
            ctx.rectangle(hx + ex - 6, hy, 12, 3)
        else:
            ctx.arc(hx + ex + 3, hy + 1, 5.4, 0, TAU)
        ctx.fill()
    ctx.set_source_rgb(0.52, 0.12, 0.18)                              # mouth
    if face == "wow":
        ctx.arc(hx + 22, hy + 24, 7 + math.sin(t * 8), 0, TAU)
    else:
        ctx.arc(hx + 19, hy + 17, 12, 0.0, PI)
        ctx.close_path()
    ctx.fill()
    ctx.restore()
    ctx.new_path()


def poolside(ctx, t, y=1180, x0=250, floor=1660, k=1.0, wy=None, front=True, amp=12):
    """Side view of a pool cut into the Moon."""
    fillp(ctx, [(x0 - 60, y - 6), (W + 20, y - 6), (W + 20, H + 20), (x0 - 60, H + 20)], lin(0, y, 0, floor + 200, mix(LAV, PEACH, .3), DUSK, VIO))
    ctx.rectangle(x0, y, W + 20 - x0, floor - y)
    ctx.set_source(lin(0, y, 0, floor, (0.13, 0.42, 0.60), (0.04, 0.18, 0.38)))
    ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.10)                                # tiles
    ctx.set_line_width(3)
    for i in range(int((W - x0) / 70) + 2):
        ctx.move_to(x0 + i * 70, y)
        ctx.line_to(x0 + i * 70, floor)
    for i in range(int((floor - y) / 70) + 1):
        ctx.move_to(x0, y + i * 70)
        ctx.line_to(W + 20, y + i * 70)
    ctx.stroke()
    ctx.rectangle(x0 - 60, y - 12, 64, 30)
    ctx.set_source(lin(0, y - 12, 0, y + 18, IVORY, LAV))
    ctx.fill()


# ------------------------------------------------------------------------------------------------ scenes
@scene
def sh3_hook(ctx, u, t, line):
    """Inside a glass dome on the Moon: you run along the diving board, spring off and sail in a huge slow arc past the Earth."""
    kj, kp, kw = cue(line, "jump", 0.5), cue(line, "moon", 0.75), cue(line, "happens", 0.95)
    fl = seg(u, kj - 0.02, 1.02)
    z = 1.0 + 0.10 * math.sin(min(1, fl * 1.2) * PI)
    ctx.save()
    ctx.translate(W / 2, 900)
    ctx.scale(z, z)
    ctx.translate(-W / 2 - 20 * fl, -900 + 60 * math.sin(fl * PI))
    sky(ctx, t, 1200, 800, 720, 150)
    dunes(ctx, 1040, 40, mix(PEACH, LAV, 0.4), DUSK, 1.3, t * 8)
    dunes(ctx, 1110, 26, LAV, DUSK, 4.1, t * 14)
    poolside(ctx, t, 1230, 400, 1720)
    water(ctx, 1262, t, 400, W + 20, 1720, back=True)
    duck(ctx, 985 + 22 * math.sin(t), surf(985, 1240, t), 44, t, 0.10 * math.sin(t * 2))
    # diving board
    bend = 34 * math.exp(-max(0, u - kj) * 14) * math.cos((u - kj) * 60) if u > kj else 16 * abs(math.sin(t * 9)) * u / kj
    tube(ctx, [(150, 1220), (150, 1010)], 34, DUSK)
    ctx.set_line_width(24)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source(lin(0, 990, 0, 1016, IVORY, CORAL))
    ctx.move_to(-40, 1000)
    ctx.curve_to(180, 1000, 330, 1000 + bend * 0.3, 480, 1000 + bend)
    ctx.stroke()
    if fl <= 0.0:
        q = u / max(0.05, kj)
        x = lerp(70, 455, q)
        swimmer(ctx, x, 868 + bend * 0.5 * q - 12 * abs(math.sin(t * 10)), 122, t, run=10, face="smile")
    else:
        x = lerp(455, 800, fl)
        y = lerp(868, 1130, fl) - 4 * 330 * fl * (1 - fl)
        for i in range(1, 7):                                         # slow-motion echo of the arc
            q = max(0, fl - i * 0.035)
            ctx.set_source_rgba(1, 0.95, 0.8, 0.20 - i * 0.028)
            ctx.arc(lerp(455, 800, q), lerp(868, 1130, q) - 4 * 330 * q * (1 - q) - 60, 60 - i * 6, 0, TAU)
            ctx.fill()
        p = seg(fl, 0.45, 0.85)
        swimmer(ctx, x, y, 122, t, "joy" if fl < 0.5 else "dive", rot=lerp(-0.15, 2.5, p), face="wow" if fl > 0.2 else "smile", kick=0.4)
    water(ctx, 1262, t, 400, W + 20, 1720)
    bubbles(ctx, 760, 1700, t, 12, 260, 400, 4)
    ctx.restore()
    out = 1 - seg(u, kw - 0.10, kw - 0.05)
    title(ctx, "SWIMMING ON", W / 2, 225, 124, seg(u, -0.04, 0.08) * out)
    title(ctx, "THE MOON?", W / 2, 375, 160, seg(u, 0.02, 0.15) * out)
    q = pop(u, kw - 0.03, 0.05)
    if q > 0:
        title(ctx, "WHAT HAPPENS?", W / 2, 290, 128, q)


@scene
def sh3_dome(ctx, u, t, line):
    """The dome closes over the pool and fills with air; then it vanishes: the water boils, foams and floats off as vapour - poor duck."""
    kd, ka, kw, kb = cue(line, "dome", 0.25), cue(line, "air", 0.4), cue(line, "without", 0.55), cue(line, "boils", 0.85)
    ctx.save()
    sky(ctx, t, 1250, 250, 700, 100, 5, dome=False)
    dunes(ctx, 1080, 46, mix(PEACH, LAV, 0.4), DUSK, 2.2, t * 6)
    dunes(ctx, 1190, 20, LAV, DUSK, 5.0, 0, craters=9)
    cx, cy, R = W / 2, 1300, 440
    boil = seg(u, kw + 0.04, kb + 0.05)
    lvl = lerp(0, 250, seg(u, kw + 0.08, 1.1))
    # pool: a cut block with a glass front
    x0, x1, y0, y1 = 200, 880, 1300, 1660
    ctx.rectangle(x0 - 26, y0 - 14, x1 - x0 + 52, y1 - y0 + 40)
    ctx.set_source(lin(0, y0, 0, y1, IVORY, LAV, DUSK))
    ctx.fill()
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
    ctx.set_source(lin(0, y0, 0, y1, (0.10, 0.30, 0.50), (0.04, 0.16, 0.36)))
    ctx.fill()
    wy = y0 + 30 + lvl
    am = 10 + 30 * boil
    water(ctx, wy, t * (1 + 1.6 * boil), x0, x1, y1, amp=am)
    if boil > 0:
        bubbles(ctx, W / 2, y1, t * 1.8, 60, 320, max(40, y1 - wy), 7, boil, 24)
        rnd = random.Random(5)
        for i in range(34):                                           # vapour shooting up and spreading
            q = (t * rnd.uniform(0.28, 0.5) + rnd.random()) % 1
            xx = W / 2 + rnd.uniform(-300, 300) * (1 + 0.9 * q) + 20 * math.sin(t * 2 + i)
            yy, r = wy - 900 * q, 34 + 120 * q
            ctx.set_source(rad(xx, yy, r, (0.95, 1, 1, 0.40 * boil * (1 - q)), (0.9, 1, 1, 0)))
            ctx.arc(xx, yy, r, 0, TAU)
            ctx.fill()
        for i in range(26):                                           # ice crystals glitter in the vapour
            q = (t * 0.3 + rnd.random()) % 1
            xx, yy = W / 2 + rnd.uniform(-430, 430), wy - 800 * q
            s = 9 * (0.5 + 0.5 * math.sin(t * 8 + i))
            ctx.set_source_rgba(1, 1, 1, 0.9 * boil * (1 - q))
            ctx.rectangle(xx - s, yy - 1.5, 2 * s, 3)
            ctx.rectangle(xx - 1.5, yy - s, 3, 2 * s)
            ctx.fill()
    duck(ctx, W / 2 + 90 * math.sin(t * 0.9), surf(W / 2, wy, t, am) - 28, 62, t, (0.10 + 0.35 * boil) * math.sin(t * (2.4 + 7 * boil)))
    # the dome
    k = seg(u, 0.03, kd + 0.05) * (1 - seg(u, kw, kw + 0.05))
    if k > 0:
        air = seg(u, kd, ka + 0.05)
        ctx.arc(cx, cy, R * 1.03, -PI, 0)
        ctx.set_source(rad(cx, cy, R * 1.03, (0.6, 0.95, 1, 0.10 * k), (0.6, 0.95, 1, 0.16 * k + 0.12 * air * k)))
        ctx.fill()
        ctx.save()
        ctx.rectangle(0, cy - R * 1.08 * k, W, R * 1.1 * k + 6)
        ctx.clip()
        ribs(ctx, cx, cy, R * 1.03, t)
        ctx.restore()
        rnd = random.Random(8)
        for i in range(int(20 * air)):                                # swirls of air
            g, d = rnd.uniform(PI, TAU), rnd.uniform(0.25, 0.85) * R
            xx, yy = cx + d * math.cos(g) + 26 * math.sin(t * 1.6 + i), cy + d * math.sin(g) + 12 * math.cos(t * 2 + i)
            ctx.set_line_width(6)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_source_rgba(1, 1, 1, 0.6)
            ctx.move_to(xx - 34, yy)
            ctx.curve_to(xx - 10, yy - 16, xx + 10, yy + 16, xx + 34, yy)
            ctx.stroke()
    if kw < u < kw + 0.12:                                            # it pops like a bubble
        q = (u - kw) / 0.12
        for i in range(22):
            g = PI + PI * i / 21
            ctx.set_line_width(12 * (1 - q) + 1)
            ctx.set_source_rgba(1, 1, 1, 1 - q)
            ctx.move_to(cx + R * (1.03 + .1 * q) * math.cos(g), cy + R * (1.03 + .1 * q) * math.sin(g))
            ctx.line_to(cx + R * (1.12 + .5 * q) * math.cos(g), cy + R * (1.12 + .5 * q) * math.sin(g))
            ctx.stroke()
    ctx.restore()
    if u < kw - 0.01:
        title(ctx, "STEP 1:", W / 2, 215, 96, seg(u, -0.03, 0.08))
        title(ctx, "A DOME OF AIR", W / 2, 355, 126, pop(u, kd))
    else:
        title(ctx, "NO DOME?", W / 2, 225, 130, pop(u, kw))
        title(ctx, "WATER BOILS!", W / 2, 380, 136, pop(u, kb - 0.02), IVORY, CORAL)


@scene
def sh3_float(ctx, u, t, line):
    """You dive through the surface; then a split screen: Earth pool and Moon pool - you float at exactly the same height."""
    kd, ks, kf, ke = cue(line, "dive", 0.02), cue(line, "surprise", 0.25), cue(line, "float", 0.5), cue(line, "exactly", 0.65)
    c = seg(u, ks + 0.02, kf - 0.02)
    # left/right pictures share one water line
    def half(moon):
        if moon:
            sky(ctx, t, 1100, 800, 660, 120, 3)
            dunes(ctx, 900, 40, mix(PEACH, LAV, .4), DUSK, 1.0, t * 8)
        else:
            ctx.set_source(lin(0, 0, 0, 1050, (0.30, 0.66, 0.96), (0.72, 0.92, 1.0), (1.0, 0.95, 0.80)))
            ctx.paint()
            ctx.set_source(rad(200, 660, 190, (1, 0.98, 0.7, 1), (1, 0.85, 0.4, 0.5), (1, 0.8, 0.4, 0)))
            ctx.arc(200, 660, 190, 0, TAU)
            ctx.fill()
            for i in range(4):                                        # palm trees
                px = 30 + i * 150
                tube(ctx, [(px, 1010), (px + 16, 900), (px + 10, 800)], 20, (0.55, 0.36, 0.24))
                for j in range(6):
                    g = PI + j * PI / 5 + 0.08 * math.sin(t * 2 + i + j)
                    ctx.move_to(px + 10, 800)
                    ctx.curve_to(px + 10 + 50 * math.cos(g), 780 + 70 * math.sin(g), px + 10 + 90 * math.cos(g), 790 + 50 * math.sin(g), px + 10 + 108 * math.cos(g), 836 + 30 * math.sin(g))
                    ctx.curve_to(px + 10 + 70 * math.cos(g), 810 + 40 * math.sin(g), px + 10 + 40 * math.cos(g), 806 + 20 * math.sin(g), px + 10, 800)
                    ctx.set_source_rgb(0.16, 0.56, 0.40)
                    ctx.fill()
        ctx.rectangle(0, 1010, W, H)
        ctx.set_source(lin(0, 1010, 0, 1700, (0.13, 0.42, 0.60), (0.03, 0.14, 0.34)))
        ctx.fill()
        water(ctx, 1040, t, back=True)
    wy = 1040
    bob = 10 * math.sin(t * 1.5)
    if c < 1:
        half(True)
        q = seg(u, -0.05, ks)                                         # the dive: in at the left, down, and up again
        x = lerp(330, 640, q)
        y = lerp(640, 1420, q)
        swimmer(ctx, x, y, 128, t, "dive", rot=2.5 + 0.3 * q, kick=1.0 if y > wy else 0.2, face="smile")
        crown(ctx, 520, wy, seg(u, ks * .42, ks * 1.5) * 1.1, 420, 260, 40, 5)
        water(ctx, wy, t)
        if y > wy - 40:
            bubbles(ctx, x, y + 40, t, 26, 110, 420, 6)
        for i in range(3):
            ctx.save()
            ctx.translate(520, wy)
            ctx.scale(1, 0.16)
            ctx.arc(0, 0, 60 + (t * 260 + i * 130) % 420, 0, TAU)
            ctx.restore()
            ctx.set_line_width(6)
            ctx.set_source_rgba(1, 1, 1, 0.4)
            ctx.stroke()
    if c > 0:
        for sd, moon in ((0, False), (1, True)):
            ctx.save()
            ctx.rectangle(sd * W / 2, H * (1 - c) * (1 if sd else -1), W / 2, H)
            ctx.clip()
            ctx.translate(-270 if not sd else 270, H * (1 - c) * (1 if sd else -1))
            if moon:
                ctx.translate(-70, 0)
            half(moon)
            hx = 540 if not sd else 610
            hx = 540 if sd == 0 else 610 - 270 + 270
            swimmer(ctx, hx - (30 if sd else 0), wy + 118 + bob, 132, t, "float", rot=0.04 * math.sin(t * 1.5), kick=0.35, face="smile")
            water(ctx, wy, t, amp=10)
            bubbles(ctx, hx, 1700, t, 10, 200, 560, 3 + sd)
            ctx.restore()
        ctx.rectangle(W / 2 - 6, H * (1 - c) / 2, 12, H * c)
        ctx.set_source_rgb(*IVORY)
        ctx.fill()
        tag(ctx, "EARTH", W * 0.25, 480, 62, seg(c, 0.6, 1), (0.16, 0.56, 0.40))
        tag(ctx, "MOON", W * 0.75, 480, 62, seg(c, 0.6, 1), MAG)
        q = pop(u, ke)
        if q > 0:                                                     # one ruler line across both
            ctx.set_dash([28, 18], -t * 50)
            ctx.set_line_width(11)
            ctx.set_source_rgb(*GOLD)
            ctx.move_to(W / 2 - W / 2 * q, wy - 6)
            ctx.line_to(W / 2 + W / 2 * q, wy - 6)
            ctx.stroke()
            ctx.set_dash([])
            tag(ctx, "SAME LEVEL", W / 2, wy + 330, 70, q, GOLD, NAVY)
    if u < kf - 0.03:
        title(ctx, "SURPRISE!", W / 2, 260, 160, pop(u, ks))
    else:
        title(ctx, "YOU FLOAT", W / 2, 215, 130, pop(u, kf))
        title(ctx, "THE SAME!", W / 2, 360, 130, pop(u, ke))


@scene
def sh3_splash(ctx, u, t, line):
    """Cannonball! On the ruler Earth's splash stays tiny; the Moon splash climbs six times higher and sinks in slow motion."""
    kb, k6, kf = cue(line, "splash", 0.15), cue(line, "six", 0.4), cue(line, "slow", 0.85)
    sky(ctx, t, 1300, 860, 560, 105, 7)
    dunes(ctx, 1210, 36, mix(PEACH, LAV, .4), DUSK, 3.0, t * 6)
    wy = 1390
    ctx.rectangle(0, wy - 40, W, H)
    ctx.set_source(lin(0, wy, 0, H, (0.13, 0.42, 0.60), (0.03, 0.14, 0.34)))
    ctx.fill()
    water(ctx, wy, t, back=True)
    hit = kb + 0.02
    q = seg(u, -0.02, hit)
    if u < hit + 0.03:
        swimmer(ctx, 540, lerp(720, wy + 60, q * q), 140, t, "tuck", rot=0.5 + 3 * q, face="wow")
    # rulers
    H6, H1 = 870, 145
    for x, h, k, col in ((150, H1, seg(u, 0.0, 0.08), (0.45, 0.80, 1.0)), (930, H6, seg(u, k6 - 0.08, k6 + 0.10), GOLD)):
        if k <= 0:
            continue
        ctx.set_line_width(12)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_source_rgb(*col)
        ctx.move_to(x, wy - 20)
        ctx.line_to(x, wy - 20 - h * k)
        for i in range(int(h * k / H1 * 1.001) + 1):
            ctx.move_to(x - 26, wy - 20 - i * H1)
            ctx.line_to(x + 26, wy - 20 - i * H1)
        ctx.stroke()
    d = line.get("_d", 5)
    el = (u - hit) * d                                                # seconds since the hit
    crown(ctx, 150, wy, el / 0.9, H1, 90, 16, 9, 10)                    # Earth: up and down in under a second
    T6 = max(2.6, (1.10 - hit) * d)
    crown(ctx, 540, wy, el / T6, H6, 400, 90, 3, 25)                     # Moon: same push, six times higher, long flight
    if el > 0:
        p = min(1, el / T6)
        duck(ctx, 540 + 170 * p, wy - 40 - 4 * 640 * p * (1 - p), 62, t, 2.2 * p * TAU / 4 + t * 0.8)
    ctx.save()
    water(ctx, wy, t, amp=14 + (26 * math.exp(-max(0, el) * 0.8) if el > 0 else 0))
    ctx.restore()
    if el > 0.4:
        swimmer(ctx, 540, wy + 128, 130, t, "float", kick=0.5, face="wow")
        water(ctx, wy + 40, t, a=0.35)
    tag(ctx, "EARTH", 150, wy - 250, 44, seg(u, 0.0, 0.08), (0.16, 0.50, 0.80))
    tag(ctx, "MOON", 915, wy - H6 - 85, 48, pop(u, k6), MAG)
    if u < kf - 0.02:
        title(ctx, "SPLASH!", W / 2, 225, 150, pop(u, kb, 0.05) * (1 - pop(u, k6, 0.03)))
        title(ctx, "6X HIGHER!", W / 2, 225, 150, pop(u, k6 + 0.03))
    else:
        title(ctx, "SLOW MOTION", W / 2, 225, 132, pop(u, kf))


@scene
def sh3_burst(ctx, u, t, line):
    """The camera follows you: down to the pool floor, a turn, hard kicks up through light and bubbles - and out into the air."""
    kd, kk, kb = cue(line, "down", 0.2), cue(line, "kick", 0.4), cue(line, "burst", 0.65)
    # swimmer's depth below the surface (world y, surface = 0)
    if u < kk:
        q = seg(u, -0.05, kk)
        wy_, rot, x = lerp(160, 1250, q), lerp(2.5, 3.05, q), lerp(300, 560, q)
        if q > 0.82:
            rot = lerp(3.05, 6.28, seg(q, 0.82, 1.0))
        pose, kick = "dive", 1.0
    elif u < kb:
        q = (u - kk) / (kb - kk)
        wy_, rot, x, pose, kick = lerp(1250, 40, q ** 1.5), TAU, lerp(560, 540, q), "dive", 1.6
    else:
        q = seg(u, kb, 1.12)
        wy_, rot, x, pose, kick = 40 - 780 * math.sin(q * PI * 0.56), 0.16 * math.sin(t * 2), 540, "dive" if q < 0.4 else "joy", 0.5
    cam = wy_ * 0.86 + (-40 if u < kb else -150 * seg(u, kb, kb + 0.2))
    sy = 1000 - cam                                                   # screen y of the surface
    sky(ctx, t, max(1200, sy), 800, 620, 150, 9, dy=(min(sy, 1100) - 1100) * 0.35)
    dunes(ctx, sy - 150, 40, mix(PEACH, LAV, .4), DUSK, 2.0, t * 6)
    ctx.rectangle(0, sy - 40, W, H * 3)
    ctx.set_source(lin(0, sy, 0, sy + 1700, (0.10, 0.62, 0.74), (0.05, 0.34, 0.58), (0.03, 0.12, 0.34)))
    ctx.fill()
    if sy < H:
        water(ctx, sy, t, back=True)
    rnd = random.Random(12)
    for i in range(12):                                               # tiled wall slides past, so speed is visible
        yy = sy + 90 + i * 150
        if -20 < yy < H + 20:
            ctx.set_source_rgba(1, 1, 1, 0.12)
            ctx.rectangle(0, yy, W, 4)
            ctx.fill()
            tag(ctx, f"{i + 1}", 60, yy, 34, 1.0, (0.08, 0.40, 0.62)) if 130 < yy < 1530 else None
    fy = sy + 1560                                                    # floor with drain and a lost ring
    if fy < H:
        ctx.rectangle(0, fy, W, H)
        ctx.set_source(lin(0, fy, 0, fy + 300, (0.36, 0.72, 0.80), (0.08, 0.30, 0.50)))
        ctx.fill()
        ctx.set_line_width(20)
        ctx.set_source_rgb(*CORAL)
        ctx.save()
        ctx.translate(800, fy + 30)
        ctx.scale(1, 0.4)
        ctx.arc(0, 0, 60, 0, TAU)
        ctx.restore()
        ctx.stroke()
    py = 1000 + (wy_ - cam)
    if u > kb - 0.02:                                                 # water column behind the leap
        q = seg(u, kb - 0.02, 1.1)
        fillp(ctx, [(540 - 130, sy + 20), (540 - 40, lerp(sy, py + 190, 0.85)), (540 + 40, lerp(sy, py + 190, 0.85)), (540 + 130, sy + 20)], lin(0, py, 0, sy, (1, 1, 1, 0.2), (0.7, 1, 1, 0.8)))
    if kk <= u < kb:                                                  # power streaks
        for i in range(16):
            xx = 540 + rnd.uniform(-330, 330)
            yy = (rnd.uniform(0, H) + t * 1500) % H
            ctx.set_line_width(5)
            ctx.set_source_rgba(1, 1, 1, 0.35)
            ctx.move_to(xx, yy)
            ctx.line_to(xx, yy + 150)
            ctx.stroke()
    if u > kb:
        crown(ctx, 540, sy, (u - kb) * line.get("_d", 4) / 2.6, 620, 420, 80, 4, 24)
    swimmer(ctx, x, py, 150, t, pose, rot=rot, kick=kick, face="wow" if u > kb else "smile")
    if u < kb:
        bubbles(ctx, x, py + 120, t, 34, 120, 520 if u < kk else -560, 6)
    if sy < H:
        water(ctx, sy, t, bot=sy + 1700, a=0.55, amp=16 + 14 * seg(u, kb, kb + 0.05))
    if u < kk:
        title(ctx, "SWIM DOWN...", W / 2, 260, 124, pop(u, kd))
    elif u < kb:
        title(ctx, "KICK HARD!", W / 2, 260, 150, pop(u, kk, 0.05))
    else:
        title(ctx, "DOLPHIN MODE!", W / 2, 260, 130, pop(u, cue(line, "dolphin", 0.85), 0.06))


@scene
def sh3_compare(ctx, u, t, line):
    """Two pools side by side with a ruler: on Earth you barely clear the water, on the Moon you sail over three feet up."""
    ke, k8, kh, k3 = cue(line, "earth", 0.1), cue(line, "eight", 0.4), cue(line, "here", 0.62), cue(line, "three", 0.85)
    wy = 1330
    ft = 165                                                          # pixels per foot
    d = line.get("_d", 5)
    for sd in (0, 1):
        ctx.save()
        ctx.rectangle(sd * W / 2, 0, W / 2, H)
        ctx.clip()
        if sd:
            sky(ctx, t, 1250, 930, 690, 95, 4)
            dunes(ctx, 1130, 40, mix(PEACH, LAV, .4), DUSK, 1.0, t * 8)
        else:
            ctx.set_source(lin(0, 0, 0, 1250, (0.24, 0.60, 0.95), (0.70, 0.91, 1.0), (1.0, 0.95, 0.80)))
            ctx.paint()
            for i in range(3):
                cx, cy = (120 + i * 260 + t * 26) % 800 - 120, 640 + 110 * (i % 2)
                for dx, dy, r in ((-46, 6, 34), (0, -12, 48), (50, 4, 36)):
                    ctx.new_sub_path()
                    ctx.arc(cx + dx, cy + dy, r, 0, TAU)
                ctx.set_source_rgba(1, 1, 1, 0.9)
                ctx.fill()
            fillp(ctx, [(0, 1180), (180, 1100), (360, 1170), (560, 1110), (560, 1400), (0, 1400)], lin(0, 1100, 0, 1350, (0.40, 0.76, 0.46), (0.16, 0.50, 0.40)))
        ctx.rectangle(0, wy - 40, W, H)
        ctx.set_source(lin(0, wy, 0, H, (0.13, 0.45, 0.62), (0.03, 0.14, 0.34)))
        ctx.fill()
        water(ctx, wy, t, back=True)
        cx = 230 if sd == 0 else 760
        st, top, T = (ke + 0.04, 0.66, 0.55) if sd == 0 else (kh, 3.3, 2.2)
        el = (u - st) * d
        if sd == 0:                                                   # hops again and again, always low
            p = (el / 0.75) % 1 if el > 0 else 0
        else:
            p = min(1, el / T / 1.35) if el > 0 else 0
            if u > 0.985 and p >= 1:
                p = 1
        h = 4 * top * ft * p * (1 - p) if el > 0 else 0
        if sd == 1 and el > 0:
            p = min(0.5, el / T)                                      # rise fast, then hang at the top to be read
            h = 4 * top * ft * p * (1 - p) - 10 * math.sin(t * 2) * (p >= 0.5)
        # hidden part of the body stays under water: feet leave the water by h
        base = wy + 190 - 132 if False else wy - 132
        yy = (wy + 118) if el <= 0 else base - h + (0 if p > 0.03 else 0)
        yy = yy if el <= 0 else lerp(wy + 118, base - h, seg(el, 0, 0.12))
        if sd == 0 and el > 0:
            yy = lerp(wy + 118, base - top * ft, max(0, math.sin(p * PI)))
        swimmer(ctx, cx, yy, 118, t, "float" if el <= 0 else "dive" if sd == 0 or p < 0.4 else "joy", kick=0.5, face="wow" if sd and el > 0.4 else "smile")
        if el > 0:
            if sd == 0:
                crown(ctx, cx, wy, p, 150, 130, 18, 6, 11)
            else:
                crown(ctx, cx, wy, el / 2.6, 560, 230, 46, 8, 20)
        water(ctx, wy, t, amp=12)
        ctx.restore()
        q = seg(u, k8 - 0.02, k8 + 0.06) if sd == 0 else seg(u, kh, k3 + 0.05)
        if q > 0:                                                     # height bar beside each leap
            bx, hh = (445, top * ft) if sd == 0 else (985, 3.28 * ft)
            ctx.set_line_width(16)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_source_rgb(*(CORAL if sd == 0 else GOLD))
            ctx.move_to(bx, wy - 14)
            ctx.line_to(bx, wy - 14 - hh * q)
            for i in range(int(hh * q / ft) + 1):
                ctx.move_to(bx - 24, wy - 14 - i * ft)
                ctx.line_to(bx + 24, wy - 14 - i * ft)
            ctx.stroke()
    ctx.rectangle(W / 2 - 6, 0, 12, H)
    ctx.set_source_rgb(*IVORY)
    ctx.fill()
    tag(ctx, "EARTH", W * 0.25, 210, 62, pop(u, ke), (0.16, 0.50, 0.80))
    tag(ctx, "MOON", W * 0.75, 210, 62, pop(u, kh), MAG)
    title(ctx, "8 INCHES", W * 0.25, 345, 100, pop(u, k8), max_w=450)
    title(ctx, "3+ FEET!", W * 0.75, 345, 110, pop(u, k3 - 0.01), max_w=450)


def giraffe(ctx, x, y, s, t, look=0.0):
    """Feet at (x, y); eyes about 15.5 * s above them."""
    Y = (0.98, 0.76, 0.38)
    B = (0.66, 0.38, 0.20)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    for lx, dark in ((-1.9, 1), (1.5, 1), (-1.4, 0), (2.0, 0)):
        tube(ctx, [(lx * .8, -6), (lx, -3), (lx, -0.3)], 0.62, mix(Y, VIO, 0.25) if dark else Y)
        tube(ctx, [(lx, -0.35), (lx, -0.1)], 0.66, B)
    sw = 0.25 * math.sin(t * 5)
    tube(ctx, [(-2.4, -8), (-3.1, -6.6), (-3.1 + sw, -5.2)], 0.2, B)
    ctx.save()
    ctx.translate(0, -7.4)
    ctx.scale(1.6, 1)
    ball(ctx, 0, 0, 1.75, Y)
    ctx.restore()
    bend = 0.22 * math.sin(t * 1.3)
    neck = [(1.7, -8.0), (2.6, -11.6), (2.9 + bend, -14.8)]
    tube(ctx, neck, 1.35, Y)
    ctx.set_source_rgba(*B, 0.9)
    rnd = random.Random(2)
    for i in range(22):
        if i < 11:
            px, py, r = rnd.uniform(-2.2, 2.0), -7.4 + rnd.uniform(-1.1, 1.0), 0.32
        else:
            q = (i - 11) / 11
            px, py, r = lerp(1.8, 2.85 + bend * q, q) + (0.25 if i % 2 else -0.3), lerp(-8.6, -14.4, q), 0.26
        ctx.new_path()
        for j in range(6):
            g = j * TAU / 6 + i
            ctx.line_to(px + r * rnd.uniform(0.8, 1.15) * math.cos(g), py + r * rnd.uniform(0.8, 1.15) * math.sin(g))
        ctx.close_path()
        ctx.fill()
    hx, hy = 3.1 + bend, -15.5
    for dx in (-0.35, 0.25):
        tube(ctx, [(hx + dx, hy - 0.6), (hx + dx - 0.05, hy - 1.5)], 0.2, Y)
        ball(ctx, hx + dx - 0.05, hy - 1.6, 0.2, B)
    tube(ctx, [(hx - 0.7, hy - 0.4), (hx - 1.5, hy - 0.8 + 0.12 * math.sin(t * 6))], 0.36, Y)
    tube(ctx, [(hx, hy), (hx + 1.7, hy + 0.7)], 1.25, Y)
    tube(ctx, [(hx + 1.8, hy + 0.75), (hx + 2.0, hy + 0.85)], 1.0, (0.99, 0.88, 0.70))
    ctx.set_source_rgb(0.35, 0.2, 0.2)
    ctx.arc(hx + 2.25, hy + 0.55, 0.1, 0, TAU)
    ctx.fill()
    ctx.set_line_width(0.12)
    ctx.arc(hx + 1.7, hy + 0.85, 0.45, 0.3, 1.9)
    ctx.stroke()
    ctx.set_source_rgb(1, 1, 1)
    ctx.arc(hx + 0.45, hy - 0.15, 0.42, 0, TAU)
    ctx.fill()
    ctx.set_source_rgb(0.1, 0.06, 0.2)
    if t % 2.3 < 0.12:
        ctx.rectangle(hx + 0.1, hy - 0.2, 0.7, 0.12)
    else:
        ctx.arc(hx + 0.6, hy - 0.15 + 0.12 * look, 0.24, 0, TAU)
    ctx.fill()
    ctx.restore()
    ctx.new_path()


@scene
def sh3_giraffe(ctx, u, t, line):
    """With a dolphin tail a champion shoots out of the pool, up the 16-foot ruler, until she is nose to nose with a giraffe."""
    km, kl, k6, kg = cue(line, "mermaid", 0.12), cue(line, "leap", 0.4), cue(line, "sixteen", 0.5), cue(line, "eye", 0.7)
    ft = 63.0                                                         # px per foot
    gy = 1500
    sky(ctx, t, 1500, 180, 560, 90, 11)
    dunes(ctx, 1330, 40, mix(PEACH, LAV, .4), DUSK, 2.6, t * 6)
    fillp(ctx, [(-10, gy), (600, gy), (600, H + 10), (-10, H + 10)], lin(0, gy, 0, H, LAV, DUSK))
    ctx.rectangle(600, gy, W, H)
    ctx.set_source(lin(0, gy, 0, H, (0.13, 0.45, 0.62), (0.03, 0.14, 0.34)))
    ctx.fill()
    ctx.rectangle(570, gy - 12, 34, 40)
    ctx.set_source_rgb(*IVORY)
    ctx.fill()
    water(ctx, gy + 14, t, 604, W + 20, back=True)
    k = seg(u, kl, k6 + 0.12)
    lk = lerp(2.0, 0.0, k)
    giraffe(ctx, 205, gy + 60, ft, t, lk)
    # ruler
    r = seg(u, k6 - 0.08, k6 + 0.10)
    ctx.set_line_width(12)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgb(*GOLD)
    ctx.move_to(1010, gy)
    ctx.line_to(1010, gy - 16 * ft * r)
    for i in range(int(8 * r) + 1):
        ctx.move_to(985, gy - 2 * i * ft)
        ctx.line_to(1035, gy - 2 * i * ft)
    ctx.stroke()
    top = gy - 16 * ft + 170                                          # head ends up level with the giraffe's eyes
    if k <= 0:                                                        # circling in the pool: the tail is shown off
        q = u / max(0.05, kl)
        x, y, rot = 800 + 70 * math.cos(t * 3), gy + 120 + 26 * math.sin(t * 3), 0.25 * math.sin(t * 3)
        if q > 0.75:
            y += 160 * seg(q, 0.75, 1)
        x = 800
        swimmer(ctx, x, y - 190 * (1 - seg(q, .75, 1)) + 60, 104, t, "float" if q < .75 else "dive", rot=rot, fins="mono", kick=0.2, cap=CORAL)
        bubbles(ctx, x, H, t, 18, 160, 380, 2)
    else:
        e = 1 - (1 - k) ** 2.2
        y = lerp(gy + 230, top, e) + 14 * math.sin(t * 1.8) * (k >= 1)
        fillp(ctx, [(740, gy + 20), (790, y + 230), (830, y + 230), (880, gy + 20)], lin(0, y, 0, gy, (1, 1, 1, 0.05), (0.7, 1, 1, 0.75 * (1 - 0.6 * seg(u, k6, 1)))))
        crown(ctx, 810, gy + 10, (u - kl) * line.get("_d", 6) / 3.4, 900, 230, 80, 7, 20)
        swimmer(ctx, 810, y, 104, t, "dive" if k < 0.8 else "joy", rot=0.12 * math.sin(t * 2), flip=-1, fins="mono", face="wow" if u < kg else "smile", cap=CORAL)
    water(ctx, gy + 14, t, 604, W + 20, amp=12)
    if u > kg:                                                        # eye to eye
        q = pop(u, kg)
        ey = gy + 60 - 15.65 * ft
        ctx.set_dash([20, 14], -t * 60)
        ctx.set_line_width(9)
        ctx.set_source_rgba(*IVORY, q)
        ctx.move_to(560, ey + 14)
        ctx.line_to(lerp(560, 735, q), ey + 14)
        ctx.stroke()
        ctx.set_dash([])
        for i in range(3):
            p = (t * 0.7 + i / 3) % 1
            hx, hy, s = 640 + 30 * math.sin(t * 3 + i * 2), ey - 60 - 170 * p, 22 * (1 - 0.4 * p)
            ctx.set_source_rgba(*CORAL, 1 - p)
            ctx.arc(hx - s * .5, hy, s * .55, PI, 0)
            ctx.arc(hx + s * .5, hy, s * .55, PI, 0)
            ctx.line_to(hx, hy + s * 1.2)
            ctx.close_path()
            ctx.fill()
    if u < k6 - 0.02:
        title(ctx, "MERMAID FIN", W / 2, 230, 132, pop(u, km))
    else:
        title(ctx, "16 FEET UP!", W / 2, 230, 150, pop(u, k6))


@scene
def sh3_run(ctx, u, t, line):
    """Small fins on: you sprint across the water, every step throws up a splash, the Moon rolls by behind you."""
    kw, kf, kr = cue(line, "weirder", 0.1), cue(line, "fins", 0.35), cue(line, "run", 0.55)
    go = seg(u, kf + 0.02, kr + 0.05)
    d = line.get("_d", 5)
    x_t = max(0.0, (u - kf) * d)
    sh = 90 * t + 620 * max(0, x_t - 0.2) * go
    sky(ctx, t, 1250, 250, 640, 140, 13)
    dunes(ctx, 1080, 70, mix(PEACH, LAV, .4), DUSK, 1.0, sh * 0.18)
    dunes(ctx, 1190, 40, LAV, DUSK, 3.3, sh * 0.42, craters=8)
    wy = 1370
    ctx.rectangle(0, wy - 40, W, H)
    ctx.set_source(lin(0, wy, 0, H, (0.13, 0.45, 0.62), (0.03, 0.14, 0.34)))
    ctx.fill()
    water(ctx, wy, t, back=True)
    for i in range(9):                                                # glints racing backwards on the water
        xx = (i * 170 - sh * 1.0) % (W + 300) - 150
        ctx.set_source_rgba(1, 1, 1, 0.75)
        ctx.rectangle(xx, wy + 50 + (i * 53) % 210, 100 + 80 * go, 7)
        ctx.fill()
    for i in range(3):                                                # lane ropes / buoys
        xx = (i * 480 - sh * 1.0) % (W + 500) - 200
        ball(ctx, xx, surf(xx, wy - 20, t), 32, CORAL if i % 2 else GOLD)
    s = 150
    ph = 17.0
    lift = seg(u, kf, kf + 0.10)
    if go <= 0:                                                       # standing on the edge pad, showing the fins
        swimmer(ctx, 540, lerp(wy - 178, wy - 178, lift) - 30 * abs(math.sin(t * 6)), s, t, "stand", fins="small" if u > kf - 0.02 else None, wave=1, face="smile")
        ctx.rectangle(330, wy - 6, 420, 44)
        ctx.set_source(lin(0, wy, 0, wy + 40, IVORY, CORAL))
        ctx.fill()
        if u > kf - 0.02:
            q = seg(u, kf - 0.02, kf + 0.08)
            for i in range(10):
                g = PI + i * PI / 9
                ctx.set_line_width(9 * (1 - q) + 1)
                ctx.set_source_rgba(*GOLD, 1 - q)
                ctx.move_to(560 + 130 * math.cos(g), wy - 20 + 110 * math.sin(g))
                ctx.line_to(560 + (150 + 140 * q) * math.cos(g), wy - 20 + (130 + 120 * q) * math.sin(g))
                ctx.stroke()
    else:
        ctx.rectangle(330 - (sh - 90 * t) * 1.0, wy - 6, 420, 44)
        ctx.set_source(lin(0, wy, 0, wy + 40, IVORY, CORAL))
        ctx.fill()
        for i in range(7):                                            # each step leaves a splash that drifts back
            p = ((t * ph / PI) + i) % 7 / 7
            crown(ctx, 575 - 720 * p * go, wy, 0.06 + p * 1.0, 230, 130, 13, 20 + i, 15)
        swimmer(ctx, 540, wy - 162 - 22 * abs(math.sin(t * ph)), s, t, run=ph, rot=0.14 * go, fins="small", face="wow" if u < kr + 0.2 else "smile")
        for i in range(9):                                            # wind
            yy = 760 + i * 66
            xx = (i * 331 - t * 1300) % (W + 500) - 250
            ctx.set_line_width(5)
            ctx.set_source_rgba(1, 1, 1, 0.30 * go)
            ctx.move_to(xx, yy)
            ctx.line_to(xx + 190, yy)
            ctx.stroke()
    water(ctx, wy, t, amp=12)
    if u < kr - 0.02:
        title(ctx, "WEIRDER...", W / 2, 240, 140, pop(u, kw) * (1 - pop(u, kf - 0.06, 0.02)))
        title(ctx, "LITTLE FINS", W / 2, 240, 140, pop(u, kf - 0.03))
    else:
        title(ctx, "RUN ON", W / 2, 215, 140, pop(u, kr))
        title(ctx, "WATER!", W / 2, 385, 190, pop(u, cue(line, "water", 0.9), 0.06), IVORY, AQUA)


@scene
def sh3_lab(ctx, u, t, line):
    """The real experiment: a runner hangs in a harness over a wading pool while the gravity dial drops to the Moon; 4 of 6 lamps light."""
    kt, kp, kg, k4 = cue(line, "tested", 0.12), cue(line, "wading", 0.25), cue(line, "gravity", 0.5), cue(line, "four", 0.7)
    ctx.set_source(lin(0, 0, 0, 1500, (0.98, 0.78, 0.62), (0.97, 0.62, 0.55), (0.62, 0.36, 0.58)))
    ctx.paint()
    for i in range(3):                                                # lab windows with moving sun light
        x = 70 + i * 340
        ctx.rectangle(x, 640, 260, 330)
        ctx.set_source(lin(x, 640, x + 260, 970, (0.70, 0.93, 1), (1, 0.96, 0.84)))
        ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.5)
        xx = x + (t * 40 + i * 70) % 330 - 70
        ctx.save()
        ctx.rectangle(x, 640, 260, 330)
        ctx.clip()
        fillp(ctx, [(xx, 640), (xx + 60, 640), (xx - 40, 970), (xx - 100, 970)], (1, 1, 1, 0.45))
        ctx.restore()
        ctx.rectangle(x + 126, 640, 8, 330)
        ctx.set_source_rgb(*IVORY)
        ctx.fill()
    ctx.rectangle(0, 1400, W, H)
    ctx.set_source(lin(0, 1400, 0, H, (0.55, 0.36, 0.60), VIO))
    ctx.fill()
    # frame + pulley
    for x in (215, 865):
        tube(ctx, [(x, 1500), (x, 600)], 34, LAV)
    tube(ctx, [(215, 600), (865, 600)], 38, LAV)
    ball(ctx, 540, 610, 40, GOLD)
    ph = 13.0
    g = seg(u, kg - 0.10, kg + 0.05)
    y = 1180 - 26 * abs(math.sin(t * ph)) + 60 * (1 - g)
    if g < 1:
        y += 18 * math.sin(t * 5)
    # pool behind
    def ring(yy, front):
        ctx.save()
        ctx.translate(540, yy)
        ctx.scale(1, 0.24)
        ctx.arc(0, 0, 330, 0 if front else PI, PI if front else TAU)
        ctx.restore()
        ctx.set_line_width(58)
        ctx.set_source(lin(210, 0, 870, 0, mix(AQUA, WHT, .3), (0.10, 0.62, 0.80), mix(AQUA, WHT, .2)))
        ctx.stroke()
    ring(1400, False)
    ctx.save()
    ctx.translate(540, 1396)
    ctx.scale(1, 0.24)
    ctx.arc(0, 0, 318, 0, TAU)
    ctx.restore()
    ctx.set_source(rad(540, 1396, 320, mix(AQUA, WHT, .4), AQUA, (0.10, 0.62, 0.80)))
    ctx.fill()
    for i in range(4):
        ctx.save()
        ctx.translate(540, 1396)
        ctx.scale(1, 0.22)
        ctx.arc(0, 0, 40 + (t * 170 + i * 70) % 270, 0, TAU)
        ctx.restore()
        ctx.set_line_width(5)
        ctx.set_source_rgba(1, 1, 1, 0.55)
        ctx.stroke()
    ctx.set_line_width(10)                                            # cable + harness
    ctx.set_source_rgb(*NAVY)
    ctx.move_to(540, 645)
    ctx.line_to(540, y - 250)
    ctx.stroke()
    ctx.set_line_width(9)
    for sd in (-1, 1):
        ctx.move_to(540, y - 250)
        ctx.line_to(540 + sd * 62, y - 200)
        ctx.line_to(540 + sd * 44, y - 6)
    ctx.stroke()
    for i in range(4):
        p = ((t * ph / PI) + i) % 4 / 4
        crown(ctx, 540 + (60 if i % 2 else -50), 1396, p * 1.1, 170, 170, 12, 30 + i, 14)
    swimmer(ctx, 540, y, 132, t, run=ph, fins="small", face="smile", cap=CORAL, shirt=(0.10, 0.50, 0.46), skin=(0.60, 0.40, 0.28))
    tube(ctx, [(540 - 44, y - 8), (540 + 44, y - 8)], 20, NAVY)
    ring(1412, True)
    # gravity dial (right)
    q = pop(u, kg - 0.10)
    if q > 0:
        cx, cy, R = 905, 1130, 120 * q
        ball(ctx, cx, cy, R * 1.12, NAVY)
        ctx.arc(cx, cy, R, 0, TAU)
        ctx.set_source_rgb(*IVORY)
        ctx.fill()
        a = lerp(PI * 0.25, -PI * 0.92, g) + 0.03 * math.sin(t * 20)
        ctx.set_line_width(13)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_source_rgb(*CORAL)
        ctx.move_to(cx, cy)
        ctx.line_to(cx + R * 0.72 * math.cos(a), cy + R * 0.72 * math.sin(a))
        ctx.stroke()
        for i in range(9):
            b = PI * 0.25 - i * (PI * 1.17) / 8
            ctx.set_line_width(5)
            ctx.set_source_rgb(*NAVY)
            ctx.move_to(cx + R * .80 * math.cos(b), cy + R * .80 * math.sin(b))
            ctx.line_to(cx + R * .92 * math.cos(b), cy + R * .92 * math.sin(b))
            ctx.stroke()
        tag(ctx, "MOON G" if g > 0.6 else "EARTH G", cx - 6, cy + 175, 40, q, MAG if g > 0.6 else (0.16, 0.50, 0.80))
    # six little runners: four make it, two sink
    for i in range(6):
        k = pop(u, k4 - 0.12 + i * 0.012)
        if k <= 0:
            continue
        x, yy = 140 + i * 160, 480
        ok = i < 4
        on = seg(u, k4 + i * 0.03, k4 + i * 0.03 + 0.05)
        ball(ctx, x, yy, 62 * k, mix(DUSK, (0.25, 0.80, 0.50) if ok else CORAL, on))
        if on > 0:
            ctx.set_line_width(14)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_source_rgba(1, 1, 1, on)
            if ok:
                ctx.move_to(x - 26, yy + 2)
                ctx.line_to(x - 6, yy + 22)
                ctx.line_to(x + 28, yy - 20)
            else:
                ctx.move_to(x - 20, yy - 20)
                ctx.line_to(x + 20, yy + 20)
                ctx.move_to(x + 20, yy - 20)
                ctx.line_to(x - 20, yy + 20)
            ctx.stroke()
    if u < k4 - 0.02:
        title(ctx, "REAL TEST!", W / 2, 260, 150, pop(u, kt))
    else:
        title(ctx, "4 OUT OF 6", W / 2, 260, 150, pop(u, k4))


@scene
def sh3_end(ctx, u, t, line):
    """You drift on a swim ring under the Earth, wave at the viewer; duck and comet pass; subscribe gets its tap."""
    sky(ctx, t, 1250, 790, 760, 165, 17)
    q = (t * 0.32) % 1                                                # comet
    ctx.set_source(lin(1150 - 900 * q, 500 + 260 * q, 1350 - 900 * q, 440 + 260 * q, (1, 1, 1, 0.9), (1, 1, 1, 0)))
    ctx.set_line_width(8)
    ctx.move_to(1150 - 900 * q, 500 + 260 * q)
    ctx.line_to(1350 - 900 * q, 440 + 260 * q)
    ctx.stroke()
    dunes(ctx, 1100, 56, mix(PEACH, LAV, .4), DUSK, 1.7, t * 12)
    wy = 1250
    ctx.rectangle(0, wy - 40, W, H)
    ctx.set_source(lin(0, wy, 0, H, (0.13, 0.45, 0.62), (0.03, 0.14, 0.34)))
    ctx.fill()
    water(ctx, wy, t, back=True)
    x = 430 + 26 * math.sin(t * 0.8)
    y = surf(x, wy, t) - 6
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(0.05 * math.sin(t * 1.4))
    for front in (False, True):
        for i in range(12):                                           # striped swim ring
            a0, a1 = i * TAU / 12, (i + 1) * TAU / 12
            if (math.sin((a0 + a1) / 2) > 0) != front:
                continue
            ctx.save()
            ctx.scale(1, 0.30)
            ctx.new_path()
            ctx.arc(0, 0, 165, a0, a1 + 0.02)
            ctx.restore()
            ctx.set_line_width(66)
            ctx.set_line_cap(cairo.LINE_CAP_BUTT)
            ctx.set_source_rgb(*(CORAL if i % 2 else IVORY))
            ctx.stroke()
        if not front:
            swimmer(ctx, 0, 0, 150, t, "stand", wave=1, face="smile")
    ctx.restore()
    duck(ctx, 860 + 34 * math.sin(t * 0.9), surf(860, wy, t) - 26, 66, t, 0.12 * math.sin(t * 2.1))
    water(ctx, wy + 34, t)
    bubbles(ctx, 540, H, t, 22, 480, 560, 8)
    kb = cue(line, "subscribe", 0.72)
    title(ctx, "WOULD YOU", W / 2, 215, 134, seg(u, -0.02, 0.10))
    title(ctx, "DIVE IN?", W / 2, 385, 180, pop(u, cue(line, "dive", 0.12)))
    tag(ctx, "COMMENT BELOW", W / 2, 555, 60, pop(u, cue(line, "comments", 0.5)), CORAL)
    if u > kb - 0.04:
        ctx.save()
        ctx.translate(W / 2, 1450)
        ctx.scale(1.6, 1.6)
        subscribe_button(ctx, 0, 0, seg(u, kb - 0.04, 1.0))
        ctx.restore()


@scene
def thumb_sh3(ctx, th):
    """Cover: you fly out of the glowing pool in front of the Earth."""
    t = 1.2
    sky(ctx, t, 1350, 640, 860, 330, 2)
    dunes(ctx, 1290, 50, mix(PEACH, LAV, .4), DUSK, 2.0)
    ctx.rectangle(0, 1420, W, H)
    ctx.set_source(lin(0, 1420, 0, H, (0.13, 0.55, 0.70), (0.03, 0.14, 0.34)))
    ctx.fill()
    water(ctx, 1450, t, back=True)
    fillp(ctx, [(400, 1460), (500, 1130), (580, 1130), (680, 1460)], lin(0, 1100, 0, 1460, (1, 1, 1, 0.1), (0.7, 1, 1, 0.85)))
    crown(ctx, 540, 1450, 0.42, 640, 460, 90, 4, 26)
    swimmer(ctx, 540, 960, 190, t, "joy", rot=0.12, face="wow", kick=0.4)
    water(ctx, 1450, t, amp=22)
    title(ctx, "SWIMMING ON", W / 2, 235, 128)
    title(ctx, "THE MOON?", W / 2, 400, 170)
