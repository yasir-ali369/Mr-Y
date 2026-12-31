"""MR Y video 006 kit - WATERCOLOR WET-to-DRY look.
Soft watercolor washes on textured paper, round friendly shapes with thin dark-teal outlines, a translucent
"glass person" whose body shows its water level. Every scene has a dryness value d (0 = fresh water aqua,
1 = cracked desert amber) that shifts the whole palette as the story goes from hour 0 to day 3.
Headline font: Archivo Black. Used only by scenes_wa.py."""
import math
import random

import cairocffi as cairo
import numpy as np

from .draw import W, H, lerp, seg

AQUA = (0.25, 0.70, 0.86)
DEEP = (0.07, 0.36, 0.55)
FOAM = (0.86, 0.96, 1.00)
SAND = (0.95, 0.78, 0.50)
AMBER = (0.86, 0.52, 0.20)
RUST = (0.72, 0.28, 0.16)
PAPER = (0.98, 0.96, 0.91)
INKT = (0.10, 0.22, 0.30)      # outline ink (dark teal)
SKIN = (0.99, 0.84, 0.72)
RED = (0.86, 0.24, 0.27)
LEAF = (0.35, 0.68, 0.40)
HEAD = "Archivo Black"
BODY = "Poppins"

_TEX = None


def mix(a, b, k):
    k = max(0.0, min(1.0, k))
    return tuple(x + (y - x) * k for x, y in zip(a, b))


def water(d):
    """The water colour at dryness d."""
    return mix(AQUA, AMBER, d)


