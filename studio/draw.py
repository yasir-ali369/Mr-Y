"""MR Y drawing kit (cairo): stars, black hole, the MR Y astronaut puppet, arrows, labels, captions.
Everything is our own vector animation — no stock. 1920x1080."""
import math
import random

import cairocffi as cairo

W, H = 1920, 1080
FONT = "Poppins"

# brand palette
AMBER = (1.0, 0.72, 0.18)
ORANGE = (1.0, 0.45, 0.12)
CYAN = (0.35, 0.85, 1.0)
WHITE = (0.97, 0.97, 1.0)
RED = (1.0, 0.25, 0.25)
SPACE_TOP = (0.02, 0.03, 0.09)
SPACE_BOT = (0.05, 0.02, 0.10)


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def seg(u, a, b):
    return ease((u - a) / (b - a)) if b > a else float(u >= a)


def lerp(a, b, t):
    return a + (b - a) * t


# ---------------------------------------------------------------- background
def make_starfield(seed=7, w=W + 400, h=H + 300):
    """Pre-drawn stars + soft nebula clouds (drawn once, then panned)."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, h)
    g.add_color_stop_rgb(0, *SPACE_TOP)
    g.add_color_stop_rgb(1, *SPACE_BOT)
    c.set_source(g)
    c.paint()
    rnd = random.Random(seed)
    for _ in range(6):                     # nebula clouds
        x, y, r = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(250, 600)
        col = rnd.choice([(0.35, 0.15, 0.6), (0.1, 0.25, 0.55), (0.55, 0.15, 0.35)])
        rg = cairo.RadialGradient(x, y, 0, x, y, r)
        rg.add_color_stop_rgba(0, *col, 0.22)
        rg.add_color_stop_rgba(1, *col, 0.0)
        c.set_source(rg)
        c.arc(x, y, r, 0, 2 * math.pi)
        c.fill()
    for _ in range(900):                   # stars
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        r = rnd.choice([0.6, 0.8, 1.0, 1.2, 1.6, 2.2])
        a = rnd.uniform(0.35, 1.0)
        c.set_source_rgba(1, 1, rnd.uniform(0.85, 1), a)
        c.arc(x, y, r, 0, 2 * math.pi)
        c.fill()
        if r > 1.9:
            c.set_source_rgba(1, 1, 1, 0.12)
            c.arc(x, y, r * 4, 0, 2 * math.pi)
            c.fill()
    return s


def paint_stars(ctx, field, t, pan=(12, 4)):
    ctx.save()
    ctx.set_source_surface(field, -200 - (t * pan[0]) % 200, -150 - (t * pan[1]) % 150)
    ctx.paint()
    ctx.restore()


# ---------------------------------------------------------------- black hole
def black_hole(ctx, cx, cy, r, t, tilt=0.28, hot=1.0):
    """Shadow + photon ring + lensed back disk + accretion disk (front half drawn over the shadow)."""
    def disk_half(front):
        for i in range(46):
            k = i / 45
            rx = r * (1.55 + 1.9 * k)
            ry = rx * tilt
            col = (lerp(1.0, 0.85, k), lerp(0.92, 0.28, k), lerp(0.6, 0.05, k))
            ctx.save()
            ctx.translate(cx, cy)
            ctx.scale(1, ry / rx)
            ctx.set_line_width(r * 0.06 * rx / ry * tilt * 2.2)
            a0, a1 = (0, math.pi) if front else (math.pi, 2 * math.pi)
            ctx.arc(0, 0, rx, a0, a1)
            ctx.restore()
            ctx.set_source_rgba(*col, (0.55 - 0.45 * k) * hot)
            ctx.stroke()
        # moving hot clumps
        rnd = random.Random(3)
        for j in range(120):
            k = rnd.random()
            rx = r * (1.6 + 1.85 * k)
            sp = 1.6 / (0.6 + k)
            ang = rnd.uniform(0, 2 * math.pi) + t * sp
            if (math.sin(ang) > 0) != front:
                continue
            x, y = cx + rx * math.cos(ang), cy + rx * tilt * math.sin(ang)
            ctx.set_source_rgba(1, lerp(0.95, 0.5, k), lerp(0.75, 0.2, k), 0.55 * hot)
            ctx.arc(x, y, r * 0.025 * (1.4 - k), 0, 2 * math.pi)
            ctx.fill()

    # outer glow
    rg = cairo.RadialGradient(cx, cy, r * 0.9, cx, cy, r * 4.2)
    rg.add_color_stop_rgba(0, 1, 0.55, 0.15, 0.30 * hot)
    rg.add_color_stop_rgba(1, 1, 0.4, 0.1, 0.0)
    ctx.set_source(rg)
    ctx.arc(cx, cy, r * 4.2, 0, 2 * math.pi)
    ctx.fill()
    disk_half(False)
    # lensed back disk: bright ring bent over the top and under the bottom of the shadow
    for i in range(14):
        k = i / 13
        ctx.set_line_width(r * 0.05)
        ctx.set_source_rgba(1, lerp(0.95, 0.45, k), lerp(0.7, 0.1, k), (0.6 - 0.4 * k) * hot)
        ctx.arc(cx, cy, r * (1.08 + 0.55 * k), 0, 2 * math.pi)
        ctx.stroke()
    # photon ring + shadow
    ctx.set_source_rgba(1, 0.97, 0.85, 0.95 * hot)
    ctx.set_line_width(max(2, r * 0.035))
    ctx.arc(cx, cy, r * 1.03, 0, 2 * math.pi)
    ctx.stroke()
    ctx.set_source_rgb(0, 0, 0)
    ctx.arc(cx, cy, r, 0, 2 * math.pi)
    ctx.fill()
    disk_half(True)


def dashed_circle(ctx, cx, cy, r, col=CYAN, alpha=1.0, t=0.0, w=4):
    ctx.save()
    ctx.set_dash([18, 14], -t * 40)
    ctx.set_line_width(w)
    ctx.set_source_rgba(*col, alpha)
    ctx.arc(cx, cy, r, 0, 2 * math.pi)
    ctx.stroke()
    ctx.restore()


# ---------------------------------------------------------------- astronaut puppet
def astronaut(ctx, x, y, s, t, rot=0.0, stretch=1.0, squeeze=1.0, tint=(1, 1, 1), alpha=1.0,
              wave=0.0, kick=1.0, visor=AMBER):
    """The MR Y explorer: chubby suit, round helmet, amber visor. (x,y) = body centre, s = size (~ body height/2).
    stretch/squeeze deform him (spaghettification); tint reddens him (redshift); wave = arm wave 0..1."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(squeeze, stretch)
    ctx.push_group()
    suit = tuple(c * k for c, k in zip(WHITE, tint))
    shade = tuple(c * k for c, k in zip((0.72, 0.75, 0.85), tint))

    def fill_shaded(path_fn, base=suit, dark=shade):
        path_fn()
        g = cairo.LinearGradient(-s, -s, s, s)
        g.add_color_stop_rgb(0, *base)
        g.add_color_stop_rgb(1, *dark)
        ctx.set_source(g)
        ctx.fill_preserve()
        ctx.set_source_rgba(0.1, 0.12, 0.2, 0.9)
        ctx.set_line_width(s * 0.05)
        ctx.stroke()

    def limb(x0, y0, ang, L, wdt):
        def p():
            ctx.save()
            ctx.translate(x0, y0)
            ctx.rotate(ang)
            rr = wdt / 2
            ctx.new_sub_path()
            ctx.arc(0, 0, rr, math.pi / 2, 3 * math.pi / 2)
            ctx.line_to(L, -rr)
            ctx.arc(L, 0, rr, -math.pi / 2, math.pi / 2)
            ctx.close_path()
            ctx.restore()
        fill_shaded(p)

    sw = math.sin(t * 2.4)
    # backpack
    def pack():
        ctx.rectangle(-s * 0.62, -s * 0.55, s * 1.24, s * 1.05)
    fill_shaded(pack, tuple(c * 0.85 for c in suit), shade)
    # legs
    limb(-s * 0.28, s * 0.55, math.pi / 2 + 0.15 * sw * kick, s * 0.55, s * 0.36)
    limb(s * 0.28, s * 0.55, math.pi / 2 - 0.15 * sw * kick, s * 0.55, s * 0.36)
    # arms (left arm can wave)
    limb(-s * 0.48, -s * 0.15, math.pi * 0.78 + 0.25 * sw - wave * (1.6 + 0.4 * math.sin(t * 9)), s * 0.55, s * 0.3)
    limb(s * 0.48, -s * 0.15, math.pi * 0.22 - 0.25 * sw, s * 0.55, s * 0.3)
    # body
    def body():
        ctx.new_sub_path()
        rr = s * 0.42
        ctx.arc(-s * 0.1, -s * 0.2, rr, math.pi, 1.5 * math.pi)
        ctx.arc(s * 0.1, -s * 0.2, rr, 1.5 * math.pi, 2 * math.pi)
        ctx.arc(s * 0.1, s * 0.35, rr, 0, 0.5 * math.pi)
        ctx.arc(-s * 0.1, s * 0.35, rr, 0.5 * math.pi, math.pi)
        ctx.close_path()
    fill_shaded(body)
    # chest panel with a little Y
    ctx.set_source_rgb(*tuple(c * k for c, k in zip((0.18, 0.2, 0.32), tint)))
    ctx.rectangle(-s * 0.22, s * 0.05, s * 0.44, s * 0.26)
    ctx.fill()
    ctx.set_source_rgb(*AMBER)
    ctx.set_line_width(s * 0.05)
    ctx.move_to(-s * 0.08, s * 0.1); ctx.line_to(0, s * 0.18); ctx.line_to(s * 0.08, s * 0.1)
    ctx.move_to(0, s * 0.18); ctx.line_to(0, s * 0.27)
    ctx.stroke()
    # helmet
    def helmet():
        ctx.arc(0, -s * 0.78, s * 0.48, 0, 2 * math.pi)
    fill_shaded(helmet)
    # visor
    ctx.save()
    ctx.translate(0, -s * 0.76)
    ctx.scale(1, 0.72)
    ctx.arc(0, 0, s * 0.34, 0, 2 * math.pi)
    ctx.restore()
    vg = cairo.LinearGradient(-s * 0.3, -s * 1.0, s * 0.3, -s * 0.5)
    vg.add_color_stop_rgb(0, *tuple(min(1, c * 1.15) for c in visor))
    vg.add_color_stop_rgb(1, *tuple(c * 0.55 for c in visor))
    ctx.set_source(vg)
    ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.75)                 # visor shine
    ctx.save()
    ctx.translate(-s * 0.13, -s * 0.86)
    ctx.scale(1, 0.55)
    ctx.arc(0, 0, s * 0.09, 0, 2 * math.pi)
    ctx.restore()
    ctx.fill()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


