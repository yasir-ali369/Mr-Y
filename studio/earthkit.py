"""Earth drawing kit for video 002 (What If Earth Stopped Spinning?).
Own look, different from the space videos: clean flat "paper-map" style with thick navy outlines,
ocean teal / land green / sand palette, real continent shapes on a true orthographic globe,
ground scenes with skies, hills, towns, trees and little townsfolk. All our own vector animation."""
import math
import random

import cairocffi as cairo

from .draw import FONT, W, H, _chk, _rr, lerp, seg

INK = (0.07, 0.17, 0.27)          # navy outline
SEA = (0.13, 0.55, 0.72)
SEA_D = (0.06, 0.33, 0.52)
LAND = (0.42, 0.72, 0.36)
LAND_D = (0.25, 0.52, 0.27)
SAND = (0.93, 0.80, 0.52)
ICE = (0.93, 0.97, 1.0)
SKY_T = (0.38, 0.70, 0.95)
SKY_B = (0.80, 0.92, 0.98)
SUNY = (1.0, 0.82, 0.25)
MINT = (0.45, 0.95, 0.75)
CORAL = (1.0, 0.45, 0.38)
LEMON = (1.0, 0.92, 0.35)
PAPER = (0.98, 0.96, 0.90)

# coarse continent outlines (lon, lat)
CONT = {
    "namerica": [(-168, 66), (-150, 71), (-125, 70), (-95, 72), (-80, 64), (-64, 60), (-56, 52), (-66, 45),
                 (-70, 42), (-76, 35), (-81, 30), (-80, 25), (-84, 30), (-90, 29), (-97, 27), (-97, 21),
                 (-92, 18), (-87, 21), (-88, 15), (-83, 10), (-78, 8), (-82, 8), (-86, 12), (-92, 15),
                 (-105, 20), (-110, 24), (-115, 30), (-117, 33), (-121, 36), (-124, 41), (-124, 48),
                 (-132, 55), (-142, 60), (-152, 59), (-158, 56), (-165, 60)],
    "samerica": [(-78, 8), (-72, 12), (-62, 10), (-52, 4), (-48, -1), (-36, -5), (-39, -15), (-41, -22),
                 (-48, -26), (-53, -34), (-58, -38), (-65, -42), (-66, -48), (-69, -52), (-73, -52),
                 (-74, -44), (-72, -32), (-71, -18), (-76, -14), (-81, -6), (-80, 0), (-77, 4)],
    "eurasia": [(-9, 37), (-9, 43), (-2, 44), (-4, 48), (2, 51), (8, 54), (9, 57), (6, 59), (5, 62), (14, 67),
                (22, 70), (32, 70), (42, 67), (55, 69), (70, 73), (90, 76), (105, 78), (120, 73), (140, 72),
                (160, 70), (180, 68), (178, 64), (162, 60), (156, 51), (142, 54), (138, 46), (130, 42),
                (127, 38), (121, 40), (122, 31), (119, 25), (110, 21), (108, 16), (105, 9), (101, 13),
                (99, 9), (103, 2), (98, 8), (97, 16), (92, 22), (87, 21), (80, 15), (77, 8), (73, 17),
                (70, 22), (66, 25), (57, 25), (56, 22), (52, 16), (45, 13), (43, 15), (39, 22), (34, 28),
                (35, 32), (36, 36), (30, 37), (26, 39), (24, 37), (21, 39), (19, 42), (16, 40), (18, 45),
                (12, 45), (16, 38), (12, 41), (8, 44), (3, 43), (-1, 37), (-5, 36)],
    "africa": [(-17, 21), (-13, 28), (-8, 34), (-1, 36), (10, 37), (11, 33), (20, 31), (32, 31), (34, 28),
               (37, 22), (39, 16), (43, 12), (51, 12), (48, 5), (41, -2), (40, -10), (40, -16), (35, -22),
               (33, -28), (27, -34), (20, -35), (18, -32), (15, -26), (12, -18), (13, -10), (9, -1),
               (9, 4), (5, 5), (-4, 5), (-8, 4), (-12, 8), (-16, 12)],
    "australia": [(114, -22), (122, -18), (130, -12), (136, -12), (137, -16), (141, -12), (143, -14),
                  (146, -19), (153, -26), (151, -34), (145, -38), (140, -38), (136, -35), (131, -31),
                  (124, -33), (116, -35), (113, -26)],
    "greenland": [(-55, 60), (-43, 60), (-35, 66), (-22, 70), (-19, 77), (-25, 82), (-45, 83), (-62, 81),
                  (-72, 78), (-58, 75), (-54, 70), (-50, 64)],
    "antarctica": [(lon, -70 - 6 * math.sin(math.radians(lon * 2))) for lon in range(-180, 181, 15)],
    "madagascar": [(44, -13), (50, -15), (49, -22), (45, -25), (43, -21)],
    "japan": [(130, 31), (135, 34), (140, 36), (142, 40), (141, 43), (140, 41), (136, 36), (131, 34)],
    "uk": [(-5, 50), (1, 51), (0, 53), (-2, 56), (-5, 58), (-6, 55), (-3, 54), (-5, 52)],
    "indonesia": [(95, 5), (105, -6), (115, -8), (120, -9), (110, -3), (104, 1)],
}


