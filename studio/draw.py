"""MR Y drawing kit (cairo): stars, black hole, the MR Y astronaut puppet, arrows, labels, captions.
Everything is our own vector animation — no stock. 1920x1080."""
import math
import random

import cairocffi as cairo

import os as _os
SHORT = _os.environ.get("STUDIO_FORMAT") == "short"     # vertical YouTube Short
W, H = (1080, 1920) if SHORT else (1920, 1080)
FONT = "Poppins"

# brand palette
AMBER = (1.0, 0.72, 0.18)
ORANGE = (1.0, 0.45, 0.12)
CYAN = (0.35, 0.85, 1.0)
WHITE = (0.97, 0.97, 1.0)
RED = (1.0, 0.25, 0.25)
SPACE_TOP = (0.02, 0.03, 0.09)
SPACE_BOT = (0.05, 0.02, 0.10)


_CMAP = None
MISSING = set()          # characters the font can't draw -> tools/preqa.py reports them (no tofu boxes on screen)


TEXT_LOG = None          # preqa sets this to a list: every (text, x0, y0, x1, y1) drawn, in canvas pixels


def note_text(ctx, s, x0, y0, x1, y1, alpha=1.0):
    """Shorts scenes report their lettering here so preqa can find cut-off, hidden or overlapping text."""
    _chk(s)
    if TEXT_LOG is None or alpha < 0.6:
        return
    p = [ctx.user_to_device(x, y) for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1))]
    k = ctx.get_target().get_width() / W
    TEXT_LOG.append((s, min(a for a, _ in p) / k, min(b for _, b in p) / k, max(a for a, _ in p) / k, max(b for _, b in p) / k))


def _chk(s):
    global _CMAP
    if _CMAP is None:
        try:
            from pathlib import Path
            from fontTools.ttLib import TTFont
            _CMAP = TTFont(str(Path(__file__).resolve().parents[1] / "assets/fonts/Poppins-Bold.ttf")).getBestCmap()
        except Exception:
            _CMAP = {}
    if _CMAP:
        MISSING.update(ch for ch in s if ord(ch) not in _CMAP and not ch.isspace())


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def seg(u, a, b):
    return ease((u - a) / (b - a)) if b > a else float(u >= a)


def lerp(a, b, t):
    return a + (b - a) * t


# ---------------------------------------------------------------- background
THEMES = {
    # per-category look (owner rule: every video's colours/style fit its topic)
    "space": dict(top=(0.02, 0.03, 0.09), bot=(0.05, 0.02, 0.10), neb=[(0.35, 0.15, 0.6), (0.1, 0.25, 0.55), (0.55, 0.15, 0.35)], stars=900),
    "earth": dict(top=(0.02, 0.10, 0.16), bot=(0.03, 0.16, 0.14), neb=[(0.1, 0.45, 0.5), (0.15, 0.4, 0.25), (0.2, 0.3, 0.6)], stars=120),
    "body": dict(top=(0.14, 0.03, 0.07), bot=(0.20, 0.06, 0.10), neb=[(0.7, 0.2, 0.3), (0.6, 0.3, 0.2), (0.5, 0.15, 0.45)], stars=0),
}
_THEME = THEMES["space"]


def set_theme(name):
    global _THEME
    _THEME = THEMES.get(name, THEMES["space"])


def paint_background(ctx, field, t):
    paint_stars(ctx, field, t)