def _texture():
    global _TEX
    if _TEX is None:
        rng = np.random.default_rng(66)
        w, h = 480, 270
        n = rng.normal(0, 1, (h, w)).astype(np.float32)
        for _ in range(2):                               # soft paper fibre
            n = (n + np.roll(n, 1, 0) + np.roll(n, 1, 1) + np.roll(n, -1, 0)) / 4
        n = ((n - n.min()) / (np.ptp(n) + 1e-6) * 255).astype(np.uint8)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        buf = np.ndarray((h, surf.get_stride() // 4, 4), np.uint8, surf.get_data())
        buf[:, :w, 0] = buf[:, :w, 1] = buf[:, :w, 2] = n
        buf[:, :w, 3] = 255
        surf.mark_dirty()
        _TEX = surf
    return _TEX


def wash(ctx, t, d=0.0, seed=1, blobs=7, base=None, strength=1.0):
    """Watercolor background: paper + soft colour blooms that drift slowly, tinted by dryness."""
    ctx.set_source_rgb(*(base or mix(PAPER, (0.99, 0.93, 0.82), d)))
    ctx.paint()
    rnd = random.Random(seed)
    for i in range(blobs):
        x = rnd.uniform(-100, W + 100) + 30 * math.sin(t * 0.3 + i)
        y = rnd.uniform(-100, H + 100) + 20 * math.cos(t * 0.25 + i)
        r = rnd.uniform(300, 700)
        c = mix(mix(AQUA, FOAM, rnd.uniform(0.2, 0.6)), mix(SAND, AMBER, rnd.uniform(0, 0.5)), d)
        g = cairo.RadialGradient(x, y, r * 0.1, x, y, r)
        g.add_color_stop_rgba(0, *c, 0.32 * strength)
        g.add_color_stop_rgba(0.7, *c, 0.14 * strength)
        g.add_color_stop_rgba(1, *c, 0)
        ctx.set_source(g)
        ctx.paint()
    ctx.save()
    ctx.scale(W / 480, H / 270)
    ctx.set_source_surface(_texture(), 0, 0)
    ctx.restore()
    ctx.save()
    ctx.scale(W / 480, H / 270)
    ctx.set_source_surface(_texture(), 0, 0)
    ctx.paint_with_alpha(0.06)
    ctx.restore()


def ol(ctx, w=4, col=INKT, a=1.0):
    ctx.set_line_width(w)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgba(*col, a)


def blob(ctx, pts, fill, a=1.0, w=4, close=True, col=INKT):
    """Smooth shape through points (Catmull-Rom), watercolor fill + ink line."""
    if a <= 0.01 or len(pts) < 3:
        return
    ctx.new_path()
    n = len(pts)
    P = pts + pts[:3] if close else [pts[0]] + pts + [pts[-1]]
    ctx.move_to(*P[1] if close else pts[0])
    rng = range(1, n + 1) if close else range(1, len(P) - 2)
    for i in rng:
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        ctx.curve_to(*c1, *c2, *p2)
    if close:
        ctx.close_path()
    if fill is not None:
        ctx.set_source_rgba(*fill, a)
        ctx.fill_preserve()
    if w:
        ol(ctx, w, col, a)
        ctx.stroke()
    ctx.new_path()


def disc(ctx, x, y, r, fill, a=1.0, w=4, col=INKT):
    if r <= 0.5 or a <= 0.01:
        return
    ctx.new_path()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    if fill is not None:
        ctx.set_source_rgba(*fill, a)
        ctx.fill_preserve()
    if w:
        ol(ctx, w, col, a)
        ctx.stroke()
    ctx.new_path()


def rrect(ctx, x, y, w, h, r, new=True):
    if new:
        ctx.new_path()
    else:
        ctx.new_sub_path()
    r = min(r, w / 2, h / 2)
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def box(ctx, x, y, w, h, r, fill, a=1.0, lw=4):
    if a <= 0.01:
        return
    rrect(ctx, x, y, w, h, r)
    ctx.set_source_rgba(*fill, a)
    ctx.fill_preserve()
    if lw:
        ol(ctx, lw, INKT, a)
        ctx.stroke()
    ctx.new_path()


def font(ctx, size, head=True):
    if head:
        ctx.select_font_face(HEAD, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    else:
        ctx.select_font_face(BODY, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(max(1, size))


def title(ctx, s, x, y, size, col=DEEP, a=1.0, anchor="c", max_w=None, outline=True):
    if a <= 0.01 or size < 2:
        return
    font(ctx, size)
    e = ctx.text_extents(s)
    if max_w and e[4] > max_w:
        size *= max_w / e[4]
        font(ctx, size)
        e = ctx.text_extents(s)
    xx = x - e[4] / 2 if anchor == "c" else (x - e[4] if anchor == "r" else x)
    if outline:
        ctx.move_to(xx, y)
        ctx.text_path(s)
        ctx.set_line_width(size * 0.16)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_source_rgba(1, 1, 1, 0.92 * a)
        ctx.stroke()
    ctx.move_to(xx, y)
    ctx.text_path(s)
    ctx.set_source_rgba(*col, a)
    ctx.fill()
    ctx.new_path()


def tag(ctx, s, x, y, size=32, fill=FOAM, col=DEEP, a=1.0, anchor="c"):
    """Rounded label pill."""
    if a <= 0.01:
        return
    font(ctx, size, head=False)
    e = ctx.text_extents(s)
    w, h = e[4] + size * 1.2, size * 1.7
    x0 = x - w / 2 if anchor == "c" else (x - w if anchor == "r" else x)
    box(ctx, x0, y - h / 2, w, h, h / 2, fill, a, 3)
    ctx.move_to(x0 + size * 0.6, y + e[3] / 2 - 3)
    ctx.set_source_rgba(*col, a)
    ctx.show_text(s)
    ctx.new_path()


def pop(u, a, d=0.08):
    k = seg(u, a, a + d)
    return max(0.001, 1 - (1 - k) ** 3 + 0.18 * math.sin(k * math.pi))


def drop(ctx, x, y, s, fill=AQUA, a=1.0, w=3, shine=True):
    """Teardrop pointing up, s = height."""
    if a <= 0.01 or s < 2:
        return
    r = s * 0.36
    ctx.new_path()
    ctx.move_to(x, y - s / 2)
    ctx.curve_to(x + r * 0.4, y - s * 0.2, x + r, y + s * 0.05, x + r, y + s * 0.2)
    ctx.arc(x, y + s * 0.2, r, 0, math.pi)
    ctx.curve_to(x - r, y + s * 0.05, x - r * 0.4, y - s * 0.2, x, y - s / 2)
    ctx.close_path()
    ctx.set_source_rgba(*fill, a)
    ctx.fill_preserve()
    if w:
        ol(ctx, w, INKT, a)
        ctx.stroke()
    ctx.new_path()
    if shine:
        disc(ctx, x - r * 0.35, y + s * 0.12, r * 0.22, (1, 1, 1), 0.8 * a, 0)


def wave_fill(ctx, x0, x1, level_y, bottom, t, fill, a=1.0, amp=10, lw=3):
    """Water body with a moving wavy top between x0..x1 (use with a clip)."""
    ctx.new_path()
    ctx.move_to(x0, bottom)
    for i in range(41):
        x = x0 + (x1 - x0) * i / 40
        ctx.line_to(x, level_y + amp * math.sin(x / 45 + t * 3) + amp * 0.4 * math.sin(x / 19 - t * 4))
    ctx.line_to(x1, bottom)
    ctx.close_path()
    ctx.set_source_rgba(*fill, a)
    ctx.fill()
    if lw:
        ctx.new_path()
        for i in range(41):
            x = x0 + (x1 - x0) * i / 40
            yy = level_y + amp * math.sin(x / 45 + t * 3) + amp * 0.4 * math.sin(x / 19 - t * 4)
            (ctx.move_to if i == 0 else ctx.line_to)(x, yy)
        ol(ctx, lw, (1, 1, 1), 0.8 * a)
        ctx.stroke()


def body_path(ctx, x, y, s, arms=0.0, lean=0.0):
    """Outline of the glass person (feet at x,y, height ~ 4.6 s). Returns head centre."""
    hx, hy = x + lean * s, y - s * 4.0
    ctx.new_path()
    ctx.arc(hx, hy, s * 0.62, 0, 2 * math.pi)
    rrect(ctx, x - s * 0.75 + lean * s * 0.5, y - s * 3.3, s * 1.5, s * 1.9, s * 0.6, new=False)
    for side in (-1, 1):
        rrect(ctx, x + side * s * 0.38 - s * 0.26, y - s * 1.6, s * 0.52, s * 1.6, s * 0.26, new=False)
        ang = math.pi / 2 - side * (0.25 + arms * 2.2)
        sx, sy = x + side * s * 0.75 + lean * s * 0.5, y - s * 3.05
        ex, ey = sx + s * 1.35 * math.cos(ang), sy + s * 1.35 * math.sin(ang)
        ctx.new_sub_path()
        _capsule(ctx, sx, sy, ex, ey, s * 0.22)
    return hx, hy


def _capsule(ctx, x0, y0, x1, y1, r):
    a = math.atan2(y1 - y0, x1 - x0)
    ctx.arc(x1, y1, r, a - math.pi / 2, a + math.pi / 2)
    ctx.arc(x0, y0, r, a + math.pi / 2, a + 3 * math.pi / 2)
    ctx.close_path()


def person(ctx, x, y, s, t=0.0, level=0.6, d=0.0, a=1.0, arms=0.0, lean=0.0, face="calm", organs=None,
           glow=None, sweat=0.0):
    """Translucent 'glass person' filled with water up to `level` (0..1 of body height).
    organs: list of names to draw inside ('brain','heart','kidneys','lungs'); glow: organ name to highlight."""
    if a <= 0.01:
        return
    top, bot = y - s * 4.62, y
    lw = max(2, s * 0.06)
    hx, hy = body_path(ctx, x, y, s, arms, lean)
    ol(ctx, lw * 2, INKT, a)                      # outer outline only: stroke wide, then fill over the inside
    ctx.stroke()
    ctx.save()
    body_path(ctx, x, y, s, arms, lean)
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    ctx.set_source_rgba(0.93, 0.97, 1.0, a)
    ctx.fill_preserve()
    ctx.clip()
    wl = lerp(bot, top, level)
    wave_fill(ctx, x - s * 3, x + s * 3, wl, bot + 10, t, water(d), 0.78 * a, amp=s * 0.07, lw=2)
    if organs:
        _organs(ctx, x + lean * s * 0.5, y, s, organs, glow, t, a, d)
    g = cairo.LinearGradient(x - s, 0, x + s, 0)               # glassy shine
    g.add_color_stop_rgba(0, 1, 1, 1, 0.0)
    g.add_color_stop_rgba(0.3, 1, 1, 1, 0.35 * a)
    g.add_color_stop_rgba(0.45, 1, 1, 1, 0.0)
    ctx.set_source(g)
    ctx.paint()
    ctx.restore()
    ctx.new_path()
    # face
    ex = s * 0.22
    for side in (-1, 1):
        disc(ctx, hx + side * ex, hy - s * 0.05, s * 0.07, INKT, a, 0)
    ol(ctx, max(2, s * 0.05), INKT, a)
    if face == "calm":
        ctx.arc(hx, hy + s * 0.12, s * 0.2, 0.3, math.pi - 0.3)
    elif face == "sad":
        ctx.arc(hx, hy + s * 0.35, s * 0.18, math.pi + 0.4, 2 * math.pi - 0.4)
    elif face == "wow":
        ctx.new_sub_path()
        ctx.arc(hx, hy + s * 0.22, s * 0.1, 0, 2 * math.pi)
    elif face == "dizzy":
        ctx.move_to(hx - s * 0.15, hy + s * 0.25)
        for i in range(5):
            ctx.line_to(hx - s * 0.15 + (i + 1) * s * 0.06, hy + s * 0.25 + (s * 0.05 if i % 2 == 0 else -s * 0.05))
    elif face == "happy":
        ctx.arc(hx, hy + s * 0.08, s * 0.26, 0.2, math.pi - 0.2)
    ctx.stroke()
    ctx.new_path()
    if sweat > 0:
        for i in range(3):
            q = (t * 0.8 + i / 3) % 1
            drop(ctx, hx + s * (0.55 + 0.15 * i), hy - s * 0.2 + q * s * 1.2, s * 0.28, AQUA, a * sweat * (1 - q), 2)


def _organs(ctx, x, y, s, organs, glow, t, a, d):
    def g(name):
        return 1.0 if glow == name else 0.55
    if "brain" in organs:
        brain(ctx, x, y - s * 4.05, s * 0.85, a=a * g("brain"), shrink=0)
    if "lungs" in organs:
        for side in (-1, 1):
            blob(ctx, [(x + side * s * 0.12, y - s * 3.1), (x + side * s * 0.55, y - s * 3.0),
                       (x + side * s * 0.6, y - s * 2.3), (x + side * s * 0.15, y - s * 2.2)],
                 (0.95, 0.6, 0.65), a * g("lungs"), 2)
    if "heart" in organs:
        heart(ctx, x + s * 0.1, y - s * 2.55, s * 0.42 * (1 + 0.08 * math.sin(t * 8)), a=a * g("heart"))
    if "kidneys" in organs:
        for side in (-1, 1):
            kidney(ctx, x + side * s * 0.35, y - s * 1.95, s * 0.36, a * g("kidneys"), flip=side)


def brain(ctx, x, y, s, a=1.0, shrink=0.0, col=(0.98, 0.70, 0.75)):
    k = 1 - 0.25 * shrink
    pts = []
    for i in range(18):
        ang = i / 18 * 2 * math.pi
        r = s * 0.5 * k * (1 + 0.08 * math.sin(ang * 6))
        pts.append((x + r * math.cos(ang) * 1.15, y + r * math.sin(ang) * 0.85))
    blob(ctx, pts, col, a, max(2, s * 0.04))
    ol(ctx, max(2, s * 0.03), INKT, a * 0.8)
    ctx.move_to(x, y - s * 0.4 * k)
    ctx.curve_to(x - s * 0.08, y - s * 0.1, x + s * 0.08, y + s * 0.1, x, y + s * 0.4 * k)
    for side in (-1, 1):
        ctx.move_to(x + side * s * 0.15 * k, y - s * 0.15 * k)
        ctx.curve_to(x + side * s * 0.3 * k, y - s * 0.3 * k, x + side * s * 0.45 * k, y, x + side * s * 0.25 * k, y + s * 0.15 * k)
    ctx.stroke()
    ctx.new_path()


def heart(ctx, x, y, s, a=1.0, col=RED):
    ctx.new_path()
    ctx.move_to(x, y + s * 0.55)
    ctx.curve_to(x - s * 0.9, y - s * 0.05, x - s * 0.45, y - s * 0.75, x, y - s * 0.3)
    ctx.curve_to(x + s * 0.45, y - s * 0.75, x + s * 0.9, y - s * 0.05, x, y + s * 0.55)
    ctx.close_path()
    ctx.set_source_rgba(*col, a)
    ctx.fill_preserve()
    ol(ctx, max(2, s * 0.06), INKT, a)
    ctx.stroke()
    ctx.new_path()


def kidney(ctx, x, y, s, a=1.0, flip=1, col=(0.75, 0.35, 0.40)):
    pts = [(x, y - s * 0.6), (x + flip * s * 0.4, y - s * 0.45), (x + flip * s * 0.45, y + s * 0.3),
           (x + flip * s * 0.05, y + s * 0.6), (x - flip * s * 0.3, y + s * 0.3), (x - flip * s * 0.1, y),
           (x - flip * s * 0.3, y - s * 0.35)]
    blob(ctx, pts, col, a, max(2, s * 0.06))


def glass(ctx, x, y, w, h, level, t, a=1.0, d=0.0):
    """Drinking glass (bottom centre x,y)."""
    if a <= 0.01:
        return
    tl, tr, bl, br = (x - w / 2, y - h), (x + w / 2, y - h), (x - w * 0.4, y), (x + w * 0.4, y)
    ctx.save()
    ctx.new_path()
    ctx.move_to(*tl)
    ctx.line_to(*tr)
    ctx.line_to(*br)
    ctx.line_to(*bl)
    ctx.close_path()
    ctx.set_source_rgba(1, 1, 1, 0.5 * a)
    ctx.fill_preserve()
    ctx.clip()
    wave_fill(ctx, x - w, x + w, y - h * level, y + 5, t, water(d), 0.8 * a, amp=w * 0.03, lw=2)
    ctx.restore()
    ctx.new_path()
    ctx.move_to(*tl)
    ctx.line_to(*bl)
    ctx.line_to(*br)
    ctx.line_to(*tr)
    ol(ctx, max(2, w * 0.03), INKT, a)
    ctx.stroke()
    ctx.new_path()
    ol(ctx, max(2, w * 0.03), (1, 1, 1), 0.8 * a)
    ctx.move_to(x - w * 0.3, y - h * 0.85)
    ctx.line_to(x - w * 0.26, y - h * 0.2)
    ctx.stroke()


def bottle(ctx, x, y, s, level=0.8, t=0.0, a=1.0, rot=0.0, d=0.0):
    """Reusable water bottle (bottom centre x,y, height s)."""
    if a <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    w = s * 0.38
    rrect(ctx, -w / 2, -s * 0.85, w, s * 0.85, w * 0.3)
    ctx.set_source_rgba(0.9, 0.97, 1, 0.7 * a)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    wave_fill(ctx, -w, w, -s * 0.85 * level, 10, t, water(d), 0.85 * a, amp=s * 0.012, lw=2)
    ctx.restore()
    ol(ctx, max(2, s * 0.02), INKT, a)
    ctx.stroke()
    box(ctx, -w * 0.32, -s, w * 0.64, s * 0.16, w * 0.1, DEEP, a, max(2, s * 0.015))
    box(ctx, -w / 2 - 1, -s * 0.5, w + 2, s * 0.14, 4, FOAM, a * 0.9, max(1, s * 0.01))
    ctx.restore()


def sun(ctx, x, y, r, a=1.0, t=0.0, col=(1.0, 0.80, 0.30)):
    if a <= 0.01:
        return
    g = cairo.RadialGradient(x, y, r * 0.5, x, y, r * 2.6)
    g.add_color_stop_rgba(0, *col, 0.5 * a)
    g.add_color_stop_rgba(1, *col, 0)
    ctx.set_source(g)
    ctx.arc(x, y, r * 2.6, 0, 2 * math.pi)
    ctx.fill()
    ol(ctx, max(3, r * 0.06), mix(col, AMBER, 0.4), a)
    for i in range(12):
        ang = i * math.pi / 6 + t * 0.4
        ctx.move_to(x + r * 1.2 * math.cos(ang), y + r * 1.2 * math.sin(ang))
        ctx.line_to(x + r * 1.5 * math.cos(ang), y + r * 1.5 * math.sin(ang))
    ctx.stroke()
    disc(ctx, x, y, r, col, a, max(2, r * 0.05))


def dunes(ctx, y, t=0.0, a=1.0, d=1.0):
    for k, (yy, c) in enumerate(((y, mix(SAND, AMBER, 0.2 * d)), (y + 90, mix(SAND, AMBER, 0.45 * d)), (y + 200, mix(SAND, AMBER, 0.7 * d)))):
        pts = [(x, yy + 40 * math.sin(x / (260 + k * 70) + k)) for x in range(-40, W + 80, 60)]
        ctx.new_path()
        ctx.move_to(-40, H + 20)
        for p in pts:
            ctx.line_to(*p)
        ctx.line_to(W + 80, H + 20)
        ctx.close_path()
        ctx.set_source_rgba(*c, a)
        ctx.fill_preserve()
        ol(ctx, 3, INKT, 0.6 * a)
        ctx.stroke()


def cracks(ctx, x0, y0, x1, y1, a=1.0, seed=3, n=14):
    """Dry cracked-mud lines inside a box."""
    rnd = random.Random(seed)
    ol(ctx, 3, mix(AMBER, INKT, 0.4), a)
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        ctx.move_to(x, y)
        for _ in range(4):
            x += rnd.uniform(-70, 70)
            y += rnd.uniform(-30, 30)
            ctx.line_to(x, y)
        ctx.stroke()


def gauge(ctx, x, y, r, frac, a=1.0, label="WATER LOST", maxv=25):
    """Half-dial 0..maxv % water lost with green/yellow/red zones."""
    if a <= 0.01:
        return
    for k0, k1, c in ((0, 0.12, LEAF), (0.12, 0.4, (0.98, 0.78, 0.25)), (0.4, 1.0, RED)):
        ol(ctx, r * 0.16, c, 0.85 * a)
        ctx.arc(x, y, r * 0.85, math.pi + k0 * math.pi, math.pi + k1 * math.pi)
        ctx.stroke()
    ol(ctx, 4, INKT, a)
    ctx.arc(x, y, r, math.pi, 2 * math.pi)
    ctx.stroke()
    font(ctx, r * 0.13, head=False)
    for v in (0, 5, 10, 15, 20, 25):
        ang = math.pi + v / maxv * math.pi
        ctx.move_to(x + r * 0.6 * math.cos(ang) - r * 0.05, y + r * 0.6 * math.sin(ang) + r * 0.05)
        ctx.set_source_rgba(*INKT, a)
        ctx.show_text(f"{v}%")
    ctx.new_path()
    ang = math.pi + min(1, frac / maxv) * math.pi
    ol(ctx, r * 0.05, INKT, a)
    ctx.move_to(x, y)
    ctx.line_to(x + r * 0.78 * math.cos(ang), y + r * 0.78 * math.sin(ang))
    ctx.stroke()
    disc(ctx, x, y, r * 0.07, INKT, a, 0)
    tag(ctx, label, x, y + r * 0.3, max(18, r * 0.12), FOAM, DEEP, a)


def clock(ctx, x, y, r, frac, a=1.0, label=None):
    disc(ctx, x, y, r, (1, 1, 1), a, max(3, r * 0.05))
    ol(ctx, max(2, r * 0.03), INKT, a)
    for i in range(12):
        ang = i * math.pi / 6
        ctx.move_to(x + r * 0.8 * math.cos(ang), y + r * 0.8 * math.sin(ang))
        ctx.line_to(x + r * 0.92 * math.cos(ang), y + r * 0.92 * math.sin(ang))
    ctx.stroke()
    for f, L, w in ((frac / 12, 0.5, 0.07), (frac, 0.75, 0.045)):
        ang = -math.pi / 2 + f * 2 * math.pi
        ol(ctx, r * w, DEEP, a)
        ctx.move_to(x, y)
        ctx.line_to(x + r * L * math.cos(ang), y + r * L * math.sin(ang))
        ctx.stroke()
    if label:
        tag(ctx, label, x, y + r + 40, max(20, r * 0.25), FOAM, DEEP, a)


def cells(ctx, x, y, w, h, shrink, t, a=1.0, seed=5, n=18, d=0.0):
    rnd = random.Random(seed)
    for i in range(n):
        cx, cy = x + rnd.uniform(0, w), y + rnd.uniform(0, h)
        r = rnd.uniform(40, 70) * (1 - 0.45 * shrink) * (1 + 0.03 * math.sin(t * 2 + i))
        pts = []
        for j in range(10):
            ang = j / 10 * 2 * math.pi
            rr = r * (1 + 0.12 * shrink * math.sin(ang * 3 + i))
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        blob(ctx, pts, mix((0.75, 0.9, 1.0), (0.95, 0.78, 0.6), d), a, 3)
        disc(ctx, cx + r * 0.1, cy - r * 0.1, r * 0.28, mix(DEEP, RUST, d), a, 2)


def kangaroo_rat(ctx, x, y, s, t=0.0, a=1.0, hop=0.0):
    """Cute desert kangaroo rat (feet at x,y, size s) facing right."""
    yy = y - abs(math.sin(hop)) * s * 0.6
    ol(ctx, s * 0.06, INKT, a)
    ctx.move_to(x - s * 0.5, yy - s * 0.4)
    ctx.curve_to(x - s * 1.2, yy - s * 0.3, x - s * 1.7, yy - s * 0.8, x - s * 2.1, yy - s * 0.6)
    ctx.stroke()
    disc(ctx, x - s * 2.15, yy - s * 0.62, s * 0.12, (1, 1, 1), a, 2)
    blob(ctx, [(x - s * 0.6, yy - s * 0.2), (x - s * 0.5, yy - s * 0.9), (x + s * 0.2, yy - s * 1.1), (x + s * 0.5, yy - s * 0.6),
               (x + s * 0.3, yy - s * 0.05)], (0.85, 0.66, 0.45), a, 3)
    blob(ctx, [(x + s * 0.1, yy - s * 0.9), (x + s * 0.4, yy - s * 1.35), (x + s * 0.85, yy - s * 1.2), (x + s * 0.8, yy - s * 0.85),
               (x + s * 0.4, yy - s * 0.75)], (0.88, 0.70, 0.50), a, 3)
    disc(ctx, x + s * 0.55, yy - s * 1.12, s * 0.1, INKT, a, 0)
    disc(ctx, x + s * 0.5, yy - s * 1.15, s * 0.03, (1, 1, 1), a, 0)
    blob(ctx, [(x + s * 0.25, yy - s * 1.3), (x + s * 0.2, yy - s * 1.6), (x + s * 0.4, yy - s * 1.5)], (0.95, 0.75, 0.7), a, 2)
    ol(ctx, s * 0.08, INKT, a)
    ctx.move_to(x - s * 0.1, yy - s * 0.2)
    ctx.line_to(x + s * 0.3, y)
    ctx.line_to(x + s * 0.6, y)
    ctx.stroke()


def camel(ctx, x, y, s, t=0.0, a=1.0, drink=0.0):
    """Side-view camel (feet at x,y, size s) facing right; drink 0..1 lowers its head."""
    c = (0.86, 0.65, 0.40)
    for lx in (-0.9, -0.6, 0.5, 0.8):
        ol(ctx, s * 0.12, INKT, a)
        ctx.move_to(x + lx * s, y - s * 1.3)
        ctx.line_to(x + lx * s + math.sin(t * 2 + lx) * s * 0.03, y)
        ctx.stroke()
        ol(ctx, s * 0.08, c, a)
        ctx.move_to(x + lx * s, y - s * 1.3)
        ctx.line_to(x + lx * s + math.sin(t * 2 + lx) * s * 0.03, y - s * 0.05)
        ctx.stroke()
    blob(ctx, [(x - s * 1.1, y - s * 1.25), (x - s * 0.6, y - s * 2.1), (x - s * 0.1, y - s * 1.55), (x + s * 0.4, y - s * 2.0),
               (x + s * 1.0, y - s * 1.35), (x + s * 0.8, y - s * 1.05), (x - s * 0.9, y - s * 1.05)], c, a, 3)
    hy = lerp(y - s * 2.5, y - s * 0.4, drink)
    ol(ctx, s * 0.26, INKT, a)
    ctx.move_to(x + s * 0.95, y - s * 1.4)
    ctx.curve_to(x + s * 1.3, y - s * 1.6, x + s * 1.35, hy + s * 0.3, x + s * 1.45, hy)
    ctx.stroke()
    ol(ctx, s * 0.2, c, a)
    ctx.move_to(x + s * 0.95, y - s * 1.4)
    ctx.curve_to(x + s * 1.3, y - s * 1.6, x + s * 1.35, hy + s * 0.3, x + s * 1.45, hy)
    ctx.stroke()
    blob(ctx, [(x + s * 1.3, hy - s * 0.15), (x + s * 1.8, hy - s * 0.1), (x + s * 1.85, hy + s * 0.12), (x + s * 1.35, hy + s * 0.15)], c, a, 3)
    disc(ctx, x + s * 1.5, hy - s * 0.03, s * 0.05, INKT, a, 0)