def font(ctx, size, bold=True):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)


# ---------------------------------------------------------------- globe
def _proj(lon, lat, lon0, lat0):
    la, lo = math.radians(lat), math.radians(lon - lon0)
    p0 = math.radians(lat0)
    x = math.cos(la) * math.sin(lo)
    y = math.cos(p0) * math.sin(la) - math.sin(p0) * math.cos(la) * math.cos(lo)
    z = math.sin(p0) * math.sin(la) + math.cos(p0) * math.cos(la) * math.cos(lo)
    return x, -y, z


def globe(ctx, x, y, r, lon0=0.0, lat0=18.0, tilt=0.0, night=None, alpha=1.0, outline=True,
          drain=0.0, grid=False, equator=False, axis=False, sea=SEA, land=LAND, glow=True):
    """True orthographic globe with continents. lon0 = which longitude faces us (spin it by changing lon0).
    night = angle (radians, screen) of the dark half, None = no night side.
    drain 0..1 = oceans flow to the poles: a land belt rises around the equator, two polar oceans."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(tilt)
    if glow:
        rg = cairo.RadialGradient(0, 0, r * 0.95, 0, 0, r * 1.25)
        rg.add_color_stop_rgba(0, 0.5, 0.85, 1.0, 0.35 * alpha)
        rg.add_color_stop_rgba(1, 0.5, 0.85, 1.0, 0)
        ctx.set_source(rg)
        ctx.arc(0, 0, r * 1.25, 0, 2 * math.pi)
        ctx.fill()
    ctx.push_group()
    g = cairo.RadialGradient(-r * 0.35, -r * 0.4, r * 0.1, 0, 0, r)
    g.add_color_stop_rgb(0, *[min(1, c * 1.35) for c in sea])
    g.add_color_stop_rgb(1, *[c * 0.7 for c in sea])
    ctx.set_source(g)
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.fill_preserve()
    ctx.clip()
    def strips(lims, col, a):
        """fill, per 4-degree longitude strip, the latitude ranges given by lims(lon) -> [(lat0, lat1), ...]"""
        ctx.push_group()
        ctx.set_source_rgb(*col)
        ctx.set_line_width(1.2)
        st = 4
        for lo in range(-180, 180, st):
            for (a0, a1), (b0, b1) in zip(lims(lo), lims(lo + st)):
                pts = []
                n = 8
                for k in range(n + 1):
                    pts.append(_proj(lo, a0 + (a1 - a0) * k / n, lon0, lat0))
                for k in range(n, -1, -1):
                    pts.append(_proj(lo + st, b0 + (b1 - b0) * k / n, lon0, lat0))
                if max(q[2] for q in pts) < 0:
                    continue
                for m, (px, py, pz) in enumerate(pts):
                    if pz < 0:
                        nn = math.hypot(px, py) or 1
                        px, py = px / nn, py / nn
                    (ctx.move_to if m == 0 else ctx.line_to)(px * r, py * r)
                ctx.close_path()
                ctx.fill_preserve()
                ctx.stroke()
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(a)

    def wob(lo):
        return 4 * math.sin(math.radians(lo * 3)) + 3 * math.sin(math.radians(lo * 7 + 40))
    if drain > 0:                                   # new land belt rises where the equator sea was
        strips(lambda lo: [(-(36 + wob(lo)) * drain, (40 + wob(lo)) * drain)], SAND, min(1, drain * 1.4))
    for name, pts in CONT.items():
        P = [_proj(lo, la, lon0, lat0) for lo, la in pts]
        if all(p[2] < 0 for p in P):
            continue
        ctx.new_path()
        for i, (px, py, pz) in enumerate(P):
            if pz < 0:                              # push hidden points to the limb
                n = math.hypot(px, py) or 1
                px, py = px / n, py / n
            (ctx.move_to if i == 0 else ctx.line_to)(px * r, py * r)
        ctx.close_path()
        ctx.set_source_rgb(*(ICE if name in ("antarctica", "greenland") else land))
        ctx.fill_preserve()
        ctx.set_source_rgba(*INK, 0.55)
        ctx.set_line_width(max(1.0, r * 0.008))
        ctx.stroke()
    if drain > 0:                                   # polar oceans swallow the high-latitude land
        strips(lambda lo: [(90 - (40 - wob(lo)) * drain, 90), (-90, -90 + (42 - wob(lo)) * drain)], sea, min(0.92, drain))
    if grid or equator:
        lats = range(-60, 61, 30) if grid else [0]
        for la in lats:
            ctx.new_path()
            first = True
            for lo in range(-180, 181, 5):
                px, py, pz = _proj(lo, la, lon0, lat0)
                if pz < 0:
                    first = True
                    continue
                (ctx.move_to if first else ctx.line_to)(px * r, py * r)
                first = False
            ctx.set_source_rgba(*((1, 0.85, 0.3) if la == 0 else (1, 1, 1)), 0.9 if la == 0 else 0.25)
            ctx.set_line_width(max(1.5, r * (0.018 if la == 0 else 0.006)))
            if la == 0:
                ctx.set_dash([r * 0.06, r * 0.04])
            ctx.stroke()
            ctx.set_dash([])
    # soft shading + optional night half
    sh = cairo.RadialGradient(-r * 0.3, -r * 0.35, r * 0.2, 0, 0, r * 1.05)
    sh.add_color_stop_rgba(0, 1, 1, 1, 0.12)
    sh.add_color_stop_rgba(0.6, 0, 0, 0, 0)
    sh.add_color_stop_rgba(1, 0, 0.02, 0.08, 0.35)
    ctx.set_source(sh)
    ctx.paint()
    if night is not None:
        ctx.save()
        ctx.rotate(night)
        ng = cairo.LinearGradient(-r * 0.08, 0, r * 0.12, 0)
        ng.add_color_stop_rgba(0, 0.01, 0.03, 0.12, 0)
        ng.add_color_stop_rgba(1, 0.01, 0.03, 0.12, 0.72)
        ctx.set_source(ng)
        ctx.rectangle(-r * 0.08, -r * 1.2, r * 2.4, r * 2.4)
        ctx.fill()
        ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    if outline:
        ctx.set_source_rgba(*INK, alpha)
        ctx.set_line_width(max(2, r * 0.025))
        ctx.arc(0, 0, r, 0, 2 * math.pi)
        ctx.stroke()
    if axis:
        ctx.set_source_rgba(1, 1, 1, 0.8 * alpha)
        ctx.set_line_width(max(2, r * 0.015))
        ctx.set_dash([r * 0.05, r * 0.04])
        ctx.move_to(0, -r * 1.3)
        ctx.line_to(0, r * 1.3)
        ctx.stroke()
        ctx.set_dash([])
    ctx.restore()


def latlon_xy(x, y, r, lon, lat, lon0=0.0, lat0=18.0, tilt=0.0):
    px, py, pz = _proj(lon, lat, lon0, lat0)
    c, s = math.cos(tilt), math.sin(tilt)
    return x + (px * c - py * s) * r, y + (px * s + py * c) * r, pz


def flat_map(ctx, x, y, w, h, drain=0.0, alpha=1.0, flood=None):
    """Equirectangular paper map of the world. drain 0..1 = oceans move to the poles (sand belt rises,
    land near the poles floods)."""
    ctx.save()
    ctx.push_group()
    _rr(ctx, x - 14, y - 14, w + 28, h + 28, 22)
    ctx.set_source_rgb(*PAPER)
    ctx.fill()
    ctx.rectangle(x, y, w, h)
    ctx.set_source_rgb(*SEA)
    ctx.fill()

    def mp(lo, la):
        return x + (lo + 180) / 360 * w, y + (90 - la) / 180 * h
    ctx.rectangle(x, y, w, h)
    ctx.clip()
    if drain > 0:
        ctx.new_path()
        for i, lo in enumerate(range(-180, 181, 4)):
            wob = 4 * math.sin(math.radians(lo * 3)) + 3 * math.sin(math.radians(lo * 7 + 40))
            (ctx.move_to if i == 0 else ctx.line_to)(*mp(lo, (40 + wob) * drain))
        for lo in range(180, -181, -4):
            wob = 4 * math.sin(math.radians(lo * 3)) + 3 * math.sin(math.radians(lo * 7 + 40))
            ctx.line_to(*mp(lo, -(36 + wob) * drain))
        ctx.close_path()
        ctx.set_source_rgba(*SAND, min(1, drain * 1.3))
        ctx.fill()
    for name, pts in CONT.items():
        if name == "antarctica":
            pts = [(-180, -68)] + pts + [(180, -90), (-180, -90)]
        ctx.new_path()
        for i, (lo, la) in enumerate(pts):
            (ctx.move_to if i == 0 else ctx.line_to)(*mp(lo, la))
        ctx.close_path()
        col = ICE if name in ("antarctica", "greenland") else LAND
        ctx.set_source_rgb(*col)
        ctx.fill_preserve()
        ctx.set_source_rgba(*INK, 0.6)
        ctx.set_line_width(2)
        ctx.stroke()
    if drain > 0:                                   # polar floods: wavy sea bands creep in from both poles
        for sgn in (1, -1):
            ctx.new_path()
            ctx.move_to(*mp(-180, 90 * sgn))
            for lo in range(-180, 181, 4):
                wob = 3 * math.sin(math.radians(lo * 4 + 20 * sgn))
                ctx.line_to(*mp(lo, sgn * (90 - (40 - wob) * drain)))
            ctx.line_to(*mp(180, 90 * sgn))
            ctx.close_path()
            ctx.set_source_rgba(*SEA, min(0.9, drain))
            ctx.fill()
    ctx.reset_clip()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(5)
    ctx.rectangle(x, y, w, h)
    ctx.stroke()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()
    return mp


# ---------------------------------------------------------------- ground scenes
def sky(ctx, top=SKY_T, bot=SKY_B, y0=0, y1=H):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *top)
    g.add_color_stop_rgb(1, *bot)
    ctx.set_source(g)
    ctx.rectangle(0, y0, W, y1 - y0)
    ctx.fill()


def hills(ctx, y, col, amp=40, freq=1.0, phase=0.0, y_bottom=H):
    ctx.new_path()
    ctx.move_to(0, y_bottom)
    for xx in range(0, W + 41, 40):
        ctx.line_to(xx, y - amp * math.sin(xx / 300 * freq + phase) - amp * 0.5 * math.sin(xx / 120 * freq + phase * 2))
    ctx.line_to(W, y_bottom)
    ctx.close_path()
    ctx.set_source_rgb(*col)
    ctx.fill_preserve()
    ctx.set_source_rgba(*INK, 0.35)
    ctx.set_line_width(3)
    ctx.stroke()


def cloud(ctx, x, y, s, alpha=1.0, col=(1, 1, 1)):
    ctx.save()
    ctx.set_source_rgba(*col, alpha)
    for dx, dy, rr in ((-0.6, 0.1, 0.45), (-0.1, -0.15, 0.6), (0.5, 0.05, 0.5), (0.1, 0.25, 0.45)):
        ctx.arc(x + dx * s, y + dy * s, rr * s, 0, 2 * math.pi)
        ctx.fill()
    ctx.restore()


def tree(ctx, x, y, s, bend=0.0, alpha=1.0, col=LAND, rot=0.0):
    """bend: wind lean (radians), rot: whole tree rotation (uprooted)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(0.45, 0.3, 0.18, alpha)
    ctx.set_line_width(s * 0.16)
    tx, ty = math.sin(bend) * s * 0.9, -math.cos(bend) * s * 0.9
    ctx.move_to(0, 0)
    ctx.curve_to(0, -s * 0.4, tx * 0.4, ty * 0.8, tx, ty)
    ctx.stroke()
    for dx, dy, rr in ((0, -0.25, 0.45), (-0.3, 0.05, 0.35), (0.3, 0.05, 0.35)):
        ctx.arc(tx + dx * s + math.sin(bend) * s * 0.2 * (dy + 0.3), ty + dy * s, rr * s, 0, 2 * math.pi)
        ctx.set_source_rgba(*col, alpha)
        ctx.fill_preserve()
        ctx.set_source_rgba(*INK, 0.45 * alpha)
        ctx.set_line_width(2.5)
        ctx.stroke()
    ctx.restore()


