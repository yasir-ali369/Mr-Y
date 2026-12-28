"""Video 004 — What If Every Volcano Erupted at Once? One scene per narration line; each acts out its sentence.
Look: LOW-POLY geometric (lavakit) — faceted mountains/clouds, charcoal + ember palette, stencil plates.
No astronaut (Earth topic): ordinary geometric townsfolk. Keep content above y≈880 (captions below)."""
import math
import random

import cairocffi as cairo

from .draw import W, H, lerp, seg, _rr
from .earthkit import globe, latlon_xy, flat_map
from .lavakit import (ASH, BASALT, COAL, CREAM, EMBER, LAVA, LEAF, SKYD, STONE, SULFUR, TEAL, bolt, embers, folk,
                      font, ground, house, lowpoly_sky, plane, plate, plume, poly, pop, shade, sun, thermo, title, tri,
                      volcano, wheat)
from .scenes import cue, scene

DARKSEA = (0.12, 0.22, 0.30)
DARKLAND = (0.30, 0.27, 0.26)
FOLKC = [TEAL, (0.75, 0.35, 0.3), (0.45, 0.4, 0.7), (0.8, 0.65, 0.25), (0.35, 0.55, 0.35)]

# a rough list of famous volcano spots (lon, lat) for glowing dots on the globe/map
VOLC = [(-121.7, 46.2), (-122.2, 46.9), (-155.3, 19.4), (-155.6, 19.5), (-152.5, 60.0), (-160, 55), (-170, 53),
        (-98.6, 19.0), (-90.9, 14.5), (-86, 12), (-78.4, -0.7), (-71.4, -16.4), (-72, -38), (-71, -45),
        (14.4, 40.8), (15.0, 37.7), (-19.6, 63.6), (-17, 65), (37.4, -3.1), (29.2, -1.5), (40.6, 13.6),
        (110.4, -7.5), (118.0, -8.2), (105.4, -6.1), (120.4, 15.1), (125, 1.3), (138.7, 35.4), (130.7, 31.6),
        (141, 42.5), (160.6, 56.6), (158, 53), (176, -39), (175.6, -39.3), (-175.4, -20.5), (168, -16), (145, 15),
        (-25, 38), (-61, 16), (-62, 13), (57, -21), (40, -70)]


def dark_globe(ctx, x, y, r, lon0, lat0=15, alpha=1.0, dots=0.0, t=0.0, night=None, drain=0.0):
    globe(ctx, x, y, r, lon0=lon0, lat0=lat0, sea=DARKSEA, land=DARKLAND, alpha=alpha, night=night, glow=False)
    if dots > 0:
        n = int(len(VOLC) * min(1, dots))
        for i, (lo, la) in enumerate(VOLC[:n]):
            px, py, pz = latlon_xy(x, y, r, lo, la, lon0, lat0)
            if pz > 0.05:
                rr = r * 0.025 * (1 + 0.3 * math.sin(t * 6 + i))
                rg = cairo.RadialGradient(px, py, 0, px, py, rr * 4)
                rg.add_color_stop_rgba(0, 1, 0.7, 0.2, 0.9 * alpha)
                rg.add_color_stop_rgba(1, 1, 0.3, 0.1, 0)
                ctx.set_source(rg)
                ctx.arc(px, py, rr * 4, 0, 2 * math.pi)
                ctx.fill()


def scene_base(ctx, t, top=SKYD, bot=(0.30, 0.22, 0.24), seed=2, gy=820, gcol=BASALT):
    lowpoly_sky(ctx, top, bot, seed=seed, t=t)
    if gy:
        ground(ctx, gy, gcol, seed=seed + 3)


def counter_big(ctx, txt, x, y, size, col=EMBER):
    title(ctx, txt, x, y, size, col)


# ====================================================================== HOOK
@scene
def vo_hook_wake(ctx, u, t, line):
    """A row of sleeping low-poly volcanoes; on 'erupted' they all blow at once, embers fill the sky."""
    ke = cue(line, "erupted", 0.6)
    e = seg(u, ke - 0.03, ke + 0.1)
    scene_base(ctx, t, top=(0.14 + 0.2 * e, 0.16, 0.24), bot=(0.3 + 0.25 * e, 0.2, 0.2))
    for i, (x, w, h) in enumerate(((300, 420, 300), (760, 560, 420), (1250, 480, 340), (1650, 400, 280))):
        if e > 0:
            plume(ctx, x, 820 - h, 380, t, e, seed=i)
        volcano(ctx, x, 830, w, h, t, seed=i + 1, erupt=e, snow=(i == 2 and e < 0.3))
    if e > 0:
        embers(ctx, t, 60, alpha=e)
    title(ctx, "ALL AT ONCE", W / 2, 150, 100 * pop(u, ke), EMBER)


@scene
def vo_hook_q(ctx, u, t, line):
    """Three question panels: a sky going black, a summer sun crossed out, a tiny family looking up."""
    lowpoly_sky(ctx, seed=7, t=t)
    items = (("black", 0.1), ("summer", 0.45), ("survive", 0.8))
    for i, (w, d) in enumerate(items):
        k = 0.35 + 0.65 * seg(u, cue(line, w, d) - 0.05, cue(line, w, d) + 0.04)
        x = 330 + i * 630
        poly(ctx, [(x - 260, 250), (x + 260, 250), (x + 260, 720), (x - 260, 720)], (0.16, 0.15, 0.17), k, edge=EMBER, lw=4)
        if i == 0:
            for j in range(5):
                q = seg(u, cue(line, w, d), 1)
                poly(ctx, [(x - 240 + j * 96, 270), (x - 144 + j * 96, 270), (x - 192 + j * 96, 270 + 300 * q)], COAL, k)
            plume(ctx, x, 650, 300, t, k, width=0.8, dark=0.6)
        elif i == 1:
            sun(ctx, x, 470, 120, 0.0, alpha=k)
            ctx.set_source_rgba(*LAVA, k)
            ctx.set_line_width(16)
            ctx.move_to(x - 170, 320)
            ctx.line_to(x + 170, 620)
            ctx.stroke()
        else:
            for j in range(3):
                folk(ctx, x - 80 + j * 80, 680, 110 - j * 15, FOLKC[j], t, arms=0.6, alpha=k)
            title(ctx, "?", x, 420, 160 * k, SULFUR)