# ---------------------------------------------------------------- ship, clock, arrows
def ship(ctx, x, y, s, t):
    ctx.save()
    ctx.translate(x, y + math.sin(t * 1.3) * 6)
    g = cairo.LinearGradient(0, -s, 0, s)
    g.add_color_stop_rgb(0, 0.85, 0.88, 0.95)
    g.add_color_stop_rgb(1, 0.45, 0.5, 0.65)
    ctx.move_to(-s * 1.6, s * 0.4); ctx.curve_to(-s * 1.6, -s * 0.6, s * 0.6, -s * 0.8, s * 1.7, 0)
    ctx.curve_to(s * 0.6, s * 0.8, -s * 1.6, s * 1.0, -s * 1.6, s * 0.4)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgb(0.1, 0.12, 0.2)
    ctx.set_line_width(s * 0.06)
    ctx.stroke()
    ctx.set_source_rgb(*CYAN)                          # window
    ctx.arc(s * 0.35, -s * 0.05, s * 0.32, 0, 2 * math.pi)
    ctx.fill()
    # flame
    f = 0.8 + 0.2 * math.sin(t * 25)
    fg = cairo.LinearGradient(-s * 1.6, 0, -s * 2.6, 0)
    fg.add_color_stop_rgba(0, 1, 0.85, 0.3, 0.95)
    fg.add_color_stop_rgba(1, 1, 0.3, 0.1, 0)
    ctx.move_to(-s * 1.6, -s * 0.15); ctx.line_to(-s * (1.6 + 1.0 * f), s * 0.2); ctx.line_to(-s * 1.6, s * 0.55)
    ctx.set_source(fg)
    ctx.fill()
    ctx.restore()


