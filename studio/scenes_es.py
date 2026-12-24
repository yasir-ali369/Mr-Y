"""Video 002 — What If Earth Stopped Spinning? One scene per narration line; each acts out its sentence.
Look: flat paper-map style (earthkit), ocean teal / land green / sand, navy outlines — nothing like video 001.
Keep content above y≈880 (captions live below)."""
import math
import random

import cairocffi as cairo

from .draw import W, H, lerp, seg, _rr, astronaut, clock, moon
from .earthkit import (CORAL, INK, LAND, LAND_D, LEMON, MINT, PAPER, SAND, SEA, SEA_D, SKY_B, SKY_T, SUNY, ICE,
                       arrow_fat, big, big_wave, car, chip, cloud, flat_map, font, gauge, globe, hills, house,
                       latlon_xy, panel, person, pop, sky, skyline, sun_disc, thermometer, tree, wind_streaks)
from .scenes import cue, scene

FOLK = [CORAL, (0.35, 0.6, 0.95), LEMON, (0.6, 0.45, 0.85), MINT, (0.95, 0.6, 0.2)]


def zoom(ctx, z, cx=W / 2, cy=H / 2):
    ctx.translate(cx, cy)
    ctx.scale(z, z)
    ctx.translate(-cx, -cy)


def ground_day(ctx, t, y=700, hill=LAND, far=(0.55, 0.8, 0.5), top=SKY_T, bot=SKY_B, sunpos=None):
    sky(ctx, top, bot)
    if sunpos:
        sun_disc(ctx, sunpos[0], sunpos[1], 70, t)
    hills(ctx, y - 90, far, 50, 0.8, 1.0)
    hills(ctx, y, hill, 30, 1.3, 2.0)


def spin_arrow(ctx, x, y, rx, ry, u, col=LEMON, a=1.0):
    """curved arrow showing the eastward spin under/over a globe"""
    ctx.new_path()
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1, ry / rx)
    a0, a1 = math.pi * 0.15, math.pi * 0.85
    ctx.arc(0, 0, rx, a0, a1)
    ctx.restore()
    ctx.set_source_rgba(*col, a)
    ctx.set_line_width(14)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()
    # head at the right end (spin goes left -> right on the front side)
    hx, hy = x + rx * math.cos(math.pi * 0.15), y + ry * math.sin(math.pi * 0.15)
    ctx.save()
    ctx.translate(hx, hy)
    ctx.rotate(-0.55)
    ctx.move_to(18, 0)
    ctx.line_to(-22, -24)
    ctx.line_to(-22, 24)
    ctx.close_path()
    ctx.set_source_rgba(*col, a)
    ctx.fill()
    ctx.restore()


# ====================================================================== HOOK
@scene
def es_hook_globe(ctx, u, t, line):
    """Earth spins fast… then screeches to a halt on 'stopped'; brake lines + skid sparks."""
    ks = cue(line, "stopped", 0.7)
    spin_amt = t * 40 if u < ks else ks * line.get("_d", 4) * 40 + 8 * (1 - math.exp(-(u - ks) * 30))
    z = lerp(0.9, 1.08, u)
    ctx.save()
    zoom(ctx, z)
    shake = 10 * math.exp(-(u - ks) * 18) * math.sin(t * 70) if u > ks else 0
    globe(ctx, W / 2 + shake, 470, 330, lon0=-spin_amt, lat0=20, equator=True)
    if u < ks:
        spin_arrow(ctx, W / 2, 470, 420, 120, u, a=0.9)
    ctx.restore()
    if u > ks:
        k = seg(u, ks, ks + 0.06)
        for i in range(7):                                # skid sparks off the equator
            a = -0.5 + i * 0.16
            L = 120 * k
            x0, y0 = W / 2 + 330 * math.cos(a), 470 + 330 * math.sin(a)
            ctx.set_source_rgba(*LEMON, 1 - seg(u, ks + 0.1, 1))
            ctx.set_line_width(6)
            ctx.move_to(x0, y0)
            ctx.line_to(x0 + L * math.cos(a), y0 + L * math.sin(a))
            ctx.stroke()
        big(ctx, "STOP!", W / 2, 165, 130 * pop(u, ks), CORAL)


@scene
def es_hook_flung(ctx, u, t, line):
    """Townsfolk fly up into the air; the sea lifts out of its bed like a blanket."""
    ground_day(ctx, t)
    kf = cue(line, "flying", 0.3)
    ko = cue(line, "oceans", 0.6)
    # sea on the right lifts like a blanket
    lift = seg(u, ko, ko + 0.25)
    ctx.new_path()
    ctx.move_to(1150, 760)
    for i in range(0, 21):
        xx = 1150 + i * 40
        ctx.line_to(xx, 720 - lift * (220 + 60 * math.sin(i * 0.5 + t * 3)) * math.sin(i / 20 * math.pi))
    ctx.line_to(1950, 760)
    ctx.line_to(1950, H)
    ctx.line_to(1150, H)
    ctx.close_path()
    ctx.set_source_rgb(*SEA)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(4)
    ctx.stroke()
    if lift > 0.3:
        big(ctx, "?", 1560, 380 - lift * 40, 120, LEMON)
    for i in range(5):
        k = seg(u, kf + i * 0.03, kf + 0.35 + i * 0.03)
        x = 220 + i * 170 + k * 120
        y = 700 - k * (380 + 60 * i % 3 * 40) + math.sin(t * 3 + i) * 10 * k
        person(ctx, x, y, 80, FOLK[i], t, rot=k * (1.5 + i * 0.4), arms_up=k)


@scene
def es_hook_daynight(ctx, u, t, line):
    """Sun crosses the sky (day -> sunset) then freezes in place with a pause sign."""
    ks = cue(line, "stopped", 0.6)
    p = min(u, ks) / max(ks, 0.01)
    sx = lerp(260, 1250, p)
    sy = 640 - math.sin(p * math.pi * 0.75) * 470
    warm = seg(p, 0.5, 1.0)
    sky(ctx, (lerp(0.38, 0.95, warm * 0.6), lerp(0.7, 0.55, warm), lerp(0.95, 0.5, warm)), SKY_B)
    sun_disc(ctx, sx, sy, 80, t)
    hills(ctx, 640, (0.55, 0.8, 0.5), 40, 0.7, 0.4)
    hills(ctx, 720, LAND, 25, 1.4, 1.7)
    ctx.save()                                           # dotted path of the sun
    ctx.set_dash([4, 18])
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(1, 1, 1, 0.7)
    ctx.set_line_width(6)
    for i in range(40):
        q = i / 39
        ctx.line_to(lerp(260, 1700, q), 640 - math.sin(q * math.pi * 0.75 * 1.45) * 470)
    ctx.stroke()
    ctx.restore()
    if u > ks:
        k = pop(u, ks)
        ctx.save()
        ctx.translate(sx, sy - 170)
        ctx.scale(k, k)
        ctx.set_source_rgb(*PAPER)
        ctx.arc(0, 0, 56, 0, 2 * math.pi)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(5)
        ctx.stroke()
        ctx.rectangle(-22, -26, 14, 52)
        ctx.rectangle(8, -26, 14, 52)
        ctx.fill()
        ctx.restore()


@scene
def es_hook_brakes(ctx, u, t, line):
    """MR Y pulls a giant brake lever on a control panel; the planet title card stamps in."""
    sky(ctx, (0.05, 0.16, 0.24), (0.04, 0.24, 0.26))
    globe(ctx, 1380, 430, 300, lon0=-t * 25 * (1 - seg(u, 0.35, 0.6)), lat0=15, alpha=0.95)
    panel(ctx, 160, 520, 620, 330, (0.2, 0.36, 0.48))
    for i, col in enumerate((CORAL, LEMON, MINT, CORAL)):
        ctx.set_source_rgb(*col)
        ctx.arc(230 + i * 70, 580, 20 + 4 * math.sin(t * 5 + i), 0, 2 * math.pi)
        ctx.fill()
    kb = cue(line, "brakes", 0.35)
    a = lerp(-0.6, 0.6, seg(u, kb - 0.05, kb + 0.08))
    px, py = 600, 780
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(26)
    ctx.move_to(px, py)
    ctx.line_to(px + 230 * math.sin(a), py - 230 * math.cos(a))
    ctx.stroke()
    ctx.set_source_rgb(*CORAL)
    ctx.arc(px + 230 * math.sin(a), py - 230 * math.cos(a), 40, 0, 2 * math.pi)
    ctx.fill()
    font(ctx, 34)
    ctx.set_source_rgb(*PAPER)
    ctx.move_to(220, 690)
    ctx.show_text("PLANET BRAKE")
    ctx.new_path()
    astronaut(ctx, px + 230 * math.sin(a) + 70, py - 230 * math.cos(a) + 120, 70, t, rot=a * 0.5)
    if u > 0.55:
        k = pop(u, 0.55)
        ctx.save()
        ctx.translate(1380, 840)
        ctx.scale(k, k)
        chip(ctx, "STEP BY STEP", 0, 0, 44, CORAL)
        ctx.restore()


# ====================================================================== HOW FAST WE SPIN
@scene
def es_spin_you(ctx, u, t, line):
    """Zoom from a spinning Earth down to MR Y standing on top, riding along."""
    z = lerp(0.8, 1.6, seg(u, 0.35, 0.95))
    ctx.save()
    zoom(ctx, z, W / 2, 330)
    globe(ctx, W / 2, 760, 430, lon0=-t * 20, lat0=10, equator=True)
    astronaut(ctx, W / 2, 285, 52, t, wave=seg(u, cue(line, "you", 0.7), 1))
    ctx.restore()
    spin_arrow(ctx, W / 2, 760, 600, 90, u, a=0.9 * (1 - seg(u, 0.4, 0.6)))
    if u > cue(line, "spinning", 0.5):
        chip(ctx, "YOU ARE SPINNING TOO", W / 2, 120, 40, LEMON, seg(u, 0.5, 0.6))


@scene
def es_speedometer(ctx, u, t, line):
    """Equator glows on the globe; a speedometer needle races up to 1,000 MPH."""
    globe(ctx, 560, 450, 330, lon0=-t * 30, lat0=12, equator=True)
    ke = cue(line, "equator", 0.15)
    if u > ke:
        chip(ctx, "EQUATOR", 560, 860, 38, LEMON, seg(u, ke, ke + 0.08))
    kt = cue(line, "thousand", 0.75)
    frac = seg(u, ke + 0.2, kt + 0.05) * 0.9
    val = int(1000 * frac / 0.9)
    gauge(ctx, 1380, 470, 260, frac, f"{val:,}", "MILES PER HOUR")


@scene
def es_latitudes(ctx, u, t, line):
    """Three speed tags slide in at the equator, New York and the North Pole on a tilted globe."""
    lon0 = -80 - t * 6
    gx, gy, r = 820, 470, 370
    globe(ctx, gx, gy, r, lon0=lon0, lat0=30, grid=True)
    tags = [(0, -78, "EQUATOR 1,000 MPH", 0.0, CORAL), (40.7, -74, "NEW YORK ~800 MPH", cue(line, "york", 0.15), LEMON),
            (89, 0, "NORTH POLE ~0", cue(line, "pole", 0.6), MINT)]
    for lat, lon, txt, k0, col in tags:
        x, y, z = latlon_xy(gx, gy, r, lon, lat, lon0, 30)
        k = seg(u, k0, k0 + 0.08)
        ctx.set_source_rgba(*col, k)
        ctx.arc(x, y, 14, 0, 2 * math.pi)
        ctx.fill()
        ctx.set_source_rgba(*INK, k)
        ctx.set_line_width(4)
        ctx.move_to(x, y)
        ctx.line_to(x + 260, y - 40)
        ctx.stroke()
        chip(ctx, txt, x + 400, y - 40, 40, col, k)


@scene
def es_jet_race(ctx, u, t, line):
    """A race across the sky: a jet, a sound wave ring, and the spinning ground streaking past both."""
    sky(ctx, (0.3, 0.6, 0.92), (0.75, 0.9, 0.98))
    for i in range(4):
        cloud(ctx, (300 + i * 520 - t * 60) % 2300 - 200, 180 + 60 * (i % 2), 70)
    lanes = [("JET  ~550 MPH", 0.35, (0.85, 0.88, 0.95), 290), ("SOUND  ~760 MPH", 0.5, LEMON, 520),
             ("EARTH'S SPIN  1,000 MPH", 0.68, MINT, 750)]
    for i, (lab, spd, col, y) in enumerate(lanes):
        k0 = 0.05 + i * 0.12
        x = 150 + (W - 500) * seg(u, k0, k0 + 0.85) * spd / 0.68
        ctx.set_source_rgba(1, 1, 1, 0.5)
        ctx.set_dash([20, 16])
        ctx.set_line_width(4)
        ctx.move_to(120, y + 40)
        ctx.line_to(W - 120, y + 40)
        ctx.stroke()
        ctx.set_dash([])
        if i == 0:                                       # little jet
            ctx.save()
            ctx.translate(x, y)
            ctx.scale(1.8, 1.8)
            ctx.set_source_rgb(*col)
            ctx.move_to(-90, -8); ctx.line_to(70, -12); ctx.line_to(100, 0); ctx.line_to(70, 12); ctx.line_to(-90, 8)
            ctx.close_path(); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.set_line_width(3); ctx.stroke()
            ctx.move_to(-10, 0); ctx.line_to(-40, -55); ctx.line_to(-20, -55); ctx.line_to(30, 0); ctx.close_path()
            ctx.set_source_rgb(*col); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.stroke()
            ctx.restore()
        elif i == 1:                                     # sound rings
            for k in range(3):
                ctx.set_source_rgba(*col, 0.9 - k * 0.25)
                ctx.set_line_width(12)
                ctx.new_path()
                ctx.arc(x - k * 50, y, 40 + k * 40, -0.8, 0.8)
                ctx.stroke()
        else:                                            # a chunk of ground with a tiny house
            panel(ctx, x - 170, y - 40, 340, 90, LAND)
            house(ctx, x - 40, y - 38, 80)
            tree(ctx, x + 90, y - 38, 60)
        chip(ctx, lab, 360, y - 75, 36, col)


@scene
def es_why_not_feel(ctx, u, t, line):
    """Everything wears the same little speed arrow: air, sea, building and MR Y move together."""
    ground_day(ctx, t, y=700)
    items = [("AIR", 330, 260, "air"), ("OCEAN", 760, 730, "oceans"), ("BUILDINGS", 1160, 520, "buildings"),
             ("YOU", 1560, 560, "you")]
    for x in range(0, W, 60):                            # sea strip
        pass
    ctx.set_source_rgb(*SEA)
    ctx.rectangle(560, 720, 420, 180)
    ctx.fill()
    skyline(ctx, 1040, 1300, 700, seed=8, hmax=260)
    astronaut(ctx, 1560, 610, 55, t)
    for i in range(5):
        cloud(ctx, 230 + i * 120, 230 + (i % 2) * 40, 40, 0.8)
    for lab, x, y, word in items:
        k = seg(u, cue(line, word, 0.2 + 0.15 * items.index((lab, x, y, word))), 1.0)
        if k <= 0:
            continue
        a = min(1, k * 8)
        arrow_fat(ctx, x - 90, y - 120, x + 90 + 10 * math.sin(t * 4), y - 120, MINT, 22, a)
        chip(ctx, lab, x, y - 190, 28, MINT, a)
    if u > 0.85:
        chip(ctx, "SAME SPEED = YOU FEEL NOTHING", W / 2, 860, 36, LEMON, seg(u, 0.85, 0.95))


