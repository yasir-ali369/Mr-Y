"""Body / night drawing kit for video 003 (What If You Never Slept Again?).
Own look, different from video 001 (cartoon space) and 002 (paper map): glowing NEON line-art on a deep
plum night — soft glow strokes, dark glassy fills, hot pink / cyan / violet / lime. All our own vector art."""
import math
import random

import cairocffi as cairo

from .draw import FONT, W, H, _chk, _rr, lerp, seg

PINK = (1.0, 0.36, 0.62)
CYAN2 = (0.30, 0.92, 1.0)
VIOLET = (0.68, 0.52, 1.0)
LIME = (0.72, 1.0, 0.42)
GOLD = (1.0, 0.80, 0.35)
SNOW = (0.96, 0.95, 1.0)
NIGHT = (0.07, 0.04, 0.12)
GLASS = (0.13, 0.08, 0.20)
SKIN = (0.98, 0.80, 0.68)


def font(ctx, size, bold=True):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)


def night_bg(ctx, t, top=(0.10, 0.04, 0.16), bot=(0.04, 0.02, 0.08), seed=1, stars=40, grid=True):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *top)
    g.add_color_stop_rgb(1, *bot)
    ctx.set_source(g)
    ctx.paint()
    if grid:                                              # faint neon floor grid (the "night lab")
        ctx.set_line_width(1.5)
        for i in range(-12, 13):
            ctx.set_source_rgba(*VIOLET, 0.10)
            ctx.move_to(W / 2 + i * 40, 760)
            ctx.line_to(W / 2 + i * 220, H)
            ctx.stroke()
        for k in range(6):
            y = 760 + (k ** 1.6) * 18 + (t * 20 % 18) * (k / 5)
            ctx.set_source_rgba(*VIOLET, 0.08 + 0.02 * k)
            ctx.move_to(0, y)
            ctx.line_to(W, y)
            ctx.stroke()
    rnd = random.Random(seed)
    for _ in range(stars):
        x, y = rnd.uniform(0, W), rnd.uniform(0, 700)
        a = 0.3 + 0.5 * abs(math.sin(t * rnd.uniform(0.5, 2) + x))
        ctx.set_source_rgba(1, 1, 1, a * 0.7)
        ctx.arc(x, y, rnd.uniform(1, 2.4), 0, 2 * math.pi)
        ctx.fill()


def glow(ctx, col, w, alpha=1.0, preserve=False, core=True):
    """stroke the current path as a neon tube: wide soft halo + bright core."""
    path = ctx.copy_path()
    for k, a in ((3.2, 0.10), (2.0, 0.18), (1.3, 0.35)):
        ctx.new_path()
        ctx.append_path(path)
        ctx.set_source_rgba(*col, a * alpha)
        ctx.set_line_width(w * k)
        ctx.stroke()
    ctx.new_path()
    ctx.append_path(path)
    ctx.set_source_rgba(*col, alpha)
    ctx.set_line_width(w)
    ctx.stroke()
    if core:
        ctx.new_path()
        ctx.append_path(path)
        ctx.set_source_rgba(1, 1, 1, 0.55 * alpha)
        ctx.set_line_width(max(1, w * 0.35))
        ctx.stroke()
    if preserve:
        ctx.append_path(path)
    else:
        ctx.new_path()


def gfill(ctx, col=GLASS, alpha=0.85):
    ctx.set_source_rgba(*col, alpha)
    ctx.fill_preserve()


def neon_text(ctx, s, x, y, size, col=PINK, alpha=1.0, anchor="c", max_w=None):
    _chk(s)
    if size < 2 or alpha <= 0:
        return 0
    ctx.save()
    font(ctx, size)
    e = ctx.text_extents(s)
    if max_w and e[4] > max_w:
        size *= max_w / e[4]
        font(ctx, size)
        e = ctx.text_extents(s)
    xx = x - e[4] / 2 if anchor == "c" else x - e[4] if anchor == "r" else x
    ctx.move_to(xx, y)
    ctx.text_path(s)
    path = ctx.copy_path()
    for k, a in ((0.22, 0.10), (0.12, 0.2), (0.06, 0.4)):
        ctx.new_path()
        ctx.append_path(path)
        ctx.set_source_rgba(*col, a * alpha)
        ctx.set_line_width(size * k)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()
    ctx.new_path()
    ctx.append_path(path)
    ctx.set_source_rgba(1, 1, 1, alpha)
    ctx.fill()
    ctx.new_path()
    ctx.restore()
    return e[4]


