"""Volcano drawing kit for video 004 (What If Every Volcano Erupted at Once?).
Own look, different from 001 (cartoon space), 002 (paper map) and 003 (neon night): LOW-POLY geometric style —
faceted triangle mountains and clouds with flat shading, charcoal / basalt / ember orange / lava red / sulfur yellow,
hard-edged stencil plates for labels. All our own vector art."""
import math
import random

import cairocffi as cairo

from .draw import FONT, W, H, _chk, _rr, lerp, seg

COAL = (0.11, 0.10, 0.11)
BASALT = (0.24, 0.22, 0.23)
STONE = (0.40, 0.37, 0.36)
ASH = (0.62, 0.60, 0.58)
EMBER = (1.0, 0.55, 0.12)
LAVA = (0.95, 0.22, 0.10)
SULFUR = (1.0, 0.86, 0.25)
CREAM = (0.98, 0.94, 0.86)
SKYD = (0.16, 0.20, 0.28)
TEAL = (0.20, 0.62, 0.66)
LEAF = (0.38, 0.62, 0.30)


def font(ctx, size, bold=True):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)


def shade(c, k):
    return tuple(max(0, min(1, v * k)) for v in c)


def tri(ctx, p, col, alpha=1.0, edge=None):
    ctx.new_path()
    ctx.move_to(*p[0])
    ctx.line_to(*p[1])
    ctx.line_to(*p[2])
    ctx.close_path()
    ctx.set_source_rgba(*col, alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(*(edge or col), alpha)
    ctx.set_line_width(1.2)
    ctx.stroke()


def poly(ctx, pts, col, alpha=1.0, edge=None, lw=1.2):
    ctx.new_path()
    for i, (x, y) in enumerate(pts):
        (ctx.move_to if i == 0 else ctx.line_to)(x, y)
    ctx.close_path()
    ctx.set_source_rgba(*col, alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(*(edge or col), alpha)
    ctx.set_line_width(lw)
    ctx.stroke()


def lowpoly_sky(ctx, top=SKYD, bot=(0.30, 0.22, 0.24), seed=2, cols=14, rows=8, t=0.0, y1=H):
    """faceted sky: a jittered triangle grid, each facet shaded from the vertical gradient."""
    rnd = random.Random(seed)
    cw, rh = W / cols, y1 / rows
    pts = [[(i * cw + (rnd.uniform(-0.3, 0.3) * cw if 0 < i < cols else 0),
             j * rh + (rnd.uniform(-0.3, 0.3) * rh if 0 < j < rows else 0)) for i in range(cols + 1)] for j in range(rows + 1)]
    for j in range(rows):
        for i in range(cols):
            a, b, c, d = pts[j][i], pts[j][i + 1], pts[j + 1][i], pts[j + 1][i + 1]
            for tr in ((a, b, c), (b, d, c)):
                cy = sum(p[1] for p in tr) / 3 / y1
                k = 0.93 + 0.14 * rnd.random()
                col = tuple(lerp(top[n], bot[n], cy) * k for n in range(3))
                tri(ctx, tr, col)


def volcano(ctx, x, base, w, h, t, seed=1, erupt=0.0, col=STONE, snow=False, glow=True, crater=0.18):
    """faceted cone. erupt 0..1 adds glowing crater + lava streams."""
    rnd = random.Random(seed)
    cw = w * crater
    top_l, top_r = (x - cw / 2, base - h), (x + cw / 2, base - h)
    left, right = (x - w / 2, base), (x + w / 2, base)
    n = 5
    L = [(lerp(top_l[0], left[0], k / n) + rnd.uniform(-w, w) * 0.02 * (0 < k < n),
          lerp(top_l[1], left[1], k / n)) for k in range(n + 1)]
    R = [(lerp(top_r[0], right[0], k / n) + rnd.uniform(-w, w) * 0.02 * (0 < k < n),
          lerp(top_r[1], right[1], k / n)) for k in range(n + 1)]
    mid = [(x + rnd.uniform(-w, w) * 0.05, lerp(base - h, base, k / n)) for k in range(n + 1)]
    for k in range(n):
        tri(ctx, (L[k], L[k + 1], mid[k + 1]), shade(col, 0.95 + 0.1 * rnd.random()))
        tri(ctx, (L[k], mid[k + 1], mid[k]), shade(col, 1.08 + 0.1 * rnd.random()))
        tri(ctx, (mid[k], mid[k + 1], R[k + 1]), shade(col, 0.72 + 0.08 * rnd.random()))
        tri(ctx, (mid[k], R[k + 1], R[k]), shade(col, 0.62 + 0.08 * rnd.random()))
    if snow:
        poly(ctx, [top_l, top_r, R[1], mid[1], L[1]], (0.92, 0.93, 0.96))
    if erupt > 0:
        # crater glow
        rg = cairo.RadialGradient(x, base - h, 2, x, base - h, cw * 2.2)
        rg.add_color_stop_rgba(0, 1, 0.8, 0.3, 0.9 * erupt)
        rg.add_color_stop_rgba(1, 1, 0.4, 0.1, 0)
        ctx.set_source(rg)
        ctx.arc(x, base - h, cw * 2.2, 0, 2 * math.pi)
        ctx.fill()
        poly(ctx, [top_l, top_r, (x + cw * 0.3, base - h + cw * 0.25), (x - cw * 0.3, base - h + cw * 0.25)], EMBER, erupt)
        # lava streams down the faces
        for s in range(3):
            sx = lerp(top_l[0], top_r[0], (s + 0.5) / 3)
            L2 = h * erupt * (0.5 + 0.4 * rnd.random())
            pts = []
            for k in range(9):
                q = k / 8 * min(1, erupt * 1.4)
                yy = base - h + q * L2
                spread = (yy - (base - h)) / h * w / 2 * (s - 1) * 0.8
                pts.append((sx + spread + 6 * math.sin(k * 1.7 + s), yy))
            ctx.new_path()
            for i2, p in enumerate(pts):
                (ctx.move_to if i2 == 0 else ctx.line_to)(*p)
            ctx.set_source_rgba(*LAVA, 0.95)
            ctx.set_line_width(max(3, w * 0.025))
            ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            ctx.stroke_preserve()
            ctx.set_source_rgba(*SULFUR, 0.8)
            ctx.set_line_width(max(1, w * 0.008))
            ctx.stroke()


def plume(ctx, x, y, h, t, k=1.0, col=ASH, seed=3, width=1.0, dark=0.0):
    """low-poly ash column: stacked faceted puffs rising from (x, y) by height h*k."""
    rnd = random.Random(seed)
    n = 9
    for i in range(n):
        q = i / (n - 1)
        if q > k:
            break
        yy = y - q * h
        r = (38 + q * 175) * width
        cx = x + math.sin(q * 3 + t * 0.6 + seed) * 30 * q * width
        sides = 7
        rot = t * 0.2 * (1 if i % 2 else -1) + i
        pts = [(cx + r * math.cos(rot + a * 2 * math.pi / sides) * (0.85 + 0.15 * rnd.random()),
                yy + r * 0.8 * math.sin(rot + a * 2 * math.pi / sides) * (0.85 + 0.15 * rnd.random())) for a in range(sides)]
        base_c = tuple(lerp(col[m], COAL[m], dark) for m in range(3))
        for a in range(sides):
            p1, p2 = pts[a], pts[(a + 1) % sides]
            light = 0.75 + 0.35 * max(0, -math.sin(rot + (a + 0.5) * 2 * math.pi / sides))
            tri(ctx, ((cx, yy), p1, p2), shade(base_c, light))


def bolt(ctx, x, y, L, seed, col=(0.85, 0.75, 1.0), alpha=1.0):
    rnd = random.Random(seed)
    pts = [(x, y)]
    for i in range(6):
        x += rnd.uniform(-L * 0.12, L * 0.12)
        y += L / 6
        pts.append((x, y))
    ctx.new_path()
    for i, p in enumerate(pts):
        (ctx.move_to if i == 0 else ctx.line_to)(*p)
    ctx.set_source_rgba(*col, 0.35 * alpha)
    ctx.set_line_width(14)
    ctx.stroke_preserve()
    ctx.set_source_rgba(1, 1, 1, alpha)
    ctx.set_line_width(4)
    ctx.stroke()


def embers(ctx, t, n=40, seed=4, x0=0, x1=W, y0=0, y1=H, col=EMBER, alpha=1.0, up=True, size=1.0):
    rnd = random.Random(seed)
    for _ in range(n):
        x = rnd.uniform(x0, x1)
        sp = rnd.uniform(40, 120)
        q = (rnd.random() + t * sp / (y1 - y0 + 1)) % 1
        y = y1 - q * (y1 - y0) if up else y0 + q * (y1 - y0)
        s = rnd.uniform(3, 8) * size
        ctx.save()
        ctx.translate(x + 10 * math.sin(t * 2 + x), y)
        ctx.rotate(t + x)
        ctx.new_path()
        ctx.move_to(0, -s)
        ctx.line_to(s * 0.8, s * 0.6)
        ctx.line_to(-s * 0.8, s * 0.6)
        ctx.close_path()
        ctx.set_source_rgba(*col, alpha * (0.4 + 0.6 * (1 - q)))
        ctx.fill()
        ctx.restore()


def ground(ctx, y, col=BASALT, seed=5, alpha=1.0, y1=H):
    rnd = random.Random(seed)
    xs = [0] + sorted(rnd.uniform(0, W) for _ in range(12)) + [W]
    top = [(x, y + rnd.uniform(-18, 18)) for x in xs]
    for i in range(len(top) - 1):
        a, b = top[i], top[i + 1]
        m = ((a[0] + b[0]) / 2, y1)
        tri(ctx, (a, b, m), shade(col, 0.85 + 0.25 * rnd.random()), alpha)
        tri(ctx, (a, m, (a[0], y1)), shade(col, 0.8 + 0.2 * rnd.random()), alpha)
        tri(ctx, (b, (b[0], y1), m), shade(col, 0.8 + 0.2 * rnd.random()), alpha)


def plate(ctx, s, x, y, size=32, col=EMBER, alpha=1.0, fg=CREAM):
    """stencil plate: dark slab, chamfered corners, colored edge stripe."""
    _chk(s)
    if alpha <= 0.001:
        return
    ctx.save()
    font(ctx, size)
    e = ctx.text_extents(s)
    pw, ph = e[4] + size * 1.3, size * 1.6
    c = ph * 0.3
    x0, y0 = x - pw / 2, y - ph / 2
    pts = [(x0 + c, y0), (x0 + pw, y0), (x0 + pw, y0 + ph - c), (x0 + pw - c, y0 + ph), (x0, y0 + ph), (x0, y0 + c)]
    poly(ctx, [(px + 5, py + 6) for px, py in pts], (0, 0, 0), 0.35 * alpha)
    poly(ctx, pts, COAL, 0.92 * alpha, edge=col, lw=3)
    ctx.set_source_rgba(*col, alpha)
    ctx.rectangle(x0 + 6, y0 + ph - 7, pw - c - 10, 3)
    ctx.fill()
    ctx.set_source_rgba(*fg, alpha)
    ctx.move_to(x - e[4] / 2, y + size * 0.36)
    ctx.show_text(s)
    ctx.new_path()
    ctx.restore()


def title(ctx, s, x, y, size, col=EMBER, alpha=1.0, anchor="c", max_w=None):
    """faceted title text: hard black drop shadow + two-tone fill split at the middle."""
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
    ctx.move_to(xx + size * 0.06, y + size * 0.06)
    ctx.text_path(s)
    ctx.set_source_rgba(0, 0, 0, 0.75 * alpha)
    ctx.fill()
    ctx.move_to(xx, y)
    ctx.text_path(s)
    g = cairo.LinearGradient(0, y - size * 0.75, 0, y)
    g.add_color_stop_rgba(0, *[min(1, c * 1.15 + 0.1) for c in col], alpha)
    g.add_color_stop_rgba(0.5, *[min(1, c * 1.15 + 0.1) for c in col], alpha)
    g.add_color_stop_rgba(0.5, *shade(col, 0.8), alpha)
    g.add_color_stop_rgba(1, *shade(col, 0.8), alpha)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgba(*COAL, alpha)
    ctx.set_line_width(max(2, size * 0.04))
    ctx.stroke()
    ctx.restore()
    return e[4]


def pop(u, a, d=0.12):
    k = min(1.0, max(0.0, (u - a) / d))
    return max(0.001, k + 0.18 * math.sin(k * math.pi) * (1 - k * 0.3)) if k < 1 else 1.0


def folk(ctx, x, y, s, col=TEAL, t=0.0, rot=0.0, arms=0.0, alpha=1.0, mask=False, skin=(0.82, 0.62, 0.48)):
    """geometric person: trapezoid body, hexagon head, block legs."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    sw = math.sin(t * 5) * 0.12
    for sx in (-1, 1):
        poly(ctx, [(sx * s * 0.08, -s * 0.5), (sx * s * 0.26, -s * 0.5), (sx * (s * 0.24 + sw * s), 0),
                   (sx * (s * 0.1 + sw * s), 0)], shade(col, 0.6), alpha)
    poly(ctx, [(-s * 0.3, -s * 1.15), (s * 0.3, -s * 1.15), (s * 0.24, -s * 0.48), (-s * 0.24, -s * 0.48)], col, alpha)
    poly(ctx, [(0, -s * 1.15), (s * 0.3, -s * 1.15), (s * 0.24, -s * 0.48), (0, -s * 0.48)], shade(col, 0.8), alpha)
    a = lerp(0.3, -1.1, arms)
    for sx in (-1, 1):
        ex, ey = sx * (s * 0.3 + s * 0.4 * math.cos(a)), -s * 1.1 - s * 0.4 * math.sin(a) * -1 + s * 0.4 * (1 - math.cos(a)) * 0
        ex = sx * (s * 0.3 + s * 0.35 * math.cos(a))
        ey = -s * 1.1 + s * 0.4 * math.sin(a)
        ctx.new_path()
        ctx.move_to(sx * s * 0.28, -s * 1.1)
        ctx.line_to(ex, ey)
        ctx.set_source_rgba(*skin, alpha)
        ctx.set_line_width(s * 0.11)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    hp = [(s * 0.2 * math.cos(k * math.pi / 3 + math.pi / 6), -s * 1.38 + s * 0.2 * math.sin(k * math.pi / 3 + math.pi / 6)) for k in range(6)]
    poly(ctx, hp, skin, alpha)
    poly(ctx, [hp[0], hp[1], hp[2], (0, -s * 1.38)], shade(skin, 0.85), alpha)
    if mask:
        poly(ctx, [(-s * 0.16, -s * 1.33), (s * 0.16, -s * 1.33), (s * 0.1, -s * 1.22), (-s * 0.1, -s * 1.22)], CREAM, alpha)
    ctx.restore()


def house(ctx, x, y, s, col=(0.75, 0.55, 0.42), roof=(0.55, 0.25, 0.2), alpha=1.0, sag=0.0, ash=0.0):
    poly(ctx, [(x - s * 0.5, y), (x + s * 0.5, y), (x + s * 0.5, y - s * 0.6), (x - s * 0.5, y - s * 0.6)], col, alpha)
    poly(ctx, [(x, y), (x + s * 0.5, y), (x + s * 0.5, y - s * 0.6), (x, y - s * 0.6)], shade(col, 0.82), alpha)
    peak = (x, y - s * (1.0 - 0.35 * sag))
    poly(ctx, [(x - s * 0.62, y - s * 0.58), peak, (x, y - s * 0.58)], roof, alpha)
    poly(ctx, [(x, y - s * 0.58), peak, (x + s * 0.62, y - s * 0.58)], shade(roof, 0.75), alpha)
    if ash > 0:
        poly(ctx, [(x - s * 0.64, y - s * 0.6), (peak[0], peak[1] - s * 0.12 * ash), (x + s * 0.64, y - s * 0.6),
                   (x + s * 0.5, y - s * 0.62), peak, (x - s * 0.5, y - s * 0.62)], ASH, alpha)
    poly(ctx, [(x - s * 0.1, y), (x + s * 0.1, y), (x + s * 0.1, y - s * 0.3), (x - s * 0.1, y - s * 0.3)], COAL, alpha)


def plane(ctx, x, y, s, rot=0.0, col=CREAM, alpha=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    poly(ctx, [(-s, -s * 0.08), (s * 0.8, -s * 0.1), (s, 0), (s * 0.8, s * 0.1), (-s, s * 0.08)], col, alpha)
    poly(ctx, [(-s * 0.1, 0), (-s * 0.45, -s * 0.6), (-s * 0.25, -s * 0.6), (s * 0.25, 0)], shade(col, 0.85), alpha)
    poly(ctx, [(-s * 0.1, 0), (-s * 0.45, s * 0.6), (-s * 0.25, s * 0.6), (s * 0.25, 0)], shade(col, 0.7), alpha)
    poly(ctx, [(-s * 0.9, 0), (-s, -s * 0.3), (-s * 0.82, -s * 0.3), (-s * 0.7, 0)], shade(col, 0.8), alpha)
    ctx.restore()


def sun(ctx, x, y, r, dim=0.0, col=SULFUR, alpha=1.0):
    sides = 10
    c = tuple(lerp(col[i], (0.55, 0.3, 0.2)[i], dim) for i in range(3))
    for a in range(sides):
        a0, a1 = a * 2 * math.pi / sides, (a + 1) * 2 * math.pi / sides
        tri(ctx, ((x, y), (x + r * math.cos(a0), y + r * math.sin(a0)), (x + r * math.cos(a1), y + r * math.sin(a1))),
            shade(c, 0.85 + 0.15 * math.cos(a0 - 2.4)), alpha)


def thermo(ctx, x, y, h, frac, col=TEAL, alpha=1.0):
    poly(ctx, [(x - 22, y), (x + 22, y), (x + 22, y - h), (x - 22, y - h)], CREAM, alpha, edge=COAL, lw=3)
    fh = (h - 20) * frac
    poly(ctx, [(x - 11, y - 10), (x + 11, y - 10), (x + 11, y - 10 - fh), (x - 11, y - 10 - fh)], col, alpha)
    sides = 8
    poly(ctx, [(x + 36 * math.cos(k * 2 * math.pi / sides), y + 26 + 36 * math.sin(k * 2 * math.pi / sides)) for k in range(sides)], col, alpha, edge=COAL, lw=3)


def wheat(ctx, x, y, s, health=1.0, t=0.0, alpha=1.0):
    col = tuple(lerp((0.45, 0.35, 0.25)[i], (0.85, 0.72, 0.3)[i], health) for i in range(3))
    bend = (1 - health) * 0.9 + 0.05 * math.sin(t * 2 + x)
    tx, ty = x + math.sin(bend) * s, y - math.cos(bend) * s
    ctx.new_path()
    ctx.move_to(x, y)
    ctx.line_to(tx, ty)
    ctx.set_source_rgba(*shade(col, 0.8), alpha)
    ctx.set_line_width(4)
    ctx.stroke()
    for k in range(4):
        q = 0.6 + k * 0.1
        px, py = x + math.sin(bend) * s * q, y - math.cos(bend) * s * q
        for sx in (-1, 1):
            poly(ctx, [(px, py), (px + sx * 10, py - 12), (px + sx * 2, py - 20)], col, alpha)
