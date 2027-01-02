"""Short 008 - What If Gravity Kept Getting Stronger?
Look: NEON SIGN / SYNTHWAVE. Everything is a glowing glass tube on a dark violet night: hot pink, cyan, lime, amber.
A light grid is the floor; the stronger gravity gets, the deeper it sags under your feet. Signs flicker on with a buzz.
Hero ("you"): spiky hair, cyan headband, pink tank top, amber shorts, lime sneakers - always. Blood and danger = red."""
import math
import random

import cairocffi as cairo

from ..draw import H, W, lerp, note_text, seg, subscribe_button
from ..scenes import cue, scene

PI, TAU = math.pi, 2 * math.pi
PINK = (1.00, 0.20, 0.62)
CYAN = (0.15, 0.90, 1.00)
LIME = (0.62, 1.00, 0.25)
AMB = (1.00, 0.70, 0.16)
VIO = (0.62, 0.36, 1.00)
RED = (1.00, 0.16, 0.22)
WHT = (1.00, 0.97, 0.95)
SKIN = (1.00, 0.74, 0.55)
NIGHT = (0.07, 0.03, 0.17)
BODY = (0.12, 0.05, 0.22)
FLESH = (0.72, 0.45, 0.38)          # skin is always filled: a warm glow, never a dark face
GROUND = 1430


def mix(a, b, k):
    k = min(1.0, max(0.0, k))
    return tuple(lerp(x, y, k) for x, y in zip(a, b))


def on(u, c, d=.05):
    """Tube switches on at the word: flicker, then steady."""
    x = (u - c + .012) / d
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    return (1.0, .15, .9, .25, .8, 1.0)[int(x * 5.99)]


def pop(u, c, d=.08):
    x = (u - c + .015) / d
    return .001 if x <= 0 else (1 - math.exp(-5 * x) * math.cos(6 * x) if x < 3 else 1.0)


# ------------------------------------------------------------------------------------------------ light
def tube(ctx, f, col, w=8, a=1.0, fill=BODY, fa=.93, glow=1.0, core=.75):
    """A glass tube along a path f(ctx) (or points): halo, colour, white-hot core. Optional dark filling."""
    fn = f if callable(f) else (lambda c: line(c, f))
    if a <= .01:
        return
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.new_path()
    fn(ctx)
    if fill:
        ctx.set_source_rgba(*fill, fa * a)
        ctx.fill_preserve()
    ctx.set_operator(cairo.OPERATOR_ADD)
    for m, al in ((6.5, .05), (4.2, .07), (2.5, .15)):
        ctx.set_source_rgba(*col, al * a * glow)
        ctx.set_line_width(w * m)
        ctx.stroke_preserve()
    ctx.set_operator(cairo.OPERATOR_OVER)
    ctx.set_source_rgba(*col, a)
    ctx.set_line_width(w)
    ctx.stroke_preserve()
    ctx.set_source_rgba(*mix(col, WHT, .82), a * core)
    ctx.set_line_width(w * .36)
    ctx.stroke()


def line(c, pts, close=False):
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    if close:
        c.close_path()


def poly(pts):
    return lambda c: line(c, pts, True)


def curve(c, pts, close=False):
    n = len(pts)
    g = (lambda i: pts[i % n]) if close else (lambda i: pts[min(n - 1, max(0, i))])
    c.move_to(*pts[0])
    for i in range(n if close else n - 1):
        p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
        c.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, *p2)
    if close:
        c.close_path()


def smooth(pts, close=True):
    return lambda c: curve(c, pts, close)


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


def box(x, y, w, h, r=24):
    def f(c):
        q = min(r, w / 2, h / 2)
        c.new_sub_path()
        c.arc(x + w - q, y + q, q, -PI / 2, 0)
        c.arc(x + w - q, y + h - q, q, 0, PI / 2)
        c.arc(x + q, y + h - q, q, PI / 2, PI)
        c.arc(x + q, y + q, q, PI, 1.5 * PI)
        c.close_path()
    return f


def dot(ctx, x, y, r, col, a=1.0):
    ctx.new_path()
    ell(x, y, r)(ctx)
    ctx.set_source_rgba(*col, a)
    ctx.fill()


def halo(ctx, x, y, r, col, a=.5):
    rg = cairo.RadialGradient(x, y, 0, x, y, r)
    rg.add_color_stop_rgba(0, *col, a)
    rg.add_color_stop_rgba(.5, *col, a * .3)
    rg.add_color_stop_rgba(1, *col, 0)
    ctx.set_operator(cairo.OPERATOR_ADD)
    ctx.set_source(rg)
    ctx.rectangle(x - r, y - r, 2 * r, 2 * r)
    ctx.fill()
    ctx.set_operator(cairo.OPERATOR_OVER)


def night(ctx, t, c1=(.30, .07, .38), c0=NIGHT, sunc=None, hz=GROUND, suny=None):
    """Violet sky, tiny stars, optional striped sun on the horizon."""
    lg = cairo.LinearGradient(0, 0, 0, hz)
    lg.add_color_stop_rgb(0, *c0)
    lg.add_color_stop_rgb(.55, *mix(c0, c1, .45))
    lg.add_color_stop_rgb(1, *c1)
    ctx.set_source(lg)
    ctx.rectangle(-200, -200, W + 400, H + 400)
    ctx.fill()
    rnd = random.Random(8)
    for i in range(46):
        x, y = rnd.uniform(0, W), rnd.uniform(0, hz - 260)
        dot(ctx, x, y, 2.4 + 1.8 * math.sin(t * 5 + i * 2), mix(WHT, (CYAN, PINK, VIO)[i % 3], .4), .8)
    if sunc:
        sy = suny or hz - 330
        r = 330
        halo(ctx, 540, sy, 620, sunc, .5)
        ctx.save()
        for i in range(12):                                                          # slats that slide down
            y0 = sy + 20 + ((i + t * .6) % 12) * 30
            ctx.rectangle(0, sy - r - 10, W, 0)
        ctx.new_path()
        y = sy - r
        ctx.rectangle(0, y, W, r)
        for i in range(9):
            q = ((i + t * .8) % 9) / 9
            yy = sy + q * r
            ctx.rectangle(0, yy, W, (r / 9) * (1 - .72 * q))
        ctx.clip()
        lg = cairo.LinearGradient(0, sy - r, 0, sy + r)
        lg.add_color_stop_rgb(0, *mix(AMB, WHT, .2))
        lg.add_color_stop_rgb(.55, *mix(PINK, AMB, .3))
        lg.add_color_stop_rgb(1, *PINK)
        ctx.new_path()
        ell(540, sy, r)(ctx)
        ctx.set_source(lg)
        ctx.fill()
        ctx.restore()


def grid(ctx, t, g=1.0, y=GROUND, cx=540, col=CYAN, speed=0.0, width=250, hitk=0.0):
    """Floor of light in perspective. g = gravity: the net sags under your feet. hitk = shock ring 0..1."""
    dp = 26 * math.log(max(1.0, g)) ** 1.25 * 1.5

    def sag(x, yy):
        q = max(0.0, 1 - (yy - y) / 560)
        return dp * math.exp(-((x - cx) / width) ** 2) * (.35 + .65 * q)
    ctx.new_path()
    ctx.move_to(-100, H + 100)
    for i in range(37):
        x = -100 + i * 36
        ctx.line_to(x, y - 34 + sag(x, y))
    ctx.line_to(W + 200, H + 100)
    ctx.close_path()
    lg = cairo.LinearGradient(0, y - 40, 0, H)
    lg.add_color_stop_rgb(0, .10, .04, .24)
    lg.add_color_stop_rgb(1, .05, .02, .13)
    ctx.set_source(lg)
    ctx.fill()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    rows = [y - 34 + 540 * (((j + (t * speed) % 1) / 9) ** 1.7) for j in range(10)]
    for w, a, op in ((13, .11, cairo.OPERATOR_ADD), (3.6, .95, cairo.OPERATOR_OVER)):
        ctx.set_operator(op)
        ctx.set_line_width(w)
        for j, yy in enumerate(rows):
            ctx.new_path()
            for i in range(37):
                x = -100 + i * 36
                ctx.line_to(x, yy + sag(x, yy))
            k = abs((j / 10) - hitk) < .10 if hitk else False
            ctx.set_source_rgba(*(mix(col, WHT, .7) if k else col), a * (.5 + .05 * j))
            ctx.stroke()
        for i in range(-9, 10):
            ctx.new_path()
            for j in range(9):
                yy = y - 34 + 560 * j / 8
                x = 540 + i * (74 + 150 * j / 8)
                ctx.line_to(x, yy + sag(x, yy))
            ctx.set_source_rgba(*mix(col, VIO, .35), a * .62)
            ctx.stroke()
    ctx.set_operator(cairo.OPERATOR_OVER)
    return dp


