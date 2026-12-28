"""MR Y video 005 kit — CYANOTYPE / engraving look.
Deep Prussian-blue paper with grain, everything drawn as white ink lines with cross-hatching, a serif
engraved headline font, warm moon-gold only for the Moon and key highlights. Used only by scenes_mo.py."""
import math
import random

import cairocffi as cairo
import numpy as np

from .draw import W, H, seg
from .earthkit import CONT, _proj

PRUSS = (0.07, 0.20, 0.38)       # paper (light)
PRUSS_D = (0.04, 0.12, 0.25)     # paper (dark / night)
MIDB = (0.16, 0.36, 0.58)
PALE = (0.66, 0.80, 0.92)
INK = (0.95, 0.97, 0.99)
GOLD = (1.0, 0.86, 0.52)
RUST = (0.98, 0.52, 0.38)
SEAB = (0.10, 0.30, 0.52)
SERIF = "Crimson Text"
SANS = "Poppins"

_GRAIN = None


def _grain():
    global _GRAIN
    if _GRAIN is None:
        rng = np.random.default_rng(55)
        w, h = 960, 540
        n = rng.integers(0, 255, (h, w), dtype=np.uint8)
        a = np.zeros((h, w, 4), np.uint8)
        a[..., 0] = a[..., 1] = a[..., 2] = n
        a[..., 3] = 255
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        st = surf.get_stride()
        buf = np.ndarray((h, st // 4, 4), np.uint8, surf.get_data())
        buf[:, :w] = a
        surf.mark_dirty()
        _GRAIN = surf
    return _GRAIN


def paper(ctx, t=0.0, top=PRUSS, bot=None, grain=0.07, lines=True, seed=1):
    """Cyanotype paper: vertical gradient, faint print fibres, grain, soft vignette."""
    bot = bot or tuple(c * 0.72 for c in top)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *top)
    g.add_color_stop_rgb(1, *bot)
    ctx.set_source(g)
    ctx.paint()
    if lines:
        rnd = random.Random(seed)
        ctx.set_line_width(1)
        for _ in range(26):
            y = rnd.uniform(0, H)
            ctx.set_source_rgba(1, 1, 1, rnd.uniform(0.015, 0.04))
            ctx.move_to(0, y)
            ctx.curve_to(W * 0.3, y + rnd.uniform(-20, 20), W * 0.7, y + rnd.uniform(-20, 20), W, y + rnd.uniform(-10, 10))
            ctx.stroke()
    ctx.save()
    ctx.scale(W / 960, H / 540)
    ctx.set_source_surface(_grain(), (t * 37) % 3 - 1.5, 0)
    ctx.paint_with_alpha(grain)
    ctx.restore()
    rg = cairo.RadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 1.05)
    rg.add_color_stop_rgba(0, 0, 0, 0, 0)
    rg.add_color_stop_rgba(1, 0, 0.02, 0.06, 0.45)
    ctx.set_source(rg)
    ctx.paint()


def stars(ctx, t, n=90, seed=3, alpha=1.0, y1=H, x0=0, x1=W, size=1.0):
    rnd = random.Random(seed)
    for i in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(0, y1)
        r = rnd.uniform(1.2, 3.2) * size
        a = alpha * (0.55 + 0.45 * math.sin(t * rnd.uniform(1, 3) + i))
        ctx.set_source_rgba(*INK, max(0, a))
        if r > 2.6:
            ctx.set_line_width(1.6)
            ctx.move_to(x - r * 2.2, y)
            ctx.line_to(x + r * 2.2, y)
            ctx.move_to(x, y - r * 2.2)
            ctx.line_to(x, y + r * 2.2)
            ctx.stroke()
        ctx.arc(x, y, r * 0.6, 0, 2 * math.pi)
        ctx.fill()


def ink(ctx, w=4, col=INK, a=1.0):
    ctx.set_line_width(w)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgba(*col, a)


def path(ctx, pts, close=False):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    if close:
        ctx.close_path()


def shape(ctx, pts, fill=None, a=1.0, w=4, col=INK, close=True, fa=None):
    path(ctx, pts, close)
    if fill is not None:
        ctx.set_source_rgba(*fill, a if fa is None else fa)
        ctx.fill_preserve()
    ink(ctx, w, col, a)
    ctx.stroke()