def clock(ctx, x, y, r, angle, col=WHITE, alpha=1.0, label=None):
    ctx.save()
    ctx.set_source_rgba(0.06, 0.07, 0.15, 0.85 * alpha)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_source_rgba(*col, alpha)
    ctx.set_line_width(r * 0.08)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.stroke()
    for i in range(12):
        a = i * math.pi / 6
        ctx.move_to(x + r * 0.78 * math.cos(a), y + r * 0.78 * math.sin(a))
        ctx.line_to(x + r * 0.9 * math.cos(a), y + r * 0.9 * math.sin(a))
    ctx.set_line_width(r * 0.05)
    ctx.stroke()
    ctx.set_line_width(r * 0.07)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x, y); ctx.line_to(x + r * 0.7 * math.sin(angle), y - r * 0.7 * math.cos(angle))
    ctx.stroke()
    ctx.move_to(x, y); ctx.line_to(x + r * 0.45 * math.sin(angle / 12), y - r * 0.45 * math.cos(angle / 12))
    ctx.stroke()
    ctx.restore()
    if label:
        text(ctx, label, x, y + r + 46, 34, col, alpha, anchor="c")


def arrow(ctx, x0, y0, x1, y1, col=RED, w=10, alpha=1.0, head=26):
    ang = math.atan2(y1 - y0, x1 - x0)
    ctx.save()
    ctx.set_source_rgba(*col, alpha)
    ctx.set_line_width(w)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x0, y0)
    ctx.line_to(x1 - head * 0.6 * math.cos(ang), y1 - head * 0.6 * math.sin(ang))
    ctx.stroke()
    ctx.move_to(x1, y1)
    ctx.line_to(x1 - head * math.cos(ang - 0.45), y1 - head * math.sin(ang - 0.45))
    ctx.line_to(x1 - head * math.cos(ang + 0.45), y1 - head * math.sin(ang + 0.45))
    ctx.close_path()
    ctx.fill()
    ctx.restore()