def house(ctx, x, y, s, col=(0.95, 0.55, 0.4), rot=0.0, alpha=1.0, roof=(0.62, 0.25, 0.22)):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.set_line_width(3)
    ctx.rectangle(-s * 0.5, -s * 0.7, s, s * 0.7)
    ctx.set_source_rgba(*col, alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(*INK, alpha)
    ctx.stroke()
    ctx.move_to(-s * 0.62, -s * 0.68)
    ctx.line_to(0, -s * 1.15)
    ctx.line_to(s * 0.62, -s * 0.68)
    ctx.close_path()
    ctx.set_source_rgba(*roof, alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(*INK, alpha)
    ctx.stroke()
    ctx.rectangle(-s * 0.12, -s * 0.35, s * 0.24, s * 0.35)
    ctx.set_source_rgba(*INK, 0.8 * alpha)
    ctx.fill()
    ctx.rectangle(s * 0.2, -s * 0.55, s * 0.18, s * 0.16)
    ctx.set_source_rgba(1, 0.95, 0.6, alpha)
    ctx.fill()
    ctx.restore()


def skyline(ctx, x0, x1, base, seed=3, alpha=1.0, hmax=330, lit=0.0):
    rnd = random.Random(seed)
    xx = x0
    while xx < x1:
        bw = rnd.uniform(60, 130)
        bh = rnd.uniform(110, hmax)
        shade = rnd.uniform(0.55, 0.8)
        ctx.rectangle(xx, base - bh, bw - 8, bh)
        ctx.set_source_rgba(shade * 0.55, shade * 0.7, shade * 0.85, alpha)
        ctx.fill_preserve()
        ctx.set_source_rgba(*INK, 0.6 * alpha)
        ctx.set_line_width(2.5)
        ctx.stroke()
        for wy in range(int(base - bh + 14), int(base - 14), 26):
            for wx in range(int(xx + 10), int(xx + bw - 20), 22):
                on = rnd.random() < 0.35 + lit
                ctx.rectangle(wx, wy, 10, 13)
                ctx.set_source_rgba(*((1, 0.9, 0.5) if on else (0.25, 0.35, 0.45)), alpha)
                ctx.fill()
        xx += bw


def person(ctx, x, y, s, col=CORAL, t=0.0, rot=0.0, arms_up=0.0, alpha=1.0, skin=(0.96, 0.78, 0.62)):
    """little townsfolk: round head, capsule body, arms; arms_up 0..1."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(*INK, alpha)
    ctx.set_line_width(s * 0.16)
    sw = math.sin(t * 6) * 0.3
    for sgn in (-1, 1):
        ctx.move_to(sgn * s * 0.12, -s * 0.35)
        ctx.line_to(sgn * s * 0.18 + sw * sgn * s * 0.1, 0)
        ctx.stroke()
    ctx.set_source_rgba(*col, alpha)
    _rr(ctx, -s * 0.24, -s * 0.95, s * 0.48, s * 0.68, s * 0.22)
    ctx.fill()
    ctx.set_source_rgba(*skin, alpha)
    ctx.set_line_width(s * 0.13)
    for sgn in (-1, 1):
        a = lerp(0.35, -1.0, arms_up) + (sw if sgn > 0 else -sw) * 0.4
        ctx.move_to(sgn * s * 0.22, -s * 0.82)
        ctx.line_to(sgn * (s * 0.22 + s * 0.38 * math.cos(a)), -s * 0.82 - s * 0.38 * math.sin(-a) * -1)
        ctx.stroke()
    ctx.arc(0, -s * 1.17, s * 0.22, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_source_rgba(*INK, alpha)
    ctx.arc(-s * 0.07, -s * 1.19, s * 0.03, 0, 2 * math.pi)
    ctx.arc(s * 0.07, -s * 1.19, s * 0.03, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()


def car(ctx, x, y, s, col=(0.95, 0.3, 0.3), rot=0.0, alpha=1.0, t=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.set_line_width(3)
    _rr(ctx, -s, -s * 0.55, s * 2, s * 0.45, s * 0.12)
    ctx.set_source_rgba(*col, alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(*INK, alpha)
    ctx.stroke()
    ctx.move_to(-s * 0.55, -s * 0.55)
    ctx.line_to(-s * 0.3, -s * 0.95)
    ctx.line_to(s * 0.45, -s * 0.95)
    ctx.line_to(s * 0.7, -s * 0.55)
    ctx.close_path()
    ctx.set_source_rgba(*col, alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(*INK, alpha)
    ctx.stroke()
    ctx.move_to(-s * 0.4, -s * 0.6)
    ctx.line_to(-s * 0.24, -s * 0.86)
    ctx.line_to(s * 0.38, -s * 0.86)
    ctx.line_to(s * 0.56, -s * 0.6)
    ctx.close_path()
    ctx.set_source_rgba(0.75, 0.92, 1.0, alpha)
    ctx.fill()
    for wx in (-s * 0.55, s * 0.55):
        ctx.arc(wx, -s * 0.1, s * 0.22, 0, 2 * math.pi)
        ctx.set_source_rgba(*INK, alpha)
        ctx.fill()
        ctx.arc(wx, -s * 0.1, s * 0.09, 0, 2 * math.pi)
        ctx.set_source_rgba(0.8, 0.8, 0.85, alpha)
        ctx.fill()
        ctx.save()
        ctx.set_source_rgba(*INK, alpha)
        ctx.set_line_width(2)
        a = -t * 8
        ctx.move_to(wx, -s * 0.1)
        ctx.line_to(wx + s * 0.09 * math.cos(a), -s * 0.1 + s * 0.09 * math.sin(a))
        ctx.stroke()
        ctx.restore()
    ctx.restore()


def wind_streaks(ctx, t, speed=1.0, y0=150, y1=850, n=26, seed=5, col=(1, 1, 1), alpha=0.6, length=260, w=5):
    """horizontal wind lines rushing east (to the right)."""
    rnd = random.Random(seed)
    ctx.save()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        yy = rnd.uniform(y0, y1)
        L = length * rnd.uniform(0.6, 1.3)
        sp = rnd.uniform(0.8, 1.3) * speed * 1400
        xx = (rnd.uniform(0, W + 600) + t * sp) % (W + 600) - 300
        g = cairo.LinearGradient(xx - L, 0, xx, 0)
        g.add_color_stop_rgba(0, *col, 0)
        g.add_color_stop_rgba(1, *col, alpha)
        ctx.set_source(g)
        ctx.set_line_width(w * rnd.uniform(0.6, 1.3))
        ctx.move_to(xx - L, yy)
        ctx.curve_to(xx - L * 0.6, yy - 8, xx - L * 0.3, yy + 8, xx, yy)
        ctx.stroke()
    ctx.restore()


def big_wave(ctx, x, base, h, t, col=SEA, alpha=1.0, width=900):
    """curling tsunami wave whose crest is at x, rolling to the right."""
    ctx.save()
    ctx.new_path()
    ctx.move_to(x - width, base)
    ctx.curve_to(x - width * 0.6, base - h * 0.15, x - width * 0.25, base - h * 0.7, x - 40, base - h)
    ctx.curve_to(x + 60, base - h * 1.05, x + 150, base - h * 0.85, x + 130, base - h * 0.62)
    ctx.curve_to(x + 70, base - h * 0.72, x + 20, base - h * 0.65, x + 30, base - h * 0.45)
    ctx.curve_to(x + 60, base - h * 0.2, x + 120, base - h * 0.05, x + 200, base)
    ctx.close_path()
    g = cairo.LinearGradient(0, base - h, 0, base)
    g.add_color_stop_rgba(0, *[min(1, c * 1.4) for c in col], alpha)
    g.add_color_stop_rgba(1, *[c * 0.6 for c in col], alpha)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgba(*INK, alpha)
    ctx.set_line_width(4)
    ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, 0.85 * alpha)        # foam
    for i in range(9):
        a = i / 8
        fx = lerp(x - 60, x + 130, a) + 6 * math.sin(t * 5 + i)
        fy = base - h * (1.0 - 0.38 * a * a) + 4 * math.cos(t * 4 + i)
        ctx.arc(fx, fy, 12 + 6 * math.sin(i * 2.1 + t * 3), 0, 2 * math.pi)
        ctx.fill()
    ctx.restore()


def chip(ctx, s, x, y, size=34, col=MINT, alpha=1.0, fg=INK):
    """paper-style label: white pill with a coloured left tab (different from video 001's dark labels)."""
    _chk(s)
    if alpha <= 0.001:
        return
    ctx.save()
    font(ctx, size)
    e = ctx.text_extents(s)
    pw, ph = e[4] + size * 1.4, size * 1.55
    ctx.set_source_rgba(0, 0, 0, 0.25 * alpha)
    _rr(ctx, x - pw / 2 + 5, y - ph / 2 + 7, pw, ph, 14)
    ctx.fill()
    ctx.set_source_rgba(*PAPER, alpha)
    _rr(ctx, x - pw / 2, y - ph / 2, pw, ph, 14)
    ctx.fill_preserve()
    ctx.set_source_rgba(*INK, alpha)
    ctx.set_line_width(3)
    ctx.stroke()
    ctx.set_source_rgba(*col, alpha)
    _rr(ctx, x - pw / 2 + 6, y - ph / 2 + 6, size * 0.35, ph - 12, 6)
    ctx.fill()
    ctx.set_source_rgba(*fg, alpha)
    ctx.move_to(x - e[4] / 2 + size * 0.2, y + size * 0.36)
    ctx.show_text(s)
    ctx.new_path()
    ctx.restore()


def big(ctx, s, x, y, size, col=PAPER, alpha=1.0, anchor="c", outline=INK, max_w=None):
    """chunky title text with a thick navy outline (paper-cut look)."""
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
    ctx.move_to(xx + 6, y + 8)
    ctx.text_path(s)
    ctx.set_source_rgba(0, 0, 0, 0.3 * alpha)
    ctx.fill()
    ctx.move_to(xx, y)
    ctx.text_path(s)
    ctx.set_source_rgba(*outline, alpha)
    ctx.set_line_width(size * 0.16)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke_preserve()
    ctx.set_source_rgba(*col, alpha)
    ctx.fill()
    ctx.new_path()
    ctx.restore()
    return e[4]


def pop(u, a, d=0.12):
    """0..1 with overshoot for things popping in at u=a."""
    k = min(1.0, max(0.0, (u - a) / d))
    return max(0.001, k + 0.18 * math.sin(k * math.pi) * (1 - k * 0.3)) if k < 1 else 1.0


def gauge(ctx, x, y, r, frac, label, maxlabel, col=CORAL, alpha=1.0):
    """speedometer"""
    ctx.new_path()
    ctx.save()
    ctx.translate(x, y)
    ctx.arc(0, 0, r, math.pi * 0.8, math.pi * 2.2)
    ctx.set_source_rgba(*PAPER, alpha)
    ctx.set_line_width(r * 0.22)
    ctx.stroke()
    ctx.arc(0, 0, r, math.pi * 0.8, math.pi * (0.8 + 1.4 * frac))
    ctx.set_source_rgba(*col, alpha)
    ctx.stroke()
    for i in range(11):
        a = math.pi * (0.8 + 1.4 * i / 10)
        ctx.move_to(r * 0.72 * math.cos(a), r * 0.72 * math.sin(a))
        ctx.line_to(r * 0.84 * math.cos(a), r * 0.84 * math.sin(a))
        ctx.set_source_rgba(*PAPER, alpha)
        ctx.set_line_width(4)
        ctx.stroke()
    a = math.pi * (0.8 + 1.4 * frac)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(0, 0)
    ctx.line_to(r * 0.78 * math.cos(a), r * 0.78 * math.sin(a))
    ctx.set_source_rgba(*LEMON, alpha)
    ctx.set_line_width(10)
    ctx.stroke()
    ctx.arc(0, 0, r * 0.1, 0, 2 * math.pi)
    ctx.set_source_rgba(*INK, alpha)
    ctx.fill()
    ctx.restore()
    big(ctx, label, x, y + r * 0.62, r * 0.32, LEMON, alpha)
    font(ctx, r * 0.13)
    ctx.set_source_rgba(*PAPER, alpha)
    e = ctx.text_extents(maxlabel)
    ctx.move_to(x - e[4] / 2, y + r * 0.85)
    ctx.show_text(maxlabel)
    ctx.new_path()


def mr_y(ctx, x, y, s, t, **kw):
    """the channel host (same MR Y explorer as every video)."""
    from .draw import astronaut
    astronaut(ctx, x, y, s, t, **kw)


def panel(ctx, x, y, w, h, col=PAPER, alpha=1.0, r=26):
    ctx.save()
    ctx.set_source_rgba(0, 0, 0, 0.28 * alpha)
    _rr(ctx, x + 8, y + 10, w, h, r)
    ctx.fill()
    ctx.set_source_rgba(*col, alpha)
    _rr(ctx, x, y, w, h, r)
    ctx.fill_preserve()
    ctx.set_source_rgba(*INK, alpha)
    ctx.set_line_width(5)
    ctx.stroke()
    ctx.restore()


def sun_disc(ctx, x, y, r, t, alpha=1.0, col=SUNY):
    ctx.save()
    for i in range(12):
        a = i * math.pi / 6 + t * 0.3
        ctx.move_to(x + r * 1.18 * math.cos(a), y + r * 1.18 * math.sin(a))
        ctx.line_to(x + r * (1.45 + 0.08 * math.sin(t * 4 + i)) * math.cos(a),
                    y + r * (1.45 + 0.08 * math.sin(t * 4 + i)) * math.sin(a))
        ctx.set_source_rgba(*col, alpha)
        ctx.set_line_width(r * 0.13)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.set_source_rgba(*col, alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(*INK, alpha)
    ctx.set_line_width(max(2, r * 0.07))
    ctx.stroke()
    ctx.restore()


def arrow_fat(ctx, x0, y0, x1, y1, col=CORAL, w=26, alpha=1.0):
    a = math.atan2(y1 - y0, x1 - x0)
    L = math.hypot(x1 - x0, y1 - y0)
    ctx.save()
    ctx.translate(x0, y0)
    ctx.rotate(a)
    hw = w * 1.9
    ctx.move_to(0, -w / 2)
    ctx.line_to(L - hw, -w / 2)
    ctx.line_to(L - hw, -hw * 0.7)
    ctx.line_to(L, 0)
    ctx.line_to(L - hw, hw * 0.7)
    ctx.line_to(L - hw, w / 2)
    ctx.line_to(0, w / 2)
    ctx.close_path()
    ctx.set_source_rgba(*col, alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(*INK, alpha)
    ctx.set_line_width(4)
    ctx.stroke()
    ctx.restore()


def thermometer(ctx, x, y, h, frac, col=CORAL, alpha=1.0):
    ctx.save()
    ctx.set_line_width(5)
    _rr(ctx, x - 22, y - h, 44, h, 22)
    ctx.set_source_rgba(*PAPER, alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(*INK, alpha)
    ctx.stroke()
    fh = (h - 30) * frac
    _rr(ctx, x - 11, y - 15 - fh, 22, fh + 10, 11)
    ctx.set_source_rgba(*col, alpha)
    ctx.fill()
    ctx.arc(x, y + 14, 38, 0, 2 * math.pi)
    ctx.set_source_rgba(*col, alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(*INK, alpha)
    ctx.stroke()
    ctx.restore()
