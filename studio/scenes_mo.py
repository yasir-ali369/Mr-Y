"""Video 005 — What If the Moon Disappeared? One scene per narration line; each acts out its sentence.
Look: CYANOTYPE engraving (moonkit) — Prussian-blue paper, white ink lines + hatching, serif plates,
moon-gold only for the Moon. No astronaut (Earth topic): ordinary people. No captions -> full frame usable,
keep the top-left corner (watermark) clear."""
import math
import random

import cairocffi as cairo

from .draw import W, H, lerp, seg
from .moonkit import (GOLD, INK, MIDB, PALE, PRUSS, PRUSS_D, RUST, SEAB, arrow, beetle, bird, calendar, capsule,
                      circle, clock, coral, crab, font, footprint, frame, globe_ink, ground, hatch, headline, house,
                      ink, lion, moon, paper, path, person, phone, pop, sea, shape, spin_top, starfish, stars, sun_ink,
                      tag)
from .scenes import cue, scene

MARS = (0.85, 0.48, 0.33)


def mix(a, b, k):
    return tuple(lerp(x, y, k) for x, y in zip(a, b))


def night(ctx, t, dark=0.0, n=90, seed=3, star_a=1.0):
    top = mix(PRUSS, PRUSS_D, dark)
    paper(ctx, t, top=top, bot=mix(top, (0.02, 0.06, 0.14), 0.5), seed=seed)
    if n:
        stars(ctx, t, n, seed=seed, alpha=star_a, y1=H * 0.75)


def kc(line, w, d):
    return cue(line, w, d)


def appear(u, line, w, d, dur=0.06):
    k = cue(line, w, d)
    return seg(u, k - 0.02, k + dur)


def vanish_sparks(ctx, x, y, r, k, t, seed=4):
    """The Moon dissolving into gold dust as k goes 0 -> 1."""
    rnd = random.Random(seed)
    for i in range(120):
        ang, rr = rnd.uniform(0, 2 * math.pi), r * math.sqrt(rnd.random())
        out = k * rnd.uniform(60, 260)
        px, py = x + (rr + out) * math.cos(ang), y + (rr + out) * math.sin(ang) - k * 40
        a = min(1, k * 8) * (1 - k) * (0.6 + 0.4 * math.sin(t * 9 + i))
        if a > 0.02:
            circle(ctx, px, py, rnd.uniform(2, 6), fill=GOLD, a=a, w=0)


def roof(ctx, y, a=1.0):
    shape(ctx, [(-40, H + 20), (-40, y + 60), (W * 0.62, y - 20), (W + 40, y + 140), (W + 40, H + 20)], fill=PRUSS_D, a=a, w=5)
    hatch(ctx, lambda c: (c.move_to(-40, H + 20), c.line_to(-40, y + 60), c.line_to(W * 0.62, y - 20),
                          c.line_to(W + 40, y + 140), c.line_to(W + 40, H + 20), c.close_path()),
          0, y - 40, W, H, gap=22, angle=0.25, a=0.25 * a)


# ====================================================================== HOOK
@scene
def mo_hook_roof(ctx, u, t, line):
    """Night roof: you lie back on the shingles; the big full Moon rises and glows on 'Moon'."""
    night(ctx, t, 0.15)
    km = cue(line, "moon", 0.85)
    my = lerp(560, 300, seg(u, 0.0, km))
    moon(ctx, 1380, my, 150 + 20 * seg(u, km - 0.05, km + 0.05), a=1, glow=0.6 + 0.6 * seg(u, km - 0.05, km + 0.1), t=t)
    roof(ctx, 820)
    lie = seg(u, 0.05, cue(line, "lie", 0.5))
    person(ctx, 640, 860 - 40 * lie, 120, t, rot=-lie * 1.35, arms=0.1)


@scene
def mo_hook_blink(ctx, u, t, line):
    """Eyelids close on 'blink', open on 'open'; the Moon is gone, only a fading ring of glow is left."""
    night(ctx, t, 0.2)
    kb, ko = cue(line, "blink", 0.08), cue(line, "open", 0.35)
    gone = u > (kb + ko) / 2
    if not gone:
        moon(ctx, 1380, 300, 170, t=t)
    else:
        k = seg(u, ko, ko + 0.25)
        circle(ctx, 1380, 300, 170, a=0.6 * (1 - k), w=3, col=GOLD)
        ctx.set_dash([10, 14])
        circle(ctx, 1380, 300, 170, a=0.5, w=2)
        ctx.set_dash([])
        tag(ctx, "GONE", 1380, 540, 46, GOLD, appear(u, line, "gone", 0.6))
        headline(ctx, "?", 1380, 340, 160 * pop(u, cue(line, "empty", 0.85)), INK, 0.8)
    roof(ctx, 860)
    person(ctx, 640, 820, 120, t, rot=-1.35, arms=0.1)
    # eyelids
    close = seg(u, kb - 0.04, kb + 0.02) * (1 - seg(u, ko - 0.03, ko + 0.04))
    if close > 0.01:
        h = H / 2 * 0.86 * close
        ctx.set_source_rgba(0.08, 0.17, 0.32, 1)
        ctx.rectangle(0, 0, W, h)
        ctx.rectangle(0, H - h, W, h)
        ctx.fill()
        ink(ctx, 6, INK, 0.5)
        ctx.move_to(0, h)
        ctx.curve_to(W * 0.3, h + 40, W * 0.7, h + 40, W, h)
        ctx.move_to(0, H - h)
        ctx.curve_to(W * 0.3, H - h - 40, W * 0.7, H - h - 40, W, H - h)
        ctx.stroke()
        headline(ctx, "BLINK", W / 2, H / 2 + 30, 90, INK, close)


@scene
def mo_hook_q(ctx, u, t, line):
    """Three engraved panels pop on the questions: crashing ocean, a wobbling Earth, a person with a question mark."""
    night(ctx, t, 0.1, n=40)
    words = (("oceans", 0.2), ("wobble", 0.45), ("survive", 0.8))
    for i, (w, d) in enumerate(words):
        k = 0.3 + 0.7 * appear(u, line, w, d)
        x = 340 + i * 620
        frame(ctx, x - 270, 240, 540, 520, k)
        ctx.save()
        ctx.rectangle(x - 262, 248, 524, 504)
        ctx.clip()
        if i == 0:
            sea(ctx, 560 + 50 * math.sin(t * 2.5), t * 2, k, amp=40)
            cy = 420 + 25 * math.sin(t * 3)
            path(ctx, [(x - 230, 640)])
            ctx.curve_to(x - 120, 620, x - 60, cy, x + 60, cy)
            ctx.curve_to(x + 170, cy, x + 190, cy + 90, x + 120, cy + 110)
            ctx.curve_to(x + 80, cy + 120, x + 70, cy + 70, x + 110, cy + 60)
            ctx.curve_to(x + 60, cy + 150, x + 120, 600, x + 240, 640)
            ctx.line_to(x + 240, 760)
            ctx.line_to(x - 230, 760)
            ctx.close_path()
            ctx.set_source_rgba(*SEAB, k)
            ctx.fill_preserve()
            ink(ctx, 4, INK, k)
            ctx.stroke()
            for j in range(6):
                circle(ctx, x + 100 + 30 * math.cos(t * 3 + j), cy - 20 - 15 * j % 40, 6, fill=INK, a=k, w=0)
        elif i == 1:
            globe_ink(ctx, x, 500, 170, lon0=t * 40, a=k)
            ctx.save()
            ctx.translate(x, 500)
            ctx.rotate(0.4 * math.sin(t * 2.2))
            ink(ctx, 4, GOLD, k)
            ctx.move_to(0, -230)
            ctx.line_to(0, 230)
            ctx.stroke()
            ctx.restore()
        else:
            person(ctx, x - 40, 720, 130, t, arms=0.5 * (1 + math.sin(t * 3)) * 0.4, a=k)
            headline(ctx, "?", x + 120, 470, 170 + 15 * math.sin(t * 4), GOLD, k)
        ctx.restore()


@scene
def mo_hook_promise(ctx, u, t, line):
    """A timeline: SECOND, NIGHT, YEAR markers light up as a moon-gold dot travels along it."""
    night(ctx, t, 0.1)
    ink(ctx, 5, INK, 0.9)
    ctx.move_to(260, 560)
    ctx.line_to(1660, 560)
    ctx.stroke()
    arrow(ctx, 1600, 560, 1700, 560, INK, 0.9, 5)
    marks = (("second", "SECOND BY SECOND", 0.3), ("night", "NIGHT BY NIGHT", 0.55), ("year", "YEAR BY YEAR", 0.8))
    for i, (w, label, d) in enumerate(marks):
        x = 420 + i * 540
        k = appear(u, line, w, d)
        circle(ctx, x, 560, 22, fill=GOLD if k > 0.5 else PRUSS_D, a=1, w=4)
        tag(ctx, label, x, 470 - 10 * k, 34, GOLD if k > 0.5 else INK, 0.4 + 0.6 * k)
        if i == 0:
            clock(ctx, x, 720, 70, t * 0.5, 0.4 + 0.6 * k)
        elif i == 1:
            moon(ctx, x, 720, 60, 0.4 + 0.6 * k, glow=0.3, lit=0.5, t=t)
        else:
            globe_ink(ctx, x, 720, 70, lon0=t * 30, a=0.4 + 0.6 * k, grid=False)
    dx = lerp(300, 1560, seg(u, 0.1, 0.92))
    moon(ctx, dx, 560, 18, glow=1.2, t=t)
    headline(ctx, "LET'S FIND OUT", W / 2, 260, 96, INK, seg(u, 0.0, 0.12))


# ====================================================================== MEET THE MOON
@scene
def mo_meet_size(ctx, u, t, line):
    """Earth and Moon side by side, to scale (about 1/4 as wide), with engraved dimension lines."""
    night(ctx, t, 0.0, n=60)
    k = appear(u, line, "quarter", 0.5)
    globe_ink(ctx, 640, 560, 330, lon0=-60 + t * 8)
    moon(ctx, 1480, 560, 90, glow=0.5, t=t)
    ink(ctx, 3, INK, k)
    for x0, x1, y in ((310, 970, 940), (1390, 1570, 940)):
        ctx.move_to(x0, y)
        ctx.line_to(x1, y)
        ctx.move_to(x0, y - 18)
        ctx.line_to(x0, y + 18)
        ctx.move_to(x1, y - 18)
        ctx.line_to(x1, y + 18)
    ctx.stroke()
    tag(ctx, "EARTH", 640, 1000, 32, INK, k)
    tag(ctx, "MOON", 1480, 1000, 32, GOLD, k)
    headline(ctx, "ABOUT 1/4 AS WIDE", 1480, 300, 64, GOLD, k)
    tag(ctx, "HUGE FOR A MOON", 1480, 380, 30, INK, appear(u, line, "huge", 0.85))


@scene
def mo_meet_light(ctx, u, t, line):
    """A long distance line Earth -> Moon (239,000 mi); a pulse of moonlight races to a person's eye, timer to 1.3 s."""
    night(ctx, t, 0.05, n=70)
    globe_ink(ctx, 260, 560, 150, lon0=-80 + t * 10)
    moon(ctx, 1680, 560, 70, t=t)
    ctx.set_dash([14, 12])
    ink(ctx, 3, INK, 0.7)
    ctx.move_to(420, 560)
    ctx.line_to(1600, 560)
    ctx.stroke()
    ctx.set_dash([])
    tag(ctx, "~239,000 MILES", 1010, 500, 36, INK, appear(u, line, "thousand", 0.25))
    kl = cue(line, "light", 0.6)
    q = seg(u, kl, min(1, kl + 0.3))
    if u > kl:
        px = lerp(1600, 420, q)
        ctx.set_source_rgba(*GOLD, 0.9)
        ink(ctx, 10, GOLD, 0.9)
        ctx.move_to(px, 560)
        ctx.line_to(min(1600, px + 160), 560)
        ctx.stroke()
        circle(ctx, px, 560, 14, fill=GOLD, a=1, w=0)
    secs = 1.3 * q
    headline(ctx, f"{secs:.1f} s", 1010, 760, 110, GOLD, appear(u, line, "light", 0.6))
    tag(ctx, "ONE AND A THIRD SECONDS", 1010, 850, 30, INK, appear(u, line, "seconds", 0.85))


