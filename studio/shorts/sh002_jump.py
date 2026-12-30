"""Short 002 - What If Everyone on Earth Jumped at Once?
Look: LAYERED CUT PAPER. No outlines: every shape is a sheet of coloured paper with a soft drop shadow, a light cut edge
and paper grain. Night-teal, coral, mustard, mint and cream. Ordinary people of all kinds; the hero ("you") always wears
the orange hoodie and the mint beanie."""
import math
import random

import cairocffi as cairo
import numpy as np

from ..draw import W, H, lerp, note_text, seg, subscribe_button
from ..scenes import cue, scene

NIGHT = (0.09, 0.20, 0.28)
TEAL = (0.13, 0.42, 0.47)
SEA = (0.20, 0.55, 0.62)
MINT = (0.56, 0.83, 0.72)
CREAM = (0.98, 0.93, 0.82)
CORAL = (0.95, 0.42, 0.36)
MUST = (0.96, 0.74, 0.26)
PLUM = (0.40, 0.22, 0.38)
LEAF = (0.40, 0.66, 0.42)
LAND = (0.62, 0.78, 0.45)
INK2 = (0.13, 0.12, 0.18)
ROSE = (0.97, 0.72, 0.66)
WHT = (1, 1, 1)
PI, TAU = math.pi, 2 * math.pi
SKINS = ((0.98, 0.82, 0.68), (0.90, 0.68, 0.50), (0.72, 0.48, 0.33), (0.48, 0.31, 0.22), (0.95, 0.76, 0.62))
HAIRS = ((0.16, 0.12, 0.12), (0.40, 0.24, 0.14), (0.80, 0.56, 0.25), (0.66, 0.28, 0.16), (0.78, 0.76, 0.74))
SHIRTS = (CORAL, MUST, MINT, TEAL, PLUM, CREAM, (0.36, 0.52, 0.80), (0.86, 0.52, 0.66), LEAF)


# ------------------------------------------------------------------------------------------------ paper
def mix(a, b, k):
    return tuple(lerp(x, y, k) for x, y in zip(a, b))


def cut(ctx, path, col, d=10, edge=2.5, a=1.0):
    """One sheet of paper: soft shadow, colour, light cut edge. `path(ctx)` only builds the path."""
    if d:
        for k, al in ((1.0, 0.10), (0.68, 0.11), (0.36, 0.13)):
            ctx.save()
            ctx.translate(d * 0.55 * k, d * k)
            ctx.new_path()
            path(ctx)
            ctx.restore()
            ctx.set_source_rgba(0.03, 0.05, 0.10, al * a)
            ctx.fill()
    ctx.new_path()
    path(ctx)
    ctx.set_source_rgba(*col, a)
    ctx.fill_preserve()
    if edge:
        ctx.set_line_width(edge)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_source_rgba(*mix(col, WHT, 0.45), 0.8 * a)
        ctx.stroke()
    ctx.new_path()


def pts_path(pts):
    def f(c):
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.close_path()
    return f


def poly(ctx, pts, col, d=10, edge=2.5, a=1.0):
    cut(ctx, pts_path(pts), col, d, edge, a)


def disc(ctx, x, y, r, col, d=10, edge=2.5, a=1.0):
    if r > 0.5:
        cut(ctx, lambda c: (c.new_sub_path(), c.arc(x, y, r, 0, TAU)), col, d, edge, a)


def rr(ctx, x, y, w, h, r, col, d=10, edge=2.5, a=1.0):
    def f(c):
        c.new_sub_path()
        c.arc(x + w - r, y + r, r, -PI / 2, 0)
        c.arc(x + w - r, y + h - r, r, 0, PI / 2)
        c.arc(x + r, y + h - r, r, PI / 2, PI)
        c.arc(x + r, y + r, r, PI, 1.5 * PI)
        c.close_path()
    cut(ctx, f, col, d, edge, a)


def strip(ctx, pts, w, col, d=5, a=1.0):
    """A folded paper strip (arms, legs, roads)."""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for dx, dy, cc, al in ((d * 0.55, d, (0.03, 0.05, 0.10), 0.22), (0, 0, col, 1.0)):
        if cc is not col and not d:
            continue
        ctx.set_line_width(w)
        ctx.set_source_rgba(*cc, al * a)
        ctx.move_to(pts[0][0] + dx, pts[0][1] + dy)
        for p in pts[1:]:
            ctx.line_to(p[0] + dx, p[1] + dy)
        ctx.stroke()


_GRAIN = None