# ---------------------------------------------------------------- text
def text(ctx, s, x, y, size, col=WHITE, alpha=1.0, anchor="l", bold=True, glow=None, spacing=1.0, max_w=None):
    ctx.save()
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    e = ctx.text_extents(s)
    if max_w and e[4] > max_w:
        size = size * max_w / e[4]
        ctx.set_font_size(size)
        e = ctx.text_extents(s)
    tw = e[4]
    xx = x - tw / 2 if anchor == "c" else x - tw if anchor == "r" else x
    if glow:
        for k in range(6, 0, -1):
            ctx.set_source_rgba(*glow, 0.06 * alpha)
            ctx.move_to(xx, y)
            ctx.text_path(s)
            ctx.set_line_width(k * 5)
            ctx.stroke()
    ctx.set_source_rgba(0, 0, 0, 0.55 * alpha)
    ctx.move_to(xx + 3, y + 4)
    ctx.show_text(s)
    ctx.set_source_rgba(*col, alpha)
    ctx.move_to(xx, y)
    ctx.show_text(s)
    ctx.restore()
    return tw


def pop_text(ctx, s, x, y, size, u, col=WHITE, glow=AMBER, anchor="c"):
    """Pops in with a little overshoot during u 0..0.15."""
    k = seg(u, 0, 0.12)
    sc = 1 + 0.25 * math.sin(k * math.pi) * (1 - k) + (k - 1) * 0.0
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(0.01, k * sc), max(0.01, k * sc))
    text(ctx, s, 0, 0, size, col, min(1, k * 1.5), anchor=anchor, glow=glow)
    ctx.restore()