def tag(ctx, s, x, y, size=32, col=CYAN2, alpha=1.0):
    """neon outlined capsule label (different from 001's dark pills and 002's paper chips)."""
    _chk(s)
    if alpha <= 0.001:
        return
    ctx.save()
    font(ctx, size)
    e = ctx.text_extents(s)
    pw, ph = e[4] + size * 1.2, size * 1.6
    _rr(ctx, x - pw / 2, y - ph / 2, pw, ph, ph / 2)
    ctx.set_source_rgba(*NIGHT, 0.75 * alpha)
    ctx.fill_preserve()
    glow(ctx, col, 3, alpha, core=False)
    ctx.set_source_rgba(*col, alpha)
    ctx.move_to(x - e[4] / 2, y + size * 0.36)
    ctx.show_text(s)
    ctx.new_path()
    ctx.restore()


def pop(u, a, d=0.12):
    k = min(1.0, max(0.0, (u - a) / d))
    return max(0.001, k + 0.18 * math.sin(k * math.pi) * (1 - k * 0.3)) if k < 1 else 1.0


def head(ctx, x, y, s, t, tired=0.0, eyes=1.0, col=CYAN2, brain=False, brain_col=PINK, mouth=0.0, alpha=1.0, look=0.0):
    """the 'you' character: a neon head in profile-front; tired 0..1 droops eyelids and adds eye bags;
    eyes 0..1 openness; brain=True shows a glowing brain inside the skull."""
    ctx.save()
    ctx.translate(x, y)
    ctx.new_path()
    ctx.save()
    ctx.scale(1, 1.12)
    ctx.arc(0, 0, s, 0, 2 * math.pi)
    ctx.restore()
    gfill(ctx, GLASS, 0.9 * alpha)
    glow(ctx, col, max(2, s * 0.03), alpha)
    if brain:
        brain_shape(ctx, 0, -s * 0.5, s * 0.5, t, brain_col, alpha)
    blink = 1.0 if (t % 3.7) > 0.12 else 0.1
    op = max(0.05, eyes * blink * (1 - 0.6 * tired))
    for ex in (-s * 0.36, s * 0.36):
        ey = s * 0.12
        ctx.save()
        ctx.translate(ex, ey)
        ctx.scale(1, op)
        ctx.arc(0, 0, s * 0.2, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgba(*SNOW, alpha)
        ctx.fill_preserve()
        ctx.set_source_rgba(*col, alpha)
        ctx.set_line_width(3)
        ctx.stroke()
        if op > 0.25:
            ctx.arc(ex + look * s * 0.08, ey, s * 0.09 * min(1, op * 1.4), 0, 2 * math.pi)
            ctx.set_source_rgba(*NIGHT, alpha)
            ctx.fill()
        if tired > 0.2:                                   # red veins + bags
            ctx.set_source_rgba(*VIOLET, 0.8 * tired * alpha)
            ctx.set_line_width(4)
            ctx.arc(ex, ey + s * 0.22, s * 0.16, 0.2, math.pi - 0.2)
            ctx.stroke()
            if tired > 0.5:
                ctx.set_source_rgba(1, 0.3, 0.3, 0.7 * alpha)
                ctx.set_line_width(2)
                for k in range(3):
                    ctx.move_to(ex - s * 0.18 + k * 4, ey - 2 + k * 3)
                    ctx.line_to(ex - s * 0.08, ey)
                    ctx.stroke()
    ctx.new_path()
    if mouth >= 0:
        ctx.arc(0, s * 0.55, s * 0.18, 0.25 + mouth * 0.3, math.pi - 0.25 - mouth * 0.3)
    else:
        ctx.arc(0, s * 0.72, s * 0.16, math.pi + 0.4, 2 * math.pi - 0.4)
    glow(ctx, col, 3, alpha, core=False)
    ctx.restore()


def brain_shape(ctx, x, y, s, t, col=PINK, alpha=1.0, fill=GLASS, pulse=True):
    """two-lobed neon brain with folds."""
    ctx.save()
    ctx.translate(x, y)
    k = 1 + (0.02 * math.sin(t * 3) if pulse else 0)
    ctx.scale(k, k)
    ctx.new_path()
    pts = []
    for i in range(48):
        a = i / 48 * 2 * math.pi
        rr = s * (1 + 0.07 * math.sin(a * 9))
        pts.append((rr * math.cos(a) * 1.25, rr * math.sin(a) * 0.85))
    for i, (px, py) in enumerate(pts):
        (ctx.move_to if i == 0 else ctx.line_to)(px, py)
    ctx.close_path()
    gfill(ctx, fill, 0.9 * alpha)
    glow(ctx, col, max(2, s * 0.05), alpha)
    ctx.move_to(0, -s * 0.8)
    ctx.curve_to(s * 0.1, -s * 0.3, -s * 0.1, s * 0.3, 0, s * 0.8)
    glow(ctx, col, max(1.5, s * 0.03), alpha * 0.9, core=False)
    for sx in (-1, 1):
        for j in range(3):
            yy = -s * 0.45 + j * s * 0.42
            ctx.move_to(sx * s * 0.18, yy)
            ctx.curve_to(sx * s * 0.5, yy - s * 0.2, sx * s * 0.7, yy + s * 0.2, sx * s * 1.05, yy)
            glow(ctx, col, max(1.5, s * 0.025), alpha * 0.75, core=False)
    ctx.restore()


def bed(ctx, x, y, s, alpha=1.0, empty=True, col=VIOLET):
    ctx.save()
    ctx.translate(x, y)
    ctx.new_path()
    _rr(ctx, -s, -s * 0.25, s * 2, s * 0.35, s * 0.08)
    gfill(ctx, GLASS, 0.9 * alpha)
    glow(ctx, col, 3, alpha)
    _rr(ctx, -s * 1.05, -s * 0.75, s * 0.15, s * 0.95, s * 0.06)
    gfill(ctx, GLASS, 0.9 * alpha)
    glow(ctx, col, 3, alpha)
    _rr(ctx, -s * 0.85, -s * 0.45, s * 0.45, s * 0.22, s * 0.1)
    gfill(ctx, (0.25, 0.18, 0.35), alpha)
    glow(ctx, SNOW, 2, alpha * 0.8, core=False)
    for lx in (-s * 0.95, s * 0.95):
        ctx.move_to(lx, s * 0.1)
        ctx.line_to(lx, s * 0.32)
        glow(ctx, col, 3, alpha, core=False)
    ctx.restore()


def hourglass(ctx, x, y, s, fill, t, col=GOLD, alpha=1.0, overflow=0.0):
    """sleep-pressure hourglass: fill 0..1 = sand in the BOTTOM (adenosine piled up)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.new_path()
    ctx.move_to(-s * 0.6, -s)
    ctx.line_to(s * 0.6, -s)
    ctx.curve_to(s * 0.6, -s * 0.4, s * 0.08, -s * 0.15, s * 0.08, 0)
    ctx.curve_to(s * 0.08, s * 0.15, s * 0.6, s * 0.4, s * 0.6, s)
    ctx.line_to(-s * 0.6, s)
    ctx.curve_to(-s * 0.6, s * 0.4, -s * 0.08, s * 0.15, -s * 0.08, 0)
    ctx.curve_to(-s * 0.08, -s * 0.15, -s * 0.6, -s * 0.4, -s * 0.6, -s)
    ctx.close_path()
    path = ctx.copy_path()
    gfill(ctx, GLASS, 0.7 * alpha)
    ctx.save()
    ctx.clip()
    top = 1 - fill
    ctx.rectangle(-s, -s * 0.05 - s * 0.9 * top, s * 2, s * 0.9 * top)
    ctx.set_source_rgba(*col, 0.85 * alpha)
    ctx.fill()
    h = s * 0.95 * fill
    ctx.move_to(-s, s)
    ctx.line_to(-s, s - h * 0.7)
    ctx.line_to(0, s - h)
    ctx.line_to(s, s - h * 0.7)
    ctx.line_to(s, s)
    ctx.close_path()
    ctx.set_source_rgba(*col, alpha)
    ctx.fill()
    ctx.restore()
    if 0.01 < fill < 0.99:                                 # falling stream
        ctx.set_source_rgba(*col, alpha)
        ctx.set_line_width(4)
        ctx.move_to(0, -s * 0.05)
        ctx.line_to(0, s - h)
        ctx.stroke()
    ctx.new_path()
    ctx.append_path(path)
    glow(ctx, SNOW, 3, alpha)
    for sy in (-1, 1):
        ctx.move_to(-s * 0.75, sy * s * 1.04)
        ctx.line_to(s * 0.75, sy * s * 1.04)
        glow(ctx, col, 6, alpha)
    if overflow > 0:
        rnd = random.Random(2)
        for i in range(20):
            q = (t * 0.7 + rnd.random()) % 1
            ctx.set_source_rgba(*col, overflow * (1 - q))
            ctx.arc(rnd.uniform(-s * 0.9, s * 0.9) * (0.5 + q), s * 1.05 + q * 120, 5, 0, 2 * math.pi)
            ctx.fill()
    ctx.restore()


def clock_digital(ctx, x, y, s, txt, col=PINK, alpha=1.0, label=None):
    ctx.save()
    ctx.new_path()
    _rr(ctx, x - s * 2.1, y - s * 0.75, s * 4.2, s * 1.5, s * 0.25)
    gfill(ctx, NIGHT, 0.9 * alpha)
    glow(ctx, col, 3, alpha)
    ctx.restore()
    neon_text(ctx, txt, x, y + s * 0.35, s, col, alpha)
    if label:
        tag(ctx, label, x, y + s * 1.25, s * 0.32, col, alpha)


def counter(ctx, x, y, label, value, col=LIME, alpha=1.0, size=60):
    neon_text(ctx, value, x, y, size, col, alpha)
    font(ctx, size * 0.35)
    ctx.set_source_rgba(*col, 0.8 * alpha)
    e = ctx.text_extents(label)
    ctx.move_to(x - e[4] / 2, y + size * 0.6)
    ctx.show_text(label)
    ctx.new_path()


def moon_window(ctx, x, y, w, h, t, alpha=1.0, day=0.0):
    ctx.save()
    ctx.new_path()
    _rr(ctx, x, y, w, h, 16)
    top = (lerp(0.05, 0.45, day), lerp(0.05, 0.7, day), lerp(0.18, 0.95, day))
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgb(0, *top)
    g.add_color_stop_rgb(1, lerp(0.15, 0.95, day), lerp(0.1, 0.7, day), lerp(0.3, 0.5, day))
    ctx.set_source(g)
    ctx.fill_preserve()
    path = ctx.copy_path()
    ctx.save()
    ctx.clip()
    if day < 0.5:
        ctx.arc(x + w * 0.7, y + h * 0.3, min(w, h) * 0.14, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 0.97, 0.85, alpha * (1 - day * 2))
        ctx.fill()
    else:
        ctx.arc(x + w * 0.3, y + h * (1.1 - 0.7 * (day - 0.5) * 2), min(w, h) * 0.18, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 0.85, 0.4, alpha)
        ctx.fill()
    ctx.restore()
    ctx.new_path()
    ctx.append_path(path)
    glow(ctx, VIOLET, 4, alpha)
    ctx.move_to(x + w / 2, y)
    ctx.line_to(x + w / 2, y + h)
    ctx.move_to(x, y + h / 2)
    ctx.line_to(x + w, y + h / 2)
    glow(ctx, VIOLET, 3, alpha, core=False)
    ctx.restore()


def mug(ctx, x, y, s, t, col=GOLD, alpha=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.new_path()
    _rr(ctx, -s * 0.5, -s * 0.6, s, s * 1.2, s * 0.15)
    gfill(ctx, GLASS, 0.9 * alpha)
    glow(ctx, col, 3, alpha)
    ctx.arc(s * 0.62, 0, s * 0.25, -math.pi / 2, math.pi / 2)
    glow(ctx, col, 3, alpha, core=False)
    for i in range(3):
        ctx.move_to(-s * 0.25 + i * s * 0.25, -s * 0.75)
        for j in range(8):
            ctx.line_to(-s * 0.25 + i * s * 0.25 + 8 * math.sin(t * 3 + j + i), -s * 0.75 - j * s * 0.08)
        glow(ctx, SNOW, 2, alpha * 0.5, core=False)
    ctx.restore()


def molecule(ctx, x, y, r, col=GOLD, alpha=1.0, spin=0.0):
    """a little adenosine 'ball' (hexagon ring + tail)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(spin)
    ctx.new_path()
    for i in range(6):
        a = i * math.pi / 3
        (ctx.move_to if i == 0 else ctx.line_to)(r * math.cos(a), r * math.sin(a))
    ctx.close_path()
    gfill(ctx, GLASS, 0.8 * alpha)
    glow(ctx, col, 2.5, alpha, core=False)
    ctx.move_to(r, 0)
    ctx.line_to(r * 1.8, r * 0.4)
    glow(ctx, col, 2.5, alpha, core=False)
    ctx.restore()


def virus(ctx, x, y, r, t, col=LIME, alpha=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(t * 0.6)
    for i in range(10):
        a = i * math.pi / 5
        ctx.move_to(r * math.cos(a), r * math.sin(a))
        ctx.line_to(r * 1.45 * math.cos(a), r * 1.45 * math.sin(a))
        glow(ctx, col, 2.5, alpha, core=False)
        ctx.arc(r * 1.5 * math.cos(a), r * 1.5 * math.sin(a), r * 0.12, 0, 2 * math.pi)
        ctx.set_source_rgba(*col, alpha)
        ctx.fill()
    ctx.new_path()
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    gfill(ctx, GLASS, 0.9 * alpha)
    glow(ctx, col, 3, alpha)
    ctx.restore()


def shield(ctx, x, y, s, strength, col=CYAN2, alpha=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.new_path()
    ctx.move_to(0, -s)
    ctx.curve_to(s * 0.7, -s * 0.8, s * 0.9, -s * 0.7, s * 0.9, -s * 0.6)
    ctx.curve_to(s * 0.9, s * 0.2, s * 0.4, s * 0.7, 0, s)
    ctx.curve_to(-s * 0.4, s * 0.7, -s * 0.9, s * 0.2, -s * 0.9, -s * 0.6)
    ctx.curve_to(-s * 0.9, -s * 0.7, -s * 0.7, -s * 0.8, 0, -s)
    ctx.close_path()
    gfill(ctx, GLASS, 0.85 * alpha)
    glow(ctx, col, 4, alpha * (0.3 + 0.7 * strength))
    if strength < 0.7:                                    # cracks
        ctx.move_to(-s * 0.2, -s * 0.9)
        ctx.line_to(s * 0.05, -s * 0.4)
        ctx.line_to(-s * 0.15, 0)
        ctx.line_to(s * 0.2, s * 0.5)
        glow(ctx, PINK, 3, alpha * (1 - strength), core=False)
    ctx.restore()


def neuron(ctx, x, y, r, t, col=CYAN2, alpha=1.0, seed=0, arms=6):
    rnd = random.Random(seed)
    ctx.save()
    ctx.translate(x, y)
    for i in range(arms):
        a = i * 2 * math.pi / arms + rnd.uniform(-0.3, 0.3)
        L = r * rnd.uniform(2.2, 3.4)
        ctx.move_to(r * 0.8 * math.cos(a), r * 0.8 * math.sin(a))
        ctx.curve_to(L * 0.4 * math.cos(a + 0.3), L * 0.4 * math.sin(a + 0.3), L * 0.7 * math.cos(a - 0.2),
                     L * 0.7 * math.sin(a - 0.2), L * math.cos(a), L * math.sin(a))
        glow(ctx, col, 2.5, alpha, core=False)
    ctx.new_path()
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    gfill(ctx, GLASS, 0.9 * alpha)
    glow(ctx, col, 3, alpha)
    ctx.restore()


def wave_line(ctx, x0, x1, y, amp, freq, t, col=CYAN2, alpha=1.0, w=3, sharp=False):
    ctx.new_path()
    for i in range(int((x1 - x0) / 6) + 1):
        xx = x0 + i * 6
        ph = xx / 1000 * freq * 2 * math.pi - t * 3
        v = math.sin(ph)
        if sharp:
            v = math.copysign(abs(v) ** 0.3, v)
        (ctx.move_to if i == 0 else ctx.line_to)(xx, y - amp * v)
    glow(ctx, col, w, alpha, core=False)


def zzz(ctx, x, y, t, col=VIOLET, alpha=1.0, size=40):
    for i in range(3):
        q = (t * 0.4 + i / 3) % 1
        neon_text(ctx, "Z", x + q * 70, y - q * 160, size * (0.6 + q * 0.8), col, alpha * (1 - q))


def human(ctx, x, y, s, t, rot=0.0, wave=0.0, col=CYAN2, pj=VIOLET, alpha=1.0, sleepy=0.0):
    """an ordinary person in pajamas (neon style) — used instead of the astronaut on non-space topics.
    (x, y) = body centre, s = size (~ half body height)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    sw = math.sin(t * 2.4)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for sx in (-1, 1):                                    # legs
        ctx.new_path()
        ctx.move_to(sx * s * 0.2, s * 0.45)
        ctx.line_to(sx * s * 0.25 + sx * 0.05 * s * sw, s * 1.05)
        ctx.set_source_rgba(*pj, alpha)
        ctx.set_line_width(s * 0.26)
        ctx.stroke()
    ctx.new_path()                                        # left arm
    ctx.move_to(-s * 0.38, -s * 0.25)
    ctx.line_to(-s * 0.62, s * 0.25 + 0.05 * s * sw)
    ctx.set_source_rgba(*SKIN, alpha)
    ctx.set_line_width(s * 0.2)
    ctx.stroke()
    ctx.new_path()                                        # pajama body
    _rr(ctx, -s * 0.42, -s * 0.45, s * 0.84, s * 1.0, s * 0.3)
    ctx.set_source_rgba(*pj, alpha)
    ctx.fill_preserve()
    glow(ctx, col, max(2, s * 0.04), alpha, core=False)
    for i in range(3):                                    # pajama buttons
        ctx.arc(0, -s * 0.2 + i * s * 0.25, s * 0.05, 0, 2 * math.pi)
        ctx.set_source_rgba(*SNOW, 0.8 * alpha)
        ctx.fill()
    wa = lerp(1.15, -1.0, wave) + 0.35 * math.sin(t * 9) * wave
    ctx.new_path()                                        # right arm (waves)
    ctx.move_to(s * 0.38, -s * 0.25)
    ctx.line_to(s * 0.38 + s * 0.55 * math.cos(wa), -s * 0.25 + s * 0.55 * math.sin(wa))
    ctx.set_source_rgba(*SKIN, alpha)
    ctx.set_line_width(s * 0.2)
    ctx.stroke()
    ctx.new_path()                                        # head
    ctx.arc(0, -s * 0.85, s * 0.42, 0, 2 * math.pi)
    ctx.set_source_rgba(*SKIN, alpha)
    ctx.fill_preserve()
    glow(ctx, col, max(2, s * 0.035), alpha, core=False)
    ctx.new_path()                                        # hair
    ctx.arc(0, -s * 0.9, s * 0.44, math.pi * 1.05, math.pi * 1.95)
    ctx.close_path()
    ctx.set_source_rgba(0.25, 0.15, 0.1, alpha)
    ctx.fill()
    op = 1 - sleepy
    for ex in (-s * 0.15, s * 0.15):                      # eyes
        if op > 0.3:
            ctx.arc(ex, -s * 0.82, s * 0.06, 0, 2 * math.pi)
            ctx.set_source_rgba(*NIGHT, alpha)
            ctx.fill()
        else:
            ctx.move_to(ex - s * 0.07, -s * 0.82)
            ctx.line_to(ex + s * 0.07, -s * 0.82)
            ctx.set_source_rgba(*NIGHT, alpha)
            ctx.set_line_width(3)
            ctx.stroke()
    ctx.new_path()
    ctx.arc(0, -s * 0.68, s * 0.12, 0.3, math.pi - 0.3)
    ctx.set_source_rgba(*NIGHT, alpha)
    ctx.set_line_width(3)
    ctx.stroke()
    ctx.restore()