@scene
def mo_meet_born(ctx, u, t, line):
    """Giant impact: a Mars-sized world hits the young Earth on 'smashed'; debris ring forms and becomes the Moon."""
    night(ctx, t, 0.3, n=50)
    ks = cue(line, "smashed", 0.35)
    kf = cue(line, "formed", 0.8)
    ex, ey = 960, 560
    hit = seg(u, ks - 0.01, ks + 0.05)
    circle(ctx, ex, ey, 230, fill=(0.55, 0.3, 0.25), a=1, w=5)
    hatch(ctx, lambda c: c.arc(ex, ey, 230, 0, 2 * math.pi), ex - 240, ey - 240, ex + 240, ey + 240, gap=16, angle=0.8,
          col=RUST, a=0.5)
    if u < ks:
        q = seg(u, 0.0, ks)
        px, py = lerp(150, ex - 280, q), lerp(250, ey - 120, q)
        circle(ctx, px, py, 120, fill=MARS, a=1, w=5)
        tag(ctx, "MARS-SIZED WORLD", px, py + 160, 30, INK, 1)
    else:
        rnd = random.Random(5)
        ring = seg(u, ks, kf)
        for i in range(160):
            ang = rnd.uniform(0, 2 * math.pi) + t * 0.6 * rnd.uniform(0.5, 1)
            rr = 320 + rnd.uniform(-40, 40) + (1 - ring) * 0
            px, py = ex + rr * math.cos(ang), ey + rr * 0.35 * math.sin(ang)
            a = (1 - seg(u, kf, kf + 0.1)) * min(1, hit * 2)
            circle(ctx, px - (1 - hit) * 200, py, rnd.uniform(3, 9), fill=GOLD if i % 3 else RUST, a=a, w=0)
        if hit < 1:
            rg = cairo.RadialGradient(ex - 230, ey - 100, 0, ex - 230, ey - 100, 300)
            rg.add_color_stop_rgba(0, 1, 0.9, 0.6, 1 - hit)
            rg.add_color_stop_rgba(1, 1, 0.5, 0.2, 0)
            ctx.set_source(rg)
            ctx.paint()
        km = seg(u, kf - 0.05, kf + 0.08)
        moon(ctx, ex + 380, ey - 200, 70 * km, a=km, t=t)
    tag(ctx, "4.5 BILLION YEARS AGO", W / 2, 960, 40, GOLD, appear(u, line, "billion", 0.55))


@scene
def mo_meet_mirror(ctx, u, t, line):
    """Sunlight goes to the Moon and bounces down to a sleeping town at night: 'a giant mirror'."""
    night(ctx, t, 0.15, n=60)
    sun_ink(ctx, 170, 220, 90, t=t)
    moon(ctx, 1150, 260, 110, t=t)
    for i in range(5):
        y0 = 180 + i * 25
        q = (t * 0.6 + i * 0.2) % 1
        ink(ctx, 3, GOLD, 0.8)
        ctx.move_to(280, y0)
        ctx.line_to(1040, 220 + i * 18)
        ctx.stroke()
        circle(ctx, lerp(280, 1040, q), lerp(y0, 220 + i * 18, q), 6, fill=GOLD, a=1, w=0)
    kb = appear(u, line, "bouncing", 0.7)
    for i in range(4):
        ink(ctx, 3, GOLD, 0.8 * kb)
        x1 = 900 + i * 220
        ctx.move_to(1150, 370)
        ctx.line_to(x1, 820)
        ctx.stroke()
    ground(ctx, 850)
    for i in range(4):
        house(ctx, 850 + i * 230, 860, 120, lit=0.2)
    tag(ctx, "NO LIGHT OF ITS OWN", 1150, 470, 32, INK, appear(u, line, "light", 0.3))
    headline(ctx, "A GIANT MIRROR", 560, 560, 78, GOLD, appear(u, line, "mirror", 0.55))


@scene
def mo_meet_drift(ctx, u, t, line):
    """The Moon inches away from Earth along a ruler; a fingernail grows at the same pace: 1.5 in a year."""
    night(ctx, t, 0.05, n=60)
    globe_ink(ctx, 230, 380, 140, lon0=t * 15)
    mx = 1100 + 120 * seg(u, 0.05, 0.95)
    moon(ctx, mx, 380, 60, t=t)
    arrow(ctx, mx + 80, 380, mx + 200, 380, GOLD, 1, 5)
    ink(ctx, 3, INK, 0.8)
    ctx.move_to(400, 520)
    ctx.line_to(1500, 520)
    ctx.stroke()
    for i in range(23):
        x = 400 + i * 50
        ctx.move_to(x, 520)
        ctx.line_to(x, 500 if i % 5 else 485)
    ctx.stroke()
    tag(ctx, "1.5 INCHES EVERY YEAR", 960, 610, 38, GOLD, appear(u, line, "inches", 0.4))
    kf = appear(u, line, "fingernails", 0.85)
    # finger
    fx, fy = 960, 860
    shape(ctx, [(fx - 260, fy + 60), (fx + 120, fy + 60), (fx + 170, fy), (fx + 120, fy - 60), (fx - 260, fy - 60)],
          fill=(0.98, 0.88, 0.76), a=kf, w=4)
    grow = 10 + 30 * seg(u, cue(line, "fingernails", 0.85), 1)
    shape(ctx, [(fx + 40, fy - 45), (fx + 110 + grow * 0.3, fy - 45), (fx + 150 + grow, fy), (fx + 110 + grow * 0.3, fy + 45),
                (fx + 40, fy + 45)], fill=(1, 0.95, 0.92), a=kf, w=3)
    tag(ctx, "SAME SPEED AS YOUR NAILS", fx - 60, fy + 140, 30, INK, kf)


# ====================================================================== SECOND ZERO
@scene
def mo_zero_snap(ctx, u, t, line):
    """The Moon hangs in the sky; 'explosion' and 'crash' are stamped out; on 'poof' it dissolves into gold dust."""
    night(ctx, t, 0.15)
    kp = cue(line, "poof", 0.6)
    k = seg(u, kp - 0.01, kp + 0.2)
    if k < 1:
        moon(ctx, 960, 420, 190 * (1 - 0.3 * k), a=1 - k, t=t)
    vanish_sparks(ctx, 960, 420, 190, k, t)
    for w, d, x in (("explosion", 0.3, 420), ("crash", 0.42, 1500)):
        ka = appear(u, line, w, d)
        tag(ctx, w.upper(), x, 820, 40, INK, ka)
        if ka > 0.5:
            ink(ctx, 7, RUST, ka)
            ctx.move_to(x - 140, 840)
            ctx.line_to(x + 140, 800)
            ctx.stroke()
    headline(ctx, "POOF.", 960, 900, 110, GOLD, appear(u, line, "poof", 0.6))
    ground(ctx, 980)


@scene
def mo_zero_delay(ctx, u, t, line):
    """The Moon is already gone (dashed outline) but its last light is still flying toward your eye for ~1 s."""
    night(ctx, t, 0.2)
    ctx.set_dash([10, 12])
    circle(ctx, 1600, 260, 110, a=0.7, w=3)
    ctx.set_dash([])
    tag(ctx, "ALREADY GONE", 1600, 420, 30, INK, 0.9)
    q = seg(u, 0.05, 0.85)
    px, py = lerp(1500, 520, q), lerp(330, 700, q)
    if q < 1:
        ink(ctx, 12, GOLD, 0.9)
        ctx.move_to(px, py)
        ctx.line_to(px + 150 * 0.93, py - 150 * 0.36)
        ctx.stroke()
        circle(ctx, px, py, 16, fill=GOLD, a=1, w=0)
    # big eye
    ex, ey = 420, 760
    ctx.save()
    ctx.translate(ex, ey)
    ctx.scale(1, 0.55)
    circle(ctx, 0, 0, 150, fill=(0.97, 0.97, 1), a=1, w=6)
    ctx.restore()
    circle(ctx, ex + 20, ey - 5, 60, fill=MIDB, a=1, w=4)
    circle(ctx, ex + 20, ey - 5, 28, fill=PRUSS_D, a=1, w=0)
    circle(ctx, ex + 20, ey - 5, 12, fill=GOLD, a=q, w=0)
    clock(ctx, 1000, 820, 90, q * 0.5)
    tag(ctx, "LAST LIGHT STILL ON ITS WAY", 1100, 960, 32, GOLD, appear(u, line, "light", 0.75))


@scene
def mo_zero_gone(ctx, u, t, line):
    """Dark sky over a town; NO CRASH, NO SHAKING, NO SOUND tick on; a seismograph line stays perfectly flat."""
    night(ctx, t, 0.45 * seg(u, 0, 0.15))
    ground(ctx, 860)
    for i in range(6):
        house(ctx, 200 + i * 300, 870, 120 + 20 * (i % 2), lit=0.6)
    frame(ctx, 1150, 180, 620, 200)
    ink(ctx, 4, RUST, 1)
    ctx.move_to(1180, 280)
    for x in range(1180, 1740, 8):
        ctx.line_to(x, 280 + 1.5 * math.sin(x * 0.3 + t * 10))
    ctx.stroke()
    tag(ctx, "SEISMOGRAPH: FLAT", 1460, 410, 28, INK, 1)
    for i, (w, d) in enumerate((("crash", 0.3), ("shaking", 0.42), ("sound", 0.55))):
        k = appear(u, line, w, d)
        tag(ctx, "NO " + w.upper(), 380, 260 + i * 110, 40, INK, k)
        if k > 0.3:
            ink(ctx, 6, GOLD, k)
            ctx.move_to(120, 260 + i * 110)
            ctx.line_to(140, 280 + i * 110)
            ctx.line_to(175, 235 + i * 110)
            ctx.stroke()
    headline(ctx, "NOT EVEN A BUMP", 960, 700, 70, GOLD, appear(u, line, "bump", 0.9))


@scene
def mo_zero_why(ctx, u, t, line):
    """Forces on you: Earth's gravity = huge arrow down, the Moon's pull = tiny arrow up that fades on 'let go'."""
    night(ctx, t, 0.3, n=50)
    ground(ctx, 760)
    person(ctx, 960, 760, 150, t)
    ks = cue(line, "tiny", 0.3)
    kg = cue(line, "gravity", 0.55)
    kl = cue(line, "let", 0.9)
    a_up = seg(u, ks - 0.03, ks + 0.05) * (1 - seg(u, kl - 0.02, kl + 0.08))
    arrow(ctx, 1080, 520, 1080, 470, GOLD, a_up, 6, 16)
    tag(ctx, "MOON'S PULL", 1250, 480, 28, GOLD, a_up)
    kgg = 0.35 + 0.65 * seg(u, kg - 0.04, kg + 0.05)
    arrow(ctx, 760, 440, 760, 440 + 360 * kgg, INK, 1, 16, 40)
    tag(ctx, "EARTH'S GRAVITY", 560, 620, 32, INK, kgg)
    moon(ctx, 1500, 200, 60, a=1 - seg(u, kl - 0.02, kl + 0.08), t=t)
    headline(ctx, "YOU'D NEVER FEEL IT", 960, 950, 72, GOLD, appear(u, line, "never", 0.8))


@scene
def mo_zero_orbit(ctx, u, t, line):
    """Earth keeps circling the Sun; its path has a small monthly wiggle that smooths out into a clean curve."""
    night(ctx, t, 0.25, n=70)
    sun_ink(ctx, 300, 560, 120, t=t)
    ks = cue(line, "smoothing", 0.85)
    wig = 1 - seg(u, ks - 0.15, ks + 0.05)
    ink(ctx, 3, INK, 0.8)
    for i in range(301):
        ang = -0.9 + i / 300 * 1.8
        rr = 1250 + 26 * wig * math.sin(i / 300 * 2 * math.pi * 9)
        x, y = 300 + rr * math.cos(ang) * 0.9, 560 + rr * math.sin(ang) * 0.45
        (ctx.move_to if i == 0 else ctx.line_to)(x, y)
    ctx.stroke()
    q = seg(u, 0.0, 1.0)
    ang = -0.6 + 1.2 * q
    rr = 1250 + 26 * wig * math.sin((ang + 0.9) / 1.8 * 2 * math.pi * 9)
    gx, gy = 300 + rr * math.cos(ang) * 0.9, 560 + rr * math.sin(ang) * 0.45
    globe_ink(ctx, gx, gy, 60, lon0=t * 60, grid=False)
    tag(ctx, "STILL CIRCLING THE SUN", 1300, 160, 34, INK, appear(u, line, "circling", 0.15))
    tag(ctx, "MONTHLY WIGGLE", 1450, 940, 30, GOLD, appear(u, line, "wiggle", 0.6) * wig + 0.001)
    tag(ctx, "SMOOTH PATH", 1450, 940, 30, INK, seg(u, ks, ks + 0.05))