def circle(ctx, x, y, r, fill=None, a=1.0, w=4, col=INK, fa=None):
    if r <= 0.5:
        return
    ctx.new_path()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    if fill is not None:
        ctx.set_source_rgba(*fill, a if fa is None else fa)
        ctx.fill_preserve()
    if w:
        ink(ctx, w, col, a)
        ctx.stroke()
    else:
        ctx.new_path()


def hatch(ctx, clip_fn, x0, y0, x1, y1, gap=14, angle=-0.9, col=INK, a=0.5, w=2):
    """Engraving hatch lines inside the area made by clip_fn(ctx)."""
    if a <= 0.01:
        return
    ctx.save()
    clip_fn(ctx)
    ctx.clip()
    ink(ctx, w, col, a)
    L = math.hypot(x1 - x0, y1 - y0)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ca, sa = math.cos(angle), math.sin(angle)
    k = -L
    while k < L:
        px, py = cx + k * -sa, cy + k * ca
        ctx.move_to(px - L * ca, py - L * sa)
        ctx.line_to(px + L * ca, py + L * sa)
        k += gap
    ctx.stroke()
    ctx.restore()


def font(ctx, size, serif=True):
    ctx.select_font_face(SERIF if serif else SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(max(1, size))


def headline(ctx, s, x, y, size, col=INK, a=1.0, anchor="c", max_w=None):
    """Big engraved serif headline with a double-line shadow."""
    if a <= 0.01 or size < 2:
        return
    font(ctx, size)
    e = ctx.text_extents(s)
    if max_w and e[4] > max_w:
        size *= max_w / e[4]
        font(ctx, size)
        e = ctx.text_extents(s)
    xx = x - e[4] / 2 if anchor == "c" else (x - e[4] if anchor == "r" else x)
    ctx.move_to(xx + size * 0.05, y + size * 0.05)
    ctx.text_path(s)
    ctx.set_source_rgba(0.02, 0.07, 0.16, 0.7 * a)
    ctx.fill()
    ctx.move_to(xx, y)
    ctx.text_path(s)
    ctx.set_source_rgba(*col, a)
    ctx.fill_preserve()
    ctx.set_line_width(max(1, size * 0.02))
    ctx.set_source_rgba(0.04, 0.12, 0.25, 0.5 * a)
    ctx.stroke()
    ctx.new_path()


def tag(ctx, s, x, y, size=30, col=INK, a=1.0, anchor="c", fg=None):
    """Engraved label: text inside a thin double-ruled frame (like a museum plate)."""
    if a <= 0.01:
        return
    font(ctx, size, serif=False)
    e = ctx.text_extents(s)
    pw, ph = e[4] + size * 1.1, size * 1.55
    x0 = x - pw / 2 if anchor == "c" else (x - pw if anchor == "r" else x)
    y0 = y - ph / 2
    ctx.new_path()
    ctx.rectangle(x0, y0, pw, ph)
    ctx.set_source_rgba(*PRUSS_D, 0.82 * a)
    ctx.fill_preserve()
    ink(ctx, 2.2, col, a)
    ctx.stroke()
    ctx.rectangle(x0 + 5, y0 + 5, pw - 10, ph - 10)
    ink(ctx, 1, col, 0.6 * a)
    ctx.stroke()
    ctx.move_to(x0 + size * 0.55, y + e[3] / 2 - 2)
    ctx.set_source_rgba(*(fg or col), a)
    ctx.show_text(s)
    ctx.new_path()


def pop(u, a, d=0.1):
    k = seg(u, a, a + d)
    return max(0.001, 1 - (1 - k) ** 3 + 0.15 * math.sin(k * math.pi))


def moon(ctx, x, y, r, a=1.0, glow=1.0, lit=1.0, t=0.0, gold=True):
    """Engraved full moon: warm disc, crater rings, maria hatching, halo. lit<1 = crescent shadow from left."""
    if a <= 0.01 or r < 1:
        return
    col = GOLD if gold else INK
    if glow > 0:
        rg = cairo.RadialGradient(x, y, r * 0.9, x, y, r * 2.6)
        rg.add_color_stop_rgba(0, *col, 0.35 * a * glow)
        rg.add_color_stop_rgba(1, *col, 0)
        ctx.set_source(rg)
        ctx.arc(x, y, r * 2.6, 0, 2 * math.pi)
        ctx.fill()
    circle(ctx, x, y, r, fill=(1.0, 0.95, 0.80) if gold else PALE, a=a, w=max(2, r * 0.03), col=col)
    rnd = random.Random(9)

    def disc(c):
        c.arc(x, y, r * 0.97, 0, 2 * math.pi)
    for mx, my, mr in ((-0.3, -0.25, 0.32), (0.25, -0.1, 0.25), (0.05, 0.35, 0.22)):
        def m(c, mx=mx, my=my, mr=mr):
            c.arc(x + mx * r, y + my * r, mr * r, 0, 2 * math.pi)
        hatch(ctx, m, x - r, y - r, x + r, y + r, gap=max(4, r * 0.06), angle=-0.7, col=(0.75, 0.62, 0.42), a=0.7 * a,
              w=max(1, r * 0.014))
    for i in range(9):
        cx, cy = x + rnd.uniform(-0.7, 0.7) * r, y + rnd.uniform(-0.7, 0.7) * r
        if math.hypot(cx - x, cy - y) < r * 0.8:
            cr = rnd.uniform(0.05, 0.12) * r
            ctx.new_path()
            ctx.arc(cx, cy, cr, 0, 2 * math.pi)
            ink(ctx, max(1, r * 0.015), (0.7, 0.58, 0.40), 0.85 * a)
            ctx.stroke()
    if lit < 0.999:
        ctx.save()
        disc(ctx)
        ctx.clip()
        off = (1 - lit) * 2 * r
        ctx.new_path()
        ctx.arc(x - 2 * r + off, y, r * 1.02, 0, 2 * math.pi)
        ctx.set_source_rgba(*PRUSS_D, 0.92 * a)
        ctx.fill()
        ctx.restore()


def globe_ink(ctx, x, y, r, lon0=-40, lat0=18, a=1.0, sea=SEAB, land=PALE, grid=True, w=3, night=0.0):
    """Earth as an engraved globe: blue disc, pale continents with white outlines, lat/long lines."""
    if a <= 0.01 or r < 2:
        return
    circle(ctx, x, y, r, fill=sea, a=a, w=0)
    ctx.save()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.clip()
    for name, pts in CONT.items():
        pp = [_proj(lo, la, lon0, lat0) for lo, la in pts]
        if max(p[2] for p in pp) < 0:
            continue
        ctx.new_path()
        for i, (px, py, pz) in enumerate(pp):
            if pz < 0:
                n = math.hypot(px, py) or 1
                px, py = px / n, py / n
            (ctx.move_to if i == 0 else ctx.line_to)(x + px * r, y + py * r)
        ctx.close_path()
        ctx.set_source_rgba(*land, a)
        ctx.fill_preserve()
        ink(ctx, max(1, w * 0.6), INK, a)
        ctx.stroke()
    if grid:
        ink(ctx, 1.2, INK, 0.28 * a)
        for la in (-60, -30, 0, 30, 60):
            pts = [_proj(lo, la, lon0, lat0) for lo in range(-180, 181, 6)]
            first = True
            for px, py, pz in pts:
                if pz > 0:
                    (ctx.move_to if first else ctx.line_to)(x + px * r, y + py * r)
                    first = False
                else:
                    first = True
            ctx.stroke()
        for lo in range(-180, 180, 30):
            pts = [_proj(lo, la, lon0, lat0) for la in range(-90, 91, 6)]
            first = True
            for px, py, pz in pts:
                if pz > 0:
                    (ctx.move_to if first else ctx.line_to)(x + px * r, y + py * r)
                    first = False
                else:
                    first = True
            ctx.stroke()
    if night > 0:
        g = cairo.LinearGradient(x - r, y, x + r, y)
        g.add_color_stop_rgba(0, *PRUSS_D, 0)
        g.add_color_stop_rgba(0.55, *PRUSS_D, 0)
        g.add_color_stop_rgba(0.75, *PRUSS_D, 0.75 * night * a)
        g.add_color_stop_rgba(1, *PRUSS_D, 0.9 * night * a)
        ctx.set_source(g)
        ctx.paint()
    ctx.restore()
    circle(ctx, x, y, r, a=a, w=w)


def person(ctx, x, y, s, t=0.0, col=PALE, a=1.0, arms=0.0, rot=0.0, point=None, walk=0.0, lie=False):
    """Ordinary person in engraving style (feet at x,y, height ~ s*2.2). arms 0=down 1=up; point=angle to point."""
    if a <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    if lie:
        ctx.rotate(-math.pi / 2)
    ctx.rotate(rot)
    ctx.scale(s / 100, s / 100)
    sw = math.sin(t * 6) * walk
    ink(ctx, 9, INK, a)
    for side in (-1, 1):                                   # legs
        ctx.move_to(side * 12, -100)
        ctx.line_to(side * 18 + sw * 20 * side, 0)
    ctx.stroke()
    shape(ctx, [(-30, -100), (30, -100), (24, -175), (-24, -175)], fill=col, a=a, w=6)    # body / coat
    hatch(ctx, lambda c: (c.move_to(-30, -100), c.line_to(30, -100), c.line_to(24, -175), c.line_to(-24, -175),
                          c.close_path()), -30, -175, 30, -100, gap=10, angle=-0.8, col=PRUSS_D, a=0.35 * a, w=2)
    ink(ctx, 8, INK, a)
    for side in (-1, 1):                                   # arms
        ctx.move_to(side * 26, -168)
        if point is not None and side == 1:
            ctx.line_to(26 + 70 * math.cos(point), -168 + 70 * math.sin(point))
        else:
            ang = math.pi / 2 - side * (0.3 + arms * 2.3)
            ctx.line_to(side * 26 + 65 * math.cos(ang), -168 + 65 * math.sin(ang))
    ctx.stroke()
    circle(ctx, 0, -205, 26, fill=(0.98, 0.9, 0.8), a=a, w=5)   # head
    ctx.restore()


def house(ctx, x, y, s, a=1.0, lit=0.0, roof_fill=MIDB):
    """Engraved little house (base center x,y)."""
    w, h = s, s * 0.7
    shape(ctx, [(x - w / 2, y), (x + w / 2, y), (x + w / 2, y - h), (x - w / 2, y - h)], fill=PRUSS_D, a=a, w=3)
    shape(ctx, [(x - w * 0.6, y - h), (x, y - h - s * 0.5), (x + w * 0.6, y - h)], fill=roof_fill, a=a, w=3)
    hatch(ctx, lambda c: (c.move_to(x - w * 0.6, y - h), c.line_to(x, y - h - s * 0.5), c.line_to(x + w * 0.6, y - h),
                          c.close_path()), x - w, y - h - s, x + w, y - h, gap=8, angle=0.6, a=0.4 * a)
    win = (GOLD if lit > 0 else PALE)
    shape(ctx, [(x - w * 0.3, y - h * 0.4), (x - w * 0.1, y - h * 0.4), (x - w * 0.1, y - h * 0.75), (x - w * 0.3, y - h * 0.75)],
          fill=win, a=a, w=2, fa=a * (0.4 + 0.6 * lit))
    shape(ctx, [(x + w * 0.1, y), (x + w * 0.3, y), (x + w * 0.3, y - h * 0.6), (x + w * 0.1, y - h * 0.6)], fill=MIDB, a=a, w=2)


def ground(ctx, y, a=1.0, fill=None, seed=3, wavy=12):
    rnd = random.Random(seed)
    pts = [(x, y + rnd.uniform(-wavy, wavy) * 0.5 + wavy * math.sin(x / 260)) for x in range(-20, W + 60, 60)]
    ctx.new_path()
    ctx.move_to(-20, H + 10)
    for p in pts:
        ctx.line_to(*p)
    ctx.line_to(W + 60, H + 10)
    ctx.close_path()
    ctx.set_source_rgba(*(fill or PRUSS_D), a)
    ctx.fill()
    path(ctx, pts)
    ink(ctx, 4, INK, a)
    ctx.stroke()
    hatch(ctx, lambda c: (c.move_to(-20, H + 10), [c.line_to(*p) for p in pts], c.line_to(W + 60, H + 10), c.close_path()),
          0, y - 40, W, H, gap=18, angle=-0.35, a=0.18 * a)


def sea(ctx, y, t, a=1.0, amp=14, fill=SEAB, n_lines=4):
    pts = [(x, y + amp * math.sin(x / 90 + t * 2)) for x in range(-20, W + 40, 20)]
    ctx.new_path()
    ctx.move_to(-20, H + 10)
    for p in pts:
        ctx.line_to(*p)
    ctx.line_to(W + 40, H + 10)
    ctx.close_path()
    ctx.set_source_rgba(*fill, a)
    ctx.fill()
    path(ctx, pts)
    ink(ctx, 4, INK, a)
    ctx.stroke()
    for k in range(1, n_lines + 1):
        yy = y + k * 38
        ink(ctx, 2, INK, 0.35 * a)
        for x0 in range(-100 + (k * 70) % 200, W, 200):
            xx = x0 + (t * 40 * (1 + k * 0.2)) % 200
            ctx.move_to(xx, yy)
            ctx.curve_to(xx + 20, yy - 8, xx + 50, yy - 8, xx + 70, yy)
        ctx.stroke()


def sun_ink(ctx, x, y, r, a=1.0, t=0.0, col=GOLD):
    if a <= 0.01:
        return
    ink(ctx, 4, col, a)
    for i in range(16):
        ang = i * math.pi / 8 + t * 0.2
        r1, r2 = r * 1.2, r * (1.55 if i % 2 == 0 else 1.38)
        ctx.move_to(x + r1 * math.cos(ang), y + r1 * math.sin(ang))
        ctx.line_to(x + r2 * math.cos(ang), y + r2 * math.sin(ang))
    ctx.stroke()
    circle(ctx, x, y, r, fill=(1, 0.92, 0.6), a=a, w=4, col=col)


def arrow(ctx, x0, y0, x1, y1, col=INK, a=1.0, w=5, head=22):
    if a <= 0.01:
        return
    ink(ctx, w, col, a)
    ctx.move_to(x0, y0)
    ctx.line_to(x1, y1)
    ctx.stroke()
    ang = math.atan2(y1 - y0, x1 - x0)
    shape(ctx, [(x1, y1), (x1 - head * math.cos(ang - 0.45), y1 - head * math.sin(ang - 0.45)),
                (x1 - head * math.cos(ang + 0.45), y1 - head * math.sin(ang + 0.45))], fill=col, a=a, w=2, col=col)


def frame(ctx, x, y, w, h, a=1.0, fill=PRUSS_D):
    """Double-ruled engraving panel."""
    ctx.new_path()
    ctx.rectangle(x, y, w, h)
    ctx.set_source_rgba(*fill, 0.9 * a)
    ctx.fill_preserve()
    ink(ctx, 3, INK, a)
    ctx.stroke()
    ctx.rectangle(x + 8, y + 8, w - 16, h - 16)
    ink(ctx, 1.2, INK, 0.6 * a)
    ctx.stroke()


def clock(ctx, x, y, r, frac, a=1.0, col=INK):
    circle(ctx, x, y, r, fill=PRUSS_D, a=a, w=4, col=col)
    ink(ctx, 3, col, a)
    for i in range(12):
        ang = i * math.pi / 6
        ctx.move_to(x + r * 0.82 * math.cos(ang), y + r * 0.82 * math.sin(ang))
        ctx.line_to(x + r * 0.95 * math.cos(ang), y + r * 0.95 * math.sin(ang))
    ctx.stroke()
    ang = -math.pi / 2 + frac * 2 * math.pi
    ink(ctx, 6, GOLD, a)
    ctx.move_to(x, y)
    ctx.line_to(x + r * 0.75 * math.cos(ang), y + r * 0.75 * math.sin(ang))
    ctx.stroke()


def crab(ctx, x, y, s, t=0.0, a=1.0):
    ctx.save()
    ctx.translate(x, y + math.sin(t * 5) * 3)
    ctx.scale(s / 100, s / 100)
    ink(ctx, 6, INK, a)
    for side in (-1, 1):
        for k in range(3):
            ctx.move_to(side * 30, -10 + k * 8)
            ctx.line_to(side * (60 + k * 6), 10 + k * 6)
        ctx.move_to(side * 30, -25)
        ctx.line_to(side * 55, -60)
    ctx.stroke()
    for side in (-1, 1):
        circle(ctx, side * 58, -68, 14, fill=RUST, a=a, w=4)
    ctx.new_path()
    ctx.save()
    ctx.scale(1, 0.6)
    ctx.arc(0, -20 / 0.6, 42, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgba(*RUST, a)
    ctx.fill_preserve()
    ink(ctx, 4, INK, a)
    ctx.stroke()
    ctx.restore()


def starfish(ctx, x, y, s, a=1.0, rot=0.0):
    pts = []
    for i in range(10):
        ang = rot - math.pi / 2 + i * math.pi / 5
        rr = s if i % 2 == 0 else s * 0.42
        pts.append((x + rr * math.cos(ang), y + rr * math.sin(ang)))
    shape(ctx, pts, fill=(0.98, 0.66, 0.42), a=a, w=3)


def bird(ctx, x, y, s, t=0.0, a=1.0):
    f = math.sin(t * 8) * 0.5
    ink(ctx, 4, INK, a)
    ctx.move_to(x - s, y - s * (0.3 + f))
    ctx.curve_to(x - s * 0.5, y - s * 0.6, x - s * 0.2, y - s * 0.2, x, y)
    ctx.curve_to(x + s * 0.2, y - s * 0.2, x + s * 0.5, y - s * 0.6, x + s, y - s * (0.3 + f))
    ctx.stroke()


def coral(ctx, x, y, s, a=1.0, seed=1, col=(0.98, 0.62, 0.55)):
    rnd = random.Random(seed)

    def branch(px, py, ang, L, d):
        if d == 0 or L < 6:
            return
        ex, ey = px + L * math.cos(ang), py + L * math.sin(ang)
        ink(ctx, max(2, d * 3.2), col, a)
        ctx.move_to(px, py)
        ctx.line_to(ex, ey)
        ctx.stroke()
        for k in (-1, 1):
            branch(ex, ey, ang + k * rnd.uniform(0.25, 0.6), L * rnd.uniform(0.6, 0.78), d - 1)
    branch(x, y, -math.pi / 2, s * 0.45, 5)


def beetle(ctx, x, y, s, a=1.0, t=0.0, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s / 100, s / 100)
    ink(ctx, 5, INK, a)
    for side in (-1, 1):
        for k in range(3):
            ctx.move_to(side * 20, -10 + k * 18)
            ctx.line_to(side * 48, -20 + k * 22 + math.sin(t * 12 + k) * 5)
    ctx.stroke()
    ctx.new_path()
    ctx.save()
    ctx.scale(0.75, 1)
    ctx.arc(0, 8, 36, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgba(0.12, 0.2, 0.32, a)
    ctx.fill_preserve()
    ink(ctx, 4, INK, a)
    ctx.stroke()
    ink(ctx, 2, INK, 0.6 * a)
    ctx.move_to(0, -20)
    ctx.line_to(0, 40)
    ctx.stroke()
    circle(ctx, 0, -34, 14, fill=(0.12, 0.2, 0.32), a=a, w=4)
    ctx.restore()


def lion(ctx, x, y, s, a=1.0, t=0.0, crouch=0.0, eyes=0.0):
    """Side-view engraved lion facing right (paws at y)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s / 100, s / 100)
    body_y = -90 + crouch * 30
    ink(ctx, 12, (0.9, 0.72, 0.45), a)
    for lx in (-70, -45, 45, 70):
        ctx.move_to(lx, body_y + 20)
        ctx.line_to(lx + math.sin(t * 4 + lx) * 4, 0)
    ctx.stroke()
    ctx.new_path()
    ctx.save()
    ctx.translate(0, body_y)
    ctx.scale(1.0, 0.42)
    ctx.arc(0, 0, 95, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgba(0.9, 0.72, 0.45, a)
    ctx.fill_preserve()
    ink(ctx, 4, INK, a)
    ctx.stroke()
    ink(ctx, 6, (0.9, 0.72, 0.45), a)
    ctx.move_to(-92, body_y)
    ctx.curve_to(-140, body_y - 10, -150, body_y - 60 + math.sin(t * 3) * 10, -125, body_y - 75)
    ctx.stroke()
    mx, my = 95, body_y - 35
    circle(ctx, mx, my, 52, fill=(0.62, 0.40, 0.22), a=a, w=4)         # mane
    hatch(ctx, lambda c: c.arc(mx, my, 52, 0, 2 * math.pi), mx - 60, my - 60, mx + 60, my + 60, gap=8, angle=0.9,
          col=PRUSS_D, a=0.4 * a, w=2)
    circle(ctx, mx + 12, my + 4, 32, fill=(0.9, 0.72, 0.45), a=a, w=4)  # face
    if eyes > 0:
        for ex in (mx + 4, mx + 26):
            circle(ctx, ex, my - 4, 6, fill=GOLD, a=a * eyes, w=0)
    ctx.restore()


def phone(ctx, x, y, s, a=1.0, glow=0.0):
    w, h = s * 0.55, s
    if glow > 0:
        rg = cairo.RadialGradient(x, y, 0, x, y, s * 1.2)
        rg.add_color_stop_rgba(0, *GOLD, 0.35 * glow * a)
        rg.add_color_stop_rgba(1, *GOLD, 0)
        ctx.set_source(rg)
        ctx.arc(x, y, s * 1.2, 0, 2 * math.pi)
        ctx.fill()
    shape(ctx, [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)],
          fill=PRUSS_D, a=a, w=4)
    shape(ctx, [(x - w / 2 + 8, y - h / 2 + 14), (x + w / 2 - 8, y - h / 2 + 14), (x + w / 2 - 8, y + h / 2 - 18),
                (x - w / 2 + 8, y + h / 2 - 18)], fill=(0.3 + 0.6 * glow, 0.45 + 0.4 * glow, 0.6 + 0.2 * glow), a=a, w=2)


def spin_top(ctx, x, y, s, tilt=0.0, t=0.0, a=1.0, col=PALE):
    """A spinning top leaning by `tilt` radians (tip at x,y)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(tilt)
    ctx.scale(s / 100, s / 100)
    shape(ctx, [(0, 0), (-70, -90), (-55, -120), (55, -120), (70, -90)], fill=col, a=a, w=5)
    for k in range(5):
        xx = -55 + ((t * 120 + k * 28) % 140) - 15
        if -55 < xx < 55:
            ink(ctx, 3, MIDB, a)
            ctx.move_to(xx, -118)
            ctx.line_to(xx * 0.9, -92)
            ctx.stroke()
    shape(ctx, [(-8, -120), (8, -120), (6, -170), (-6, -170)], fill=INK, a=a, w=3)
    ctx.restore()


def footprint(ctx, x, y, s, a=1.0, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.new_path()
    ctx.save()
    ctx.scale(0.45, 1)
    ctx.arc(0, 0, s, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgba(*PRUSS_D, 0.6 * a)
    ctx.fill_preserve()
    ink(ctx, 3, INK, a)
    ctx.stroke()
    for k in range(5):
        ink(ctx, 3, INK, a)
        ctx.move_to(-s * 0.4, -s * 0.2 + k * s * 0.18)
        ctx.line_to(s * 0.4, -s * 0.2 + k * s * 0.18)
        ctx.stroke()
    ctx.restore()


def capsule(ctx, x, y, s, a=1.0, rot=0.0):
    """Engraved Orion-style crew capsule."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s / 100, s / 100)
    shape(ctx, [(-40, -50), (40, -50), (75, 30), (-75, 30)], fill=PALE, a=a, w=4)
    hatch(ctx, lambda c: (c.move_to(-40, -50), c.line_to(40, -50), c.line_to(75, 30), c.line_to(-75, 30), c.close_path()),
          -75, -50, 75, 30, gap=10, angle=1.0, col=PRUSS_D, a=0.3 * a)
    shape(ctx, [(-75, 30), (75, 30), (60, 70), (-60, 70)], fill=MIDB, a=a, w=4)
    circle(ctx, 0, -10, 12, fill=GOLD, a=a, w=3)
    for side in (-1, 1):
        shape(ctx, [(side * 60, 50), (side * 200, 40), (side * 200, 80), (side * 60, 70)], fill=MIDB, a=a, w=3)
    ctx.restore()


def calendar(ctx, x, y, w, h, title_s, a=1.0, marks=0.0, moonmarks=True):
    frame(ctx, x - w / 2, y - h / 2, w, h, a)
    ctx.new_path()
    ctx.rectangle(x - w / 2, y - h / 2, w, h * 0.2)
    ctx.set_source_rgba(*MIDB, a)
    ctx.fill()
    headline(ctx, title_s, x, y - h / 2 + h * 0.15, h * 0.13, INK, a)
    cols, rows = 7, 4
    cw, rh = (w - 40) / cols, (h * 0.8 - 30) / rows
    for i in range(28):
        cx = x - w / 2 + 20 + (i % cols + 0.5) * cw
        cy = y - h / 2 + h * 0.2 + 15 + (i // cols + 0.5) * rh
        if moonmarks:
            ph = abs(math.cos(i / 28 * math.pi))
            moon(ctx, cx, cy, min(cw, rh) * 0.28, a=a * (1.0 if i / 28 <= marks else 0.25), glow=0, lit=0.25 + 0.75 * (1 - ph),
                 gold=True)
        else:
            circle(ctx, cx, cy, 4, fill=INK, a=a * 0.6, w=0)