def make_starfield(seed=7, w=W + 400, h=H + 300):
    """Pre-drawn stars + soft nebula clouds (drawn once, then panned)."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, h)
    g.add_color_stop_rgb(0, *_THEME["top"])
    g.add_color_stop_rgb(1, *_THEME["bot"])
    c.set_source(g)
    c.paint()
    rnd = random.Random(seed)
    for _ in range(6):                     # nebula clouds
        x, y, r = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(250, 600)
        col = rnd.choice(_THEME["neb"])
        rg = cairo.RadialGradient(x, y, 0, x, y, r)
        rg.add_color_stop_rgba(0, *col, 0.22)
        rg.add_color_stop_rgba(1, *col, 0.0)
        c.set_source(rg)
        c.arc(x, y, r, 0, 2 * math.pi)
        c.fill()
    for _ in range(_THEME["stars"]):       # stars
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
              wave=0.0, kick=1.0, visor=AMBER, back=False, round_head=False):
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
    if back:                                           # seen from behind, arms stretched ahead of the head
        limb(-s * 0.42, -s * 0.25, -math.pi / 2 - 0.7, s * 0.95, s * 0.3)
        limb(s * 0.42, -s * 0.25, -math.pi / 2 + 0.7, s * 0.95, s * 0.3)
    # arms (left arm can wave)
    if not back:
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
    if back:
        _astro_back(ctx, s, suit, shade, fill_shaded, stretch, squeeze)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(alpha)
        ctx.restore()
        return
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
    if round_head:                                     # stretched body, but the helmet + visor stay round
        ctx.save()
        ctx.translate(0, -s * 0.62)
        ctx.scale(1.1 / squeeze, 1.1 / stretch)
        ctx.translate(0, s * 0.62 - s * 0.18)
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
    if round_head:
        ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def _astro_back(ctx, s, suit, shade, fill_shaded, stretch=1.0, squeeze=1.0):
    """backpack (life-support pack) + back of the helmet"""
    def pk():
        x0, y0, w, h, r = -s * 0.5, -s * 0.45, s * 1.0, s * 0.95, s * 0.14
        ctx.new_sub_path()
        ctx.arc(x0 + w - r, y0 + r, r, -math.pi / 2, 0); ctx.arc(x0 + w - r, y0 + h - r, r, 0, math.pi / 2)
        ctx.arc(x0 + r, y0 + h - r, r, math.pi / 2, math.pi); ctx.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi)
        ctx.close_path()
    fill_shaded(pk, tuple(c * 0.9 for c in suit), shade)
    ctx.set_source_rgba(0.16, 0.18, 0.3, 0.9)
    for i in range(3):                                   # vents
        ctx.rectangle(-s * 0.3, -s * 0.25 + i * s * 0.16, s * 0.6, s * 0.07); ctx.fill()
    ctx.set_source_rgb(*AMBER); ctx.arc(s * 0.3, s * 0.35, s * 0.06, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(0.3, 0.9, 1.0); ctx.arc(s * 0.12, s * 0.35, s * 0.06, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(0.25, 0.28, 0.42)                 # neck ring
    ctx.rectangle(-s * 0.3, -s * 0.42, s * 0.6, s * 0.12); ctx.fill()
    # helmet stays ROUND (not stretched) so he still reads as an astronaut
    ctx.save()
    ctx.translate(0, -s * 0.8)
    ctx.scale(1.0 / squeeze, 1.0 / stretch)
    def helmet():
        ctx.arc(0, -s * 0.18, s * 0.56, 0, 2 * math.pi)
    fill_shaded(helmet)
    ctx.set_source_rgb(*AMBER)                           # edges of the gold visor peeking out on both sides
    ctx.set_line_width(s * 0.1)
    ctx.arc(0, -s * 0.18, s * 0.5, math.pi * 1.66, math.pi * 1.9); ctx.stroke()
    ctx.arc(0, -s * 0.18, s * 0.5, math.pi * 1.1, math.pi * 1.34); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, 0.7)                    # shine
    ctx.set_line_width(s * 0.06)
    ctx.arc(0, -s * 0.18, s * 0.4, math.pi * 0.95, math.pi * 1.25); ctx.stroke()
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
    _chk(s)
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
    _chk(s)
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
    text(ctx, "Y", 80, 88, 40, AMBER, 0.97, anchor="c")      # owner rule 2026-12-28: only the Y inside the circle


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


# ---------------------------------------------------------------- more props
def glow_ball(ctx, x, y, r, col, core=(1, 1, 0.92), alpha=1.0, glow=3.2):
    rg = cairo.RadialGradient(x, y, r * 0.2, x, y, r * glow)
    rg.add_color_stop_rgba(0, *col, 0.55 * alpha)
    rg.add_color_stop_rgba(1, *col, 0)
    ctx.set_source(rg)
    ctx.arc(x, y, r * glow, 0, 2 * math.pi)
    ctx.fill()
    rg = cairo.RadialGradient(x - r * 0.3, y - r * 0.3, r * 0.1, x, y, r)
    rg.add_color_stop_rgba(0, *core, alpha)
    rg.add_color_stop_rgba(1, *col, alpha)
    ctx.set_source(rg)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()


def sun(ctx, x, y, r, t, alpha=1.0, col=(1.0, 0.68, 0.15)):
    for i in range(16):                                   # flickering rays
        a = i * math.pi / 8 + t * 0.2
        L = r * (1.25 + 0.12 * math.sin(t * 3 + i * 1.7))
        ctx.set_source_rgba(*col, 0.35 * alpha)
        ctx.set_line_width(r * 0.08)
        ctx.move_to(x + r * 1.05 * math.cos(a), y + r * 1.05 * math.sin(a))
        ctx.line_to(x + L * math.cos(a), y + L * math.sin(a))
        ctx.stroke()
    glow_ball(ctx, x, y, r, col, alpha=alpha, glow=2.2)


def earth(ctx, x, y, r, t, alpha=1.0):
    ctx.save()
    ctx.push_group()
    g = cairo.RadialGradient(x - r * 0.35, y - r * 0.35, r * 0.1, x, y, r)
    g.add_color_stop_rgb(0, 0.35, 0.7, 1.0)
    g.add_color_stop_rgb(1, 0.05, 0.25, 0.6)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.clip()
    rnd = random.Random(11)
    off = (t * r * 0.15) % (r * 4)
    for k in range(9):                                    # continents drifting (rotation)
        cx0 = rnd.uniform(-2 * r, 2 * r)
        cy0 = rnd.uniform(-0.8 * r, 0.8 * r)
        for rep in (-4, 0, 4):
            cx = x + ((cx0 + off + rep * r) % (4 * r)) - 2 * r
            ctx.set_source_rgba(0.2, 0.62, 0.3, 0.95)
            ctx.save()
            ctx.translate(cx, y + cy0)
            ctx.scale(1, 0.6)
            ctx.arc(0, 0, r * rnd.uniform(0.18, 0.35), 0, 2 * math.pi)
            ctx.restore()
            ctx.fill()
    sh = cairo.LinearGradient(x - r, 0, x + r, 0)         # night side
    sh.add_color_stop_rgba(0.55, 0, 0, 0.05, 0)
    sh.add_color_stop_rgba(1, 0, 0, 0.05, 0.6)
    ctx.set_source(sh)
    ctx.paint()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()
    ctx.set_source_rgba(0.5, 0.8, 1, 0.35 * alpha)        # atmosphere
    ctx.set_line_width(r * 0.06)
    ctx.arc(x, y, r * 1.03, 0, 2 * math.pi)
    ctx.stroke()


def orbit(ctx, cx, cy, rx, ry, col=(1, 1, 1), alpha=0.35, dash=True, w=3):
    ctx.save()
    if dash:
        ctx.set_dash([10, 10])
    ctx.set_source_rgba(*col, alpha)
    ctx.set_line_width(w)
    ctx.translate(cx, cy)
    ctx.scale(1, ry / rx)
    ctx.arc(0, 0, rx, 0, 2 * math.pi)
    ctx.restore()
    ctx.stroke()


def moon(ctx, x, y, r, alpha=1.0):
    glow_ball(ctx, x, y, r, (0.75, 0.76, 0.8), core=(0.95, 0.95, 0.97), alpha=alpha, glow=1.6)
    for dx, dy, rr in ((-0.3, -0.2, 0.18), (0.25, 0.1, 0.22), (-0.05, 0.4, 0.12)):
        ctx.set_source_rgba(0.55, 0.56, 0.62, alpha)
        ctx.arc(x + dx * r, y + dy * r, rr * r, 0, 2 * math.pi)
        ctx.fill()


def galaxy(ctx, cx, cy, r, t, alpha=1.0, arms=4):
    rnd = random.Random(5)
    glow_ball(ctx, cx, cy, r * 0.12, (1, 0.85, 0.55), alpha=alpha, glow=4)
    for i in range(1400):
        arm = i % arms
        k = rnd.random()
        ang = arm * 2 * math.pi / arms + k * 4.2 + t * 0.05 + rnd.gauss(0, 0.25)
        rad = r * k
        x = cx + rad * math.cos(ang)
        y = cy + rad * math.sin(ang) * 0.45
        ctx.set_source_rgba(0.75 + 0.25 * (1 - k), 0.75, 1, (0.85 - 0.6 * k) * alpha)
        ctx.arc(x, y, 1.2 + 1.5 * (1 - k), 0, 2 * math.pi)
        ctx.fill()


def wave(ctx, x0, x1, y, amp, freq, t, col=(0.3, 0.7, 1.0), w=5, alpha=1.0):
    ctx.save()
    ctx.set_source_rgba(*col, alpha)
    ctx.set_line_width(w)
    n = 120
    for i in range(n + 1):
        x = lerp(x0, x1, i / n)
        yy = y + amp * math.sin((x - x0) * freq - t * 4)
        (ctx.move_to if i == 0 else ctx.line_to)(x, yy)
    ctx.stroke()
    ctx.restore()


def qmark(ctx, x, y, size, u, col=AMBER):
    k = seg(u, 0, 0.3)
    ctx.save()
    ctx.translate(x, y - 20 * math.sin(u * 6))
    ctx.rotate(0.15 * math.sin(u * 8))
    text(ctx, "?", 0, 0, size, col, k, anchor="c", glow=col)
    ctx.restore()


def bubble(ctx, x, y, w, h, s, col=WHITE, alpha=1.0, size=34):
    ctx.save()
    ctx.set_source_rgba(1, 1, 1, 0.95 * alpha)
    _rr(ctx, x - w / 2, y - h / 2, w, h, 26)
    ctx.fill()
    ctx.move_to(x - w * 0.25, y + h / 2 - 2); ctx.line_to(x - w * 0.32, y + h / 2 + 34); ctx.line_to(x - w * 0.12, y + h / 2 - 2)
    ctx.fill()
    ctx.restore()
    text(ctx, s, x, y + size * 0.35, size, (0.1, 0.1, 0.2), alpha, anchor="c", max_w=w - 40)


def ruler(ctx, x0, x1, y, label, col=CYAN, alpha=1.0):
    ctx.save()
    ctx.set_source_rgba(*col, alpha)
    ctx.set_line_width(4)
    ctx.move_to(x0, y); ctx.line_to(x1, y)
    for x in (x0, x1):
        ctx.move_to(x, y - 18); ctx.line_to(x, y + 18)
    ctx.stroke()
    ctx.restore()
    label_box(ctx, label, (x0 + x1) / 2, y - 50, 30, col, alpha)


def book(ctx, x, y, s, title, alpha=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.set_source_rgba(0.55, 0.12, 0.12, alpha)
    _rr(ctx, -s * 0.7, -s, s * 1.4, s * 2, 10)
    ctx.fill()
    ctx.set_source_rgba(0.95, 0.9, 0.8, alpha)
    ctx.rectangle(s * 0.62, -s * 0.94, s * 0.1, s * 1.88)
    ctx.fill()
    ctx.restore()
    for i, ln in enumerate(title.split("|")):
        text(ctx, ln, x - s * 0.05, y - s * 0.35 + i * s * 0.32, s * 0.24, AMBER, alpha, anchor="c")


def dish(ctx, x, y, s, alpha=1.0):
    ctx.save()
    ctx.set_source_rgba(0.85, 0.87, 0.92, alpha)
    ctx.move_to(x - s * 0.1, y); ctx.line_to(x + s * 0.1, y); ctx.line_to(x, y - s * 0.5)
    ctx.close_path(); ctx.fill()
    ctx.translate(x, y - s * 0.55)
    ctx.rotate(-0.5)
    ctx.scale(1, 0.45)
    ctx.arc(0, 0, s * 0.5, math.pi, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgba(0.95, 0.96, 1, alpha)
    ctx.fill()


def noodle(ctx, x0, y0, x1, y1, t, col=(1.0, 0.86, 0.45), w=12, alpha=1.0):
    ctx.save()
    ctx.set_source_rgba(*col, alpha)
    ctx.set_line_width(w)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    n = 40
    for i in range(n + 1):
        k = i / n
        x = lerp(x0, x1, k) + 18 * math.sin(k * 12 + t * 3)
        y = lerp(y0, y1, k)
        (ctx.move_to if i == 0 else ctx.line_to)(x, y)
    ctx.stroke()
    ctx.restore()