@scene
def es_car_cup(ctx, u, t, line):
    """Inside a car on the highway: road lines whizz past, the drink in the cup holder stays calm."""
    sky(ctx, (0.45, 0.72, 0.95), (0.85, 0.94, 0.99))
    hills(ctx, 520, (0.55, 0.8, 0.5), 30, 0.6, -t * 2)
    ctx.set_source_rgb(0.3, 0.32, 0.36)
    ctx.rectangle(0, 560, W, 520)
    ctx.fill()
    for i in range(10):
        xx = (i * 260 - t * 900) % 2600 - 300
        ctx.set_source_rgb(1, 1, 1)
        ctx.rectangle(xx, 720, 140, 16)
        ctx.fill()
    # dashboard frame
    panel(ctx, 520, 600, 880, 320, (0.22, 0.24, 0.3))
    ctx.set_source_rgb(0.12, 0.13, 0.17)
    ctx.arc(760, 760, 110, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_source_rgb(0.12, 0.13, 0.17)                # cup holder + cup
    cx, cy = 1180, 720
    ctx.move_to(cx - 60, cy - 120); ctx.line_to(cx + 60, cy - 120); ctx.line_to(cx + 45, cy + 30); ctx.line_to(cx - 45, cy + 30)
    ctx.close_path()
    ctx.set_source_rgb(*PAPER)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(5)
    ctx.stroke()
    ctx.set_source_rgb(0.55, 0.3, 0.15)
    ctx.move_to(cx - 56, cy - 95 + 2 * math.sin(t * 2)); ctx.line_to(cx + 56, cy - 95 - 2 * math.sin(t * 2))
    ctx.line_to(cx + 52, cy - 70); ctx.line_to(cx - 52, cy - 70)
    ctx.close_path()
    ctx.fill()
    gauge(ctx, 760, 770, 95, 0.62, "65", "MPH")
    if u > cue(line, "spill", 0.5):
        chip(ctx, "NO SPILL", cx, cy - 190, 34, MINT, seg(u, cue(line, "spill", 0.5), cue(line, "spill", 0.5) + 0.08))


@scene
def es_car_brake(ctx, u, t, line):
    """Side view: a red car screeches, smoke puffs and skid marks, a big brake-light glow."""
    ground_day(ctx, t, y=760, hill=(0.5, 0.75, 0.45))
    ctx.set_source_rgb(0.32, 0.33, 0.37)
    ctx.rectangle(0, 760, W, 320)
    ctx.fill()
    kb = cue(line, "brakes", 0.7)
    p = seg(u, 0, kb)
    x = lerp(-200, 1000, 1 - (1 - p) ** 2)
    if u > kb:
        x += 60 * seg(u, kb, kb + 0.1)
    car(ctx, x, 850, 170, CORAL, rot=-0.06 * seg(u, kb, kb + 0.05) * (1 - seg(u, kb + 0.1, kb + 0.2)), t=t * (1 - p))
    if u > kb * 0.85:
        ctx.set_source_rgba(0.1, 0.1, 0.1, 0.7)
        ctx.rectangle(x - 520 * seg(u, kb * 0.85, kb + 0.1), 832, 520 * seg(u, kb * 0.85, kb + 0.1), 8)
        ctx.fill()
        for i in range(6):
            ctx.set_source_rgba(0.9, 0.9, 0.92, 0.7 * (1 - seg(u, kb, 1)))
            ctx.arc(x - 160 - i * 60, 800 - i * 18 - 40 * seg(u, kb, 1), 30 + i * 8, 0, 2 * math.pi)
            ctx.fill()
        big(ctx, "SCREECH!", x + 40, 560, 90 * pop(u, kb), LEMON)


@scene
def es_cup_fly(ctx, u, t, line):
    """Slow motion: the drink leaves the cup and keeps flying forward; 'INERTIA' and a lazy sloth-face blob."""
    sky(ctx, (0.16, 0.2, 0.28), (0.25, 0.3, 0.38))
    panel(ctx, 140, 560, 1640, 320, (0.22, 0.24, 0.3))
    cx, cy = 520, 700
    ctx.move_to(cx - 60, cy - 120); ctx.line_to(cx + 60, cy - 120); ctx.line_to(cx + 45, cy + 30); ctx.line_to(cx - 45, cy + 30)
    ctx.close_path()
    ctx.set_source_rgb(*PAPER)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(5)
    ctx.stroke()
    p = seg(u, 0.02, 0.45)
    for i in range(14):                                  # drink blobs flying forward
        q = max(0, p - i * 0.02)
        bx = cx + q * (900 + i * 30)
        by = cy - 110 - math.sin(q * math.pi) * 120 + i * 4 + q * q * 80
        ctx.set_source_rgba(0.55, 0.3, 0.15, 0.95)
        ctx.arc(bx, by, 22 - i * 0.8, 0, 2 * math.pi)
        ctx.fill()
    arrow_fat(ctx, 700, 380, 1300, 380, LEMON, 30, seg(u, 0.1, 0.2))
    ki = cue(line, "inertia", 0.35)
    if u > ki:
        big(ctx, "INERTIA", W / 2, 260, 120 * pop(u, ki), LEMON)
    kl = cue(line, "lazy", 0.75)
    if u > kl:                                           # lazy blob with sleepy eyes
        k = pop(u, kl)
        ctx.save()
        ctx.translate(1560, 700)
        ctx.scale(k, k)
        ctx.set_source_rgb(*MINT)
        ctx.arc(0, 0, 90, 0, 2 * math.pi)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(5)
        ctx.stroke()
        for ex in (-32, 32):
            ctx.move_to(ex - 18, -12)
            ctx.line_to(ex + 18, -12)
            ctx.stroke()
        ctx.arc(0, 30, 22, 0.2, math.pi - 0.2)
        ctx.stroke()
        font(ctx, 40)
        ctx.move_to(60, -90 - 10 * math.sin(t * 2))
        ctx.show_text("z z z")
        ctx.new_path()
        ctx.restore()


# ====================================================================== THE SUDDEN STOP
@scene
def es_one_second(ctx, u, t, line):
    """A giant stopwatch over the Earth; at 'second' the hand clicks and the planet freezes."""
    globe(ctx, 1300, 470, 340, lon0=-t * 35 if u < cue(line, "second", 0.6) else -cue(line, "second", 0.6) * line.get("_d", 5) * 35,
          lat0=15, equator=True)
    ks = cue(line, "second", 0.6)
    cx, cy, r = 520, 470, 260
    ctx.set_source_rgb(*PAPER)
    ctx.arc(cx, cy, r, 0, 2 * math.pi)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(12)
    ctx.stroke()
    ctx.rectangle(cx - 40, cy - r - 60, 80, 50)
    ctx.fill()
    for i in range(60):
        a = i * math.pi / 30
        L = 30 if i % 5 == 0 else 14
        ctx.move_to(cx + (r - 20) * math.cos(a), cy + (r - 20) * math.sin(a))
        ctx.line_to(cx + (r - 20 - L) * math.cos(a), cy + (r - 20 - L) * math.sin(a))
        ctx.set_line_width(5 if i % 5 == 0 else 2)
        ctx.stroke()
    a = -math.pi / 2 + (2 * math.pi / 60) * (1 if u > ks else 0)
    ctx.set_source_rgb(*CORAL)
    ctx.set_line_width(10)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(cx, cy)
    ctx.line_to(cx + (r - 60) * math.cos(a), cy + (r - 60) * math.sin(a))
    ctx.stroke()
    big(ctx, "1 SEC", cx, cy + 130, 64, CORAL)
    if u > ks:
        chip(ctx, "EARTH STOPS", 1300, 870, 40, CORAL, seg(u, ks, ks + 0.06))


@scene
def es_ground_stop(ctx, u, t, line):
    """Cross-section: rock layers lock still (padlock), while the air layer above keeps sliding east."""
    sky(ctx, (0.42, 0.7, 0.95), (0.82, 0.93, 0.98))
    for i, col in enumerate(((0.55, 0.42, 0.3), (0.62, 0.48, 0.34), (0.7, 0.56, 0.4))):
        ctx.set_source_rgb(*col)
        ctx.rectangle(0, 640 + i * 90, W, 90 if i < 2 else 260)
        ctx.fill()
    hills(ctx, 640, LAND, 12, 2, 0, y_bottom=650)
    astronaut(ctx, 960, 585, 48, t)
    kr = cue(line, "rocks", 0.2)
    if u > kr:                                           # padlock on the ground
        k = pop(u, kr)
        ctx.save()
        ctx.translate(500, 760)
        ctx.scale(k, k)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(14)
        ctx.arc(0, -40, 40, math.pi, 0)
        ctx.stroke()
        ctx.set_source_rgb(*LEMON)
        _rr(ctx, -60, -40, 120, 90, 14)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(5)
        ctx.stroke()
        ctx.restore()
        chip(ctx, "GROUND: STOPPED", 500, 600, 30, CORAL, seg(u, kr, kr + 0.06))
    ka = cue(line, "air", 0.7)
    if u > ka:
        wind_streaks(ctx, t, 1.0, 150, 520, 18, seed=3, alpha=0.9 * seg(u, ka, ka + 0.06))
        chip(ctx, "AIR: STILL MOVING", 1400, 200, 34, LEMON, seg(u, ka, ka + 0.06))


@scene
def es_wind_wall(ctx, u, t, line):
    """From space: a glowing ring of wind rushes east around the stopped planet."""
    gx, gy, r = W / 2, 480, 330
    globe(ctx, gx, gy, r, lon0=-20, lat0=15, equator=True)
    ctx.save()
    for i in range(36):                                  # wind arrows circling around the equator band
        q = (i / 36 + t * 0.12) % 1
        a = q * 2 * math.pi
        x = gx + (r + 60) * math.cos(a)
        y = gy + (r + 60) * 0.28 * math.sin(a)
        front = math.sin(a) > 0
        if not front and abs(x - gx) < r * 0.95 and abs(y - gy) < r:
            continue
        ctx.set_source_rgba(1, 1, 1, 0.85 if front else 0.35)
        ctx.set_line_width(9 if front else 5)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        a2 = a + 0.12
        ctx.move_to(x, y)
        ctx.line_to(gx + (r + 60) * math.cos(a2), gy + (r + 60) * 0.28 * math.sin(a2))
        ctx.stroke()
    ctx.restore()
    kt = cue(line, "thousand", 0.6)
    big(ctx, "EAST", 1650, 470, 70, MINT)
    arrow_fat(ctx, 1430, 540, 1700, 540, MINT, 24)
    if u > kt:
        chip(ctx, "WIND: ~1,000 MPH", gx, 880, 42, CORAL, seg(u, kt, kt + 0.06))


@scene
def es_record_wind(ctx, u, t, line):
    """Barrow Island, Australia, 1996: a cyclone swirl and a wind-meter cup spinning hard; the record plaque."""
    sky(ctx, (0.2, 0.26, 0.34), (0.38, 0.46, 0.52))
    cx, cy = 600, 420
    for i in range(5):                                   # cyclone swirl seen from above
        ctx.set_source_rgba(1, 1, 1, 0.18 + i * 0.08)
        ctx.set_line_width(26 - i * 4)
        ctx.new_path()
        for k in range(120):
            a = k / 120 * 4 * math.pi - t * 2 + i
            rr = 30 + k * 2.2
            ctx.line_to(cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.85)
        ctx.stroke()
    ctx.set_source_rgb(0.1, 0.12, 0.18)
    ctx.arc(cx, cy, 34, 0, 2 * math.pi)
    ctx.fill()
    # anemometer
    ax, ay = 1350, 520
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(12)
    ctx.move_to(ax, ay)
    ctx.line_to(ax, 860)
    ctx.stroke()
    for k in range(3):
        a = t * 14 + k * 2 * math.pi / 3
        ex, ey = ax + 120 * math.cos(a), ay + 30 * math.sin(a)
        ctx.set_line_width(6)
        ctx.move_to(ax, ay)
        ctx.line_to(ex, ey)
        ctx.stroke()
        ctx.set_source_rgb(*CORAL)
        ctx.arc(ex, ey, 30, 0, 2 * math.pi)
        ctx.fill()
        ctx.set_source_rgb(*INK)
    kn = cue(line, "fifty", 0.4)
    if u > kn:
        panel(ctx, 1100, 160, 560, 220, PAPER, seg(u, kn, kn + 0.06))
        big(ctx, "253 MPH", 1380, 270, 84, CORAL, seg(u, kn, kn + 0.06))
        font(ctx, 32)
        ctx.set_source_rgba(*INK, seg(u, kn, kn + 0.06))
        ctx.move_to(1180, 340)
        ctx.show_text("World record gust")
        ctx.new_path()
    ka = cue(line, "australia", 0.8)
    if u > ka:
        chip(ctx, "AUSTRALIA, 1996", 600, 840, 36, LEMON, seg(u, ka, ka + 0.06))


@scene
def es_wind_x4(ctx, u, t, line):
    """Bar chart: one record bar, then four bars stacking up to the new wind."""
    sky(ctx, (0.08, 0.2, 0.28), (0.1, 0.3, 0.32))
    base = 820
    ctx.set_source_rgb(*PAPER)
    ctx.set_line_width(5)
    ctx.move_to(200, base)
    ctx.line_to(1720, base)
    ctx.stroke()
    ctx.rectangle(330, base - 150, 200, 150)
    ctx.set_source_rgb(*LEMON)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.stroke()
    chip(ctx, "RECORD 253", 430, base - 200, 30, LEMON)
    for k in range(4):
        kk = seg(u, 0.12 + k * 0.1, 0.2 + k * 0.1)
        h = 150 * kk
        y = base - 150 * k - h
        ctx.rectangle(1000, y, 260, h)
        ctx.set_source_rgb(*CORAL)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.stroke()
        if kk > 0.5:
            big(ctx, f"x{k + 1}", 1130, base - 150 * k - 55, 54, PAPER)
    if u > 0.55:
        chip(ctx, "NEW WIND ~1,000", 1130, base - 660, 34, CORAL, seg(u, 0.55, 0.62))
    ke = cue(line, "everywhere", 0.75)
    if u > ke:
        globe(ctx, 1600, 250, 120, lon0=-t * 10, lat0=10, equator=True, alpha=seg(u, ke, ke + 0.06))
        wind_streaks(ctx, t, 0.6, 230, 270, 6, seed=9, alpha=0.8 * seg(u, ke, ke + 0.06), length=120)


@scene
def es_newyork_wind(ctx, u, t, line):
    """New York skyline at dusk; wind roars between towers, a flag snaps flat, a wind-speed sign reads ~800."""
    sky(ctx, (0.95, 0.55, 0.45), (0.98, 0.82, 0.6))
    skyline(ctx, 80, 1850, 820, seed=21, hmax=520, lit=0.3)
    ctx.set_source_rgb(0.25, 0.4, 0.55)
    ctx.rectangle(0, 820, W, 260)
    ctx.fill()
    wind_streaks(ctx, t, 1.1, 180, 760, 30, seed=12, alpha=0.75)
    fx, fy = 1500, 300                                    # flag on a pole, flapping hard
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(8)
    ctx.move_to(fx, fy)
    ctx.line_to(fx, fy + 260)
    ctx.stroke()
    ctx.new_path()
    for i in range(13):
        ctx.line_to(fx + i * 22, fy + 10 * math.sin(t * 18 + i * 0.9))
    for i in range(12, -1, -1):
        ctx.line_to(fx + i * 22, fy + 80 + 10 * math.sin(t * 18 + i * 0.9))
    ctx.close_path()
    ctx.set_source_rgb(*CORAL)
    ctx.fill()
    kc = cue(line, "york", 0.25)
    chip(ctx, "NEW YORK", 400, 150, 40, LEMON, seg(u, kc, kc + 0.06))
    ke = cue(line, "eight", 0.7)
    if u > ke:
        big(ctx, "~800 MPH", 760, 300, 100 * pop(u, ke), PAPER)


@scene
def es_trees_rip(ctx, u, t, line):
    """A small town: trees tear out roots-first, then cars and houses tumble away to the right."""
    ground_day(ctx, t, y=720, hill=(0.5, 0.76, 0.42))
    wind_streaks(ctx, t, 1.0, 140, 700, 22, seed=4, alpha=0.7)
    kt = cue(line, "trees", 0.1)
    kc = cue(line, "cars", 0.55)
    for i in range(5):
        k = seg(u, kt + i * 0.03, kt + 0.4 + i * 0.03)
        x = 200 + i * 200 + k * k * 1400
        y = 720 - k * 260 * math.sin(k * math.pi)
        tree(ctx, x, y, 110, bend=0.5 + 0.1 * math.sin(t * 6 + i), rot=k * 2.5)
        if k > 0.02:                                     # dangling roots
            ctx.set_source_rgba(0.45, 0.3, 0.18, 1)
            ctx.set_line_width(4)
            for rr in range(4):
                ctx.move_to(x, y)
                ctx.line_to(x - 30 + rr * 20, y + 40)
                ctx.stroke()
    for i in range(3):
        k = seg(u, kc + i * 0.05, kc + 0.35 + i * 0.05)
        car(ctx, 500 + i * 380 + k * k * 1500, 790 - 200 * math.sin(k * math.pi), 70, FOLK[i], rot=k * 6)
        house(ctx, 400 + i * 420 + k * k * 1300, 700 - 150 * math.sin(k * math.pi * 0.9), 120, rot=k * 3.5,
              col=(0.9, 0.7, 0.45))


@scene
def es_people_fly(ctx, u, t, line):
    """Bedrock is bolted; a man holding a bolted pole stays, everyone else keeps sailing east fast."""
    sky(ctx, (0.4, 0.68, 0.93), (0.8, 0.92, 0.98))
    ctx.set_source_rgb(0.55, 0.45, 0.35)
    ctx.rectangle(0, 720, W, 360)
    ctx.fill()
    for bx in (360, 960, 1560):                          # big bolts in the rock
        ctx.set_source_rgb(0.75, 0.77, 0.82)
        ctx.arc(bx, 760, 28, 0, 2 * math.pi)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(4)
        ctx.stroke()
        ctx.move_to(bx - 16, 760)
        ctx.line_to(bx + 16, 760)
        ctx.stroke()
    kb = cue(line, "bolted", 0.2)
    chip(ctx, "BOLTED TO ROCK = STAYS", 360, 640, 28, MINT, seg(u, kb, kb + 0.06))
    ctx.set_source_rgb(*INK)                             # pole with a person hanging on
    ctx.set_line_width(14)
    ctx.move_to(360, 760)
    ctx.line_to(360, 440)
    ctx.stroke()
    person(ctx, 420, 520, 80, MINT, t, rot=1.45, arms_up=1)
    kp = cue(line, "people", 0.45)
    for i in range(6):
        k = seg(u, kp + i * 0.025, 1.0)
        x = 700 + i * 120 + k * 1800
        y = 690 - 120 * k - (i % 3) * 70 * k
        person(ctx, x, y, 70, FOLK[i % 6], t, rot=0.6 + k * 2, arms_up=1)
        if k > 0:
            ctx.set_source_rgba(1, 1, 1, 0.6)
            ctx.set_line_width(4)
            ctx.move_to(x - 60, y - 50)
            ctx.line_to(x - 220, y - 50)
            ctx.stroke()
    if u > 0.7:
        arrow_fat(ctx, 1200, 220, 1700, 220, CORAL, 30, seg(u, 0.7, 0.78))
        big(ctx, "EAST", 1450, 170, 60, CORAL, seg(u, 0.7, 0.78))


@scene
def es_poles_safe(ctx, u, t, line):
    """Globe seen from above the North Pole: speed rings shrink to zero at the centre; MR Y waves from the pole."""
    cx, cy, r = 760, 470, 380
    globe(ctx, cx, cy, r, lon0=-t * 8, lat0=88)
    for k, (rr, lab, col) in enumerate(((0.95, "FAST", CORAL), (0.6, "SLOWER", LEMON), (0.25, "SLOW", MINT))):
        a = seg(u, 0.1 + k * 0.12, 0.2 + k * 0.12)
        ctx.set_source_rgba(*col, a)
        ctx.set_line_width(8)
        ctx.set_dash([24, 14])
        ctx.arc(cx, cy, r * rr, 0, 2 * math.pi)
        ctx.stroke()
        ctx.set_dash([])
    astronaut(ctx, cx, cy - 60, 48, t, wave=seg(u, 0.5, 0.7))
    chip(ctx, "NORTH POLE", cx, cy + 60, 30, MINT, seg(u, cue(line, "north", 0.4), cue(line, "north", 0.4) + 0.06))
    panel(ctx, 1260, 260, 520, 330, PAPER, seg(u, 0.55, 0.62))
    if u > 0.55:
        big(ctx, "SAFEST", 1520, 380, 80, MINT, seg(u, 0.55, 0.62))
        font(ctx, 32)
        ctx.set_source_rgba(*INK, seg(u, 0.6, 0.68))
        ctx.move_to(1320, 460)
        ctx.show_text("ground barely moved")
        ctx.new_path()
        ctx.move_to(1320, 510)
        ctx.show_text("before the stop")
        ctx.new_path()


@scene
def es_ground_crack(ctx, u, t, line):
    """The ground buckles into folds, a zig-zag crack splits it, volcanoes puff on the horizon."""
    sky(ctx, (0.55, 0.35, 0.3), (0.85, 0.6, 0.45))
    kv = cue(line, "volcanoes", 0.7)
    for i, vx in enumerate((300, 900, 1550)):
        k = seg(u, kv + i * 0.04, kv + 0.1 + i * 0.04)
        ctx.move_to(vx - 220, 640)
        ctx.line_to(vx - 50, 400)
        ctx.line_to(vx + 50, 400)
        ctx.line_to(vx + 220, 640)
        ctx.close_path()
        ctx.set_source_rgb(0.45, 0.33, 0.28)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(4)
        ctx.stroke()
        if k > 0:
            for j in range(6):
                ctx.set_source_rgba(0.35, 0.33, 0.35, 0.75 * k)
                ctx.arc(vx + 30 * math.sin(j * 1.3 + t), 380 - j * 50 * k, 30 + j * 12, 0, 2 * math.pi)
                ctx.fill()
            ctx.set_source_rgba(1, 0.45, 0.1, k)
            ctx.arc(vx, 405, 40, math.pi, 0)
            ctx.fill()
    shake = 8 * math.sin(t * 50) * seg(u, 0.1, 0.2)
    kb = cue(line, "buckle", 0.15)
    fold = seg(u, kb, kb + 0.2)
    ctx.new_path()
    ctx.move_to(0, H)
    for xx in range(0, W + 1, 30):
        ctx.line_to(xx + shake, 640 - fold * 60 * math.sin(xx / 140) ** 2)
    ctx.line_to(W, H)
    ctx.close_path()
    ctx.set_source_rgb(0.5, 0.66, 0.38)
    ctx.fill()
    ks = cue(line, "split", 0.3)
    k = seg(u, ks, ks + 0.15)
    if k > 0:
        ctx.new_path()
        pts = [(960 + (-1) ** i * 40 + 10 * i, 640 + i * 30) for i in range(9)]
        ctx.move_to(pts[0][0] - 30 * k, pts[0][1])
        for px, py in pts:
            ctx.line_to(px - 30 * k * (1 - (py - 640) / 300), py)
        for px, py in pts[::-1]:
            ctx.line_to(px + 30 * k * (1 - (py - 640) / 300), py)
        ctx.close_path()
        ctx.set_source_rgb(0.15, 0.08, 0.06)
        ctx.fill()
    ke = cue(line, "earthquakes", 0.5)
    if u > ke:
        chip(ctx, "EARTHQUAKES", 560, 170, 38, CORAL, seg(u, ke, ke + 0.06))
    if u > kv:
        chip(ctx, "VOLCANOES", 1360, 170, 38, LEMON, seg(u, kv, kv + 0.06))


@scene
def es_ocean_keep(ctx, u, t, line):
    """A cut-away ocean basin: the whole body of water tilts and slides east, fish and boat along for the ride."""
    sky(ctx, (0.45, 0.72, 0.95), (0.85, 0.94, 0.99))
    ctx.move_to(100, 450)
    ctx.line_to(300, 820)
    ctx.line_to(1620, 820)
    ctx.line_to(1820, 450)
    ctx.line_to(1820, 880)
    ctx.line_to(100, 880)
    ctx.close_path()
    ctx.set_source_rgb(0.6, 0.48, 0.35)
    ctx.fill()
    ko = cue(line, "water", 0.35)
    tilt = seg(u, ko, ko + 0.3)
    yl, yr = 520 + 120 * tilt, 520 - 160 * tilt
    ctx.save()
    ctx.move_to(100, 450); ctx.line_to(300, 820); ctx.line_to(1620, 820); ctx.line_to(1820, 450); ctx.close_path()
    ctx.clip()
    ctx.new_path()
    ctx.move_to(0, yl)
    for xx in range(0, W + 1, 40):
        ctx.line_to(xx, lerp(yl, yr, xx / W) + 10 * math.sin(xx / 60 + t * 4))
    ctx.line_to(W, H)
    ctx.line_to(0, H)
    ctx.close_path()
    ctx.set_source_rgb(*SEA)
    ctx.fill()
    for i in range(5):                                   # fish swept east
        fx = (400 + i * 230 + tilt * 500 + t * 40 * tilt) % 1500 + 260
        fy = 690 + 25 * math.sin(i * 2 + t * 2)
        ctx.set_source_rgb(*LEMON if i % 2 else CORAL)
        ctx.save()
        ctx.translate(fx, fy)
        ctx.scale(1, 0.55)
        ctx.arc(0, 0, 32, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
        ctx.move_to(fx - 30, fy); ctx.line_to(fx - 60, fy - 20); ctx.line_to(fx - 60, fy + 20); ctx.close_path()
        ctx.fill()
    ctx.restore()
    bx = lerp(700, 1300, tilt)                           # boat
    by = lerp(yl, yr, bx / W) - 10
    ctx.move_to(bx - 80, by); ctx.line_to(bx + 80, by); ctx.line_to(bx + 50, by + 40); ctx.line_to(bx - 50, by + 40)
    ctx.close_path()
    ctx.set_source_rgb(*CORAL)
    ctx.fill()
    arrow_fat(ctx, 760, 240, 1260, 240, MINT, 30, seg(u, ko, ko + 0.1))
    kh = cue(line, "hundreds", 0.75)
    if u > kh:
        chip(ctx, "HUNDREDS OF MPH", 1010, 150, 40, CORAL, seg(u, kh, kh + 0.06))


@scene
def es_tsunami(ctx, u, t, line):
    """A towering wave rolls in from the Pacific onto a California beach with a palm tree and a pier."""
    sky(ctx, (0.55, 0.75, 0.95), (0.95, 0.88, 0.75))
    ctx.set_source_rgb(*SAND)
    ctx.rectangle(0, 700, W, 380)
    ctx.fill()
    for i in range(3):                                   # palm trees
        px = 1300 + i * 210
        ctx.set_source_rgb(0.5, 0.35, 0.2)
        ctx.set_line_width(16)
        ctx.move_to(px, 720)
        ctx.curve_to(px + 10, 600, px + 30, 520, px + 20, 440)
        ctx.stroke()
        for a in range(6):
            ang = a * math.pi / 3 + 0.2 * math.sin(t * 3)
            ctx.set_source_rgb(*LAND_D)
            ctx.set_line_width(14)
            ctx.move_to(px + 20, 440)
            ctx.curve_to(px + 20 + 60 * math.cos(ang), 420 + 30 * math.sin(ang),
                         px + 20 + 110 * math.cos(ang), 450 + 40 * math.sin(ang),
                         px + 20 + 140 * math.cos(ang), 480 + 60 * math.sin(ang))
            ctx.stroke()
    kc = cue(line, "colossal", 0.1)
    p = seg(u, kc, 0.95)
    big_wave(ctx, lerp(-300, 1050, p), 760, lerp(300, 620, p), t)
    kc2 = cue(line, "california", 0.75)
    if u > kc2:
        chip(ctx, "CALIFORNIA", 1500, 150, 44, LEMON, seg(u, kc2, kc2 + 0.06))
    chip(ctx, "WEST-FACING COAST", 1500, 240, 30, MINT, seg(u, 0.35, 0.45))


@scene
def es_inland_flood(ctx, u, t, line):
    """A top-down map: blue water spreads from the coast deep inland, swallowing town dots one by one."""
    sky(ctx, (0.1, 0.22, 0.3), (0.12, 0.3, 0.34))
    panel(ctx, 260, 110, 1400, 760, (0.62, 0.8, 0.52))
    rnd = random.Random(4)
    towns = [(rnd.uniform(500, 1600), rnd.uniform(160, 820)) for _ in range(14)]
    p = seg(u, 0.05, 0.9)
    ctx.save()
    _rr(ctx, 260, 110, 1400, 760, 26)
    ctx.clip()
    ctx.new_path()
    ctx.move_to(260, 110)
    for i in range(0, 21):
        yy = 110 + i * 38
        ctx.line_to(260 + 200 + p * 1100 + 80 * math.sin(i * 0.9 + t * 1.5), yy)
    ctx.line_to(260, 870)
    ctx.close_path()
    ctx.set_source_rgba(*SEA, 0.95)
    ctx.fill()
    ctx.restore()
    front = 460 + p * 1100
    for i, (x, y) in enumerate(towns):
        flooded = x < front + 80 * math.sin(((y - 110) / 38) * 0.9 + t * 1.5)
        ctx.set_source_rgb(*((0.3, 0.5, 0.7) if flooded else CORAL))
        ctx.arc(x, y, 16, 0, 2 * math.pi)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(3)
        ctx.stroke()
    chip(ctx, "COAST", 400, 150, 28, MINT)
    if u > 0.5:
        chip(ctx, "FAR INLAND", 1300, 820, 34, CORAL, seg(u, 0.5, 0.58))


@scene
def es_first_day(ctx, u, t, line):
    """A survival meter drains to almost empty; MR Y shrugs, then a 'FAIR MODE' switch flips on."""
    sky(ctx, (0.1, 0.18, 0.26), (0.14, 0.26, 0.3))
    panel(ctx, 260, 280, 900, 170, PAPER)
    k = 1 - seg(u, 0.05, cue(line, "nobody", 0.5))
    ctx.rectangle(290, 310, 840 * max(0.03, k), 110)
    ctx.set_source_rgb(*(MINT if k > 0.5 else CORAL))
    ctx.fill()
    big(ctx, "SURVIVAL", 710, 240, 60, PAPER)
    astronaut(ctx, 1450, 520, 80, t, rot=0.15 * math.sin(t * 2), wave=seg(u, 0.4, 0.55))
    kf = cue(line, "fair", 0.85)
    sx, sy = 710, 700
    on = u > kf
    _rr(ctx, sx - 140, sy - 60, 280, 120, 60)
    ctx.set_source_rgb(*(MINT if on else (0.5, 0.52, 0.56)))
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(5)
    ctx.stroke()
    ctx.set_source_rgb(*PAPER)
    ctx.arc(sx + (70 if on else -70) * seg(u, kf - 0.02, kf + 0.04) * 2 - (70 if on else 0), sy, 48, 0, 2 * math.pi)
    ctx.fill()
    chip(ctx, "FAIR MODE", sx, sy + 120, 32, MINT, 0.4 + 0.6 * on)


# ====================================================================== THE SLOW STOP
@scene
def es_slow_option(ctx, u, t, line):
    """A dial labelled ONE SECOND -> MANY YEARS turns; a calendar's pages flutter by."""
    sky(ctx, (0.1, 0.26, 0.32), (0.12, 0.34, 0.34))
    cx, cy, r = 600, 480, 260
    ctx.set_source_rgb(*PAPER)
    ctx.arc(cx, cy, r, 0, 2 * math.pi)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(10)
    ctx.stroke()
    k = seg(u, cue(line, "gently", 0.6) - 0.1, cue(line, "years", 0.85))
    a = lerp(-2.4, 0.9, k)
    ctx.set_source_rgb(*CORAL)
    ctx.set_line_width(18)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(cx, cy)
    ctx.line_to(cx + r * 0.75 * math.cos(a), cy + r * 0.75 * math.sin(a))
    ctx.stroke()
    font(ctx, 26)
    ctx.set_source_rgb(*INK)
    ctx.move_to(cx - 190, cy + 110)
    ctx.show_text("1 SECOND")
    ctx.new_path()
    ctx.move_to(cx + 30, cy + 110)
    ctx.show_text("MANY YEARS")
    ctx.new_path()
    for i in range(6):                                   # calendar pages flying off
        q = (u * 3 + i / 6) % 1
        px = 1300 + q * 400
        py = 380 - q * 200 + 30 * math.sin(i)
        ctx.save()
        ctx.translate(px, py)
        ctx.rotate(q * 1.5)
        panel(ctx, -90, -110, 180, 220, PAPER, (1 - q) * k)
        ctx.restore()
    panel(ctx, 1210, 270, 180, 220, PAPER)
    ctx.set_source_rgb(*CORAL)
    ctx.rectangle(1210, 270, 180, 50)
    ctx.fill()
    big(ctx, str(2027 + int(k * 40)), 1300, 430, 50, INK, outline=PAPER)


@scene
def es_decades(ctx, u, t, line):
    """A mapmaker's desk: a paper world map, a pencil sketching, and a 'few decades' timeline ruler."""
    sky(ctx, (0.45, 0.36, 0.28), (0.55, 0.45, 0.35))
    flat_map(ctx, 300, 160, 1000, 500, drain=0.15 * seg(u, 0.3, 1))
    px = 300 + 1000 * seg(u, 0.1, 0.9)                   # pencil tracing along the map
    py = 410 + 120 * math.sin(u * 9)
    ctx.save()
    ctx.translate(px, py)
    ctx.rotate(-0.7)
    ctx.set_source_rgb(*LEMON)
    ctx.rectangle(0, -12, 180, 24)
    ctx.fill()
    ctx.set_source_rgb(*SAND)
    ctx.move_to(0, -12); ctx.line_to(-40, 0); ctx.line_to(0, 12); ctx.close_path()
    ctx.fill()
    ctx.restore()
    kd = cue(line, "decades", 0.85)
    ctx.set_source_rgb(*PAPER)
    ctx.set_line_width(6)
    ctx.move_to(1420, 760)
    ctx.line_to(1420 + 340 * seg(u, kd - 0.1, kd + 0.05), 760)
    ctx.stroke()
    for i in range(5):
        if 340 * seg(u, kd - 0.1, kd + 0.05) >= i * 85:
            ctx.move_to(1420 + i * 85, 740)
            ctx.line_to(1420 + i * 85, 780)
            ctx.stroke()
    chip(ctx, "A FEW DECADES", 1590, 690, 30, LEMON, seg(u, kd - 0.05, kd + 0.05))
    chip(ctx, "MAPPING STUDY", 800, 110, 34, MINT, seg(u, cue(line, "study", 0.3), cue(line, "study", 0.3) + 0.06))


@scene
def es_slow_globe(ctx, u, t, line):
    """The Earth turns, slower and slower (blur trails fade), crossed-out wind and wave icons, then still."""
    kk = seg(u, 0.25, 0.92)
    speed = 60 * (1 - kk) ** 2
    phase = 60 * line.get("_d", 6) * (u - u * u * 0.5) * 0.4
    globe(ctx, W / 2, 460, 330, lon0=-phase, lat0=15)
    for i in range(int(6 * (1 - kk))):                   # motion arcs fading as it slows
        ctx.set_source_rgba(1, 1, 1, 0.25 * (1 - kk))
        ctx.set_line_width(6)
        ctx.arc(W / 2, 460, 360 + i * 18, -0.4, 0.4)
        ctx.stroke()
    for i, (lab, word) in enumerate((("WINDS", "winds"), ("WAVES", "waves"))):
        k = seg(u, cue(line, word, 0.1 + i * 0.1), cue(line, word, 0.1 + i * 0.1) + 0.06)
        x = 300 + i * 1320
        chip(ctx, lab, x, 300, 36, CORAL, k)
        ctx.set_source_rgba(*CORAL, k)
        ctx.set_line_width(10)
        ctx.move_to(x - 110, 240)
        ctx.line_to(x + 110, 360)
        ctx.stroke()
    if u > 0.9:
        chip(ctx, "STANDING STILL", W / 2, 870, 40, MINT, seg(u, 0.9, 0.97))


@scene
def es_shape_tease(ctx, u, t, line):
    """A magnifying glass sweeps over the Earth's outline; a dotted perfect circle vs the real (squashed) edge."""
    gx, gy, r = 820, 470, 340
    globe(ctx, gx, gy, r, lon0=-t * 6, lat0=10)
    ctx.set_source_rgba(1, 1, 1, 0.7 * seg(u, 0.2, 0.3))
    ctx.set_line_width(4)
    ctx.set_dash([12, 10])
    ctx.arc(gx, gy, r + 20, 0, 2 * math.pi)
    ctx.stroke()
    ctx.set_dash([])
    a = lerp(-2.5, 0.3, seg(u, 0.25, 0.95))
    mx, my = gx + (r + 40) * math.cos(a), gy + (r + 40) * math.sin(a)
    ctx.set_source_rgba(0.8, 0.95, 1.0, 0.25)
    ctx.arc(mx, my, 110, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(16)
    ctx.arc(mx, my, 110, 0, 2 * math.pi)
    ctx.stroke()
    ctx.set_line_width(28)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(mx + 80 * math.cos(a), my + 80 * math.sin(a))
    ctx.line_to(mx + 220 * math.cos(a), my + 220 * math.sin(a))
    ctx.stroke()
    kf = cue(line, "strange", 0.75)
    if u > kf:
        big(ctx, "?", 1500, 400, 200 * pop(u, kf), LEMON)
        chip(ctx, "A STRANGE FACT", 1500, 560, 34, LEMON, seg(u, kf, kf + 0.06))


@scene
def es_pizza(ctx, u, t, line):
    """A pizza chef's dough ball spins and flattens; next to it the Earth widens at its middle."""
    sky(ctx, (0.6, 0.35, 0.25), (0.85, 0.6, 0.4))
    panel(ctx, 150, 640, 820, 60, (0.55, 0.38, 0.25))
    kd = cue(line, "dough", 0.75)
    flat = seg(u, kd - 0.15, kd + 0.1)
    dx, dy = 560, 520
    ctx.save()
    ctx.translate(dx, dy)
    ctx.scale(1 + 0.8 * flat, 1 - 0.55 * flat)
    ctx.arc(0, 0, 120, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(0.98, 0.88, 0.65)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(5)
    ctx.stroke()
    for i in range(3):
        a = t * 8 + i * 2.1
        ctx.set_source_rgba(0.7, 0.5, 0.3, 0.6)
        ctx.arc(dx + 60 * (1 + 0.8 * flat) * math.cos(a), dy + 30 * math.sin(a), 8, 0, 2 * math.pi)
        ctx.fill()
    kb = cue(line, "bulges", 0.3)
    bulge = seg(u, kb, kb + 0.25)
    ctx.save()
    ctx.translate(1400, 440)
    ctx.scale(1 + 0.12 * bulge, 1 - 0.08 * bulge)
    globe(ctx, 0, 0, 280, lon0=-t * 30, lat0=8, equator=True)
    ctx.restore()
    arrow_fat(ctx, 1400 - 300, 440, 1400 - 330 - 130 * bulge, 440, LEMON, 18, bulge)
    arrow_fat(ctx, 1400 + 300, 440, 1400 + 330 + 130 * bulge, 440, LEMON, 18, bulge)
    ctx.save()
    ctx.translate(1400, 440)
    ctx.rotate(math.pi)
    ctx.restore()
    chip(ctx, "BULGE (EXAGGERATED)", 1400, 820, 30, LEMON, bulge)


@scene
def es_bulge_number(ctx, u, t, line):
    """Two rulers from the Earth's core: one to the pole, one to the equator; the extra 13 miles glows."""
    cx, cy = 820, 480
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(1.06, 0.96)
    globe(ctx, 0, 0, 340, lon0=-30, lat0=0, equator=True, glow=False)
    ctx.restore()
    ctx.set_source_rgb(*CORAL)                           # core dot
    ctx.arc(cx, cy, 22, 0, 2 * math.pi)
    ctx.fill()
    k1 = seg(u, cue(line, "center", 0.15), cue(line, "center", 0.15) + 0.15)
    ctx.set_source_rgb(*PAPER)
    ctx.set_line_width(10)
    ctx.move_to(cx, cy)
    ctx.line_to(cx, cy - 326 * k1)
    ctx.stroke()
    k2 = seg(u, cue(line, "equator", 0.4), cue(line, "equator", 0.4) + 0.15)
    ctx.set_source_rgb(*LEMON)
    ctx.move_to(cx, cy)
    ctx.line_to(cx + 360 * k2, cy)
    ctx.stroke()
    km = cue(line, "thirteen", 0.6)
    if u > km:
        k = seg(u, km, km + 0.08)
        ctx.set_source_rgba(*CORAL, k)
        ctx.set_line_width(22)
        ctx.move_to(cx + 330, cy)
        ctx.line_to(cx + 362, cy)
        ctx.stroke()
        arrow_fat(ctx, 1420, 300, cx + 375, cy - 20, CORAL, 16, k)
        panel(ctx, 1300, 160, 480, 150, PAPER, k)
        big(ctx, "+13 MILES", 1540, 255, 64, CORAL, k)
    chip(ctx, "POLE", cx, cy - 380, 28, PAPER, k1)
    chip(ctx, "EQUATOR", cx + 360, cy + 60, 28, LEMON, k2)


@scene
def es_water_hill(ctx, u, t, line):
    """Side cut through the planet: the sea surface swells into a 5-mile 'hill of water' around the equator."""
    sky(ctx, (0.06, 0.16, 0.24), (0.08, 0.22, 0.28))
    cx, cy, R = 960, 1100, 760
    ctx.arc(cx, cy, R, math.pi, 2 * math.pi)
    ctx.set_source_rgb(0.62, 0.48, 0.36)
    ctx.fill()
    kh = cue(line, "hill", 0.6)
    h = 110 * seg(u, 0.15, kh + 0.05)
    ctx.new_path()
    for i in range(121):
        a = math.pi + i / 120 * math.pi
        bump = h * math.exp(-((a - 1.5 * math.pi) / 0.32) ** 2)
        rr = R + 40 + bump + 4 * math.sin(i * 0.8 + t * 3)
        ctx.line_to(cx + rr * math.cos(a), cy + rr * math.sin(a))
    for i in range(120, -1, -1):
        a = math.pi + i / 120 * math.pi
        ctx.line_to(cx + R * math.cos(a), cy + R * math.sin(a))
    ctx.close_path()
    ctx.set_source_rgba(*SEA, 0.95)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(4)
    ctx.stroke()
    if u > kh:
        k = seg(u, kh, kh + 0.08)
        top = cy - (R + 40 + h)
        arrow_fat(ctx, 1260, top + 110, 1260, top + 5, LEMON, 16, k)
        chip(ctx, "~5 MILES OF EXTRA WATER", 1260, top - 50, 32, LEMON, k)
    chip(ctx, "EQUATOR", 960, 640, 26, PAPER, seg(u, 0.1, 0.2))
    chip(ctx, "POLE SIDE", 330, 640, 24, PAPER, seg(u, 0.1, 0.2))
    chip(ctx, "POLE SIDE", 1590, 640, 24, PAPER, seg(u, 0.1, 0.2))


@scene
def es_water_slide(ctx, u, t, line):
    """The water hill sags; blue rivers of water slide down toward the two poles (arrows north and south)."""
    gx, gy, r = W / 2, 470, 360
    kc = cue(line, "collapses", 0.3)
    d = seg(u, kc, 1.0) * 0.55
    globe(ctx, gx, gy, r, lon0=-40, lat0=0, drain=d, equator=True)
    kg = cue(line, "gravity", 0.55)
    if u > kg:
        k = seg(u, kg, kg + 0.1)
        for sx in (-140, 0, 140):
            arrow_fat(ctx, gx + sx, gy - 60, gx + sx, gy - 60 - 230 * k, SEA_D, 26, k)
            arrow_fat(ctx, gx + sx, gy + 60, gx + sx, gy + 60 + 230 * k, SEA_D, 26, k)
        chip(ctx, "GRAVITY PULLS WATER TO THE POLES", gx, 880, 34, MINT, k)
    if u < kc + 0.1:
        chip(ctx, "SPIN: OFF", 1600, 200, 34, CORAL, seg(u, 0.05, 0.12))


# ====================================================================== THE NEW MAP
@scene
def es_two_oceans(ctx, u, t, line):
    """Side-by-side mini globes: north pole view and south pole view each fill with a big ring of ocean."""
    k = seg(u, 0.1, 0.8)
    for i, (x, lat0, word, lab) in enumerate(((560, 85, "north", "NORTHERN OCEAN"), (1360, -85, "south", "SOUTHERN OCEAN"))):
        globe(ctx, x, 450, 300, lon0=-30 + t * 4, lat0=lat0, drain=k)
        kk = seg(u, cue(line, word, 0.5 + i * 0.3), cue(line, word, 0.5 + i * 0.3) + 0.08)
        chip(ctx, lab, x, 830, 34, SEA if i == 0 else MINT, kk)
    big(ctx, "2", W / 2, 470, 120 * pop(u, cue(line, "two", 0.25)), LEMON)


@scene
def es_megacontinent(ctx, u, t, line):
    """Camera sweeps around the equator: a sand-coloured super-continent rises out of the sea all the way round."""
    k = seg(u, cue(line, "rise", 0.3) - 0.05, cue(line, "around", 0.85))
    globe(ctx, W / 2, 470, 380, lon0=-t * 18, lat0=8, drain=0.55 + 0.45 * k)
    kc = cue(line, "continent", 0.6)
    if u > kc:
        ctx.set_source_rgba(*LEMON, seg(u, kc, kc + 0.08))
        ctx.set_line_width(8)
        ctx.set_dash([22, 14])
        ctx.save()
        ctx.translate(W / 2, 470)
        ctx.scale(1, 0.2)
        ctx.arc(0, 0, 470, 0, 2 * math.pi)
        ctx.restore()
        ctx.stroke()
        ctx.set_dash([])
        big(ctx, "MEGACONTINENT", W / 2, 140, 90 * pop(u, kc), SAND)


@scene
def es_divide(ctx, u, t, line):
    """A long red ridge line runs across the new continent; raindrops fall and slide to either ocean like a roof."""
    sky(ctx, (0.45, 0.62, 0.78), (0.8, 0.88, 0.92))
    ctx.new_path()                                       # roof-like land profile
    ctx.move_to(0, 820)
    ctx.line_to(200, 760)
    ctx.line_to(960, 380)
    ctx.line_to(1720, 760)
    ctx.line_to(W, 820)
    ctx.line_to(W, H)
    ctx.line_to(0, H)
    ctx.close_path()
    ctx.set_source_rgb(*SAND)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(5)
    ctx.stroke()
    ctx.set_source_rgb(*SEA)
    ctx.rectangle(0, 800, 260, 100)
    ctx.rectangle(1660, 800, 260, 100)
    ctx.fill()
    kr = cue(line, "ridge", 0.15)
    ctx.set_source_rgba(*CORAL, seg(u, kr, kr + 0.08))
    ctx.set_line_width(12)
    ctx.arc(960, 380, 16, 0, 2 * math.pi)
    ctx.fill()
    for i in range(10):                                  # raindrops landing and sliding down either side
        q = (u * 2.2 + i * 0.1) % 1
        side = -1 if i % 2 else 1
        x0 = 960 + side * (30 + i * 12)
        if q < 0.35:
            x, y = x0, 120 + q / 0.35 * (380 + abs(x0 - 960) * 0.5 - 120)
        else:
            s = (q - 0.35) / 0.65
            x = x0 + side * s * (760 - abs(x0 - 960))
            y = 380 + abs(x - 960) * 0.5 - 14
        ctx.set_source_rgb(*SEA_D)
        ctx.arc(x, y, 12, 0, 2 * math.pi)
        ctx.fill()
    chip(ctx, "NORTHERN OCEAN", 220, 720, 26, SEA)
    chip(ctx, "SOUTHERN OCEAN", 1700, 720, 26, MINT)
    kroof = cue(line, "rooftop", 0.5)
    if u > kroof:
        chip(ctx, "LIKE A GIANT ROOFTOP", 960, 260, 36, CORAL, seg(u, kroof, kroof + 0.06))


@scene
def es_america_map(ctx, u, t, line):
    """Paper map of North America: the northern ocean floods Canada and the Great Lakes down to Chicago."""
    sky(ctx, (0.1, 0.22, 0.3), (0.12, 0.28, 0.32))
    x0, y0, w, h = 300, 100, 1320, 760

    def mp(lo, la):
        return x0 + (lo + 170) / 120 * w, y0 + (75 - la) / 60 * h
    panel(ctx, x0 - 10, y0 - 10, w + 20, h + 20, SEA)
    ctx.save()
    ctx.rectangle(x0, y0, w, h)
    ctx.clip()
    from .earthkit import CONT
    for name in ("namerica", "greenland"):
        ctx.new_path()
        for i, (lo, la) in enumerate(CONT[name]):
            (ctx.move_to if i == 0 else ctx.line_to)(*mp(lo, la))
        ctx.close_path()
        ctx.set_source_rgb(*(ICE if name == "greenland" else LAND))
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(3)
        ctx.stroke()
    kf = seg(u, cue(line, "swallow", 0.3), cue(line, "chicago", 0.85))
    edge = 75 - (75 - 42) * kf                           # flood line creeps south to Chicago's latitude
    ctx.new_path()
    ctx.move_to(x0, y0)
    for lo in range(-170, -49, 4):
        ctx.line_to(*mp(lo, edge + 1.5 * math.sin(lo * 0.3 + t)))
    ctx.line_to(x0 + w, y0)
    ctx.close_path()
    ctx.set_source_rgba(*SEA, 0.88)
    ctx.fill()
    ctx.restore()
    for (lo, la, lab, word, col) in ((-87.6, 41.9, "CHICAGO", "chicago", CORAL), (-84, 46, "GREAT LAKES", "lakes", LEMON),
                                     (-106, 56, "CANADA", "canada", MINT)):
        x, y = mp(lo, la)
        k = seg(u, cue(line, word, 0.5), cue(line, word, 0.5) + 0.06)
        ctx.set_source_rgba(*col, k)
        ctx.arc(x, y, 12, 0, 2 * math.pi)
        ctx.fill()
        chip(ctx, lab, x, y - 45, 26, col, k)


@scene
def es_europe_sink(ctx, u, t, line):
    """A tilted globe over Europe and Russia; blue water climbs down from the north until they disappear."""
    k = seg(u, 0.1, 0.85)
    globe(ctx, W / 2, 470, 400, lon0=45, lat0=48, drain=k)
    kr = cue(line, "russia", 0.5)
    chip(ctx, "EUROPE", 700, 330, 34, CORAL, seg(u, 0.05, 0.12) * (1 - 0.6 * k))
    chip(ctx, "RUSSIA", 1200, 260, 34, CORAL, seg(u, kr, kr + 0.06) * (1 - 0.6 * k))
    if u > 0.75:
        chip(ctx, "UNDERWATER", W / 2, 880, 40, SEA_D, seg(u, 0.75, 0.82))
    for i in range(8):                                   # bubbles
        bx = 600 + i * 100
        by = 400 - ((t * 60 + i * 37) % 200)
        ctx.set_source_rgba(1, 1, 1, 0.6 * k)
        ctx.set_line_width(3)
        ctx.arc(bx, by, 8 + i % 3 * 4, 0, 2 * math.pi)
        ctx.stroke()


@scene
def es_dry_valley(ctx, u, t, line):
    """Side view of an ocean basin: the water drains away, leaving a deep dusty canyon; MR Y walks across."""
    sky(ctx, (0.6, 0.75, 0.9), (0.95, 0.88, 0.72))
    ctx.new_path()
    ctx.move_to(0, 400)
    ctx.curve_to(400, 420, 500, 820, 960, 830)
    ctx.curve_to(1420, 820, 1520, 420, W, 400)
    ctx.line_to(W, H)
    ctx.line_to(0, H)
    ctx.close_path()
    ctx.set_source_rgb(0.78, 0.62, 0.42)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(5)
    ctx.stroke()
    k = seg(u, 0.05, cue(line, "valleys", 0.4))
    wl = lerp(420, 840, k)
    ctx.save()
    ctx.rectangle(0, wl, W, H - wl)
    ctx.clip()
    ctx.new_path()
    ctx.move_to(0, 400)
    ctx.curve_to(400, 420, 500, 820, 960, 830)
    ctx.curve_to(1420, 820, 1520, 420, W, 400)
    ctx.line_to(W, 300)
    ctx.line_to(0, 300)
    ctx.close_path()
    ctx.set_source_rgba(*SEA, 0.9 * (1 - k * 0.9))
    ctx.fill()
    ctx.restore()
    if k > 0.6:                                          # cracked dry mud lines
        ctx.set_source_rgba(*INK, 0.4 * k)
        ctx.set_line_width(2)
        for i in range(12):
            x = 640 + i * 55
            ctx.move_to(x, 800 + 10 * math.sin(i))
            ctx.line_to(x + 30, 820)
            ctx.stroke()
    ka = cue(line, "asia", 0.7)
    if u > ka:
        p = seg(u, ka, 1)
        astronaut(ctx, lerp(560, 1360, p), 770 - 40 * math.sin(p * math.pi), 44, t)
        chip(ctx, "ASIA", 250, 340, 30, LEMON)
        chip(ctx, "AUSTRALIA", 1680, 340, 30, LEMON)
        chip(ctx, "NEW DRY LAND", 960, 230, 36, SAND, seg(u, ka, ka + 0.06))


@scene
def es_andes_peak(ctx, u, t, line):
    """A snowy Andes peak grows taller as the sea drops; a height bar climbs to 7.5 miles."""
    sky(ctx, (0.35, 0.55, 0.85), (0.8, 0.88, 0.96))
    k = seg(u, 0.05, cue(line, "half", 0.85))
    sea_y = lerp(640, 860, k)
    for px, ph, sc in ((520, 420, 0.8), (1250, 380, 0.7), (900, 560, 1.0)):
        top = 860 - ph - 160 * k * sc
        ctx.move_to(px - 380 * sc, 880)
        ctx.line_to(px, top)
        ctx.line_to(px + 380 * sc, 880)
        ctx.close_path()
        ctx.set_source_rgb(0.5, 0.45, 0.42)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(4)
        ctx.stroke()
        ctx.move_to(px - 70 * sc, top + 90 * sc)
        ctx.line_to(px, top)
        ctx.line_to(px + 70 * sc, top + 90 * sc)
        ctx.line_to(px + 25 * sc, top + 70 * sc)
        ctx.line_to(px - 20 * sc, top + 95 * sc)
        ctx.close_path()
        ctx.set_source_rgb(*ICE)
        ctx.fill()
    ctx.set_source_rgba(*SEA, 0.92)
    ctx.rectangle(0, sea_y, W, H - sea_y)
    ctx.fill()
    bx = 1600                                            # height bar
    top = 860 - 560 - 160 * k
    ctx.set_source_rgb(*PAPER)
    ctx.set_line_width(8)
    ctx.move_to(bx, sea_y)
    ctx.line_to(bx, top)
    ctx.stroke()
    ctx.set_dash([10, 8])
    ctx.set_line_width(3)
    ctx.move_to(900, top)
    ctx.line_to(bx, top)
    ctx.stroke()
    ctx.set_dash([])
    ka = cue(line, "andes", 0.4)
    chip(ctx, "ANDES", 900, top - 50, 30, PAPER, seg(u, ka, ka + 0.06))
    if u > cue(line, "seven", 0.75):
        kk = seg(u, cue(line, "seven", 0.75), cue(line, "seven", 0.75) + 0.06)
        chip(ctx, "~7.5 MILES", bx, (top + sea_y) / 2, 36, CORAL, kk)


@scene
def es_mid_sub(ctx, u, t, line):
    """MR Y rides a little paper plane around a mini globe, trailing a banner; a bell icon rings."""
    sky(ctx, (0.08, 0.22, 0.3), (0.1, 0.3, 0.33))
    globe(ctx, 760, 480, 260, lon0=-t * 20, lat0=15)
    a = t * 0.9
    px, py = 760 + 420 * math.cos(a), 480 + 150 * math.sin(a)
    astronaut(ctx, px, py, 46, t, rot=math.cos(a) * 0.3)
    ctx.set_source_rgb(*PAPER)
    ctx.move_to(px - 50, py + 40); ctx.line_to(px + 90, py + 30); ctx.line_to(px - 30, py + 70); ctx.close_path()
    ctx.fill()
    bx, by = 1450, 380
    ring = math.sin(t * 14) * 0.3 * seg(u, 0.4, 0.5)
    ctx.save()
    ctx.translate(bx, by)
    ctx.rotate(ring)
    ctx.move_to(-80, 60)
    ctx.curve_to(-80, -60, 80, -60, 80, 60)
    ctx.line_to(100, 85)
    ctx.line_to(-100, 85)
    ctx.close_path()
    ctx.set_source_rgb(*LEMON)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(6)
    ctx.stroke()
    ctx.arc(0, 100, 20, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()
    chip(ctx, "NEXT WHAT IF", 1450, 580, 36, CORAL, seg(u, 0.55, 0.62))


# ====================================================================== DAY & NIGHT
@scene
def es_strangest(ctx, u, t, line):
    """A split screen wipes open: sunny half and starry half, a big question mark between them."""
    k = seg(u, 0.05, 0.35)
    split = lerp(W / 2, W / 2 + 40 * math.sin(t * 1.5), 1)
    sky(ctx, (0.45, 0.72, 0.95), (0.88, 0.95, 1.0), 0, H)
    ctx.save()
    ctx.rectangle(split, 0, W - split, H)
    ctx.clip()
    sky(ctx, (0.03, 0.05, 0.16), (0.08, 0.1, 0.25))
    rnd = random.Random(2)
    for _ in range(80):
        ctx.set_source_rgba(1, 1, 1, rnd.uniform(0.4, 1))
        ctx.arc(rnd.uniform(split, W), rnd.uniform(0, 860), rnd.uniform(1, 3), 0, 2 * math.pi)
        ctx.fill()
    ctx.set_source_rgb(0.95, 0.95, 0.85)
    ctx.arc(1500, 300, 80, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()
    sun_disc(ctx, 420, 300, 90, t)
    big(ctx, "DAY", 420, 650, 90 * k, LEMON)
    big(ctx, "NIGHT", 1500, 650, 90 * k, (0.7, 0.75, 1.0))
    kq = cue(line, "night", 0.8)
    big(ctx, "?", split, 520, 220 * pop(u, kq), CORAL)


@scene
def es_day_now(ctx, u, t, line):
    """Orbit view: the Earth spins; a little house on it swings into sunlight and out again (24h clock ticks)."""
    sun_disc(ctx, 260, 470, 140, t)
    for i in range(6):
        ctx.set_source_rgba(1, 0.9, 0.5, 0.08)
        ctx.rectangle(400, 300 - i * 10, 1000, 340 + i * 20)
        ctx.fill()
    gx, gy, r = 1150, 470, 260
    ang = u * 2 * math.pi * 1.0
    globe(ctx, gx, gy, r, lon0=-math.degrees(ang), lat0=0, night=0.0)
    hx, hy = gx + (r + 34) * math.cos(math.pi + ang), gy + (r + 34) * math.sin(math.pi + ang)
    house(ctx, hx, hy, 50, rot=ang - math.pi / 2)
    lit = math.cos(ang) > 0
    clock(ctx, 1650, 300, 110, ang, label=None)
    chip(ctx, "24 HOURS", 1650, 470, 32, LEMON)
    chip(ctx, "SUNRISE!" if lit else "NIGHT", 1150, 840, 34, LEMON if lit else (0.6, 0.65, 0.95))


@scene
def es_orbit_year(ctx, u, t, line):
    """Top-down orbit: a non-spinning Earth (one face always the same way) circles the Sun; the same spot
    sees noon on one side of the orbit and midnight on the other."""
    cx, cy = W / 2, 470
    sun_disc(ctx, cx, cy, 90, t)
    ctx.set_source_rgba(1, 1, 1, 0.5)
    ctx.set_dash([14, 12])
    ctx.set_line_width(4)
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(1, 0.45)
    ctx.arc(0, 0, 640, 0, 2 * math.pi)
    ctx.restore()
    ctx.stroke()
    ctx.set_dash([])
    k = seg(u, cue(line, "travel", 0.3), 1.0)
    a = math.pi + k * 2 * math.pi
    ex, ey = cx + 640 * math.cos(a), cy + 288 * math.sin(a)
    ctx.set_source_rgb(*SEA)                             # small Earth with a red marker that always points up-left
    ctx.arc(ex, ey, 90, 0, 2 * math.pi)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(4)
    ctx.stroke()
    dark = math.atan2(ey - cy, ex - cx)
    ctx.save()
    ctx.new_path()
    ctx.arc(ex, ey, 90, dark - math.pi / 2, dark + math.pi / 2)
    ctx.close_path()
    ctx.set_source_rgba(0, 0.02, 0.1, 0.6)
    ctx.fill()
    ctx.restore()
    mx, my = ex - 62, ey - 62
    ctx.set_source_rgb(*CORAL)
    ctx.arc(mx, my, 12, 0, 2 * math.pi)
    ctx.fill()
    ky = cue(line, "year", 0.9)
    if u > ky:
        chip(ctx, "1 DAY = 1 YEAR", cx, 860, 44, CORAL, seg(u, ky, ky + 0.06))
    chip(ctx, "NO SPIN", 300, 140, 30, MINT)


@scene
def es_six_months(ctx, u, t, line):
    """A wall calendar: six pages flip under a blazing sun, then six under a starry moon."""
    kd = cue(line, "darkness", 0.7)
    k = seg(u, 0.05, kd + 0.25)
    darkness = seg(k, 0.47, 0.53)
    sky(ctx, (lerp(0.45, 0.03, darkness), lerp(0.72, 0.05, darkness), lerp(0.95, 0.18, darkness)),
        (lerp(0.9, 0.08, darkness), lerp(0.95, 0.1, darkness), lerp(1.0, 0.25, darkness)))
    if darkness < 1:
        sun_disc(ctx, 380, 280, 100, t, 1 - darkness)
    if darkness > 0:
        ctx.set_source_rgba(0.95, 0.95, 0.85, darkness)
        ctx.arc(1550, 260, 80, 0, 2 * math.pi)
        ctx.fill()
    months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    m = min(11, int(k * 12))
    panel(ctx, 760, 240, 400, 460, PAPER)
    ctx.set_source_rgb(*(LEMON if m < 6 else (0.4, 0.45, 0.8)))
    ctx.rectangle(760, 240, 400, 110)
    ctx.fill()
    big(ctx, months[m], 960, 320, 70, PAPER)
    big(ctx, "DAY" if m < 6 else "NIGHT", 960, 560, 80, LEMON if m < 6 else (0.6, 0.65, 1.0))
    chip(ctx, "6 MONTHS LIGHT", 400, 800, 30, LEMON)
    chip(ctx, "6 MONTHS DARK", 1520, 800, 30, (0.6, 0.65, 1.0), darkness)


@scene
def es_birthday(ctx, u, t, line):
    """A birthday cake on a dark porch, candles glowing in a night that lasts for months; one sunrise icon a year."""
    sky(ctx, (0.04, 0.05, 0.16), (0.1, 0.12, 0.28))
    rnd = random.Random(7)
    for _ in range(90):
        ctx.set_source_rgba(1, 1, 1, rnd.uniform(0.3, 1))
        ctx.arc(rnd.uniform(0, W), rnd.uniform(0, 600), rnd.uniform(1, 2.6), 0, 2 * math.pi)
        ctx.fill()
    panel(ctx, 1280, 120, 520, 160, PAPER, seg(u, 0.05, 0.12))
    font(ctx, 34)
    ctx.set_source_rgba(*INK, seg(u, 0.05, 0.12))
    ctx.move_to(1320, 190)
    ctx.show_text("1 sunrise per year")
    ctx.new_path()
    ctx.move_to(1320, 240)
    ctx.show_text("1 sunset per year")
    ctx.new_path()
    kb = cue(line, "birthday", 0.55)
    k = pop(u, kb)
    if u > kb:
        cx, cy = 760, 760
        ctx.save()
        ctx.translate(cx, cy)
        ctx.scale(k * 1.45, k * 1.45)
        for lvl, (w, h, col) in enumerate(((420, 120, (0.95, 0.6, 0.7)), (300, 100, (0.98, 0.85, 0.9)))):
            y = -lvl * 100
            _rr(ctx, -w / 2, y - h, w, h, 16)
            ctx.set_source_rgb(*col)
            ctx.fill_preserve()
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(5)
            ctx.stroke()
        for i in range(5):
            x = -100 + i * 50
            ctx.set_source_rgb(*PAPER)
            ctx.rectangle(x - 6, -260, 12, 60)
            ctx.fill()
            fl = 1 + 0.15 * math.sin(t * 12 + i)
            rg = cairo.RadialGradient(x, -275, 2, x, -275, 40 * fl)
            rg.add_color_stop_rgba(0, 1, 0.9, 0.5, 0.9)
            rg.add_color_stop_rgba(1, 1, 0.6, 0.2, 0)
            ctx.set_source(rg)
            ctx.arc(x, -275, 40 * fl, 0, 2 * math.pi)
            ctx.fill()
        ctx.restore()
    km = cue(line, "months", 0.9)
    if u > km:
        chip(ctx, "NIGHT FOR MONTHS", 760, 230, 36, (0.6, 0.65, 1.0), seg(u, km, km + 0.06))


@scene
def es_sun_crawl(ctx, u, t, line):
    """A time-lapse camera: the frame counter races, but the Sun only creeps a few pixels per 'day'."""
    sky(ctx, (0.5, 0.76, 0.96), (0.9, 0.95, 1.0))
    hills(ctx, 700, LAND, 30, 0.9, 0.6)
    sx = 700 + 120 * u
    for i in range(8):                                    # ghost suns from previous days
        ctx.set_source_rgba(1, 0.85, 0.3, 0.12 + i * 0.03)
        ctx.arc(sx - (8 - i) * 15, 320, 70, 0, 2 * math.pi)
        ctx.fill()
    sun_disc(ctx, sx, 320, 70, t)
    day = int(1 + u * 30)
    panel(ctx, 1380, 120, 420, 130, PAPER)
    big(ctx, f"DAY {day}", 1590, 210, 64, CORAL)
    snail_x = 300 + 160 * u                              # a snail racing the sun (and winning)
    ctx.set_source_rgb(0.9, 0.6, 0.3)
    ctx.arc(snail_x, 680, 40, 0, 2 * math.pi)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(4)
    ctx.stroke()
    ctx.set_source_rgb(0.95, 0.85, 0.6)
    ctx.rectangle(snail_x - 70, 700, 120, 22)
    ctx.fill()
    chip(ctx, "BARELY MOVING", sx, 470, 32, LEMON, seg(u, cue(line, "crawl", 0.3), cue(line, "crawl", 0.3) + 0.06))


@scene
def es_hot_side(ctx, u, t, line):
    """Cracked desert under a huge Sun; heat waves wobble and a thermometer climbs to the top."""
    k = seg(u, 0.05, 0.95)
    sky(ctx, (lerp(0.6, 1.0, k), lerp(0.7, 0.55, k), lerp(0.9, 0.3, k)), (1.0, 0.85, 0.55))
    sun_disc(ctx, 960, 230, 130 + 30 * k, t, col=(1.0, lerp(0.82, 0.55, k), 0.2))
    ctx.set_source_rgb(lerp(0.75, 0.85, k), lerp(0.62, 0.5, k), 0.35)
    ctx.rectangle(0, 620, W, 460)
    ctx.fill()
    ctx.set_source_rgba(*INK, 0.5 * k)
    ctx.set_line_width(3)
    rnd = random.Random(3)
    for _ in range(26):
        x, y = rnd.uniform(0, W), rnd.uniform(650, 880)
        ctx.move_to(x, y)
        ctx.line_to(x + 40, y + 15)
        ctx.line_to(x + 70, y - 5)
        ctx.stroke()
    for i in range(6):
        ctx.set_source_rgba(1, 1, 1, 0.35)
        ctx.set_line_width(4)
        ctx.new_path()
        for j in range(20):
            ctx.line_to(250 + i * 280 + 10 * math.sin(j * 0.8 + t * 6), 600 - j * 12)
        ctx.stroke()
    tree(ctx, 1500, 640, 120, bend=0.1, col=(0.7, 0.6, 0.3))
    thermometer(ctx, 300, 560, 360, 0.2 + 0.8 * k)
    chip(ctx, "HOTTER AND HOTTER", 960, 520, 36, CORAL, seg(u, cue(line, "hotter", 0.75), cue(line, "hotter", 0.75) + 0.06))


@scene
def es_cold_side(ctx, u, t, line):
    """A frozen night town: frost creeps over windows, icicles grow, the thermometer drops."""
    k = seg(u, 0.05, 0.95)
    sky(ctx, (0.04, 0.06, 0.18), (0.12, 0.16, 0.3))
    rnd = random.Random(9)
    for _ in range(70):
        ctx.set_source_rgba(1, 1, 1, rnd.uniform(0.3, 1))
        ctx.arc(rnd.uniform(0, W), rnd.uniform(0, 560), rnd.uniform(1, 2.5), 0, 2 * math.pi)
        ctx.fill()
    ctx.set_source_rgb(lerp(0.4, 0.88, k), lerp(0.5, 0.94, k), lerp(0.55, 1.0, k))
    ctx.rectangle(0, 700, W, 380)
    ctx.fill()
    for i in range(4):
        hx = 520 + i * 300
        house(ctx, hx, 720, 180, col=(0.6, 0.65, 0.8), roof=(0.85, 0.92, 1.0))
        for j in range(5):                               # icicles
            L = 50 * k * (0.5 + (j % 3) * 0.3)
            ix = hx - 100 + j * 50
            ctx.move_to(ix - 8, 720 - 126)
            ctx.line_to(ix + 8, 720 - 126)
            ctx.line_to(ix, 720 - 126 + L)
            ctx.close_path()
            ctx.set_source_rgb(*ICE)
            ctx.fill()
    for _ in range(40):                                  # snow
        x = (rnd.uniform(0, W) + t * 20) % W
        y = (rnd.uniform(0, 900) + t * 80) % 900
        ctx.set_source_rgba(1, 1, 1, 0.8)
        ctx.arc(x, y, 4, 0, 2 * math.pi)
        ctx.fill()
    thermometer(ctx, 1700, 600, 360, 0.75 - 0.7 * k, col=(0.45, 0.7, 1.0))
    chip(ctx, "FROZEN SOLID", 960, 220, 40, (0.6, 0.8, 1.0), seg(u, cue(line, "freeze", 0.75), cue(line, "freeze", 0.75) + 0.06))


@scene
def es_twilight_band(ctx, u, t, line):
    """A wide strip between a bright side and a dark side; a caravan of townsfolk walks along the glowing border."""
    g = cairo.LinearGradient(0, 0, W, 0)
    g.add_color_stop_rgb(0, 0.98, 0.8, 0.4)
    g.add_color_stop_rgb(0.42, 0.95, 0.55, 0.45)
    g.add_color_stop_rgb(0.58, 0.35, 0.3, 0.55)
    g.add_color_stop_rgb(1, 0.05, 0.06, 0.2)
    ctx.set_source(g)
    ctx.paint()
    drift = 80 * u
    ctx.set_source_rgba(1, 0.85, 0.6, 0.25)
    ctx.rectangle(W * 0.42 + drift, 0, W * 0.16, H)
    ctx.fill()
    sun_disc(ctx, 140 + drift * 0.5, 600, 90, t)
    ctx.set_source_rgb(0.45, 0.4, 0.45)
    ctx.rectangle(0, 720, W, 360)
    ctx.fill()
    for i in range(6):
        person(ctx, W * 0.42 + drift + 40 + i * 50, 760, 60, FOLK[i], t, rot=0)
    arrow_fat(ctx, 820 + drift, 460, 1120 + drift, 460, PAPER, 22, seg(u, cue(line, "move", 0.7), cue(line, "move", 0.7) + 0.06))
    chip(ctx, "TWILIGHT ZONE", W / 2 + drift, 340, 38, LEMON, seg(u, cue(line, "twilight", 0.3), cue(line, "twilight", 0.3) + 0.06))
    chip(ctx, "HOT", 260, 200, 30, CORAL)
    chip(ctx, "FREEZING", 1680, 200, 30, (0.6, 0.65, 1.0))


@scene
def es_air_river(ctx, u, t, line):
    """Globe split into day and night; warm orange air rises on the day side and pours over to the night side."""
    gx, gy, r = W / 2, 500, 330
    globe(ctx, gx, gy, r, lon0=0, lat0=5, night=0.0)
    kr = cue(line, "rise", 0.45)
    kp = cue(line, "pour", 0.7)
    for i in range(14):
        q = (t * 0.25 + i / 14) % 1
        if u < kr:
            q *= 0.3
        a = math.pi * (1.05 + 0.9 * q) if q < 1 else 0
        rr = r + 60 + 80 * math.sin(q * math.pi)
        x, y = gx + rr * math.cos(a), gy + rr * math.sin(a)
        col = (1.0, lerp(0.55, 0.75, q), lerp(0.25, 0.95, q))
        ctx.set_source_rgba(*col, 0.9)
        ctx.arc(x, y, 16, 0, 2 * math.pi)
        ctx.fill()
    if u > kp:
        arrow_fat(ctx, gx - 300, gy - 380, gx + 300, gy - 380, CORAL, 26, seg(u, kp, kp + 0.06))
    chip(ctx, "DAY SIDE", gx - 520, gy + 360, 32, LEMON)
    chip(ctx, "NIGHT SIDE", gx + 520, gy + 360, 32, (0.6, 0.65, 1.0))
    chip(ctx, "HOT AIR RISES", gx - 560, gy - 200, 28, CORAL, seg(u, kr, kr + 0.06))


@scene
def es_coriolis(ctx, u, t, line):
    """A hurricane spiral spins over a spinning globe; when the spin switches off, the swirl unwinds into lines."""
    kn = cue(line, "no", 0.82)
    off = seg(u, kn, kn + 0.12)
    gx, gy = 640, 480
    globe(ctx, gx, gy, 300, lon0=-t * 25 * (1 - off), lat0=25)
    cx, cy = 1350, 430
    for arm in range(3):
        ctx.set_source_rgba(1, 1, 1, 0.85)
        ctx.set_line_width(22 - arm * 4)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.new_path()
        for k in range(90):
            q = k / 90
            a = arm * 2.1 + q * 5 * (1 - off) - t * 2 * (1 - off)
            rr = 30 + q * 300
            ctx.line_to(cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.9)
        ctx.stroke()
    ctx.set_source_rgb(0.1, 0.14, 0.22)
    ctx.arc(cx, cy, 30 * (1 - off), 0, 2 * math.pi)
    ctx.fill()
    kc = cue(line, "coriolis", 0.5)
    chip(ctx, "CORIOLIS EFFECT", cx, 820, 38, MINT, seg(u, kc, kc + 0.06))
    if off > 0:
        big(ctx, "NO SPIN = NO SWIRL", W / 2, 140, 70, CORAL, off)


# ====================================================================== VENUS
@scene
def es_venus_intro(ctx, u, t, line):
    """Pan from Earth to its yellow, cloudy neighbour Venus; a sci-fi book cover dissolves away."""
    p = seg(u, 0.2, 0.7)
    ox = -900 * p
    globe(ctx, 640 + ox, 470, 260, lon0=-t * 10, lat0=10)
    vx = 1400 + ox * 0.6
    rg = cairo.RadialGradient(vx - 80, 400, 30, vx, 470, 270)
    rg.add_color_stop_rgb(0, 1.0, 0.92, 0.65)
    rg.add_color_stop_rgb(1, 0.85, 0.6, 0.3)
    ctx.set_source(rg)
    ctx.arc(vx, 470, 270, 0, 2 * math.pi)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(6)
    ctx.stroke()
    for i in range(5):
        ctx.set_source_rgba(1, 0.97, 0.85, 0.35)
        ctx.set_line_width(26)
        ctx.arc(vx, 470, 200 - i * 30, 3.4 + i * 0.3 + t * 0.1, 5.4 + i * 0.3 + t * 0.1)
        ctx.stroke()
    kv = cue(line, "venus", 0.7)
    chip(ctx, "VENUS", vx, 800, 44, LEMON, seg(u, kv, kv + 0.06))
    ks = cue(line, "fiction", 0.3)
    a = seg(u, ks, ks + 0.06) * (1 - seg(u, kv - 0.05, kv))
    panel(ctx, 160, 170, 360, 480, (0.3, 0.2, 0.5), a)
    big(ctx, "SCI-FI?", 340, 420, 60, LEMON, a)


@scene
def es_venus_day(ctx, u, t, line):
    """Venus turns a sliver while an Earth-day counter whirls to 243; a 'year' bar fills first (225)."""
    vx, vy = 620, 470
    rot = u * 0.25
    rg = cairo.RadialGradient(vx - 80, vy - 70, 30, vx, vy, 280)
    rg.add_color_stop_rgb(0, 1.0, 0.92, 0.65)
    rg.add_color_stop_rgb(1, 0.85, 0.6, 0.3)
    ctx.set_source(rg)
    ctx.arc(vx, vy, 280, 0, 2 * math.pi)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(6)
    ctx.stroke()
    mx = vx + 280 * math.sin(-0.6 + rot)
    ctx.set_source_rgb(*CORAL)                           # marker crawling around Venus
    ctx.arc(mx, vy - 60, 16, 0, 2 * math.pi)
    ctx.fill()
    kd = cue(line, "two", 0.35)
    n = int(243 * seg(u, 0.05, kd + 0.1))
    big(ctx, f"{n} EARTH DAYS", 1380, 260, 72, LEMON)
    font(ctx, 30)
    ctx.set_source_rgb(*PAPER)
    ctx.move_to(1150, 320)
    ctx.show_text("= 1 spin of Venus")
    ctx.new_path()
    ky = cue(line, "year", 0.85)
    for i, (lab, val, col, y) in enumerate((("1 SPIN", 243, CORAL, 520), ("1 YEAR", 225, MINT, 640))):
        k = seg(u, (kd if i == 0 else ky) - 0.05, (kd if i == 0 else ky) + 0.1)
        ctx.rectangle(1100, y, 600 * val / 243 * k, 70)
        ctx.set_source_rgb(*col)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(4)
        ctx.stroke()
        if k > 0.5:
            font(ctx, 34)
            ctx.set_source_rgb(*INK)
            ctx.move_to(1120, y + 48)
            ctx.show_text(f"{lab}: {val} days")
            ctx.new_path()


@scene
def es_venus_backward(ctx, u, t, line):
    """On Venus's orange surface the Sun pops up in the WEST and sinks in the EAST; compass letters swap."""
    sky(ctx, (0.85, 0.55, 0.3), (0.98, 0.8, 0.5))
    p = seg(u, cue(line, "rises", 0.55) - 0.05, 1.0)
    sx = lerp(1700, 220, p)
    sy = 700 - math.sin(p * math.pi) * 430
    sun_disc(ctx, sx, sy, 60, t, col=(1.0, 0.95, 0.7))
    ctx.set_source_rgb(0.65, 0.4, 0.25)
    ctx.new_path()
    ctx.move_to(0, 720)
    for xx in range(0, W + 1, 60):
        ctx.line_to(xx, 720 - 30 * abs(math.sin(xx / 170)))
    ctx.line_to(W, H)
    ctx.line_to(0, H)
    ctx.close_path()
    ctx.fill()
    big(ctx, "WEST", 1700, 830, 54, PAPER)
    big(ctx, "EAST", 220, 830, 54, PAPER)
    kb = cue(line, "backward", 0.2)
    if u > kb:
        ctx.save()
        ctx.translate(W / 2, 220)
        ctx.rotate(-t * 2)
        ctx.set_source_rgba(*CORAL, seg(u, kb, kb + 0.06))
        ctx.set_line_width(14)
        ctx.arc(0, 0, 70, 0.3, 5.6)
        ctx.stroke()
        ctx.restore()
        chip(ctx, "SPINS BACKWARD", W / 2, 340, 32, CORAL, seg(u, kb, kb + 0.06))


@scene
def es_venus_field(ctx, u, t, line):
    """Earth wrapped in magnetic loops next to Venus with none; a red 'almost zero' meter for Venus."""
    gx, vx, y = 560, 1360, 470
    globe(ctx, gx, y, 200, lon0=-t * 15, lat0=10)
    for i in range(4):
        rx = 260 + i * 70
        for side in (-1, 1):
            ctx.save()
            ctx.translate(gx + side * rx * 0.5, y)
            ctx.scale(rx * 0.5 / 100, 1.3)
            ctx.arc(0, 0, 100, 0, 2 * math.pi)
            ctx.restore()
            ctx.set_source_rgba(*MINT, 0.6 - i * 0.1)
            ctx.set_line_width(4)
            ctx.stroke()
    rg = cairo.RadialGradient(vx - 60, y - 60, 20, vx, y, 200)
    rg.add_color_stop_rgb(0, 1.0, 0.92, 0.65)
    rg.add_color_stop_rgb(1, 0.85, 0.6, 0.3)
    ctx.set_source(rg)
    ctx.arc(vx, y, 200, 0, 2 * math.pi)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(6)
    ctx.stroke()
    km = cue(line, "magnetic", 0.8)
    gauge(ctx, vx, 840, 110, 0.02 * seg(u, km, km + 0.1), "~0", "VENUS FIELD", CORAL, seg(u, km - 0.05, km + 0.05))
    chip(ctx, "EARTH", gx, 150, 32, MINT)
    chip(ctx, "VENUS", vx, 150, 32, LEMON)


# ====================================================================== MAGNETIC SHIELD
@scene
def es_core_soup(ctx, u, t, line):
    """Cut-away Earth: glowing liquid-iron eddies swirl in the outer core; a giant spoon stirs them in line."""
    cx, cy = 760, 470
    for rr, col in ((360, (0.62, 0.48, 0.36)), (300, (0.85, 0.45, 0.2)), (200, (1.0, 0.6, 0.2)), (100, (1.0, 0.85, 0.4))):
        ctx.set_source_rgb(*col)
        ctx.arc(cx, cy, rr, 0, 2 * math.pi)
        ctx.fill()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(6)
    ctx.arc(cx, cy, 360, 0, 2 * math.pi)
    ctx.stroke()
    order = seg(u, cue(line, "spin", 0.6), cue(line, "spin", 0.6) + 0.2)
    for i in range(8):
        a0 = i * math.pi / 4
        ex = cx + 250 * math.cos(a0)
        ey = cy + 250 * math.sin(a0)
        spin = t * 3 * (1 if i % 2 == 0 or order > 0.5 else -1)
        ctx.set_source_rgba(1, 0.95, 0.7, 0.85)
        ctx.set_line_width(5)
        ctx.arc(ex, ey, 36, spin, spin + 4.5)
        ctx.stroke()
    ki = cue(line, "iron", 0.3)
    chip(ctx, "LIQUID IRON", 1350, 300, 34, CORAL, seg(u, ki, ki + 0.06))
    ks = cue(line, "spoon", 0.85)
    if u > ks - 0.05:
        k = seg(u, ks - 0.05, ks + 0.05)
        a = t * 2
        sx, sy = cx + 120 * math.cos(a), cy + 120 * math.sin(a) * 0.5 - 200
        ctx.set_source_rgba(0.85, 0.87, 0.92, k)
        ctx.set_line_width(26)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(sx, sy)
        ctx.line_to(sx + 380, sy - 420)
        ctx.stroke()
        ctx.save()
        ctx.translate(sx, sy)
        ctx.scale(1, 0.6)
        ctx.arc(0, 0, 60, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
        chip(ctx, "SPIN = THE SPOON", 1350, 620, 32, MINT, k)


@scene
def es_shield(ctx, u, t, line):
    """Particles stream from the Sun on the left and bend around Earth's magnetic bubble on the right."""
    sun_disc(ctx, 120, 470, 160, t)
    gx, gy = 1350, 470
    ctx.set_source_rgba(*MINT, 0.18)
    ctx.save()
    ctx.translate(gx + 80, gy)
    ctx.scale(1.4, 1)
    ctx.arc(0, 0, 300, 0, 2 * math.pi)
    ctx.restore()
    ctx.fill()
    ctx.set_source_rgba(*MINT, 0.8)
    ctx.set_line_width(5)
    ctx.save()
    ctx.translate(gx + 80, gy)
    ctx.scale(1.4, 1)
    ctx.arc(0, 0, 300, 0, 2 * math.pi)
    ctx.restore()
    ctx.stroke()
    globe(ctx, gx, gy, 150, lon0=-t * 15, lat0=10)
    rnd = random.Random(5)
    kw = cue(line, "solar", 0.5)
    for i in range(40):
        y0 = rnd.uniform(130, 810)
        q = (t * 0.35 + rnd.random()) % 1
        x = 300 + q * 1500
        dy = y0 - gy
        if x > gx - 420 and abs(dy) < 330:              # deflect around the bubble
            push = (x - (gx - 420)) / 420
            y = gy + math.copysign(330 + 0 * push, dy) * min(1, push * 1.4) + dy * (1 - min(1, push * 1.4))
        else:
            y = y0
        ctx.set_source_rgba(1, 0.8, 0.3, 0.9 * seg(u, kw - 0.2, kw))
        ctx.arc(x, y, 6, 0, 2 * math.pi)
        ctx.fill()
    chip(ctx, "INVISIBLE SHIELD", gx, 100, 36, MINT, seg(u, 0.1, 0.18))
    chip(ctx, "SOLAR WIND", 560, 860, 34, LEMON, seg(u, kw, kw + 0.06))


@scene
def es_shield_weak(ctx, u, t, line):
    """Neat swirls in the core turn into a jumble; the shield bubble flickers and shrinks."""
    k = seg(u, cue(line, "messy", 0.55) - 0.1, cue(line, "fade", 0.9))
    cx, cy = 560, 470
    ctx.set_source_rgb(0.85, 0.45, 0.2)
    ctx.arc(cx, cy, 300, 0, 2 * math.pi)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(6)
    ctx.stroke()
    rnd = random.Random(1)
    for i in range(10):
        ex = cx + lerp(220 * math.cos(i * 0.628), rnd.uniform(-220, 220), k)
        ey = cy + lerp(220 * math.sin(i * 0.628), rnd.uniform(-220, 220), k)
        d = 1 if (i % 2 == 0 or k < 0.3) else -1
        ctx.set_source_rgba(1, 0.95, 0.7, 0.85)
        ctx.set_line_width(5)
        ctx.arc(ex, ey, 30 + 10 * k * rnd.random(), t * 3 * d, t * 3 * d + 4)
        ctx.stroke()
    bx = 1380
    flick = 0.75 + 0.25 * math.sin(t * 20) * k
    ctx.set_source_rgba(*MINT, (0.8 - 0.6 * k) * flick)
    ctx.set_line_width(6)
    ctx.save()
    ctx.translate(bx, 470)
    ctx.scale(1.3 - 0.45 * k, 1 - 0.35 * k)
    ctx.arc(0, 0, 260, 0, 2 * math.pi)
    ctx.restore()
    ctx.stroke()
    globe(ctx, bx, 470, 130, lon0=-20, lat0=10)
    chip(ctx, "MESSY CORE", cx, 850, 32, CORAL, k)
    chip(ctx, "SHIELD FADES", bx, 850, 32, MINT, k)


@scene
def es_radiation(ctx, u, t, line):
    """Without the bubble, sparkly radiation rains on the ground; the blue air layer slowly peels off into space."""
    sky(ctx, (0.08, 0.1, 0.2), (0.25, 0.35, 0.5))
    gx, gy, r = W / 2, 1150, 700
    ka = cue(line, "air", 0.85)
    peel = seg(u, ka - 0.15, 1.0)
    ctx.set_source_rgba(0.45, 0.75, 1.0, 0.45 * (1 - 0.6 * peel))
    ctx.arc(gx, gy, r + 120 * (1 - 0.5 * peel), 0, 2 * math.pi)
    ctx.fill()
    for i in range(18):                                   # air wisps drifting away
        a = math.pi * 1.15 + i * 0.04
        q = (peel * 1.5 + i * 0.05) % 1 if peel > 0 else 0
        x = gx + (r + 120 + q * 300) * math.cos(a + 0.25)
        y = gy + (r + 120 + q * 300) * math.sin(a + 0.25)
        ctx.set_source_rgba(0.6, 0.85, 1.0, 0.6 * peel * (1 - q))
        ctx.arc(x, y, 16, 0, 2 * math.pi)
        ctx.fill()
    ctx.set_source_rgb(*LAND)
    ctx.arc(gx, gy, r, 0, 2 * math.pi)
    ctx.fill()
    house(ctx, 960, 470, 110)
    tree(ctx, 760, 470, 90)
    rnd = random.Random(8)
    kr = cue(line, "radiation", 0.25)
    for i in range(40):
        x = rnd.uniform(200, 1700)
        q = (t * 0.8 + rnd.random()) % 1
        y = lerp(-20, 460, q)
        ctx.set_source_rgba(1, 0.9, 0.3, 0.9 * seg(u, kr - 0.05, kr + 0.05))
        ctx.set_line_width(3)
        ctx.move_to(x, y)
        ctx.line_to(x - 12, y - 36)
        ctx.stroke()
    chip(ctx, "SPACE RADIATION", 400, 160, 32, LEMON, seg(u, kr, kr + 0.06))
    chip(ctx, "AIR SLOWLY LOST", 1500, 160, 32, (0.6, 0.85, 1.0), peel)


@scene
def es_time_units(ctx, u, t, line):
    """A pie-slicer cuts the globe into 24 wedges; one wedge splits into 60 minutes; clock hands appear."""
    gx, gy, r = 720, 470, 330
    globe(ctx, gx, gy, r, lon0=-t * 15, lat0=90, glow=False)
    k = seg(u, cue(line, "days", 0.45) - 0.05, cue(line, "slices", 0.8))
    n = int(24 * k)
    ctx.set_source_rgba(*PAPER, 0.9)
    ctx.set_line_width(4)
    for i in range(n):
        a = i * 2 * math.pi / 24
        ctx.move_to(gx, gy)
        ctx.line_to(gx + r * math.cos(a), gy + r * math.sin(a))
        ctx.stroke()
    big(ctx, "1 TURN", gx, gy + r + 70, 50, LEMON, seg(u, 0.1, 0.2))
    items = (("DAY", "days"), ("HOURS", "hours"), ("MINUTES", "minutes"))
    for i, (lab, word) in enumerate(items):
        kk = seg(u, cue(line, word, 0.4 + i * 0.1), cue(line, word, 0.4 + i * 0.1) + 0.06)
        chip(ctx, ["1 DAY", "24 HOURS", "1,440 MINUTES"][i], 1450, 300 + i * 150, 40, [LEMON, MINT, CORAL][i], kk)


# ====================================================================== WEIGHT
@scene
def es_weigh_less(ctx, u, t, line):
    """A merry-go-round: kids on the edge lean outward (fling arrows); MR Y on the equator 'floats' a hair higher."""
    sky(ctx, (0.45, 0.72, 0.95), (0.9, 0.95, 1.0))
    hills(ctx, 760, LAND, 15, 1.0, 0.5)
    cx, cy = 760, 640
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(1, 0.32)
    ctx.arc(0, 0, 420, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(*CORAL)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(6)
    ctx.stroke()
    for i in range(4):
        a = t * 1.6 + i * math.pi / 2
        x = cx + 380 * math.cos(a)
        y = cy + 380 * 0.32 * math.sin(a)
        person(ctx, x, y, 70, FOLK[i], t, rot=0.25 * math.cos(a), arms_up=0.6)
        ka = cue(line, "flings", 0.4)
        if u > ka:
            arrow_fat(ctx, x, y - 50, x + 120 * math.cos(a), y - 50 + 40 * math.sin(a), LEMON, 12, seg(u, ka, ka + 0.06))
    kl = cue(line, "less", 0.85)
    if u > kl:
        panel(ctx, 1260, 200, 520, 300, PAPER, seg(u, kl, kl + 0.06))
        big(ctx, "A TINY BIT", 1520, 320, 56, CORAL, seg(u, kl, kl + 0.06))
        big(ctx, "LIGHTER", 1520, 420, 56, CORAL, seg(u, kl, kl + 0.06))


@scene
def es_scale(ctx, u, t, line):
    """Two bathroom scales: Arctic (with an igloo) reads 150, equator (palm tree) reads 149; then they match."""
    sky(ctx, (0.12, 0.24, 0.32), (0.14, 0.3, 0.34))
    km = cue(line, "stop", 0.85)
    for i, (x, place, val0) in enumerate(((560, "NEAR THE ARCTIC", 150), (1360, "AT THE EQUATOR", 149))):
        k0 = 0.02 if i == 0 else cue(line, "equator", 0.55)
        kk = seg(u, k0, k0 + 0.08)
        val = val0 if u < km else (150 if i == 0 else 149 + seg(u, km, km + 0.12))
        panel(ctx, x - 230, 520, 460, 260, (0.92, 0.94, 0.96), kk)
        panel(ctx, x - 130, 560, 260, 100, INK, kk)
        big(ctx, f"{val:.0f} LB" if isinstance(val, int) or val == int(val) else f"{val:.1f} LB", x, 635, 56, MINT, kk)
        chip(ctx, place, x, 860, 30, LEMON if i else (0.7, 0.85, 1.0), kk)
        person(ctx, x, 560, 120, FOLK[i + 1], t, alpha=kk)
    if u > km:
        chip(ctx, "DIFFERENCE DISAPPEARS", W / 2, 180, 38, CORAL, seg(u, km, km + 0.06))


# ====================================================================== IS IT REAL?
@scene
def es_really_q(ctx, u, t, line):
    """MR Y with a telescope looks at the Earth, a giant question mark bounces in."""
    sky(ctx, (0.05, 0.12, 0.2), (0.07, 0.2, 0.26))
    globe(ctx, 1300, 470, 300, lon0=-t * 15, lat0=15)
    astronaut(ctx, 420, 600, 80, t, rot=0.1)
    ctx.set_source_rgb(*PAPER)
    ctx.set_line_width(30)
    ctx.move_to(470, 520)
    ctx.line_to(720, 400)
    ctx.stroke()
    kq = cue(line, "happen", 0.8)
    big(ctx, "REALLY?", 960, 180, 100 * pop(u, kq - 0.2), LEMON)
    for i in range(3):
        k = pop(u, 0.2 + i * 0.1)
        big(ctx, "?", 800 + i * 140, 760 - 20 * math.sin(t * 4 + i), 80 * k, CORAL)


@scene
def es_slowing_now(ctx, u, t, line):
    """A real-time speed readout ticking down by microscopic amounts; MR Y points at a 'LIVE' badge."""
    globe(ctx, 620, 470, 320, lon0=-t * 20, lat0=12)
    panel(ctx, 1080, 250, 700, 340, PAPER)
    big(ctx, "EARTH'S SPIN", 1430, 360, 56, INK, outline=PAPER)
    big(ctx, "SLOWING DOWN", 1430, 450, 64, CORAL, outline=PAPER)
    for i in range(3):                                   # little down-chevrons sliding
        yy = 300 + ((t * 60 + i * 40) % 120)
        ctx.set_source_rgba(*CORAL, 0.8 - ((t * 60 + i * 40) % 120) / 160)
        ctx.set_line_width(10)
        ctx.move_to(1160, yy)
        ctx.line_to(1190, yy + 25)
        ctx.line_to(1220, yy)
        ctx.stroke()
    font(ctx, 28)
    ctx.set_source_rgb(*INK)
    ctx.move_to(1150, 540)
    ctx.show_text("(very, very slowly)")
    ctx.new_path()
    kl = cue(line, "now", 0.7)
    ctx.set_source_rgba(*CORAL, seg(u, kl, kl + 0.05))
    _rr(ctx, 1600, 200, 160, 70, 35)
    ctx.fill()
    big(ctx, "LIVE", 1680, 250, 40, PAPER, seg(u, kl, kl + 0.05))
    ctx.set_source_rgba(1, 1, 1, 0.5 + 0.5 * math.sin(t * 6))
    ctx.arc(1620, 235, 10, 0, 2 * math.pi)
    ctx.fill()


@scene
def es_moon_brake(ctx, u, t, line):
    """The Moon tugs a water bulge on Earth; the bulge rubs like a brake pad (sparks) as the planet turns."""
    gx, gy, r = 760, 470, 290
    mx = 1600 + 30 * math.sin(t * 0.5)
    moon(ctx, mx, 470, 100)
    kt = cue(line, "tides", 0.4)
    b = seg(u, 0.05, kt)
    ctx.save()
    ctx.translate(gx, gy)
    ctx.scale(1 + 0.18 * b, 1 - 0.05 * b)
    ctx.arc(0, 0, r + 26, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgba(*SEA, 0.55)
    ctx.fill()
    globe(ctx, gx, gy, r, lon0=-t * 25, lat0=5, glow=False)
    ctx.set_source_rgba(1, 1, 1, 0.5 * b)
    ctx.set_dash([12, 12])
    ctx.set_line_width(4)
    ctx.move_to(gx + r + 60, gy)
    ctx.line_to(mx - 110, 470)
    ctx.stroke()
    ctx.set_dash([])
    kb = cue(line, "brake", 0.85)
    if u > kb - 0.1:
        k = seg(u, kb - 0.1, kb)
        for i in range(6):
            a = -0.3 + i * 0.12
            ctx.set_source_rgba(*LEMON, k * (0.5 + 0.5 * math.sin(t * 20 + i)))
            ctx.set_line_width(5)
            ctx.move_to(gx + (r + 30) * math.cos(a), gy + (r + 30) * math.sin(a))
            ctx.line_to(gx + (r + 80) * math.cos(a), gy + (r + 80) * math.sin(a))
            ctx.stroke()
        chip(ctx, "TIDAL BRAKE", gx, 860, 36, CORAL, k)
    chip(ctx, "MOON", mx, 640, 30, PAPER, seg(u, 0.05, 0.12))


@scene
def es_milliseconds(ctx, u, t, line):
    """A century calendar stack next to a stopwatch adding '+1.7 ms'; an eye blinks far slower."""
    sky(ctx, (0.1, 0.18, 0.26), (0.12, 0.26, 0.3))
    for i in range(5):
        panel(ctx, 220 + i * 26, 260 - i * 22, 330, 380, PAPER)
    big(ctx, "100 YEARS", 470, 470, 52, CORAL)
    km = cue(line, "milliseconds", 0.5)
    k = seg(u, km - 0.1, km + 0.05)
    big(ctx, "+1.7 ms", 1020, 470, 110 * pop(u, km - 0.1), LEMON)
    kb = cue(line, "blink", 0.85)
    if u > kb - 0.05:
        ex, ey = 1550, 470
        open_ = abs(math.cos(t * 2)) * seg(u, kb - 0.05, kb + 0.05)
        ctx.save()
        ctx.translate(ex, ey)
        ctx.scale(1, max(0.08, open_))
        ctx.arc(0, 0, 120, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgb(*PAPER)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(6)
        ctx.stroke()
        if open_ > 0.3:
            ctx.set_source_rgb(0.3, 0.5, 0.8)
            ctx.arc(ex, ey, 50 * min(1, open_ * 1.3), 0, 2 * math.pi)
            ctx.fill()
        chip(ctx, "A BLINK TAKES FAR LONGER", ex, 700, 30, MINT, seg(u, kb, kb + 0.06))


@scene
def es_trex_day(ctx, u, t, line):
    """A cartoon T. rex in a fern jungle with a 24h clock that is missing a 20-minute slice."""
    sky(ctx, (0.95, 0.65, 0.35), (1.0, 0.85, 0.55))
    hills(ctx, 700, (0.35, 0.55, 0.3), 40, 1.2, 0.4)
    for i in range(6):                                   # ferns
        fx = 120 + i * 330
        for j in range(5):
            a = -math.pi / 2 + (j - 2) * 0.4
            ctx.set_source_rgb(*LAND_D)
            ctx.set_line_width(12)
            ctx.move_to(fx, 760)
            ctx.curve_to(fx + 60 * math.cos(a), 760 + 80 * math.sin(a), fx + 120 * math.cos(a), 760 + 150 * math.sin(a),
                         fx + 140 * math.cos(a), 760 + 190 * math.sin(a))
            ctx.stroke()
    kt = cue(line, "tyrannosaurus", 0.1)
    k = seg(u, kt, kt + 0.2)
    x = lerp(-200, 520, k)
    bob = 8 * math.sin(t * 6) * k
    ctx.save()
    ctx.translate(x, 600 + bob)
    ctx.set_source_rgb(0.4, 0.62, 0.35)
    ctx.move_to(-260, -40); ctx.curve_to(-120, -110, 40, -140, 120, -170)       # tail + body + head
    ctx.line_to(260, -190); ctx.line_to(280, -130); ctx.line_to(170, -110)
    ctx.curve_to(120, -40, 60, 20, -10, 30); ctx.curve_to(-120, 20, -200, -10, -260, -40)
    ctx.close_path()
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(5)
    ctx.stroke()
    ctx.set_line_width(26)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgb(0.35, 0.55, 0.3)
    for lx, sw in ((-20, 1), (50, -1)):
        ctx.move_to(lx, 10)
        ctx.line_to(lx + sw * 20 * math.sin(t * 6), 140)
        ctx.stroke()
    ctx.set_line_width(10)
    ctx.move_to(120, -100)
    ctx.line_to(150, -60)
    ctx.stroke()
    ctx.set_source_rgb(*INK)
    ctx.arc(225, -165, 8, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()
    kc = cue(line, "twenty", 0.75)
    cx, cy, r = 1450, 380, 200
    ctx.set_source_rgb(*PAPER)
    ctx.arc(cx, cy, r, 0, 2 * math.pi)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(8)
    ctx.stroke()
    gap = seg(u, kc, kc + 0.08)
    if gap > 0:
        ctx.move_to(cx, cy)
        ctx.arc(cx, cy, r - 6, -math.pi / 2 - 2 * math.pi * 20 / 1440 * 6 * gap, -math.pi / 2)
        ctx.close_path()
        ctx.set_source_rgb(*CORAL)
        ctx.fill()
        chip(ctx, "DAY ~20 MIN SHORTER", cx, cy + 270, 32, CORAL, gap)
    chip(ctx, "68 MILLION YEARS AGO", 520, 160, 34, LEMON, seg(u, cue(line, "sixty", 0.45), cue(line, "sixty", 0.45) + 0.06))


@scene
def es_25_hours(ctx, u, t, line):
    """A future city under a clock face with 25 marks; the number 25 rolls into place on a flip display."""
    sky(ctx, (0.25, 0.18, 0.45), (0.55, 0.4, 0.65))
    skyline(ctx, 100, 1820, 860, seed=31, hmax=380, lit=0.5)
    cx, cy, r = 960, 360, 220
    ctx.set_source_rgb(*PAPER)
    ctx.arc(cx, cy, r, 0, 2 * math.pi)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(8)
    ctx.stroke()
    k = seg(u, cue(line, "twenty", 0.6) - 0.05, cue(line, "hours", 0.9))
    n = 24 + (1 if k > 0.5 else 0)
    for i in range(n):
        a = i * 2 * math.pi / n - math.pi / 2
        ctx.move_to(cx + (r - 15) * math.cos(a), cy + (r - 15) * math.sin(a))
        ctx.line_to(cx + (r - 40) * math.cos(a), cy + (r - 40) * math.sin(a))
        ctx.set_line_width(6)
        ctx.stroke()
    big(ctx, "25 HOURS" if k > 0.5 else "24 HOURS", cx, cy + 20, 64, CORAL if k > 0.5 else INK, outline=PAPER)
    chip(ctx, "IN ~200 MILLION YEARS", cx, 660, 36, LEMON, seg(u, cue(line, "million", 0.3), cue(line, "million", 0.3) + 0.06))


@scene
def es_atomic_clock(ctx, u, t, line):
    """A lab bench: an atomic clock with orbiting electrons and a zoomed digital readout to the millionth."""
    sky(ctx, (0.85, 0.9, 0.95), (0.95, 0.97, 1.0))
    panel(ctx, 160, 640, 1600, 80, (0.75, 0.78, 0.82))
    cx, cy = 600, 420
    ctx.set_source_rgb(*CORAL)
    ctx.arc(cx, cy, 40, 0, 2 * math.pi)
    ctx.fill()
    for i in range(3):
        ctx.save()
        ctx.translate(cx, cy)
        ctx.rotate(i * math.pi / 3)
        ctx.scale(1, 0.35)
        ctx.arc(0, 0, 200, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgba(*INK, 0.7)
        ctx.set_line_width(4)
        ctx.stroke()
        a = t * (3 + i) + i
        ex = cx + 200 * math.cos(a) * math.cos(i * math.pi / 3) - 70 * math.sin(a) * math.sin(i * math.pi / 3)
        ey = cy + 200 * math.cos(a) * math.sin(i * math.pi / 3) + 70 * math.sin(a) * math.cos(i * math.pi / 3)
        ctx.set_source_rgb(0.3, 0.55, 0.95)
        ctx.arc(ex, ey, 14, 0, 2 * math.pi)
        ctx.fill()
    panel(ctx, 1000, 300, 720, 220, INK)
    tt = 12 * 3600 + 34 * 60 + t
    big(ctx, f"{int(tt // 3600):02d}:{int(tt % 3600 // 60):02d}:{tt % 60:09.6f}", 1360, 440, 62, MINT, outline=INK)
    chip(ctx, "ATOMIC CLOCK", 600, 160, 36, MINT, seg(u, cue(line, "atomic", 0.6), cue(line, "atomic", 0.6) + 0.06))


@scene
def es_billions(ctx, u, t, line):
    """A long timeline rope: 'now' on the left, 'full stop' far off the right edge; the Sun swells to red on the way."""
    sky(ctx, (0.05, 0.08, 0.16), (0.08, 0.12, 0.22))
    p = seg(u, 0.1, 0.95)
    ox = -1400 * p
    ctx.set_source_rgb(*PAPER)
    ctx.set_line_width(8)
    ctx.move_to(100, 620)
    ctx.line_to(4000, 620)
    ctx.stroke()
    for i in range(0, 13):
        x = 200 + i * 300 + ox
        ctx.move_to(x, 600)
        ctx.line_to(x, 640)
        ctx.stroke()
    globe(ctx, 200 + ox, 500, 70, lon0=-t * 20, lat0=10, glow=False)
    chip(ctx, "NOW", 200 + ox, 700, 28, MINT)
    ks = cue(line, "sun", 0.8)
    sc = seg(u, ks - 0.1, ks + 0.1)
    sx = 1650 + ox * 0.3
    sun_disc(ctx, sx, 400, 80 + 100 * sc, t, col=(1.0, lerp(0.82, 0.35, sc), lerp(0.25, 0.2, sc)))
    if sc > 0.3:
        chip(ctx, "THE SUN CHANGES", sx, 700, 30, CORAL, sc)
    chip(ctx, "FULL STOP: BILLIONS OF YEARS", 3400 + ox * 1.2, 700, 30, LEMON)
    big(ctx, "BILLIONS OF YEARS", 760, 170, 80 * pop(u, cue(line, "billions", 0.3)), LEMON)


@scene
def es_relax(ctx, u, t, line):
    """MR Y in a hammock strung between two palm trees on a slowly spinning mini planet; 'zzz' floats up."""
    sky(ctx, (0.1, 0.14, 0.3), (0.3, 0.3, 0.5))
    globe(ctx, W / 2, 1150, 620, lon0=-t * 4, lat0=40, glow=False)
    for px in (640, 1280):
        ctx.set_source_rgb(0.5, 0.35, 0.2)
        ctx.set_line_width(18)
        ctx.move_to(px, 560)
        ctx.line_to(px, 300)
        ctx.stroke()
        tree(ctx, px, 330, 100, col=LAND_D)
    ctx.set_source_rgb(*CORAL)
    ctx.set_line_width(10)
    sag = 120 + 10 * math.sin(t * 1.5)
    ctx.move_to(640, 380)
    ctx.curve_to(800, 380 + sag, 1120, 380 + sag, 1280, 380)
    ctx.stroke()
    astronaut(ctx, 960, 380 + sag * 0.7 - 40, 55, t, rot=math.pi / 2 - 0.05 * math.sin(t * 1.5))
    for i in range(3):
        q = (t * 0.4 + i / 3) % 1
        font(ctx, 40 + 20 * q)
        ctx.set_source_rgba(*PAPER, 1 - q)
        ctx.move_to(1040 + q * 80, 300 - q * 200)
        ctx.show_text("z")
        ctx.new_path()
    ctx.set_source_rgba(0.95, 0.95, 0.85, 0.9)
    ctx.arc(1600, 160, 60, 0, 2 * math.pi)
    ctx.fill()
    chip(ctx, "NO BRAKES COMING", W / 2, 140, 36, MINT, seg(u, cue(line, "brakes", 0.85) - 0.05, cue(line, "brakes", 0.85) + 0.05))


# ====================================================================== RECAP + END
@scene
def es_recap_fast(ctx, u, t, line):
    """Recap card 1: a comic panel strip — STOP sign, wind, wave — sliding in one after another."""
    sky(ctx, (0.12, 0.22, 0.3), (0.14, 0.3, 0.34))
    big(ctx, "INSTANT STOP", W / 2, 150, 70, CORAL)
    items = [("instant", "1 SEC"), ("winds", "1,000 MPH WIND"), ("waves", "COLOSSAL WAVES")]
    for i, (word, lab) in enumerate(items):
        k = seg(u, cue(line, word, 0.2 + i * 0.25), cue(line, word, 0.2 + i * 0.25) + 0.08)
        x = 200 + i * 540
        panel(ctx, x, 260 + (1 - k) * 600, 480, 480, PAPER, k)
        cx, cy = x + 240, 470 + (1 - k) * 600
        if i == 0:
            ctx.set_source_rgba(*CORAL, k)
            ctx.new_path()
            for j in range(8):
                a = j * math.pi / 4 + math.pi / 8
                ctx.line_to(cx + 130 * math.cos(a), cy + 130 * math.sin(a))
            ctx.close_path()
            ctx.fill()
            big(ctx, "STOP", cx, cy + 25, 60, PAPER, k)
        elif i == 1:
            for j in range(6):
                ctx.set_source_rgba(*SEA_D, k)
                ctx.set_line_width(10)
                ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                ctx.move_to(cx - 160 + ((t * 300 + j * 50) % 120), cy - 100 + j * 40)
                ctx.line_to(cx + 120 + ((t * 300 + j * 50) % 120), cy - 100 + j * 40)
                ctx.stroke()
        else:
            ctx.save()
            ctx.rectangle(x, 260 + (1 - k) * 600, 480, 480)
            ctx.clip()
            big_wave(ctx, cx + 40, cy + 160, 260, t, alpha=k, width=400)
            ctx.restore()
        chip(ctx, lab, cx, cy + 290, 30, CORAL, k)


@scene
def es_recap_slow(ctx, u, t, line):
    """Recap card 2: the slow-stop planet morphs (drain) while three checkmarks tick beside it."""
    sky(ctx, (0.1, 0.24, 0.26), (0.12, 0.32, 0.3))
    k = seg(u, cue(line, "oceans", 0.2), cue(line, "equator", 0.6))
    globe(ctx, 620, 480, 330, lon0=-t * 8, lat0=10, drain=k)
    big(ctx, "SLOW STOP", 620, 100, 64, MINT)
    rows = [("poles", "OCEANS AT THE POLES"), ("continent", "EQUATOR CONTINENT"), ("year", "1 DAY = 1 YEAR")]
    for i, (word, lab) in enumerate(rows):
        kk = seg(u, cue(line, word, 0.3 + i * 0.25), cue(line, word, 0.3 + i * 0.25) + 0.06)
        y = 300 + i * 180
        ctx.set_source_rgba(*MINT, kk)
        ctx.arc(1150, y, 40, 0, 2 * math.pi)
        ctx.fill()
        ctx.set_source_rgba(*INK, kk)
        ctx.set_line_width(8)
        ctx.move_to(1130, y)
        ctx.line_to(1148, y + 18)
        ctx.line_to(1175, y - 20)
        ctx.stroke()
        chip(ctx, lab, 1480, y, 30, MINT, kk)


@scene
def es_sunset_ride(ctx, u, t, line):
    """A couple of townsfolk on a hilltop watch a big orange sunset; the camera pulls out to show the curved Earth."""
    z = lerp(1.0, 0.55, seg(u, 0.35, 0.9))
    sky(ctx, (0.95, 0.5, 0.35), (1.0, 0.8, 0.5))
    ctx.save()
    zoom(ctx, z, W / 2, 700)
    sun_disc(ctx, 1300, 560 + 40 * u, 110, t, col=(1.0, 0.6, 0.25))
    ctx.set_source_rgb(0.3, 0.32, 0.42)
    ctx.arc(W / 2, 700 + 3000, 3000, 0, 2 * math.pi)
    ctx.fill()
    person(ctx, 880, 705, 70, CORAL, 0)
    person(ctx, 960, 705, 64, (0.35, 0.6, 0.95), 0)
    ctx.restore()
    kt = cue(line, "thousand", 0.55)
    if u > kt:
        chip(ctx, "1,000 MPH", 1500, 200, 40, LEMON, seg(u, kt, kt + 0.06))
    ka = cue(line, "alive", 0.9)
    if u > ka - 0.05:
        ctx.save()                                         # a heart pops
        ctx.translate(W / 2, 260)
        k = pop(u, ka - 0.05)
        ctx.scale(k, k)
        ctx.move_to(0, 40)
        ctx.curve_to(-90, -20, -60, -90, 0, -40)
        ctx.curve_to(60, -90, 90, -20, 0, 40)
        ctx.set_source_rgb(*CORAL)
        ctx.fill()
        ctx.restore()


@scene
def es_end_question(ctx, u, t, line):
    """A planet split down the middle: a sunny beach side and a starry snow side; two voting buttons pulse."""
    gx, gy, r = W / 2, 470, 330
    ctx.save()
    ctx.arc(gx, gy, r, math.pi / 2, 3 * math.pi / 2)
    ctx.close_path()
    ctx.set_source_rgb(1.0, 0.8, 0.4)
    ctx.fill()
    ctx.arc(gx, gy, r, -math.pi / 2, math.pi / 2)
    ctx.close_path()
    ctx.set_source_rgb(0.12, 0.15, 0.35)
    ctx.fill()
    ctx.restore()
    sun_disc(ctx, gx - 170, gy - 90, 60, t)
    rnd = random.Random(3)
    for _ in range(30):
        ctx.set_source_rgba(1, 1, 1, rnd.uniform(0.4, 1))
        ctx.arc(gx + rnd.uniform(30, 300), gy + rnd.uniform(-250, 250), rnd.uniform(1.5, 3), 0, 2 * math.pi)
        ctx.fill()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(8)
    ctx.arc(gx, gy, r, 0, 2 * math.pi)
    ctx.stroke()
    ks = cue(line, "sunshine", 0.5)
    kn = cue(line, "night", 0.7)
    pulse = 1 + 0.05 * math.sin(t * 5)
    for x, lab, col, k0 in ((330, "SUNSHINE", LEMON, ks), (1590, "NIGHT", (0.6, 0.65, 1.0), kn)):
        k = pop(u, k0)
        ctx.save()
        ctx.translate(x, 470)
        ctx.scale(k * pulse, k * pulse)
        chip(ctx, lab, 0, 0, 48, col)
        ctx.restore()
    kc = cue(line, "comments", 0.9)
    if u > kc - 0.05:
        chip(ctx, "COMMENT BELOW", W / 2, 870, 40, CORAL, seg(u, kc - 0.05, kc + 0.05))


@scene
def es_end_sub(ctx, u, t, line):
    """MR Y stands on a tiny planet that slowly starts spinning again, waving goodbye; the subscribe button lands."""
    sky(ctx, (0.06, 0.16, 0.24), (0.08, 0.24, 0.28))
    globe(ctx, W / 2, 1000, 420, lon0=-t * 12, lat0=60, glow=False)
    astronaut(ctx, W / 2, 520, 70, t, wave=seg(u, 0.5, 0.7))
    from .draw import subscribe_button
    ks = cue(line, "subscribe", 0.1)
    if u > ks:
        subscribe_button(ctx, W / 2, 240, seg(u, ks, ks + 0.5))
    if u > 0.75:
        big(ctx, "SEE YOU THERE!", W / 2, 400, 60, LEMON, seg(u, 0.75, 0.82))


# ====================================================================== THUMBNAILS
def _skid(ctx, x, y, r):
    ctx.set_source_rgba(0.1, 0.1, 0.1, 0.65)
    ctx.set_line_width(14)
    for k in range(2):
        ctx.arc(x, y, r + 30 + k * 30, math.pi * 0.95, math.pi * 1.35)
        ctx.stroke()


@scene
def thumb_es(ctx, th):
    """Thumbnail A: Earth with a red STOP sign stuck on it, skid marks, townsfolk flying off; bold words left."""
    sky(ctx, (0.04, 0.1, 0.18), (0.06, 0.18, 0.24))
    gx, gy, r = 1350, 560, 400
    globe(ctx, gx, gy, r, lon0=-85, lat0=22, equator=True)
    _skid(ctx, gx, gy, r)
    wind_streaks(ctx, 1.3, 1.0, 200, 900, 14, seed=2, alpha=0.6, length=300)
    sx, sy = gx + 240, gy - 330
    ctx.set_source_rgb(0.75, 0.76, 0.8)
    ctx.set_line_width(16)
    ctx.move_to(sx, sy + 40)
    ctx.line_to(sx - 60, sy + 260)
    ctx.stroke()
    ctx.new_path()
    for j in range(8):
        a = j * math.pi / 4 + math.pi / 8
        ctx.line_to(sx + 130 * math.cos(a), sy + 130 * math.sin(a))
    ctx.close_path()
    ctx.set_source_rgb(0.9, 0.12, 0.12)
    ctx.fill_preserve()
    ctx.set_source_rgb(1, 1, 1)
    ctx.set_line_width(10)
    ctx.stroke()
    big(ctx, "STOP", sx, sy + 26, 76, (1, 1, 1), outline=(0.55, 0.05, 0.05))
    for i, (px, py, rot) in enumerate(((1700, 520, 1.2), (1800, 680, 2.0), (1620, 800, 0.7))):
        person(ctx, px, py, 70, FOLK[i], 0, rot=rot, arms_up=1)
    big(ctx, "WHAT IF", 70, 300, 150, PAPER, anchor="l")
    big(ctx, "EARTH", 70, 480, 170, LEMON, anchor="l")
    big(ctx, "STOPPED", 70, 660, 150, CORAL, anchor="l", max_w=820)
    big(ctx, "SPINNING?", 70, 830, 130, PAPER, anchor="l", max_w=820)


@scene
def thumb_es_b(ctx, th):
    """Thumbnail B: half day / half night Earth with a giant brake caliper, title top and bottom."""
    sky(ctx, (0.05, 0.08, 0.2), (0.1, 0.16, 0.3))
    gx, gy, r = W / 2, 560, 360
    globe(ctx, gx, gy, r, lon0=-20, lat0=18, night=0.0, equator=True)
    px, py = gx + r * 0.72, gy - r * 0.55                # big pause badge = the planet is paused
    for i in range(10):
        a = i * math.pi / 5
        ctx.set_source_rgb(*LEMON)
        ctx.set_line_width(10)
        ctx.move_to(px + 150 * math.cos(a), py + 150 * math.sin(a))
        ctx.line_to(px + 205 * math.cos(a), py + 205 * math.sin(a))
        ctx.stroke()
    ctx.arc(px, py, 125, 0, 2 * math.pi)
    ctx.set_source_rgb(0.9, 0.12, 0.12)
    ctx.fill_preserve()
    ctx.set_source_rgb(1, 1, 1)
    ctx.set_line_width(12)
    ctx.stroke()
    ctx.rectangle(px - 48, py - 60, 32, 120)
    ctx.rectangle(px + 16, py - 60, 32, 120)
    ctx.fill()
    for i, (qx, qy, rot) in enumerate(((gx - r - 60, gy + 120, -0.8), (gx + r + 130, gy + 230, 2.4))):
        person(ctx, qx, qy, 80, FOLK[i + 2], 0, rot=rot, arms_up=1)
    sun_disc(ctx, 260, 300, 110, 0.5)
    big(ctx, "WHAT IF EARTH", W / 2, 170, 140, PAPER, max_w=1800)
    big(ctx, "STOPPED SPINNING?", W / 2, 1010, 140, LEMON, max_w=1800)