@scene
def vo_hook_count(ctx, u, t, line):
    """A counter races past 1,000 while tiny volcano icons fill a grid on screen."""
    lowpoly_sky(ctx, seed=4, t=t)
    k = seg(u, 0.05, 0.8)
    n = int(1350 * k)
    cols, rows = 30, 12
    shown = int(cols * rows * k)
    for i in range(shown):
        gx, gy = 120 + (i % cols) * 57, 280 + (i // cols) * 46
        poly(ctx, [(gx - 18, gy + 15), (gx + 18, gy + 15), (gx + 5, gy - 15), (gx - 5, gy - 15)], STONE)
        ctx.set_source_rgba(*EMBER, 0.9)
        ctx.arc(gx, gy - 17, 5, 0, 2 * math.pi)
        ctx.fill()
    counter_big(ctx, f"{n:,}", W / 2, 200, 120)
    plate(ctx, "VOLCANOES, ALL TOGETHER", W / 2, 860, 36, EMBER, seg(u, 0.6, 0.7))


@scene
def vo_hook_go(ctx, u, t, line):
    """A giant fuse cable runs across the map; a spark races along it, lighting volcano icons one by one."""
    lowpoly_sky(ctx, seed=9, t=t)
    flat_map(ctx, 260, 160, 1400, 640, alpha=0.95)
    kf = cue(line, "fuse", 0.3)
    p = seg(u, kf - 0.05, 0.95)
    pts = [(260 + 1400 * ((lo + 180) / 360), 160 + 640 * ((90 - la) / 180)) for lo, la in VOLC[:28]]
    pts.sort()
    ctx.set_source_rgba(*COAL, 0.9)
    ctx.set_line_width(6)
    ctx.move_to(*pts[0])
    for pnt in pts[1:]:
        ctx.line_to(*pnt)
    ctx.stroke()
    m = int(p * len(pts))
    for i, (x, y) in enumerate(pts):
        lit = i < m
        poly(ctx, [(x - 12, y + 10), (x + 12, y + 10), (x, y - 14)], EMBER if lit else STONE, 1, edge=COAL)
    if 0 < m < len(pts):
        x, y = pts[m]
        embers(ctx, t, 12, x0=x - 30, x1=x + 30, y0=y - 60, y1=y, alpha=1)
        ctx.set_source_rgb(1, 0.95, 0.6)
        ctx.arc(x, y, 12, 0, 2 * math.pi)
        ctx.fill()
    plate(ctx, "MINUTE BY MINUTE", 600, 860, 30, SULFUR, seg(u, cue(line, "minute", 0.6), cue(line, "minute", 0.6) + 0.06))
    plate(ctx, "YEAR BY YEAR", 1320, 860, 30, EMBER, seg(u, cue(line, "year", 0.85), cue(line, "year", 0.85) + 0.06))


# ====================================================================== BASICS
@scene
def vo_what_is(ctx, u, t, line):
    """Cut-away block of Earth: thin crust layer on top; a jagged crack opens through it."""
    lowpoly_sky(ctx, seed=11, t=t, y1=500)
    layers = ((500, 560, (0.45, 0.38, 0.32)), (560, 760, (0.75, 0.35, 0.15)), (760, H, (0.95, 0.6, 0.2)))
    for y0, y1, col in layers:
        poly(ctx, [(0, y0), (W, y0), (W, y1), (0, y1)], col)
        rnd = random.Random(y0)
        for i in range(12):
            x0, x1 = i * 160, (i + 1) * 160
            tri(ctx, ((x0, y0), (x1, y0), (x0 + rnd.uniform(40, 120), y1)), shade(col, 0.9 + 0.2 * rnd.random()))
            tri(ctx, ((x1, y0), (x1, y1), (x0 + rnd.uniform(40, 120), y1)), shade(col, 0.85 + 0.2 * rnd.random()))
            tri(ctx, ((x0, y0), (x0, y1), (x0 + rnd.uniform(40, 120), y1)), shade(col, 0.85 + 0.2 * rnd.random()))
    kc = cue(line, "crack", 0.45)
    k = seg(u, kc - 0.05, kc + 0.1)
    if k > 0:
        poly(ctx, [(930, 500), (990, 500), (975, 530), (1000, 560), (950, 560), (965, 530)], (1, 0.65, 0.2), k)
        embers(ctx, t, 20, x0=900, x1=1020, y0=320, y1=500, alpha=k)
    kr = cue(line, "crust", 0.75)
    plate(ctx, "CRUST (THIN SHELL)", 400, 450, 30, CREAM, seg(u, kr, kr + 0.06))
    plate(ctx, "CRACK", 1160, 450, 30, EMBER, k)


@scene
def vo_magma(ctx, u, t, line):
    """Rock chunks underground glow and melt into orange magma; it rises and spills out the top as red lava."""
    lowpoly_sky(ctx, seed=12, t=t, y1=420)
    poly(ctx, [(0, 420), (W, 420), (W, H), (0, H)], (0.35, 0.3, 0.28))
    km = cue(line, "magma", 0.4)
    kl = cue(line, "lava", 0.85)
    melt = seg(u, 0.05, km)
    rnd = random.Random(3)
    for i in range(14):
        x, y = rnd.uniform(500, 1400), rnd.uniform(650, 1000)
        r = 40 * (1 - 0.6 * melt)
        col = tuple(lerp(STONE[j], EMBER[j], melt) for j in range(3))
        poly(ctx, [(x + r * math.cos(a), y + r * math.sin(a)) for a in (0, 1.2, 2.3, 3.6, 4.9)], col)
    rise = seg(u, km, kl)
    poly(ctx, [(900, 1080), (1020, 1080), (1000, 1080 - 660 * rise), (920, 1080 - 660 * rise)], EMBER)
    plate(ctx, "MAGMA (UNDERGROUND)", 1500, 760, 32, EMBER, seg(u, km, km + 0.06))
    if u > kl - 0.05:
        k = seg(u, kl - 0.05, kl + 0.05)
        poly(ctx, [(920, 420), (1000, 420), (1250, 470), (1300, 430), (1000, 400), (920, 400), (650, 440), (700, 470)], LAVA, k)
        plate(ctx, "LAVA (ON THE SURFACE)", 960, 300, 32, LAVA, k)


@scene
def vo_pressure(ctx, u, t, line):
    """A shaken soda bottle beside a magma chamber: bubbles multiply in both until the cap pops."""
    lowpoly_sky(ctx, seed=13, t=t)
    shake = math.sin(t * 25) * 10 * seg(u, 0.4, 0.8)
    bx = 1400 + shake
    poly(ctx, [(bx - 80, 800), (bx + 80, 800), (bx + 80, 450), (bx + 30, 380), (bx + 30, 320), (bx - 30, 320),
               (bx - 30, 380), (bx - 80, 450)], (0.3, 0.55, 0.4), 0.9, edge=COAL, lw=4)
    kb = cue(line, "bubbles", 0.5)
    nb = int(30 * seg(u, kb - 0.1, 0.95))
    rnd = random.Random(2)
    for i in range(nb):
        x = bx + rnd.uniform(-60, 60)
        y = 780 - ((t * 120 + rnd.uniform(0, 400)) % 400)
        ctx.set_source_rgba(1, 1, 1, 0.8)
        ctx.arc(x, y, rnd.uniform(4, 9), 0, 2 * math.pi)
        ctx.fill()
    pop_k = seg(u, 0.9, 0.95)
    poly(ctx, [(bx - 34, 320 - 200 * pop_k), (bx + 34, 320 - 200 * pop_k), (bx + 34, 290 - 200 * pop_k), (bx - 34, 290 - 200 * pop_k)], LAVA)
    poly(ctx, [(300, 820), (900, 820), (800, 520), (400, 520)], (0.35, 0.3, 0.28))
    ctx.save()
    ctx.translate(600, 700)
    ctx.scale(1.6, 1)
    ctx.arc(0, 0, 120, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(*EMBER)
    ctx.fill()
    for i in range(nb):
        x = 600 + rnd.uniform(-170, 170)
        y = 760 - ((t * 60 + rnd.uniform(0, 130)) % 130)
        ctx.set_source_rgba(1, 0.95, 0.6, 0.85)
        ctx.arc(x, y, rnd.uniform(5, 10), 0, 2 * math.pi)
        ctx.fill()
    kr = cue(line, "rises", 0.25)
    poly(ctx, [(560, 580), (640, 580), (640, 520 - 200 * seg(u, kr - 0.05, kr + 0.1)), (560, 520 - 200 * seg(u, kr - 0.05, kr + 0.1))], EMBER)
    plate(ctx, "PRESSURE", 960, 180, 44, SULFUR, seg(u, cue(line, "pressure", 0.6), cue(line, "pressure", 0.6) + 0.06))


@scene
def vo_plates(ctx, u, t, line):
    """Two faceted tectonic plates slide; at 'crash' they collide and a volcano pops up, at 'apart' a rift glows."""
    lowpoly_sky(ctx, seed=14, t=t, y1=520)
    kc = cue(line, "crash", 0.55)
    ka = cue(line, "apart", 0.9)
    gap = 120 * (1 - seg(u, 0.1, kc))
    if gap < 1:
        poly(ctx, [(W / 2 - 220, 520), (W / 2 + 220, 520), (W / 2 + 220, 760), (W / 2 - 220, 760)], (0.45, 0.38, 0.32))
    poly(ctx, [(0, 520), (W / 2 - gap - 200, 520), (W / 2 - gap - 200, 760), (0, 760)], (0.5, 0.42, 0.35))
    poly(ctx, [(W / 2 - gap - 200, 520), (W / 2 - gap, 540), (W / 2 - gap - 60, 760), (W / 2 - gap - 200, 760)], (0.45, 0.38, 0.32))
    poly(ctx, [(W, 520), (W / 2 + gap + 200, 520), (W / 2 + gap + 200, 760), (W, 760)], (0.42, 0.4, 0.38))
    poly(ctx, [(W / 2 + gap + 200, 520), (W / 2 + gap, 540), (W / 2 + gap + 60, 760), (W / 2 + gap + 200, 760)], (0.38, 0.36, 0.34))
    poly(ctx, [(0, 760), (W, 760), (W, H), (0, H)], (0.8, 0.4, 0.15))
    arr = (1 - seg(u, kc, kc + 0.05))
    for s in (-1, 1):
        poly(ctx, [(W / 2 + s * 500, 430), (W / 2 + s * 380, 400), (W / 2 + s * 380, 460)], SULFUR, arr)
    if u > kc:
        volcano(ctx, W / 2, 545, 380 * seg(u, kc, kc + 0.1) + 1, 260 * seg(u, kc, kc + 0.1) + 1, t, seed=4, erupt=seg(u, kc + 0.05, kc + 0.15))
        plate(ctx, "PLATES CRASH", W / 2, 170, 36, EMBER, seg(u, kc, kc + 0.05))
    if u > ka - 0.05:
        k = seg(u, ka - 0.05, ka + 0.03)
        plate(ctx, "OR PULL APART", 400, 280, 30, SULFUR, k)
        poly(ctx, [(380, 520), (420, 520), (410, 760), (390, 760)], EMBER, k)


@scene
def vo_count(ctx, u, t, line):
    """A dark globe dotted with glowing volcano points that light up as the count climbs to 1,350 / 500."""
    lowpoly_sky(ctx, top=(0.08, 0.09, 0.14), bot=(0.12, 0.1, 0.14), seed=15, t=t)
    k = seg(u, 0.05, cue(line, "volcanoes", 0.4) + 0.05)
    dark_globe(ctx, 700, 480, 360, -t * 10 + 120, dots=k, t=t)
    counter_big(ctx, f"{int(1350 * k):,}", 1450, 380, 110)
    plate(ctx, "POTENTIALLY ACTIVE", 1450, 450, 30, EMBER, k)
    k5 = seg(u, cue(line, "five", 0.7) - 0.05, cue(line, "five", 0.7) + 0.05)
    counter_big(ctx, "~500", 1450, 650, 90 * pop(u, cue(line, "five", 0.7) - 0.05), SULFUR)
    plate(ctx, "ERUPTED IN RECORDED HISTORY", 1450, 720, 26, SULFUR, k5)


@scene
def vo_people(ctx, u, t, line):
    """A town of geometric houses at the foot of a big volcano; little people fill the streets, counter to 500 million."""
    scene_base(ctx, t, seed=16, gy=780)
    volcano(ctx, 960, 790, 900, 520, t, seed=6)
    k = seg(u, 0.1, 0.85)
    rnd = random.Random(4)
    for i in range(int(18 * k) + 1):
        x = rnd.uniform(120, 1800)
        house(ctx, x, 880 + rnd.uniform(-20, 30), rnd.uniform(70, 110))
    for i in range(int(14 * k)):
        folk(ctx, 150 + i * 120, 900, 60, FOLKC[i % 5], t)
    counter_big(ctx, f"~{int(500 * k)} MILLION PEOPLE", W / 2, 150, 80)


@scene
def vo_undersea(ctx, u, t, line):
    """Camera dips below the waves: a long chain of faceted seafloor vents glows along a mid-ocean ridge."""
    d = seg(u, 0.05, 0.4)
    lowpoly_sky(ctx, top=(lerp(0.16, 0.04, d), lerp(0.2, 0.18, d), lerp(0.28, 0.3, d)),
                bot=(0.03, 0.1, 0.2), seed=17, t=t)
    wl = lerp(700, 120, d)
    poly(ctx, [(0, wl), (W, wl), (W, wl + 6), (0, wl + 6)], (0.5, 0.75, 0.9), 0.8)
    ground(ctx, 820, (0.2, 0.22, 0.26), seed=8)
    for i in range(9):
        x = 120 + i * 210
        k = seg(u, 0.3 + i * 0.05, 0.4 + i * 0.05)
        volcano(ctx, x, 830, 180, 90 + (i % 3) * 30, t, seed=20 + i, col=(0.25, 0.27, 0.3), erupt=k)
        for j in range(4):
            q = (t * 0.4 + j * 0.25 + i * 0.1) % 1
            ctx.set_source_rgba(0.7, 0.9, 1.0, 0.6 * (1 - q) * k)
            ctx.arc(x + 10 * math.sin(q * 6 + i), 720 - q * 300, 6 + 4 * q, 0, 2 * math.pi)
            ctx.fill()
    plate(ctx, "HIDDEN ON THE OCEAN FLOOR", W / 2, 260, 36, TEAL, seg(u, cue(line, "ocean", 0.75), cue(line, "ocean", 0.75) + 0.06))


@scene
def vo_daily(ctx, u, t, line):
    """A calendar page for 'TODAY' with a grid of volcano icons; 10 to 20 of them flicker as erupting."""
    lowpoly_sky(ctx, seed=18, t=t)
    poly(ctx, [(560, 180), (1360, 180), (1360, 840), (560, 840)], CREAM, edge=COAL, lw=5)
    poly(ctx, [(560, 180), (1360, 180), (1360, 290), (560, 290)], LAVA)
    title(ctx, "TODAY", 960, 265, 70, CREAM)
    k = seg(u, cue(line, "ten", 0.6) - 0.1, cue(line, "twenty", 0.75))
    n_on = int(10 + 10 * k)
    rnd = random.Random(int(t * 1.5))
    on = set(rnd.sample(range(48), n_on)) if k > 0 else set()
    for i in range(48):
        x, y = 620 + (i % 8) * 96, 340 + (i // 8) * 80
        lit = i in on
        poly(ctx, [(x - 26, y + 22), (x + 26, y + 22), (x + 8, y - 22), (x - 8, y - 22)], STONE if not lit else (0.5, 0.35, 0.3))
        if lit:
            ctx.set_source_rgba(*EMBER, 0.95)
            ctx.arc(x, y - 26, 10, 0, 2 * math.pi)
            ctx.fill()
    plate(ctx, "10-20 ERUPTING EVERY DAY", 960, 900 - 40, 34, EMBER, k)


def pacific_map(ctx, x0, y0, w, h, lon_a=100, lon_b=300, lat_a=65, lat_b=-60):
    """Pacific-centred faceted-dark map; returns lon/lat -> x/y."""
    from .earthkit import CONT

    def mp(lo, la, wrap=True):
        lo2 = lo if (lo > 0 or not wrap) else lo + 360
        return x0 + (lo2 - lon_a) / (lon_b - lon_a) * w, y0 + (lat_a - la) / (lat_a - lat_b) * h
    poly(ctx, [(x0 - 12, y0 - 12), (x0 + w + 12, y0 - 12), (x0 + w + 12, y0 + h + 12), (x0 - 12, y0 + h + 12)], COAL)
    ctx.save()
    ctx.rectangle(x0, y0, w, h)
    ctx.clip()
    ctx.set_source_rgb(*DARKSEA)
    ctx.paint()
    for nm in ("namerica", "samerica", "australia", "eurasia", "japan", "indonesia", "greenland", "antarctica"):
        ctx.new_path()
        pts = CONT[nm]
        for i, (lo, la) in enumerate(pts):
            (ctx.move_to if i == 0 else ctx.line_to)(*mp(lo, la, nm in ("namerica", "samerica", "greenland")))
        ctx.close_path()
        ctx.set_source_rgb(*DARKLAND)
        ctx.fill()
    ctx.restore()
    return mp


@scene
def vo_ring(ctx, u, t, line):
    """Pacific-centred map: a ring of fire-dots draws itself around the ocean's edge like a horseshoe."""
    lowpoly_sky(ctx, top=(0.08, 0.09, 0.14), bot=(0.12, 0.1, 0.14), seed=19, t=t)
    mp = pacific_map(ctx, 200, 200, 1520, 660)
    ring = [(-72, -45), (-71, -30), (-71, -18), (-78, -2), (-84, 9), (-90, 14), (-99, 19), (-106, 24), (-115, 32),
            (-122, 40), (-122, 47), (-131, 55), (-140, 60), (-152, 60), (-160, 55), (-170, 52), (180, 52), (168, 54),
            (160, 56), (153, 49), (145, 44), (141, 38), (138, 35), (131, 31), (127, 25), (122, 18), (122, 12),
            (125, 5), (124, 0), (120, -8), (128, -6), (140, -4), (150, -6), (160, -10), (168, -16), (174, -25),
            (176, -38)]
    k = seg(u, 0.05, cue(line, "horseshoe", 0.7))
    n = int(len(ring) * k)
    pts = [mp(lo, la) for lo, la in ring[:n]]
    if len(pts) > 1:
        ctx.set_source_rgba(*EMBER, 0.55)
        ctx.set_line_width(12)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.move_to(*pts[0])
        for pt in pts[1:]:
            ctx.line_to(*pt)
        ctx.stroke()
    for i, (px, py) in enumerate(pts):
        ctx.set_source_rgba(1, 0.75, 0.25, 0.95)
        ctx.arc(px, py, 8 + 3 * math.sin(t * 6 + i), 0, 2 * math.pi)
        ctx.fill()
    plate(ctx, "PACIFIC OCEAN", 960, 560, 30, TEAL, seg(u, cue(line, "pacific", 0.5), cue(line, "pacific", 0.5) + 0.06))
    title(ctx, "RING OF FIRE", W / 2, 150, 80 * pop(u, cue(line, "ring", 0.6)), EMBER)


@scene
def vo_usa(ctx, u, t, line):
    """A faceted US map with Alaska, the Cascades and Hawaii lighting up; a podium ranks Indonesia, Japan, U.S."""
    lowpoly_sky(ctx, seed=20, t=t)
    x0, y0, w, h = 160, 220, 900, 520

    def mp(lo, la):
        return x0 + (lo + 170) / 110 * w, y0 + (72 - la) / 55 * h
    from .earthkit import CONT
    ctx.new_path()
    for i, (lo, la) in enumerate(CONT["namerica"]):
        (ctx.move_to if i == 0 else ctx.line_to)(*mp(lo, la))
    ctx.close_path()
    ctx.set_source_rgb(*DARKLAND)
    ctx.fill_preserve()
    ctx.set_source_rgb(*COAL)
    ctx.set_line_width(3)
    ctx.stroke()
    k = seg(u, 0.05, cue(line, "seventy", 0.4) + 0.05)
    spots = [(-121.7, 46.2), (-122.2, 46.9), (-121.5, 44), (-122, 41.4), (-150, 61), (-153, 59), (-158, 56), (-162, 55),
             (-166, 54), (-110.5, 44.4), (-155.3, 19.6), (-117, 37), (-121, 40.5)]
    for i, (lo, la) in enumerate(spots[: int(len(spots) * k) + 1]):
        x, y = mp(lo, la)
        if lo < -154 and la < 25:
            x, y = 380, 700
        ctx.set_source_rgba(*EMBER, 0.95)
        ctx.arc(x, y, 10, 0, 2 * math.pi)
        ctx.fill()
    counter_big(ctx, f"~{int(170 * k)}", 610, 180, 80)
    plate(ctx, "U.S. VOLCANOES", 610, 260, 26, EMBER, k)
    ki = cue(line, "indonesia", 0.75)
    kk = seg(u, ki - 0.05, ki + 0.06)
    for i, (lab, hgt, col) in enumerate((("INDONESIA", 300, SULFUR), ("JAPAN", 230, CREAM), ("U.S.", 170, EMBER))):
        x = 1280 + i * 190
        poly(ctx, [(x - 80, 800), (x + 80, 800), (x + 80, 800 - hgt * kk), (x - 80, 800 - hgt * kk)], col, kk, edge=COAL, lw=3)
        title(ctx, str(i + 1), x, 790 - hgt * kk + 60, 60, COAL, kk)
        plate(ctx, lab, x, 850, 22, col, kk)


# ====================================================================== MINUTE ZERO
@scene
def vo_t0(ctx, u, t, line):
    """A huge faceted countdown 3-2-1-0 over a dark globe; at zero every volcano dot flares at once."""
    lowpoly_sky(ctx, top=(0.08, 0.09, 0.14), bot=(0.14, 0.1, 0.12), seed=21, t=t)
    kz = cue(line, "zero", 0.45)
    flare = seg(u, kz, kz + 0.05)
    dark_globe(ctx, 960, 520, 340, -t * 8 + 140, dots=flare * 1.0, t=t)
    n = 3 - int(min(3, u / max(kz, 0.01) * 3))
    title(ctx, str(max(0, n)) if u < kz else "0", 960, 230, 160, LAVA if u >= kz else CREAM)
    if flare > 0:
        embers(ctx, t, 50, alpha=flare)


@scene
def vo_quakes(ctx, u, t, line):
    """Seismograph needles scribble wildly; the ground slabs jolt and a lamp-post wobbles."""
    scene_base(ctx, t, seed=22, gy=0)
    shake = 14 * math.sin(t * 40) * seg(u, 0.05, 0.15)
    poly(ctx, [(0, 760 + shake), (W, 760 - shake), (W, H), (0, H)], BASALT)
    for i in range(3):
        y = 260 + i * 140
        poly(ctx, [(200, y - 50), (1720, y - 50), (1720, y + 50), (200, y + 50)], CREAM, 0.95, edge=COAL, lw=3)
        ctx.new_path()
        for j in range(300):
            x = 210 + j * 5
            amp = 40 * seg(u, 0.05 + i * 0.1, 0.2 + i * 0.1) * math.sin(j * 0.9 + t * 30 + i) * (0.3 + 0.7 * abs(math.sin(j * 0.07)))
            (ctx.move_to if j == 0 else ctx.line_to)(x, y + amp)
        ctx.set_source_rgb(*LAVA)
        ctx.set_line_width(3)
        ctx.stroke()
    for i, x in enumerate((420, 960, 1500)):
        house(ctx, x + shake * (1 if i % 2 else -1), 840, 110)
    plate(ctx, "EARTHQUAKES", 960, 120, 40, EMBER, seg(u, cue(line, "earthquakes", 0.3), cue(line, "earthquakes", 0.3) + 0.06))


@scene
def vo_boom(ctx, u, t, line):
    """A volcano blasts; faceted shock rings spread across the screen; a map pin drops on Indonesia, 1883."""
    scene_base(ctx, t, seed=23, top=(0.25, 0.18, 0.22))
    volcano(ctx, 600, 830, 600, 380, t, seed=9, erupt=1.0)
    k = seg(u, 0.05, 0.6)
    for i in range(4):
        r = (k * 900 + i * 180) % 900
        sides = 12
        ctx.new_path()
        for a in range(sides + 1):
            ang = a * 2 * math.pi / sides
            (ctx.move_to if a == 0 else ctx.line_to)(600 + r * math.cos(ang), 450 + r * 0.7 * math.sin(ang))
        ctx.set_source_rgba(*SULFUR, 0.6 * (1 - r / 900))
        ctx.set_line_width(8)
        ctx.stroke()
    kk = cue(line, "krakatoa", 0.6)
    if u > kk - 0.05:
        a = seg(u, kk - 0.05, kk + 0.05)
        poly(ctx, [(1250, 250), (1750, 250), (1750, 650), (1250, 650)], (0.15, 0.14, 0.16), a, edge=EMBER, lw=4)
        title(ctx, "KRAKATOA", 1500, 400, 70, EMBER, a)
        title(ctx, "1883", 1500, 520, 80, SULFUR, a)
        plate(ctx, "INDONESIA", 1500, 600, 26, CREAM, a)


@scene
def vo_krakatoa(ctx, u, t, line):
    """A sound wave crosses a map from Krakatoa to Rodrigues island 3,000 miles away; an islander covers their ears."""
    lowpoly_sky(ctx, seed=24, t=t)
    flat_map(ctx, 200, 140, 1100, 560, alpha=0.95)

    def mp(lo, la):
        return 200 + (lo + 180) / 360 * 1100, 140 + (90 - la) / 180 * 560
    kx, ky = mp(105.4, -6.1)
    rx, ry = mp(63.4, -19.7)
    p = seg(u, 0.1, cue(line, "away", 0.4))
    for i in range(5):
        r = p * 260 - i * 30
        if r > 0:
            ctx.set_source_rgba(*LAVA, 0.8 - i * 0.14)
            ctx.set_line_width(5)
            ctx.arc(kx, ky, r, 0, 2 * math.pi)
            ctx.stroke()
    ctx.set_source_rgb(*LAVA)
    ctx.arc(kx, ky, 9, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_source_rgb(*SULFUR)
    ctx.arc(rx, ry, 9, 0, 2 * math.pi)
    ctx.fill()
    plate(ctx, "~3,000 MILES", (kx + rx) / 2, ry + 90, 30, SULFUR, seg(u, cue(line, "thousand", 0.35), cue(line, "thousand", 0.35) + 0.06))
    folk(ctx, 1600, 760, 160, FOLKC[1], t, arms=1.0)
    title(ctx, "LOUDEST SOUND", 1560, 300, 60, EMBER, seg(u, cue(line, "loudest", 0.75), cue(line, "loudest", 0.75) + 0.06))
    for i in range(3):
        q = (t * 1.5 + i / 3) % 1
        ctx.set_source_rgba(*SULFUR, 1 - q)
        ctx.set_line_width(5)
        ctx.arc(1600, 520, 60 + q * 120, -0.5, 0.5)
        ctx.stroke()


@scene
def vo_lava(ctx, u, t, line):
    """Glowing lava river snakes down a faceted slope; a metal pan dropped in it droops and melts."""
    scene_base(ctx, t, seed=25, top=(0.2, 0.12, 0.14), gy=0)
    poly(ctx, [(0, 300), (W, 600), (W, H), (0, H)], (0.25, 0.22, 0.22))
    k = seg(u, 0.03, 0.6)
    pts_top, pts_bot = [], []
    for i in range(30):
        q = i / 29 * k
        x = q * W
        y = 300 + q * 300 + 60 * math.sin(q * 7)
        pts_top.append((x, y - 50 + 20 * q))
        pts_bot.append((x, y + 50 - 10 * q))
    if len(pts_top) > 1:
        poly(ctx, pts_top + pts_bot[::-1], LAVA)
        ctx.new_path()
        for i, p in enumerate(pts_top):
            (ctx.move_to if i == 0 else ctx.line_to)(p[0], p[1] + 30 + 6 * math.sin(t * 3 + i))
        ctx.set_source_rgba(*SULFUR, 0.8)
        ctx.set_line_width(6)
        ctx.stroke()
    kt = cue(line, "thousand", 0.55)
    title(ctx, "2,000°F+", 1400, 240, 100 * pop(u, kt - 0.05), SULFUR)
    km = cue(line, "metals", 0.9)
    if u > km - 0.15:
        mlt = seg(u, km - 0.15, km + 0.05)
        x, y = 1050, 560
        poly(ctx, [(x - 90, y - 30 + 40 * mlt), (x + 90, y - 30 + 40 * mlt), (x + 70, y + 20 * (1 - mlt)), (x - 70, y + 20 * (1 - mlt))],
             (0.75, 0.75, 0.8), 1 - 0.6 * mlt)
        plate(ctx, "MELTS METAL", x, 420, 30, EMBER, mlt)


@scene
def vo_lava_slow(ctx, u, t, line):
    """A slow lava tongue creeps along; a geometric person strolls away easily, a speed plate reads 'WALKING SPEED'."""
    scene_base(ctx, t, seed=26, gy=760)
    k = seg(u, 0.0, 1.0)
    front = 300 + 500 * k
    poly(ctx, [(0, 700), (front - 60, 700), (front, 740), (front - 40, 790), (0, 790)], LAVA)
    for i in range(6):
        ctx.set_source_rgba(*SULFUR, 0.7)
        ctx.arc(front - 80 - i * 90, 745 + 8 * math.sin(t * 2 + i), 10, 0, 2 * math.pi)
        ctx.fill()
    folk(ctx, 1150 + 400 * k, 820, 120, TEAL, t * 0.8)
    plate(ctx, "~WALKING SPEED", 1150, 300, 40, TEAL, seg(u, cue(line, "walking", 0.4), cue(line, "walking", 0.4) + 0.06))
    plate(ctx, "MOST LAVA IS SLOW", 500, 300, 32, EMBER, seg(u, 0.05, 0.12))


@scene
def vo_pyro(ctx, u, t, line):
    """A faceted gray avalanche cloud rolls down the volcano, racing a little car on the road below — and winning."""
    scene_base(ctx, t, seed=27, top=(0.22, 0.16, 0.18), gy=780)
    volcano(ctx, 400, 790, 700, 480, t, seed=10, erupt=0.6)
    kp = cue(line, "pyroclastic", 0.35)
    p = seg(u, kp - 0.05, 0.95)
    for i in range(7):
        q = max(0, p - i * 0.03)
        cx = 400 + q * 1500
        cy = 330 + min(1, q * 2.5) * 420 - 40 * i % 3
        sides = 7
        r = 110 + 20 * (i % 3)
        pts = [(cx + r * math.cos(a * 2 * math.pi / sides + t), cy + r * 0.7 * math.sin(a * 2 * math.pi / sides + t)) for a in range(sides)]
        for a in range(sides):
            tri(ctx, ((cx, cy), pts[a], pts[(a + 1) % sides]), shade(ASH, 0.6 + 0.4 * ((a + i) % 3) / 2))
    cx = 900 + 700 * p * 0.7
    poly(ctx, [(cx - 60, 860), (cx + 60, 860), (cx + 50, 830), (cx - 50, 830)], LAVA)
    poly(ctx, [(cx - 30, 830), (cx + 30, 830), (cx + 20, 810), (cx - 20, 810)], (0.6, 0.8, 0.9))
    plate(ctx, "PYROCLASTIC FLOW", 1400, 180, 40, EMBER, seg(u, kp, kp + 0.06))
    plate(ctx, "FASTER THAN A CAR", 1400, 260, 28, SULFUR, seg(u, cue(line, "car", 0.8) - 0.05, cue(line, "car", 0.8) + 0.03))


@scene
def vo_st_helens(ctx, u, t, line):
    """Mount St. Helens' side bulges and blows sideways; a forest of faceted trees falls flat in a fan."""
    scene_base(ctx, t, seed=28, gy=800)
    kb = cue(line, "blast", 0.55)
    b = seg(u, kb - 0.05, kb + 0.1)
    volcano(ctx, 500, 810, 620, 420 - 120 * b, t, seed=11, snow=b < 0.2)
    if b > 0:
        for i in range(6):
            q = b
            cx = 700 + q * (300 + i * 90)
            cy = 600 + (i - 2.5) * 50
            plume(ctx, cx, cy + 100, 120, t, 1.0, seed=i, width=0.6)
    for i in range(22):
        x = 900 + i * 45
        fall = seg(u, kb + i * 0.01, kb + 0.08 + i * 0.01)
        ctx.save()
        ctx.translate(x, 820)
        ctx.rotate(fall * 1.45)
        poly(ctx, [(-4, 0), (4, 0), (4, -30), (-4, -30)], (0.4, 0.28, 0.2))
        poly(ctx, [(-22, -30), (22, -30), (0, -100)], LEAF)
        ctx.restore()
    plate(ctx, "MOUNT ST. HELENS, 1980", 500, 200, 34, CREAM, seg(u, cue(line, "helens", 0.3), cue(line, "helens", 0.3) + 0.06))
    plate(ctx, "~230 SQ MILES OF FOREST", 1350, 300, 32, EMBER, seg(u, cue(line, "square", 0.8), cue(line, "square", 0.8) + 0.06))


@scene
def vo_plume(ctx, u, t, line):
    """An underwater volcano punches a towering faceted plume up past cloud-level markers to 36 miles."""
    lowpoly_sky(ctx, top=(0.05, 0.07, 0.15), bot=(0.25, 0.3, 0.38), seed=29, t=t)
    poly(ctx, [(0, 900), (W, 900), (W, H), (0, H)], (0.1, 0.25, 0.35))
    k = seg(u, 0.05, cue(line, "six", 0.7))
    plume(ctx, 760, 900, 780, t, k, seed=5, width=1.2)
    for i, (lab, h) in enumerate((("JET PLANES ~7 MI", 0.2), ("PINATUBO 1991 ~22 MI", 0.6), ("TONGA 2022 ~36 MI", 1.0))):
        y = 900 - 780 * h
        a = 1 if k >= h * 0.95 else 0.35
        ctx.set_source_rgba(*CREAM, a)
        ctx.set_dash([12, 10])
        ctx.set_line_width(3)
        ctx.move_to(1050, y)
        ctx.line_to(1700, y)
        ctx.stroke()
        ctx.set_dash([])
        plate(ctx, lab, 1450, y - 30, 24, EMBER if i == 2 else CREAM, a)
    plate(ctx, "TALLEST EVER RECORDED", 760, 160 + 40, 30, SULFUR, seg(u, cue(line, "tallest", 0.85), cue(line, "tallest", 0.85) + 0.05))


@scene
def vo_lightning(ctx, u, t, line):
    """Inside a dark faceted ash cloud, bolts crackle everywhere; a flash counter climbs toward 2,600 per minute."""
    lowpoly_sky(ctx, top=(0.06, 0.06, 0.1), bot=(0.14, 0.12, 0.16), seed=30, t=t)
    plume(ctx, 760, 900, 760, t, 1.0, seed=6, width=1.3, dark=0.55)
    rnd = random.Random(int(t * 8))
    for i in range(3 + int(5 * u)):
        bolt(ctx, rnd.uniform(400, 1100), rnd.uniform(150, 450), rnd.uniform(150, 300), rnd.randint(0, 999))
    k = seg(u, 0.15, cue(line, "flashes", 0.5))
    counter_big(ctx, f"{int(2600 * k):,}", 1520, 420, 110, (0.85, 0.75, 1.0))
    plate(ctx, "FLASHES PER MINUTE", 1520, 500, 28, (0.85, 0.75, 1.0), k)
    plate(ctx, "VOLCANIC LIGHTNING", 1520, 220, 32, SULFUR, seg(u, cue(line, "lightning", 0.35), cue(line, "lightning", 0.35) + 0.06))


@scene
def vo_ocean_boil(ctx, u, t, line):
    """Sea surface boils over a vent; faceted wave rings race across a Pacific map from Tonga to Peru."""
    lowpoly_sky(ctx, seed=31, t=t)
    flat_map(ctx, 200, 160, 1520, 640, alpha=0.95)

    def mp(lo, la, wrap=True):
        lo2 = lo if (lo > 0 or not wrap) else lo + 360
        return 200 + (lo2 - 100) / 220 * 1520, 160 + (60 - la) / 120 * 640
    ctx.save()
    ctx.rectangle(200, 160, 1520, 640)
    ctx.clip()
    ctx.set_source_rgba(0.13, 0.45, 0.6, 1)
    ctx.paint()
    from .earthkit import CONT
    for nm in ("namerica", "samerica", "australia", "eurasia", "japan", "indonesia"):
        ctx.new_path()
        for i, (lo, la) in enumerate(CONT[nm]):
            (ctx.move_to if i == 0 else ctx.line_to)(*mp(lo, la, nm in ("namerica", "samerica", "greenland")))
        ctx.close_path()
        ctx.set_source_rgb(*DARKLAND)
        ctx.fill()
    tx, ty = mp(-175.4, -20.5)
    p = seg(u, 0.1, cue(line, "peru", 0.85))
    for i in range(5):
        r = p * 1100 - i * 70
        if r > 0:
            ctx.set_source_rgba(1, 1, 1, 0.7 - i * 0.12)
            ctx.set_line_width(5)
            ctx.arc(tx, ty, r, 0, 2 * math.pi)
            ctx.stroke()
    ctx.restore()
    ctx.set_source_rgb(*LAVA)
    ctx.arc(tx, ty, 12, 0, 2 * math.pi)
    ctx.fill()
    plate(ctx, "TONGA", tx, ty + 50, 26, EMBER)
    px, py = mp(-76, -12)
    plate(ctx, "PERU", px - 60, py, 26, SULFUR, seg(u, cue(line, "peru", 0.85) - 0.05, cue(line, "peru", 0.85) + 0.03))


# ====================================================================== FIRST DAYS: ASH
@scene
def vo_ash_fall(ctx, u, t, line):
    """A small town under a dimming sky: faceted gray flakes fall endlessly and pile on roofs and cars."""
    k = seg(u, 0.0, 1.0)
    scene_base(ctx, t, top=(0.3 - 0.1 * k, 0.32 - 0.12 * k, 0.36 - 0.12 * k), bot=(0.45, 0.42, 0.4), seed=32, gy=800, gcol=(0.45, 0.43, 0.42))
    for i, x in enumerate((360, 760, 1160, 1560)):
        house(ctx, x, 880, 230, ash=k)
    embers(ctx, t, 160, seed=8, col=(0.75, 0.73, 0.7), alpha=0.95, up=False, size=2.2)
    plate(ctx, "ASH FALL", 960, 140, 40, CREAM, seg(u, 0.05, 0.12))


@scene
def vo_ash_glass(ctx, u, t, line):
    """Magnifying lens over ash: soft campfire ash on the left vs jagged glass shards inside the lens on the right."""
    lowpoly_sky(ctx, seed=33, t=t)
    kc = cue(line, "campfire", 0.5)
    a1 = seg(u, kc - 0.08, kc)
    for i in range(14):
        ctx.set_source_rgba(0.75, 0.73, 0.7, a1 * 0.9)
        ctx.arc(330 + (i % 5) * 60, 500 + (i // 5) * 60 + 6 * math.sin(t + i), 26, 0, 2 * math.pi)
        ctx.fill()
    plate(ctx, "CAMPFIRE ASH: SOFT", 450, 760, 28, CREAM, a1)
    kg = cue(line, "glass", 0.85)
    a2 = 0.3 + 0.7 * seg(u, cue(line, "sharp", 0.7) - 0.08, kg)
    cx, cy, r = 1300, 480, 260
    ctx.save()
    ctx.arc(cx, cy, r, 0, 2 * math.pi)
    ctx.clip()
    ctx.set_source_rgba(0.3, 0.3, 0.33, 1)
    ctx.paint()
    rnd = random.Random(3)
    for i in range(26):
        x, y = cx + rnd.uniform(-220, 220), cy + rnd.uniform(-220, 220)
        s = rnd.uniform(20, 46)
        rot = rnd.uniform(0, 6.28) + t * 0.1
        poly(ctx, [(x + s * math.cos(rot), y + s * math.sin(rot)), (x + s * 0.4 * math.cos(rot + 2.3), y + s * 0.4 * math.sin(rot + 2.3)),
                   (x + s * 0.7 * math.cos(rot + 3.8), y + s * 0.7 * math.sin(rot + 3.8))], shade((0.7, 0.85, 0.9), 0.7 + 0.5 * rnd.random()), a2)
    ctx.restore()
    ctx.set_source_rgb(*COAL)
    ctx.set_line_width(22)
    ctx.arc(cx, cy, r, 0, 2 * math.pi)
    ctx.stroke()
    ctx.set_line_width(36)
    ctx.move_to(cx + r * 0.72, cy + r * 0.72)
    ctx.line_to(cx + r * 1.2, cy + r * 1.2)
    ctx.stroke()
    plate(ctx, "VOLCANIC ASH: ROCK + GLASS", 1300, 830, 28, EMBER, a2)


@scene
def vo_roofs(ctx, u, t, line):
    """Rain hits a roof piled with ash; a weight gauge climbs and the faceted roof sags and caves in."""
    scene_base(ctx, t, top=(0.3, 0.3, 0.34), bot=(0.45, 0.44, 0.44), seed=34, gy=840, gcol=(0.45, 0.43, 0.42))
    kr = cue(line, "rain", 0.35)
    rnd = random.Random(5)
    for i in range(60):
        x = rnd.uniform(0, W)
        y = (rnd.uniform(0, 900) + t * 700) % 900
        ctx.set_source_rgba(0.6, 0.75, 0.9, 0.7 * seg(u, kr - 0.05, kr + 0.05))
        ctx.set_line_width(3)
        ctx.move_to(x, y)
        ctx.line_to(x - 6, y + 26)
        ctx.stroke()
    kc = cue(line, "collapse", 0.85)
    sag = seg(u, kc - 0.1, kc + 0.05)
    house(ctx, 760, 900, 380, ash=1.0, sag=sag)
    k = seg(u, 0.1, kc)
    thermo(ctx, 1450, 760, 420, 0.15 + 0.8 * k, LAVA)
    plate(ctx, "WEIGHT", 1450, 280, 30, LAVA)
    plate(ctx, "WET ASH ~ WET CEMENT", 760, 190, 34, CREAM, seg(u, cue(line, "cement", 0.6), cue(line, "cement", 0.6) + 0.06))


@scene
def vo_breathe(ctx, u, t, line):
    """Two geometric people in a gray haze: one coughs, one puts on a mask before stepping out the door."""
    scene_base(ctx, t, top=(0.35, 0.33, 0.33), bot=(0.5, 0.48, 0.46), seed=35, gy=820, gcol=(0.45, 0.43, 0.42))
    km = cue(line, "masks", 0.5)
    for i in range(30):
        q = (t * 0.2 + i / 30) % 1
        ctx.set_source_rgba(0.7, 0.68, 0.66, 0.35)
        ctx.arc((i * 97) % W, 300 + 400 * q, 30, 0, 2 * math.pi)
        ctx.fill()
    poly(ctx, [(1250, 840), (1450, 840), (1450, 520), (1250, 520)], (0.5, 0.35, 0.28), edge=COAL, lw=4)
    folk(ctx, 700, 860, 170, FOLKC[1], t, rot=0.15 * math.sin(t * 9), arms=0.2)
    plate(ctx, "COUGH!", 700, 470, 30, LAVA, seg(u, 0.1, 0.2))
    folk(ctx, 1150, 860, 170, TEAL, t, mask=u > km, arms=0.6 if u > km - 0.1 else 0)
    plate(ctx, "MASK ON", 1150, 470, 30, TEAL, seg(u, km, km + 0.05))


@scene
def vo_power(ctx, u, t, line):
    """Ash clogs a water tank and sparks fly from a power line; the city skyline windows blink off block by block."""
    scene_base(ctx, t, top=(0.2, 0.2, 0.24), bot=(0.35, 0.33, 0.34), seed=36, gy=820)
    kp = cue(line, "power", 0.55)
    off = seg(u, kp, 0.95)
    rnd = random.Random(2)
    x = 900
    while x < 1850:
        bw, bh = rnd.uniform(70, 120), rnd.uniform(200, 420)
        poly(ctx, [(x, 820), (x + bw - 8, 820), (x + bw - 8, 820 - bh), (x, 820 - bh)], (0.25, 0.25, 0.3))
        dark = (x - 900) / 950 < off
        for wy in range(int(820 - bh + 15), 805, 28):
            for wx in range(int(x + 8), int(x + bw - 20), 22):
                ctx.rectangle(wx, wy, 10, 14)
                ctx.set_source_rgba(*((0.2, 0.2, 0.24) if dark else (1, 0.85, 0.45)), 1)
                ctx.fill()
        x += bw
    poly(ctx, [(200, 820), (420, 820), (420, 560), (200, 560)], (0.4, 0.42, 0.45), edge=COAL, lw=4)
    poly(ctx, [(200, 600), (420, 600), (420, 560), (200, 560)], ASH)
    plate(ctx, "WATER CLOGGED", 310, 500, 26, TEAL, seg(u, cue(line, "water", 0.2), cue(line, "water", 0.2) + 0.06))
    ctx.set_source_rgb(*COAL)
    ctx.set_line_width(4)
    ctx.move_to(500, 400)
    ctx.curve_to(650, 440, 750, 440, 880, 400)
    ctx.stroke()
    if u > kp - 0.1:
        for i in range(6):
            a = i * 1.05 + t * 9
            ctx.set_source_rgba(*SULFUR, 0.9)
            ctx.set_line_width(4)
            ctx.move_to(690, 432)
            ctx.line_to(690 + 30 * math.cos(a), 432 + 30 * math.sin(a))
            ctx.stroke()
    plate(ctx, "POWER OUT", 1350, 300, 34, LAVA, off)


@scene
def vo_planes(ctx, u, t, line):
    """Cut-away jet engine: ash particles stream in, melt into glowing glass blobs on the hot blades, engine sputters."""
    lowpoly_sky(ctx, top=(0.3, 0.3, 0.34), bot=(0.5, 0.45, 0.42), seed=37, t=t)
    poly(ctx, [(500, 300), (1500, 330), (1500, 650), (500, 680)], (0.7, 0.72, 0.76), edge=COAL, lw=5)
    for i in range(8):
        a = t * (12 - 10 * seg(u, 0.7, 0.95)) + i * math.pi / 4
        poly(ctx, [(700, 490), (700 + 150 * math.cos(a), 490 + 150 * math.sin(a)), (700 + 150 * math.cos(a + 0.3), 490 + 150 * math.sin(a + 0.3))], (0.5, 0.52, 0.58))
    poly(ctx, [(1000, 400), (1300, 410), (1300, 570), (1000, 580)], (0.9, 0.45, 0.15))
    rnd = random.Random(4)
    for i in range(30):
        q = (t * 0.6 + rnd.random()) % 1
        x = 300 + q * 900
        y = 490 + rnd.uniform(-130, 130) * (1 - q * 0.5)
        col = ASH if x < 1000 else (1, 0.7, 0.3)
        ctx.set_source_rgba(*col, 0.9)
        ctx.arc(x, y, 6, 0, 2 * math.pi)
        ctx.fill()
    km = cue(line, "melt", 0.5)
    if u > km:
        for i in range(8):
            ctx.set_source_rgba(1, 0.6, 0.2, seg(u, km, km + 0.1))
            ctx.arc(1050 + i * 30, 420 + (i % 3) * 50, 14, 0, 2 * math.pi)
            ctx.fill()
    plate(ctx, "ASH MELTS INSIDE THE ENGINE", 1000, 180, 34, EMBER, seg(u, km, km + 0.06))
    plate(ctx, "ENGINE SHUTDOWN", 1000, 800, 32, LAVA, seg(u, cue(line, "shut", 0.85) - 0.03, cue(line, "shut", 0.85) + 0.04))


@scene
def vo_iceland(ctx, u, t, line):
    """Departure board fills with red CANCELED rows; a small Icelandic volcano icon; then a globe of grounded planes."""
    lowpoly_sky(ctx, seed=38, t=t)
    volcano(ctx, 300, 600, 300, 160, t, seed=12, erupt=0.8, snow=True)
    plume(ctx, 300, 440, 250, t, 1, seed=8, width=0.6)
    plate(ctx, "ICELAND, 2010", 300, 700, 28, CREAM)
    poly(ctx, [(620, 150), (1500, 150), (1500, 760), (620, 760)], (0.08, 0.08, 0.1), edge=SULFUR, lw=4)
    title(ctx, "DEPARTURES", 1060, 225, 50, SULFUR)
    cities = ("LONDON", "PARIS", "ROME", "BERLIN", "MADRID", "OSLO", "VIENNA")
    kc = seg(u, 0.1, cue(line, "flights", 0.5))
    for i, c in enumerate(cities):
        y = 290 + i * 64
        font(ctx, 34)
        ctx.set_source_rgb(*CREAM)
        ctx.move_to(660, y + 12)
        ctx.show_text(c)
        ctx.new_path()
        if i / len(cities) < kc:
            ctx.set_source_rgb(*LAVA)
            ctx.move_to(1180, y + 12)
            ctx.show_text("CANCELED")
            ctx.new_path()
    counter_big(ctx, f"~{int(100000 * kc):,} FLIGHTS", 1060, 840, 60, LAVA)
    kw = cue(line, "world", 0.8)
    if u > kw - 0.1:
        a = seg(u, kw - 0.1, kw)
        dark_globe(ctx, 1720, 420, 160, 20 - t * 10, alpha=a)
        plane(ctx, 1720, 230, 50, 0.3, alpha=a)
        ctx.set_source_rgba(*LAVA, a)
        ctx.set_line_width(10)
        ctx.move_to(1660, 180)
        ctx.line_to(1780, 280)
        ctx.stroke()


@scene
def vo_darkness(ctx, u, t, line):
    """Time-lapse of noon: the sky facets shift orange -> brown -> near black while a clock stays fixed at 12:00."""
    k = seg(u, 0.05, 0.95)
    if k < 0.33:
        top = tuple(lerp(a, b, k / 0.33) for a, b in zip((0.4, 0.6, 0.85), (0.9, 0.5, 0.2)))
    elif k < 0.66:
        top = tuple(lerp(a, b, (k - 0.33) / 0.33) for a, b in zip((0.9, 0.5, 0.2), (0.4, 0.25, 0.15)))
    else:
        top = tuple(lerp(a, b, (k - 0.66) / 0.34) for a, b in zip((0.4, 0.25, 0.15), (0.08, 0.06, 0.06)))
    scene_base(ctx, t, top=top, bot=shade(top, 1.3), seed=39, gy=800)
    sun(ctx, 960, 260, 90, dim=k, alpha=1 - 0.8 * k)
    for x in (400, 760, 1160, 1520):
        house(ctx, x, 860, 120, ash=k)
    poly(ctx, [(1600, 120), (1840, 120), (1840, 230), (1600, 230)], COAL, edge=SULFUR, lw=3)
    title(ctx, "12:00", 1720, 200, 60, SULFUR)
    plate(ctx, "NOON", 1720, 280, 26, SULFUR)


# ====================================================================== VOLCANIC WINTER
@scene
def vo_sulfur(ctx, u, t, line):
    """Ash cloud fades aside; an invisible-gas outline (dashed yellow molecules SO2) drifts up — 'you can't see it'."""
    scene_base(ctx, t, top=(0.25, 0.2, 0.22), seed=40, gy=820)
    volcano(ctx, 600, 830, 600, 380, t, seed=13, erupt=0.5)
    kb = cue(line, "biggest", 0.3)
    plume(ctx, 600, 450, 300, t, 1 - 0.7 * seg(u, kb, kb + 0.2), seed=9)
    kg = cue(line, "gas", 0.55)
    a = seg(u, kg - 0.05, kg + 0.05)
    rnd = random.Random(6)
    for i in range(10):
        q = (t * 0.15 + rnd.random()) % 1
        x, y = 650 + rnd.uniform(0, 900), 700 - q * 600
        ctx.set_dash([6, 6])
        ctx.set_line_width(3)
        for dx in (-22, 0, 22):
            ctx.set_source_rgba(*SULFUR, a * (1 - q))
            ctx.arc(x + dx, y - (12 if dx == 0 else 0), 14 if dx == 0 else 10, 0, 2 * math.pi)
            ctx.stroke()
        ctx.set_dash([])
    ks = cue(line, "sulfur", 0.85)
    title(ctx, "SULFUR DIOXIDE", 1300, 220, 70, SULFUR, seg(u, ks - 0.05, ks + 0.03))
    plate(ctx, "INVISIBLE", 1300, 300, 30, SULFUR, a)


@scene
def vo_aerosol(ctx, u, t, line):
    """High in the faceted sky, gas molecules meet water drops and turn into glinting acid droplets."""
    lowpoly_sky(ctx, top=(0.05, 0.08, 0.2), bot=(0.25, 0.35, 0.5), seed=41, t=t)
    poly(ctx, [(0, 600), (W, 600), (W, 606), (0, 606)], CREAM, 0.5)
    plate(ctx, "HIGH IN THE SKY (STRATOSPHERE)", 960, 120, 30, CREAM, seg(u, 0.05, 0.12))
    km = cue(line, "mixes", 0.35)
    k = seg(u, km, cue(line, "acid", 0.7))
    rnd = random.Random(3)
    for i in range(16):
        x, y = rnd.uniform(200, 1700), rnd.uniform(220, 560)
        mix = max(0, min(1, k * 1.6 - i * 0.03))
        if mix < 1:
            ctx.set_source_rgba(*SULFUR, 1 - mix)
            ctx.arc(x - 30 * (1 - mix), y, 10, 0, 2 * math.pi)
            ctx.fill()
            ctx.set_source_rgba(0.5, 0.8, 1, 1 - mix)
            ctx.arc(x + 30 * (1 - mix), y, 10, 0, 2 * math.pi)
            ctx.fill()
        if mix > 0:
            poly(ctx, [(x, y - 16), (x + 11, y + 6), (x, y + 14), (x - 11, y + 6)], (1, 0.95, 0.6), mix)
    kae = cue(line, "aerosols", 0.85)
    title(ctx, "AEROSOLS", 960, 820, 80, SULFUR, seg(u, kae - 0.05, kae + 0.03))


@scene
def vo_mirror(ctx, u, t, line):
    """Sun rays come down at a faceted mirror-haze layer and bounce back into space; the ground below dims."""
    lowpoly_sky(ctx, top=(0.04, 0.05, 0.12), bot=(0.2, 0.22, 0.3), seed=42, t=t, y1=700)
    poly(ctx, [(0, 700), (W, 700), (W, H), (0, H)], shade((0.4, 0.55, 0.35), 1 - 0.4 * u))
    sun(ctx, 260, 140, 80)
    for i in range(12):
        x = 400 + i * 110
        y = 380 + 20 * math.sin(i)
        poly(ctx, [(x - 40, y), (x, y - 12), (x + 40, y), (x, y + 12)], (0.85, 0.9, 1.0), 0.9)
    k = seg(u, 0.05, 0.9)
    for i in range(6):
        x0 = 330 + i * 230
        q = (t * 0.6 + i * 0.17) % 1
        if q < 0.5:
            x, y = lerp(x0 - 100, x0 + 100, q * 2), lerp(160, 380, q * 2)
        else:
            x, y = lerp(x0 + 100, x0 + 300, (q - 0.5) * 2), lerp(380, 100, (q - 0.5) * 2)
        ctx.set_source_rgba(*SULFUR, 0.95)
        ctx.arc(x, y, 9, 0, 2 * math.pi)
        ctx.fill()
    plate(ctx, "SUNLIGHT BOUNCED BACK TO SPACE", 1150, 200, 30, SULFUR, seg(u, cue(line, "bouncing", 0.45), cue(line, "bouncing", 0.45) + 0.06))
    plate(ctx, "TINY MIRRORS", 960, 470, 28, CREAM, seg(u, cue(line, "mirrors", 0.3), cue(line, "mirrors", 0.3) + 0.06))


@scene
def vo_pinatubo(ctx, u, t, line):
    """Mount Pinatubo, Philippines 1991: a giant plume rises and a tonnage counter climbs to 15 million tons."""
    scene_base(ctx, t, top=(0.25, 0.2, 0.22), seed=43, gy=830, gcol=(0.35, 0.45, 0.3))
    k = seg(u, 0.1, 0.85)
    plume(ctx, 700, 520, 480, t, k, seed=10, width=1.2)
    volcano(ctx, 700, 840, 700, 330, t, seed=14, erupt=k, col=(0.42, 0.4, 0.35))
    plate(ctx, "MOUNT PINATUBO", 1400, 220, 36, CREAM, seg(u, cue(line, "pinatubo", 0.4), cue(line, "pinatubo", 0.4) + 0.06))
    plate(ctx, "PHILIPPINES, 1991", 1400, 290, 28, EMBER, seg(u, cue(line, "philippines", 0.5), cue(line, "philippines", 0.5) + 0.06))
    kf = cue(line, "fifteen", 0.65)
    counter_big(ctx, f"{int(15 * seg(u, kf - 0.15, kf + 0.05))} MILLION TONS", 1400, 480, 64, SULFUR)
    plate(ctx, "SULFUR DIOXIDE", 1400, 550, 26, SULFUR, seg(u, kf - 0.05, kf + 0.05))


@scene
def vo_pinatubo_cool(ctx, u, t, line):
    """A global temperature line chart dips about 1°F after 1991 and slowly recovers; a single volcano icon labels the dip."""
    lowpoly_sky(ctx, seed=44, t=t)
    x0, x1, y0 = 260, 1660, 520
    ctx.set_source_rgb(*CREAM)
    ctx.set_line_width(3)
    ctx.move_to(x0, 220)
    ctx.line_to(x0, 820)
    ctx.line_to(x1, 820)
    ctx.stroke()
    k = seg(u, 0.1, 0.8)
    pts = []
    for i in range(int(60 * k) + 1):
        q = i / 60
        dip = 180 * math.exp(-((q - 0.45) / 0.12) ** 2) if q > 0.3 else 0
        pts.append((x0 + q * (x1 - x0), y0 + dip + 10 * math.sin(q * 30)))
    if len(pts) > 1:
        ctx.new_path()
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.set_source_rgb(*TEAL)
        ctx.set_line_width(7)
        ctx.stroke()
    if k > 0.5:
        xd = x0 + 0.45 * (x1 - x0)
        plate(ctx, "~1°F COOLER", xd, 820 - 90, 32, TEAL, seg(k, 0.5, 0.6))
        poly(ctx, [(xd - 30, 300), (xd + 30, 300), (xd + 10, 260), (xd - 10, 260)], STONE)
    plate(ctx, "1991", x0 + 0.33 * (x1 - x0), 860, 24, CREAM)
    kj = cue(line, "just", 0.85)
    title(ctx, "JUST ONE VOLCANO", W / 2, 170, 70, EMBER, seg(u, kj - 0.05, kj + 0.03))


@scene
def vo_tambora(ctx, u, t, line):
    """A colossal faceted volcano erupts so hard its top blows off; a scale bar compares it to Pinatubo, tiny beside it."""
    scene_base(ctx, t, top=(0.3, 0.15, 0.15), seed=45, gy=840)
    k = seg(u, 0.1, 0.7)
    plume(ctx, 760, 480, 520, t, k, seed=11, width=1.6, dark=0.3)
    volcano(ctx, 760, 850, 1000, 400 - 60 * k, t, seed=15, erupt=k, crater=0.3)
    volcano(ctx, 1600, 850, 220, 90, t, seed=16, erupt=0.4)
    plate(ctx, "PINATUBO", 1600, 700, 22, CREAM, seg(u, 0.4, 0.5))
    plate(ctx, "MOUNT TAMBORA, 1815", 760, 160, 40, EMBER, seg(u, cue(line, "tambora", 0.4), cue(line, "tambora", 0.4) + 0.06))
    plate(ctx, "LARGEST IN RECORDED HISTORY", 760, 240, 28, SULFUR, seg(u, cue(line, "largest", 0.75), cue(line, "largest", 0.75) + 0.06))


@scene
def vo_no_summer(ctx, u, t, line):
    """A New England farm in June 1816: snowflakes fall on green fields; a calendar shows JUNE with a snowflake."""
    scene_base(ctx, t, top=(0.45, 0.5, 0.58), bot=(0.7, 0.72, 0.75), seed=46, gy=760, gcol=LEAF)
    k = seg(u, cue(line, "snow", 0.6) - 0.1, 1.0)
    poly(ctx, [(0, 760), (W, 760), (W, 760 + 120 * k), (0, 760 + 120 * k)], (0.93, 0.94, 0.97), k)
    house(ctx, 600, 820, 220, col=(0.75, 0.25, 0.2), roof=(0.4, 0.4, 0.42), ash=0)
    embers(ctx, t, 90, seed=12, col=(0.95, 0.96, 1.0), alpha=k, up=False)
    poly(ctx, [(1300, 180), (1700, 180), (1700, 560), (1300, 560)], CREAM, edge=COAL, lw=5)
    poly(ctx, [(1300, 180), (1700, 180), (1700, 270), (1300, 270)], TEAL)
    title(ctx, "JUNE 1816", 1500, 250, 50, CREAM)
    for a in range(6):
        ang = a * math.pi / 3
        ctx.set_source_rgb(*TEAL)
        ctx.set_line_width(8)
        ctx.move_to(1500, 420)
        ctx.line_to(1500 + 90 * math.cos(ang), 420 + 90 * math.sin(ang))
        ctx.stroke()
    title(ctx, "THE YEAR WITHOUT A SUMMER", 760, 160, 60, CREAM, seg(u, cue(line, "without", 0.4) - 0.05, cue(line, "without", 0.4) + 0.05), max_w=1100)
    plate(ctx, "NEW YORK + MAINE", 1500, 620, 26, CREAM, seg(u, cue(line, "york", 0.75), cue(line, "york", 0.75) + 0.06))


@scene
def vo_crops(ctx, u, t, line):
    """A wheat field bends and browns under frost; a price tag on a bread loaf jumps up; a family looks at empty plates."""
    scene_base(ctx, t, top=(0.45, 0.5, 0.58), bot=(0.7, 0.72, 0.75), seed=47, gy=760, gcol=(0.4, 0.38, 0.3))
    k = seg(u, 0.05, cue(line, "fields", 0.4) + 0.1)
    for i in range(26):
        wheat(ctx, 60 + i * 34, 780 + (i % 3) * 10, 130, 1 - k, t)
    kp = cue(line, "prices", 0.6)
    pk = seg(u, kp - 0.05, kp + 0.1)
    poly(ctx, [(1250, 560), (1550, 560), (1580, 640), (1220, 640)], (0.8, 0.6, 0.35), edge=COAL, lw=3)
    poly(ctx, [(1400, 560 - 150 * pk), (1560, 560 - 150 * pk), (1560, 490 - 150 * pk), (1400, 490 - 150 * pk)], CREAM, edge=COAL, lw=3)
    title(ctx, f"${1 + int(5 * pk)}", 1480, 548 - 150 * pk, 50, LAVA)
    for j in range(3):
        folk(ctx, 1200 + j * 140, 900, 90, FOLKC[j], t, alpha=seg(u, cue(line, "hungry", 0.85) - 0.1, cue(line, "hungry", 0.85)))
    plate(ctx, "CROPS FROZE", 500, 300, 34, TEAL, seg(u, 0.1, 0.2))


@scene
def vo_frankenstein(ctx, u, t, line):
    """A candle-lit desk on a stormy night: an open book titled FRANKENSTEIN, a quill writing, rain on the window."""
    lowpoly_sky(ctx, top=(0.08, 0.08, 0.12), bot=(0.15, 0.12, 0.12), seed=48, t=t)
    poly(ctx, [(1250, 150), (1750, 150), (1750, 560), (1250, 560)], (0.12, 0.15, 0.22), edge=(0.45, 0.3, 0.2), lw=10)
    rnd = random.Random(1)
    for i in range(30):
        x = rnd.uniform(1260, 1740)
        y = 150 + (rnd.uniform(0, 400) + t * 300) % 400
        ctx.set_source_rgba(0.6, 0.7, 0.9, 0.6)
        ctx.set_line_width(2)
        ctx.move_to(x, y)
        ctx.line_to(x - 4, y + 18)
        ctx.stroke()
    if (t % 4) < 0.12:
        bolt(ctx, 1500, 160, 300, 7)
    poly(ctx, [(0, 700), (W, 700), (W, H), (0, H)], (0.35, 0.22, 0.15))
    poly(ctx, [(520, 560), (960, 600), (960, 760), (520, 720)], CREAM, edge=COAL, lw=3)
    poly(ctx, [(960, 600), (1400, 560), (1400, 720), (960, 760)], shade(CREAM, 0.9), edge=COAL, lw=3)
    kf = cue(line, "frankenstein", 0.5)
    title(ctx, "FRANKENSTEIN", 740, 640, 44, LAVA, seg(u, kf - 0.05, kf + 0.05))
    for j in range(4):
        w = 300 * seg(u, 0.2 + j * 0.15, 0.35 + j * 0.15)
        ctx.set_source_rgba(*COAL, 0.6)
        ctx.rectangle(1010, 620 + j * 28, w, 6)
        ctx.fill()
    qx = 1010 + 300 * ((u * 4) % 1)
    poly(ctx, [(qx, 650), (qx + 20, 520), (qx + 50, 470), (qx + 10, 560)], CREAM)
    fl = 1 + 0.1 * math.sin(t * 13)
    rg = cairo.RadialGradient(360, 560, 2, 360, 560, 260 * fl)
    rg.add_color_stop_rgba(0, 1, 0.8, 0.4, 0.45)
    rg.add_color_stop_rgba(1, 1, 0.6, 0.2, 0)
    ctx.set_source(rg)
    ctx.arc(360, 560, 260 * fl, 0, 2 * math.pi)
    ctx.fill()
    poly(ctx, [(330, 700), (390, 700), (390, 580), (330, 580)], CREAM)
    poly(ctx, [(360, 540 - 10 * fl), (375, 575), (345, 575)], (1, 0.75, 0.3))
    plate(ctx, "MARY SHELLEY, 1816", 740, 440, 30, CREAM, seg(u, cue(line, "shelley", 0.3), cue(line, "shelley", 0.3) + 0.06))


@scene
def vo_mid_sub(ctx, u, t, line):
    """Low-poly subscribe moment: a volcano erupts a shower of red faceted buttons and a bell that rings."""
    scene_base(ctx, t, seed=49, gy=820)
    volcano(ctx, 600, 830, 560, 340, t, seed=17, erupt=1)
    rnd = random.Random(3)
    for i in range(10):
        q = (t * 0.5 + rnd.random()) % 1
        x = 600 + (rnd.random() - 0.5) * 900 * q
        y = 490 - 450 * math.sin(q * math.pi)
        poly(ctx, [(x - 30, y - 16), (x + 30, y - 16), (x + 30, y + 16), (x - 30, y + 16)], LAVA)
        poly(ctx, [(x - 6, y - 8), (x + 8, y), (x - 6, y + 8)], CREAM)
    bx, by = 1450, 420
    rot = math.sin(t * 14) * 0.3 * seg(u, 0.3, 0.4)
    ctx.save()
    ctx.translate(bx, by)
    ctx.rotate(rot)
    poly(ctx, [(-90, 70), (-70, -40), (0, -90), (70, -40), (90, 70)], SULFUR, edge=COAL, lw=5)
    poly(ctx, [(0, -90), (70, -40), (90, 70), (0, 70)], shade(SULFUR, 0.8))
    ctx.restore()
    plate(ctx, "SUBSCRIBE", 1450, 620, 40, LAVA, seg(u, cue(line, "subscribe", 0.4), cue(line, "subscribe", 0.4) + 0.06))


@scene
def vo_all_at_once(ctx, u, t, line):
    """Tambora + Pinatubo icons, then 'x 1,000' and the screen floods with hundreds of erupting mini-volcanoes."""
    lowpoly_sky(ctx, top=(0.2, 0.12, 0.12), seed=50, t=t)
    km = cue(line, "multiply", 0.5)
    a = 1 - seg(u, km, km + 0.1)
    volcano(ctx, 600, 600, 360, 200, t, seed=18, erupt=a, crater=0.3)
    volcano(ctx, 1300, 600, 260, 140, t, seed=19, erupt=a)
    plate(ctx, "TAMBORA", 600, 680, 26, CREAM, a)
    plate(ctx, "PINATUBO", 1300, 680, 26, CREAM, a)
    if u > km:
        k = seg(u, km, 0.95)
        rnd = random.Random(5)
        for i in range(int(160 * k)):
            x, y = rnd.uniform(60, 1860), rnd.uniform(300, 860)
            s = rnd.uniform(30, 60)
            poly(ctx, [(x - s, y), (x + s, y), (x + s * 0.2, y - s * 0.9), (x - s * 0.2, y - s * 0.9)], STONE)
            ctx.set_source_rgba(*EMBER, 0.9)
            ctx.arc(x, y - s, s * 0.25, 0, 2 * math.pi)
            ctx.fill()
        title(ctx, "x 1,000+", W / 2, 220, 140 * pop(u, km), LAVA)


@scene
def vo_blanket(ctx, u, t, line):
    """From orbit: a gray faceted haze blanket spreads over the dark globe until the sunlit side is smothered."""
    lowpoly_sky(ctx, top=(0.04, 0.05, 0.1), bot=(0.08, 0.08, 0.12), seed=51, t=t)
    sun(ctx, 180, 200, 80)
    k = seg(u, cue(line, "blanket", 0.5) - 0.2, 0.95)
    gx, gy, r = 1050, 500, 360
    globe(ctx, gx, gy, r, lon0=-t * 8, lat0=10, alpha=1, night=0.0, glow=False)
    rnd = random.Random(7)
    for i in range(int(90 * k)):
        a = rnd.uniform(0, 2 * math.pi)
        rr = r * math.sqrt(rnd.random()) * 1.02
        x, y = gx + rr * math.cos(a), gy + rr * math.sin(a)
        s = rnd.uniform(40, 80)
        poly(ctx, [(x + s * math.cos(b * 2.1 + i), y + s * math.sin(b * 2.1 + i)) for b in range(3)], shade(ASH, 0.6 + 0.4 * rnd.random()), 0.9)
    plate(ctx, "SUNLIGHT BLOCKED", 1050, 920 - 40, 34, CREAM, seg(u, cue(line, "sunlight", 0.85) - 0.05, cue(line, "sunlight", 0.85) + 0.03))
    plate(ctx, "ONE GEOLOGIST'S PREDICTION", 500, 600, 26, SULFUR, seg(u, 0.05, 0.12))


@scene
def vo_nuclear(ctx, u, t, line):
    """Two bars: 'NUCLEAR WINTER' small, 'ALL VOLCANOES' growing many times taller, cracking the top of the frame."""
    lowpoly_sky(ctx, seed=52, t=t)
    poly(ctx, [(500, 820), (800, 820), (800, 640), (500, 640)], TEAL, edge=COAL, lw=4)
    plate(ctx, "NUCLEAR WINTER", 650, 870, 26, TEAL)
    k = seg(u, cue(line, "many", 0.5) - 0.1, cue(line, "powerful", 0.7) + 0.05)
    h = 180 + 560 * k
    poly(ctx, [(1100, 820), (1400, 820), (1400, 820 - h), (1100, 820 - h)], LAVA, edge=COAL, lw=4)
    plate(ctx, "ALL VOLCANOES", 1250, 870, 26, LAVA)
    if k > 0.6:
        title(ctx, "MANY TIMES MORE", 1250, 820 - h - 30, 50, EMBER, seg(k, 0.6, 0.8))
    plate(ctx, "HE SAID", 300, 200, 28, SULFUR, seg(u, 0.03, 0.1))


@scene
def vo_freeze(ctx, u, t, line):
    """A thermometer plunges; a summer beach scene ices over: umbrella frozen, people in winter coats."""
    k = seg(u, 0.05, 0.9)
    scene_base(ctx, t, top=(lerp(0.4, 0.3, k), lerp(0.6, 0.38, k), lerp(0.8, 0.5, k)), bot=(0.75, 0.8, 0.85), seed=53, gy=760,
               gcol=tuple(lerp(a, b, k) for a, b in zip((0.85, 0.75, 0.5), (0.9, 0.93, 0.97))))
    poly(ctx, [(600, 760), (612, 760), (612, 520), (600, 520)], COAL)
    poly(ctx, [(460, 540), (750, 540), (606, 440)], LAVA if k < 0.5 else (0.75, 0.85, 0.95))
    for i in range(3):
        folk(ctx, 900 + i * 160, 860, 110, (0.3, 0.35, 0.5) if k > 0.5 else FOLKC[i], t * (1 - k), arms=0.1)
    embers(ctx, t, int(80 * k), seed=13, col=(0.95, 0.96, 1.0), alpha=k, up=False)
    thermo(ctx, 1650, 760, 480, 0.85 - 0.75 * k, TEAL if k > 0.5 else LAVA)
    plate(ctx, "SUMMER FEELS LIKE WINTER", 900, 200, 36, TEAL, seg(u, cue(line, "summer", 0.4), cue(line, "summer", 0.4) + 0.06))


@scene
def vo_plants(ctx, u, t, line):
    """A plant leaf with a little factory inside runs on sunlight; the sun dims and the factory stops, the field browns."""
    k = seg(u, 0.1, 0.9)
    scene_base(ctx, t, top=(0.35 - 0.2 * k, 0.45 - 0.3 * k, 0.55 - 0.35 * k), seed=54, gy=780, gcol=tuple(lerp(a, b, k) for a, b in zip(LEAF, (0.4, 0.33, 0.25))))
    sun(ctx, 260, 200, 90, dim=k, alpha=1 - 0.7 * k)
    lx, ly = 900, 450
    col = tuple(lerp(a, b, k) for a, b in zip(LEAF, (0.55, 0.42, 0.25)))
    poly(ctx, [(lx - 300, ly), (lx - 100, ly - 160), (lx + 200, ly - 140), (lx + 320, ly), (lx + 200, ly + 140), (lx - 100, ly + 160)], col, edge=COAL, lw=4)
    poly(ctx, [(lx - 300, ly), (lx + 320, ly), (lx + 200, ly + 140), (lx - 100, ly + 160)], shade(col, 0.85))
    for g in range(3):
        a = t * 3 * (1 - k) + g * 2.1
        cx = lx - 80 + g * 90
        ctx.save()
        ctx.translate(cx, ly)
        ctx.rotate(a)
        poly(ctx, [(-22, -6), (22, -6), (22, 6), (-22, 6)], SULFUR)
        poly(ctx, [(-6, -22), (6, -22), (6, 22), (-6, 22)], SULFUR)
        ctx.restore()
    for i in range(24):
        wheat(ctx, 60 + i * 80, 800, 110, 1 - k, t)
    plate(ctx, "NO SUN = NO FOOD FOR PLANTS", 900, 160 + 40, 32, SULFUR, seg(u, 0.05, 0.12))
    plate(ctx, "CROPS FAIL", 1500, 640, 32, LAVA, seg(u, cue(line, "crops", 0.6), cue(line, "crops", 0.6) + 0.06))


@scene
def vo_plankton(ctx, u, t, line):
    """Underwater: glowing green faceted plankton specks drift under light shafts that fade away one by one."""
    k = seg(u, 0.2, 0.95)
    lowpoly_sky(ctx, top=(0.08, 0.3 - 0.15 * k, 0.4 - 0.2 * k), bot=(0.02, 0.06, 0.12), seed=55, t=t)
    for i in range(5):
        a = 0.25 * (1 - k) * (0.6 + 0.4 * math.sin(t + i))
        poly(ctx, [(300 + i * 330, 0), (420 + i * 330, 0), (520 + i * 330, 900), (240 + i * 330, 900)], (0.7, 0.9, 0.8), a)
    rnd = random.Random(4)
    for i in range(60):
        x = (rnd.uniform(0, W) + t * 20) % W
        y = rnd.uniform(100, 850) + 10 * math.sin(t + i)
        s = rnd.uniform(6, 14)
        poly(ctx, [(x, y - s), (x + s, y), (x, y + s), (x - s, y)], tuple(lerp(a, b, k) for a, b in zip((0.5, 1.0, 0.6), (0.3, 0.35, 0.3))))
    plate(ctx, "PHYTOPLANKTON", 960, 160, 40, (0.5, 1.0, 0.6), seg(u, cue(line, "phytoplankton", 0.6) - 0.05, cue(line, "phytoplankton", 0.6) + 0.04))


@scene
def vo_food_chain(ctx, u, t, line):
    """A faceted food-chain ladder: grass -> rabbit -> fox; each rung grays out and shakes as the one below fails."""
    lowpoly_sky(ctx, seed=56, t=t)
    steps = (("PLANTS", LEAF, "plants"), ("PLANT EATERS", (0.75, 0.65, 0.5), "eat"), ("MEAT EATERS", (0.8, 0.45, 0.25), "those"))
    for i, (lab, col, w) in enumerate(steps):
        fail = seg(u, cue(line, w, 0.2 + i * 0.3), cue(line, w, 0.2 + i * 0.3) + 0.08)
        x = 420 + i * 540
        y = 720 - i * 170
        wob = 8 * math.sin(t * 20) * fail * (1 - seg(u, 0.95, 1))
        c = tuple(lerp(a, b, fail) for a, b in zip(col, (0.45, 0.44, 0.44)))
        poly(ctx, [(x - 200 + wob, y), (x + 200 + wob, y), (x + 170 + wob, y - 130), (x - 170 + wob, y - 130)], c, edge=COAL, lw=4)
        plate(ctx, lab, x + wob, y - 65, 30, col)
        if i < 2:
            poly(ctx, [(x + 230, y - 80), (x + 300, y - 150), (x + 300, y - 110), (x + 330, y - 110), (x + 330, y - 50), (x + 300, y - 50)], CREAM, 0.8)
    plate(ctx, "THE FOOD CHAIN WOBBLES", 960, 160, 36, EMBER, seg(u, cue(line, "wobble", 0.85) - 0.05, cue(line, "wobble", 0.85) + 0.03))


@scene
def vo_acid_rain(ctx, u, t, line):
    """Yellow-tinted rain falls on a forest and a lake; leaves brown with holes, the lake turns sickly yellow-green."""
    k = seg(u, 0.1, 0.95)
    scene_base(ctx, t, top=(0.4, 0.4, 0.3), bot=(0.55, 0.55, 0.4), seed=57, gy=760, gcol=(0.35, 0.4, 0.28))
    poly(ctx, [(1100, 800), (1800, 800), (1750, 880), (1150, 880)], tuple(lerp(a, b, k) for a, b in zip((0.25, 0.5, 0.65), (0.55, 0.6, 0.2))))
    for i in range(9):
        x = 140 + i * 100
        col = tuple(lerp(a, b, k) for a, b in zip(LEAF, (0.55, 0.4, 0.2)))
        poly(ctx, [(x - 6, 800), (x + 6, 800), (x + 6, 720), (x - 6, 720)], (0.4, 0.28, 0.2))
        poly(ctx, [(x - 45, 720), (x + 45, 720), (x, 560)], col)
    rnd = random.Random(8)
    for i in range(80):
        x = rnd.uniform(0, W)
        y = (rnd.uniform(0, 800) + t * 600) % 800
        ctx.set_source_rgba(0.9, 0.9, 0.4, 0.75)
        ctx.set_line_width(3)
        ctx.move_to(x, y)
        ctx.line_to(x - 5, y + 22)
        ctx.stroke()
    plate(ctx, "ACID RAIN", 960, 160, 44, SULFUR, seg(u, cue(line, "acid", 0.45), cue(line, "acid", 0.45) + 0.06))
    plate(ctx, "POISONED LAKE", 1450, 690, 26, SULFUR, seg(u, cue(line, "lakes", 0.9) - 0.05, cue(line, "lakes", 0.9) + 0.03))


# ====================================================================== SURVIVAL
@scene
def vo_survive(ctx, u, t, line):
    """A lone family stands on a ridge under a dark sky; a 'HARDEST TEST' meter bar fills to the top."""
    scene_base(ctx, t, top=(0.12, 0.1, 0.1), bot=(0.25, 0.2, 0.18), seed=58, gy=780)
    for j in range(4):
        folk(ctx, 820 + j * 100, 790, 130 - (j % 2) * 30, FOLKC[j], t * 0.3, mask=True)
    k = seg(u, 0.3, 0.95)
    poly(ctx, [(1500, 760), (1600, 760), (1600, 260), (1500, 260)], COAL, edge=CREAM, lw=4)
    poly(ctx, [(1510, 750), (1590, 750), (1590, 750 - 480 * k), (1510, 750 - 480 * k)], LAVA)
    plate(ctx, "HARDEST TEST EVER", 1550, 200, 30, LAVA, k)
    title(ctx, "COULD WE SURVIVE?", 700, 230, 70, CREAM, seg(u, 0.03, 0.12))


@scene
def vo_shelter(ctx, u, t, line):
    """Cut-away underground shelter: people indoors, purple grow-lights over trays of seedlings, shelves of supplies."""
    lowpoly_sky(ctx, top=(0.1, 0.08, 0.08), bot=(0.18, 0.14, 0.12), seed=59, t=t, y1=300)
    poly(ctx, [(0, 300), (W, 300), (W, H), (0, H)], (0.35, 0.28, 0.22))
    poly(ctx, [(200, 380), (1720, 380), (1720, 860), (200, 860)], (0.75, 0.7, 0.62), edge=COAL, lw=6)
    kl = cue(line, "lights", 0.6)
    a = seg(u, kl - 0.08, kl)
    for i in range(4):
        x = 330 + i * 260
        poly(ctx, [(x - 90, 420), (x + 90, 420), (x + 90, 440), (x - 90, 440)], (0.8, 0.4, 1.0), 0.4 + 0.6 * a)
        poly(ctx, [(x - 90, 440), (x + 90, 440), (x + 140, 700), (x - 140, 700)], (0.8, 0.5, 1.0), 0.15 * a)
        poly(ctx, [(x - 100, 700), (x + 100, 700), (x + 100, 730), (x - 100, 730)], (0.45, 0.3, 0.2))
        for s in range(5):
            sx = x - 80 + s * 40
            hgt = 20 + 40 * seg(u, kl, 1)
            poly(ctx, [(sx - 8, 700), (sx + 8, 700), (sx, 700 - hgt)], LEAF)
    ks = cue(line, "supplies", 0.85)
    for r in range(3):
        for c in range(5):
            poly(ctx, [(1350 + c * 60, 820 - r * 110), (1400 + c * 60, 820 - r * 110), (1400 + c * 60, 760 - r * 110), (1350 + c * 60, 760 - r * 110)],
                 [SULFUR, CREAM, LAVA][(r + c) % 3], seg(u, ks - 0.1, ks))
    folk(ctx, 1200, 850, 110, TEAL, t)
    plate(ctx, "LIFE INDOORS", 960, 340, 30, CREAM, seg(u, 0.05, 0.12))


@scene
def vo_years(ctx, u, t, line):
    """A three-year timeline: ash cloud drops out in days (fast arrow), sulfur haze thins year 1-2-3 until blue sky returns."""
    k = seg(u, cue(line, "sulfur", 0.7) - 0.1, 0.98)
    scene_base(ctx, t, top=(lerp(0.2, 0.35, k), lerp(0.18, 0.6, k), lerp(0.18, 0.85, k)), bot=(0.6, 0.7, 0.75), seed=60, gy=800, gcol=LEAF)
    sun(ctx, 300, 200, 80, dim=1 - k, alpha=0.4 + 0.6 * k)
    ka = cue(line, "ash", 0.35)
    ad = seg(u, ka - 0.05, ka + 0.1)
    embers(ctx, t, int(80 * (1 - ad)), seed=14, col=ASH, up=False, size=2)
    plate(ctx, "ASH: DAYS TO WEEKS", 700, 300, 30, CREAM, seg(u, ka, ka + 0.06))
    for i in range(3):
        x = 900 + i * 300
        a = seg(u, cue(line, "two", 0.85) - 0.2 + i * 0.07, cue(line, "two", 0.85) - 0.12 + i * 0.07)
        poly(ctx, [(x - 120, 500), (x + 120, 500), (x + 120, 560), (x - 120, 560)], SULFUR, (0.9 - 0.3 * i) * a)
        plate(ctx, f"YEAR {i + 1}", x, 610, 24, CREAM, a)
    title(ctx, "THE SKY CLEARS", W / 2, 170, 70, CREAM, seg(u, 0.05, 0.12))


@scene
def vo_co2_myth(ctx, u, t, line):
    """A big MYTH stamp: a smoking volcano vs a city of smokestacks on a seesaw that tips toward the city."""
    lowpoly_sky(ctx, seed=61, t=t)
    kd = cue(line, "don't", 0.85)
    tip = 0.25 * seg(u, kd - 0.05, kd + 0.08)
    ctx.save()
    ctx.translate(960, 640)
    ctx.rotate(tip)
    poly(ctx, [(-600, -14), (600, -14), (600, 14), (-600, 14)], (0.45, 0.35, 0.28), edge=COAL, lw=3)
    volcano(ctx, -400, -14, 260, 160, t, seed=20, erupt=0.5)
    for i in range(4):
        poly(ctx, [(300 + i * 70, -14), (340 + i * 70, -14), (340 + i * 70, -180), (300 + i * 70, -180)], STONE)
        plume(ctx, 320 + i * 70, -190, 120, t, 1, seed=i, width=0.3, dark=0.5)
    ctx.restore()
    poly(ctx, [(900, 760), (1020, 760), (960, 650)], COAL)
    plate(ctx, "VOLCANOES", 560, 820, 28, EMBER)
    plate(ctx, "HUMANS", 1360, 820, 28, TEAL)
    km = cue(line, "myth", 0.2)
    if u > km:
        ctx.save()
        ctx.translate(960, 230)
        ctx.rotate(-0.12)
        k = pop(u, km)
        ctx.scale(k, k)
        poly(ctx, [(-220, -70), (220, -70), (220, 70), (-220, 70)], (0, 0, 0), 0)
        title(ctx, "MYTH", 0, 40, 120, LAVA)
        ctx.restore()


@scene
def vo_co2_numbers(ctx, u, t, line):
    """Two stacks of faceted CO2 blocks: volcanoes under 1 billion tons, humans a towering 35+ billion."""
    lowpoly_sky(ctx, seed=62, t=t)
    kv = cue(line, "volcanoes", 0.2)
    kh = cue(line, "humans", 0.7)
    poly(ctx, [(420, 820), (620, 820), (620, 800), (420, 800)], EMBER, seg(u, kv, kv + 0.06), edge=COAL, lw=3)
    plate(ctx, "VOLCANOES: < 1 BILLION TONS", 520, 870, 24, EMBER, seg(u, kv, kv + 0.06))
    k = seg(u, kh - 0.05, kh + 0.2)
    n = int(35 * k)
    for i in range(n):
        y = 820 - (i + 1) * 17
        poly(ctx, [(1100, y + 15), (1400, y + 15), (1400, y), (1100, y)], shade(TEAL, 0.85 + 0.15 * (i % 2)), edge=COAL, lw=1.5)
    plate(ctx, "HUMANS: 35+ BILLION TONS", 1250, 870, 24, TEAL, k)
    title(ctx, "CO2 PER YEAR", W / 2, 150, 70, CREAM, seg(u, 0.03, 0.1))


@scene
def vo_co2_hours(ctx, u, t, line):
    """A stopwatch sweeps only a few hours on a 24h dial while a giant eruption briefly matches the human-emissions bar."""
    lowpoly_sky(ctx, seed=63, t=t)
    cx, cy, r = 600, 480, 240
    poly(ctx, [(cx + r * math.cos(a * math.pi / 12), cy + r * math.sin(a * math.pi / 12)) for a in range(24)], CREAM, edge=COAL, lw=6)
    k = seg(u, cue(line, "hours", 0.85) - 0.3, cue(line, "hours", 0.85))
    ctx.move_to(cx, cy)
    ctx.arc(cx, cy, r - 20, -math.pi / 2, -math.pi / 2 + 2 * math.pi * 4 / 24 * k)
    ctx.close_path()
    ctx.set_source_rgba(*LAVA, 0.8)
    ctx.fill()
    plate(ctx, "A FEW HOURS", cx, cy + r + 60, 30, LAVA, k)
    volcano(ctx, 1350, 800, 400, 260, t, seed=21, erupt=1)
    plume(ctx, 1350, 540, 360, t, 1 - 0.8 * seg(u, 0.8, 1), seed=12, width=1)
    plate(ctx, "ONLY THE BIGGEST ERUPTIONS", 1350, 180, 30, EMBER, seg(u, cue(line, "biggest", 0.3), cue(line, "biggest", 0.3) + 0.06))


# ====================================================================== COULD IT HAPPEN?
@scene
def vo_possible(ctx, u, t, line):
    """A giant red 'NO' stamps over a globe dotted with sleeping volcanoes; a relieved person exhales."""
    lowpoly_sky(ctx, top=(0.08, 0.09, 0.14), bot=(0.12, 0.1, 0.14), seed=64, t=t)
    dark_globe(ctx, 760, 500, 340, -t * 8 + 60, dots=0.4, t=t)
    kn = cue(line, "no", 0.9)
    if u > kn - 0.08:
        title(ctx, "NO!", 760, 560, 220 * pop(u, kn - 0.08), LAVA)
    folk(ctx, 1500, 820, 180, TEAL, t, arms=seg(u, kn - 0.05, kn + 0.1))
    plate(ctx, "PHEW", 1500, 520, 30, TEAL, seg(u, kn, kn + 0.06))


@scene
def vo_separate(ctx, u, t, line):
    """Cut-away: three volcanoes, each with its own separate magma chamber and pipe — a crossed-out 'shared tank' below."""
    lowpoly_sky(ctx, seed=65, t=t, y1=520)
    poly(ctx, [(0, 520), (W, 520), (W, H), (0, H)], (0.4, 0.33, 0.28))
    for i, x in enumerate((400, 960, 1520)):
        volcano(ctx, x, 530, 380, 230, t, seed=22 + i)
        k = seg(u, cue(line, "own", 0.25) + i * 0.05, cue(line, "own", 0.25) + 0.1 + i * 0.05)
        poly(ctx, [(x - 14, 530), (x + 14, 530), (x + 14, 700), (x - 14, 700)], EMBER, k)
        ctx.save()
        ctx.translate(x, 760)
        ctx.scale(1.6, 1)
        ctx.arc(0, 0, 70, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgba(*EMBER, k)
        ctx.fill()
    ks = cue(line, "share", 0.65)
    a = seg(u, ks - 0.05, ks + 0.05)
    poly(ctx, [(400, 950), (1520, 950), (1520, 1010), (400, 1010)], LAVA, 0.35 * a, edge=LAVA, lw=3)
    ctx.set_source_rgba(*CREAM, a)
    ctx.set_line_width(10)
    ctx.move_to(400, 930)
    ctx.line_to(1520, 1030)
    ctx.stroke()
    plate(ctx, "EACH HAS ITS OWN MAGMA", W / 2, 140, 36, EMBER, seg(u, 0.1, 0.2))


@scene
def vo_rare(ctx, u, t, line):
    """Two close volcanoes within a 6-mile bracket erupt together; a big question mark hovers between cause arrows."""
    scene_base(ctx, t, seed=66, gy=800)
    k = seg(u, 0.15, 0.4)
    for i, x in enumerate((700, 1200)):
        plume(ctx, x, 800 - 260, 300, t, k, seed=13 + i, width=0.8)
        volcano(ctx, x, 810, 420, 260, t, seed=25 + i, erupt=k)
    ctx.set_source_rgb(*CREAM)
    ctx.set_line_width(4)
    ctx.move_to(700, 880)
    ctx.line_to(1200, 880)
    ctx.stroke()
    plate(ctx, "VERY CLOSE (~6 MILES)", 950, 880, 24, CREAM, k)
    kc = cue(line, "caused", 0.85)
    title(ctx, "?", 950, 360, 200 * pop(u, kc - 0.1), SULFUR)
    plate(ctx, "ONLY A FEW CASES", 950, 150, 34, EMBER, seg(u, cue(line, "few", 0.3), cue(line, "few", 0.3) + 0.06))


@scene
def vo_yellowstone(ctx, u, t, line):
    """Yellowstone: geysers puff over a huge flat caldera outline; a timeline arrow points back 631,000 years."""
    scene_base(ctx, t, top=(0.35, 0.5, 0.65), bot=(0.7, 0.75, 0.7), seed=67, gy=700, gcol=(0.45, 0.5, 0.35))
    ctx.save()
    ctx.translate(960, 760)
    ctx.scale(2.6, 0.5)
    ctx.arc(0, 0, 300, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgba(*SULFUR, 0.9)
    ctx.set_line_width(8)
    ctx.set_dash([24, 14])
    ctx.stroke()
    ctx.set_dash([])
    for i, x in enumerate((700, 1000, 1250)):
        q = (t * 0.7 + i * 0.3) % 1
        h = 260 * math.sin(q * math.pi)
        poly(ctx, [(x - 14, 760), (x + 14, 760), (x + 40, 760 - h), (x - 40, 760 - h)], (0.9, 0.93, 0.97), 0.85)
    plate(ctx, "YELLOWSTONE SUPERVOLCANO", 960, 160, 40, SULFUR, seg(u, cue(line, "yellowstone", 0.2), cue(line, "yellowstone", 0.2) + 0.06))
    kn = cue(line, "thirty", 0.75)
    a = seg(u, kn - 0.1, kn + 0.05)
    ctx.set_source_rgba(*CREAM, a)
    ctx.set_line_width(6)
    ctx.move_to(1600, 400)
    ctx.line_to(400, 400)
    ctx.stroke()
    poly(ctx, [(380, 400), (420, 380), (420, 420)], CREAM, a)
    title(ctx, "~631,000 YEARS AGO", 1000, 370, 56, CREAM, a)


@scene
def vo_odds(ctx, u, t, line):
    """A wall of 730,000 tiny tiles zooms out; a single glowing red tile represents the yearly odds."""
    lowpoly_sky(ctx, seed=68, t=t)
    z = lerp(6, 1, seg(u, 0.1, 0.8))
    ctx.save()
    ctx.translate(960, 480)
    ctx.scale(z, z)
    for i in range(-30, 31):
        for j in range(-16, 17):
            if i == 3 and j == -2:
                continue
            ctx.rectangle(i * 14 - 6, j * 14 - 6, 12, 12)
    ctx.set_source_rgba(*STONE, 0.9)
    ctx.fill()
    ctx.rectangle(3 * 14 - 6, -2 * 14 - 6, 12, 12)
    ctx.set_source_rgb(*LAVA)
    ctx.fill()
    ctx.restore()
    k = seg(u, cue(line, "seven", 0.75) - 0.05, cue(line, "seven", 0.75) + 0.05)
    poly(ctx, [(560, 760), (1360, 760), (1360, 880), (560, 880)], COAL, 0.85 * k, edge=LAVA, lw=4)
    title(ctx, "1 IN 730,000", 960, 850, 80, LAVA, k)
    plate(ctx, "PER YEAR (USGS)", 960, 150, 30, CREAM, k)


@scene
def vo_watch(ctx, u, t, line):
    """A volcano wired with sensors; a satellite passes overhead; a monitoring screen shows a live tremor line."""
    scene_base(ctx, t, seed=69, gy=800)
    volcano(ctx, 600, 810, 640, 380, t, seed=30)
    for x, y in ((480, 640), (620, 520), (760, 700)):
        poly(ctx, [(x - 14, y), (x + 14, y), (x, y - 26)], SULFUR)
        if (t * 2 + x) % 1 < 0.5:
            ctx.set_source_rgba(*LAVA, 0.9)
            ctx.arc(x, y - 32, 6, 0, 2 * math.pi)
            ctx.fill()
    sx = 300 + (t * 90) % (W - 600)
    poly(ctx, [(sx - 30, 190), (sx + 30, 190), (sx + 30, 220), (sx - 30, 220)], CREAM)
    poly(ctx, [(sx - 100, 200), (sx - 40, 200), (sx - 40, 210), (sx - 100, 210)], TEAL)
    poly(ctx, [(sx + 40, 200), (sx + 100, 200), (sx + 100, 210), (sx + 40, 210)], TEAL)
    poly(ctx, [(1150, 300), (1750, 300), (1750, 700), (1150, 700)], COAL, edge=TEAL, lw=5)
    ctx.new_path()
    for i in range(110):
        x = 1170 + i * 5
        ctx.line_to(x, 500 + 30 * math.sin(i * 0.8 + t * 8) * (0.4 + 0.6 * abs(math.sin(i * 0.1 + t))))
    ctx.set_source_rgb(*TEAL)
    ctx.set_line_width(3)
    ctx.stroke()
    plate(ctx, "MONITORED 24/7", 1450, 250, 30, TEAL, seg(u, 0.05, 0.12))
    plate(ctx, "EARLY WARNINGS", 1450, 760, 28, SULFUR, seg(u, cue(line, "warn", 0.8), cue(line, "warn", 0.8) + 0.06))


# ====================================================================== GOOD SIDE
@scene
def vo_good_side(ctx, u, t, line):
    """The scene flips from gray to green: a gentle volcano wears a ring of farms, trees and a rainbow."""
    k = seg(u, 0.1, 0.6)
    scene_base(ctx, t, top=(lerp(0.2, 0.4, k), lerp(0.2, 0.65, k), lerp(0.25, 0.85, k)), bot=(0.75, 0.85, 0.8), seed=70, gy=780,
               gcol=tuple(lerp(a, b, k) for a, b in zip(BASALT, LEAF)))
    volcano(ctx, 960, 790, 800, 400, t, seed=31, col=tuple(lerp(a, b, k * 0.6) for a, b in zip(STONE, (0.35, 0.5, 0.3))))
    for i in range(7):
        ctx.set_source_rgba(*[(1, 0.4, 0.3), (1, 0.7, 0.3), (1, 0.95, 0.4), (0.4, 0.85, 0.4), (0.3, 0.6, 1), (0.5, 0.4, 0.9), (0.8, 0.5, 0.9)][i], 0.6 * k)
        ctx.set_line_width(16)
        ctx.arc(960, 900, 820 - i * 16, math.pi * 1.05, math.pi * 1.95)
        ctx.stroke()
    plate(ctx, "VOLCANOES MAKE LIFE POSSIBLE", 960, 150, 34, LEAF, seg(u, cue(line, "life", 0.6), cue(line, "life", 0.6) + 0.06))


@scene
def vo_soil(ctx, u, t, line):
    """Soil cross-section: black basalt chunks crumble into rich dark soil; crops sprout fast on top."""
    lowpoly_sky(ctx, top=(0.4, 0.65, 0.85), bot=(0.8, 0.88, 0.9), seed=71, t=t, y1=500)
    k = seg(u, 0.05, 0.85)
    poly(ctx, [(0, 500), (W, 500), (W, H), (0, H)], (0.25, 0.18, 0.14))
    rnd = random.Random(5)
    for i in range(40):
        x, y = rnd.uniform(0, W), rnd.uniform(560, 1050)
        s = 40 * (1 - k) + 6
        poly(ctx, [(x + s * math.cos(a), y + s * math.sin(a)) for a in (0, 1.3, 2.6, 3.9, 5.1)], BASALT)
    for i in range(24):
        wheat(ctx, 60 + i * 80, 510, 30 + 120 * k, min(1, k * 1.5), t)
    plate(ctx, "RICHEST FARM SOIL", 960, 160, 40, LEAF, seg(u, cue(line, "soil", 0.8) - 0.05, cue(line, "soil", 0.8) + 0.03))


@scene
def vo_new_land(ctx, u, t, line):
    """A faceted island rises out of the sea as lava hardens; labels HAWAII and ICELAND pop on two mini islands."""
    lowpoly_sky(ctx, top=(0.3, 0.55, 0.8), bot=(0.75, 0.85, 0.9), seed=72, t=t, y1=620)
    poly(ctx, [(0, 620), (W, 620), (W, H), (0, H)], (0.15, 0.45, 0.6))
    k = seg(u, 0.05, 0.6)
    volcano(ctx, 760, 640, 700, 60 + 280 * k, t, seed=32, erupt=0.6 * (1 - seg(u, 0.6, 0.9)))
    poly(ctx, [(380, 640), (1140, 640), (1100, 660), (420, 660)], (0.9, 0.85, 0.65))
    kh = cue(line, "hawaii", 0.6)
    ki = cue(line, "iceland", 0.75)
    volcano(ctx, 1400, 640, 240, 110 * seg(u, kh - 0.05, kh + 0.05) + 1, t, seed=33, col=(0.3, 0.45, 0.3))
    plate(ctx, "HAWAII", 1400, 470, 26, LEAF, seg(u, kh, kh + 0.06))
    volcano(ctx, 1720, 640, 220, 100 * seg(u, ki - 0.05, ki + 0.05) + 1, t, seed=34, snow=True)
    plate(ctx, "ICELAND", 1720, 470, 26, CREAM, seg(u, ki, ki + 0.06))
    plate(ctx, "BRAND NEW LAND", 760, 160, 36, EMBER, seg(u, 0.1, 0.2))


@scene
def vo_air_water(ctx, u, t, line):
    """Young Earth billions of years ago: volcanoes puff gases; rain falls and oceans fill the low-poly basins; a blue sky appears."""
    k = seg(u, 0.1, 0.95)
    scene_base(ctx, t, top=(lerp(0.35, 0.3, k), lerp(0.2, 0.55, k), lerp(0.15, 0.85, k)), bot=(lerp(0.5, 0.7, k), lerp(0.3, 0.8, k), lerp(0.2, 0.9, k)), seed=73, gy=0)
    poly(ctx, [(0, 700), (W, 700), (W, H), (0, H)], (0.35, 0.25, 0.22))
    wl = 900 - 180 * k
    poly(ctx, [(0, wl), (W, wl), (W, H), (0, H)], (0.15, 0.45, 0.65), min(1, k * 2))
    for i, x in enumerate((300, 900, 1500)):
        volcano(ctx, x, 760, 380, 220, t, seed=35 + i, erupt=0.5 * (1 - k))
        plume(ctx, x, 540, 260, t, 1 - 0.7 * k, seed=20 + i, width=0.6, col=(0.8, 0.8, 0.85))
    plate(ctx, "BILLIONS OF YEARS AGO", 960, 140, 34, CREAM, seg(u, cue(line, "billions", 0.15), cue(line, "billions", 0.15) + 0.06))
    plate(ctx, "AIR + OCEANS", 960, 220, 32, TEAL, seg(u, cue(line, "oceans", 0.8) - 0.05, cue(line, "oceans", 0.8) + 0.03))


# ====================================================================== RECAP + END
def recap_card(ctx, u, line, items):
    for i, (w, lab, col, draw) in enumerate(items):
        k = seg(u, cue(line, w, 0.15 + i * 0.25), cue(line, w, 0.15 + i * 0.25) + 0.06)
        x = 260 + i * 470
        poly(ctx, [(x - 200, 300), (x + 200, 300), (x + 200, 720), (x - 200, 720)], (0.15, 0.14, 0.16), k, edge=col, lw=5)
        if k > 0:
            draw(x, 520, k)
        plate(ctx, lab, x, 780, 26, col, k)


@scene
def vo_recap1(ctx, u, t, line):
    """Recap 1: four faceted cards — quake lines, lava, ash cloud, lightning — flip in as named."""
    lowpoly_sky(ctx, seed=74, t=t)
    title(ctx, "RECAP", W / 2, 180, 90, EMBER, pop(u, 0.0, 0.06))

    def quake(x, y, k):
        ctx.new_path()
        for j in range(60):
            ctx.line_to(x - 170 + j * 6, y + 50 * math.sin(j * 1.1 + t * 20) * k)
        ctx.set_source_rgba(*LAVA, k)
        ctx.set_line_width(4)
        ctx.stroke()

    def lava(x, y, k):
        volcano(ctx, x, y + 150, 300, 220, t, seed=40, erupt=k)

    def ashc(x, y, k):
        plume(ctx, x, y + 150, 280, t, k, seed=30, width=0.7)

    def light(x, y, k):
        plume(ctx, x, y + 150, 260, t, 1, seed=31, width=0.7, dark=0.6)
        bolt(ctx, x, y - 120, 220, int(t * 6), alpha=k)
    recap_card(ctx, u, line, [("earthquakes", "EARTHQUAKES", LAVA, quake), ("lava", "LAVA", EMBER, lava),
                              ("ash", "ASH STORMS", ASH, ashc), ("lightning", "LIGHTNING", (0.85, 0.75, 1.0), light)])


@scene
def vo_recap2(ctx, u, t, line):
    """Recap 2: the sun dims behind sulfur haze and a frosty planet icon appears with 'VOLCANIC WINTER'."""
    k = seg(u, 0.1, 0.8)
    lowpoly_sky(ctx, top=(0.3 - 0.15 * k, 0.35 - 0.2 * k, 0.45 - 0.25 * k), seed=75, t=t)
    sun(ctx, 600, 450, 160, dim=k)
    for i in range(10):
        poly(ctx, [(400 + i * 50, 380 + 30 * math.sin(i)), (460 + i * 50, 360), (480 + i * 50, 420)], SULFUR, 0.6 * k)
    kw = cue(line, "winter", 0.6)
    a = seg(u, kw - 0.05, kw + 0.06)
    globe(ctx, 1350, 450, 230, lon0=-t * 8, lat0=20, sea=(0.6, 0.7, 0.8), land=(0.92, 0.94, 0.97), alpha=a, glow=False)
    title(ctx, "VOLCANIC WINTER", 1350, 790, 70, TEAL, a)


@scene
def vo_recap3(ctx, u, t, line):
    """Recap 3: three check plates — 'BASICALLY IMPOSSIBLE', 'SKIES CLEAR IN YEARS', 'VOLCANOES KEEP EARTH ALIVE' — over a green island."""
    scene_base(ctx, t, top=(0.35, 0.6, 0.85), bot=(0.75, 0.85, 0.85), seed=76, gy=800, gcol=LEAF)
    volcano(ctx, 1500, 810, 500, 260, t, seed=41, col=(0.35, 0.5, 0.3))
    rows = (("impossible", "BASICALLY IMPOSSIBLE"), ("clear", "SKIES CLEAR IN A FEW YEARS"), ("alive", "VOLCANOES HELP KEEP EARTH ALIVE"))
    for i, (w, lab) in enumerate(rows):
        k = seg(u, cue(line, w, 0.2 + i * 0.3), cue(line, w, 0.2 + i * 0.3) + 0.06)
        y = 300 + i * 160
        poly(ctx, [(200, y - 40), (280, y - 40), (280, y + 40), (200, y + 40)], LEAF, k, edge=COAL, lw=3)
        ctx.set_source_rgba(*CREAM, k)
        ctx.set_line_width(8)
        ctx.move_to(215, y)
        ctx.line_to(235, y + 20)
        ctx.line_to(268, y - 24)
        ctx.stroke()
        plate(ctx, lab, 700, y, 32, LEAF, k)


@scene
def vo_end_q(ctx, u, t, line):
    """A faceted Kilauea scene with a lava lake and a viewing platform; two buttons 'YES!' and 'NO WAY' wait for votes."""
    scene_base(ctx, t, top=(0.25, 0.18, 0.25), seed=77, gy=800)
    ctx.save()
    ctx.translate(800, 760)
    ctx.scale(3, 0.6)
    ctx.arc(0, 0, 160, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(*LAVA)
    ctx.fill()
    for i in range(12):
        ctx.set_source_rgba(*SULFUR, 0.8)
        ctx.arc(400 + i * 70, 760 + 25 * math.sin(t * 2 + i), 8, 0, 2 * math.pi)
        ctx.fill()
    poly(ctx, [(1250, 760), (1650, 760), (1650, 780), (1250, 780)], COAL)
    for j in range(3):
        folk(ctx, 1320 + j * 110, 760, 100, FOLKC[j], t * 0.5)
    plate(ctx, "KILAUEA, HAWAII", 800, 620, 30, EMBER, seg(u, cue(line, "kilauea", 0.4), cue(line, "kilauea", 0.4) + 0.06))
    kc = cue(line, "comments", 0.9)
    a = seg(u, kc - 0.1, kc)
    plate(ctx, "YES, I'D GO!", 600, 200, 40, LEAF, a)
    plate(ctx, "NO WAY!", 1300, 200, 40, LAVA, a)


@scene
def vo_end_sub(ctx, u, t, line):
    """A calm, cooled low-poly volcano at sunset; the subscribe button lands and a person waves goodbye."""
    scene_base(ctx, t, top=(0.85, 0.45, 0.3), bot=(0.95, 0.75, 0.5), seed=78, gy=800, gcol=(0.35, 0.3, 0.3))
    sun(ctx, 1600, 330, 110)
    volcano(ctx, 760, 810, 800, 380, t, seed=42, col=(0.45, 0.35, 0.35))
    folk(ctx, 1200, 860, 140, TEAL, t, arms=0.6 + 0.4 * math.sin(t * 8) * seg(u, 0.5, 0.7))
    from .draw import subscribe_button
    ks = cue(line, "subscribe", 0.1)
    if u > ks:
        subscribe_button(ctx, W / 2, 230, seg(u, ks, ks + 0.45))
    title(ctx, "SEE YOU THERE!", W / 2, 420, 60, CREAM, seg(u, 0.78, 0.85))


# ====================================================================== THUMBNAILS
@scene
def thumb_vo(ctx, th):
    """Thumbnail A: a dark planet ringed by dozens of erupting volcano flares; bold title left."""
    lowpoly_sky(ctx, top=(0.06, 0.05, 0.08), bot=(0.18, 0.08, 0.06), seed=90)
    gx, gy, r = 1380, 560, 400
    dark_globe(ctx, gx, gy, r, 120, 10, dots=1.0, t=0.3)
    for i in range(26):
        a = i * 2 * math.pi / 26
        x, y = gx + r * math.cos(a), gy + r * math.sin(a)
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(a + math.pi / 2)
        poly(ctx, [(-26, 6), (26, 6), (10, -40), (-10, -40)], BASALT)
        poly(ctx, [(-10, -40), (10, -40), (0, -110 - 40 * (i % 3))], EMBER)
        poly(ctx, [(-5, -40), (5, -40), (0, -80 - 30 * (i % 3))], SULFUR)
        ctx.restore()
    embers(ctx, 1.0, 70, seed=3, x0=900, alpha=1)
    title(ctx, "WHAT IF", 70, 300, 140, CREAM, anchor="l")
    title(ctx, "EVERY", 70, 480, 170, EMBER, anchor="l", max_w=760)
    title(ctx, "VOLCANO", 70, 660, 150, LAVA, anchor="l", max_w=760)
    title(ctx, "ERUPTED?", 70, 830, 140, SULFUR, anchor="l", max_w=760)


@scene
def thumb_vo_b(ctx, th):
    """Thumbnail B: a giant low-poly eruption over a tiny city, lightning in the plume, title top and bottom."""
    lowpoly_sky(ctx, top=(0.15, 0.08, 0.1), bot=(0.45, 0.2, 0.12), seed=91)
    plume(ctx, 960, 560, 520, 0.8, 1.0, seed=7, width=1.6, dark=0.45)
    bolt(ctx, 820, 160, 260, 5)
    bolt(ctx, 1120, 200, 220, 9)
    volcano(ctx, 960, 900, 1100, 400, 0.8, seed=8, erupt=1.0, crater=0.22)
    ground(ctx, 900, BASALT, seed=4)
    for i in range(10):
        house(ctx, 120 + i * 180, 960, 60 + (i % 3) * 10)
    embers(ctx, 0.5, 80, seed=6, alpha=1)
    title(ctx, "EVERY VOLCANO AT ONCE", W / 2, 160, 120, SULFUR, max_w=1800)
    title(ctx, "WHAT WOULD HAPPEN?", W / 2, 1040, 100, CREAM, max_w=1700)