def grain(ctx):
    """Paper fibre over the whole picture (same sheet for the whole film)."""
    global _GRAIN
    if _GRAIN is None:
        rng = np.random.default_rng(5)
        n = rng.standard_normal((H // 2, W // 2))
        n = (n + np.roll(n, 1, 1) + np.roll(n, 2, 1) + np.roll(n, 1, 0)) / 2
        a = np.clip(np.abs(n) * 13, 0, 40).astype(np.uint8)
        px = np.zeros((H // 2, W // 2, 4), np.uint8)
        px[..., 3] = a
        for c in range(3):
            px[..., c] = np.where(n > 0, a, 0)
        _GRAIN = cairo.ImageSurface.create_for_data(bytearray(px.tobytes()), cairo.FORMAT_ARGB32, W // 2, H // 2, W // 2 * 4)
    ctx.save()
    ctx.scale(2, 2)
    ctx.set_source_surface(_GRAIN, 0, 0)
    ctx.paint_with_alpha(0.55)
    ctx.restore()


def bg(ctx, col):
    ctx.set_source_rgb(*col)
    ctx.paint()


def hills(ctx, y, amp, col, seed, shift=0.0, d=16, freq=1.0):
    """A wavy sheet that covers everything below y."""
    pts = [(-60, H + 80)]
    for i in range(33):
        x = -60 + i * 38
        q = (x + shift) * freq
        pts.append((x, y + amp * math.sin(q * 0.0061 + seed) + amp * 0.45 * math.sin(q * 0.0143 + seed * 2.3)))
    pts.append((W + 60, H + 80))
    for k, al in ((1.0, 0.10), (0.5, 0.14)):
        ctx.save()
        ctx.translate(0, -d * k)
        ctx.set_source_rgba(0.03, 0.05, 0.10, al)
        pts_path(pts)(ctx)
        ctx.fill()
        ctx.restore()
    poly(ctx, pts, col, 0, 3)


def cloud(ctx, x, y, s, col=CREAM, d=12):
    def f(c):
        c.new_sub_path()
        c.move_to(x - 105 * s, y + 32 * s)
        c.arc(x - 66 * s, y, 38 * s, PI * 0.7, PI * 1.6)
        c.arc(x - 8 * s, y - 26 * s, 54 * s, PI * 1.15, PI * 1.9)
        c.arc(x + 66 * s, y - 2 * s, 40 * s, PI * 1.45, PI * 0.3)
        c.line_to(x + 105 * s, y + 32 * s)
        c.close_path()
    cut(ctx, f, col, d)


def paper_sun(ctx, x, y, r, t, col=MUST):
    pts = []
    for i in range(32):
        g = i * TAU / 32 + t * 0.15
        q = r * (1.45 if i % 2 else 1.12)
        pts.append((x + q * math.cos(g), y + q * math.sin(g)))
    poly(ctx, pts, mix(col, CREAM, 0.35), 12)
    disc(ctx, x, y, r, col, 8)


def stars(ctx, t, n=40, seed=3, y1=1100):
    rnd = random.Random(seed)
    for i in range(n):
        x, y, s = rnd.uniform(20, W - 20), rnd.uniform(20, y1), rnd.uniform(5, 13)
        s *= 0.75 + 0.35 * math.sin(t * 3 + i * 1.9)
        q = [(x + (s if j % 2 == 0 else s * 0.42) * math.cos(j * PI / 5 + i), y + (s if j % 2 == 0 else s * 0.42) * math.sin(j * PI / 5 + i)) for j in range(10)]
        poly(ctx, q, CREAM, 3, 0, 0.9)


# ------------------------------------------------------------------------------------------------ lettering
def font(ctx, size):
    ctx.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(max(1, size))


def word(ctx, s, x, y, size, col=CREAM, k=1.0, rot=0.0, max_w=980, t=0.0, back=None):
    """Cut-out letters, each a separate piece of paper; they drop in one after the other."""
    if k <= 0.02:
        return
    font(ctx, size)
    adv = [ctx.text_extents(ch)[4] for ch in s]
    tot = sum(adv)
    if tot > max_w:
        size *= max_w / tot
        font(ctx, size)
        adv = [ctx.text_extents(ch)[4] for ch in s]
        tot = sum(adv)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    if back:
        rr(ctx, -tot / 2 - size * 0.32, -size * 0.66, tot + size * 0.64, size * 1.32, size * 0.2, back, 12, 3, min(1, k * 1.6))
    note_text(ctx, s, -tot / 2, -size * 0.38, tot / 2, size * 0.38, k)
    cx, n = -tot / 2, max(1, len(s))
    for i, ch in enumerate(s):
        q = min(1.0, max(0.0, k * (1 + 0.9) - 0.9 * i / n))
        if ch != " " and q > 0.02:
            z = q * (1 + 0.4 * math.sin(q * PI))
            ctx.save()
            ctx.translate(cx + adv[i] / 2, size * 0.02 * math.sin(t * 5 + i) - (1 - q) * size * 0.5)
            ctx.rotate(0.04 * math.sin(i * 2.4 + t * 2))
            ctx.scale(z, z)
            font(ctx, size)
            for dd, al in ((0.075, 0.18), (0.04, 0.22)):
                ctx.move_to(-adv[i] / 2 + size * dd * 0.6, size * 0.36 + size * dd)
                ctx.text_path(ch)
                ctx.set_source_rgba(0.03, 0.05, 0.10, al)
                ctx.fill()
            ctx.move_to(-adv[i] / 2, size * 0.36)
            ctx.text_path(ch)
            ctx.set_source_rgb(*col)
            ctx.fill_preserve()
            ctx.set_line_width(max(1.5, size * 0.02))
            ctx.set_source_rgba(*mix(col, WHT, 0.5), 0.8)
            ctx.stroke()
            ctx.restore()
        cx += adv[i]
    ctx.restore()
    ctx.new_path()


def pop(u, c, d=0.08):
    return seg(u, c - 0.015, c + d)


# ------------------------------------------------------------------------------------------------ people
def person(ctx, x, y, s, t, look=0, jump=0.0, face="smile", arms=None, crouch=0.0, rot=0.0, wave=0.0, walk=0.0, d=6):
    """Paper person; (x, y) = the ground under the feet, about 3.3 * s tall. look 0 = the hero ("you").
    jump 0..1 = arms and legs of a jump (the caller moves y)."""
    r = random.Random(look * 77 + 5)
    if look == 0:
        skin, hair, shirt, pants, style = SKINS[0], HAIRS[1], (0.96, 0.52, 0.20), (0.22, 0.33, 0.52), 9
    else:
        skin, hair, shirt = r.choice(SKINS), r.choice(HAIRS), r.choice(SHIRTS)
        pants, style = r.choice((INK2, (0.22, 0.33, 0.52), PLUM, (0.45, 0.36, 0.28), (0.30, 0.42, 0.36))), r.randrange(6)
    ph = look * 1.7
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s / 100, s / 100)
    sq = 26 * crouch
    hip, sh_y = -112 + sq, -208 + sq * 1.5
    head = -262 + sq * 1.7 + 2.5 * math.sin(t * 3 + ph)
    # legs
    for sd in (-1, 1):
        if walk:
            a = 0.6 * math.sin(t * 9 + (0 if sd > 0 else PI) + ph)
            kx, ky = 17 * sd + 48 * math.sin(a), hip + 50
            fx, fy = kx + 45 * math.sin(a - 0.35), -8
        else:
            kx, ky = sd * (22 + 16 * crouch + 16 * jump), hip + 52 - 14 * jump
            fx, fy = sd * (20 + 26 * jump * (1 if sd > 0 else 0.4)), -8 - (26 if sd > 0 else 8) * jump
        strip(ctx, [(sd * 17, hip), (kx, ky), (fx, fy)], 27, pants, d)
        rr(ctx, fx - 15, fy - 8, 38 if sd > 0 else 34, 20, 9, CREAM if look % 2 == 0 else CORAL, d * 0.6, 1.5)
    # arms behind the body on the left, in front on the right
    up = arms if arms is not None else jump
    b = 0.10 * math.sin(t * 4 + ph)

    def arm(sd):
        a1 = lerp(0.32, 2.65, up) + b
        a2 = lerp(0.12, 2.95, up) + 0.22 * math.sin(t * 9 + ph + sd) * up
        if wave and sd > 0:
            a1, a2 = 2.3, 2.75 + 0.55 * math.sin(t * 10)
        ex, ey = sd * (40 + 46 * math.sin(a1)), sh_y + 16 + 46 * math.cos(a1)
        hx, hy = ex + sd * 44 * math.sin(a2), ey + 44 * math.cos(a2)
        strip(ctx, [(sd * 38, sh_y + 16), (ex, ey), (hx, hy)], 24, mix(shirt, INK2, 0.10), d)
        disc(ctx, hx, hy, 14, skin, d * 0.5, 1.5)
    arm(-1)
    poly(ctx, [(-34, sh_y - 8), (34, sh_y - 8), (50, sh_y + 12), (42, hip + 14), (-42, hip + 14), (-50, sh_y + 12)], shirt, d, 2)
    if look == 0:                                                     # hoodie pocket + strings
        rr(ctx, -24, hip - 36, 48, 32, 10, mix(shirt, INK2, 0.14), 3, 1.5)
        for sx in (-9, 9):
            strip(ctx, [(sx, sh_y), (sx + 2 * math.sin(t * 7), sh_y + 34)], 4, CREAM, 0)
    elif look % 3 == 0:
        for q in range(2):
            ctx.rectangle(-44, sh_y + 26 + q * 28, 88, 11)
            ctx.set_source_rgba(*mix(shirt, WHT, 0.5), 0.9)
            ctx.fill()
    arm(1)
    # hair behind, head, hair front
    if style in (1, 4):
        cut(ctx, lambda c: (c.new_sub_path(), c.arc(0, head - 6, 56, PI, 0), c.line_to(54, head + 58), c.line_to(-54, head + 58), c.close_path()), hair, d, 1.5)
    if style == 2:
        for sd in (-1, 1):
            disc(ctx, sd * 50, head - 26 + 3 * math.sin(t * 8), 22, hair, d, 1.5)
    if style == 3:
        disc(ctx, 0, head - 12, 64, hair, d, 1.5)
    rr(ctx, -13, head + 34, 26, 30, 8, mix(skin, INK2, 0.12), 0, 0)
    disc(ctx, 0, head, 47, skin, d, 2)
    if style == 9:                                                    # beanie
        cut(ctx, lambda c: (c.new_sub_path(), c.arc(0, head - 10, 52, PI, 0), c.close_path()), MINT, 3, 2)
        rr(ctx, -56, head - 26, 112, 22, 10, mix(MINT, TEAL, 0.25), 4, 2)
        disc(ctx, 0, head - 68 + 2 * math.sin(t * 9), 15, CREAM, 3, 2)
    elif style != 5:
        cut(ctx, lambda c: (c.new_sub_path(), c.arc(0, head - 6, 50, PI * 1.02, PI * 1.98), c.curve_to(28, head - 30, -4, head - 20, -48, head - 8), c.close_path()), hair, 3, 1.5)
    else:                                                             # cap
        cut(ctx, lambda c: (c.new_sub_path(), c.arc(0, head - 12, 50, PI, 0), c.close_path()), r.choice(SHIRTS), 3, 2)
        rr(ctx, 0, head - 20, 76, 13, 6, INK2, 3, 1)
    # face
    blink = ((t + look * 0.71) % 3.1) < 0.1
    big_e = face in ("wow", "scared")
    for ex in (-17, 17):
        if blink:
            strip(ctx, [(ex - 6, head + 2), (ex + 6, head + 2)], 4, INK2, 0)
        elif big_e:
            disc(ctx, ex, head, 12, WHT, 0, 0)
            disc(ctx, ex + 2 * math.sin(t * 3), head + 1, 6, INK2, 0, 0)
        else:
            disc(ctx, ex, head + 1, 6, INK2, 0, 0)
    for sd in (-1, 1):
        disc(ctx, sd * 29, head + 15, 8, CORAL, 0, 0, 0.35)
    if face == "wow":
        disc(ctx, 0, head + 24, 9 + 1.5 * math.sin(t * 8), (0.50, 0.12, 0.14), 0, 0)
    elif face == "scared":
        strip(ctx, [(-14, head + 26), (-7, head + 20), (0, head + 26), (7, head + 20), (14, head + 26)], 4, INK2, 0)
    elif face == "meh":
        strip(ctx, [(-12, head + 23), (12, head + 23)], 4, INK2, 0)
    else:
        cut(ctx, lambda c: (c.new_sub_path(), c.arc(0, head + 14, 16, 0.1, PI - 0.1), c.close_path()), (0.50, 0.12, 0.14), 0, 0)
    ctx.restore()


def mini(ctx, x, y, s, look, up=0.0, rot=0.0):
    """Tiny person for big crowds (feet at x, y)."""
    r = random.Random(look * 31 + 7)
    sk, sh, ha = r.choice(SKINS), r.choice(SHIRTS), r.choice(HAIRS)
    ctx.save()
    ctx.translate(x, y)
    if rot:
        ctx.rotate(rot)
    ctx.scale(s / 10, s / 10)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(0.03, 0.05, 0.10, 0.25)
    ctx.arc(1.5, -13, 7, 0, TAU)
    ctx.fill()
    ctx.set_source_rgb(*INK2)
    ctx.set_line_width(3)
    for sd in (-1, 1):
        ctx.move_to(sd * 2, -8)
        ctx.line_to(sd * (2.4 + 1.8 * up), -0.5)
    ctx.stroke()
    ctx.set_source_rgb(*mix(sh, INK2, 0.12))
    ctx.set_line_width(2.8)
    for sd in (-1, 1):
        ctx.move_to(sd * 4, -17)
        ctx.line_to(sd * lerp(6.5, 8.5, up), lerp(-9, -27, up))
    ctx.stroke()
    ctx.set_source_rgb(*sh)
    ctx.move_to(-4.6, -19)
    ctx.line_to(4.6, -19)
    ctx.line_to(5.2, -7)
    ctx.line_to(-5.2, -7)
    ctx.close_path()
    ctx.fill()
    ctx.set_source_rgb(*ha)
    ctx.arc(0, -25, 5.6, 0, TAU)
    ctx.fill()
    ctx.set_source_rgb(*sk)
    ctx.arc(0, -23.6, 4.8, 0, TAU)
    ctx.fill()
    ctx.restore()


# ------------------------------------------------------------------------------------------------ the planet
CONT = (   # rough continents as (angle, distance, size, points)
    (-2.2, 0.55, 0.40, 11, 3), (-1.2, 0.62, 0.30, 9, 8), (0.1, 0.45, 0.42, 12, 5), (1.5, 0.66, 0.34, 10, 11), (2.7, 0.60, 0.28, 9, 14), (-0.4, 0.9, 0.2, 8, 21))


def globe(ctx, x, y, r, t, spin=0.0, face=None, d=22, look=(0, 0)):
    disc(ctx, x, y, r, SEA, d, 4)
    ctx.save()
    ctx.new_path()
    ctx.arc(x, y, r - 2, 0, TAU)
    ctx.clip()
    disc(ctx, x, y, r * 0.86, mix(SEA, MINT, 0.18), 0, 0)
    ctx.translate(x, y)
    ctx.rotate(spin)
    for g, dist, sz, n, sd in CONT:
        rnd = random.Random(sd)
        cx, cy = r * dist * math.cos(g), r * dist * math.sin(g)
        for k, col in ((1.0, LAND), (0.62, LEAF)):
            rnd.seed(sd)
            pts = []
            for i in range(n):
                q = r * sz * k * rnd.uniform(0.6, 1.1)
                pts.append((cx + q * math.cos(i * TAU / n), cy + q * math.sin(i * TAU / n)))

            def f(c, pts=pts):
                m = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(pts, pts[1:] + pts[:1])]
                c.move_to(*m[-1])
                for p, e in zip(pts, m):
                    c.curve_to(p[0], p[1], p[0], p[1], e[0], e[1])
                c.close_path()
            cut(ctx, f, col, r * 0.028, 2)
    ctx.restore()
    if face:
        e = r * 0.10
        for sd in (-1, 1):
            ex, ey = x + sd * r * 0.27, y - r * 0.06
            if (t % 2.7) < 0.1:
                strip(ctx, [(ex - e, ey), (ex + e, ey)], r * 0.035, INK2, 0)
            else:
                disc(ctx, ex, ey, e * (1.35 if face == "wow" else 1.1), WHT, 5, 0)
                disc(ctx, ex + e * 0.4 * look[0], ey + e * 0.4 * look[1], e * 0.6, INK2, 0, 0)
            disc(ctx, x + sd * r * 0.42, y + r * 0.13, r * 0.075, CORAL, 0, 0, 0.6)
        my = y + r * 0.2
        if face == "wow":
            disc(ctx, x, my + r * 0.04, r * 0.075, (0.45, 0.1, 0.14), 0, 0)
        elif face == "meh":
            strip(ctx, [(x - r * 0.13, my), (x + r * 0.13, my)], r * 0.035, INK2, 0)
        else:
            cut(ctx, lambda c: (c.new_sub_path(), c.arc(x, my - r * 0.05, r * 0.14, 0.1, PI - 0.1), c.close_path()), (0.45, 0.1, 0.14), 0, 0)


def arrow(ctx, x0, y0, x1, y1, w, col, d=8):
    g = math.atan2(y1 - y0, x1 - x0)
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 6:
        return
    hl = min(L * 0.6, w * 1.5)
    pts = [(0, -w * .4), (L - hl, -w * .4), (L - hl, -w), (L, 0), (L - hl, w), (L - hl, w * .4), (0, w * .4)]
    poly(ctx, [(x0 + a * math.cos(g) - b * math.sin(g), y0 + a * math.sin(g) + b * math.cos(g)) for a, b in pts], col, d)


def hop(u, a, b):
    """0..1..0 height of one jump between a and b."""
    q = (u - a) / (b - a)
    return 4 * q * (1 - q) if 0 < q < 1 else 0.0


def tree(ctx, x, y, s, t, col=LEAF):
    rr(ctx, x - 8 * s, y - 60 * s, 16 * s, 62 * s, 5 * s, (0.50, 0.34, 0.24), 5)
    w = 5 * math.sin(t * 2 + x)
    for k, (yy, ww) in enumerate(((-45, 62), (-90, 50), (-132, 36))):
        poly(ctx, [(x - ww * s, y + yy * s), (x + ww * s, y + yy * s), (x + w * s * (k + 1) * .4, y + (yy - 74) * s)], mix(col, TEAL, 0.12 * k), 7)


def house(ctx, x, y, s, wall, roof, t):
    rr(ctx, x - 60 * s, y - 95 * s, 120 * s, 97 * s, 4, wall, 9)
    poly(ctx, [(x - 78 * s, y - 88 * s), (x + 78 * s, y - 88 * s), (x, y - 160 * s)], roof, 9)
    rr(ctx, x - 14 * s, y - 50 * s, 30 * s, 52 * s, 4, PLUM, 3)
    for wx in (-44, 26):
        rr(ctx, x + wx * s, y - 76 * s, 24 * s, 24 * s, 3, MUST if math.sin(t * 2 + wx + x) > -0.4 else CREAM, 3)


# ------------------------------------------------------------------------------------------------ scenes
@scene
def sh2_hook(ctx, u, t, line):
    """You stand in a row of people from everywhere; everybody crouches and jumps; the camera flies out to the whole planet."""
    ky, kj, kp = cue(line, "human", 0.35), cue(line, "jump", 0.5), cue(line, "planet", 0.88)
    z = seg(u, kj + 0.17, kp + 0.02)
    bg(ctx, mix(MINT, NIGHT, z))
    if z < 1:
        for i, col in enumerate((mix(MINT, CREAM, 0.25), mix(MINT, CREAM, 0.5), mix(MINT, CREAM, 0.72))):
            disc(ctx, 800, 620, 640 - i * 170, col, 14, 3, 1 - z)
        paper_sun(ctx, 800, 620 + 300 * z, 105, t)
        for i, (cx, cy, s) in enumerate(((150, 660, 1.1), (610, 800, 0.8), (1000, 740, 1.0))):
            cloud(ctx, (cx - t * 42 * (1 + i * 0.3)) % 1400 - 160, cy - 700 * z, s)
        hills(ctx, 1080 + 900 * z, 60, mix(TEAL, MINT, 0.45), 1.0, t * 40)
        hills(ctx, 1190 + 900 * z, 46, mix(TEAL, MINT, 0.2), 4.0, t * 70)
    else:
        stars(ctx, t, 46, 3, H)
    if 0 < z < 1:
        ctx.save()
        ctx.push_group()
        stars(ctx, t, 46, 3, H)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(z)
        ctx.restore()
    e = z * z * (3 - 2 * z)
    R = math.exp(lerp(math.log(2400), math.log(300), e))
    s = math.exp(lerp(math.log(176), math.log(30), e))
    top = lerp(1385, 640, e)
    cy = top + R
    wob = 0 if u < kp else 0.10 * math.sin((u - kp) * 60)
    globe(ctx, W / 2 + wob * 160, cy, R, t, 0.35 + 0.25 * e + wob, "wow" if z > 0.9 else None, 20)
    cap = [(W / 2 + wob * 160 + R * q * math.sin(g), cy - R * q * math.cos(g)) for g, q in
           [(-0.62 + i * 0.062, 0.999) for i in range(21)] + [(0.62 - i * 0.124, 0.86 + 0.035 * math.sin(i * 2.1)) for i in range(11)]]
    poly(ctx, cap, LAND, 8, 3)                                         # the land you stand on
    poly(ctx, [(W / 2 + wob * 160 + (a - W / 2 - wob * 160) * 0.86, cy + (b - cy) * 0.965) for a, b in cap], LEAF, 6, 3)
    step = 0.098 + 0.055 * e
    n = min(20, int(PI / step))
    cr = seg(u, kj - 0.10, kj - 0.01) * (1 - seg(u, kj, kj + 0.03))
    for i in sorted(range(-n, n + 1), key=lambda q: -abs(q)):
        a = i * step
        x = W / 2 + R * math.sin(a)
        if not -160 < x < W + 160:
            continue
        near = seg(u, 0.03 + abs(i) * 0.05, 0.10 + abs(i) * 0.05)     # the others pop in next to you
        near = 1.0 if i == 0 else near
        if near <= 0:
            continue
        jj = hop(u, kj, kj + 0.24) if z < 0.95 else abs(math.sin(t * 6 + i)) * 0.5
        rr_ = R + jj * s * 1.9
        person(ctx, W / 2 + rr_ * math.sin(a) + wob * 160, cy - rr_ * math.cos(a), s * near, t, 0 if i == 0 else abs(i) * 2 + (i > 0),
               jump=min(1, jj * 1.6), crouch=cr, rot=a, face="wow" if jj > 0.2 or z > 0.5 else "smile",
               wave=1 if i == 0 and u < ky * 0.8 else 0, d=6 if s > 60 else 3)
    if z < 0.5:
        word(ctx, "WHAT IF", W / 2, 230, 150, CREAM, (1 - z * 2) * seg(u, -0.05, 0.05), -0.03, t=t, back=CORAL)
        word(ctx, "EVERYONE JUMPED?", W / 2, 420, 112, NIGHT, (1 - z * 2) * seg(u, 0.0, 0.12), 0.02, 940, t, back=MUST)
    q = pop(u, kp)
    if q > 0:
        word(ctx, "DOES IT MOVE?", W / 2, 320, 124, CREAM, q, -0.03, 960, t, back=CORAL)
    grain(ctx)


@scene
def sh2_spread(ctx, u, t, line):
    """People all around the globe; 3-2-1 on the globe; all jump; their pushes meet in the middle and cancel to zero."""
    k3, k2, k1 = cue(line, "three", 0.4), cue(line, "two", 0.47), cue(line, "one", 0.54)
    kj, kn, kc = cue(line, "jump", 0.6), cue(line, "nothing", 0.72), cue(line, "cancels", 0.9)
    bg(ctx, PLUM)
    for i in range(5):
        disc(ctx, W / 2, 860, 1050 - i * 130 + 14 * math.sin(t * 2 + i), mix(PLUM, CORAL, 0.10 + 0.11 * i), 16, 3)
    stars(ctx, t, 30, 9, H)
    x, y, R = W / 2, 860, 262
    face = "smile" if u < kj else "wow" if u < kn else "meh"
    globe(ctx, x, y, R, t, t * 0.22, None if u < kj and u > k3 - 0.02 else face, 24)
    n = 14
    cr = seg(u, kj - 0.05, kj - 0.01) * (1 - seg(u, kj, kj + 0.02))
    for i in range(n):
        a = i * TAU / n + t * 0.10
        walk = seg(u, 0.0 + i * 0.012, 0.13 + i * 0.012)              # they run out to their places
        aa = lerp(0.0 if i < n / 2 else TAU, i * TAU / n, walk) + t * 0.10
        jj = hop(u, kj, kn + 0.02)
        r2 = R + 6 + jj * 88
        person(ctx, x + r2 * math.sin(aa), y - r2 * math.cos(aa), 54, t, i, jump=min(1, jj * 1.7), crouch=cr, rot=aa,
               face="wow" if jj > 0.1 else "meh" if u > kn else "smile", walk=1 if walk < 1 else 0)
        if jj > 0.05 or (kn < u < kc + 0.05):                         # each push arrow points into the planet
            q = seg(u, kj, kj + 0.06)
            r0, r1 = R - 10, lerp(R - 20, 105, q)
            arrow(ctx, x + r0 * math.sin(a), y - r0 * math.cos(a), x + r1 * math.sin(a), y - r1 * math.cos(a), 20, MUST)
    for c, s, nx in ((k3, "3", k2), (k2, "2", k1), (k1, "1", kj)):
        if c - 0.01 <= u < nx - 0.005:
            word(ctx, s, x, y, 380, CREAM, seg(u, c - 0.012, c + 0.04), 0.06 * math.sin(t * 8), t=t)
    if u < k3:
        word(ctx, "SPREAD OUT!", W / 2, 260, 128, CREAM, pop(u, cue(line, "spread", 0.12)), -0.03, 940, t, back=TEAL)
    elif u < kn - 0.01:
        word(ctx, "JUMP!", W / 2, 260, 190, CREAM, pop(u, kj, 0.05), -0.04, 940, t, back=CORAL)
    else:
        word(ctx, "NOTHING.", W / 2, 260, 150, CREAM, pop(u, kn), 0, 940, t, back=INK2)
    q = pop(u, kc)
    if q > 0:                                                         # poof: zero
        for i in range(10):
            g = i * TAU / 10
            disc(ctx, x + 190 * q * math.cos(g), y + 190 * q * math.sin(g), 48 * (1 - q) + 4, CREAM, 4, 1, 1 - 0.7 * q)
        word(ctx, "ZERO PUSH", W / 2, 1450, 124, NIGHT, q, 0.02, 940, t, back=MUST)
    grain(ctx)


RI = [(0.00, 0.00), (0.62, -0.01), (0.64, 0.13), (0.73, 0.15), (0.76, 0.30), (0.70, 0.36), (0.80, 0.44), (0.97, 0.52), (1.00, 0.78),
      (0.90, 0.82), (0.80, 0.62), (0.70, 0.54), (0.62, 0.46), (0.60, 0.60), (0.63, 0.78), (0.60, 0.96), (0.42, 1.02), (0.16, 1.08),
      (-0.03, 1.10), (0.02, 0.84), (0.00, 0.40)]


def inside(px, py, pts):
    c = False
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        if (y0 > py) != (y1 > py) and px < (x1 - x0) * (py - y0) / (y1 - y0) + x0:
            c = not c
    return c


@scene
def sh2_pack(ctx, u, t, line):
    """A paper map: the crowd streams in from all sides until tiny Rhode Island is packed shoulder to shoulder."""
    kp, ks, kr = cue(line, "pack", 0.2), cue(line, "shoulder", 0.55), cue(line, "rhode", 0.9)
    bg(ctx, SEA)
    for i in range(12):                                               # sea strips drifting
        yy = 980 + i * 86
        ctx.set_source_rgba(*mix(SEA, WHT, 0.25), 0.55)
        for j in range(5):
            xx = (j * 290 + i * 130 + t * (30 + i * 3)) % 1500 - 200
            ctx.rectangle(xx, yy, 120, 9)
        ctx.fill()
    z = 1 + 0.10 * u
    ctx.save()
    ctx.translate(W / 2, 860)
    ctx.scale(z, z)
    ctx.translate(-W / 2, -860)
    poly(ctx, [(-100, -100), (1300, -100), (1300, 760), (1130, 900), (1010, 1010), (880, 1090), (820, 1330), (560, 1395), (210, 1440), (-100, 1480)],
         mix(LAND, CREAM, 0.35), 24)                                   # the neighbours
    lift = 10 + 34 * seg(u, 0.0, 0.14)
    x0, y0, sx, sy = 215, 500, 690, 800
    pts = [(x0 + a * sx, y0 + b * sy) for a, b in RI]
    poly(ctx, pts, CORAL, lift, 5)
    poly(ctx, [(x0 + (0.42 + (a - .42) * .94) * sx, y0 + (0.52 + (b - .52) * .96) * sy) for a, b in RI], MUST, 0, 3)
    # crowd: fixed places inside the state, each walks in from the nearest screen side
    rnd = random.Random(2)
    fill = lerp(0.12, 1.0, seg(u, kp - 0.1, ks + 0.12))
    row = 0
    for gy in range(27):
        for gx in range(19):
            px, py = 0.03 + gx * 0.054 + (gy % 2) * 0.027, 0.05 + gy * 0.040
            if not inside(px, py - 0.012, RI) or not inside(px, py, RI):
                rnd.random()
                continue
            row += 1
            o = rnd.random()
            k = seg(fill, o * 0.80, o * 0.80 + 0.2)
            X, Y = x0 + px * sx, y0 + py * sy
            g = math.atan2(py - 0.5, px - 0.45) + 0.3 * math.sin(row)
            hopy = 13 * abs(math.sin(t * 9 + row)) * (1 if k < 1 else 0.45)
            mini(ctx, X + 1000 * (1 - k) * math.cos(g), Y + 1000 * (1 - k) * math.sin(g) - hopy, 17.5, row, up=0.0 if k < 1 else 0.5 + 0.5 * math.sin(t * 6 + row))
    ctx.restore()
    n = 8.0 * seg(u, kp - 0.12, ks + 0.12)
    word(ctx, f"{n:.1f} BILLION", W / 2, 240, 140, CREAM, pop(u, 0.05), -0.02, 940, t, back=NIGHT)
    if u > ks - 0.02 and u < kr - 0.04:
        word(ctx, "SHOULDER TO SHOULDER", W / 2, 400, 74, NIGHT, pop(u, ks), 0.01, 940, t, back=CREAM)
    q = pop(u, kr, 0.05)
    word(ctx, "RHODE ISLAND", W / 2, 1495, 128, CREAM, q, -0.03, 960, t, back=CORAL)
    grain(ctx)


@scene
def sh2_air(ctx, u, t, line):
    """Rows of people to the horizon: 3..2..1 crouch, JUMP - then the whole crowd hangs in the air while a clock shows half a second."""
    kj, kh, kg = cue(line, "jump", 0.2), cue(line, "half", 0.45), cue(line, "hang", 0.8)
    q = seg(u, kj, kj + 0.12)
    up = q * (1 - 0.06 * math.sin(t * 2.2))                            # time stops at the top of the jump
    bg(ctx, ROSE)
    for i in range(4):
        disc(ctx, W / 2, 900, 900 - i * 190, mix(ROSE, MUST, 0.18 + 0.2 * i), 14, 3)
    for i in range(10):                                               # turning beams
        g = i * TAU / 10 + t * 0.12
        ctx.set_source_rgba(1, 1, 1, 0.13)
        ctx.move_to(W / 2, 900)
        ctx.line_to(W / 2 + 1700 * math.cos(g), 900 + 1700 * math.sin(g))
        ctx.line_to(W / 2 + 1700 * math.cos(g + .28), 900 + 1700 * math.sin(g + .28))
        ctx.fill()
    cloud(ctx, 210 - t * 16, 700, 0.9)
    cloud(ctx, 890 - t * 24, 620, 1.1)
    hills(ctx, 1010, 26, mix(LEAF, MINT, 0.5), 2.0, t * 14)
    hills(ctx, 1070, 18, LEAF, 5.0, t * 8)
    cr = seg(u, kj - 0.12, kj - 0.01) * (1 - q)
    for r in range(8):                                                # far rows first
        d = r / 7
        s = lerp(16, 58, d ** 1.35)
        y = lerp(1085, 1540, d ** 1.25)
        n = int(W / (s * 0.98)) + 3
        for i in range(n):
            x = (i - 0.7 + 0.5 * (r % 2)) * s * 0.98
            lk = r * 41 + i + 1
            h = up * s * (3.0 + 0.7 * math.sin(lk * 2.1)) + 3 * math.sin(t * 5 + lk)
            ctx.set_source_rgba(0.05, 0.15, 0.12, 0.28)
            ctx.save()
            ctx.translate(x, y)
            ctx.scale(1, 0.28)
            ctx.arc(0, 0, s * (0.62 - 0.2 * up), 0, TAU)
            ctx.restore()
            ctx.fill()
            mini(ctx, x, y - max(0, h) + cr * 0, s * 1.0, lk, up=max(0.1, q))
    ctx.rectangle(-10, 1650, W + 20, 300)
    ctx.set_source_rgb(*LEAF)
    hills(ctx, 1665, 14, mix(LEAF, TEAL, 0.25), 1.0, t * 5)
    person(ctx, W / 2, 1735 - 300 * up, 205, t, 0, jump=q, crouch=cr, face="wow" if q > 0.1 else "smile", rot=0.05 * math.sin(t * 1.8) * q, d=14)
    if u < kh - 0.02:
        word(ctx, "JUMP!", W / 2, 300, 250, CREAM, pop(u, kj, 0.05), -0.05, 960, t, back=CORAL)
    p = pop(u, kh)
    if p > 0:                                                         # stopwatch
        x, y, R = W / 2, 400, 210 * p
        rr(ctx, x - 26 * p, y - R - 46, 52 * p, 60, 10, INK2, 8)
        disc(ctx, x, y, R, NIGHT, 20, 5)
        disc(ctx, x, y, R * 0.84, CREAM, 6, 3)
        f = 0.5 * seg(u, kh, kg)
        ctx.move_to(x, y)
        ctx.arc(x, y, R * 0.78, -PI / 2, -PI / 2 + TAU * f)
        ctx.close_path()
        ctx.set_source_rgba(*CORAL, 0.9)
        ctx.fill()
        for i in range(12):
            g = i * TAU / 12
            strip(ctx, [(x + R * .7 * math.cos(g), y + R * .7 * math.sin(g)), (x + R * .77 * math.cos(g), y + R * .77 * math.sin(g))], 7, INK2, 0)
        word(ctx, f"{f:.1f} s", x, y + 8, 120 * p, INK2, 1, t=0)
    grain(ctx)


@scene
def sh2_atom(ctx, u, t, line):
    """The crowd kicks off, Earth sinks away from its dashed outline; a magnifying glass dives in: the step is smaller than one atom."""
    km, kl, ka = cue(line, "move", 0.4), cue(line, "less", 0.6), cue(line, "atom", 0.93)
    bg(ctx, NIGHT)
    for i in range(3):
        disc(ctx, 540, 900, 980 - i * 210, mix(NIGHT, TEAL, 0.25 + 0.22 * i), 16, 3)
    stars(ctx, t, 44, 12, H)
    x, y, R = W / 2, 1010, 330
    dn = 26 * seg(u, km - 0.02, km + 0.05)
    a = seg(u, kl - 0.04, kl + 0.08)
    ctx.save()
    zoom = 1 + 2.0 * a
    ctx.translate(x, lerp(0, 330, a))
    ctx.scale(zoom, zoom)
    ctx.translate(-x, -lerp(0, 680, a))
    globe(ctx, x, y + dn, R, t, 0.3 + 0.03 * math.sin(t * 3), ("smile" if u < km else "wow") if a < 1 else "wow", 22, (0, -1))
    ctx.set_dash([26, 20], -t * 30)
    ctx.set_line_width(7)
    ctx.set_source_rgba(*CREAM, 0.95 * seg(u, km - 0.02, km + 0.03))
    ctx.arc(x, y, R + 4, 0, TAU)
    ctx.stroke()
    ctx.set_dash([])
    for i in range(-3, 4):                                            # crowd in the air above the top
        g = i * 0.17
        h = 60 + 44 * math.sin(t * 2.4 + i * 0.5)
        person(ctx, x + (R + h) * math.sin(g), y - (R + h) * math.cos(g), 44, t, 0 if i == 0 else abs(i) * 2 + (i > 0) + 10, jump=1, face="wow", rot=g, d=4)
    ctx.restore()
    if u < kl - 0.03:
        word(ctx, "EARTH...", W / 2, 250, 120, CREAM, pop(u, 0.03), -0.02, 900, t)
        word(ctx, "MOVES!", W / 2, 420, 200, CREAM, pop(u, km, 0.05), -0.04, 960, t, back=CORAL)
        if u > km:
            arrow(ctx, 150, 860, 150, 860 + 190 * seg(u, km, km + 0.06) + 16 * math.sin(t * 8), 52, MUST)
            arrow(ctx, 930, 860, 930, 860 + 190 * seg(u, km, km + 0.06) + 16 * math.sin(t * 8), 52, MUST)
    if a > 0:                                                         # the magnifier
        mx, my, mr = W / 2, lerp(2300, 930, a), 420
        strip(ctx, [(mx + 300, my + 300), (mx + 560, my + 590)], 90, PLUM, 24)
        disc(ctx, mx, my, mr + 40, MUST, 34, 5)
        disc(ctx, mx, my, mr, CREAM, 0, 0)
        ctx.save()
        ctx.arc(mx, my, mr, 0, TAU)
        ctx.clip()
        b = seg(u, kl, kl + 0.12)
        ctx.set_source_rgb(*mix(CREAM, SEA, 0.16))
        ctx.paint()
        for i in range(-6, 7):                                        # squared paper
            strip(ctx, [(mx - mr, my + i * 80 + (t * 10) % 80), (mx + mr, my + i * 80 + (t * 10) % 80)], 2, mix(CREAM, SEA, 0.4), 0)
            strip(ctx, [(mx + i * 80, my - mr), (mx + i * 80, my + mr)], 2, mix(CREAM, SEA, 0.4), 0)
        ar = 235 * b
        for i in range(3):                                            # the atom
            ctx.save()
            ctx.translate(mx, my - 40)
            ctx.rotate(i * PI / 3 + 0.12 * math.sin(t))
            ctx.save()
            ctx.scale(1, 0.38)
            ctx.arc(0, 0, max(1, ar), 0, TAU)
            ctx.restore()
            ctx.set_line_width(9)
            ctx.set_source_rgb(*TEAL)
            ctx.stroke()
            g = t * 4.2 + i * 2.1
            disc(ctx, ar * math.cos(g), ar * 0.38 * math.sin(g), 20 * b, CORAL, 7)
            ctx.restore()
        for i in range(7):
            g = i * TAU / 6 + t
            q = 0 if i == 6 else 28 * b
            disc(ctx, mx + q * math.cos(g), my - 40 + q * math.sin(g), 25 * b, MUST if i % 2 else CORAL, 6)
        # width of the atom against Earth's step
        strip(ctx, [(mx - ar, my + 245), (mx + ar, my + 245)], 8, INK2, 0)
        for sd in (-1, 1):
            strip(ctx, [(mx + sd * ar, my + 222), (mx + sd * ar, my + 268)], 8, INK2, 0)
        st = 9 + 3 * math.sin(t * 6)
        rr(ctx, mx - st, my + 285, st * 2, 62, 3, CORAL, 6)
        ctx.restore()
        word(ctx, "EARTH'S STEP", W / 2, 1445, 84, NIGHT, pop(u, kl + 0.10), 0, 900, t, back=CREAM)
        word(ctx, "LESS THAN", W / 2, 195, 92, CREAM, pop(u, kl), -0.02, 900, t, back=NIGHT)
        word(ctx, "1 ATOM WIDE", W / 2, 360, 146, CREAM, pop(u, cue(line, "width", 0.7)), -0.02, 960, t, back=CORAL)
    grain(ctx)


@scene
def sh2_scale(ctx, u, t, line):
    """A see-saw: all of humanity on one side, Earth drops on the other side - the people are flung up. 10 trillion to 1."""
    kp, ko, kt = cue(line, "planet", 0.35), cue(line, "outweighs", 0.45), cue(line, "ten", 0.7)
    bg(ctx, mix(MUST, CREAM, 0.35))
    for i in range(9):
        g = i * TAU / 9 + t * 0.1
        poly(ctx, [(W / 2, 1000), (W / 2 + 1900 * math.cos(g), 1000 + 1900 * math.sin(g)), (W / 2 + 1900 * math.cos(g + .35), 1000 + 1900 * math.sin(g + .35))],
             mix(MUST, CREAM, 0.6), 0, 0)
    cloud(ctx, (260 + t * 30) % 1400 - 150, 560, 0.8, WHT)
    cloud(ctx, (960 + t * 22) % 1400 - 150, 700, 0.6, WHT)
    hills(ctx, 1480, 20, TEAL, 3.0, t * 20)
    fall = seg(u, kp - 0.10, ko)
    tl = lerp(0.20, -0.20, seg(u, ko - 0.015, ko + 0.035))
    if u > ko:
        tl += 0.05 * math.exp(-(u - ko) * 22) * math.sin((u - ko) * 90)
    cx, cy = W / 2, 1330
    sh = 14 * math.exp(-max(0, u - ko) * 18) * math.sin(t * 60) if u > ko else 0
    ctx.save()
    ctx.translate(sh, sh * 0.6)
    poly(ctx, [(cx - 110, 1500), (cx + 110, 1500), (cx, cy)], CORAL, 16)
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(tl)
    rr(ctx, -470, -26, 940, 44, 18, PLUM, 18)
    ctx.restore()
    # people on the right end (up/down with the board), later flung high
    fl = seg(u, ko, ko + 0.20)
    rx, ry = cx + 330 * math.cos(tl), cy + 330 * math.sin(tl) - 26
    rnd = random.Random(8)
    for i in range(34):
        gx, gy = i % 7, i // 7
        px, py = rx + (gx - 3) * 34 + (gy % 2) * 14, ry - gy * 30
        vx, vy = rnd.uniform(-190, 90), rnd.uniform(250, 600)
        dy = vy * fl * (1.0 - 0.06 * math.sin(t * 3 + i))
        mini(ctx, px + vx * fl, py - dy - 5 * abs(math.sin(t * 8 + i)) * (1 - fl), 21, i + 1, up=fl, rot=fl * (t * 2.2 + i) * (1 if i % 2 else -1) * 0.7)
    person(ctx, rx - 40 - 130 * fl, ry - 145 * (1 - fl) - 430 * fl + 24 * math.sin(t * 3) * fl, 66 + 44 * fl, t, 0, jump=max(0.2, fl), face="wow" if fl > 0 else "smile", rot=0.5 * math.sin(t * 2.6) * fl, d=8)
    # Earth drops on the left end
    R = 225
    lx, ly = cx - 300 * math.cos(tl), cy - 300 * math.sin(tl) - 24 - R
    globe(ctx, lx, lerp(-420, ly, fall ** 2), R, t, 0.3 * t, "smile", 24, (1, 0))
    if ko < u < ko + 0.2:
        q = (u - ko) / 0.2
        for i in range(12):
            g = PI + i * PI / 11
            disc(ctx, cx - 300 + (180 + 260 * q) * math.cos(g), 1480 + 150 * q * math.sin(g), 34 * (1 - q), CREAM, 5, 1, 1 - q)
    ctx.restore()
    if u < ko:
        word(ctx, "WHY SO LITTLE?", W / 2, 250, 118, CREAM, pop(u, 0.03), -0.02, 940, t, back=NIGHT)
    else:
        z = 13 * seg(u, ko + 0.02, kt + 0.14)
        s = "1" + "0" * int(z)
        s = ",".join([s[max(0, i - 3):i] for i in range(len(s), 0, -3)][::-1])
        word(ctx, s, W / 2, 240, 112, CREAM, 1, 0, 940, 0, back=NIGHT)
        word(ctx, "TIMES HEAVIER", W / 2, 390, 96, CREAM, pop(u, kt), -0.02, 940, t, back=CORAL)
    grain(ctx)


@scene
def sh2_land(ctx, u, t, line):
    """Everybody lands: the ground buckles in a paper wave, trees and houses hop, the roar rolls by; Earth slides back into its outline."""
    kl, kr, kb = cue(line, "land", 0.12), cue(line, "roar", 0.4), cue(line, "slides", 0.75)
    b = seg(u, kb - 0.06, kb + 0.02)
    bg(ctx, mix(CORAL, CREAM, 0.45))
    if b < 1:
        for i in range(4):
            disc(ctx, 540, 820, 860 - i * 170, mix(mix(CORAL, CREAM, 0.45), MUST, 0.2 + 0.18 * i), 14, 3)
        cloud(ctx, 880 - t * 34, 660, 0.9)
        cloud(ctx, 260 - t * 26, 760, 0.7)
        w = (u - kl) * 2600                                           # shock front
        am = 0 if u < kl else 1

        def gy(x, base, k):
            d = w - abs(x - 540) * k
            return base - (am * 95 * math.exp(-((d - 0) / 210) ** 2) + (am * 34 * math.sin(d * 0.02) * math.exp(-max(0, d) / 900) if d > 0 else 0))
        for base, k, col in ((1020, 0.6, mix(LEAF, MINT, 0.45)), (1190, 0.8, LEAF), (1370, 1.0, mix(LEAF, TEAL, 0.35))):
            pts = [(-60, H + 60)] + [(x, gy(x, base, k)) for x in range(-60, W + 80, 30)] + [(W + 60, H + 60)]
            poly(ctx, pts, col, 14, 3)
            if base == 1020:
                for i in range(8):
                    x = 40 + i * 145
                    tree(ctx, x, gy(x, base, k) + 6, 0.8, t * 3)
            elif base == 1190:
                for x, wl, rf in ((130, CREAM, CORAL), (380, MUST, PLUM), (720, ROSE, TEAL), (960, CREAM, PLUM)):
                    house(ctx, x, gy(x, base, k) + 8, 1.0, wl, rf, t)
            else:
                q = seg(u, kl - 0.10, kl)
                for i in range(11):
                    x = 15 + i * 105
                    person(ctx, x, gy(x, base, k) + 40 + 18 * (i % 2) - 420 * (1 - q * q), 74, t, 0 if i == 5 else i + 20, jump=1 - q,
                           crouch=0.9 * seg(u, kl - 0.02, kl) * (1 - seg(u, kl + 0.05, kl + 0.14)), face="wow", d=7)
        if u < kr - 0.03:
            word(ctx, "THUD!", W / 2, 330, 230, CREAM, pop(u, kl, 0.05), -0.05, 960, t, back=NIGHT)
        else:
            q = pop(u, kr - 0.02)
            for i, ch in enumerate("ROOOAR"):                         # letters roll like a wave
                yy = 340 + 60 * math.sin(t * 7 - i * 0.9)
                word(ctx, ch, 135 + i * 162, yy, 165, CREAM if i % 2 else MUST, q, 0.12 * math.sin(t * 7 - i), t=t, back=NIGHT if i % 2 else PLUM)
    if b > 0:
        ctx.save()
        ctx.push_group()
        bg(ctx, NIGHT)
        for i in range(3):
            disc(ctx, 540, 900, 980 - i * 210, mix(NIGHT, TEAL, 0.25 + 0.22 * i), 16, 3)
        stars(ctx, t, 44, 15, H)
        R, x, y = 340, W / 2, 900
        back = seg(u, kb, kb + 0.12)
        ctx.set_dash([26, 20], -t * 30)
        ctx.set_line_width(8)
        ctx.set_source_rgba(*CREAM, 0.95)
        ctx.arc(x, y, R + 8, 0, TAU)
        ctx.stroke()
        ctx.set_dash([])
        globe(ctx, x, y + 90 * (1 - back), R, t, 0.3 + 0.03 * math.sin(t * 4), "smile" if back > 0.8 else "wow", 22, (0, -1))
        for i in range(-3, 4):
            g = i * 0.21
            person(ctx, x + (R + 4) * math.sin(g), y + 90 * (1 - back) - (R + 4) * math.cos(g), 50, t, 0 if i == 0 else abs(i) * 2 + (i > 0) + 10, rot=g, arms=back, d=4)
        if back < 1:
            arrow(ctx, 110, 1130, 110, 1130 - 190 - 14 * math.sin(t * 8), 50, MUST)
            arrow(ctx, 970, 1130, 970, 1130 - 190 - 14 * math.sin(t * 8), 50, MUST)
        word(ctx, "EARTH SLIDES", W / 2, 260, 130, CREAM, pop(u, kb), -0.03, 940, t, back=TEAL)
        word(ctx, "RIGHT BACK!", W / 2, 1430, 130, NIGHT, pop(u, cue(line, "back", 0.92)), 0.02, 940, t, back=MUST)
        ctx.pop_group_to_source()
        ctx.rectangle(0, H * (1 - b), W, H)
        ctx.fill()
        ctx.restore()
    grain(ctx)


@scene
def sh2_concert(ctx, u, t, line):
    """Night stadium: the fans bounce, light beams sweep, the ground strip shakes; a seismograph draws the quake: 2.3."""
    kt, kg, kq = cue(line, "taylor", 0.25), cue(line, "shook", 0.5), cue(line, "magnitude", 0.75)
    bg(ctx, (0.16, 0.10, 0.24))
    stars(ctx, t, 30, 6, 600)
    # skyline with a tall tower
    for i in range(13):
        hh = 150 + 130 * abs(math.sin(i * 2.7))
        rr(ctx, -20 + i * 88, 860 - hh, 78, hh + 200, 4, (0.24, 0.18, 0.36), 8, 2)
        for j in range(int(hh // 44)):
            ctx.rectangle(-4 + i * 88 + 30 * (j % 2), 880 - hh + j * 40, 14, 16)
            ctx.set_source_rgba(*MUST, 0.8 if math.sin(t * 2 + i * 3 + j) > -0.3 else 0.25)
            ctx.fill()
    poly(ctx, [(840, 870), (872, 560), (888, 560), (920, 870)], (0.30, 0.24, 0.44), 8)
    rr(ctx, 800, 520, 160, 34, 17, CREAM, 8)
    poly(ctx, [(830, 520), (930, 520), (880, 440)], (0.30, 0.24, 0.44), 6)
    for i in range(6):                                                # beams from the stage
        g = -PI / 2 + (i - 2.5) * 0.24 + 0.16 * math.sin(t * 2.4 + i)
        col = (CORAL, MUST, MINT, ROSE, MUST, CORAL)[i]
        lg = cairo.LinearGradient(540, 930, 540 + 900 * math.cos(g), 930 + 900 * math.sin(g))
        lg.add_color_stop_rgba(0, *col, 0.75)
        lg.add_color_stop_rgba(1, *col, 0.05)
        ctx.set_source(lg)
        ctx.move_to(540 + (i - 2.5) * 90, 930)
        ctx.line_to(540 + (i - 2.5) * 90 + 1000 * math.cos(g - .08), 930 + 1000 * math.sin(g - .08))
        ctx.line_to(540 + (i - 2.5) * 90 + 1000 * math.cos(g + .08), 930 + 1000 * math.sin(g + .08))
        ctx.fill()
    amp = seg(u, kg - 0.02, kg + 0.05)
    ctx.save()
    ctx.translate(11 * amp * math.sin(t * 51), 8 * amp * math.cos(t * 43))
    # stage with speakers and a band (made-up musicians)
    rr(ctx, 170, 905, 740, 110, 12, PLUM, 16)
    for sx in (190, 800):
        rr(ctx, sx, 740, 90, 180, 10, INK2, 12)
        for q, yy in enumerate((785, 860)):
            disc(ctx, sx + 45, yy, 27 + 5 * abs(math.sin(t * 13)), mix(INK2, CREAM, 0.3), 4)
    for i, x in enumerate((360, 540, 720)):
        person(ctx, x, 915 - 26 * abs(math.sin(t * 6.5 + i)), 48, t, 61 + i, arms=0.8 if i == 1 else 0.35, d=5)
    # fans, seen from behind: rows of bouncing heads and arms
    for r in range(8):
        y0, s = 1060 + r * 78, 25 + r * 6
        for i in range(int(W / (s * 1.9)) + 3):
            lk = r * 37 + i + 3
            x = (i - 0.5 + 0.5 * (r % 2)) * s * 1.9
            j = abs(math.sin(t * 6.5 + (lk % 3) * 0.35))
            y = y0 - 34 * j
            rnd = random.Random(lk)
            sk, hr, st = rnd.choice(SKINS), rnd.choice(HAIRS), rnd.choice(SHIRTS)
            for sd in (-1, 1):
                strip(ctx, [(x + sd * s * .6, y + s), (x + sd * s * .95, y - s * 1.2 + 5 * math.sin(t * 9 + lk))], s * .36, sk, 4)
                if lk % 4 == 0 and sd > 0:
                    disc(ctx, x + sd * s * .95, y - s * 1.7, s * .3, mix(MUST, WHT, .4), 0, 0)      # glow light
            rr(ctx, x - s * .85, y + s * .55, s * 1.7, s * 3, s * .5, st, 6)
            disc(ctx, x, y, s * .68, hr, 5)
    ctx.restore()
    # seismograph strip
    y = 1455
    rr(ctx, 30, y - 118, W - 60, 236, 18, CREAM, 20, 4)
    for i in range(18):
        gx = 60 + (i * 56 - t * 150) % (W - 130)
        strip(ctx, [(gx, y - 104), (gx, y + 104)], 2, mix(CREAM, SEA, 0.4), 0)
    ctx.save()
    ctx.rectangle(44, y - 116, W - 250, 232)
    ctx.clip()
    ctx.set_line_width(7)
    ctx.set_source_rgb(*CORAL)
    d = max(0.5, line.get("_d", 6))
    for i in range(210):
        x = 44 + i * 4
        tt = t - (840 - i * 4) / 260
        a = 4 + 84 * seg(tt / d, kg - 0.02, kg + 0.05)
        ctx.line_to(x, y + a * math.sin(tt * 34) * (0.6 + 0.4 * math.sin(tt * 7.3)))
    ctx.stroke()
    ctx.restore()
    a = 4 + 84 * amp
    ny = y + a * math.sin(t * 34) * (0.6 + 0.4 * math.sin(t * 7.3))
    strip(ctx, [(1010, y - 60), (890, ny)], 12, INK2, 8)
    disc(ctx, 1010, y - 60, 22, INK2, 6)
    if u < kq - 0.02:
        word(ctx, "ONE CONCERT", W / 2, 220, 120, CREAM, pop(u, kt), -0.02, 940, t, back=CORAL)
        word(ctx, "SEATTLE", W / 2, 370, 110, NIGHT, pop(u, cue(line, "seattle", 0.45)), 0.02, 940, t, back=MINT)
    else:
        word(ctx, "MAGNITUDE", W / 2, 205, 92, CREAM, pop(u, kq), -0.02, 940, t, back=CORAL)
        word(ctx, "2.3", W / 2, 400, 190, CREAM, pop(u, cue(line, "two", 0.85), 0.05), -0.04, 940, t, back=NIGHT)
    grain(ctx)


def car(ctx, x, y, s, col, t, seed, hero=False):
    b = 3 * math.sin(t * 15 + seed)
    ctx.save()
    ctx.translate(x, y + b)
    ctx.scale(s, s)
    cut(ctx, lambda c: (c.move_to(-78, -62), c.line_to(-52, -122), c.line_to(44, -122), c.line_to(80, -62), c.close_path()), mix(col, WHT, 0.12), 8)
    cut(ctx, lambda c: (c.move_to(-60, -66), c.line_to(-43, -110), c.line_to(-6, -110), c.line_to(-6, -66), c.close_path()), mix(SEA, WHT, 0.65), 0, 2)
    cut(ctx, lambda c: (c.move_to(4, -66), c.line_to(4, -110), c.line_to(37, -110), c.line_to(62, -66), c.close_path()), mix(SEA, WHT, 0.65), 0, 2)
    rnd = random.Random(seed)
    if hero:
        disc(ctx, 26, -84, 18, SKINS[0], 0, 1)
        cut(ctx, lambda c: (c.new_sub_path(), c.arc(26, -88, 19, PI, 0), c.close_path()), MINT, 0, 1)
        disc(ctx, 33, -84, 3.5, INK2, 0, 0)
    else:
        disc(ctx, 26, -82, 16, rnd.choice(SKINS), 0, 1)
        cut(ctx, lambda c: (c.new_sub_path(), c.arc(26, -86, 17, PI, 0), c.close_path()), rnd.choice(HAIRS), 0, 1)
        disc(ctx, -28, -80, 15, rnd.choice(SKINS), 0, 1)
    rr(ctx, -115, -70, 232, 58, 20, col, 9)
    disc(ctx, 106, -46, 9, mix(MUST, WHT, 0.5), 0, 0)
    rr(ctx, -116, -54, 12, 20, 4, (0.85, 0.12, 0.12) if math.sin(t * 5 + seed) > 0 else CORAL, 0, 0)
    for wx in (-66, 66):
        disc(ctx, wx, -10 - b, 26, INK2, 6, 1)
        disc(ctx, wx, -10 - b, 11, CREAM, 0, 0)
    ctx.restore()


@scene
def sh2_jam(ctx, u, t, line):
    """'The scariest part?' - thunder-dark, your scared face; lights on: a paper highway packed with honking cars to the horizon."""
    kh, k8, ks, kj = cue(line, "getting", 0.2), cue(line, "eight", 0.4), cue(line, "people", 0.65), cue(line, "traffic", 0.92)
    lit = seg(u, kh - 0.03, kh + 0.04)
    if lit < 1:
        bg(ctx, (0.13, 0.11, 0.22))
        for i in range(4):
            disc(ctx, 540, 900, 900 - i * 180, mix((0.13, 0.11, 0.22), PLUM, 0.25 * i), 16, 3)
        for sd in (-1, 1):                                            # paper bats
            for i in range(3):
                bx, by = 540 + sd * (250 + 90 * i + 40 * math.sin(t * 3 + i)), 620 + i * 130 + 30 * math.sin(t * 4 + i)
                f = 34 * math.sin(t * 16 + i)
                poly(ctx, [(bx, by), (bx - 34, by - 22 + f), (bx - 74, by + f), (bx - 40, by + 14), (bx, by + 26), (bx + 40, by + 14), (bx + 74, by + f), (bx + 34, by - 22 + f)], INK2, 10)
        person(ctx, 540, 1690, 330, t, 0, face="scared", rot=0.012 * math.sin(t * 40), d=16)
        word(ctx, "SCARIEST PART?", W / 2, 270, 122, CREAM, pop(u, 0.03), -0.03, 940, t, back=CORAL)
    if lit > 0:
        ctx.save()
        ctx.rectangle(0, H * (1 - lit) / 2, W, H * lit)
        ctx.clip()
        bg(ctx, mix(SEA, CREAM, 0.55))
        paper_sun(ctx, 190, 610, 70, t)
        cloud(ctx, (760 - t * 30) % 1400 - 140, 600, 0.9, WHT)
        hills(ctx, 760, 44, mix(LEAF, MINT, 0.6), 2.0, t * 12)
        hills(ctx, 860, 30, LEAF, 5.0, t * 20)
        lanes = ((925, 0.40), (1030, 0.55), (1160, 0.74), (1320, 0.98), (1520, 1.28))
        for r, (y, s) in enumerate(lanes):
            rr(ctx, -40, y - 26 * s, W + 80, 120 * s, 6, mix(INK2, TEAL, 0.25), 6, 2)
            for i in range(14):
                ctx.rectangle((i * 150 * s - t * 14 * s) % (W + 200) - 100, y + 62 * s, 74 * s, 8 * s)
            ctx.set_source_rgba(*CREAM, 0.75)
            ctx.fill()
            gap = 262 * s
            inch = 26 * s * (math.floor(t * 1.4 + r * .37) + seg((t * 1.4 + r * .37) % 1, 0, 0.35))     # stop and go
            n = int(W / gap) + 3
            arr = seg(u, kh - 0.02 + 0.03 * r, k8 + 0.03 * r)
            for i in range(n):
                sd = r * 50 + (i - int(inch // gap)) % n
                x = -gap + i * gap + inch % gap - (1 - arr) * (W + 300)
                hero = r == 4 and i == 2
                car(ctx, x, y + 30 * s, s, (0.96, 0.52, 0.20) if hero else SHIRTS[(sd * 5 + r) % 9], t, sd, hero)
        for i, (bx, by, s) in enumerate(((210, 1000, 54), (800, 1090, 62), (330, 1235, 70), (850, 1290, 76))):
            q = max(0.0, math.sin(t * 4.2 + i * 1.7))
            if u > k8 and q > 0.25:
                word(ctx, "BEEP!", bx, by - 40, s, NIGHT, min(1, (q - .25) * 3), -0.06 + 0.04 * i, t=t, back=CREAM)
        q = pop(u, ks)
        if q > 0 and u < kj - 0.03:                                    # road sign
            word(ctx, "HOME: 7,000 MILES", W / 2, 430, 84, CREAM, q, 0.01 * math.sin(t * 4), 940, t, back=LEAF)
        if u < kj - 0.03:
            word(ctx, "GETTING HOME", W / 2, 240, 126, CREAM, pop(u, kh), -0.02, 940, t, back=NIGHT)
        else:
            word(ctx, "GIANT", W / 2, 225, 130, CREAM, pop(u, kj - 0.02, 0.05), -0.03, 940, t, back=NIGHT)
            word(ctx, "TRAFFIC JAM", W / 2, 400, 150, CREAM, pop(u, kj, 0.05), 0.02, 960, t, back=CORAL)
        ctx.restore()
    grain(ctx)


@scene
def sh2_end(ctx, u, t, line):
    """You and your friends jump on top of the smiling planet; the question on a big card; subscribe gets its tap."""
    bg(ctx, TEAL)
    for i in range(5):
        disc(ctx, W / 2, 1100, 1150 - i * 170 + 16 * math.sin(t * 2.4 + i), mix(TEAL, MINT, 0.14 + 0.16 * i), 16, 3)
    rnd = random.Random(4)
    for i in range(46):                                               # confetti
        x, sp = rnd.uniform(0, W), rnd.uniform(120, 260)
        y = (rnd.uniform(0, H) + t * sp) % (H + 60) - 30
        ctx.save()
        ctx.translate(x + 24 * math.sin(t * 2 + i), y)
        ctx.rotate(t * 3 + i)
        ctx.scale(1, abs(math.cos(t * 5 + i)) + 0.15)
        rr(ctx, -11, -7, 22, 14, 2, SHIRTS[i % 9], 3, 0)
        ctx.restore()
    x, y, R = W / 2, 1700, 480
    globe(ctx, x, y, R, t, 0.4 * math.sin(t * 0.7), None, 24)
    for i in (-2, 2, -1, 1, 0):
        g = i * 0.30
        j = abs(math.sin(t * 4.4 + abs(i) * 0.5))
        r2 = R + 130 * j
        person(ctx, x + r2 * math.sin(g), y - r2 * math.cos(g), 86 if i else 118, t, 0 if i == 0 else (31, 38, 44, 52)[(i + 2) if i < 0 else i + 1], jump=min(1, j * 1.3), rot=g, face="smile", d=9)
    k = pop(u, cue(line, "would", 0.05), 0.08)
    word(ctx, "WOULD YOU", W / 2, 240, 140, CREAM, k, -0.03, 940, t, back=CORAL)
    word(ctx, "JUMP WITH US?", W / 2, 420, 124, NIGHT, seg(u, 0.05, 0.2), 0.02, 940, t, back=MUST)
    word(ctx, "COMMENT BELOW", W / 2, 590, 80, NIGHT, pop(u, cue(line, "comments", 0.5)), 0.015 * math.sin(t * 7), 940, t, back=CREAM)
    kb = cue(line, "subscribe", 0.72)
    if u > kb - 0.04:
        ctx.save()
        ctx.translate(W / 2, 1420)
        ctx.scale(1.6, 1.6)
        subscribe_button(ctx, 0, 0, seg(u, kb - 0.04, 1.0))
        ctx.restore()
    grain(ctx)


@scene
def thumb_sh2(ctx, th):
    """Cover: you and the crowd in the air above the worried planet."""
    bg(ctx, TEAL)
    for i in range(5):
        disc(ctx, W / 2, 1000, 1150 - i * 170, mix(TEAL, MINT, 0.14 + 0.16 * i), 16, 3)
    globe(ctx, W / 2, 1560, 500, 1.0, 0.3, "wow", 26, (0, -1))
    for i in (-2, 2, -1, 1, 0):
        g = i * 0.29
        r2 = 610 + (50 if i % 2 else 0)
        person(ctx, W / 2 + r2 * math.sin(g), 1560 - r2 * math.cos(g), 84 if i else 128, 1.0, 0 if i == 0 else i + 40, jump=1, rot=g, face="wow" if i == 0 else "smile", d=9)
    word(ctx, "WHAT IF", W / 2, 230, 170, CREAM, 1, -0.03, 940, 1, back=CORAL)
    word(ctx, "EVERYONE JUMPED?", W / 2, 430, 120, NIGHT, 1, 0.02, 960, 1, back=MUST)
    grain(ctx)