def label_box(ctx, s, x, y, size=30, col=AMBER, alpha=1.0):
    ctx.save()
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    e = ctx.text_extents(s)
    pw, ph = e[4] + size * 1.0, size * 1.6
    ctx.set_source_rgba(0.04, 0.05, 0.12, 0.8 * alpha)
    _rr(ctx, x - pw / 2, y - ph / 2, pw, ph, ph / 2)
    ctx.fill_preserve()
    ctx.set_source_rgba(*col, alpha)
    ctx.set_line_width(3)
    ctx.stroke()
    ctx.move_to(x - e[4] / 2, y + size * 0.36)
    ctx.show_text(s)
    ctx.restore()


def _rr(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def watermark(ctx):
    ctx.save()
    ctx.set_source_rgba(0.04, 0.05, 0.12, 0.6)
    ctx.arc(80, 74, 38, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_source_rgba(*AMBER, 0.95)
    ctx.set_line_width(3)
    ctx.arc(80, 74, 38, 0, 2 * math.pi)
    ctx.stroke()
    ctx.restore()
    text(ctx, "MR", 80, 70, 20, WHITE, 0.95, anchor="c")
    text(ctx, "Y", 80, 98, 26, AMBER, 0.95, anchor="c")


def caption(ctx, words, active, alpha=1.0):
    """Word-by-word caption at the bottom: the spoken word is amber and slightly bigger."""
    if not words:
        return
    size = 50
    ctx.save()
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    sp = ctx.text_extents(" ")[4]
    widths = [ctx.text_extents(w)[4] for w in words]
    total = sum(widths) + sp * (len(words) - 1)
    x = W / 2 - total / 2
    y = H - 92
    pad = 26
    ctx.set_source_rgba(0, 0, 0, 0.45 * alpha)
    _rr(ctx, x - pad, y - size * 0.95, total + 2 * pad, size * 1.45, 22)
    ctx.fill()
    for i, (w, ww) in enumerate(zip(words, widths)):
        on = i == active
        ctx.set_source_rgba(0, 0, 0, 0.7 * alpha)
        ctx.move_to(x + 3, y + 4)
        ctx.show_text(w)
        ctx.set_source_rgba(*(AMBER if on else WHITE), alpha)
        ctx.move_to(x, y - (6 if on else 0))
        ctx.show_text(w)
        x += ww + sp
    ctx.restore()


def subscribe_button(ctx, x, y, u):
    """Plain red SUBSCRIBE button rises, a finger taps it, it turns grey SUBSCRIBED (channel rule)."""
    k = seg(u, 0, 0.2)
    done = u > 0.55
    yy = y + (1 - k) * 120
    ctx.save()
    ctx.set_source_rgba(*((0.45, 0.45, 0.5) if done else (0.85, 0.08, 0.1)), k)
    _rr(ctx, x - 190, yy - 48, 380, 96, 48)
    ctx.fill()
    ctx.restore()
    text(ctx, "SUBSCRIBED" if done else "SUBSCRIBE", x, yy + 16, 44, WHITE, k, anchor="c")
    if 0.25 < u < 0.8:                                # finger
        f = seg(u, 0.25, 0.5)
        fx, fy = x + 120 + (1 - f) * 160, yy + 40 + (1 - f) * 160
        ctx.save()
        ctx.set_source_rgba(1, 0.86, 0.72, 1)
        ctx.arc(fx, fy, 26, 0, 2 * math.pi)
        ctx.fill()
        ctx.rectangle(fx - 26, fy, 52, 46)
        ctx.fill()
        ctx.restore()