@scene
def mo_zero_phones(ctx, u, t, line):
    """A city at night: phone screens flicker on in every window; people point at the empty spot in the sky."""
    night(ctx, t, 0.4, n=60)
    ctx.set_dash([10, 12])
    circle(ctx, 1500, 230, 100, a=0.6, w=3)
    ctx.set_dash([])
    rnd = random.Random(8)
    kp = cue(line, "phone", 0.25)
    for i in range(9):
        x, h = 80 + i * 210, rnd.uniform(260, 480)
        shape(ctx, [(x, 900), (x + 170, 900), (x + 170, 900 - h), (x, 900 - h)], fill=PRUSS_D, a=1, w=3)
        for j in range(int(h // 70)):
            for c in range(2):
                on = (rnd.random() < seg(u, kp - 0.05, kp + 0.3) * 1.1)
                shape(ctx, [(x + 25 + c * 70, 900 - h + 30 + j * 70), (x + 75 + c * 70, 900 - h + 30 + j * 70),
                            (x + 75 + c * 70, 900 - h + 70 + j * 70), (x + 25 + c * 70, 900 - h + 70 + j * 70)],
                      fill=GOLD if on else MIDB, a=1, w=1.5, fa=0.9 if on else 0.5)
    ground(ctx, 900)
    for i in range(5):
        person(ctx, 380 + i * 260, 1010, 70, t, point=-0.9 - 0.1 * i, a=appear(u, line, "pointing", 0.75) * 0.9 + 0.1)
    phone(ctx, 1700, 760, 200, glow=seg(u, kp, kp + 0.1))
    n = int(1_000_000 * seg(u, kp, 1) ** 2)
    tag(ctx, f"{n:,} MESSAGES", 1700, 620, 30, GOLD, seg(u, kp, kp + 0.05))


# ====================================================================== THE FIRST NIGHT
@scene
def mo_night_dark(ctx, u, t, line):
    """A countryside farm: moonlit shadows fade and the land sinks into deep darkness, far from a glowing city."""
    k = seg(u, 0.05, cue(line, "darker", 0.4) + 0.1)
    night(ctx, t, 0.2 + 0.8 * k, n=110, star_a=0.5 + 0.5 * k)
    g = cairo.RadialGradient(1750, 900, 0, 1750, 900, 500)
    g.add_color_stop_rgba(0, *GOLD, 0.5 * appear(u, line, "city", 0.85))
    g.add_color_stop_rgba(1, *GOLD, 0)
    ctx.set_source(g)
    ctx.paint()
    ground(ctx, 820)
    house(ctx, 700, 830, 170, lit=0.5)
    for i in range(6):
        x = 1050 + i * 70
        shape(ctx, [(x, 830), (x + 20, 700), (x + 40, 830)], fill=MIDB, a=1, w=3)
    ctx.set_source_rgba(0.0, 0.02, 0.06, 0.55 * k)
    ctx.paint()
    tag(ctx, "FAR FROM CITY LIGHTS", 1600, 700, 30, GOLD, appear(u, line, "city", 0.85))
    headline(ctx, "DARKER", 600, 300, 110, INK, appear(u, line, "darker", 0.4))


@scene
def mo_night_lux(ctx, u, t, line):
    """Brightness bars: full-moon night vs no-moon night (~250x); then the full-moon bar is struck out for good."""
    night(ctx, t, 0.5, n=60)
    kb = appear(u, line, "brighter", 0.35)
    base = 860
    hfull = 440 * (0.1 + 0.9 * kb)
    shape(ctx, [(560, base), (760, base), (760, base - hfull), (560, base - hfull)], fill=GOLD, a=1, w=4)
    shape(ctx, [(1160, base), (1360, base), (1360, base - 6), (1160, base - 6)], fill=PALE, a=1, w=4)
    moon(ctx, 660, base - hfull - 90, 50, glow=0.3, t=t)
    ctx.set_dash([8, 10])
    circle(ctx, 1260, base - 100, 50, a=0.6, w=3)
    ctx.set_dash([])
    tag(ctx, "FULL MOON NIGHT", 660, 930, 30, INK, 1)
    tag(ctx, "NO MOON", 1260, 930, 30, INK, 1)
    headline(ctx, "~250x", 1000, 520, 96, GOLD, kb)
    kf = appear(u, line, "forever", 0.9)
    if kf > 0:
        ink(ctx, 12, RUST, kf)
        ctx.move_to(520, base - hfull - 30)
        ctx.line_to(800, base + 20)
        ctx.stroke()
    tag(ctx, "EVERY NIGHT = DARK NIGHT", 1300, 640, 40, GOLD, appear(u, line, "every", 0.8))


@scene
def mo_night_stars(ctx, u, t, line):
    """With no Moon glare the sky fills with sharp stars and the Milky Way; an astronomer at a telescope cheers."""
    k = appear(u, line, "sharper", 0.5, 0.15)
    paper(ctx, t, top=PRUSS_D, seed=11)
    stars(ctx, t, int(80 + 260 * k), seed=12, alpha=1, y1=H * 0.8, size=1 + 0.4 * k)
    ctx.save()
    ctx.translate(960, 380)
    ctx.rotate(-0.35)
    for i in range(int(200 * k)):
        rnd = random.Random(i)
        circle(ctx, rnd.gauss(0, 700), rnd.gauss(0, 60), rnd.uniform(1, 2.5), fill=INK, a=0.7, w=0)
    ctx.restore()
    ground(ctx, 880)
    # telescope
    ctx.save()
    ctx.translate(1300, 760)
    ctx.rotate(-0.6)
    shape(ctx, [(-20, -25), (230, -40), (230, 40), (-20, 25)], fill=PALE, a=1, w=4)
    ctx.restore()
    ink(ctx, 6, INK, 1)
    ctx.move_to(1300, 770)
    ctx.line_to(1240, 890)
    ctx.move_to(1300, 770)
    ctx.line_to(1370, 890)
    ctx.stroke()
    cheer = appear(u, line, "cheer", 0.9)
    person(ctx, 1120, 890, 110, t, arms=cheer * (0.7 + 0.3 * math.sin(t * 10)))
    tag(ctx, "NO MOON GLARE", 500, 820, 34, INK, appear(u, line, "glare", 0.3))


@scene
def mo_night_sun(ctx, u, t, line):
    """A giant Sun vs a tiny Moon on a brightness scale (400,000x); a thermometer stays perfectly steady."""
    night(ctx, t, 0.1, n=40)
    k = appear(u, line, "brighter", 0.5)
    sun_ink(ctx, 520, 480, 230 * (0.5 + 0.5 * k), t=t)
    moon(ctx, 1150, 480, 28, glow=0.2, t=t)
    headline(ctx, "400,000x BRIGHTER", 840, 860, 80, GOLD, k)
    tx, ty = 1550, 280
    shape(ctx, [(tx - 30, ty), (tx + 30, ty), (tx + 30, ty + 450), (tx - 30, ty + 450)], fill=PRUSS_D, a=1, w=4)
    circle(ctx, tx, ty + 490, 60, fill=RUST, a=1, w=4)
    lvl = 0.55 + 0.01 * math.sin(t * 3)
    shape(ctx, [(tx - 16, ty + 450), (tx + 16, ty + 450), (tx + 16, ty + 450 - 430 * lvl), (tx - 16, ty + 450 - 430 * lvl)],
          fill=RUST, a=1, w=0)
    tag(ctx, "TEMPERATURE: SAME", tx, ty + 600, 30, INK, appear(u, line, "temperatures", 0.85))


@scene
def mo_night_lions(ctx, u, t, line):
    """Dark savanna: a village hut with a lantern; a lion's gold eyes creep closer in the dark after a full Moon."""
    night(ctx, t, 0.6, n=80)
    ground(ctx, 840, fill=(0.03, 0.09, 0.18))
    for x in (300, 1650):
        ink(ctx, 6, INK, 0.9)
        ctx.move_to(x, 840)
        ctx.line_to(x, 620)
        ctx.stroke()
        ctx.new_path()
        ctx.save()
        ctx.translate(x, 600)
        ctx.scale(1, 0.25)
        ctx.arc(0, 0, 150, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgba(*MIDB, 1)
        ctx.fill_preserve()
        ink(ctx, 3, INK, 1)
        ctx.stroke()
    shape(ctx, [(560, 840), (760, 840), (760, 720), (560, 720)], fill=PRUSS_D, a=1, w=4)
    shape(ctx, [(530, 720), (660, 600), (790, 720)], fill=(0.6, 0.48, 0.3), a=1, w=4)
    circle(ctx, 820, 760, 14, fill=GOLD, a=0.9, w=2)
    kt = appear(u, line, "tanzania", 0.35)
    lx = lerp(1550, 1100, seg(u, 0.2, 0.9))
    ctx.save()
    ctx.translate(lx, 960)
    ctx.scale(-1, 1)
    lion(ctx, 0, 0, 120, a=0.35 + 0.5 * seg(u, 0.1, 0.5), t=t, crouch=0.6, eyes=1)
    ctx.restore()
    tag(ctx, "TANZANIA", 660, 520, 32, INK, kt)
    headline(ctx, "2-4x MORE ATTACKS", 1200, 300, 78, GOLD, appear(u, line, "four", 0.6))
    tag(ctx, "DARK EVENINGS AFTER A FULL MOON", 1200, 390, 28, INK, appear(u, line, "evenings", 0.85))


@scene
def mo_night_predators(ctx, u, t, line):
    """Total darkness: pairs of hunters' eyes blink open one by one across the night, every night."""
    paper(ctx, t, top=(0.03, 0.08, 0.17), seed=13)
    stars(ctx, t, 60, seed=14, alpha=0.6, y1=400)
    ground(ctx, 760, fill=(0.02, 0.05, 0.12))
    rnd = random.Random(15)
    n = int(3 + 15 * seg(u, 0.05, 0.85))
    for i in range(n):
        x, y = rnd.uniform(120, 1800), rnd.uniform(540, 1000)
        blink = 1 if math.sin(t * 2 + i * 1.7) > -0.9 else 0.1
        s = rnd.uniform(6, 13)
        for dx in (-s * 1.6, s * 1.6):
            ctx.new_path()
            ctx.save()
            ctx.translate(x + dx, y)
            ctx.scale(1, 0.6 * blink)
            ctx.arc(0, 0, s, 0, 2 * math.pi)
            ctx.restore()
            ctx.set_source_rgba(*GOLD, 0.95)
            ctx.fill()
    headline(ctx, "THE HUNTERS' ADVANTAGE", 960, 260, 76, INK, appear(u, line, "advantage", 0.6))
    tag(ctx, "EVERY SINGLE NIGHT", 960, 360, 34, GOLD, appear(u, line, "every", 0.85))


# ====================================================================== THE TIDES
@scene
def mo_tide_bulge(ctx, u, t, line):
    """Top view: Earth with a water envelope stretched into two bulges, one toward the Moon and one on the far side."""
    night(ctx, t, 0.1, n=60)
    k = appear(u, line, "bulges", 0.6, 0.15)
    ex, ey = 760, 560
    ctx.save()
    ctx.translate(ex, ey)
    ctx.scale(1 + 0.45 * k, 1 - 0.05 * k)
    circle(ctx, 0, 0, 260, fill=(0.2, 0.45, 0.72), a=0.85, w=4)
    ctx.restore()
    globe_ink(ctx, ex, ey, 230, lon0=0, lat0=89, grid=False)
    moon(ctx, 1620, 560, 80, t=t)
    for i in range(4):
        q = (t * 0.7 + i / 4) % 1
        arrow(ctx, lerp(1520, 1160, q), 560 + (i - 1.5) * 40, lerp(1480, 1120, q), 560 + (i - 1.5) * 40, GOLD, 0.6 * (1 - q), 3, 12)
    tag(ctx, "FACING THE MOON", 1160, 380, 30, GOLD, k)
    tag(ctx, "FAR SIDE", 360, 380, 30, INK, appear(u, line, "far", 0.9))
    headline(ctx, "TWO BULGES", 760, 960, 80, INK, k)


@scene
def mo_tide_spin(ctx, u, t, line):
    """Earth spins under the two bulges; a beach marker rides through HIGH and LOW tide while a clock runs."""
    night(ctx, t, 0.1, n=50)
    ex, ey = 700, 560
    ctx.save()
    ctx.translate(ex, ey)
    ctx.scale(1.4, 0.96)
    circle(ctx, 0, 0, 260, fill=(0.2, 0.45, 0.72), a=0.85, w=4)
    ctx.restore()
    spin = t * 1.2
    globe_ink(ctx, ex, ey, 230, lon0=-math.degrees(spin), lat0=89, grid=False)
    bx, by = ex + 245 * math.cos(spin), ey + 245 * math.sin(spin)
    circle(ctx, bx, by, 18, fill=GOLD, a=1, w=4)
    high = abs(math.cos(spin)) > 0.7
    tag(ctx, "HIGH TIDE" if high else "LOW TIDE", 1450, 350, 46, GOLD if high else INK, appear(u, line, "high", 0.6))
    moon(ctx, 1700, 560, 60, t=t)
    clock(ctx, 1450, 700, 110, t * 0.2)
    tag(ctx, "ABOUT TWICE A DAY", 1450, 880, 32, INK, appear(u, line, "twice", 0.85))


@scene
def mo_tide_sun(ctx, u, t, line):
    """Two tug arrows on the ocean: the Moon's long arrow, and the Sun's arrow at about half the length."""
    night(ctx, t, 0.05, n=40)
    globe_ink(ctx, 960, 560, 200, lon0=t * 20)
    moon(ctx, 1650, 560, 70, t=t)
    sun_ink(ctx, 220, 560, 110, t=t)
    km = seg(u, 0.0, 0.2)
    arrow(ctx, 1180, 560, 1180 + 340 * km, 560, GOLD, 1, 10, 30)
    tag(ctx, "MOON", 1350, 490, 32, GOLD, km)
    ks = appear(u, line, "sun", 0.1)
    kh = appear(u, line, "half", 0.7)
    arrow(ctx, 740, 560, 740 - 340 * ks * (1 - 0.5 * kh), 560, INK, ks, 10, 30)
    tag(ctx, "SUN", 600, 490, 32, INK, ks)
    headline(ctx, "SUN = ABOUT HALF", 960, 900, 80, GOLD, kh)


@scene
def mo_tide_shrink(ctx, u, t, line):
    """Beach cross-section: the tide line rises and falls high; on 'shrink' the swing drops to about a third."""
    paper(ctx, t, top=PRUSS, seed=21)
    ks = cue(line, "shrink", 0.4)
    amp = lerp(180, 60, seg(u, ks - 0.03, ks + 0.12))
    lvl = 640 + amp * math.sin(t * 2.2)
    ctx.save()
    ctx.rectangle(0, lvl, W, H)
    ctx.clip()
    ctx.set_source_rgba(*SEAB, 0.95)
    ctx.paint()
    ctx.restore()
    ink(ctx, 4, INK, 1)
    ctx.move_to(0, lvl)
    for x in range(0, W + 20, 20):
        ctx.line_to(x, lvl + 8 * math.sin(x / 40 + t * 4))
    ctx.stroke()
    shape(ctx, [(900, H + 20), (1100, 900), (1450, 640), (W + 30, 380), (W + 30, H + 20)], fill=(0.62, 0.55, 0.42), a=1, w=4)
    hatch(ctx, lambda c: (c.move_to(900, H + 20), c.line_to(1100, 900), c.line_to(1450, 640), c.line_to(W + 30, 380),
                          c.line_to(W + 30, H + 20), c.close_path()), 900, 380, W, H, gap=16, angle=0.5, col=PRUSS_D, a=0.3)
    person(ctx, 1560, 575, 70, t)
    ctx.set_dash([12, 10])
    for y, lab in ((460, "OLD HIGH"), (820, "OLD LOW")):
        ink(ctx, 2, INK, 0.7)
        ctx.move_to(100, y)
        ctx.line_to(1500, y)
        ctx.stroke()
        tag(ctx, lab, 260, y - 30, 24, INK, 0.8)
    ctx.set_dash([])
    tag(ctx, "TIDES DON'T STOP", 500, 300, 36, INK, appear(u, line, "stop", 0.2))
    headline(ctx, "LESS THAN HALF... MAYBE 1/3", 900, 190, 66, GOLD, appear(u, line, "third", 0.85))


@scene
def mo_tide_pools(ctx, u, t, line):
    """Rocky tide pools, a mud flat and a salt marsh; the water that used to flood them in and out barely moves."""
    paper(ctx, t, top=PRUSS, seed=22)
    lvl = 700 + 25 * math.sin(t * 2)
    sea(ctx, lvl, t, 1, amp=10)
    rnd = random.Random(23)
    for i in range(7):
        x = 150 + i * 250
        r = rnd.uniform(70, 120)
        shape(ctx, [(x - r, 820), (x - r * 0.6, 820 - r * 0.8), (x + r * 0.5, 820 - r), (x + r, 820)], fill=(0.45, 0.42, 0.40),
              a=1, w=4)
    shape(ctx, [(-20, H + 20), (-20, 860), (W + 20, 840), (W + 20, H + 20)], fill=(0.5, 0.42, 0.32), a=1, w=4)
    for i in range(3):
        cx = 320 + i * 620
        ctx.new_path()
        ctx.save()
        ctx.translate(cx, 950)
        ctx.scale(1, 0.3)
        ctx.arc(0, 0, 160, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgba(*SEAB, 0.9)
        ctx.fill_preserve()
        ink(ctx, 3, INK, 1)
        ctx.stroke()
    for i in range(30):
        x = 1300 + i * 20
        ink(ctx, 3, (0.6, 0.8, 0.5), 1)
        ctx.move_to(x, 860)
        ctx.line_to(x + 10 * math.sin(t * 2 + i), 780 - (i % 4) * 15)
        ctx.stroke()
    for w, d, x, y in (("pools", 0.4, 320, 1040), ("mud", 0.5, 940, 1040), ("marshes", 0.6, 1560, 1040)):
        tag(ctx, {"pools": "TIDE POOLS", "mud": "MUD FLATS", "marshes": "SALT MARSHES"}[w], x, y, 30, INK, appear(u, line, w, d))
    headline(ctx, "THE COAST NEEDS TIDES", 960, 240, 74, GOLD, appear(u, line, "huge", 0.2))


@scene
def mo_tide_animals(ctx, u, t, line):
    """A tide pool family (crab, mussels, starfish, snail) on wet rock; the water drains and their home dries out."""
    paper(ctx, t, top=PRUSS, seed=24)
    kd = appear(u, line, "lose", 0.8, 0.2)
    shape(ctx, [(-20, H + 20), (-20, 760), (W + 20, 740), (W + 20, H + 20)], fill=(0.45, 0.42, 0.40), a=1, w=4)
    lvl = lerp(560, 900, kd)
    ctx.save()
    ctx.rectangle(0, lvl, W, H)
    ctx.clip()
    ctx.set_source_rgba(*SEAB, 0.75)
    ctx.paint()
    ctx.restore()
    crab(ctx, 380, 900, 110, t, 1)
    for i in range(4):
        x = 720 + i * 60
        shape(ctx, [(x, 940), (x + 22, 860), (x + 44, 940)], fill=(0.18, 0.22, 0.4), a=1, w=3)
    starfish(ctx, 1150, 900, 60, rot=t * 0.2)
    circle(ctx, 1500, 900, 40, fill=(0.85, 0.7, 0.5), a=1, w=4)
    ink(ctx, 3, INK, 1)
    for k in range(3):
        ctx.arc(1500, 900, 32 - k * 10, 0, 4)
        ctx.stroke()
    for w, d, x in (("crabs", 0.05, 380), ("mussels", 0.15, 800), ("starfish", 0.25, 1150), ("snails", 0.35, 1500)):
        tag(ctx, w.upper(), x, 1020, 28, INK, appear(u, line, w, d))
    headline(ctx, "THEY LIVE BY THE TIDE", 960, 220, 74, INK, 1 - 0.7 * kd)
    headline(ctx, "HOMES DRY OUT", 960, 360, 80, GOLD, kd)


@scene
def mo_tide_birds(ctx, u, t, line):
    """Shorebirds peck at an empty beach and fly off hungry; a chain of links snaps one by one."""
    paper(ctx, t, top=PRUSS, seed=25)
    shape(ctx, [(-20, H + 20), (-20, 820), (W + 20, 800), (W + 20, H + 20)], fill=(0.6, 0.53, 0.4), a=1, w=4)
    kf = appear(u, line, "hungry", 0.35, 0.2)
    for i in range(5):
        x = 300 + i * 220 + kf * 300
        y = 800 - kf * (200 + i * 60) + 10 * math.sin(t * 8 + i)
        bird(ctx, x, y, 40, t + i, 1)
    kc_ = cue(line, "chain", 0.85)
    for i in range(6):
        x = 1250 + (i % 3) * 170
        y = 350 + (i // 3) * 0
        if i >= 3:
            continue
        broke = seg(u, kc_ - 0.15 + i * 0.05, kc_ - 0.1 + i * 0.05)
        ctx.new_path()
        ctx.save()
        ctx.translate(x + broke * (i - 1) * 40, y + broke * 30)
        ctx.rotate(broke * (i - 1) * 0.6)
        ctx.scale(1, 0.55)
        ctx.arc(0, 0, 80, 0, 2 * math.pi)
        ctx.restore()
        ink(ctx, 12, GOLD, 1)
        ctx.stroke()
    tag(ctx, "THE FOOD CHAIN", 1420, 500, 32, INK, appear(u, line, "food", 0.8))
    headline(ctx, "HUNGRY BIRDS", 520, 300, 80, INK, kf)


@scene
def mo_tide_mix(ctx, u, t, line):
    """Coastal water stirred by tides: warm and cold swirls, food and oxygen dots; then the stirring slows down."""
    paper(ctx, t, top=SEAB, seed=26)
    ks = cue(line, "weaker", 0.7)
    sp = 1 - 0.8 * seg(u, ks - 0.05, ks + 0.15)
    rnd = random.Random(27)
    for i in range(70):
        cx, cy = rnd.uniform(200, 1700), rnd.uniform(250, 900)
        ang = t * sp * rnd.uniform(0.6, 1.4) + i
        rr = rnd.uniform(30, 90)
        col = RUST if i % 2 else PALE
        circle(ctx, cx + rr * math.cos(ang), cy + rr * math.sin(ang), 8, fill=col, a=0.85, w=0)
    for j in range(4):
        cx, cy = 400 + j * 380, 560
        ink(ctx, 3, INK, 0.5)
        for k in range(40):
            a = k * 0.3 + t * sp * 2
            rr = k * 4
            (ctx.move_to if k == 0 else ctx.line_to)(cx + rr * math.cos(a), cy + rr * math.sin(a))
        ctx.stroke()
    for w, d, lab, x, c in (("warm", 0.2, "WARM", 500, RUST), ("cold", 0.25, "COLD", 800, PALE), ("food", 0.32, "FOOD", 1100, INK),
                            ("oxygen", 0.38, "OXYGEN", 1400, INK)):
        tag(ctx, lab, x, 980, 30, c, appear(u, line, w, d))
    headline(ctx, "A LAZIER OCEAN", 960, 180, 80, GOLD, appear(u, line, "lazier", 0.85))


@scene
def mo_tide_spring(ctx, u, t, line):
    """Sun, Moon and Earth line up for a giant spring-tide wave with a surfer; without the Moon the wave sags small."""
    night(ctx, t, 0.0, n=30)
    kn = appear(u, line, "more", 0.4)
    sun_ink(ctx, 160, 200, 70, t=t)
    globe_ink(ctx, 560, 200, 60, lon0=t * 30, grid=False)
    moon(ctx, 800, 200, 30, a=1 - kn, glow=0.3, t=t)
    for x0, x1 in ((240, 490), (630, 760)):
        ctx.set_dash([8, 8])
        ink(ctx, 2, INK, 0.6)
        ctx.move_to(x0, 200)
        ctx.line_to(x1, 200)
        ctx.stroke()
        ctx.set_dash([])
    tag(ctx, "LINED UP", 480, 300, 28, GOLD, appear(u, line, "line", 0.85) * (1 - kn) + 0.001)
    hw = lerp(380, 120, kn)
    base = 940
    pts = [(x, base - hw * math.exp(-((x - 1200 - 60 * math.sin(t)) / 260) ** 2) + 10 * math.sin(x / 50 + t * 3))
           for x in range(-20, W + 40, 20)]
    shape(ctx, [(-20, H + 20)] + pts + [(W + 40, H + 20)], fill=SEAB, a=1, w=5)
    sx, sy = 1080, base - hw * 0.8
    shape(ctx, [(sx - 80, sy + 10), (sx + 80, sy), (sx + 70, sy + 18), (sx - 70, sy + 26)], fill=GOLD, a=1, w=3)
    person(ctx, sx, sy + 5, 70, t, arms=0.3)
    tag(ctx, "SPRING TIDE", 1500, 360, 36, INK, 1 - kn)
    headline(ctx, "NO MORE EXTRA HIGH TIDES", 1250, 420, 64, GOLD, kn)


# ====================================================================== LOST SIGNALS
@scene
def mo_ani_coral(ctx, u, t, line):
    """A wide coral reef drawn in ink; a counter climbs to 130+ kinds that spawn on the very same night."""
    paper(ctx, t, top=SEAB, seed=31)
    for i in range(12):
        x = 80 + i * 160
        ink(ctx, 2, INK, 0.25)
        ctx.move_to(x + 60 * math.sin(t + i), 0)
        ctx.line_to(x + 120, H)
        ctx.stroke()
    cols = [(0.98, 0.62, 0.55), (1, 0.82, 0.5), (0.7, 0.85, 0.95), (0.9, 0.6, 0.85)]
    for i in range(10):
        coral(ctx, 120 + i * 190, 1000, 260 + (i % 3) * 60, seed=i, col=cols[i % 4])
    shape(ctx, [(-20, H + 20), (-20, 1000), (W + 20, 990), (W + 20, H + 20)], fill=(0.55, 0.5, 0.42), a=1, w=4)
    k = seg(u, cue(line, "hundred", 0.6) - 0.1, cue(line, "kinds", 0.75))
    headline(ctx, f"{int(130 * k)}+ KINDS", 960, 230, 100, GOLD, 0.3 + 0.7 * k)
    tag(ctx, "GREAT BARRIER REEF", 960, 330, 32, INK, appear(u, line, "barrier", 0.4))
    tag(ctx, "SAME NIGHT", 960, 420, 40, GOLD, appear(u, line, "night", 0.95))


@scene
def mo_ani_trigger(ctx, u, t, line):
    """A row of moon phases; a few nights after the full Moon the corals release clouds of pink eggs upward."""
    paper(ctx, t, top=SEAB, seed=32)
    for i in range(7):
        x = 330 + i * 210
        lit = [0.3, 0.6, 0.85, 1.0, 0.85, 0.7, 0.55][i]
        moon(ctx, x, 200, 50, glow=0.2, lit=lit, t=t, a=1 if i != 3 else 1)
    tag(ctx, "FULL MOON", 960, 300, 28, GOLD, appear(u, line, "full", 0.4))
    tag(ctx, "A FEW NIGHTS LATER", 1500, 300, 28, INK, appear(u, line, "nights", 0.3))
    kr = appear(u, line, "full", 0.4, 0.3)
    for i in range(7):
        coral(ctx, 200 + i * 260, 1020, 300, seed=i + 20)
    rnd = random.Random(33)
    for i in range(int(220 * kr)):
        x = rnd.uniform(150, 1800)
        q = (t * 0.15 + rnd.random()) % 1
        y = 950 - q * 600
        circle(ctx, x + 10 * math.sin(t * 2 + i), y, rnd.uniform(4, 8), fill=(1, 0.7, 0.75), a=0.9 * (1 - q) * kr, w=0)
    headline(ctx, "MOONLIGHT SAYS: NOW!", 960, 470, 70, GOLD, appear(u, line, "moonlight", 0.75))


@scene
def mo_ani_confused(ctx, u, t, line):
    """No Moon: corals spawn on different nights; eggs drift past each other and a 'new corals' counter drops."""
    paper(ctx, t, top=(0.07, 0.2, 0.35), seed=34)
    ctx.set_dash([8, 10])
    circle(ctx, 960, 180, 60, a=0.6, w=3)
    ctx.set_dash([])
    tag(ctx, "NO SIGNAL", 960, 280, 30, RUST, appear(u, line, "signal", 0.2))
    for i, x in enumerate((420, 1500)):
        coral(ctx, x, 1020, 340, seed=40 + i)
        off = 0.0 if i == 0 else 0.5
        q = (t * 0.2 + off) % 1
        for k in range(40):
            rnd = random.Random(k + i * 100)
            y = 950 - ((q + rnd.random() * 0.3) % 1) * 600
            circle(ctx, x + rnd.gauss(0, 90), y, 6, fill=(1, 0.7, 0.75) if i == 0 else (0.75, 0.85, 1), a=0.8, w=0)
    tag(ctx, "NIGHT 1", 420, 1050, 28, INK, appear(u, line, "sync", 0.4))
    tag(ctx, "NIGHT 9", 1500, 1050, 28, INK, appear(u, line, "sync", 0.4))
    kf = seg(u, cue(line, "fewer", 0.8) - 0.05, 1)
    headline(ctx, f"NEW CORALS: {int(100 - 70 * kf)}%", 960, 520, 70, GOLD, appear(u, line, "fewer", 0.8))


@scene
def mo_ani_beetle(ctx, u, t, line):
    """African night: a dung beetle rolls its ball in a dead-straight line under a glowing moon; the path is ruled."""
    night(ctx, t, 0.35, n=80)
    moon(ctx, 1600, 200, 80, t=t)
    ground(ctx, 640, fill=(0.05, 0.14, 0.27), wavy=4)
    q = seg(u, 0.05, 0.98)
    bx = lerp(220, 1500, q)
    ctx.set_dash([16, 10])
    ink(ctx, 3, GOLD, 0.8)
    ctx.move_to(220, 840)
    ctx.line_to(bx - 80, 840)
    ctx.stroke()
    ctx.set_dash([])
    circle(ctx, bx, 800, 50, fill=(0.45, 0.33, 0.2), a=1, w=4)
    ink(ctx, 2, INK, 0.6)
    ctx.arc(bx, 800, 30, t * 6, t * 6 + 2)
    ctx.stroke()
    beetle(ctx, bx - 90, 820, 60, t=t, rot=1.3)
    ink(ctx, 2, GOLD, 0.4)
    ctx.move_to(1560, 260)
    ctx.line_to(bx - 90, 790)
    ctx.stroke()
    tag(ctx, "AFRICA", 300, 560, 30, INK, appear(u, line, "africa", 0.25))
    headline(ctx, "PERFECTLY STRAIGHT", 760, 330, 76, GOLD, appear(u, line, "straight", 0.6))


@scene
def mo_ani_beetle2(ctx, u, t, line):
    """A filter disc slides over the beetle and its path turns 90 degrees; then the Moon fades and the path wanders."""
    night(ctx, t, 0.4, n=60)
    kf = cue(line, "filter", 0.25)
    kw = cue(line, "without", 0.7)
    moon(ctx, 1650, 180, 70, a=1 - seg(u, kw - 0.02, kw + 0.06), t=t)
    pts = []
    for i in range(200):
        s = i / 199
        if s < 0.35:
            pts.append((200 + s / 0.35 * 600, 760))
        elif s < 0.65:
            pts.append((800, 760 - (s - 0.35) / 0.3 * 400))
        else:
            r = (s - 0.65) / 0.35
            pts.append((800 + r * 500 + 60 * math.sin(r * 18), 360 + 120 * math.sin(r * 9)))
    n = int(200 * seg(u, 0.02, 0.98))
    if n > 1:
        ctx.set_dash([14, 9])
        path(ctx, pts[:n])
        ink(ctx, 4, GOLD, 0.9)
        ctx.stroke()
        ctx.set_dash([])
        bx, by = pts[n - 1]
        beetle(ctx, bx, by, 50, t=t)
    fk = seg(u, kf - 0.05, kf + 0.05) * (1 - seg(u, 0.62, 0.68))
    circle(ctx, 800, 740, 130, fill=PALE, a=0.5 * fk, w=4)
    tag(ctx, "FILTER: LIGHT TWISTED 90°", 800, 560 + 380, 28, INK, fk)
    tag(ctx, "BEETLE TURNS TOO", 1250, 760, 30, GOLD, appear(u, line, "turned", 0.5))
    headline(ctx, "LOST ITS COMPASS", 1200, 230, 70, GOLD, appear(u, line, "compasses", 0.95))


@scene
def mo_mid_sub(ctx, u, t, line):
    """Mid-video break on the roof: you sit up under the stars and give a thumbs up; an engraved bell rings."""
    night(ctx, t, 0.3)
    roof(ctx, 840)
    person(ctx, 700, 840, 120, t, arms=0.8 + 0.2 * math.sin(t * 6))
    bx, by = 1350, 420
    ctx.save()
    ctx.translate(bx, by)
    ctx.rotate(math.sin(t * 12) * 0.25 * seg(u, 0.4, 0.5))
    shape(ctx, [(-90, 80), (-70, -30), (-30, -80), (30, -80), (70, -30), (90, 80)], fill=GOLD, a=1, w=5)
    circle(ctx, 0, 100, 20, fill=GOLD, a=1, w=4)
    ctx.restore()
    tag(ctx, "WHAT IF ADVENTURES", 1350, 620, 34, INK, appear(u, line, "adventure", 0.9))
    headline(ctx, "ENJOYING THE TRIP?", 760, 300, 70, INK, appear(u, line, "enjoying", 0.3))


# ====================================================================== THE SLOW WOBBLE
@scene
def mo_tilt_now(ctx, u, t, line):
    """Earth tilted 23.5 degrees beside the Sun; the hemisphere leaning in says SUMMER, the other WINTER."""
    night(ctx, t, 0.05, n=50)
    sun_ink(ctx, 230, 560, 130, t=t)
    gx, gy = 1150, 560
    globe_ink(ctx, gx, gy, 260, lon0=t * 20, lat0=10)
    ang = math.radians(23.5) * seg(u, 0.1, cue(line, "degrees", 0.45))
    ctx.save()
    ctx.translate(gx, gy)
    ctx.rotate(-ang)
    ctx.set_dash([12, 10])
    ink(ctx, 4, GOLD, 1)
    ctx.move_to(0, -360)
    ctx.line_to(0, 360)
    ctx.stroke()
    ctx.set_dash([])
    ctx.restore()
    ink(ctx, 2, INK, 0.6)
    ctx.move_to(gx, gy - 360)
    ctx.line_to(gx, gy + 360)
    ctx.stroke()
    headline(ctx, "23.5°", gx + 160, 180, 80, GOLD, appear(u, line, "degrees", 0.45))
    tag(ctx, "SUMMER", gx - 330, 380, 34, GOLD, appear(u, line, "summer", 0.85))
    tag(ctx, "WINTER", gx - 330, 760, 34, PALE, appear(u, line, "winter", 0.95))


@scene
def mo_tilt_steady(ctx, u, t, line):
    """A spinning top (Earth) held steady by a gentle hand (the Moon); a gauge swings only between 22 and 24.5."""
    night(ctx, t, 0.1, n=40)
    lean = math.radians(23.25 + 1.2 * math.sin(t * 1.5))
    spin_top(ctx, 700, 900, 260, tilt=lean - 0.35, t=t)
    hx, hy = 700 + 520 * math.sin(lean - 0.35) * 0.85, 900 - 480
    moon(ctx, hx + 90, hy - 140, 60, glow=0.5, t=t)
    ink(ctx, 3, GOLD, 0.7)
    ctx.set_dash([8, 8])
    ctx.move_to(hx + 70, hy - 90)
    ctx.line_to(hx, hy)
    ctx.stroke()
    ctx.set_dash([])
    gx, gy, r = 1420, 680, 260
    ink(ctx, 4, INK, 1)
    ctx.arc(gx, gy, r, math.pi, 2 * math.pi)
    ctx.stroke()
    for deg in range(0, 91, 10):
        a = math.pi + math.radians(deg) * 2
        ctx.move_to(gx + r * math.cos(a), gy + r * math.sin(a))
        ctx.line_to(gx + (r - 20) * math.cos(a), gy + (r - 20) * math.sin(a))
    ctx.stroke()
    a0, a1 = math.pi + math.radians(22) * 2, math.pi + math.radians(24.5) * 2
    ink(ctx, 14, GOLD, appear(u, line, "rocks", 0.6) * 0.9 + 0.1)
    ctx.arc(gx, gy, r - 40, a0, a1)
    ctx.stroke()
    a = math.pi + lean * 2
    arrow(ctx, gx, gy, gx + (r - 60) * math.cos(a), gy + (r - 60) * math.sin(a), INK, 1, 6)
    tag(ctx, "22° – 24.5°", gx, gy + 70, 40, GOLD, appear(u, line, "twenty", 0.75))
    tag(ctx, "THE MOON'S STEADY HAND", 700, 220, 34, INK, appear(u, line, "hand", 0.2))


@scene
def mo_tilt_wobble(ctx, u, t, line):
    """The hand lets go: the top begins to wobble wider; an hourglass shows it takes a very, very long time."""
    night(ctx, t, 0.15, n=40)
    kw = seg(u, cue(line, "wobble", 0.35) - 0.05, 1)
    lean = 0.35 + (0.08 + 0.4 * kw) * math.sin(t * 1.3)
    spin_top(ctx, 760, 900, 260, tilt=lean - 0.35, t=t)
    moon(ctx, 1000, 260, 60, a=1 - seg(u, 0.0, cue(line, "away", 0.15) + 0.05), t=t)
    hx, hy = 1450, 560
    shape(ctx, [(hx - 120, hy - 220), (hx + 120, hy - 220), (hx + 10, hy), (hx + 120, hy + 220), (hx - 120, hy + 220), (hx - 10, hy)],
          fill=PRUSS_D, a=1, w=5)
    q = (t * 0.05) % 1
    shape(ctx, [(hx - 120 * (1 - q), hy - 220 * (1 - q)), (hx + 120 * (1 - q), hy - 220 * (1 - q)), (hx, hy)], fill=GOLD, a=1, w=0)
    shape(ctx, [(hx - 120 * q, hy + 220), (hx + 120 * q, hy + 220), (hx, hy + 220 - 200 * q)], fill=GOLD, a=1, w=0)
    tag(ctx, "NOT TOMORROW", 1450, 860, 34, INK, appear(u, line, "tomorrow", 0.55))
    headline(ctx, "VERY, VERY LONG TIME", 1200, 200, 66, GOLD, appear(u, line, "long", 0.9))


@scene
def mo_tilt_extreme(ctx, u, t, line):
    """A 1993 study page; a big gauge needle swings wildly from almost 0 to about 85 degrees."""
    night(ctx, t, 0.1, n=30)
    frame(ctx, 160, 260, 460, 560)
    headline(ctx, "1993", 390, 380, 80, GOLD, appear(u, line, "nineteen", 0.2) * 0.8 + 0.2)
    for i in range(8):
        ink(ctx, 3, INK, 0.5)
        ctx.move_to(220, 450 + i * 40)
        ctx.line_to(560 - (i % 3) * 50, 450 + i * 40)
        ctx.stroke()
    gx, gy, r = 1250, 800, 480
    ink(ctx, 5, INK, 1)
    ctx.arc(gx, gy, r, math.pi, 2 * math.pi)
    ctx.stroke()
    for deg in range(0, 91, 15):
        a = math.pi + deg / 90 * math.pi
        ctx.move_to(gx + r * math.cos(a), gy + r * math.sin(a))
        ctx.line_to(gx + (r - 30) * math.cos(a), gy + (r - 30) * math.sin(a))
        ctx.stroke()
        font(ctx, 30, serif=False)
        ctx.move_to(gx + (r + 30) * math.cos(a) - 20, gy + (r + 30) * math.sin(a) + 10)
        ctx.set_source_rgba(*INK, 0.8)
        ctx.show_text(f"{deg}°")
        ctx.new_path()
    ks = seg(u, cue(line, "swing", 0.6) - 0.05, 1)
    deg = 23.5 + ks * (40 * math.sin(t * 2.3) + 21 * math.sin(t * 0.9 + 1))
    deg = max(1, min(85, deg))
    a = math.pi + deg / 90 * math.pi
    arrow(ctx, gx, gy, gx + (r - 70) * math.cos(a), gy + (r - 70) * math.sin(a), GOLD, 1, 8, 30)
    tag(ctx, "ALMOST 0°  TO  ~85°", gx, 900, 40, GOLD, appear(u, line, "eighty", 0.85))


@scene
def mo_tilt_zero(ctx, u, t, line):
    """Earth stands perfectly upright; a strip of 12 months shows the exact same weather icon every month."""
    night(ctx, t, 0.05, n=40)
    sun_ink(ctx, 200, 380, 100, t=t)
    globe_ink(ctx, 900, 380, 220, lon0=t * 25, lat0=0)
    ink(ctx, 4, GOLD, 1)
    ctx.move_to(900, 100)
    ctx.line_to(900, 660)
    ctx.stroke()
    tag(ctx, "0° TILT", 1250, 200, 40, GOLD, appear(u, line, "zero", 0.1))
    k = appear(u, line, "same", 0.7, 0.25)
    for i in range(12):
        x = 230 + i * 132
        frame(ctx, x - 55, 780, 110, 160, 0.5 + 0.5 * seg(k, i / 14, i / 14 + 0.1))
        circle(ctx, x, 850, 26, fill=PALE, a=seg(k, i / 14, i / 14 + 0.1), w=3)
        font(ctx, 22, serif=False)
        ctx.move_to(x - 22, 920)
        ctx.set_source_rgba(*INK, 0.8)
        ctx.show_text("JFMAMJJASOND"[i])
        ctx.new_path()
    headline(ctx, "NO SEASONS AT ALL", 1520, 470, 70, GOLD, appear(u, line, "seasons", 0.35))


@scene
def mo_tilt_side(ctx, u, t, line):
    """Earth tipped far over: one half bathed in months of sunlight, the other half frozen in darkness with frost."""
    night(ctx, t, 0.1, n=50)
    sun_ink(ctx, 200, 560, 140, t=t)
    k = seg(u, 0.0, cue(line, "tipped", 0.1) + 0.1)
    gx, gy = 1100, 560
    ctx.save()
    ctx.translate(gx, gy)
    ctx.rotate(-1.25 * k)
    ctx.translate(-gx, -gy)
    globe_ink(ctx, gx, gy, 300, lon0=t * 15, lat0=10)
    ctx.restore()
    ctx.save()
    ctx.arc(gx, gy, 300, 0, 2 * math.pi)
    ctx.clip()
    g = cairo.LinearGradient(gx - 300, gy, gx + 300, gy)
    g.add_color_stop_rgba(0, *GOLD, 0.35)
    g.add_color_stop_rgba(0.5, *GOLD, 0.0)
    g.add_color_stop_rgba(0.55, 0, 0.03, 0.1, 0.0)
    g.add_color_stop_rgba(1, 0, 0.03, 0.1, 0.75)
    ctx.set_source(g)
    ctx.paint()
    rnd = random.Random(41)
    kf = appear(u, line, "freezes", 0.8, 0.2)
    for i in range(int(40 * kf)):
        x, y = gx + rnd.uniform(60, 290), gy + rnd.uniform(-260, 260)
        ink(ctx, 2, INK, 0.9)
        for a in range(3):
            ang = a * math.pi / 3
            ctx.move_to(x - 10 * math.cos(ang), y - 10 * math.sin(ang))
            ctx.line_to(x + 10 * math.cos(ang), y + 10 * math.sin(ang))
        ctx.stroke()
    ctx.restore()
    tag(ctx, "SUN FOR MONTHS", 820, 200, 34, GOLD, appear(u, line, "months", 0.5))
    tag(ctx, "FROZEN DARK", 1550, 920, 34, PALE, kf)


@scene
def mo_tilt_debate(ctx, u, t, line):
    """Two studies side by side: 1993's huge range bar vs the 2012 NASA-led study's much smaller range bar."""
    night(ctx, t, 0.1, n=30)
    headline(ctx, "SCIENTISTS DON'T ALL AGREE", 960, 200, 70, INK, appear(u, line, "agree", 0.15))
    for i, (yr, rng_, col, w, d) in enumerate((("1993", (0, 85), RUST, "first", 0.85), ("2012", (0, 45), GOLD, "twelve", 0.4))):
        y = 430 + i * 260
        frame(ctx, 160, y - 70, 1600, 160, 1)
        headline(ctx, yr, 300, y + 25, 64, col, 1)
        ink(ctx, 3, INK, 0.7)
        ctx.move_to(460, y + 40)
        ctx.line_to(1700, y + 40)
        ctx.stroke()
        k = appear(u, line, w, d, 0.15) if i == 1 else 1
        x0 = 460 + rng_[0] / 90 * 1240
        x1 = 460 + rng_[1] / 90 * 1240 * k + (x0 - 460) * (1 - k)
        if i == 1:
            x1 = x0 + (460 + rng_[1] / 90 * 1240 - x0) * k
        shape(ctx, [(x0, y - 10), (x1, y - 10), (x1, y + 30), (x0, y + 30)], fill=col, a=1, w=3)
    tag(ctx, "NASA-LED STUDY", 1400, 860, 30, GOLD, appear(u, line, "nasa", 0.3))
    tag(ctx, "MUCH SMALLER WOBBLE", 960, 960, 36, GOLD, appear(u, line, "smaller", 0.75))
    font(ctx, 24, serif=False)
    for deg in (0, 30, 60, 90):
        ctx.move_to(460 + deg / 90 * 1240 - 14, 790)
        ctx.set_source_rgba(*INK, 0.7)
        ctx.show_text(f"{deg}°")
    ctx.new_path()


@scene
def mo_tilt_safe(ctx, u, t, line):
    """A human lifetime is a tiny sliver on a vast timeline; a tree beside you cycles through normal seasons."""
    night(ctx, t, 0.05, n=30)
    ink(ctx, 5, INK, 1)
    ctx.move_to(160, 360)
    ctx.line_to(1760, 360)
    ctx.stroke()
    shape(ctx, [(160, 330), (172, 330), (172, 390), (160, 390)], fill=GOLD, a=1, w=2)
    tag(ctx, "A HUMAN LIFETIME", 330, 280, 30, GOLD, appear(u, line, "lifetime", 0.4))
    tag(ctx, "THE WOBBLE: FAR, FAR LONGER", 1200, 440, 30, INK, appear(u, line, "longer", 0.3))
    ground(ctx, 900)
    season = int((t * 0.5) % 4)
    cols = [(0.7, 0.9, 0.6), (0.4, 0.75, 0.4), (0.95, 0.6, 0.3), (0.92, 0.95, 1.0)]
    tx = 1100
    ink(ctx, 14, (0.6, 0.45, 0.3), 1)
    ctx.move_to(tx, 900)
    ctx.line_to(tx, 700)
    ctx.stroke()
    circle(ctx, tx, 620, 140, fill=cols[season], a=1, w=4)
    tag(ctx, ["SPRING", "SUMMER", "FALL", "WINTER"][season], tx, 450 + 380, 30, INK, 1)
    person(ctx, 800, 900, 110, t, arms=0.2)
    headline(ctx, "SEASONS FEEL NORMAL", 1580, 720, 60, GOLD, appear(u, line, "normal", 0.8))


@scene
def mo_tilt_mars(ctx, u, t, line):
    """Mars with two tiny potato moons; its spin axis swings across a range from 0 to about 60 degrees."""
    night(ctx, t, 0.1, n=70)
    mx, my = 760, 560
    circle(ctx, mx, my, 280, fill=MARS, a=1, w=5)
    hatch(ctx, lambda c: c.arc(mx + 60, my + 40, 230, 0, 2 * math.pi), mx - 300, my - 300, mx + 300, my + 300, gap=16,
          angle=0.8, col=(0.55, 0.25, 0.15), a=0.5)
    circle(ctx, mx, my - 250, 40, fill=INK, a=0.9, w=0)
    for i, (r, sp, sz) in enumerate(((380, 1.2, 18), (480, 0.7, 12))):
        a = t * sp + i
        shape(ctx, [(mx + r * math.cos(a) + dx * sz, my + r * 0.3 * math.sin(a) + dy * sz)
                    for dx, dy in ((-1.3, 0), (-0.5, -0.9), (1, -0.6), (1.3, 0.3), (0, 1))], fill=PALE, a=1, w=3)
    tag(ctx, "TINY MOONS", mx, 980, 30, INK, appear(u, line, "tiny", 0.45))
    sw = seg(u, cue(line, "swung", 0.75) - 0.05, 1)
    ang = math.radians(25 + sw * 30 * math.sin(t * 1.8))
    ctx.save()
    ctx.translate(mx, my)
    ctx.rotate(ang)
    ink(ctx, 5, GOLD, 1)
    ctx.move_to(0, -380)
    ctx.line_to(0, 380)
    ctx.stroke()
    ctx.restore()
    headline(ctx, "MARS", 1450, 300, 100, MARS, appear(u, line, "mars", 0.25))
    tag(ctx, "TILT: 0° TO ~60°", 1450, 420, 40, GOLD, appear(u, line, "sixty", 0.95))


# ====================================================================== DAYS AND CALENDARS
@scene
def mo_day_brake(ctx, u, t, line):
    """Tide bulges grip spinning Earth like brake pads; a clock ticks: +1 second every 40,000 years."""
    night(ctx, t, 0.1, n=40)
    gx, gy = 700, 560
    globe_ink(ctx, gx, gy, 260, lon0=-t * 30, lat0=89, grid=False)
    kb = appear(u, line, "brake", 0.3)
    for side in (-1, 1):
        shape(ctx, [(gx + side * 270, gy - 60), (gx + side * 330, gy - 50), (gx + side * 330, gy + 50), (gx + side * 270, gy + 60)],
              fill=RUST, a=kb, w=4)
    ink(ctx, 4, INK, 0.8)
    ctx.arc(gx, gy, 320, -2.4, -1.4)
    ctx.stroke()
    arrow(ctx, gx + 320 * math.cos(-1.5), gy + 320 * math.sin(-1.5), gx + 320 * math.cos(-1.3), gy + 320 * math.sin(-1.3), INK, 0.8, 4)
    clock(ctx, 1450, 480, 150, (t * 0.02) % 1)
    headline(ctx, "+1 SECOND", 1450, 760, 80, GOLD, appear(u, line, "second", 0.75))
    tag(ctx, "EVERY 40,000 YEARS", 1450, 840, 32, INK, appear(u, line, "forty", 0.9))


@scene
def mo_day_stop(ctx, u, t, line):
    """The brake pads fall away from spinning Earth; the day clock locks steady at about 24 hours."""
    night(ctx, t, 0.1, n=40)
    gx, gy = 700, 560
    globe_ink(ctx, gx, gy, 260, lon0=-t * 30, lat0=89, grid=False)
    kl = seg(u, cue(line, "lets", 0.45) - 0.03, cue(line, "lets", 0.45) + 0.15)
    for side in (-1, 1):
        dx, dy = side * 200 * kl, 300 * kl * kl
        shape(ctx, [(gx + side * 270 + dx, gy - 60 + dy), (gx + side * 330 + dx, gy - 50 + dy), (gx + side * 330 + dx, gy + 50 + dy),
                    (gx + side * 270 + dx, gy + 60 + dy)], fill=RUST, a=1 - kl * 0.7, w=4)
    clock(ctx, 1450, 480, 150, 0.0)
    headline(ctx, "~24 HOURS", 1450, 780, 90, GOLD, appear(u, line, "hours", 0.75))
    tag(ctx, "FAR INTO THE FUTURE", 1450, 870, 32, INK, appear(u, line, "future", 0.95))


@scene
def mo_day_past(ctx, u, t, line):
    """Rewind: a calendar of ages flips back 1.4 billion years while a day dial shrinks from 24 to just over 18 hours."""
    night(ctx, t, 0.2, n=40)
    k = seg(u, 0.2, cue(line, "eighteen", 0.85))
    hrs = 24 - 6 * k
    gx, gy = 560, 560
    globe_ink(ctx, gx, gy, 220, lon0=-t * (30 + 40 * k), lat0=89, grid=False)
    for i in range(3):
        a = -t * (2 + 3 * k) + i * 2.1
        arrow(ctx, gx + 260 * math.cos(a), gy + 260 * math.sin(a), gx + 260 * math.cos(a - 0.3), gy + 260 * math.sin(a - 0.3),
              GOLD, 0.8, 4)
    years = 1.4 * seg(u, 0.1, cue(line, "billion", 0.55))
    headline(ctx, f"{years:.1f} BILLION YEARS AGO", 1350, 300, 60, INK, 0.3 + 0.7 * seg(u, 0.1, 0.3))
    headline(ctx, f"DAY = {hrs:.0f} HOURS", 1350, 620, 90, GOLD, 1)
    tag(ctx, "THE MOON HAS BEEN BRAKING US", 1350, 760, 30, INK, appear(u, line, "braking", 0.15))


@scene
def mo_day_month(ctx, u, t, line):
    """'MOON' turns into 'MONTH' letter by letter, then a calendar fills with a full cycle of moon phases."""
    night(ctx, t, 0.1, n=40)
    k = appear(u, line, "month", 0.25, 0.12)
    word = "MOON" if k < 0.5 else "MONTH"
    headline(ctx, word, 560, 420, 160, GOLD, 1)
    arrow(ctx, 360, 500, 760, 500, INK, k, 4)
    tag(ctx, "THE WORD COMES FROM THE MOON", 560, 600, 30, INK, appear(u, line, "comes", 0.4))
    calendar(ctx, 1350, 560, 640, 520, "A MOON CYCLE", a=1, marks=seg(u, 0.4, 0.95))
    tag(ctx, "CALENDARS ALL OVER THE WORLD", 1350, 900, 30, INK, appear(u, line, "calendars", 0.7))


@scene
def mo_day_holidays(ctx, u, t, line):
    """Three holiday plates (Easter, Ramadan, Lunar New Year) each pinned to a moon phase; then question marks appear."""
    night(ctx, t, 0.15, n=60)
    kr = appear(u, line, "rules", 0.9)
    for i, (w, lab, lit, d) in enumerate((("easter", "EASTER", 1.0, 0.2), ("ramadan", "RAMADAN", 0.25, 0.3),
                                          ("lunar", "LUNAR NEW YEAR", 0.0, 0.42))):
        x = 380 + i * 580
        k = appear(u, line, w, d)
        frame(ctx, x - 240, 300, 480, 460, 0.3 + 0.7 * k)
        if kr < 0.5:
            moon(ctx, x, 480, 90, a=0.3 + 0.7 * k, glow=0.3, lit=max(0.05, lit) if lit else 0.05, t=t)
        else:
            headline(ctx, "?", x, 540, 220 + 10 * math.sin(t * 4 + i), RUST, kr)
        tag(ctx, lab, x, 680, 32, GOLD, 0.3 + 0.7 * k)
    headline(ctx, "TIMED BY THE MOON", 960, 200, 70, INK, appear(u, line, "timed", 0.6))
    tag(ctx, "BRAND NEW RULES NEEDED", 960, 900, 36, RUST, kr)


# ====================================================================== WHAT WE'D LOSE
@scene
def mo_lose_eclipse(ctx, u, t, line):
    """A total solar eclipse with a glowing corona; the Moon slides away leaving the bare Sun; a red moon is crossed out."""
    paper(ctx, t, top=PRUSS_D, seed=51)
    stars(ctx, t, 60, seed=52, alpha=0.7)
    kg = seg(u, cue(line, "means", 0.3), cue(line, "means", 0.3) + 0.15)
    sx, sy = 760, 480
    for i in range(24):
        a = i * math.pi / 12 + t * 0.1
        ink(ctx, 3, INK, 0.6 * (1 - kg))
        ctx.move_to(sx + 190 * math.cos(a), sy + 190 * math.sin(a))
        ctx.line_to(sx + (260 + 40 * (i % 3)) * math.cos(a), sy + (260 + 40 * (i % 3)) * math.sin(a))
        ctx.stroke()
    sun_ink(ctx, sx, sy, 180, a=1, t=t)
    circle(ctx, sx + kg * 900, sy, 182, fill=(0.02, 0.05, 0.12), a=1 - kg, w=3)
    tag(ctx, "TOTAL SOLAR ECLIPSE", sx, 840, 34, INK, (1 - kg) * appear(u, line, "solar", 0.6) + 0.001)
    kl = appear(u, line, "blood", 0.8)
    moon(ctx, 1550, 400, 110, a=kl, glow=0.3, t=t)
    circle(ctx, 1550, 400, 110, fill=RUST, a=kl, w=4, fa=0.6 * kl)
    if kl > 0.5:
        ink(ctx, 10, INK, kl)
        ctx.move_to(1410, 260)
        ctx.line_to(1690, 540)
        ctx.stroke()
    tag(ctx, "NO BLOOD RED LUNAR ECLIPSES", 1550, 620, 30, RUST, kl)
    headline(ctx, "NO MORE ECLIPSES", 960, 980, 76, GOLD, appear(u, line, "eclipses", 0.6))


@scene
def mo_lose_artemis(ctx, u, t, line):
    """An Orion-style capsule loops around the Moon on a dotted path far from Earth: Artemis II, April 2026."""
    night(ctx, t, 0.15, n=90)
    globe_ink(ctx, 260, 760, 140, lon0=-90 + t * 10)
    mx, my = 1500, 420
    moon(ctx, mx, my, 150, t=t)
    pts = []
    for i in range(241):
        s = i / 240
        if s < 0.45:
            q = s / 0.45
            pts.append((lerp(380, mx - 60, q), lerp(700, my + 230, q) - 120 * math.sin(q * math.pi)))
        elif s < 0.75:
            q = (s - 0.45) / 0.3
            a = math.pi / 2 + 0.3 - q * 2 * math.pi * 0.9
            pts.append((mx + 230 * math.cos(a) * -1, my + 230 * math.sin(a)))
        else:
            q = (s - 0.75) / 0.25
            pts.append((lerp(mx + 120, 400, q), lerp(my - 200, 650, q) + 100 * math.sin(q * math.pi)))
    ctx.set_dash([10, 10])
    path(ctx, pts)
    ink(ctx, 3, INK, 0.7)
    ctx.stroke()
    ctx.set_dash([])
    q = seg(u, 0.05, 0.95)
    i = int(q * 240)
    cx, cy = pts[i]
    nx, ny = pts[min(240, i + 1)]
    capsule(ctx, cx, cy, 40, rot=math.atan2(ny - cy, nx - cx) + math.pi / 2)
    tag(ctx, "ARTEMIS II · APRIL 2026", 700, 200, 36, GOLD, appear(u, line, "artemis", 0.35))
    headline(ctx, "FARTHEST HUMANS EVER", 760, 980, 70, INK, appear(u, line, "farther", 0.75))


@scene
def mo_lose_plans(ctx, u, t, line):
    """The Moon's south pole with a lander and little base domes; on 'vanish' the whole scene fades to dust."""
    night(ctx, t, 0.2, n=80)
    kv = seg(u, cue(line, "vanish", 0.55) - 0.02, cue(line, "vanish", 0.55) + 0.2)
    a = 1 - kv
    ground_y = 760
    shape(ctx, [(-20, H + 20), (-20, ground_y), (400, ground_y - 40), (900, ground_y + 10), (1500, ground_y - 30),
                (W + 20, ground_y), (W + 20, H + 20)], fill=(0.75, 0.72, 0.62), a=a, w=4)
    for i in range(6):
        cx = 150 + i * 330
        ctx.new_path()
        ctx.save()
        ctx.translate(cx, 900)
        ctx.scale(1, 0.3)
        ctx.arc(0, 0, 70, 0, 2 * math.pi)
        ctx.restore()
        ink(ctx, 3, PRUSS_D, a)
        ctx.stroke()
    lx = 700
    shape(ctx, [(lx - 70, ground_y - 50), (lx + 70, ground_y - 50), (lx + 50, ground_y - 170), (lx - 50, ground_y - 170)],
          fill=PALE, a=a, w=4)
    ink(ctx, 5, INK, a)
    for s in (-1, 1):
        ctx.move_to(lx + s * 60, ground_y - 60)
        ctx.line_to(lx + s * 110, ground_y)
    ctx.stroke()
    for i in range(3):
        bx = 1150 + i * 200
        ctx.new_path()
        ctx.arc(bx, ground_y - 20, 80, math.pi, 2 * math.pi)
        ctx.close_path()
        ctx.set_source_rgba(*PALE, a)
        ctx.fill_preserve()
        ink(ctx, 4, INK, a)
        ctx.stroke()
        circle(ctx, bx, ground_y - 50, 14, fill=GOLD, a=a, w=2)
    vanish_sparks(ctx, 960, 700, 500, kv, t, seed=9)
    tag(ctx, "SOUTH POLE LANDING", 700, 420, 32, INK, appear(u, line, "south", 0.35) * a + 0.001)
    tag(ctx, "MOON BASE", 1350, 560, 32, GOLD, appear(u, line, "base", 0.9) * a + 0.001)
    headline(ctx, "PLANS: GONE", 960, 250, 90, RUST, kv)


@scene
def mo_lose_apollo(ctx, u, t, line):
    """Bootprints in grey moon dust; a counter of 12 tiny moonwalker figures; then the prints fade forever."""
    paper(ctx, t, top=(0.12, 0.14, 0.2), seed=53, lines=False)
    stars(ctx, t, 60, seed=54, y1=400)
    shape(ctx, [(-20, H + 20), (-20, 480), (W + 20, 460), (W + 20, H + 20)], fill=(0.62, 0.62, 0.6), a=1, w=4)
    kf = seg(u, cue(line, "gone", 0.85) - 0.02, 1)
    rnd = random.Random(55)
    for i in range(14):
        x = 300 + i * 100
        y = 760 + (i % 2) * 60 + rnd.uniform(-8, 8)
        footprint(ctx, x, y, 36, a=1 - kf, rot=1.45)
    k12 = seg(u, cue(line, "twelve", 0.55) - 0.05, cue(line, "twelve", 0.55) + 0.2)
    for i in range(12):
        x = 330 + i * 115
        person(ctx, x, 380, 45, t, a=(1 - kf) * seg(k12, i / 12, i / 12 + 0.1) + 0.001, col=INK)
    tag(ctx, "12 APOLLO MOONWALKERS", 960, 430 + 40, 32, PRUSS_D, k12 * (1 - kf) + 0.001, fg=INK)
    headline(ctx, "GONE FOREVER", 960, 980, 80, GOLD, kf)


@scene
def mo_lose_stories(ctx, u, t, line):
    """A gallery wall of engraved frames: a music note, an open book, a painting of the Moon over water."""
    paper(ctx, t, top=PRUSS, seed=56)
    items = (("song", 0.2), ("story", 0.3), ("painting", 0.42))
    for i, (w, d) in enumerate(items):
        x = 360 + i * 600
        k = 0.3 + 0.7 * appear(u, line, w, d)
        frame(ctx, x - 230, 260, 460, 420, k)
        if i == 0:
            ink(ctx, 10, GOLD, k)
            ctx.move_to(x - 40, 560)
            ctx.line_to(x - 40, 360)
            ctx.line_to(x + 80, 330)
            ctx.line_to(x + 80, 530)
            ctx.stroke()
            for dx, dy in ((-40, 560), (80, 530)):
                circle(ctx, x + dx - 25, dy, 30, fill=GOLD, a=k, w=0)
        elif i == 1:
            shape(ctx, [(x - 170, 380), (x, 410), (x, 580), (x - 170, 550)], fill=INK, a=k, w=3)
            shape(ctx, [(x + 170, 380), (x, 410), (x, 580), (x + 170, 550)], fill=INK, a=k, w=3)
            for j in range(5):
                ink(ctx, 2, MIDB, k)
                ctx.move_to(x - 150, 420 + j * 25)
                ctx.line_to(x - 30, 440 + j * 25)
                ctx.move_to(x + 30, 440 + j * 25)
                ctx.line_to(x + 150, 420 + j * 25)
                ctx.stroke()
        else:
            moon(ctx, x, 380, 60, a=k, glow=0.5, t=t)
            ink(ctx, 3, GOLD, 0.7 * k)
            for j in range(6):
                ctx.move_to(x - 60 + j * 5, 520 + j * 22)
                ctx.line_to(x + 60 - j * 5, 520 + j * 22)
            ctx.stroke()
            ink(ctx, 3, INK, k)
            ctx.move_to(x - 200, 500)
            ctx.line_to(x + 200, 500)
            ctx.stroke()
    ground(ctx, 900)
    for i in range(3):
        person(ctx, 500 + i * 450, 900, 90, t, point=-1.2, a=0.9)
    headline(ctx, "THOUSANDS OF YEARS OF WONDER", 960, 180, 64, GOLD, appear(u, line, "thousands", 0.6))


# ====================================================================== COULD IT HAPPEN?
@scene
def mo_real_q(ctx, u, t, line):
    """A giant engraved question mark hangs where the Moon should be, inside a dashed outline."""
    night(ctx, t, 0.2)
    ctx.set_dash([14, 12])
    circle(ctx, 960, 470, 260, a=0.7, w=4)
    ctx.set_dash([])
    k = pop(u, cue(line, "actually", 0.7))
    headline(ctx, "?", 960, 600, 360 * k + 1, GOLD, 1)
    headline(ctx, "THE BIG QUESTION", 960, 900, 76, INK, appear(u, line, "big", 0.3))
    moon(ctx, 1700, 200, 40 + 10 * math.sin(t * 2), a=0.5, glow=0.4, t=t)


@scene
def mo_real_no(ctx, u, t, line):
    """A big 'NO' stamp slams onto a page labelled 'Forces that can delete a moon' which is completely empty."""
    night(ctx, t, 0.1, n=40)
    moon(ctx, 1550, 330, 140, t=t)
    frame(ctx, 220, 260, 700, 560)
    headline(ctx, "FORCES THAT", 570, 360, 48, INK, 1)
    headline(ctx, "DELETE A MOON:", 570, 420, 48, INK, 1)
    for i in range(5):
        ctx.set_dash([6, 10])
        ink(ctx, 2, INK, 0.4)
        ctx.move_to(280, 500 + i * 60)
        ctx.line_to(860, 500 + i * 60)
        ctx.stroke()
        ctx.set_dash([])
    tag(ctx, "NONE KNOWN", 570, 760, 34, GOLD, appear(u, line, "known", 0.4))
    k = pop(u, cue(line, "no", 0.15))
    ctx.save()
    ctx.translate(1000, 560)
    ctx.rotate(-0.2)
    ctx.scale(k, k)
    shape(ctx, [(-200, -110), (200, -110), (200, 110), (-200, 110)], fill=None, a=1, w=12, col=RUST)
    headline(ctx, "NO", 0, 70, 200, RUST, 1)
    ctx.restore()


@scene
def mo_real_nasa(ctx, u, t, line):
    """A NASA-style lab desk: a scientist at a chalkboard ticks through scenarios, almost all crossed out."""
    paper(ctx, t, top=PRUSS, seed=57)
    frame(ctx, 600, 180, 1100, 620)
    items = ["GIANT IMPACT?", "BLACK HOLE PASSING?", "ALIEN TRACTOR BEAM?", "MAGIC?"]
    for i, s in enumerate(items):
        k = seg(u, 0.1 + i * 0.15, 0.2 + i * 0.15)
        headline(ctx, s, 700, 300 + i * 130, 54, INK, k, anchor="l")
        if k > 0.5:
            ink(ctx, 8, RUST, k)
            ctx.move_to(690, 285 + i * 130)
            ctx.line_to(700 + len(s) * 30, 285 + i * 130 - 10)
            ctx.stroke()
    person(ctx, 380, 920, 140, t, point=-0.6)
    ground(ctx, 920)
    tag(ctx, "VERY FEW REALISTIC EVENTS", 1150, 900, 34, GOLD, appear(u, line, "realistic", 0.6))


@scene
def mo_real_drift(ctx, u, t, line):
    """A snail-slow drift: the Moon creeps along a billion-year ruler while a calendar's pages fly by."""
    night(ctx, t, 0.1, n=50)
    globe_ink(ctx, 220, 480, 110, lon0=t * 20, grid=False)
    q = seg(u, 0.0, 1.0)
    mx = 900 + 60 * q
    moon(ctx, mx, 480, 60, t=t)
    ink(ctx, 4, INK, 1)
    ctx.move_to(360, 640)
    ctx.line_to(1800, 640)
    ctx.stroke()
    for i in range(10):
        x = 360 + i * 160
        ctx.move_to(x, 640)
        ctx.line_to(x, 610)
    ctx.stroke()
    clock(ctx, 1600, 300, 120, (t * 1.5) % 1)
    tag(ctx, "TICK... TOCK...", 1600, 470, 28, INK, 1)
    tag(ctx, "1.5 INCHES A YEAR", mx, 740, 32, INK, appear(u, line, "inch", 0.45))
    headline(ctx, "BILLIONS OF YEARS", 960, 920, 80, GOLD, appear(u, line, "billions", 0.8))


@scene
def mo_real_stay(ctx, u, t, line):
    """Far-future Earth and Moon still circling together on a looping orbit trail; a 'no escape' tag."""
    night(ctx, t, 0.15, n=100)
    gx, gy = 960, 540
    globe_ink(ctx, gx, gy, 170, lon0=t * 20)
    ctx.set_dash([10, 12])
    ctx.save()
    ctx.translate(gx, gy)
    ctx.scale(1, 0.45)
    ctx.arc(0, 0, 520, 0, 2 * math.pi)
    ctx.restore()
    ink(ctx, 3, INK, 0.6)
    ctx.stroke()
    ctx.set_dash([])
    a = t * 0.8
    moon(ctx, gx + 520 * math.cos(a), gy + 234 * math.sin(a), 55, t=t)
    tag(ctx, "STILL CIRCLING EARTH", 960, 160, 38, GOLD, appear(u, line, "circling", 0.4))
    headline(ctx, "NOT FLYING OFF", 960, 960, 80, INK, appear(u, line, "fly", 0.85))


@scene
def mo_real_keep(ctx, u, t, line):
    """Back on the roof, the Moon is right where it belongs; you lie back, relaxed, hands behind your head."""
    night(ctx, t, 0.1)
    moon(ctx, 1380, 300, 160 * pop(u, 0.02, 0.15), t=t)
    roof(ctx, 820)
    person(ctx, 640, 820, 120, t, rot=-1.35, arms=0.95)
    headline(ctx, "RIGHT WHERE IT IS", 700, 300, 80, GOLD, appear(u, line, "staying", 0.6))
    tag(ctx, "RELAX", 700, 420, 40, INK, appear(u, line, "relax", 0.3))


# ====================================================================== RECAP
def recap_card(ctx, u, t, line, title_s, draw_icon, subtitle):
    night(ctx, t, 0.15, n=60)
    headline(ctx, "RECAP", 960, 170, 70, INK, 0.9)
    frame(ctx, 460, 240, 1000, 640, 1)
    draw_icon(ctx)
    headline(ctx, title_s, 960, 960, 66, GOLD, appear(u, line, subtitle, 0.4))


@scene
def mo_recap1(ctx, u, t, line):
    """Recap 1: a moon outline blinks out above a perfectly flat seismograph line."""
    def icon(c):
        k = seg(u, cue(line, "blinks", 0.6) - 0.03, cue(line, "blinks", 0.6) + 0.05)
        moon(c, 960, 460, 130, a=1 - k, t=t)
        if k > 0:
            c.set_dash([10, 12])
            circle(c, 960, 460, 130, a=0.6 * k, w=3)
            c.set_dash([])
        ink(c, 4, RUST, 1)
        c.move_to(560, 760)
        for x in range(560, 1360, 10):
            c.line_to(x, 760 + 2 * math.sin(x * 0.2 + t * 8))
        c.stroke()
    recap_card(ctx, u, t, line, "SECOND ONE: NOTHING SHAKES", icon, "first")


@scene
def mo_recap2(ctx, u, t, line):
    """Recap 2: the card's sky darkens while stars grow sharp and bright inside it."""
    def icon(c):
        k = 0.3 + 0.7 * seg(u, 0.1, 0.9)
        c.save()
        c.rectangle(470, 250, 980, 620)
        c.clip()
        c.set_source_rgba(0.01, 0.03, 0.09, 0.6 * k)
        c.paint()
        stars(c, t, int(40 + 160 * k), seed=60, x0=480, x1=1440, y1=860, size=1 + 0.5 * k)
        c.restore()
    recap_card(ctx, u, t, line, "DARKER NIGHTS, BRIGHTER STARS", icon, "darker")


@scene
def mo_recap3(ctx, u, t, line):
    """Recap 3: a tide gauge whose swings shrink, with a struggling crab on the shore."""
    def icon(c):
        amp = lerp(150, 50, seg(u, 0.1, 0.6))
        lvl = 600 + amp * math.sin(t * 2.5)
        c.save()
        c.rectangle(470, 250, 980, 620)
        c.clip()
        c.rectangle(470, lvl, 980, 620)
        c.set_source_rgba(*SEAB, 0.9)
        c.fill()
        c.restore()
        crab(c, 1250, 820, 70, t)
    recap_card(ctx, u, t, line, "TIDES SHRINK", icon, "tides")


@scene
def mo_recap4(ctx, u, t, line):
    """Recap 4: coral, beetle and a lion's eyes each lose a little moon icon above them."""
    def icon(c):
        coral(c, 640, 820, 260, seed=70)
        beetle(c, 960, 760, 70, t=t)
        lion(c, 1280, 840, 70, t=t, eyes=1)
        for i, x in enumerate((640, 960, 1280)):
            k = seg(u, cue(line, "lose", 0.6) - 0.05 + i * 0.04, cue(line, "lose", 0.6) + 0.05 + i * 0.04)
            moon(c, x, 380, 40, a=1 - k, glow=0.3, t=t)
            if k > 0.5:
                ink(c, 6, RUST, k)
                c.move_to(x - 50, 330)
                c.line_to(x + 50, 430)
                c.stroke()
    recap_card(ctx, u, t, line, "NO MOONLIGHT SIGNAL", icon, "signal")


@scene
def mo_recap5(ctx, u, t, line):
    """Recap 5: a spinning top-Earth slowly wobbles wider over a clock of millions of years."""
    def icon(c):
        k = seg(u, 0.1, 1)
        lean = 0.4 * k * math.sin(t * 1.4)
        globe_ink(c, 960, 560, 200, lon0=t * 20)
        c.save()
        c.translate(960, 560)
        c.rotate(0.4 + lean)
        ink(c, 5, GOLD, 1)
        c.move_to(0, -280)
        c.line_to(0, 280)
        c.stroke()
        c.restore()
        tag(c, "MILLIONS OF YEARS", 960, 820, 30, INK, appear(u, line, "millions", 0.2))
    recap_card(ctx, u, t, line, "WILDER SEASONS", icon, "wilder")


@scene
def mo_recap_lesson(ctx, u, t, line):
    """The Moon watches over Earth with a soft gold arc like a guardian's shield; a pulse beats like a rhythm."""
    night(ctx, t, 0.1, n=90)
    globe_ink(ctx, 760, 620, 240, lon0=t * 15)
    moon(ctx, 1450, 330, 110, t=t)
    kg = appear(u, line, "guardian", 0.5, 0.15)
    ink(ctx, 6, GOLD, 0.8 * kg)
    ctx.arc(760, 620, 330, -1.2, 0.3)
    ctx.stroke()
    kr = appear(u, line, "rhythm", 0.9)
    ink(ctx, 4, GOLD, kr)
    ctx.move_to(200, 980)
    for x in range(200, 1720, 10):
        ctx.line_to(x, 980 - 40 * math.exp(-((x - 200 - (t * 300) % 1520) / 30) ** 2))
    ctx.stroke()
    headline(ctx, "A QUIET GUARDIAN", 1450, 640, 76, GOLD, kg)
    tag(ctx, "NOT JUST A PRETTY LIGHT", 1450, 740, 32, INK, appear(u, line, "pretty", 0.2))


@scene
def mo_end_look(ctx, u, t, line):
    """You stand in the yard and wave up at the Moon; a ribbon reads 4.5 billion years of looking after us."""
    night(ctx, t, 0.15)
    moon(ctx, 1350, 300, 150, t=t)
    ground(ctx, 860)
    house(ctx, 400, 870, 200, lit=1)
    wave = appear(u, line, "wave", 0.25)
    person(ctx, 900, 870, 130, t, arms=0.3 + wave * (0.5 + 0.2 * math.sin(t * 10)))
    tag(ctx, "4.5 BILLION YEARS", 1350, 520, 36, GOLD, appear(u, line, "billion", 0.85))
    headline(ctx, "GIVE IT A WAVE", 960, 180, 70, INK, wave)


@scene
def mo_end_q(ctx, u, t, line):
    """Comment bubbles pop up with options: TIDES, MOONLIGHT, ECLIPSES, THE VIEW - what would you miss most?"""
    night(ctx, t, 0.15, n=70)
    moon(ctx, 1700, 180, 70, t=t)
    headline(ctx, "WHAT WOULD YOU MISS MOST?", 960, 220, 72, GOLD, appear(u, line, "miss", 0.6))
    opts = ("TIDES", "MOONLIGHT", "ECLIPSES", "THE VIEW")
    for i, s in enumerate(opts):
        x = 330 + i * 420
        y = 560 + 20 * math.sin(t * 2 + i)
        k = pop(u, 0.15 + i * 0.12)
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(k, k)
        shape(ctx, [(-170, -90), (170, -90), (170, 60), (-60, 60), (-110, 120), (-100, 60), (-170, 60)], fill=PRUSS_D, a=1, w=4)
        headline(ctx, s, 0, 0, 44, INK, 1, max_w=300)
        ctx.restore()
    tag(ctx, "TELL ME IN THE COMMENTS", 960, 860, 38, GOLD, appear(u, line, "comments", 0.3))


@scene
def mo_end_sub(ctx, u, t, line):
    """Final roof scene under the Moon: the subscribe button lands in the centre and you wave goodbye."""
    night(ctx, t, 0.1)
    moon(ctx, 1550, 260, 120, t=t)
    roof(ctx, 840)
    person(ctx, 700, 830, 120, t, arms=0.6 + 0.4 * math.sin(t * 8) * seg(u, 0.5, 0.7))
    from .draw import subscribe_button
    ks = cue(line, "subscribe", 0.1)
    if u > ks:
        subscribe_button(ctx, W / 2, 260, seg(u, ks, ks + 0.45))
    headline(ctx, "SEE YOU ON THE NEXT ONE!", W / 2, 460, 64, GOLD, seg(u, 0.75, 0.85))


# ====================================================================== THUMBNAILS
@scene
def thumb_mo(ctx, th):
    """Thumbnail A: half of a glowing moon breaking into gold dust over a dark sea; a person points up; title left."""
    paper(ctx, 0.3, top=(0.05, 0.14, 0.30), seed=90)
    stars(ctx, 0.3, 120, seed=91, y1=760)
    mx, my, r = 1380, 400, 300
    rg = cairo.RadialGradient(mx - 120, my, r * 0.5, mx - 120, my, r * 2.2)
    rg.add_color_stop_rgba(0, *GOLD, 0.4)
    rg.add_color_stop_rgba(1, *GOLD, 0)
    ctx.set_source(rg)
    ctx.paint()
    rnd = random.Random(3)
    edge = [(mx + 40 + rnd.uniform(-60, 60), my - r - 20 + k * (2 * r + 40) / 14) for k in range(15)]
    ctx.save()
    path(ctx, [(mx - r - 20, my - r - 20)] + edge + [(mx - r - 20, my + r + 20)], True)
    ctx.clip()
    moon(ctx, mx, my, r, glow=0, t=0.3)
    ctx.restore()
    ctx.set_dash([18, 14])
    circle(ctx, mx, my, r, a=0.8, w=5)
    ctx.set_dash([])
    rnd = random.Random(7)
    for i in range(260):
        ang = rnd.uniform(-1.4, 1.4)
        rr = r * rnd.uniform(0.2, 1.0) + rnd.uniform(0, 260)
        circle(ctx, mx + rr * math.cos(ang) * 0.9, my + rr * math.sin(ang), rnd.uniform(3, 11), fill=GOLD,
               a=rnd.uniform(0.4, 1), w=0)
    sea(ctx, 860, 0.3, 1, amp=10)
    person(ctx, 360, 870, 120, 0.3, point=-0.75)
    headline(ctx, "WHAT IF", 520, 230, 120, INK, 1)
    headline(ctx, "THE MOON", 520, 380, 150, GOLD, 1)
    headline(ctx, "DISAPPEARED?", 520, 530, 120, INK, 1, max_w=900)


@scene
def thumb_mo_b(ctx, th):
    """Thumbnail B: an empty dashed ring in a starry sky over Earth, huge 'THE MOON IS GONE' headline."""
    paper(ctx, 0.5, top=(0.05, 0.13, 0.28), seed=92)
    stars(ctx, 0.5, 160, seed=93, y1=H, size=1.3)
    globe_ink(ctx, 960, 1250, 620, lon0=-80, lat0=30, night=0.5)
    ctx.set_dash([20, 16])
    circle(ctx, 960, 400, 200, a=0.9, w=6, col=GOLD)
    ctx.set_dash([])
    headline(ctx, "?", 960, 500, 280, GOLD, 1)
    headline(ctx, "THE MOON IS GONE", 960, 140, 130, INK, 1, max_w=1800)