def bricks(ctx, t, a=.20, col=VIO):
    """Dark brick wall lit by the signs."""
    ctx.set_line_width(3)
    ctx.set_source_rgba(*col, a)
    for j in range(24):
        y = j * 66
        ctx.move_to(0, y)
        ctx.line_to(W, y)
        for i in range(8):
            x = i * 160 + (80 if j % 2 else 0)
            ctx.move_to(x, y)
            ctx.line_to(x, y + 66)
    ctx.stroke()


def rings(ctx, x, y, k, col, n=3, r=420):
    """Shock waves on the floor."""
    for i in range(n):
        q = k - i * .16
        if 0 < q < 1:
            tube(ctx, ell(x, y, 60 + r * q, (60 + r * q) * .24), col, 8 * (1 - q) + 1, (1 - q), None)


def sparks(ctx, x, y, k, col, n=14, r=300, seed=0):
    if 0 < k < 1:
        for i in range(n):
            g = TAU * i / n + seed
            a, b = r * k ** .6, r * k ** .6 - 70 * (1 - k)
            tube(ctx, [(x + b * math.cos(g), y + b * math.sin(g)), (x + a * math.cos(g), y + a * math.sin(g))], (col, AMB, WHT)[i % 3], 7, 1 - k, None)


# ------------------------------------------------------------------------------------------------ signs
def sign(ctx, s, x, y, size, k=1.0, col=PINK, frame=None, max_w=960, rot=0.0):
    """Neon lettering: bright tube letters with a coloured halo on a dark plate."""
    if k <= .02:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.select_font_face("Archivo Black", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    tw = ctx.text_extents(s)[4]
    pad = size * .62 if frame else 0
    if tw + pad > max_w:
        size *= max_w / (tw + pad)
        ctx.set_font_size(size)
        tw = ctx.text_extents(s)[4]
    halo(ctx, 0, 0, tw * .62 + 60, col, .22 * k)
    if frame:
        w, h = tw + size * .62, size * 1.34
        tube(ctx, box(-w / 2, -h / 2, w, h, size * .3), frame, 7, k, NIGHT, .82)
    ctx.select_font_face("Archivo Black", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    ctx.new_path()
    ctx.move_to(-tw / 2, size * .35)
    ctx.text_path(s)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgba(*NIGHT, .9 * min(1, k * 1.5))
    ctx.set_line_width(size * .20)
    ctx.stroke_preserve()
    ctx.set_operator(cairo.OPERATOR_ADD)
    for m, al in ((.42, .08), (.26, .14)):
        ctx.set_source_rgba(*col, al * k)
        ctx.set_line_width(size * m)
        ctx.stroke_preserve()
    ctx.set_operator(cairo.OPERATOR_OVER)
    ctx.set_source_rgba(*col, .25 + .75 * k)
    ctx.set_line_width(size * .085)
    ctx.stroke_preserve()
    ctx.set_source_rgba(*mix(col, WHT, .12 + .76 * k), 1)
    ctx.fill()
    note_text(ctx, s, -tw / 2, -size * .37, tw / 2, size * .37, k)
    ctx.restore()
    ctx.new_path()


def meter(ctx, x, y, r, g, t, a=1.0, top=5, label=True, col=PINK):
    """Round G-meter."""
    tube(ctx, ell(x, y, r), VIO, 11, a)
    for i in range(21):
        q = i / 20
        an = PI * .8 + q * PI * 1.4
        r0 = r * (.74 if i % 4 == 0 else .81)
        c = mix(mix(LIME, AMB, min(1, q * 2)), RED, max(0, q * 2 - 1))
        lit = q <= g / top + .01
        tube(ctx, [(x + r0 * math.cos(an), y + r0 * math.sin(an)), (x + r * .89 * math.cos(an), y + r * .89 * math.sin(an))], c, r * .035, a * (1 if lit else .30), None, glow=1 if lit else .2)
    an = PI * .8 + min(1.03, g / top) * PI * 1.4 + .012 * math.sin(t * 31)
    tube(ctx, [(x, y), (x + r * .66 * math.cos(an), y + r * .66 * math.sin(an))], col, r * .05, a, None)
    tube(ctx, ell(x, y, r * .09), WHT, r * .03, a, BODY)
    if label:
        sign(ctx, "G", x, y + r * .56, r * .46, a, col)


# ------------------------------------------------------------------------------------------------ people
def ik(x0, y0, x1, y1, a, bend):
    d = max(1.0, math.hypot(x1 - x0, y1 - y0))
    if d > 2 * a:
        x1, y1, d = x0 + (x1 - x0) * 2 * a / d, y0 + (y1 - y0) * 2 * a / d, 2 * a
    m = math.sqrt(max(0.0, a * a - d * d / 4))
    return (x0 + x1) / 2 - bend * m * (y1 - y0) / d, (y0 + y1) / 2 + bend * m * (x1 - x0) / d, x1, y1


def limb(ctx, pts, w, col, a=1.0, inner=BODY):
    """Arm or leg: a neon outline, skin filled with a warm glow."""
    if col is SKIN:
        inner = FLESH
    def p():
        ctx.new_path()
        (x0, y0), (x1, y1), (x2, y2) = pts
        ctx.move_to(x0, y0)
        ctx.curve_to(lerp(x0, x1, .88), lerp(y0, y1, .88), lerp(x2, x1, .88), lerp(y2, y1, .88), x2, y2)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for ww, c, al, op in ((w + 34, col, .07, 1), (w + 20, col, .13, 1), (w + 7, col, 1, 0), (w + 1, mix(col, WHT, .75), .8, 0), (w - 3, col, 1, 0), (w - 7, inner, 1, 0)):
        p()
        ctx.set_operator(cairo.OPERATOR_ADD if op else cairo.OPERATOR_OVER)
        ctx.set_source_rgba(*c, al * a)
        ctx.set_line_width(max(1, ww))
        ctx.stroke()
    ctx.set_operator(cairo.OPERATOR_OVER)


def face(ctx, t, kind="smile", look=(0, 0), droop=0.0, col=SKIN):
    """Head radius 50 at (0, 0). droop = cheeks pulled down by gravity."""
    blink = (t * .8 + .3) % 2.7 < .1 or kind == "out"
    lx, ly = look[0] * 8, look[1] * 7
    for s in (-1, 1):
        x, y = s * 18 + lx, -3 + ly + 5 * droop
        if kind == "out":
            for d in (-1, 1):
                tube(ctx, [(x - 9, y - 9 * d), (x + 9, y + 9 * d)], WHT, 4.5, 1, None, glow=.4)
        elif blink:
            tube(ctx, [(x - 9, y + 2), (x + 9, y + 2)], WHT, 4.5, 1, None, glow=.4)
        else:
            big = 1.3 if kind in ("wow", "scared") else 1
            dot(ctx, x, y, 11 * big, WHT)
            dot(ctx, x + lx * .4, y + ly * .4, 5.5, NIGHT)
        bd = {"grit": 7, "scared": -6, "wow": 0}.get(kind, 0)
        if kind != "out":
            tube(ctx, [(s * 8 + lx, -22 + bd + 3 * droop + (-5 if kind == "wow" else 0)), (s * 29 + lx, -22 - bd * .6 + 3 * droop + (-5 if kind == "wow" else 0))], AMB, 5, 1, None, glow=.5)
    my = 23 + 7 * droop
    if kind in ("wow", "scared"):
        tube(ctx, ell(lx * .6, my + 1, 9, 11 + 2 * math.sin(t * 11)), PINK, 4.5, 1, NIGHT, glow=.5)
    elif kind == "grit":
        tube(ctx, box(-17 + lx * .6, my - 7, 34, 14, 5), WHT, 4, 1, NIGHT, glow=.4)
        for i in (-1, 0, 1):
            tube(ctx, [(i * 9 + lx * .6, my - 6), (i * 9 + lx * .6, my + 6)], WHT, 2.5, 1, None, glow=.2)
    elif kind == "out":
        tube(ctx, smooth([(-14, my + 4), (-5, my - 2), (5, my + 5), (14, my)], False), PINK, 4.5, 1, None, glow=.5)
    else:
        tube(ctx, lambda c: c.arc(lx * .6, my - 11, 17, .3, PI - .3), (.70, .05, .25), 6.5, 1, None, glow=.5)
    if droop > .15:
        for s in (-1, 1):
            tube(ctx, lambda c, s=s: c.arc(s * 36, 16 + 9 * droop, 10, .1, PI - .1), col, 3.5, min(1, droop * 1.5), None, glow=.3)


def you(ctx, x, y, s, t, hands=None, feet=None, kind="smile", look=(0, 0), crouch=0.0, droop=0.0, lean=0.0, rot=0.0, twin=False, a=1.0,
        headrot=0.0, sweat=0.0):
    """(x, y) = ground between the feet; about 4.1 * s tall; units 100 = s. hands relative to the shoulders, feet to (x, y)."""
    top, pants, shoe, band, hair = (CYAN, VIO, PINK, PINK, AMB) if twin else (PINK, AMB, LIME, CYAN, VIO)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s / 100, s / 100)
    br = 3 * math.sin(t * 4) * (1 - droop * .5)
    hipy = -158 + 74 * crouch
    hx = -lean * 10
    shx, shy = hx + lean * 46, hipy - 112 + 14 * crouch + br
    feet = feet or [(-34, -12), (34, -12)]
    hands = hands or [(-62, 104 + br), (62, 104 - br)]
    for sd, (fx, fy) in zip((-1, 1), feet):
        kx, ky, fx, fy = ik(hx + sd * 19, hipy, fx, fy, 76, -1 if lean > .1 else -sd)
        limb(ctx, [(hx + sd * 19, hipy), (kx, ky), (fx, fy)], 30, SKIN, a)
        mx, my = lerp(hx + sd * 19, kx, .72), lerp(hipy, ky, .72)
        limb(ctx, [(hx + sd * 19, hipy), ((hx + sd * 19 + mx) / 2, (hipy + my) / 2), (mx, my)], 37, pants, a)
        tube(ctx, smooth([(fx - 21, fy - 12), (fx + 10, fy - 13), (fx + 40, fy + 2), (fx + 38, fy + 13), (fx - 21, fy + 13)]), shoe, 6.5, a)

    def arm(i):
        sd = -1 if i == 0 else 1
        ex, ey, ax, ay = max((ik(shx + sd * 38, shy + 16, shx + hands[i][0], shy + hands[i][1], 60, b) for b in (-1, 1)), key=lambda p: sd * p[0])   # elbow outside
        limb(ctx, [(shx + sd * 38, shy + 16), (ex, ey), (ax, ay)], 24, SKIN, a)
        tube(ctx, ell(ax, ay, 15), SKIN, 5.5, a, FLESH)
    arm(0)
    tube(ctx, smooth([(shx - 36, shy + 2), (shx - 17, shy + 9), (shx, shy + 17), (shx + 17, shy + 9), (shx + 36, shy + 2), (lerp(shx, hx, .5) + 37, (shy + hipy) / 2), (hx + 36, hipy + 8), (hx, hipy + 16), (hx - 36, hipy + 8), (lerp(shx, hx, .5) - 37, (shy + hipy) / 2)]), top, 7.5, a, mix(BODY, top, .16))
    bolt = [(6, 30), (-14, 62), (0, 62), (-7, 90), (15, 54), (2, 54)]
    tube(ctx, poly([(shx + p, shy + q) for p, q in bolt]), LIME if not twin else AMB, 4.5, a, None)
    arm(1)
    ctx.save()
    ctx.translate(shx + lean * 12, shy - 50 + 12 * droop)
    ctx.rotate(headrot + .03 * math.sin(t * 2.3))
    sp = [(-52, 2), (-66, -26), (-47, -32), (-58, -62), (-30, -56), (-26, -88), (-4, -62), (16, -90), (24, -58), (54, -66), (46, -34), (66, -24), (52, 2)]
    sp = [(p, q + (18 * droop if q < -50 else 6 * droop) + 2 * math.sin(t * 6 + i)) for i, (p, q) in enumerate(sp)]
    tube(ctx, poly(sp), hair, 6.5, a, mix(BODY, hair, .22))
    tube(ctx, smooth([(-49, -12), (-30, -42), (0, -50), (30, -42), (49, -12), (46 + 7 * droop, 24 + 9 * droop), (22, 49 + 5 * droop), (0, 53 + 5 * droop), (-22, 49 + 5 * droop), (-46 - 7 * droop, 24 + 9 * droop)]), SKIN, 6.5, a, FLESH)
    tube(ctx, smooth([(-47, -24), (-20, -36), (20, -36), (47, -24)], False), band, 11, a, None)
    face(ctx, t, kind, look, droop)
    if sweat > 0:
        for i in range(4):
            q = (t * 1.5 + i / 4) % 1
            sd = -1 if i % 2 else 1
            px, py = sd * (58 + 46 * q), -40 + 10 * i * q + 130 * q * q * (1 + sweat)
            tube(ctx, poly([(px, py - 13), (px + 7, py + 3), (px, py + 9), (px - 7, py + 3)]), CYAN, 4, (1 - q) * sweat, None)
    ctx.restore()
    ctx.restore()


def hit(ctx, k, amp=16):
    """Camera shake, k = 0..1 after the impact."""
    if 0 < k < 1:
        ctx.translate(amp * (1 - k) ** 2 * math.sin(k * 55), amp * (1 - k) ** 2 * math.cos(k * 47))


# ------------------------------------------------------------------------------------------------ scenes
@scene
def sh8_hook(ctx, u, t, line):
    """You jump to your feet in front of a huge G-meter. The needle climbs, the floor sags, you start to buckle."""
    k1, kt, ku, kw = cue(line, "one", .3), cue(line, "turning", .5), cue(line, "up", .62), cue(line, "break", .92)
    kq = cue(line, "when", .75)
    g = 1 + 1.0 * seg(u, kt - .02, kt + .05) + 1.0 * seg(u, kt + .07, ku) + 1.7 * seg(u, kq, kw + .02)
    c = seg(u, kt, kw + .03)
    hk = (u - kw) / .07
    ctx.save()
    hit(ctx, hk, 24)
    night(ctx, t, mix((.30, .07, .38), (.48, .05, .16), c))
    for i in range(7):                                                               # light beams pressing down
        x = 60 + i * 160
        q = (t * (1.1 + g * .5) + i * .37) % 1
        tube(ctx, [(x, 480 + 900 * q), (x, 480 + 900 * q + 90 + 40 * g)], mix(VIO, RED, c), 8, .25 + .5 * c, None)
    meter(ctx, 540, 790, 318, g if u > .03 else t * 4, t, 1.0, 5, False, mix(PINK, RED, c))
    dp = grid(ctx, t, 1 + (g - 1) * 2.4, hitk=max(0, min(1, hk * .9)))
    up = pop(u, .0, .12) if u < .3 else 1
    sq = lerp(.95, 0, up)
    wob = .05 * math.sin(t * 22) * c
    you(ctx, 540, GROUND + 40 + dp * .9, 176, t, kind="smile" if u < kt else ("wow" if u < kq else "scared"), look=(0, -.9) if kt - .05 < u < kq else (0, 0), crouch=max(sq, .62 * c), droop=.9 * c, rot=wob,
        hands=[(-98, -46 + 8 * math.sin(t * 7)), (98, -46 - 8 * math.sin(t * 7))] if u < k1 else ([(-66, 92), (66, 92)] if u < kt else [(-92 - 8 * math.sin(t * 20), 30 + 40 * c), (92 + 8 * math.sin(t * 20), 30 + 40 * c)]), sweat=c)
    rings(ctx, 540, GROUND + 60 + dp, hk * .8, RED)
    sparks(ctx, 540, 1100, hk * .7, RED, 18, 560)
    ctx.restore()
    if u < k1 - .03:
        sign(ctx, "STAND UP!", W / 2, 250, 148, on(u + .05, 0, .06), LIME, CYAN)
    elif u < kt - .03:
        sign(ctx, "YOU'RE AT 1 G", W / 2, 250, 120, on(u, k1 - .02), CYAN, PINK)
    elif u < kq - .02:
        sign(ctx, "GRAVITY UP!", W / 2, 250, 138, on(u, kt - .02), AMB, PINK)
    else:
        sign(ctx, "WHEN WOULD", W / 2, 205, 108, on(u, kq), PINK)
        sign(ctx, "YOU BREAK?", W / 2, 345, 138, on(u, kw - .03), RED, AMB)


def bigG(ctx, s, k, col, y=300, size=270):
    sign(ctx, s, W / 2, y, size, k, col, None, 900)


@scene
def sh8_two(ctx, u, t, line):
    """2 G: the scale jumps from 150 to 300 pounds and your own neon twin lands on your back."""
    kg, kd, kc, kt = cue(line, "two", .02), cue(line, "double", .4), cue(line, "carrying", .6), cue(line, "twin", .9)
    hk = (u - kt + .02) / .12
    ctx.save()
    hit(ctx, hk, 18)
    night(ctx, t, sunc=PINK, hz=GROUND)
    dp = grid(ctx, t, 2 + 1.2 * seg(u, kt - .04, kt), hitk=max(0, min(1, hk * .9)))
    gy = min(1500, GROUND + 40 + dp * .9)
    tube(ctx, box(300, gy - 6, 480, 62, 22), CYAN, 9)                                 # scale
    lb = int(round(lerp(150, 300, seg(u, kd - .05, kd + .05))))
    c = .22 + .30 * seg(u, kd - .03, kd + .05) + .16 * seg(u, kt - .03, kt + .02)
    j = seg(u, kc - .03, kt)
    fly = 0 if u < kc - .03 else 1
    hx, hy = 540, gy - 8
    if fly:                                                                          # the twin flips over and lands standing on your shoulders
        q = j
        tx, ty = lerp(1230, hx + 10, q), lerp(gy, hy - 392, q) - 330 * math.sin(q * PI) * (1 - q * .4)
        on_ = q > .96
        you(ctx, tx, ty + (6 * math.sin(t * 9) if on_ else 0), 118, t + .7, kind="smile", twin=True, hands=[(-96, -50 + 14 * math.sin(t * 8)), (96, -50 - 14 * math.sin(t * 8))],
            feet=[(-52, -12), (52, -12)] if q > .8 else [(-62, -46), (52, -20)], rot=-.45 * (1 - q))
    you(ctx, hx, hy, 172, t, kind="grit" if u > kd - .03 else "smile", crouch=c, droop=.5 * seg(u, kd - .03, kd + .05), lean=.30 * j, sweat=seg(u, kd, kd + .1),
        hands=[(-70, 74), (70, 74)], rot=.02 * math.sin(t * 15) * seg(u, kd, kt))
    sparks(ctx, hx, hy - 420, hk, CYAN, 14, 420)
    rings(ctx, hx, gy + 50, hk, CYAN)
    sign(ctx, f"{lb} LB", 540, gy + 26, 48, 1, LIME if lb < 200 else RED)
    ctx.restore()
    bigG(ctx, "2 G", on(u + .03, kg, .06), PINK)
    if u > kd - .04:
        sign(ctx, "DOUBLE YOU!" if u > kt - .03 else "YOU WEIGH DOUBLE", W / 2, 505, 84, on(u, kt - .03 if u > kt - .03 else kd - .04), CYAN)


@scene
def sh8_four(ctx, u, t, line):
    """3, 4 G: you trudge through a night gym; every step booms, barbells on the racks bend."""
    k3, k4, ks, kw = cue(line, "three", .02), cue(line, "four", .2), cue(line, "serious", .4), cue(line, "walk", .9)
    g = 3 if u < k4 - .02 else 4
    ph = t * 4.3
    w = math.sin(ph)
    imp = (ph / PI + .5) % 1
    ctx.save()
    hit(ctx, imp * 1.5, 7)
    night(ctx, t, (.10, .12, .42))
    bricks(ctx, t, .16, CYAN)
    sc = t * 190
    for i in range(4):                                                               # racks pass by
        x = (i * 420 - sc) % 1680 - 300
        tube(ctx, [(x, 720), (x, GROUND - 20)], VIO, 9, 1, None)
        tube(ctx, [(x + 240, 720), (x + 240, GROUND - 20)], VIO, 9, 1, None)
        for j in range(3):
            y = 800 + j * 200
            b = 16 + 5 * math.sin(t * 8 + j)
            tube(ctx, smooth([(x - 60, y + b), (x + 20, y), (x + 220, y), (x + 300, y + b)], False), (PINK, AMB, LIME)[j], 8, .9, None)
            for sd in (-66, 306):
                tube(ctx, box(x + sd - 13, y - 44 + b, 26, 96, 10), (PINK, AMB, LIME)[j], 7, .9)
    dp = grid(ctx, t, 4 + g, speed=1.4, hitk=imp)
    gy = GROUND + 40 + dp * .9
    fl = [(-58 * w, -12 - 36 * max(0, math.cos(ph))), (58 * w, -12 - 36 * max(0, -math.cos(ph)))]
    you(ctx, 520, gy, 186, t, kind="grit", look=(.7, .1), crouch=.42 + .07 * abs(w), droop=.75, lean=.55, feet=fl, hands=[(60 * w, 88), (-60 * w + 20, 88)], sweat=1)
    rings(ctx, 520 + (70 if int(ph / PI + .5) % 2 else -70), gy + 10, imp * 1.1, AMB, 2, 330)
    for i in range(5):                                                               # heavy arrows from above
        q = (t * 1.5 + i * .21) % 1
        x, y = 130 + i * 205, 600 + 330 * q
        tube(ctx, lambda c, x=x, y=y: (c.move_to(x - 34, y), c.line_to(x, y + 36), c.line_to(x + 34, y)), RED, 9, math.sin(q * PI) * .8, None)
    ctx.restore()
    bigG(ctx, "3 G?" if g == 3 else "4 G?", on(u + .03, k3, .06) if g == 3 else on(u, k4 - .02), LIME if g == 3 else AMB)
    if u > ks - .03:
        sign(ctx, "STILL WALKING!" if u > kw - .05 else "SERIOUS TRAINING", W / 2, 505, 88, on(u, kw - .05 if u > kw - .05 else ks - .03), PINK if u < kw - .05 else LIME)


def strongman(ctx, x, y, s, t, ph, kind="grit"):
    """A giant with a braided beard and a huge log on his shoulders."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s / 100, s / 100)
    w = math.sin(ph)
    bob = 7 * abs(w)
    hipy, shy = -128 + bob, -262 + bob
    for sd in (-1, 1):
        f = (sd * 44 * w * 1.0 + sd * 26 * (1 - abs(w)), -14 - 32 * max(0, sd * math.cos(ph)))
        kx, ky, fx, fy = ik(sd * 30, hipy, *f, 66, -sd * .8)
        limb(ctx, [(sd * 30, hipy), (kx, ky), (fx, fy)], 50, CYAN)
        tube(ctx, smooth([(fx - 30, fy - 14), (fx + 14, fy - 16), (fx + 48, fy + 2), (fx + 46, fy + 15), (fx - 30, fy + 15)]), AMB, 7)
    tube(ctx, smooth([(-88, shy), (0, shy - 10), (88, shy), (82, shy + 66), (56, hipy + 10), (0, hipy + 20), (-56, hipy + 10), (-82, shy + 66)]), VIO, 9, 1, mix(BODY, VIO, .15))
    tube(ctx, [(-58, hipy - 12), (58, hipy - 12)], AMB, 15, 1, None)
    by = shy - 30 + 4 * math.sin(t * 9)                                               # log lies behind the neck
    bend = 15 + 5 * math.sin(t * 9)
    tube(ctx, smooth([(-345, by - 46 + bend), (-170, by - 48), (0, by - 50), (170, by - 48), (345, by - 46 + bend), (352, by + bend), (345, by + 46 + bend), (170, by + 46), (0, by + 46), (-170, by + 46), (-345, by + 46 + bend), (-352, by + bend)]), AMB, 10, 1, (.24, .10, .10))
    for sd in (-1, 1):
        for r in (1, .62, .28):
            tube(ctx, ell(sd * 345, by + bend, 15 * r + 3, 44 * r), AMB, 6, 1, (.28, .13, .10))
    for i in range(6):
        xx = -270 + i * 100 + 20 * (i % 2)
        tube(ctx, [(xx, by - 22 + 22 * (i % 3)), (xx + 62, by - 22 + 22 * (i % 3))], mix(AMB, RED, .4), 5, .8, None, glow=.5)
    for sd in (-1, 1):
        ex, ey, ax, ay = ik(sd * 82, shy + 22, sd * 150, by + 22, 62, -sd)
        limb(ctx, [(sd * 82, shy + 22), (ex, ey), (ax, ay)], 42, SKIN)
        tube(ctx, ell(ax, ay, 22), SKIN, 7, 1, FLESH)
    ctx.translate(0, shy - 62)
    tube(ctx, ell(0, -4, 48, 50), SKIN, 7, 1, FLESH)
    face(ctx, t, kind, (.3, .1), .4)
    tube(ctx, smooth([(-46, 8), (-30, 22), (0, 15), (30, 22), (46, 8), (42, 54), (18, 78), (8, 112 + 6 * math.sin(t * 6)), (-8, 112 + 6 * math.sin(t * 6)), (-18, 78), (-42, 54)]), PINK, 7, 1, mix(BODY, PINK, .22))
    tube(ctx, [(-15, 42), (15, 42)], WHT, 6, 1, None)
    tube(ctx, smooth([(-50, -18), (-40, -52), (0, -66), (40, -52), (50, -18)], False), PINK, 9, 1, None)
    ctx.restore()


@scene
def sh8_log(ctx, u, t, line):
    """The strongman walks five steps, footprints light up one by one, then the verdict: like 4.6 G."""
    ks, k5, kst, kf, kl = cue(line, "strongest", .15), cue(line, "five", .35), cue(line, "steps", .4), cue(line, "fourteen", .5), cue(line, "log", .7)
    kg = cue(line, "that's", .78)
    D = line["_d"]
    q = min(1.0, max(0.0, (u - k5 + .03) / max(.05, kl - k5 + .03)))
    n = q * 5
    x = lerp(390, 690, q) if u > k5 - .03 else lerp(-160, 390, seg(u, 0, ks + .04))
    ph = n * PI if u > k5 - .03 else t * 5
    st = (n % 1) if 0 < q < 1 else 9
    hk = (u - kg) / .1
    ctx.save()
    hit(ctx, st * 2.2, 12)
    hit(ctx, hk, 18)
    night(ctx, t, sunc=AMB, hz=GROUND)
    for i in range(9):                                                               # crowd with glow sticks
        xx = i * 135 + 10
        yy = GROUND - 70 - 16 * abs(math.sin(t * 5 + i))
        tube(ctx, smooth([(xx - 52, GROUND), (xx - 40, yy + 30), (xx, yy + 14), (xx + 40, yy + 30), (xx + 52, GROUND)], False), VIO, 5, .7, BODY)
        tube(ctx, ell(xx, yy - 14, 27), VIO, 5, .7, BODY)
        g = .5 * math.sin(t * 6 + i)
        tube(ctx, [(xx + 42, yy + 20), (xx + 42 + 70 * math.sin(g), yy - 74 * math.cos(g))], (LIME, CYAN, PINK)[i % 3], 7, .9, None)
    dp = grid(ctx, t, 9, cx=x, hitk=st if st < 1 else 0)
    gy = GROUND + 60 + dp * .8
    for i in range(5):                                                               # five glowing steps
        xx = 130 + i * 205
        lit = n >= i + .55 and u > k5 - .03
        tube(ctx, ell(xx, 1516, 54, 30), LIME if lit else VIO, 8 if lit else 5, 1 if lit else .5, mix(BODY, LIME, .3) if lit else BODY)
        sign(ctx, str(i + 1), xx, 1516, 48, 1, LIME if lit else VIO)
    strongman(ctx, x, gy, 163, t, ph)
    rings(ctx, x, gy, st, AMB, 2, 360)
    ctx.restore()
    if u < kf - .03:
        sign(ctx, "STRONGEST MEN" if u < k5 - .03 else "5 STEPS", W / 2, 260, 130, on(u + .02, .02) if u < k5 - .03 else on(u, k5 - .03), CYAN if u < k5 - .03 else LIME, PINK)
    elif u < kg - .02:
        sign(ctx, "1,430 LB LOG", W / 2, 260, 130, on(u, kf - .03), AMB, PINK)
    else:
        sign(ctx, "LIKE 4.6 G!", W / 2, 275, 170, on(u, kg - .02), RED)


@scene
def sh8_blood(ctx, u, t, line):
    """X-ray you: the heart hammers, the red column that should reach the brain sinks, then the lights go out."""
    k5, kh, kp, kb, ks, ko = cue(line, "five", .02), cue(line, "heart", .2), cue(line, "push", .35), cue(line, "brain", .55), cue(line, "start", .78), cue(line, "black", .88)
    dark = seg(u, ks - .03, ko + .08)
    night(ctx, t, (.36, .04, .20))
    dp = grid(ctx, t, 12, col=mix(CYAN, RED, .5), y=1530)
    beat = math.exp(-((t * 2.1) % 1) * 5)
    ctx.save()
    sway = .045 * math.sin(t * 3) * (1 + dark)
    ctx.translate(540, 1700)
    ctx.rotate(sway + .10 * dark)
    ctx.translate(-540, -1700)
    tube(ctx, smooth([(300, 1900), (262, 1400), (210, 1240), (300, 1110), (470, 1070), (470, 1000), (610, 1000), (610, 1070), (780, 1110), (870, 1240), (818, 1400), (780, 1900)]), PINK, 12, 1, mix(BODY, PINK, .10))
    # hair, head
    tube(ctx, poly([(330, 780), (296, 690), (356, 670), (326, 570), (424, 590), (440, 478), (522, 566), (600, 470), (632, 580), (746, 556), (722, 664), (786, 690), (750, 780)]), VIO, 10, 1, mix(BODY, VIO, .2))
    tube(ctx, smooth([(352, 800), (386, 660), (540, 604), (694, 660), (728, 800), (716, 930), (620, 1030), (540, 1046), (460, 1030), (364, 930)]), SKIN, 11, 1, mix(BODY, FLESH, .62))
    bl = lerp(1.0, .18, seg(u, kp - .02, ks))                                         # blood supply of the brain
    br = mix((.35, .25, .5), PINK, bl)
    tube(ctx, smooth([(404, 760), (420, 690), (480, 672), (540, 650), (604, 672), (664, 692), (678, 760), (620, 792), (540, 780), (462, 792)]), br, 9, .35 + .65 * bl, mix(BODY, br, .35))
    for p in ([(450, 690), (474, 728), (448, 764)], [(540, 654), (526, 700), (548, 738), (540, 778)], [(630, 690), (608, 728), (634, 764)], [(482, 700), (502, 730), (486, 770)], [(596, 700), (578, 734), (594, 770)]):
        tube(ctx, smooth(p, False), br, 6, .35 + .65 * bl, None)
    lid = seg(u, ks - .08, ko + .02)
    for sd in (-1, 1):                                                               # sleepy eyes
        ex = 540 + sd * 82
        dot(ctx, ex, 850, 34, WHT)
        dot(ctx, ex, 852 - 14 * lid, 16, NIGHT)
        ctx.save()
        ctx.rectangle(ex - 44, 806, 88, 12 + 80 * lid)
        ctx.clip()
        dot(ctx, ex, 850, 37, mix(BODY, SKIN, .25))
        ctx.restore()
        tube(ctx, [(ex - 36, 818 + 78 * lid - 20 * lid), (ex + 36, 818 + 78 * lid - 20 * lid)], SKIN, 7, 1, None)
    tube(ctx, ell(540, 950, 22 + 8 * math.sin(t * 5), 20), PINK, 8, 1, NIGHT)
    top = lerp(800, 1130, 1 - bl)                                                     # artery
    for sd in (-1, 1):
        x = 540 + sd * 46
        tube(ctx, [(x, 1290), (x, 800)], mix(VIO, NIGHT, .3), 22, .8, None, glow=.3)
        tube(ctx, [(x, 1290), (x, top)], RED, 17, 1, None)
        for i in range(6):
            q = (t * 1.3 * (.4 + .6 * bl) + i / 6) % 1
            y = lerp(1280, 800, q)
            if y > top:
                dot(ctx, x, y, 9, WHT, .9)
            else:                                                                    # drops fall back down
                pass
        for i in range(3):
            q = (t * 1.1 + i / 3) % 1
            if bl < .8:
                tube(ctx, lambda c, x=x, y=top - 130 * (1 - q): (c.move_to(x - 13, y), c.line_to(x, y + 14), c.line_to(x + 13, y)), CYAN, 6, math.sin(q * PI), None)
    hs = 1.12 + .24 * beat * (1 - .5 * dark)
    ctx.save()
    ctx.translate(540, 1330)
    ctx.scale(hs, hs)
    halo(ctx, 0, 0, 240, RED, .45 * (1 - .6 * dark))
    tube(ctx, lambda c: (c.move_to(0, 92), c.curve_to(-150, -10, -92, -116, 0, -48), c.curve_to(92, -116, 150, -10, 0, 92), c.close_path()), RED, 12, 1, mix(BODY, RED, .45))
    ctx.restore()
    for i in range(3):
        q = ((t * 2.1) % 1) * .9 - i * .14
        if 0 < q < 1:
            tube(ctx, ell(540, 1330, 130 + 190 * q), RED, 6, (1 - q) * .7, None)
    ctx.restore()
    if dark > .01:                                                                   # tunnel vision closes
        r = lerp(1250, 480, dark)
        rg = cairo.RadialGradient(540, 860, r * .55, 540, 860, r)
        rg.add_color_stop_rgba(0, .05, .02, .12, 0)
        rg.add_color_stop_rgba(1, .09, .04, .20, .88)
        ctx.set_source(rg)
        ctx.paint()
    if u < ks - .03:
        bigG(ctx, "5 G?", on(u + .03, k5, .06), RED, 290, 250)
    else:
        fl = on(u, ko - .05) * (1 if u < ko + .07 else (.35 + .65 * (math.sin(t * 37) > -.2)))
        sign(ctx, "BLACKOUT!", W / 2, 285, 158, fl, VIO, RED)


@scene
def sh8_crack(ctx, u, t, line):
    """10 G: one running step; the camera dives to the shin, the glowing bone cracks."""
    kt, k1, kr, ks, kb, kc = cue(line, "ten", .02), cue(line, "one", .2), cue(line, "running", .28), cue(line, "step", .42), cue(line, "bones", .58), cue(line, "crack", .92)
    if u < kb - .05:
        hk = (u - ks) / .1
        ctx.save()
        hit(ctx, hk, 30)
        night(ctx, t, (.44, .05, .16))
        for i in range(9):
            yy = 640 + i * 86
            x = (i * 260 - t * 900) % 1700 - 300
            tube(ctx, [(x, yy), (x + 220, yy)], (PINK, VIO, AMB)[i % 3], 6, .55, None)
        q = seg(u, kr - .04, ks)
        dp = grid(ctx, t, 24, cx=620, col=mix(CYAN, RED, .4), speed=1.2 if u < ks else 0, hitk=max(0, min(1, hk)))
        gy = GROUND + 30 + dp * .85
        up = 90 * math.sin(q * PI)
        x = lerp(430, 540, q)
        ph = t * 9
        if u < kr - .04:
            ft, hd = [(-40, -12), (40, -12 - 20 * abs(math.sin(ph)))], [(-70, 60), (70, 60)]
        else:
            ft, hd = [(-100 + 30 * (1 - q), -70 * q - 12), (lerp(30, 92, q), -12 - 60 * math.sin(q * PI))], [(84, 30), (-76, 40)]
        you(ctx, x, gy - up, 190, t, kind="grit" if u < ks else "scared", look=(.6, .3), crouch=.5 + .2 * seg(u, ks, ks + .05), droop=1, lean=.6, feet=ft, hands=hd, sweat=1)
        rings(ctx, x + 150, gy, hk, RED, 3, 520)
        sparks(ctx, x + 165, gy - 20, hk, RED, 16, 380)
        ctx.restore()
        bigG(ctx, "10 G?", on(u + .03, kt, .06), RED)
        if u > k1 - .03:
            sign(ctx, "ONE RUNNING STEP", W / 2, 505, 88, on(u, k1 - .03), AMB)
        return
    k = seg(u, kc - .05, kc + .03)
    hk = (u - kc + .01) / .09
    ctx.save()
    hit(ctx, hk, 34)
    z = lerp(1.0, 1.14, seg(u, kb - .05, kc))
    ctx.translate(540, 980)
    ctx.scale(z, z)
    ctx.translate(-540, -980)
    night(ctx, t, (.40, .05, .22))
    bricks(ctx, t, .12, RED)
    press = seg(u, kb - .05, kc)
    for i in range(6):                                                               # load from above and below
        q = (t * 1.9 + i * .17) % 1
        for sd in (-1, 1):
            x = 540 + sd * (330 + 60 * (i % 2))
            y = 560 + 420 * q if i % 2 else 1480 - 420 * q
            d = 1 if i % 2 else -1
            tube(ctx, lambda c, x=x, y=y, d=d: (c.move_to(x - 40, y), c.line_to(x, y + d * 42), c.line_to(x + 40, y)), AMB, 10, math.sin(q * PI), None)
    tube(ctx, smooth([(330, 380), (316, 760), (240, 1000), (330, 1300), (380, 1600), (400, 1960), (690, 1960), (700, 1600), (760, 1300), (770, 1000), (740, 760), (752, 380)]), SKIN, 11, .9, mix(BODY, SKIN, .09))
    sh = 46 * k
    wob = 5 * math.sin(t * 44) * press
    c = mix(CYAN, RED, press * .75)
    bow = 30 * press * (1 - k)
    up = [(440, 430), (540, 470), (640, 430), (672, 520), (610, 640), (592 + bow, 800), (598 + bow, 960), (560 + bow, 930), (530 + bow, 985), (494 + bow, 945), (488 + bow, 800), (470, 640), (408, 520)]
    lo = [(494 + bow, 975), (530 + bow, 1015), (560 + bow, 960), (598 + bow, 990), (594 + bow, 1150), (600, 1330), (652, 1450), (610, 1540), (540, 1510), (470, 1540), (428, 1450), (480, 1330), (488 + bow, 1150)]
    if k <= 0:                                                                       # still one whole bone
        ctx.save()
        ctx.translate(wob, 0)
        tube(ctx, poly(up[:7] + lo[4:] + up[10:]), c, 12, 1, mix(BODY, c, .28))
        ctx.restore()
    else:
        ctx.save()
        ctx.translate(wob - sh * .5, -sh * .35)
        ctx.rotate(0)
        tube(ctx, poly(up), c, 12, 1, mix(BODY, c, .28))
        ctx.restore()
        ctx.save()
        ctx.translate(540, 1000)
        ctx.rotate(.09 * k)
        ctx.translate(-540 + wob + sh * .9, -1000 + sh * .5)
        tube(ctx, poly(lo), c, 12, 1, mix(BODY, c, .28))
        ctx.restore()
    if k < .5:                                                                       # hairline cracks grow first
        q = seg(u, kb + .03, kc)
        cr = [(490 + bow, 960), (526 + bow, 1000), (560 + bow, 945), (600 + bow, 975)]
        m = max(2, int(1 + q * 4))
        if q > .05:
            tube(ctx, cr[:m], WHT, 8, 1, None)
    halo(ctx, 548, 980, 420, RED, .55 * press)
    sparks(ctx, 545, 980, hk * .8, RED, 20, 520)
    ctx.restore()
    if u > kc - .04:
        sign(ctx, "CRACK!", W / 2, 285, 220, on(u, kc - .03), RED, None, rot=-.05 + .02 * math.sin(t * 24))
    else:
        sign(ctx, "YOUR SHIN BONE", W / 2, 270, 112, on(u, kb - .04), CYAN, AMB)


@scene
def sh8_sled(ctx, u, t, line):
    """1954: a man strapped to a rocket sled races through the neon desert, hits the brakes, 46 G - and thumbs up."""
    ksp, ky, kj, kr, kst, kf, ka = cue(line, "split", .08), cue(line, "nineteen", .2), cue(line, "john", .35), cue(line, "rocket", .42), cue(line, "stopped", .55), cue(line, "forty", .75), cue(line, "lived", .95)
    if u < ky - .035:                                                                # a stopwatch: blink and it is over
        night(ctx, t, (.10, .12, .42))
        bricks(ctx, t, .15, CYAN)
        grid(ctx, t, 1.5)
        s = 1 + .05 * math.sin(t * 18)
        ctx.save()
        ctx.translate(540, 930)
        ctx.scale(s, s)
        tube(ctx, box(-46, -395, 92, 80, 18), AMB, 11)
        tube(ctx, ell(0, 0, 310), CYAN, 15)
        for i in range(12):
            g = i * TAU / 12
            tube(ctx, [(250 * math.cos(g), 250 * math.sin(g)), (280 * math.cos(g), 280 * math.sin(g))], WHT, 8, 1, None)
        q = seg(u, ksp, ksp + .05)
        ctx.new_path()
        ctx.move_to(0, 0)
        ctx.arc(0, 0, 236, -PI / 2, -PI / 2 + .55 * q + .001)
        ctx.close_path()
        ctx.set_source_rgba(*PINK, .6)
        ctx.fill()
        g = -PI / 2 + .55 * q + .02 * math.sin(t * 40)
        tube(ctx, [(0, 0), (236 * math.cos(g), 236 * math.sin(g))], PINK, 12, 1, None)
        tube(ctx, ell(0, 0, 20), WHT, 8)
        ctx.restore()
        sign(ctx, "A SPLIT SECOND?", W / 2, 260, 112, on(u + .03, .02), PINK, CYAN)
        return
    D = line["_d"]
    v = seg(u, ky, kr + .03) * (1 - seg(u, kst - .01, kst + .04))
    st = seg(u, kst - .01, kst + .04)
    hk = (u - kst) / .12
    roll = D * (max(0, min(u, kst) - ky)) ** 1.6 * 9000
    ctx.save()
    hit(ctx, hk, 40)
    ctx.translate(5 * math.sin(t * 50) * v, 4 * math.cos(t * 43) * v)
    night(ctx, t, (.42, .12, .22), sunc=AMB, hz=1380, suny=900)
    rnd = random.Random(4)
    for i in range(5):                                                               # mesas and cacti fly by
        x = (i * 460 - roll * .10) % 2100 - 420
        h = 120 + 60 * (i % 3)
        tube(ctx, [(x, 1350), (x + 50, 1350 - h), (x + 260, 1350 - h), (x + 320, 1350)], VIO, 7, .9, mix(BODY, VIO, .12))
    for i in range(4):
        x = (i * 520 - roll * .35) % 2000 - 300
        tube(ctx, [(x, 1400), (x, 1210)], LIME, 15, .95, None)
        tube(ctx, [(x, 1330), (x - 46, 1330), (x - 46, 1260)], LIME, 12, .95, None)
        tube(ctx, [(x, 1300), (x + 44, 1300), (x + 44, 1230)], LIME, 12, .95, None)
    grid(ctx, t, 1.0, y=1420, col=AMB)
    for y in (1490, 1540):                                                           # rails
        tube(ctx, [(-50, y), (W + 50, y)], CYAN, 9, 1, None)
    for i in range(9):
        x = (i * 150 - roll) % 1350 - 120
        tube(ctx, [(x, 1476), (x - 26, 1560)], CYAN, 7, .7, None)
    for i in range(10):                                                              # speed lines
        x = (i * 330 - t * 2900) % 1900 - 400
        tube(ctx, [(x, 620 + i * 84), (x + 330, 620 + i * 84)], (WHT, PINK, AMB)[i % 3], 6, .7 * v, None)
    sx = lerp(-300, 520, seg(u, ky - .09, ky + .06)) + 50 * st
    sy = 1440
    ctx.save()
    ctx.translate(sx, sy)
    ctx.rotate(.05 * math.exp(-max(0, hk) * 3) * (hk > 0))
    if v > .02:                                                                      # rocket flames
        for i, yy in enumerate((-96, -40)):
            L = (240 + 70 * math.sin(t * 50 + i * 2)) * v
            for c, m in ((RED, 1), (AMB, .66), (WHT, .34)):
                tube(ctx, poly([(-290, yy - 24 * m), (-290 - L * m, yy), (-290, yy + 24 * m)]), c, 8, v, mix(BODY, c, .4))
    for yy in (-96, -40):
        tube(ctx, box(-290, yy - 25, 190, 50, 16), PINK, 9)
    tube(ctx, poly([(-130, -10), (330, -10), (372, 22), (330, 44), (-150, 44)]), CYAN, 11, 1, mix(BODY, CYAN, .14))
    tube(ctx, [(-70, -10), (-96, -250), (-50, -262), (-18, -10)], CYAN, 10, 1, BODY)  # seat
    fl = 1.0 if hk > 0 else 0
    fw = 54 * math.exp(-max(0, hk) * 1.1) * fl                                         # body thrown forward against the straps
    kd = "grit" if u < ka - .03 else "smile"
    limb(ctx, [(0, -40), (110, -62), (150, 0)], 44, LIME)
    limb(ctx, [(0, -40), (126, -50), (196, 0)], 44, LIME)
    tube(ctx, smooth([(-36, -30), (-44, -130), (-14 + fw * .5, -196), (44 + fw * .5, -180), (48 + fw * .3, -90), (40, -24)]), LIME, 9, 1, mix(BODY, LIME, .15))
    tube(ctx, [(-22 + fw * .4, -186), (36, -36)], RED, 11, 1, None)
    tube(ctx, [(40 + fw * .4, -172), (-26, -44)], RED, 11, 1, None)
    th = pop(u, ka - .02, .06) if u > ka - .03 else 0
    hx, hy = (126, -258) if th else (126 + fw * 1.6, -96 - fw * .5)
    limb(ctx, [(24 + fw * .5, -158), (96 + fw * .6, -130), (hx, hy)], 30, LIME)
    tube(ctx, ell(hx, hy, 24), SKIN, 7, 1, FLESH)
    if th:
        tube(ctx, [(hx - 2, hy - 20), (hx - 2, hy - 20 - 42 * th)], SKIN, 17, 1, None)
    ctx.translate(18 + fw * 1.25, -252 + fw * .35)
    ctx.rotate(.5 * fw / 54)
    ctx.scale(1.28, 1.28)
    tube(ctx, ell(0, 0, 47, 50), SKIN, 7, 1, FLESH)
    face(ctx, t, kd, (.9, 0), .95 * v + .8 * math.exp(-max(0, hk) * .8) * fl)
    tube(ctx, lambda c: (c.arc(0, -6, 57, PI * .98, TAU * 1.01), c.close_path()), WHT, 9, 1, mix(BODY, WHT, .2))
    tube(ctx, [(-50, -4), (-34, 44)], WHT, 6, 1, None)
    ctx.restore()
    if hk > 0:                                                                       # water brake
        for i in range(13):
            q = min(1, hk * .8)
            if q < 1:
                g = -PI * (.08 + .6 * i / 12)
                r = 560 * q ** .6
                px, py = sx + 330 + r * math.cos(g), 1450 + r * math.sin(g) + 420 * q * q
                tube(ctx, [(px, py), (px + 52 * math.cos(g), py + 52 * math.sin(g) + 20)], CYAN, 13 * (1 - q) + 3, 1 - q * .7, None)
        sparks(ctx, sx + 330, 1420, hk * .6, AMB, 16, 520)
    ctx.restore()
    if u < kr - .04:
        sign(ctx, "1954", W / 2, 285, 220, on(u, ky - .02), AMB)
    elif u < kst - .01:
        sign(ctx, f"{int(632 * seg(u, ky, kst - .03))} MPH", W / 2, 280, 170, on(u, kr - .04), LIME, PINK)
    elif u < kf - .03:
        sign(ctx, "STOP!", W / 2, 285, 220, on(u, kst - .01), RED)
    else:
        sign(ctx, "46 G", W / 2, 270, 230, on(u, kf - .03), RED)
        if u > ka - .04:
            sign(ctx, "HE LIVED!", W / 2, 485, 120, on(u, ka - .03), LIME)


@scene
def sh8_ninety(ctx, u, t, line):
    """Your neon skeleton stands like a statue while glowing slabs pile up on the plate above it: 30, 60, 90 G."""
    ks, k1, k2, k3, k9 = cue(line, "skeleton", .1), cue(line, "standing", .3), cue(line, "perfectly", .42), cue(line, "still", .55), cue(line, "ninety", .92)
    hk = (u - k9) / .09
    last = max([k for k in (k1, k2, k3, k9) if u > k] or [9])
    ctx.save()
    hit(ctx, (u - last) / .06, 15)
    night(ctx, t, (.08, .16, .40), sunc=VIO, hz=GROUND)
    n = [seg(u, k - .045, k) for k in (k1, k2, k3, k9)]
    load = sum(n) / 4
    dp = grid(ctx, t, 4 + 30 * load, hitk=max(0, min(1, (u - last) / .12)))
    gy = GROUND + 50 + dp * .8
    tr = 3 * math.sin(t * 55) * load
    ctx.save()
    ctx.translate(540 + tr, gy)
    bone = mix(CYAN, WHT, .25)
    fb = mix(BODY, CYAN, .16)
    hop = 26 * abs(math.sin(t * 7)) * (1 - seg(u, k1 - .06, k1 - .02))               # it dances until the load comes
    ctx.translate(0, -hop)
    arms = seg(u, k1 - .10, k1 - .03)
    for sd in (-1, 1):
        tube(ctx, smooth([(sd * 42 - 20, -4), (sd * 42 + 34, -2), (sd * 42 + 30, 12), (sd * 42 - 22, 12)]), bone, 7, 1, fb)
        for a, b in (((sd * 44, -20), (sd * 48, -176)), ((sd * 48, -200), (sd * 44, -352))):
            tube(ctx, [a, b], bone, 21, 1, None)
        tube(ctx, ell(sd * 48, -188, 19), bone, 7, 1, fb)
        s = math.sin(t * 7 + sd)
        ex, ey = lerp(sd * 168, sd * 150, arms), lerp(-500 + 30 * s, -640, arms)
        ax, ay = lerp(sd * 210, sd * 142, arms), lerp(-640 + 60 * s, -792, arms)
        tube(ctx, [(sd * 92, -606), (ex, ey)], bone, 16, 1, None)
        tube(ctx, [(ex, ey), (ax, ay)], bone, 15, 1, None)
        tube(ctx, ell(ax, ay, 17), bone, 7, 1, fb)
        for i in range(5):
            y = -588 + i * 36
            tube(ctx, smooth([(0, y), (sd * (86 - i * 5), y - 8), (sd * (94 - i * 8), y + 26), (sd * 42, y + 34)], False), bone, 8, 1, None)
    tube(ctx, [(-92, -610), (92, -610)], bone, 12, 1, None)
    for i in range(8):
        tube(ctx, box(-13, -618 + i * 31, 26, 20, 7), bone, 5, 1, fb)
    tube(ctx, smooth([(-78, -388), (-30, -372), (0, -384), (30, -372), (78, -388), (62, -340), (20, -326), (0, -346), (-20, -326), (-62, -340)]), bone, 8, 1, fb)
    tube(ctx, smooth([(-62, -720), (-40, -776), (0, -788), (40, -776), (62, -720), (48, -682), (34, -650), (-34, -650), (-48, -682)]), bone, 9, 1, fb)
    for sd in (-1, 1):
        tube(ctx, ell(sd * 25, -718, 16), PINK, 6, 1, NIGHT)
        dot(ctx, sd * 25 + 5 * math.sin(t * 3), -718, 6, WHT)
    for i in range(4):
        tube(ctx, [(-18 + i * 12, -672), (-18 + i * 12, -660)], bone, 4, 1, None)
    yy = -818
    if arms > .02:
        tube(ctx, box(-250, lerp(-1700, yy, arms), 500, 30, 12), WHT, 9, 1, fb)
    for i, q in enumerate(n):                                                        # slabs
        if q > 0:
            h = 62
            y = yy - (i + 1) * (h + 6)
            y = lerp(y - 1000, y, q * q)
            w = 440 - i * 36
            c = (LIME, AMB, PINK, RED)[i]
            tube(ctx, box(-w / 2, y, w, h, 14), c, 10, 1, mix(BODY, c, .25))
            for j in range(3):
                tube(ctx, lambda cc, x=(j - 1) * 90, y=y: (cc.move_to(x - 18, y + 20), cc.line_to(x, y + 42), cc.line_to(x + 18, y + 20)), c, 7, 1, None, glow=.5)
    ctx.restore()
    rings(ctx, 540, gy, (u - last) / .1, CYAN, 3, 480)
    if u > k9:
        sparks(ctx, 540, gy - 950, hk * .7, RED, 18, 560)
    ctx.restore()
    if u < k1 - .04:
        sign(ctx, "YOUR SKELETON?", W / 2, 250, 112, on(u + .03, 0), CYAN, PINK)
    elif u > k9 - .05:
        sign(ctx, "90 G!", W / 2, 262, 200, on(u, k9 - .03), RED)
    else:
        sign(ctx, "STANDING STILL", W / 2, 250, 112, on(u, k1 - .03), LIME, VIO)


@scene
def sh8_end(ctx, u, t, line):
    """Back at 1 G: an arcade high-score board with the rest of the video, your line still blank; you shrug, point and wave."""
    km, kh, kc, ks = cue(line, "many", .12), cue(line, "handle", .3), cue(line, "comment", .48), cue(line, "subscribe", .72)
    night(ctx, t, sunc=PINK, hz=1330, suny=1060)
    grid(ctx, t, 1.0, y=1330, speed=.8)
    tube(ctx, box(110, 560, 860, 470, 40), CYAN, 12, 1, NIGHT, .92)
    for i in range(28):                                                              # running lights round the board
        q = (i / 28 + t * .12) % 1 * 2660
        if q < 860:
            p = (110 + q, 560)
        elif q < 1330:
            p = (970, 560 + q - 860)
        elif q < 2190:
            p = (970 - (q - 1330), 1030)
        else:
            p = (110, 1030 - (q - 2190))
        dot(ctx, *p, 11, (AMB, PINK)[i % 2])
    for i, (nm, v, c, at) in enumerate((("WALKING", "4.6 G", LIME, .0), ("ROCKET SLED", "46 G", AMB, .07))):
        k = on(u, at + .01)
        y = 655 + i * 112
        label(ctx, nm, 165, y, 62, k, c)
        label(ctx, v, 915, y, 62, k, c, True)
    bl = 1 if (t * 2.6) % 1 < .62 else .25
    label(ctx, "YOU", 165, 905, 88, on(u, km), PINK)
    sign(ctx, "??? G", 765, 905, 100, on(u, km) * bl, RED)
    you(ctx, 540, 1478, 104, t, kind="smile" if u > kc else "wow", look=(0, -.9) if u < kc else (0, 0), hands=[(-96, -54 + 10 * math.sin(t * 6)), (96, -54 - 10 * math.sin(t * 6))] if u < kc else [(-60, 84), (88 + 16 * math.sin(t * 11), -104)], feet=[(-36, -12 - 20 * max(0, math.sin(t * 8))), (36, -12 - 20 * max(0, -math.sin(t * 8)))])
    sign(ctx, "HOW MANY Gs", W / 2, 215, 116, on(u + .03, .0), CYAN)
    sign(ctx, "CAN YOU TAKE?", W / 2, 365, 122, on(u, kh - .05), PINK)
    if u > kc - .02:
        sign(ctx, "COMMENT BELOW", W / 2, 480, 70, on(u, kc - .01), LIME)
    if u > ks - .04:
        ctx.save()
        ctx.translate(W / 2, 1500)
        ctx.scale(1.45, 1.45)
        subscribe_button(ctx, 0, 0, seg(u, ks - .04, 1.0))
        ctx.restore()


def label(ctx, s, x, y, size, k, col, right=False):
    ctx.select_font_face("Archivo Black", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    tw = ctx.text_extents(s)[4]
    sign(ctx, s, x - tw / 2 if right else x + tw / 2, y, size, k, col)


@scene
def thumb_sh8(ctx, th):
    """Cover: you crushed under the meter in the red."""
    t = 1.3
    night(ctx, t, (.48, .05, .16))
    meter(ctx, 540, 830, 330, 4.6, t, 1.0, 5, False, RED)
    dp = grid(ctx, t, 14)
    you(ctx, 540, GROUND + 40 + dp * .9, 205, t, kind="scared", crouch=.6, droop=1, hands=[(-104, 50), (104, 50)], sweat=1)
    sign(ctx, "GRAVITY", W / 2, 230, 170, 1, CYAN)
    sign(ctx, "x10?", W / 2, 420, 190, 1, RED)
