"""Video 003 — What If You Never Slept Again? One scene per narration line; each acts out its sentence.
Look: glowing neon line-art on a deep plum night (bodykit) — nothing like video 001 (cartoon space) or 002 (paper map).
Keep content above y≈880 (captions live below)."""
import math
import random

import cairocffi as cairo

from .draw import W, H, lerp, seg, _rr, astronaut, subscribe_button
from .bodykit import (human, CYAN2, GLASS, GOLD, LIME, NIGHT, PINK, SKIN, SNOW, VIOLET, bed, brain_shape, clock_digital,
                      counter, font, gfill, glow, head, hourglass, molecule, moon_window, mug, neon_text, neuron,
                      night_bg, pop, shield, tag, virus, wave_line, zzz)
from .scenes import cue, scene


def hhmm(h):
    h = h % 24
    return f"{int(h):02d}:{int((h % 1) * 60):02d}"


def day_badge(ctx, n, u, col=PINK):
    neon_text(ctx, f"DAY {n}", 1700, 130, 64 * pop(u, 0.0), col)


def rect_glow(ctx, x, y, w, h, col, r=20, alpha=1.0, fill=GLASS):
    ctx.new_path()
    _rr(ctx, x, y, w, h, r)
    gfill(ctx, fill, 0.85 * alpha)
    glow(ctx, col, 3, alpha)


def line_glow(ctx, pts, col, w=3, alpha=1.0, core=True):
    ctx.new_path()
    for i, (x, y) in enumerate(pts):
        (ctx.move_to if i == 0 else ctx.line_to)(x, y)
    glow(ctx, col, w, alpha, core=core)


def circ(ctx, x, y, r, col, w=3, alpha=1.0, fill=GLASS):
    ctx.new_path()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    if fill is not None:
        gfill(ctx, fill, 0.85 * alpha)
    glow(ctx, col, w, alpha)


def person_sil(ctx, x, y, s, col=CYAN2, alpha=1.0, t=0.0, lean=0.0, arms=0.0):
    """neon stick-figure townsperson"""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(lean)
    circ(ctx, 0, -s * 1.55, s * 0.28, col, 3, alpha)
    sw = math.sin(t * 5) * 0.25
    line_glow(ctx, [(0, -s * 1.27), (0, -s * 0.55)], col, 4, alpha, False)
    line_glow(ctx, [(-s * 0.3, 0), (0, -s * 0.55), (s * 0.3, 0)], col, 4, alpha, False)
    a = lerp(0.6, -0.9, arms)
    line_glow(ctx, [(-s * 0.45 * math.cos(a + sw), -s * 1.1 + s * 0.45 * math.sin(a + sw)), (0, -s * 1.15),
                    (s * 0.45 * math.cos(a - sw), -s * 1.1 + s * 0.45 * math.sin(a - sw))], col, 4, alpha, False)
    ctx.restore()


# ====================================================================== HOOK
@scene
def sl_hook_eyes(ctx, u, t, line):
    """Pitch-dark bedroom: a pair of wide neon eyes snap open; the bed sits empty; clock flips to 'NEVER'."""
    night_bg(ctx, t, grid=False, stars=20)
    moon_window(ctx, 1450, 140, 300, 240, t)
    bed(ctx, 640, 720, 330)
    ko = cue(line, "never", 0.55)
    op = seg(u, 0.05, 0.15)
    for ex in (820, 1100):
        ctx.save()
        ctx.translate(ex, 380)
        ctx.scale(1, max(0.03, op))
        ctx.new_path()
        ctx.arc(0, 0, 90, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgba(*SNOW, 1)
        ctx.fill_preserve()
        glow(ctx, CYAN2, 4)
        if op > 0.5:
            ctx.arc(ex + 10 * math.sin(t * 1.3), 385, 38, 0, 2 * math.pi)
            ctx.set_source_rgb(*NIGHT)
            ctx.fill()
    clock_digital(ctx, 1600, 560, 70, "NEVER" if u > ko else "10:59", PINK)
    if u > ko:
        tag(ctx, "SLEEP", 1600, 690, 30, VIOLET, seg(u, ko, ko + 0.05))
        line_glow(ctx, [(1530, 690), (1670, 690)], PINK, 5, seg(u, ko, ko + 0.05))


@scene
def sl_hook_q(ctx, u, t, line):
    """Three crossed-out neon icons (bed, cloud-dream, nap), then a split: clock with more hours vs a crumbling brain."""
    night_bg(ctx, t)
    icons = [("bed", 0.0), ("dreams", 0.15), ("nap", 0.3)]
    for i, (word, _) in enumerate(icons):
        kc = seg(u, cue(line, word, 0.05 + i * 0.1), cue(line, word, 0.05 + i * 0.1) + 0.05)
        k = 0.45 + 0.55 * kc
        x = 330 + i * 300
        if i == 0:
            bed(ctx, x, 330, 110, k)
        elif i == 1:
            ctx.new_path()
            for dx, dy, r in ((-40, 10, 40), (0, -20, 55), (45, 10, 40)):
                ctx.arc(x + dx, 300 + dy, r, 0, 2 * math.pi)
            gfill(ctx, GLASS, 0.8 * k)
            glow(ctx, VIOLET, 3, k)
        else:
            zzz(ctx, x - 20, 330, t, VIOLET, k)
        line_glow(ctx, [(x - 110, 220), (x + 110, 400)], PINK, 6, kc)
    kt = cue(line, "time", 0.55)
    if u > kt:
        k = seg(u, kt, kt + 0.08)
        clock_digital(ctx, 650, 640, 70, "25:00", LIME, k, "MORE TIME?")
    kb = cue(line, "brain", 0.8)
    if u > kb:
        k = seg(u, kb, kb + 0.08)
        brain_shape(ctx, 1350, 620, 150, t, PINK, k)
        for i in range(6):
            q = (u - kb) * 3 + i * 0.1
            ctx.set_source_rgba(*PINK, k * max(0, 1 - q))
            ctx.rectangle(1300 + i * 25, 720 + q * 160, 14, 14)
            ctx.fill()
        tag(ctx, "FALLING APART?", 1350, 840, 32, PINK, k)


@scene
def sl_hook_days(ctx, u, t, line):
    """A row of neon calendar tiles lights up one by one; tile 3 shows a spooky eye with a question mark."""
    night_bg(ctx, t)
    n = int(1 + seg(u, 0.05, 0.6) * 11)
    for i in range(11):
        x = 170 + i * 150
        lit = i < n
        col = PINK if i == 2 else (CYAN2 if lit else VIOLET)
        rect_glow(ctx, x - 60, 300, 120, 150, col, 14, 1.0 if lit else 0.35)
        neon_text(ctx, str(i + 1), x, 400, 56, col, 1.0 if lit else 0.35)
    k3 = cue(line, "three", 0.8)
    if u > k3:
        k = pop(u, k3)
        ctx.save()
        ctx.translate(470, 640)
        ctx.scale(k, k)
        ctx.new_path()
        ctx.move_to(-160, 0)
        ctx.curve_to(-60, -110, 60, -110, 160, 0)
        ctx.curve_to(60, 110, -60, 110, -160, 0)
        gfill(ctx, GLASS, 0.9)
        glow(ctx, PINK, 4)
        circ(ctx, 18 * math.sin(t * 4), 0, 50, LIME, 3)
        ctx.restore()
        neon_text(ctx, "?", 700, 650, 140 * k, LIME)
    tag(ctx, "HOW MANY DAYS?", W / 2, 180, 40, CYAN2, seg(u, cue(line, "days", 0.2), cue(line, "days", 0.2) + 0.06))


@scene
def sl_hook_record(ctx, u, t, line):
    """A person holds a stopwatch and starts it; hour and day counters spin; a big neon 'DON'T TRY THIS' sign flickers."""
    night_bg(ctx, t)
    human(ctx, 420, 560, 120, t, rot=0.05 * math.sin(t))
    circ(ctx, 560, 420, 70, LIME, 4)
    ks = cue(line, "awake", 0.2)
    a = -math.pi / 2 + max(0, u - ks) * 30
    line_glow(ctx, [(560, 420), (560 + 55 * math.cos(a), 420 + 55 * math.sin(a))], LIME, 4)
    hrs = max(0, (u - ks) * 300)
    counter(ctx, 1050, 420, "HOURS", f"{int(hrs)}", CYAN2, 1.0, 90)
    counter(ctx, 1400, 420, "DAYS", f"{int(hrs // 24)}", PINK, 1.0, 90)
    kd = cue(line, "don't", 0.8)
    if u > kd:
        fl = 1.0 if (t * 7) % 1 > 0.15 else 0.4
        rect_glow(ctx, 860, 600, 760, 160, PINK, 30, seg(u, kd, kd + 0.04) * fl)
        neon_text(ctx, "DON'T TRY THIS", 1240, 705, 80, PINK, seg(u, kd, kd + 0.04) * fl)


# ====================================================================== WHY SLEEP
@scene
def sl_why_sleep(ctx, u, t, line):
    """A sleeping figure under a blanket; a 'waste?' meter tilts while a trash-can icon glows next to the bed."""
    night_bg(ctx, t, grid=False)
    bed(ctx, 760, 700, 360)
    ctx.new_path()
    ctx.move_to(500, 620)
    ctx.curve_to(650, 560 + 6 * math.sin(t * 1.5), 900, 560 + 6 * math.sin(t * 1.5), 1090, 620)
    ctx.line_to(1090, 650)
    ctx.line_to(500, 650)
    ctx.close_path()
    gfill(ctx, (0.25, 0.15, 0.4), 0.95)
    glow(ctx, VIOLET, 3)
    circ(ctx, 470, 600, 40, SKIN, 3, fill=(0.3, 0.2, 0.3))
    zzz(ctx, 500, 540, t)
    kw = cue(line, "waste", 0.75)
    if u > kw - 0.1:
        k = seg(u, kw - 0.1, kw)
        x, y = 1450, 520
        ctx.new_path()
        ctx.move_to(x - 90, y - 100)
        ctx.line_to(x + 90, y - 100)
        ctx.line_to(x + 70, y + 120)
        ctx.line_to(x - 70, y + 120)
        ctx.close_path()
        gfill(ctx, GLASS, 0.9 * k)
        glow(ctx, LIME, 3, k)
        line_glow(ctx, [(x - 110, y - 120), (x + 110, y - 120)], LIME, 5, k)
        neon_text(ctx, "WASTE OF TIME?", x, y - 190, 54, LIME, k)
    neon_text(ctx, "WHY?", 760, 250, 110 * pop(u, cue(line, "why", 0.2)), CYAN2)


@scene
def sl_third_life(ctx, u, t, line):
    """A long neon life-bar of 90 years; a third of it fills with violet 'sleep' segments and counts to 30."""
    night_bg(ctx, t)
    x0, x1, y = 200, 1720, 440
    rect_glow(ctx, x0, y - 60, x1 - x0, 120, CYAN2, 60)
    k = seg(u, cue(line, "thirty", 0.6) - 0.25, cue(line, "thirty", 0.6))
    for i in range(30):
        if i / 30 < k:
            x = x0 + 10 + i * (x1 - x0 - 20) / 90 * 3
            ctx.rectangle(x, y - 45, (x1 - x0 - 20) / 90 * 3 * 0.33, 90)
            ctx.set_source_rgba(*VIOLET, 0.9)
            ctx.fill()
    neon_text(ctx, "0", x0, y + 120, 40, CYAN2)
    neon_text(ctx, "90 YEARS", x1, y + 120, 40, CYAN2)
    neon_text(ctx, f"{int(30 * k)} YEARS ASLEEP", W / 2, 260, 80, VIOLET, seg(u, 0.1, 0.2))
    for i in range(3):
        circ(ctx, 700 + i * 260, 700, 50, VIOLET, 3)
        zzz(ctx, 700 + i * 260, 670, t + i, VIOLET, 0.7, 26)


@scene
def sl_all_animals(ctx, u, t, line):
    """A dolphin with one eye shut swims in an arc, a cat curls, a tiny fruit fly naps on a leaf — all with Zs."""
    night_bg(ctx, t, top=(0.05, 0.06, 0.18), grid=False)
    kd = cue(line, "dolphins", 0.6)
    k = seg(u, kd - 0.15, kd)
    x, y = 520 + 60 * math.sin(t), 450
    ctx.new_path()
    ctx.move_to(x - 220, y + 40)
    ctx.curve_to(x - 120, y - 80, x + 100, y - 90, x + 200, y - 10)
    ctx.line_to(x + 260, y + 5)
    ctx.line_to(x + 200, y + 20)
    ctx.curve_to(x + 80, y + 70, x - 100, y + 80, x - 220, y + 40)
    ctx.move_to(x - 220, y + 40)
    ctx.line_to(x - 290, y - 10)
    ctx.move_to(x - 220, y + 40)
    ctx.line_to(x - 290, y + 80)
    gfill(ctx, GLASS, 0.9 * k)
    glow(ctx, CYAN2, 4, k)
    line_glow(ctx, [(x + 130, y - 30), (x + 160, y - 30)], CYAN2, 3, k)
    zzz(ctx, x + 120, y - 90, t, CYAN2, k, 30)
    kc = 0.15
    cx, cy = 1250, 650
    ctx.new_path()
    ctx.arc(cx, cy, 120, math.pi, 2 * math.pi)
    ctx.curve_to(cx + 120, cy + 60, cx - 120, cy + 60, cx - 120, cy)
    gfill(ctx, GLASS, 0.9)
    glow(ctx, GOLD, 4)
    line_glow(ctx, [(cx - 150, cy - 60), (cx - 130, cy - 120), (cx - 100, cy - 80)], GOLD, 3)
    zzz(ctx, cx - 60, cy - 130, t + 1, GOLD, 1, 26)
    kf = cue(line, "flies", 0.85)
    if u > kf - 0.1:
        a = seg(u, kf - 0.1, kf)
        line_glow(ctx, [(1500, 360), (1700, 300)], LIME, 4, a)
        circ(ctx, 1610, 320, 12, LIME, 2, a)
        for s in (-1, 1):
            ctx.new_path()
            ctx.save()
            ctx.translate(1610 + s * 14, 305)
            ctx.scale(1, 0.5)
            ctx.arc(0, 0, 14, 0, 2 * math.pi)
            ctx.restore()
            glow(ctx, SNOW, 2, a, core=False)
        zzz(ctx, 1630, 290, t + 2, LIME, a, 20)
    tag(ctx, "EVERY ANIMAL SLEEPS", W / 2, 140, 36, CYAN2, seg(u, 0.05, 0.12))


@scene
def sl_adenosine(ctx, u, t, line):
    """A glowing brain with an hour counter; little hexagon molecules drip in and pile up inside it."""
    night_bg(ctx, t)
    brain_shape(ctx, 820, 470, 260, t, PINK)
    hrs = seg(u, 0.1, 1) * 16
    clock_digital(ctx, 1550, 240, 60, f"+{int(hrs)} H", CYAN2, 1, "HOURS AWAKE")
    ka = cue(line, "adenosine", 0.5)
    n = int(40 * seg(u, ka - 0.1, 1))
    rnd = random.Random(3)
    for i in range(n):
        x = 820 + rnd.uniform(-260, 260)
        y = 470 + rnd.uniform(-150, 170)
        molecule(ctx, x, y, 16, GOLD, 1, t + i)
    tag(ctx, "ADENOSINE", 1550, 560, 40, GOLD, seg(u, ka, ka + 0.06))
    molecule(ctx, 1550, 700, 40, GOLD, seg(u, ka, ka + 0.06), t)


@scene
def sl_pressure(ctx, u, t, line):
    """The sleep-pressure hourglass fills up, a head next to it gets droopier as the sand rises."""
    night_bg(ctx, t)
    f = seg(u, 0.05, 0.85)
    hourglass(ctx, 700, 450, 260, f, t)
    head(ctx, 1350, 450, 190, t, tired=f, eyes=1 - 0.5 * f)
    ks = cue(line, "pressure", 0.9)
    tag(ctx, "SLEEP PRESSURE", 700, 810, 40, GOLD, seg(u, ks - 0.03, ks + 0.04))
    tag(ctx, "SLEEPIER...", 1350, 740, 32, VIOLET, f)


@scene
def sl_coffee(ctx, u, t, line):
    """Zoom on a brain cell: caffeine 'plugs' sit in the receptor slots so adenosine balls bounce off."""
    night_bg(ctx, t, grid=False)
    mug(ctx, 260, 300, 110, t)
    tag(ctx, "CAFFEINE", 260, 470, 34, GOLD)
    ctx.new_path()
    ctx.move_to(520, 720)
    for i in range(10):
        x = 560 + i * 130
        ctx.line_to(x - 40, 720)
        ctx.line_to(x - 40, 650)
        ctx.line_to(x + 40, 650)
        ctx.line_to(x + 40, 720)
    ctx.line_to(1880, 720)
    glow(ctx, CYAN2, 4)
    kb = cue(line, "blocks", 0.35)
    for i in range(10):
        x = 560 + i * 130
        k = seg(u, kb + i * 0.02, kb + 0.08 + i * 0.02)
        if k > 0:
            ctx.new_path()
            ctx.rectangle(x - 34, 650 + (1 - k) * -300, 68, 64)
            gfill(ctx, (0.35, 0.22, 0.1), 0.95)
            glow(ctx, GOLD, 3, k)
    ka = cue(line, "adenosine", 0.6)
    for i in range(8):
        q = (t * 0.6 + i * 0.13) % 1
        x = 600 + i * 150
        y = 200 + q * 420 if q < 0.8 else 620 - (q - 0.8) * 1000
        molecule(ctx, x, y, 22, LIME, seg(u, ka - 0.1, ka), t * 2 + i)
    kt = cue(line, "tired", 0.9)
    if u > kt:
        tag(ctx, "BRAIN: 'I'M FINE!'", 1200, 300, 36, PINK, seg(u, kt, kt + 0.06))


@scene
def sl_sleep_empties(ctx, u, t, line):
    """Caffeine just paints over the hourglass; then a moon tips it and the sand drains away."""
    night_bg(ctx, t)
    kc = cue(line, "caffeine", 0.15)
    ks = cue(line, "sleep", 0.6)
    f = 0.85 if u < ks else 0.85 * (1 - seg(u, ks, ks + 0.25))
    hourglass(ctx, 960, 460, 260, f, t)
    if kc < u < ks + 0.05:
        mug(ctx, 520, 420, 100, t, GOLD, seg(u, kc, kc + 0.05) * (1 - seg(u, ks, ks + 0.05)))
        line_glow(ctx, [(420, 280), (620, 560)], PINK, 6, seg(u, kc + 0.1, kc + 0.15) * (1 - seg(u, ks, ks + 0.05)))
    if u > ks:
        k = seg(u, ks, ks + 0.06)
        ctx.new_path()
        ctx.arc(1460, 300, 90, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 0.97, 0.85, k)
        ctx.fill()
        ctx.arc(1500, 270, 80, 0, 2 * math.pi)
        ctx.set_source_rgba(0.1, 0.04, 0.16, k)
        ctx.fill()
        tag(ctx, "ONLY SLEEP EMPTIES IT", 960, 820, 38, VIOLET, k)


@scene
def sl_seven_hours(ctx, u, t, line):
    """A neon bed with a 7-segment battery charging bar above it, counting 1..7 hours."""
    night_bg(ctx, t, grid=False)
    bed(ctx, 960, 720, 380)
    k = seg(u, 0.1, cue(line, "seven", 0.6) + 0.08)
    n = int(7 * k)
    for i in range(7):
        x = 520 + i * 130
        rect_glow(ctx, x - 50, 280, 100, 160, LIME if i < n else VIOLET, 14, 1 if i < n else 0.35)
    neon_text(ctx, f"{n} HOURS", 960, 560, 80, LIME, seg(u, 0.1, 0.2))
    tag(ctx, "ADULTS: 7+ HOURS", 960, 190, 38, CYAN2, seg(u, 0.05, 0.12))


@scene
def sl_teens(ctx, u, t, line):
    """A teen with headphones on a bed; the charging bar stretches past 7 to an 8-10 band."""
    night_bg(ctx, t, grid=False)
    head(ctx, 520, 470, 170, t, col=PINK)
    ctx.new_path()
    ctx.arc(520, 450, 195, math.pi * 1.05, math.pi * 1.95)
    glow(ctx, VIOLET, 8)
    for sx in (-1, 1):
        rect_glow(ctx, 520 + sx * 200 - 25, 430, 50, 90, VIOLET, 18)
    x0 = 860
    k = seg(u, cue(line, "eight", 0.5) - 0.05, cue(line, "ten", 0.75))
    for i in range(10):
        x = x0 + i * 95
        on = i < 8 + 2 * k
        col = PINK if i >= 7 else CYAN2
        rect_glow(ctx, x - 38, 360, 76, 140, col if on else VIOLET, 12, 1 if on else 0.3)
        neon_text(ctx, str(i + 1), x, 560, 34, col if on else VIOLET, 1 if on else 0.3)
    tag(ctx, "TEENS: 8-10 HOURS", 1290, 680, 40, PINK, seg(u, 0.3, 0.4))


@scene
def sl_third_us(ctx, u, t, line):
    """A neon US map silhouette made of 30 glowing dots; one in three dims with a yawning face."""
    night_bg(ctx, t)
    rnd = random.Random(5)
    pts = []
    while len(pts) < 45:
        x, y = rnd.uniform(-1, 1), rnd.uniform(-1, 1)
        if (x / 1.0) ** 2 + (y / 0.55) ** 2 < 1 and not (x > 0.6 and y < -0.2):
            pts.append((960 + x * 620, 450 + y * 330))
    k = seg(u, cue(line, "third", 0.25), cue(line, "third", 0.25) + 0.2)
    for i, (x, y) in enumerate(pts):
        tired = i % 3 == 0 and k > i / 45
        circ(ctx, x, y, 20, VIOLET if tired else CYAN2, 2.5, 0.5 if tired else 1)
        if tired:
            ctx.new_path()
            ctx.arc(x, y + 5, 6, 0, 2 * math.pi)
            glow(ctx, VIOLET, 2, 0.8, core=False)
    neon_text(ctx, "1 IN 3", 960, 180, 90 * pop(u, cue(line, "third", 0.25)), VIOLET)
    tag(ctx, "U.S. ADULTS SLEEP < 7 HOURS", 960, 860, 34, VIOLET, k)


# ====================================================================== DAY 1
@scene
def sl_start_clock(ctx, u, t, line):
    """Sunrise through the window, an alarm clock at 08:00 rings, the head stretches awake; a big START button."""
    night_bg(ctx, t, top=(0.25, 0.12, 0.3), grid=False)
    moon_window(ctx, 1300, 120, 420, 320, t, day=0.5 + 0.4 * u)
    clock_digital(ctx, 520, 280, 80, "08:00", GOLD, 1, "WAKE UP")
    if u < 0.4:
        for s in (-1, 1):
            line_glow(ctx, [(520 + s * 200, 200), (520 + s * 240, 160 + 10 * math.sin(t * 30))], GOLD, 4)
    head(ctx, 960, 560, 170, t, mouth=0.5, col=CYAN2)
    kn = cue(line, "never", 0.8)
    if u > kn:
        bed(ctx, 1500, 760, 200, seg(u, kn, kn + 0.05))
        line_glow(ctx, [(1300, 580), (1700, 820)], PINK, 7, seg(u, kn, kn + 0.05))
    tag(ctx, "CLOCK STARTS", 960, 830, 36, LIME, seg(u, 0.05, 0.12))


@scene
def sl_evening(ctx, u, t, line):
    """Window sky turns night, the clock races to 00:00; the hourglass overflows and sand spills on the floor."""
    night_bg(ctx, t)
    h = lerp(18, 24, seg(u, 0.05, cue(line, "midnight", 0.2) + 0.1))
    moon_window(ctx, 200, 130, 340, 260, t, day=max(0, 0.3 - u))
    clock_digital(ctx, 370, 560, 70, hhmm(h), PINK, 1)
    ko = cue(line, "overflowing", 0.85)
    hourglass(ctx, 1100, 450, 250, min(1, 0.7 + u * 0.4), t, overflow=seg(u, ko - 0.1, ko))
    head(ctx, 1600, 500, 130, t, tired=0.5, eyes=0.7)
    tag(ctx, "PUSHING THROUGH", 1600, 700, 30, CYAN2, seg(u, cue(line, "push", 0.5), cue(line, "push", 0.5) + 0.06))


@scene
def sl_17_hours(ctx, u, t, line):
    """Reaction-time test: a light flashes, two hands race to a button; the 17-hour hand lags like the tipsy one."""
    night_bg(ctx, t)
    neon_text(ctx, "17 HOURS AWAKE", 960, 160, 70, CYAN2, seg(u, 0.05, 0.12))
    for i, (lab, col, lag) in enumerate((("RESTED", LIME, 0.0), ("17 HRS AWAKE", PINK, 0.25))):
        y = 360 + i * 260
        rect_glow(ctx, 200, y - 80, 1520, 160, col, 30, 0.6)
        tag(ctx, lab, 380, y, 30, col)
        cyc = (t * 0.5) % 1
        flash = cyc < 0.1
        circ(ctx, 1500, y, 50, GOLD if flash else VIOLET, 4)
        p = min(1, max(0, (cyc - 0.1 - lag) / 0.3))
        x = lerp(700, 1440, p)
        ctx.new_path()
        ctx.arc(x, y, 34, 0, 2 * math.pi)
        gfill(ctx, (0.35, 0.25, 0.3), 1)
        glow(ctx, col, 3)
    kd = cue(line, "drinking", 0.85)
    if u > kd:
        tag(ctx, "SAME AS DRINKING", 960, 860, 38, PINK, seg(u, kd, kd + 0.06))


@scene
def sl_bac_05(ctx, u, t, line):
    """A breathalyzer-style meter: needle swings to 0.05; a little cocktail glass and a clock stand side by side."""
    night_bg(ctx, t)
    cx, cy, r = 960, 520, 300
    ctx.new_path()
    ctx.arc(cx, cy, r, math.pi, 2 * math.pi)
    glow(ctx, CYAN2, 6)
    for i, v in enumerate(("0", ".02", ".04", ".06", ".08", ".10")):
        a = math.pi + math.pi * i / 5
        neon_text(ctx, v, cx + (r + 60) * math.cos(a), cy + (r + 60) * math.sin(a) + 12, 30, VIOLET)
    k = seg(u, 0.1, cue(line, "zero", 0.6) + 0.1)
    a = math.pi + math.pi * (0.05 / 0.10) * k
    line_glow(ctx, [(cx, cy), (cx + (r - 30) * math.cos(a), cy + (r - 30) * math.sin(a))], PINK, 7)
    circ(ctx, cx, cy, 20, PINK, 3)
    neon_text(ctx, f"{0.05 * k:.2f}", cx, cy + 130, 90, PINK)
    tag(ctx, "BLOOD ALCOHOL LEVEL", cx, cy + 220, 32, CYAN2, seg(u, cue(line, "alcohol", 0.5), cue(line, "alcohol", 0.5) + 0.06))
    clock_digital(ctx, 300, 300, 50, "17 H", CYAN2)
    ctx.new_path()                                       # glass
    ctx.move_to(1560, 220); ctx.line_to(1700, 220); ctx.line_to(1630, 320); ctx.close_path()
    ctx.move_to(1630, 320); ctx.line_to(1630, 400); ctx.move_to(1590, 400); ctx.line_to(1670, 400)
    glow(ctx, GOLD, 3)


@scene
def sl_24_hours(ctx, u, t, line):
    """A road with a speed-limit-style sign '0.08 LIMIT' and a glowing bar that shoots past it to 0.10."""
    night_bg(ctx, t)
    clock_digital(ctx, 330, 230, 60, "24 H", PINK)
    x0, x1, y = 300, 1650, 520
    rect_glow(ctx, x0, y - 50, x1 - x0, 100, VIOLET, 50, 0.7)
    lim = x0 + (x1 - x0) * 0.8 / 1.2
    line_glow(ctx, [(lim, y - 120), (lim, y + 120)], GOLD, 5)
    tag(ctx, "0.08 DRIVING LIMIT", lim, y - 160, 30, GOLD)
    k = seg(u, 0.1, cue(line, "ten", 0.4) + 0.05)
    xe = x0 + (x1 - x0) * (1.0 / 1.2) * k
    ctx.new_path()
    _rr(ctx, x0 + 10, y - 35, max(10, xe - x0 - 20), 70, 35)
    ctx.set_source_rgba(*PINK, 0.9)
    ctx.fill()
    neon_text(ctx, f"{0.10 * k:.2f}", xe, y + 120, 60, PINK)
    kl = cue(line, "state", 0.85)
    if u > kl - 0.15:
        tag(ctx, "HIGHER THAN THE LIMIT IN EVERY U.S. STATE", W / 2, 820, 34, PINK, seg(u, kl - 0.15, kl))


@scene
def sl_allnighter(ctx, u, t, line):
    """A student at a desk with a towering stack of books; a productivity graph line dives instead of rising."""
    night_bg(ctx, t, grid=False)
    rect_glow(ctx, 200, 640, 700, 30, VIOLET, 10)
    for i in range(7):
        rect_glow(ctx, 260 + (i % 2) * 20, 600 - i * 48, 240, 40, [PINK, CYAN2, LIME, GOLD][i % 4], 6)
    head(ctx, 700, 450, 120, t, tired=0.8, eyes=0.5)
    gx, gy = 1100, 300
    line_glow(ctx, [(gx, gy), (gx, gy + 400), (gx + 650, gy + 400)], SNOW, 3, 0.7, False)
    k = seg(u, 0.25, 0.95)
    pts = []
    for i in range(int(30 * k) + 1):
        q = i / 30
        pts.append((gx + q * 650, gy + 60 + q * 320 + 20 * math.sin(q * 12)))
    if len(pts) > 1:
        line_glow(ctx, pts, PINK, 5)
    line_glow(ctx, [(gx, gy + 300), (gx + 650, gy + 40)], LIME, 3, 0.4 * seg(u, 0.1, 0.25), False)
    tag(ctx, "WHAT STUDENTS EXPECT", gx + 470, gy - 10, 24, LIME, seg(u, 0.1, 0.25))
    ko = cue(line, "opposite", 0.85)
    if u > ko:
        tag(ctx, "REAL RESULT", gx + 500, gy + 450, 28, PINK, seg(u, ko, ko + 0.05))
    tag(ctx, "ALL-NIGHTER", 470, 760, 34, CYAN2, seg(u, 0.05, 0.12))


@scene
def sl_microsleep(ctx, u, t, line):
    """A brainwave line runs along; every few seconds it suddenly flattens to a 'sleep' pattern for a blink."""
    night_bg(ctx, t)
    brain_shape(ctx, 300, 300, 140, t, PINK)
    y = 600
    for i in range(3):
        q = (t * 0.35 + i * 0.33) % 1
        x0 = 200 + i * 560
        slept = 0.45 < q < 0.6 and u > cue(line, "asleep", 0.5) - 0.1
        wave_line(ctx, x0, x0 + 500, y, 40 if not slept else 90, 18 if not slept else 4, t, VIOLET if slept else CYAN2)
        if slept:
            tag(ctx, "ASLEEP!", x0 + 250, y - 130, 30, VIOLET)
    neon_text(ctx, "...", 1000, 330, 120, VIOLET, seg(u, 0.4, 0.5))
    tag(ctx, "A FEW SECONDS AT A TIME", 1150, 860, 32, PINK, seg(u, cue(line, "seconds", 0.6), cue(line, "seconds", 0.6) + 0.06))


@scene
def sl_microsleep_name(ctx, u, t, line):
    """Big open eye in front, behind it the brain's light switch flicks OFF and ON again."""
    night_bg(ctx, t, grid=False)
    ctx.save()
    ctx.translate(700, 460)
    ctx.new_path()
    ctx.move_to(-330, 0)
    ctx.curve_to(-120, -230, 120, -230, 330, 0)
    ctx.curve_to(120, 230, -120, 230, -330, 0)
    ctx.set_source_rgb(*SNOW)
    ctx.fill_preserve()
    glow(ctx, CYAN2, 5)
    circ(ctx, 0, 0, 110, CYAN2, 4, fill=(0.2, 0.5, 0.7))
    ctx.arc(0, 0, 55, 0, 2 * math.pi)
    ctx.set_source_rgb(*NIGHT)
    ctx.fill()
    ctx.restore()
    off = (t % 2.5) < 0.7 and u > cue(line, "switched", 0.7) - 0.05
    rect_glow(ctx, 1350, 330, 220, 320, LIME if not off else VIOLET, 30)
    yk = 400 if not off else 580
    rect_glow(ctx, 1410, yk - 50, 100, 100, LIME if not off else VIOLET, 20, fill=(0.3, 0.3, 0.35))
    neon_text(ctx, "OFF" if off else "ON", 1460, 740, 60, VIOLET if off else LIME)
    km = cue(line, "microsleeps", 0.2)
    neon_text(ctx, "MICROSLEEP", 960, 150, 90 * pop(u, km), PINK)


@scene
def sl_driving(ctx, u, t, line):
    """Top-down road: a car drives with a neon 'brain off' timer for 4 seconds while a football field scrolls past."""
    night_bg(ctx, t, grid=False)
    ctx.new_path()
    ctx.rectangle(0, 360, W, 300)
    ctx.set_source_rgba(0.12, 0.1, 0.16, 1)
    ctx.fill()
    for i in range(14):
        x = (i * 180 - t * 600) % 2520 - 300
        ctx.rectangle(x, 505, 100, 10)
        ctx.set_source_rgba(*GOLD, 0.8)
        ctx.fill()
    kf = cue(line, "football", 0.7)
    p = seg(u, kf - 0.3, kf + 0.1)
    fx = lerp(2000, -300, p)
    for i in range(11):
        line_glow(ctx, [(fx + i * 120, 370), (fx + i * 120, 650)], LIME, 3, 0.8, False)
    rect_glow(ctx, 700, 450, 240, 120, PINK, 30)
    for wx in (750, 890):
        circ(ctx, wx, 445, 20, SNOW, 3)
        circ(ctx, wx, 575, 20, SNOW, 3)
    tag(ctx, "60 MPH", 820, 330, 32, CYAN2)
    off = seg(u, kf - 0.3, kf - 0.25) * (1 - seg(u, kf + 0.1, kf + 0.15))
    if off > 0:
        sec = min(4, max(0, (u - (kf - 0.3)) / 0.4 * 4))
        clock_digital(ctx, 1450, 230, 50, f"{sec:.1f} S", VIOLET, off, "BRAIN OFF")
    if u > kf:
        tag(ctx, "~ A FOOTBALL FIELD", 960, 800, 40, LIME, seg(u, kf, kf + 0.05))


@scene
def sl_mood(ctx, u, t, line):
    """A tiny spilled-milk drop grows into a giant looming monster shape over the grumpy head."""
    night_bg(ctx, t)
    head(ctx, 560, 520, 160, t, tired=0.6, mouth=-1, col=PINK)
    for i in range(4):
        line_glow(ctx, [(460 + i * 60, 300 - (t * 40 + i * 20) % 60), (480 + i * 60, 270 - (t * 40 + i * 20) % 60)], PINK, 4)
    k = seg(u, cue(line, "small", 0.4), cue(line, "huge", 0.85))
    s = lerp(30, 280, k)
    x, y = 1350, 700 - s * 0.6
    ctx.new_path()
    ctx.arc(x, y, s, math.pi, 2 * math.pi)
    for i in range(7):
        ctx.line_to(x + s - i * s / 3, y + s * 0.4 * (1 if i % 2 else 0.7))
    ctx.close_path()
    gfill(ctx, GLASS, 0.9)
    glow(ctx, VIOLET, 4)
    if s > 100:
        for ex in (-0.3, 0.3):
            circ(ctx, x + ex * s, y - s * 0.2, s * 0.08, PINK, 3, fill=(1, 0.36, 0.62))
    tag(ctx, "CRANKY", 560, 790, 34, PINK, seg(u, 0.1, 0.2))


@scene
def sl_body_clock(ctx, u, t, line):
    """Sunrise in the window; inside the head a little 24-hour dial turns to the sun icon and the head perks up."""
    night_bg(ctx, t, top=(0.3, 0.14, 0.28), grid=False)
    moon_window(ctx, 1350, 150, 400, 300, t, day=0.55 + 0.3 * u)
    kc = cue(line, "clock", 0.5)
    perk = seg(u, cue(line, "wind", 0.3), cue(line, "wind", 0.3) + 0.15)
    head(ctx, 700, 520, 220, t, tired=0.7 * (1 - perk), eyes=0.5 + 0.5 * perk, mouth=perk * 0.6)
    k = seg(u, kc - 0.05, kc + 0.05)
    cx, cy = 700, 330
    circ(ctx, cx, cy, 70, GOLD, 3, k)
    for i in range(24):
        a = i * math.pi / 12
        line_glow(ctx, [(cx + 55 * math.cos(a), cy + 55 * math.sin(a)), (cx + 64 * math.cos(a), cy + 64 * math.sin(a))], GOLD, 1.5, k, False)
    a = -math.pi / 2 + u * 2
    line_glow(ctx, [(cx, cy), (cx + 50 * math.cos(a), cy + 50 * math.sin(a))], GOLD, 3, k)
    tag(ctx, "BODY CLOCK: 24 HOURS", 700, 860, 32, GOLD, k)
    tag(ctx, "SECOND WIND!", 1550, 560, 34, LIME, perk)


# ====================================================================== DAY 2
@scene
def sl_day2(ctx, u, t, line):
    """A big neon '36' rolls up on a slot-machine counter; DAY 2 badge stamps in."""
    night_bg(ctx, t)
    v = int(lerp(24, 36, seg(u, 0.05, cue(line, "thirty", 0.6) + 0.1)))
    rect_glow(ctx, 660, 300, 600, 300, CYAN2, 40)
    neon_text(ctx, str(v), 960, 520, 200, CYAN2)
    neon_text(ctx, "HOURS AWAKE", 960, 680, 50, VIOLET)
    neon_text(ctx, "DAY 2", 960, 200, 110 * pop(u, 0.02), PINK)


@scene
def sl_hungry(ctx, u, t, line):
    """Two hormone tanks: GHRELIN (hunger) fills up, LEPTIN (full) drains; a stomach growls between them."""
    night_bg(ctx, t)
    kg = cue(line, "ghrelin", 0.5)
    kl = cue(line, "leptin", 0.75)
    g = lerp(0.35, 0.95, seg(u, kg - 0.05, kg + 0.1))
    l = lerp(0.8, 0.2, seg(u, kl - 0.05, kl + 0.1))
    for x, lab, val, col in ((450, "GHRELIN", g, PINK), (1470, "LEPTIN", l, LIME)):
        rect_glow(ctx, x - 100, 250, 200, 450, col, 30)
        ctx.new_path()
        _rr(ctx, x - 85, 265 + 420 * (1 - val), 170, 420 * val, 20)
        ctx.set_source_rgba(*col, 0.6)
        ctx.fill()
        tag(ctx, lab, x, 780, 34, col)
    tag(ctx, "HUNGER", 450, 190, 26, PINK, seg(u, kg, kg + 0.05))
    tag(ctx, "\"I'M FULL\"", 1470, 190, 26, LIME, seg(u, kl, kl + 0.05))
    sx, sy = 960, 480
    ctx.new_path()
    ctx.move_to(sx - 60, sy - 160)
    ctx.curve_to(sx + 180, sy - 140, sx + 160, sy + 120, sx, sy + 120)
    ctx.curve_to(sx - 120, sy + 120, sx - 160, sy + 30, sx - 80, sy)
    ctx.curve_to(sx - 20, sy - 30, sx - 60, sy - 100, sx - 60, sy - 160)
    gfill(ctx, GLASS, 0.9)
    glow(ctx, GOLD, 4)
    if (t * 2) % 1 < 0.5:
        neon_text(ctx, "GRRR", sx + 20, sy - 200, 44, GOLD)


@scene
def sl_junk_food(ctx, u, t, line):
    """A neon pizza slice, fries and a donut float toward the tired head; a lonely salad bowl gets pushed away."""
    night_bg(ctx, t)
    head(ctx, 420, 500, 150, t, tired=0.6, mouth=0.6)
    items = ("pizza", "fries", "sugar")
    for i, w in enumerate(items):
        k = seg(u, cue(line, w, 0.3 + i * 0.15), cue(line, w, 0.3 + i * 0.15) + 0.06)
        x = lerp(1700, 800 + i * 200, k)
        y = 300 + i * 140 + 10 * math.sin(t * 2 + i)
        if i == 0:
            ctx.new_path(); ctx.move_to(x - 70, y - 60); ctx.line_to(x + 70, y - 60); ctx.line_to(x, y + 80); ctx.close_path()
            gfill(ctx, GLASS, 0.9 * k); glow(ctx, GOLD, 4, k)
            for dx, dy in ((-20, -30), (20, -20), (0, 10)):
                circ(ctx, x + dx, y + dy, 10, PINK, 2, k)
        elif i == 1:
            rect_glow(ctx, x - 50, y - 20, 100, 90, PINK, 10, k)
            for j in range(5):
                line_glow(ctx, [(x - 40 + j * 20, y - 20), (x - 44 + j * 20, y - 80)], GOLD, 5, k, False)
        else:
            circ(ctx, x, y, 55, PINK, 4, k)
            circ(ctx, x, y, 18, VIOLET, 3, k, fill=NIGHT)
    ks = cue(line, "salads", 0.9)
    if u > ks - 0.1:
        k = seg(u, ks - 0.1, ks)
        x = 1500 + 300 * seg(u, ks, 1)
        ctx.new_path(); ctx.arc(x, 780, 90, 0, math.pi); ctx.close_path()
        gfill(ctx, GLASS, 0.9 * k); glow(ctx, LIME, 3, k)
        tag(ctx, "NOPE", x, 680, 28, LIME, k)


@scene
def sl_immune(ctx, u, t, line):
    """Neon defender cells patrol in formation; as the line runs they dim, slow down and drift apart."""
    night_bg(ctx, t, grid=False)
    k = seg(u, 0.2, 0.95)
    for i in range(9):
        a = i * 2 * math.pi / 9 + t * (0.5 - 0.4 * k)
        rr = 260 + 120 * k * math.sin(i * 1.7)
        x, y = 960 + rr * math.cos(a), 470 + rr * 0.6 * math.sin(a)
        circ(ctx, x, y, 44, CYAN2, 3, 1 - 0.6 * k)
        for ex in (-12, 12):
            circ(ctx, x + ex, y - 6, 6, SNOW, 2, 1 - 0.6 * k, fill=SNOW)
    shield(ctx, 960, 470, 130, 1 - k)
    tag(ctx, "IMMUNE SYSTEM", 960, 140, 40, CYAN2, seg(u, cue(line, "immune", 0.5), cue(line, "immune", 0.5) + 0.06))
    tag(ctx, "WEAKER", 960, 820, 36, PINK, seg(u, cue(line, "weaker", 0.85) - 0.05, cue(line, "weaker", 0.85)))


@scene
def sl_cold_study(ctx, u, t, line):
    """Two groups of neon figures: a nose-spray puff of viruses; four times more sneezing figures on the short-sleep side."""
    night_bg(ctx, t)
    ks = cue(line, "sprayed", 0.75)
    for side, (lab, sick, col) in enumerate((("6 HOURS OR LESS", 8, PINK), ("MORE THAN 7 HOURS", 2, LIME))):
        cx = 520 + side * 880
        tag(ctx, lab, cx, 200, 32, col)
        for i in range(10):
            x = cx - 300 + (i % 5) * 150
            y = 470 + (i // 5) * 260
            ill = i < sick and u > ks
            person_sil(ctx, x, y, 80, GOLD if ill else col, 1, t, lean=0.1 * math.sin(t * 8) if ill else 0)
            if ill:
                virus(ctx, x + 40, y - 170, 14, t, LIME, seg(u, ks, ks + 0.05))
    kf = cue(line, "four", 0.4)
    neon_text(ctx, "~4x MORE COLDS", 960, 850, 54, PINK, seg(u, kf, kf + 0.06))


@scene
def sl_clumsy(ctx, u, t, line):
    """A phone slips out of a neon hand and tumbles; the hand and the brain are linked by a flickering, broken wire."""
    night_bg(ctx, t)
    brain_shape(ctx, 400, 300, 130, t, PINK)
    hx, hy = 1100, 400
    ctx.new_path()
    ctx.move_to(hx - 160, hy + 40)
    ctx.curve_to(hx - 60, hy - 40, hx + 60, hy - 40, hx + 120, hy)
    for i in range(4):
        ctx.line_to(hx + 160, hy - 60 + i * 30)
        ctx.line_to(hx + 120, hy - 40 + i * 30)
    ctx.line_to(hx + 60, hy + 60)
    ctx.line_to(hx - 160, hy + 90)
    gfill(ctx, GLASS, 0.9)
    glow(ctx, SKIN, 3)
    fl = 1.0 if (t * 6) % 1 > 0.35 else 0.15
    line_glow(ctx, [(500, 330), (700, 360), (760, 330)], CYAN2, 4, fl)
    line_glow(ctx, [(800, 360), (900, 380), (940, 400)], CYAN2, 4, fl * 0.5)
    kp = cue(line, "phone", 0.6)
    p = seg(u, kp - 0.05, kp + 0.25)
    px, py = hx + 40 + p * 120, hy - 20 + p * p * 450
    ctx.save()
    ctx.translate(px, py)
    ctx.rotate(p * 4)
    rect_glow(ctx, -40, -75, 80, 150, CYAN2, 14)
    ctx.restore()
    if p >= 1:
        neon_text(ctx, "CRACK!", px, 850, 50, PINK)
    tag(ctx, "BRAIN + HANDS: NOT A TEAM", 960, 160, 34, PINK, seg(u, cue(line, "team", 0.85) - 0.05, cue(line, "team", 0.85)))


@scene
def sl_distort(ctx, u, t, line):
    """A neon room whose walls wobble like jelly, the floor rolls in waves, a face on a picture frame stretches."""
    night_bg(ctx, t, grid=False)
    k = seg(u, 0.1, 0.5)
    ctx.new_path()
    for i in range(41):
        q = i / 40
        x = 200 + q * 1520
        ctx.line_to(x, 160 + 30 * k * math.sin(q * 8 + t * 3))
    glow(ctx, VIOLET, 4)
    for xw in (200, 1720):
        pts = [(xw + 30 * k * math.sin(j * 0.6 + t * 3), 160 + j * 30) for j in range(21)]
        line_glow(ctx, pts, VIOLET, 4)
    kf = cue(line, "floor", 0.45)
    kk = seg(u, kf - 0.05, kf + 0.1)
    for r in range(5):
        pts = [(200 + q * 76, 760 + r * 28 + 30 * kk * math.sin(q * 0.5 + t * 4 + r)) for q in range(21)]
        line_glow(ctx, pts, CYAN2, 3, 0.8, False)
    kfc = cue(line, "faces", 0.8)
    s = seg(u, kfc - 0.05, kfc + 0.1)
    ctx.save()
    ctx.translate(960, 420)
    ctx.scale(1 + 0.35 * s * math.sin(t * 3), 1 - 0.25 * s * math.sin(t * 3))
    rect_glow(ctx, -160, -180, 320, 360, GOLD, 10)
    head(ctx, 0, 0, 110, t, col=PINK)
    ctx.restore()
    tag(ctx, "WOBBLE", 400, 300, 30, VIOLET, k)


@scene
def sl_time_blur(ctx, u, t, line):
    """A melting neon clock whose hands spin randomly; two labels '10 MIN?' and '2 HOURS?' swap back and forth."""
    night_bg(ctx, t)
    cx, cy = 960, 450
    ctx.new_path()
    for i in range(61):
        a = i / 60 * 2 * math.pi
        drip = 60 * max(0, math.sin(a)) ** 6 * seg(u, 0.1, 0.6)
        r = 240 + drip
        (ctx.move_to if i == 0 else ctx.line_to)(cx + r * math.cos(a), cy + r * math.sin(a) * (1 + 0.2 * max(0, math.sin(a)) * u))
    ctx.close_path()
    gfill(ctx, GLASS, 0.9)
    glow(ctx, GOLD, 5)
    for L, sp in ((150, 2.3), (200, -5.1)):
        a = t * sp + math.sin(t * 1.7) * 2
        line_glow(ctx, [(cx, cy), (cx + L * math.cos(a), cy + L * math.sin(a))], PINK, 6)
    which = int(t * 1.2) % 2
    tag(ctx, "10 MINUTES?", 420, 300, 40, CYAN2, 1 if which == 0 else 0.3)
    tag(ctx, "2 HOURS?", 1500, 620, 40, LIME, 1 if which == 1 else 0.3)


# ====================================================================== DAY 3
@scene
def sl_day3(ctx, u, t, line):
    """The 72-hour counter glitches with RGB-split neon; DAY 3 badge shakes."""
    night_bg(ctx, t)
    v = int(lerp(36, 72, seg(u, 0.05, cue(line, "seventy", 0.4) + 0.1)))
    g = 8 * math.sin(t * 40) * seg(u, 0.4, 0.5)
    neon_text(ctx, str(v), 960 - g, 540, 240, PINK, 0.6)
    neon_text(ctx, str(v), 960 + g, 540, 240, CYAN2, 0.6)
    neon_text(ctx, "HOURS AWAKE", 960, 680, 50, VIOLET)
    shake = 6 * math.sin(t * 30)
    neon_text(ctx, "DAY 3", 960 + shake, 220, 110 * pop(u, 0.02), LIME)
    kw = cue(line, "weird", 0.85)
    if u > kw:
        tag(ctx, "THINGS GET WEIRD", 960, 820, 40, LIME, seg(u, kw, kw + 0.05))


@scene
def sl_hallucinate(ctx, u, t, line):
    """A stack of glowing research papers; three sense icons — eye, ear, hand — light up one after another."""
    night_bg(ctx, t)
    for i in range(4):
        rect_glow(ctx, 160 + i * 18, 220 - i * 18, 300, 400, VIOLET, 12)
    for j in range(6):
        line_glow(ctx, [(240, 300 + j * 50), (480, 300 + j * 50)], SNOW, 2, 0.5, False)
    tag(ctx, "REVIEW OF 21 STUDIES", 330, 700, 28, VIOLET, seg(u, cue(line, "review", 0.1), cue(line, "review", 0.1) + 0.06))
    for i, (w, lab, col) in enumerate((("sight", "SIGHT", CYAN2), ("sound", "SOUND", PINK), ("touch", "TOUCH", LIME))):
        k = seg(u, cue(line, w, 0.6 + i * 0.1), cue(line, w, 0.6 + i * 0.1) + 0.05)
        x = 900 + i * 330
        circ(ctx, x, 420, 120, col, 4, k)
        if i == 0:
            ctx.new_path(); ctx.move_to(x - 70, 420); ctx.curve_to(x - 20, 370, x + 20, 370, x + 70, 420)
            ctx.curve_to(x + 20, 470, x - 20, 470, x - 70, 420); glow(ctx, col, 3, k)
            circ(ctx, x, 420, 18, col, 2, k)
        elif i == 1:
            ctx.new_path(); ctx.arc(x, 410, 50, math.pi * 1.1, math.pi * 2.3); glow(ctx, col, 4, k)
            ctx.new_path(); ctx.arc(x, 410, 22, math.pi * 1.1, math.pi * 2.1); glow(ctx, col, 3, k)
        else:
            for f in range(4):
                line_glow(ctx, [(x - 45 + f * 30, 450), (x - 45 + f * 30, 360)], col, 6, k)
        tag(ctx, lab, x, 600, 32, col, k)
    neon_text(ctx, "HALLUCINATIONS", 1230, 200, 70, PINK, seg(u, cue(line, "hallucinations", 0.5), cue(line, "hallucinations", 0.5) + 0.06))


@scene
def sl_see_things(ctx, u, t, line):
    """Dark hallway: a shadow figure that isn't there, floating speech bubbles saying nothing, neon bugs on an arm."""
    night_bg(ctx, t, top=(0.06, 0.02, 0.1), grid=False)
    line_glow(ctx, [(160, 880), (560, 560), (1360, 560), (1760, 880)], VIOLET, 3, 0.7, False)
    line_glow(ctx, [(560, 560), (560, 140)], VIOLET, 3, 0.7, False)
    line_glow(ctx, [(1360, 560), (1360, 140)], VIOLET, 3, 0.7, False)
    rect_glow(ctx, 860, 300, 200, 260, VIOLET, 8, 0.6)
    ks = cue(line, "seeing", 0.15)
    k1 = seg(u, ks, ks + 0.08)
    fl = 0.5 + 0.5 * math.sin(t * 5)
    ctx.new_path()
    ctx.arc(420, 300, 60, 0, 2 * math.pi)
    ctx.move_to(340, 700); ctx.curve_to(340, 420, 500, 420, 500, 700); ctx.close_path()
    ctx.set_source_rgba(0.02, 0, 0.05, 0.9 * k1)
    ctx.fill_preserve()
    glow(ctx, VIOLET, 3, k1 * fl)
    kh = cue(line, "hearing", 0.45)
    k2 = seg(u, kh, kh + 0.08)
    for i in range(3):
        x, y = 860 + i * 160, 280 + 50 * math.sin(t * 2 + i)
        ctx.new_path()
        ctx.arc(x, y, 60, 0, 2 * math.pi)
        gfill(ctx, GLASS, 0.8 * k2)
        glow(ctx, PINK, 3, k2)
        neon_text(ctx, "...", x, y + 12, 40, PINK, k2)
    kf = cue(line, "bugs", 0.75)
    k3 = seg(u, kf, kf + 0.08)
    ctx.new_path()
    _rr(ctx, 1150, 560, 650, 120, 60)
    gfill(ctx, GLASS, 0.9 * k3)
    glow(ctx, SKIN, 3, k3)
    for i in range(6):
        bx = 1200 + ((t * 80 + i * 110) % 560)
        by = 600 + 20 * math.sin(t * 6 + i)
        circ(ctx, bx, by, 10, LIME, 2, k3, fill=LIME)
        for s in (-1, 1):
            line_glow(ctx, [(bx - 8, by + s * 6), (bx - 22, by + s * 16)], LIME, 2, k3, False)
    tag(ctx, "NOT REALLY THERE", 960, 830, 36, PINK, seg(u, 0.85, 0.95))


@scene
def sl_emotion(ctx, u, t, line):
    """A mood dial whips from a laughing face to an anxious face to an angry face, faster and faster."""
    night_bg(ctx, t)
    cx, cy = 960, 520
    ctx.new_path()
    ctx.arc(cx, cy, 320, math.pi, 2 * math.pi)
    glow(ctx, VIOLET, 5)
    faces = (("laughing", LIME, 0.6), ("anxious", CYAN2, -0.2), ("angry", PINK, -1))
    for i, (w, col, m) in enumerate(faces):
        a = math.pi + math.pi * (i + 0.5) / 3
        head(ctx, cx + 420 * math.cos(a), cy + 420 * math.sin(a) + 40, 80, t + i, mouth=m, col=col,
             alpha=0.4 + 0.6 * seg(u, cue(line, w, 0.3 + i * 0.2), cue(line, w, 0.3 + i * 0.2) + 0.05))
    a = math.pi + math.pi * (0.5 + 0.5 * math.sin(t * (2 + 6 * u)))
    line_glow(ctx, [(cx, cy), (cx + 280 * math.cos(a), cy + 280 * math.sin(a))], GOLD, 7)
    circ(ctx, cx, cy, 24, GOLD, 3)
    tag(ctx, "EMOTIONS GO WILD", cx, cy + 150, 38, GOLD, seg(u, 0.05, 0.12))


@scene
def sl_trash_brain(ctx, u, t, line):
    """A sleeping brain wears a tiny night-cap; little neon cleaning bubbles sweep across it at night."""
    night_bg(ctx, t, grid=False)
    moon_window(ctx, 1450, 120, 320, 240, t)
    brain_shape(ctx, 860, 500, 260, t, PINK)
    ctx.new_path()
    ctx.move_to(720, 260); ctx.curve_to(820, 120, 960, 150, 1050, 230); ctx.close_path()
    gfill(ctx, GLASS, 0.9); glow(ctx, VIOLET, 4)
    circ(ctx, 1060, 230, 18, SNOW, 3, fill=SNOW)
    kc = cue(line, "cleaning", 0.6)
    k = seg(u, kc - 0.1, kc + 0.05)
    for i in range(12):
        q = (t * 0.25 + i / 12) % 1
        x = 520 + q * 700
        y = 420 + 140 * math.sin(i * 1.3) + 20 * math.sin(t * 3 + i)
        circ(ctx, x, y, 16 + 6 * math.sin(i), CYAN2, 2, k)
    tag(ctx, "NIGHT CLEANING CREW", 860, 840, 36, CYAN2, k)
    zzz(ctx, 1150, 330, t)


@scene
def sl_glymphatic(ctx, u, t, line):
    """A neon dishwasher whose door shows brain cells inside; blue fluid swirls when the moon is up, stops at day."""
    night_bg(ctx, t)
    rect_glow(ctx, 560, 220, 600, 560, CYAN2, 30)
    rect_glow(ctx, 610, 280, 500, 380, CYAN2, 20)
    for i in range(5):
        neuron(ctx, 680 + i * 90, 470 + 30 * math.sin(i * 2), 16, t, PINK, 1, seed=i, arms=5)
    k = seg(u, cue(line, "sleep", 0.5) - 0.05, cue(line, "sleep", 0.5) + 0.1)
    for i in range(14):
        a = t * 3 + i * 0.45
        x, y = 860 + 200 * math.cos(a) * (0.4 + 0.6 * (i % 3) / 2), 470 + 150 * math.sin(a) * 0.8
        ctx.set_source_rgba(*CYAN2, 0.5 * k)
        ctx.arc(x, y, 12, 0, 2 * math.pi)
        ctx.fill()
    for i in range(3):
        circ(ctx, 650 + i * 60, 720, 12, LIME if k > 0.5 else VIOLET, 2)
    kg = cue(line, "glymphatic", 0.3)
    neon_text(ctx, "GLYMPHATIC SYSTEM", 860, 150, 64, CYAN2, seg(u, kg, kg + 0.06))
    km = cue(line, "mice", 0.45)
    if u > km - 0.05:
        k2 = seg(u, km - 0.05, km + 0.03)
        ctx.new_path()
        ctx.save(); ctx.translate(1500, 560); ctx.scale(1.4, 1); ctx.arc(0, 0, 70, 0, 2 * math.pi); ctx.restore()
        gfill(ctx, GLASS, 0.9 * k2); glow(ctx, SNOW, 3, k2)
        for ex in (-50, 50):
            circ(ctx, 1500 + ex, 480, 30, SNOW, 3, k2)
        line_glow(ctx, [(1600, 580), (1700, 620), (1760, 580)], SNOW, 3, k2, False)
        zzz(ctx, 1520, 470, t, VIOLET, k2, 28)
        tag(ctx, "STUDIES IN MICE", 1500, 700, 28, SNOW, k2)


@scene
def sl_amyloid(ctx, u, t, line):
    """Sticky neon 'gum' blobs labelled beta amyloid get scrubbed off a neuron and flushed down a drain."""
    night_bg(ctx, t, grid=False)
    neuron(ctx, 700, 450, 70, t, CYAN2, 1, seed=4, arms=7)
    k = seg(u, 0.5, 0.97)
    rnd = random.Random(1)
    for i in range(8):
        a = rnd.uniform(0, 2 * math.pi)
        r0 = rnd.uniform(90, 180)
        x0, y0 = 700 + r0 * math.cos(a), 450 + r0 * math.sin(a)
        q = max(0, min(1, k * 1.5 - i * 0.07))
        x, y = lerp(x0, 1400, q), lerp(y0, 760, q)
        ctx.new_path()
        for j in range(10):
            aa = j / 10 * 2 * math.pi
            rr = 22 * (1 + 0.25 * math.sin(aa * 3 + i))
            (ctx.move_to if j == 0 else ctx.line_to)(x + rr * math.cos(aa), y + rr * math.sin(aa))
        ctx.close_path()
        gfill(ctx, (0.35, 0.3, 0.1), 0.9 * (1 - q * 0.8))
        glow(ctx, GOLD, 2.5, 1 - q * 0.8, core=False)
    ctx.new_path()
    ctx.save(); ctx.translate(1400, 780); ctx.scale(2.2, 0.5); ctx.arc(0, 0, 60, 0, 2 * math.pi); ctx.restore()
    gfill(ctx, NIGHT, 1); glow(ctx, CYAN2, 3)
    kb = cue(line, "beta", 0.45)
    tag(ctx, "BETA AMYLOID", 700, 180, 40, GOLD, seg(u, kb, kb + 0.06))
    ka = cue(line, "alzheimer", 0.85)
    tag(ctx, "LINKED TO ALZHEIMER'S", 1300, 300, 34, PINK, seg(u, ka - 0.05, ka + 0.03))


@scene
def sl_waste_pile(ctx, u, t, line):
    """The dishwasher stays dark with a big OFF; gold waste blobs pile higher and higher around a dim brain."""
    night_bg(ctx, t)
    brain_shape(ctx, 960, 430, 220, t, VIOLET, 1, pulse=False)
    k = seg(u, 0.05, 0.95)
    rnd = random.Random(7)
    n = int(70 * k)
    for i in range(n):
        x = 960 + rnd.uniform(-480, 480) * (0.5 + 0.5 * rnd.random())
        y = 760 - (i // 14) * 40 - rnd.uniform(0, 20)
        circ(ctx, x, y, 22, GOLD, 2, 0.9, fill=(0.35, 0.3, 0.1))
    rect_glow(ctx, 1500, 200, 280, 220, VIOLET, 20, 0.6)
    neon_text(ctx, "OFF", 1640, 340, 70, PINK, 0.6 + 0.4 * ((t * 2) % 1 > 0.5))
    tag(ctx, "WASTE PILES UP", 960, 160, 38, GOLD, seg(u, cue(line, "piling", 0.7), cue(line, "piling", 0.7) + 0.06))


@scene
def sl_memory(ctx, u, t, line):
    """A neon filing cabinet: during 'sleep' memory cards file into drawers; without it the cards slip and fade away."""
    night_bg(ctx, t)
    rect_glow(ctx, 1200, 250, 360, 560, CYAN2, 20)
    for j in range(3):
        rect_glow(ctx, 1230, 280 + j * 175, 300, 150, CYAN2, 12)
        line_glow(ctx, [(1340, 355 + j * 175), (1420, 355 + j * 175)], CYAN2, 5)
    tag(ctx, "LONG-TERM STORAGE", 1380, 870, 30, CYAN2, seg(u, cue(line, "storage", 0.5), cue(line, "storage", 0.5) + 0.06))
    kw = cue(line, "without", 0.7)
    for i in range(6):
        q = (u * 2 + i / 6) % 1
        if u < kw:
            x, y = lerp(300, 1300, q), lerp(400, 360 + (i % 3) * 175, q)
            a = 1
        else:
            x, y = 600 + i * 60 + q * 120, 400 + q * 500
            a = 1 - q
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(0 if u < kw else q * 2)
        rect_glow(ctx, -60, -40, 120, 80, [PINK, LIME, GOLD][i % 3], 8, a)
        ctx.restore()
    head(ctx, 350, 450, 140, t, tired=0.7 if u > kw else 0.2)
    tag(ctx, "TODAY'S MEMORIES", 350, 220, 30, PINK, seg(u, 0.1, 0.2))


@scene
def sl_mid_sub(ctx, u, t, line):
    """A person sits up in bed sipping cocoa, gives a thumbs-up; then a neon 'just kidding' sign and he dives under the blanket."""
    night_bg(ctx, t, grid=False)
    moon_window(ctx, 1400, 140, 320, 240, t)
    bed(ctx, 760, 720, 360)
    kk = cue(line, "kidding", 0.8)
    down = seg(u, kk, kk + 0.1)
    human(ctx, 560, 560 + 80 * down, 75, t, rot=-0.2 + 1.2 * down, wave=seg(u, 0.2, 0.35) * (1 - down), sleepy=down)
    ctx.new_path()
    ctx.move_to(480, 640 - 60 * down)
    ctx.curve_to(700, 590, 950, 590, 1110, 640)
    ctx.line_to(1110, 670)
    ctx.line_to(480, 670)
    ctx.close_path()
    gfill(ctx, (0.25, 0.15, 0.4), 0.95)
    glow(ctx, VIOLET, 3)
    if u > kk:
        tag(ctx, "JUST KIDDING: PLEASE SLEEP", 1300, 480, 34, LIME, seg(u, kk, kk + 0.05))
        zzz(ctx, 620, 520, t)


# ====================================================================== DAYS 4-7
@scene
def sl_day4(ctx, u, t, line):
    """Four, five, six, seven: neon day tiles slam down like dominoes; a warning triangle flashes."""
    night_bg(ctx, t)
    for i in range(4):
        k = seg(u, i * 0.07, 0.06 + i * 0.07) if i else 1.0
        x = 420 + i * 360
        ctx.save()
        ctx.translate(x, 500)
        ctx.rotate((1 - k) * -1.2)
        rect_glow(ctx, -130, -170, 260, 340, [CYAN2, VIOLET, PINK, LIME][i], 20, k)
        neon_text(ctx, f"DAY {i + 4}", 0, 20, 56, [CYAN2, VIOLET, PINK, LIME][i], k)
        ctx.restore()
    kd = cue(line, "delusions", 0.85)
    if u > kd - 0.1:
        k = seg(u, kd - 0.1, kd)
        ctx.new_path()
        ctx.move_to(960, 760); ctx.line_to(1040, 900); ctx.line_to(880, 900); ctx.close_path()
        gfill(ctx, GLASS, 0.9 * k); glow(ctx, GOLD, 4, k * (0.6 + 0.4 * math.sin(t * 8)))
        neon_text(ctx, "!", 960, 885, 80, GOLD, k)


@scene
def sl_delusion(ctx, u, t, line):
    """Paranoid view: the head peeks around a corner, neon figures whisper in a huddle with red glowing eyes."""
    night_bg(ctx, t, grid=False)
    rect_glow(ctx, 120, 150, 120, 700, VIOLET, 6)
    head(ctx, 330, 470, 120, t, tired=0.8, look=-1, col=CYAN2)
    kp = cue(line, "plotting", 0.8)
    for i in range(4):
        x = 1100 + i * 140
        person_sil(ctx, x, 720, 120, VIOLET, 1, t, lean=(-0.2 if i < 2 else 0.2))
        if u > kp - 0.1:
            for ex in (-8, 8):
                ctx.arc(x + ex, 720 - 186, 5, 0, 2 * math.pi)
                ctx.set_source_rgba(1, 0.2, 0.3, seg(u, kp - 0.1, kp))
                ctx.fill()
    kb = cue(line, "belief", 0.3)
    tag(ctx, "DELUSION = A STRONG FALSE BELIEF", 960, 160, 36, PINK, seg(u, kb, kb + 0.06))
    for i in range(3):
        neon_text(ctx, "psst", 1200 + i * 120, 380 - 20 * math.sin(t * 3 + i), 30, VIOLET, seg(u, kp - 0.15, kp))


@scene
def sl_psychosis(ctx, u, t, line):
    """A hospital-style monitor: a brain scan glows red in patches next to an EMERGENCY light that spins."""
    night_bg(ctx, t)
    rect_glow(ctx, 300, 200, 820, 560, CYAN2, 24)
    brain_shape(ctx, 710, 470, 220, t, CYAN2)
    k = seg(u, 0.2, 0.8)
    rnd = random.Random(2)
    for i in range(int(8 * k)):
        x, y = 710 + rnd.uniform(-200, 200), 470 + rnd.uniform(-120, 120)
        ctx.set_source_rgba(1, 0.25, 0.35, 0.35 + 0.2 * math.sin(t * 4 + i))
        ctx.arc(x, y, 40, 0, 2 * math.pi)
        ctx.fill()
    a = t * 5
    ctx.new_path()
    ctx.arc(1450, 380, 90, 0, 2 * math.pi)
    gfill(ctx, (0.4, 0.05, 0.1), 0.9)
    glow(ctx, PINK, 4)
    ctx.move_to(1450, 380)
    ctx.arc(1450, 380, 300, a, a + 0.5)
    ctx.close_path()
    ctx.set_source_rgba(1, 0.3, 0.4, 0.2)
    ctx.fill()
    kp = cue(line, "psychosis", 0.85)
    neon_text(ctx, "PSYCHOSIS", 1450, 640, 70, PINK, seg(u, kp - 0.05, kp + 0.03))


@scene
def sl_body_temp(ctx, u, t, line):
    """A whiteboard with '7 + 5 = ?' — the head stares, the answer digits keep morphing; a slow-loading bar crawls."""
    night_bg(ctx, t)
    rect_glow(ctx, 260, 180, 1000, 480, SNOW, 20, 0.9)
    neon_text(ctx, "7 + 5 = ", 640, 460, 140, CYAN2)
    digits = "?93146"
    neon_text(ctx, digits[int(t * 3) % len(digits)], 1010, 460, 140, PINK)
    rect_glow(ctx, 360, 720, 800, 60, VIOLET, 30)
    ctx.new_path()
    _rr(ctx, 370, 730, 780 * (0.1 + 0.5 * u), 40, 20)
    ctx.set_source_rgba(*VIOLET, 0.8)
    ctx.fill()
    tag(ctx, "THINKING...", 760, 830, 28, VIOLET)
    head(ctx, 1550 + 25 * math.sin(t * 1.2), 470 + 10 * math.sin(t * 2.1), 170, t, tired=0.9, eyes=0.6, look=math.sin(t))
    for i in range(3):
        q = (t * 0.5 + i / 3) % 1
        neon_text(ctx, "?", 1450 + i * 100, 260 - q * 120, 50, VIOLET, 1 - q)


@scene
def sl_good_news(ctx, u, t, line):
    """Sunrise after a long night: the head lies on a pillow, the red symptom icons dissolve into sparkles."""
    night_bg(ctx, t, top=(0.25, 0.12, 0.3), grid=False)
    kn = cue(line, "normal", 0.75)
    k = seg(u, kn - 0.15, 1)
    moon_window(ctx, 1450, 150, 320, 240, t, day=0.4 + 0.5 * k)
    bed(ctx, 760, 740, 380)
    head(ctx, 520, 620, 90, t, eyes=0.05 + 0.5 * seg(u, 0.85, 1), mouth=0.6)
    zzz(ctx, 580, 520, t, VIOLET, 1 - seg(u, 0.85, 1))
    icons = [(1100, 300, PINK), (1250, 420, VIOLET), (950, 420, GOLD)]
    for i, (x, y, col) in enumerate(icons):
        a = 1 - seg(u, kn - 0.1 + i * 0.03, kn + i * 0.03)
        ctx.new_path()
        ctx.move_to(x, y - 50); ctx.line_to(x + 50, y + 40); ctx.line_to(x - 50, y + 40); ctx.close_path()
        gfill(ctx, GLASS, 0.9 * a)
        glow(ctx, col, 3, a)
        if a < 1:
            for j in range(6):
                ang = j * math.pi / 3 + t
                ctx.set_source_rgba(*LIME, (1 - a) * (0.5 + 0.5 * math.sin(t * 5 + j)))
                ctx.arc(x + 60 * (1 - a) * math.cos(ang), y + 60 * (1 - a) * math.sin(ang), 5, 0, 2 * math.pi)
                ctx.fill()
    tag(ctx, "GOOD NEWS", 960, 160, 44, LIME, seg(u, 0.03, 0.1))


# ====================================================================== RANDY GARDNER
@scene
def sl_randy_intro(ctx, u, t, line):
    """A neon 'file photo' frame flips around revealing a 1960s teen silhouette with a crew cut and the name card."""
    night_bg(ctx, t)
    kr = cue(line, "randy", 0.6)
    flip = seg(u, kr - 0.15, kr)
    ctx.save()
    ctx.translate(960, 450)
    ctx.scale(max(0.02, abs(math.cos(flip * math.pi))) if flip < 0.5 else max(0.02, abs(math.cos(flip * math.pi))), 1)
    rect_glow(ctx, -260, -300, 520, 600, GOLD, 16)
    if flip >= 0.5:
        circ(ctx, 0, -80, 110, CYAN2, 4)
        rect_glow(ctx, -70, -195, 140, 30, CYAN2, 10)
        ctx.new_path(); ctx.move_to(-200, 260); ctx.curve_to(-180, 60, 180, 60, 200, 260); gfill(ctx, GLASS, 0.9); glow(ctx, CYAN2, 4)
    else:
        neon_text(ctx, "?", 0, 60, 220, GOLD)
    ctx.restore()
    if flip >= 1:
        tag(ctx, "RANDY GARDNER", 960, 830, 44, GOLD)
    neon_text(ctx, "FOR REAL?", 960, 120, 60, PINK, seg(u, 0.05, 0.15))


@scene
def sl_randy_fair(ctx, u, t, line):
    """1964 San Diego: a palm-tree skyline in neon, a high school with a 'SCIENCE FAIR' banner and a trophy."""
    night_bg(ctx, t, top=(0.25, 0.08, 0.25))
    ky = cue(line, "nineteen", 0.1)
    neon_text(ctx, "1964", 300, 200, 100, GOLD, seg(u, ky, ky + 0.06))
    for i in range(3):
        px = 220 + i * 140
        line_glow(ctx, [(px, 760), (px + 10, 520)], LIME, 5, 1, False)
        for a in range(5):
            ang = -math.pi / 2 + (a - 2) * 0.55
            line_glow(ctx, [(px + 10, 520), (px + 10 + 70 * math.cos(ang), 520 + 70 * math.sin(ang) + 30)], LIME, 4, 1, False)
    rect_glow(ctx, 760, 420, 760, 340, CYAN2, 10)
    ctx.new_path(); ctx.move_to(720, 420); ctx.line_to(1140, 280); ctx.line_to(1560, 420); glow(ctx, CYAN2, 4)
    for i in range(5):
        rect_glow(ctx, 810 + i * 140, 500, 80, 100, GOLD, 6)
    ks = cue(line, "san", 0.5)
    tag(ctx, "SAN DIEGO", 1140, 220, 34, PINK, seg(u, ks, ks + 0.06))
    kf = cue(line, "fair", 0.85)
    if u > kf - 0.1:
        rect_glow(ctx, 860, 640, 560, 90, PINK, 10, seg(u, kf - 0.1, kf))
        neon_text(ctx, "SCIENCE FAIR", 1140, 705, 52, PINK, seg(u, kf - 0.1, kf))
    tag(ctx, "AGE 17", 300, 330, 32, CYAN2, seg(u, cue(line, "seventeen", 0.3), cue(line, "seventeen", 0.3) + 0.06))


@scene
def sl_randy_plan(ctx, u, t, line):
    """A notebook page with a lightbulb lighting up and a hand-drawn plan: 'STAY AWAKE -> WORLD RECORD'."""
    night_bg(ctx, t, grid=False)
    rect_glow(ctx, 360, 160, 1000, 640, SNOW, 16, 0.9, fill=(0.12, 0.1, 0.18))
    for j in range(9):
        line_glow(ctx, [(420, 230 + j * 62), (1300, 230 + j * 62)], CYAN2, 1.5, 0.3, False)
    kb = cue(line, "idea", 0.3)
    k = seg(u, kb - 0.05, kb + 0.05)
    circ(ctx, 1560, 350, 110, GOLD, 4 + 3 * k, 0.4 + 0.6 * k)
    rect_glow(ctx, 1520, 460, 80, 70, GOLD, 10, 0.4 + 0.6 * k)
    neon_text(ctx, "STAY AWAKE", 720, 420, 70, CYAN2, seg(u, 0.35, 0.45))
    line_glow(ctx, [(720, 470), (900, 600)], PINK, 4, seg(u, 0.45, 0.5))
    neon_text(ctx, "WORLD RECORD!", 1010, 680, 70, PINK, seg(u, cue(line, "record", 0.6) - 0.05, cue(line, "record", 0.6) + 0.03))


@scene
def sl_dement(ctx, u, t, line):
    """A car drives down the coast from 'STANFORD' to 'SAN DIEGO' on a neon map line; a scientist with a clipboard steps out."""
    night_bg(ctx, t)
    pts = [(420, 200), (520, 330), (640, 470), (760, 600), (900, 720)]
    line_glow(ctx, pts, VIOLET, 4, 0.8)
    tag(ctx, "STANFORD", 420, 150, 30, CYAN2, seg(u, cue(line, "stanford", 0.25), cue(line, "stanford", 0.25) + 0.06))
    tag(ctx, "SAN DIEGO", 900, 790, 30, PINK)
    p = seg(u, 0.15, 0.6)
    i = min(3, int(p * 4))
    q = p * 4 - i
    cx = lerp(pts[i][0], pts[min(4, i + 1)][0], q)
    cy = lerp(pts[i][1], pts[min(4, i + 1)][1], q)
    rect_glow(ctx, cx - 40, cy - 22, 80, 44, GOLD, 10)
    kd = cue(line, "dement", 0.4)
    if u > kd:
        k = seg(u, kd, kd + 0.06)
        person_sil(ctx, 1400, 720, 160, SNOW, k, t)
        rect_glow(ctx, 1460, 520, 70, 100, CYAN2, 6, k)
        tag(ctx, "DR. WILLIAM DEMENT", 1400, 300, 34, SNOW, k)
        tag(ctx, "SLEEP SCIENTIST", 1400, 370, 26, CYAN2, k)


@scene
def sl_randy_friends(ctx, u, t, line):
    """Two neon friends take turns in a 'watch tower' spotlight beam aimed at Randy, day/night icons flipping above."""
    night_bg(ctx, t, grid=False)
    person_sil(ctx, 960, 760, 150, CYAN2, 1, t)
    tag(ctx, "RANDY", 960, 840, 28, CYAN2)
    who = int(t * 0.6) % 2
    for i, (x, name) in enumerate(((400, "BRUCE"), (1520, "JOE"))):
        on = i == who
        person_sil(ctx, x, 760, 140, LIME if i == 0 else GOLD, 1 if on else 0.4, t)
        tag(ctx, name, x, 840, 28, LIME if i == 0 else GOLD, seg(u, cue(line, name.lower(), 0.2), cue(line, name.lower(), 0.2) + 0.06))
        if on:
            ctx.new_path()
            ctx.move_to(x, 520)
            ctx.line_to(960 - 120, 560)
            ctx.line_to(960 + 120, 560)
            ctx.close_path()
            ctx.set_source_rgba(*(LIME if i == 0 else GOLD), 0.15)
            ctx.fill()
    ox = lerp(600, 1320, u)
    oy = 220 - 60 * math.sin(u * math.pi)
    if u < 0.5:
        circ(ctx, ox, oy, 60, GOLD, 4, fill=(0.4, 0.3, 0.05))
    else:
        ctx.new_path(); ctx.arc(ox, oy, 60, 0, 2 * math.pi); ctx.set_source_rgb(1, 0.97, 0.85); ctx.fill()
    tag(ctx, "DAY AND NIGHT", 960, 330, 30, VIOLET)


@scene
def sl_randy_games(ctx, u, t, line):
    """A neon pinball machine with a ball bouncing among bumpers; a basketball arcs into a hoop; score 'RANDY WINS'."""
    night_bg(ctx, t)
    kb = cue(line, "basketball", 0.35)
    q = (t * 0.6) % 1
    bx = lerp(260, 640, q)
    by = 700 - math.sin(q * math.pi) * 380
    rect_glow(ctx, 560, 240, 160, 10, PINK, 4)
    ctx.new_path(); ctx.move_to(580, 250); ctx.line_to(600, 330); ctx.line_to(680, 330); ctx.line_to(700, 250); glow(ctx, SNOW, 2)
    circ(ctx, bx, by, 36, GOLD, 3, seg(u, kb - 0.1, kb))
    rect_glow(ctx, 1000, 180, 600, 640, CYAN2, 30)
    for x, y in ((1150, 350), (1300, 300), (1450, 380), (1300, 470)):
        circ(ctx, x, y, 40 + 6 * math.sin(t * 8 + x), PINK, 3)
    a = t * 3
    circ(ctx, 1300 + 200 * math.sin(a), 520 + 150 * math.sin(a * 1.7), 18, SNOW, 2, fill=SNOW)
    line_glow(ctx, [(1180, 760), (1280, 720)], LIME, 8)
    line_glow(ctx, [(1420, 760), (1320, 720)], LIME, 8)
    kt = cue(line, "ten", 0.6)
    if u > kt:
        tag(ctx, "DAY 10: RANDY BEATS THE SCIENTIST", 960, 120, 34, LIME, seg(u, kt, kt + 0.06))


@scene
def sl_randy_effects(ctx, u, t, line):
    """A checklist on a glowing clipboard ticks five symptoms one by one as they're named."""
    night_bg(ctx, t)
    rect_glow(ctx, 520, 130, 880, 720, SNOW, 20, 0.9, fill=(0.12, 0.1, 0.18))
    items = [("mood", "MOOD SWINGS"), ("concentrating", "TROUBLE CONCENTRATING"), ("memory", "MEMORY PROBLEMS"),
             ("paranoia", "PARANOIA"), ("hallucinations", "HALLUCINATIONS")]
    for i, (w, lab) in enumerate(items):
        k = seg(u, cue(line, w, 0.3 + i * 0.12), cue(line, w, 0.3 + i * 0.12) + 0.04)
        y = 260 + i * 120
        rect_glow(ctx, 600, y - 35, 70, 70, PINK, 10)
        if k > 0:
            line_glow(ctx, [(612, y), (632, y + 22), (662, y - 25)], LIME, 6, k)
        neon_text(ctx, lab, 700, y + 18, 46, PINK if k > 0 else VIOLET, 0.4 + 0.6 * k, anchor="l")


@scene
def sl_randy_day11(ctx, u, t, line):
    """Camera flashes from a crowd of neon reporters; Randy's head glows red with a sparking short fuse above it."""
    night_bg(ctx, t)
    head(ctx, 960, 480, 170, t, tired=0.9, mouth=-1, col=PINK)
    ctx.new_path()
    ctx.move_to(960, 260)
    ctx.curve_to(1000, 200, 940, 160, 990, 110)
    glow(ctx, GOLD, 4)
    for i in range(8):
        a = i * math.pi / 4 + t * 4
        line_glow(ctx, [(990, 110), (990 + 30 * math.cos(a), 110 + 30 * math.sin(a))], GOLD, 3, 0.5 + 0.5 * math.sin(t * 10 + i), False)
    for i in range(6):
        x = 220 + i * 300 if i < 3 else 1000 + (i - 3) * 300
        x = [220, 420, 620, 1300, 1500, 1700][i]
        person_sil(ctx, x, 820, 100, VIOLET, 0.8, t)
        flash = ((t * 1.3 + i * 0.37) % 1) < 0.08
        if flash:
            ctx.set_source_rgba(1, 1, 1, 0.8)
            ctx.arc(x + 30, 640, 40, 0, 2 * math.pi)
            ctx.fill()
    tag(ctx, "DAY 11", 960, 760, 36, PINK, seg(u, 0.03, 0.1))
    tag(ctx, "VERY SHORT FUSE", 1400, 300, 32, GOLD, seg(u, cue(line, "fuse", 0.8) - 0.05, cue(line, "fuse", 0.8) + 0.03))


@scene
def sl_randy_record(ctx, u, t, line):
    """A giant neon odometer rolls to 264 HOURS; eleven tiles + a tiny sliver for 25 minutes."""
    night_bg(ctx, t)
    k = seg(u, 0.1, cue(line, "sixty", 0.75) + 0.05)
    for i in range(11):
        on = k * 11.4 > i
        rect_glow(ctx, 210 + i * 130, 260, 110, 130, LIME if on else VIOLET, 12, 1 if on else 0.3)
        neon_text(ctx, str(i + 1), 265 + i * 130, 345, 44, LIME if on else VIOLET, 1 if on else 0.3)
    if k * 11.4 > 11:
        rect_glow(ctx, 1640, 260, 26, 130, GOLD, 6)
        tag(ctx, "+25 MIN", 1653, 440, 24, GOLD)
    neon_text(ctx, f"{int(264 * k)} HOURS", 960, 640, 130, LIME)
    tag(ctx, "11 DAYS", 960, 780, 40, CYAN2, seg(u, cue(line, "eleven", 0.4), cue(line, "eleven", 0.4) + 0.06))


@scene
def sl_randy_sleep(ctx, u, t, line):
    """Randy finally sleeps: a neon clock sweeps 14h 46m while he snores under a blanket; he wakes and stretches."""
    night_bg(ctx, t, grid=False)
    bed(ctx, 760, 740, 380)
    wake = seg(u, cue(line, "woke", 0.8) - 0.05, cue(line, "woke", 0.8) + 0.05)
    head(ctx, 520, 620 - 60 * wake, 90, t, eyes=0.05 + 0.95 * wake, mouth=0.5)
    if wake < 1:
        zzz(ctx, 580, 520, t, VIOLET, 1 - wake)
    k = seg(u, 0.1, cue(line, "minutes", 0.6))
    cx, cy = 1450, 400
    circ(ctx, cx, cy, 180, CYAN2, 4)
    ctx.new_path()
    ctx.move_to(cx, cy)
    ctx.arc(cx, cy, 170, -math.pi / 2, -math.pi / 2 + 2 * math.pi * k * 14.77 / 24)
    ctx.close_path()
    ctx.set_source_rgba(*VIOLET, 0.5)
    ctx.fill()
    hm = 14.77 * k
    neon_text(ctx, f"{int(hm)}H {int((hm % 1) * 60):02d}M", cx, cy + 260, 60, CYAN2)
    if wake > 0:
        tag(ctx, "FEELING PRETTY NORMAL", 760, 300, 34, LIME, wake)


@scene
def sl_randy_won(ctx, u, t, line):
    """A first-place trophy glows; then a ghostly 'years later' timeline bends to an older Randy with a warning hand."""
    night_bg(ctx, t)
    k = pop(u, 0.0, 0.06)
    ctx.save()
    ctx.translate(560, 470)
    ctx.scale(k, k)
    ctx.new_path()
    ctx.move_to(-110, -180); ctx.line_to(110, -180); ctx.curve_to(110, 0, 40, 40, 20, 60); ctx.line_to(20, 140)
    ctx.line_to(80, 140); ctx.line_to(80, 180); ctx.line_to(-80, 180); ctx.line_to(-80, 140); ctx.line_to(-20, 140)
    ctx.line_to(-20, 60); ctx.curve_to(-40, 40, -110, 0, -110, -180); ctx.close_path()
    gfill(ctx, (0.35, 0.28, 0.05), 0.9)
    glow(ctx, GOLD, 5)
    neon_text(ctx, "1ST", 0, -60, 60, GOLD)
    ctx.restore()
    ky = cue(line, "years", 0.6)
    if u > ky - 0.05:
        a = seg(u, ky - 0.05, ky + 0.05)
        line_glow(ctx, [(780, 470), (1100, 470)], VIOLET, 4, a)
        tag(ctx, "YEARS LATER", 940, 410, 26, VIOLET, a)
        head(ctx, 1400, 450, 140, t, tired=0.6, col=SNOW, alpha=a)
        ctx.new_path()
        _rr(ctx, 1570, 380, 70, 140, 30)
        gfill(ctx, GLASS, 0.9 * a)
        glow(ctx, PINK, 4, a)
        tag(ctx, "DON'T COPY ME", 1400, 680, 36, PINK, seg(u, cue(line, "copy", 0.9) - 0.05, cue(line, "copy", 0.9) + 0.03))


@scene
def sl_guinness(ctx, u, t, line):
    """A neon record book slams shut and a big 'NO MORE ATTEMPTS' stamp lands on the cover."""
    night_bg(ctx, t, grid=False)
    kc = cue(line, "accept", 0.5)
    close = seg(u, kc - 0.1, kc)
    cx, cy = 960, 470
    rect_glow(ctx, cx, cy - 250, 380, 500, GOLD, 12)
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(max(0.02, math.cos(close * math.pi)), 1) if close < 0.5 else ctx.scale(-max(0.02, math.cos(close * math.pi)), 1)
    rect_glow(ctx, 0, -250, 380, 500, GOLD, 12)
    ctx.restore()
    neon_text(ctx, "WORLD RECORDS", cx + 190, cy - 120, 40, GOLD, close)
    ks = cue(line, "dangerous", 0.85)
    if u > ks - 0.12:
        k = pop(u, ks - 0.12)
        ctx.save()
        ctx.translate(cx + 190, cy + 60)
        ctx.rotate(-0.2)
        ctx.scale(k, k)
        rect_glow(ctx, -230, -70, 460, 140, PINK, 20)
        neon_text(ctx, "TOO DANGEROUS", 0, 20, 52, PINK)
        ctx.restore()


# ====================================================================== NEVER AGAIN?
@scene
def sl_never_q(ctx, u, t, line):
    """An infinity sign of neon days loops forever around the tired head; a big 'NEVER?' glows above."""
    night_bg(ctx, t)
    head(ctx, 960, 500, 120, t, tired=0.9, eyes=0.5)
    for i in range(40):
        q = i / 40 * 2 * math.pi + t * 0.5
        x = 960 + 520 * math.sin(q)
        y = 500 + 220 * math.sin(q) * math.cos(q)
        ctx.set_source_rgba(*[PINK, CYAN2, VIOLET][i % 3], 0.8)
        ctx.arc(x, y, 9, 0, 2 * math.pi)
        ctx.fill()
    neon_text(ctx, "NEVER SLEEP AGAIN?", 960, 180, 80 * pop(u, cue(line, "never", 0.6) - 0.1), PINK)


@scene
def sl_rats(ctx, u, t, line):
    """A 1980s lab: a neon lab rat on a turning platform that keeps nudging it awake; a calendar flips weeks."""
    night_bg(ctx, t)
    tag(ctx, "1980s LAB", 300, 160, 34, CYAN2, seg(u, cue(line, "nineteen", 0.45), cue(line, "nineteen", 0.45) + 0.06))
    ctx.new_path()
    ctx.save(); ctx.translate(760, 680); ctx.scale(1, 0.3); ctx.arc(0, 0, 320, 0, 2 * math.pi); ctx.restore()
    gfill(ctx, GLASS, 0.9); glow(ctx, CYAN2, 4)
    a = t * 0.8
    for i in range(8):
        aa = a + i * math.pi / 4
        line_glow(ctx, [(760, 680), (760 + 300 * math.cos(aa), 680 + 90 * math.sin(aa))], CYAN2, 1.5, 0.4, False)
    rx, ry = 760 + 40 * math.sin(t * 2), 600
    ctx.new_path()
    ctx.save(); ctx.translate(rx, ry); ctx.scale(1.6, 1); ctx.arc(0, 0, 55, 0, 2 * math.pi); ctx.restore()
    gfill(ctx, GLASS, 0.95); glow(ctx, SNOW, 3)
    circ(ctx, rx + 95, ry - 15, 28, SNOW, 3)
    for ex in (-20, 20):
        circ(ctx, rx + 85 + ex * 0.5, ry - 45, 14, PINK, 2)
    line_glow(ctx, [(rx - 85, ry + 10), (rx - 160, ry + 40), (rx - 210, ry + 10)], PINK, 3, 1, False)
    circ(ctx, rx + 100, ry - 18, 5, SNOW, 1, fill=SNOW)
    kw = cue(line, "weeks", 0.85)
    wk = seg(u, kw - 0.2, kw)
    rect_glow(ctx, 1350, 300, 380, 360, PINK, 16)
    neon_text(ctx, f"WEEK {1 + int(wk * 2.5)}", 1540, 500, 64, PINK)


@scene
def sl_rat_body(ctx, u, t, line):
    """Three rat 'vital' gauges: energy burn rising, weight falling (while a food bowl fills), body heat flickering."""
    night_bg(ctx, t)
    vals = [("ENERGY BURNED", "energy", PINK, lambda k: 0.3 + 0.65 * k), ("BODY WEIGHT", "weight", LIME, lambda k: 0.8 - 0.5 * k),
            ("BODY HEAT CONTROL", "heat", GOLD, lambda k: 0.7 - 0.4 * k + 0.08 * math.sin(t * 7) * k)]
    for i, (lab, w, col, f) in enumerate(vals):
        k = seg(u, cue(line, w, 0.2 + i * 0.25) - 0.05, cue(line, w, 0.2 + i * 0.25) + 0.15)
        x = 420 + i * 540
        rect_glow(ctx, x - 70, 260, 140, 420, col, 30)
        v = max(0.05, min(1, f(k)))
        ctx.new_path()
        _rr(ctx, x - 55, 275 + 390 * (1 - v), 110, 390 * v, 20)
        ctx.set_source_rgba(*col, 0.6)
        ctx.fill()
        tag(ctx, lab, x, 760, 26, col)
    ke = cue(line, "eating", 0.45)
    if u > ke - 0.05:
        k = seg(u, ke - 0.05, ke + 0.05)
        ctx.new_path()
        ctx.arc(960, 210, 70, 0, math.pi)
        ctx.close_path()
        gfill(ctx, GLASS, 0.9 * k)
        glow(ctx, LIME, 3, k)
        tag(ctx, "EATING MORE", 960, 120, 26, LIME, k)


@scene
def sl_human_limit(ctx, u, t, line):
    """Three neon pillars — FOOD, WATER, SLEEP — rise side by side holding up a glowing human figure."""
    night_bg(ctx, t)
    neon_text(ctx, "LIMIT: UNKNOWN", 960, 150, 64, VIOLET, seg(u, 0.05, 0.12))
    ks = cue(line, "optional", 0.55)
    for i, (lab, col) in enumerate((("FOOD", GOLD), ("WATER", CYAN2), ("SLEEP", VIOLET))):
        k = seg(u, ks - 0.05 + i * 0.08, ks + 0.08 + i * 0.08)
        x = 600 + i * 360
        h = 360 * k
        rect_glow(ctx, x - 80, 800 - h, 160, max(1, h), col, 14, k)
        tag(ctx, lab, x, 840, 30, col, k)
    if u > ks + 0.25:
        person_sil(ctx, 960, 430, 110, SNOW, seg(u, ks + 0.25, ks + 0.32), t, arms=1)


# ====================================================================== CATCHING UP
@scene
def sl_catch_up(ctx, u, t, line):
    """The finish line ribbon snaps; a giant comfy bed flies in and the head drops onto the pillow."""
    night_bg(ctx, t, grid=False)
    kb = cue(line, "bed", 0.85)
    k = seg(u, kb - 0.2, kb)
    bed(ctx, lerp(2400, 960, k), 720, 420)
    line_glow(ctx, [(200, 500), (900 - 300 * seg(u, 0.1, 0.25), 520)], LIME, 5)
    line_glow(ctx, [(1720, 500), (1020 + 300 * seg(u, 0.1, 0.25), 520)], LIME, 5)
    tag(ctx, "EXPERIMENT OVER", 960, 300, 40, LIME, seg(u, 0.1, 0.2))
    if k >= 1:
        head(ctx, 700, 610 + 20 * seg(u, kb, kb + 0.05), 80, t, eyes=0.1)


@scene
def sl_deep_sleep(ctx, u, t, line):
    """Brainwaves slow into huge rolling deep-sleep waves; little wrench icons patch muscles on a neon body outline."""
    night_bg(ctx, t, grid=False)
    k = seg(u, cue(line, "deep", 0.45) - 0.05, cue(line, "deep", 0.45) + 0.1)
    wave_line(ctx, 160, 1760, 260, lerp(30, 110, k), lerp(14, 2.2, k), t, VIOLET, 1, 4)
    tag(ctx, "DEEP SLEEP", 960, 120, 40, VIOLET, k)
    person_sil(ctx, 960, 860, 230, CYAN2, 1, t * 0.2)
    kr = cue(line, "repairs", 0.8)
    for i in range(5):
        a = seg(u, kr - 0.1 + i * 0.03, kr + i * 0.03)
        x, y = [(860, 560), (1060, 560), (960, 650), (900, 800), (1020, 800)][i]
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(math.sin(t * 6 + i) * 0.4)
        line_glow(ctx, [(-24, 24), (18, -18)], LIME, 6, a)
        circ(ctx, 24, -24, 14, LIME, 3, a)
        ctx.restore()
    tag(ctx, "BODY REPAIR MODE", 1450, 600, 32, LIME, seg(u, kr, kr + 0.06))


@scene
def sl_cycles(ctx, u, t, line):
    """A hypnogram staircase draws itself across the night: light -> deep -> dream, repeating every 90 minutes."""
    night_bg(ctx, t)
    levels = {"L": 380, "D": 600, "R": 280}
    seq = "LDLRLDLRLDLR"
    k = seg(u, 0.1, 0.95)
    pts = []
    n = int(len(seq) * k) + 1
    for i in range(min(n, len(seq))):
        x0 = 200 + i * 125
        y = levels[seq[i]]
        pts += [(x0, y), (x0 + 125, y)]
    if len(pts) > 1:
        line_glow(ctx, pts, CYAN2, 4)
    for lab, y, col in (("DREAM (REM)", 280, PINK), ("LIGHT", 380, CYAN2), ("DEEP", 600, VIOLET)):
        tag(ctx, lab, 1800 - 60, y, 24, col)
    for c in range(3):
        a = seg(u, 0.2 + c * 0.22, 0.28 + c * 0.22)
        tag(ctx, "90 MIN", 200 + c * 500 + 250, 720, 28, GOLD, a)
        line_glow(ctx, [(220 + c * 500, 680), (680 + c * 500, 680)], GOLD, 2, a, False)


@scene
def sl_dreams(ctx, u, t, line):
    """Close-up of a closed eyelid; underneath, the eyeball darts left and right; a dream bubble with a flying whale."""
    night_bg(ctx, t, grid=False)
    ex, ey = 650, 500
    dart = math.sin(t * 9) * 60 * seg(u, cue(line, "dart", 0.8) - 0.1, cue(line, "dart", 0.8))
    ctx.new_path()
    ctx.move_to(ex - 300, ey)
    ctx.curve_to(ex - 100, ey - 200, ex + 100, ey - 200, ex + 300, ey)
    ctx.curve_to(ex + 100, ey + 160, ex - 100, ey + 160, ex - 300, ey)
    gfill(ctx, (0.35, 0.22, 0.3), 0.95)
    glow(ctx, SKIN, 4)
    ctx.new_path()
    ctx.save(); ctx.translate(ex + dart, ey - 20); ctx.scale(1, 0.6); ctx.arc(0, 0, 90, 0, 2 * math.pi); ctx.restore()
    glow(ctx, PINK, 3, 0.6, core=False)
    for i in range(9):
        line_glow(ctx, [(ex - 240 + i * 60, ey + 75 - abs(i - 4) * 10), (ex - 250 + i * 60, ey + 110 - abs(i - 4) * 10)], SKIN, 3, 1, False)
    kr = cue(line, "rem", 0.3)
    neon_text(ctx, "R.E.M.", ex, 220, 90, PINK, seg(u, kr, kr + 0.06))
    tag(ctx, "RAPID EYE MOVEMENT", ex, 300, 30, PINK, seg(u, kr + 0.05, kr + 0.1))
    k = seg(u, cue(line, "dreams", 0.1), cue(line, "dreams", 0.1) + 0.1)
    for dx, dy, r in ((0, 0, 170), (-140, 40, 110), (150, 50, 120)):
        ctx.new_path(); ctx.arc(1450 + dx, 420 + dy, r, 0, 2 * math.pi); gfill(ctx, GLASS, 0.6 * k)
    ctx.new_path(); ctx.arc(1450, 420, 170, 0, 2 * math.pi); glow(ctx, VIOLET, 3, k)
    wx, wy = 1450 + 60 * math.sin(t), 420 + 20 * math.sin(t * 1.3)
    ctx.new_path()
    ctx.move_to(wx - 120, wy)
    ctx.curve_to(wx - 60, wy - 70, wx + 80, wy - 60, wx + 110, wy)
    ctx.curve_to(wx + 60, wy + 40, wx - 60, wy + 40, wx - 120, wy)
    ctx.move_to(wx - 120, wy); ctx.line_to(wx - 170, wy - 40); ctx.move_to(wx - 120, wy); ctx.line_to(wx - 170, wy + 30)
    glow(ctx, CYAN2, 3, k)
    for i in range(3):
        circ(ctx, 1240 - i * 60, 640 + i * 40, 18 - i * 4, VIOLET, 2, k)


@scene
def sl_rem_rebound(ctx, u, t, line):
    """A spring-loaded dream meter: compressed during the awake days, it boings up past its normal mark."""
    night_bg(ctx, t)
    kr = cue(line, "rebound", 0.45)
    k = seg(u, kr - 0.05, kr + 0.1)
    over = 1 + 0.25 * math.sin(min(1, (u - kr) * 4) * math.pi) * (1 if u > kr else 0)
    h = lerp(120, 480, k) * over
    x = 760
    for i in range(10):
        y0 = 800 - i * h / 10
        line_glow(ctx, [(x - 90, y0), (x + 90, y0 - h / 20)], PINK, 4, 1, False)
    rect_glow(ctx, x - 130, 800 - h - 60, 260, 60, PINK, 16)
    line_glow(ctx, [(x - 200, 800 - 400), (x + 200, 800 - 400)], LIME, 3, 0.8)
    tag(ctx, "NORMAL", x + 300, 400, 26, LIME)
    neon_text(ctx, "REM REBOUND", 1400, 330, 80, PINK, k)
    tag(ctx, "MORE DREAMING THAN USUAL", 1400, 440, 30, VIOLET, seg(u, cue(line, "stronger", 0.85) - 0.05, cue(line, "stronger", 0.85)))


@scene
def sl_not_wasted(ctx, u, t, line):
    """Three neon icons light up around a sleeping head: broom (clean), floppy disk (save), battery (charge)."""
    night_bg(ctx, t, grid=False)
    head(ctx, 960, 620, 150, t, eyes=0.06, mouth=0.4, brain=False)
    zzz(ctx, 1060, 480, t)
    icons = (("cleans", "CLEAN", CYAN2, 520), ("saves", "SAVE", PINK, 960), ("charges", "CHARGE", LIME, 1400))
    for i, (w, lab, col, x) in enumerate(icons):
        k = seg(u, cue(line, w, 0.5 + i * 0.15), cue(line, w, 0.5 + i * 0.15) + 0.05)
        y = 220 if i == 1 else 330
        circ(ctx, x, y, 80, col, 4, k)
        if i == 0:
            line_glow(ctx, [(x - 30, y - 50), (x + 20, y + 20)], col, 5, k)
            line_glow(ctx, [(x - 10, y + 20), (x + 45, y + 20), (x + 30, y + 50), (x - 20, y + 50)], col, 4, k)
        elif i == 1:
            rect_glow(ctx, x - 40, y - 40, 80, 80, col, 6, k)
            rect_glow(ctx, x - 20, y - 40, 40, 25, col, 3, k)
        else:
            rect_glow(ctx, x - 45, y - 25, 80, 50, col, 6, k)
            ctx.rectangle(x - 40, y - 20, 70 * (0.3 + 0.7 * ((t * 0.5) % 1)), 40)
            ctx.set_source_rgba(*col, 0.6 * k)
            ctx.fill()
        tag(ctx, lab, x, y + 120, 28, col, k)
    tag(ctx, "NOT WASTED TIME", 960, 860, 38, GOLD, seg(u, 0.05, 0.12))


@scene
def sl_nap_tips(ctx, u, t, line):
    """A neon tip board: same-bedtime clock, phone-in-a-box outside the bedroom door, and a 20-minute nap timer."""
    night_bg(ctx, t)
    tips = (("bedtime", 380), ("screens", 960), ("nap", 1540))
    for i, (w, x) in enumerate(tips):
        k0 = 0.02 if i == 0 else cue(line, w, 0.2 + i * 0.3)
        k = seg(u, k0, k0 + 0.05)
        rect_glow(ctx, x - 240, 220, 480, 520, [VIOLET, CYAN2, LIME][i], 30, k)
        if i == 0:
            clock_digital(ctx, x, 420, 60, "10:30", VIOLET, k)
            tag(ctx, "SAME BEDTIME", x, 640, 30, VIOLET, k)
        elif i == 1:
            rect_glow(ctx, x - 60, 330, 120, 200, CYAN2, 14, k)
            line_glow(ctx, [(x - 120, 300), (x + 120, 560)], PINK, 7, k)
            tag(ctx, "NO SCREENS IN BED", x, 640, 30, CYAN2, k)
        else:
            neon_text(ctx, "20:00", x, 460, 90, LIME, k)
            tag(ctx, "20-MINUTE NAP", x, 640, 30, LIME, k)


# ====================================================================== RECAP + END
@scene
def sl_recap1(ctx, u, t, line):
    """Timeline strip: 1 NIGHT (cocktail glass icon) -> 2 DAYS (pizza, virus, wobbly eye) slides in under the words."""
    night_bg(ctx, t)
    neon_text(ctx, "RECAP", 960, 230, 110, LIME, pop(u, 0.0, 0.06))
    line_glow(ctx, [(160, 520), (1760, 520)], VIOLET, 4, 0.8)
    k1 = seg(u, cue(line, "night", 0.2), cue(line, "night", 0.2) + 0.06)
    k2 = seg(u, cue(line, "two", 0.55), cue(line, "two", 0.55) + 0.06)
    circ(ctx, 400, 520, 22, PINK, 3, k1, fill=PINK)
    tag(ctx, "1 NIGHT", 400, 440, 34, PINK, k1)
    ctx.new_path()
    ctx.move_to(340, 600); ctx.line_to(460, 600); ctx.line_to(400, 690); ctx.close_path()
    ctx.move_to(400, 690); ctx.line_to(400, 760)
    glow(ctx, GOLD, 3, k1)
    tag(ctx, "LIKE DRINKING", 400, 820, 26, GOLD, k1)
    circ(ctx, 1150, 520, 22, CYAN2, 3, k2, fill=CYAN2)
    tag(ctx, "2 DAYS", 1150, 440, 34, CYAN2, k2)
    virus(ctx, 1000, 680, 30, t, LIME, k2)
    ctx.new_path(); ctx.move_to(1100, 640); ctx.line_to(1200, 640); ctx.line_to(1150, 730); ctx.close_path()
    glow(ctx, GOLD, 3, k2)
    circ(ctx, 1320, 680, 40, PINK, 3, k2)
    tag(ctx, "HUNGRY, SICK, SEEING THINGS", 1150, 820, 26, CYAN2, k2)


@scene
def sl_recap2(ctx, u, t, line):
    """Second strip: 3 DAYS (hallucination eye) -> 1 WEEK (cracked reality glass) -> 11 DAYS (Randy's trophy)."""
    night_bg(ctx, t)
    line_glow(ctx, [(160, 520), (1760, 520)], VIOLET, 4, 0.8)
    stops = (("three", "3 DAYS", LIME, 380), ("week", "1 WEEK", PINK, 960), ("eleven", "11 DAYS", GOLD, 1540))
    for i, (w, lab, col, x) in enumerate(stops):
        k = seg(u, cue(line, w, 0.1 + i * 0.35), cue(line, w, 0.1 + i * 0.35) + 0.06)
        circ(ctx, x, 520, 22, col, 3, k, fill=col)
        tag(ctx, lab, x, 440, 36, col, k)
        if i == 0:
            ctx.new_path(); ctx.move_to(x - 90, 680); ctx.curve_to(x - 30, 620, x + 30, 620, x + 90, 680)
            ctx.curve_to(x + 30, 740, x - 30, 740, x - 90, 680); glow(ctx, col, 3, k)
            circ(ctx, x + 20 * math.sin(t * 5), 680, 22, col, 2, k)
        elif i == 1:
            rect_glow(ctx, x - 100, 600, 200, 160, col, 10, k)
            line_glow(ctx, [(x - 40, 600), (x, 660), (x - 20, 700), (x + 30, 760)], col, 3, k)
        else:
            ctx.new_path(); ctx.move_to(x - 60, 600); ctx.line_to(x + 60, 600); ctx.curve_to(x + 60, 680, x + 10, 700, x + 10, 720)
            ctx.line_to(x + 40, 760); ctx.line_to(x - 40, 760); ctx.line_to(x - 10, 720); ctx.curve_to(x - 10, 700, x - 60, 680, x - 60, 600)
            gfill(ctx, (0.35, 0.28, 0.05), 0.9 * k); glow(ctx, col, 3, k)


@scene
def sl_tonight(ctx, u, t, line):
    """A glowing phone in bed with an endless scroll; it dims and a pillow + 'brain waiting' bubble take over."""
    night_bg(ctx, t, grid=False)
    kr = cue(line, "remember", 0.6)
    d = seg(u, kr - 0.05, kr + 0.1)
    rect_glow(ctx, 680, 200, 300, 560, CYAN2, 30, 1 - 0.7 * d)
    for i in range(6):
        y = 260 + ((i * 90 - t * 160) % 480)
        rect_glow(ctx, 710, y, 240, 60, [PINK, LIME, GOLD][i % 3], 10, 1 - 0.7 * d)
    tag(ctx, "5 MORE MINUTES...", 830, 830, 30, CYAN2, seg(u, cue(line, "five", 0.4), cue(line, "five", 0.4) + 0.06) * (1 - d))
    brain_shape(ctx, 1450, 420, 170, t, VIOLET, d)
    tag(ctx, "YOUR BRAIN IS WAITING", 1450, 680, 32, VIOLET, d)
    zzz(ctx, 1560, 300, t, VIOLET, d)


@scene
def sl_end_q(ctx, u, t, line):
    """A neon comment box with a blinking cursor types 'Longest I stayed awake: __ hours'; a weird-ghost doodle beside it."""
    night_bg(ctx, t)
    rect_glow(ctx, 360, 300, 1200, 300, CYAN2, 30)
    msg = "Longest I stayed awake: __ hours..."
    n = int(len(msg) * seg(u, 0.15, 0.7))
    font(ctx, 54)
    ctx.set_source_rgba(*SNOW, 1)
    ctx.move_to(420, 470)
    ctx.show_text(msg[:n])
    ctx.new_path()
    if (t * 2) % 1 < 0.5:
        e = ctx.text_extents(msg[:n])
        ctx.rectangle(424 + e[4], 425, 6, 58)
        ctx.set_source_rgba(*CYAN2, 1)
        ctx.fill()
    kc = cue(line, "comments", 0.9)
    tag(ctx, "TELL ME IN THE COMMENTS", 960, 720, 40, PINK, seg(u, kc - 0.08, kc))
    ctx.new_path()
    gx, gy = 1650, 260 + 15 * math.sin(t * 2)
    ctx.arc(gx, gy, 60, math.pi, 2 * math.pi)
    for i in range(5):
        ctx.line_to(gx + 60 - i * 30, gy + 80 + (15 if i % 2 else 0))
    ctx.close_path()
    gfill(ctx, GLASS, 0.9 * seg(u, cue(line, "weirdest", 0.6), cue(line, "weirdest", 0.6) + 0.05))
    glow(ctx, LIME, 3, seg(u, cue(line, "weirdest", 0.6), cue(line, "weirdest", 0.6) + 0.05))


@scene
def sl_end_sub(ctx, u, t, line):
    """A person tucks in into a neon bed and waves good night; the subscribe button lands; lights dim to a moon."""
    night_bg(ctx, t, grid=False)
    moon_window(ctx, 1450, 160, 320, 240, t)
    bed(ctx, 960, 760, 380)
    human(ctx, 760, 640, 75, t, rot=-0.4, wave=seg(u, 0.55, 0.75))
    ks = cue(line, "subscribe", 0.1)
    if u > ks:
        subscribe_button(ctx, W / 2, 260, seg(u, ks, ks + 0.45))
    kg = cue(line, "good", 0.85)
    if u > kg - 0.05:
        neon_text(ctx, "GOOD NIGHT!", W / 2, 470, 80, VIOLET, seg(u, kg - 0.05, kg + 0.03))
        zzz(ctx, 820, 560, t)


# ====================================================================== THUMBNAILS
@scene
def thumb_sl(ctx, th):
    """Thumbnail A: huge bloodshot neon eyes staring from the dark, a '264 HOURS' clock, bold title left."""
    night_bg(ctx, 1.3, top=(0.12, 0.03, 0.16), grid=False, stars=30)
    for ex in (1180, 1600):
        ctx.save()
        ctx.translate(ex, 420)
        ctx.new_path()
        ctx.move_to(-190, 0)
        ctx.curve_to(-70, -150, 70, -150, 190, 0)
        ctx.curve_to(70, 150, -70, 150, -190, 0)
        ctx.set_source_rgb(*SNOW)
        ctx.fill_preserve()
        glow(ctx, PINK, 6)
        for k in range(7):
            a = k * 0.9
            line_glow(ctx, [(170 * math.cos(a), 90 * math.sin(a)), (90 * math.cos(a + 0.2), 50 * math.sin(a + 0.2))],
                      (1, 0.2, 0.3), 3, 0.8, False)
        circ(ctx, 0, 0, 70, CYAN2, 4, fill=(0.2, 0.5, 0.7))
        ctx.arc(0, 0, 34, 0, 2 * math.pi)
        ctx.set_source_rgb(*NIGHT)
        ctx.fill()
        ctx.arc(-22, -22, 12, 0, 2 * math.pi)
        ctx.set_source_rgb(1, 1, 1)
        ctx.fill()
        ctx.restore()
    clock_digital(ctx, 1390, 760, 90, "264 H", LIME)
    neon_text(ctx, "WHAT IF YOU", 60, 300, 120, CYAN2, anchor="l", max_w=880)
    neon_text(ctx, "NEVER", 60, 470, 190, PINK, anchor="l", max_w=880)
    neon_text(ctx, "SLEPT", 60, 650, 170, PINK, anchor="l", max_w=880)
    neon_text(ctx, "AGAIN?", 60, 830, 150, GOLD, anchor="l", max_w=880)


@scene
def thumb_sl_b(ctx, th):
    """Thumbnail B: a cracked glowing brain over an empty bed, DAY 3 badge, title top and bottom."""
    night_bg(ctx, 0.7, top=(0.1, 0.03, 0.15), grid=True, stars=25)
    bed(ctx, 960, 820, 420)
    brain_shape(ctx, 960, 520, 250, 0.4, PINK)
    line_glow(ctx, [(940, 300), (990, 430), (930, 520), (1000, 640), (960, 740)], (1, 0.95, 0.5), 7)
    for i, (x, y) in enumerate(((1400, 420), (520, 450), (1460, 640))):
        ctx.new_path()
        ctx.move_to(x, y)
        for k in range(6):
            ctx.line_to(x + 40 * math.cos(k * 1.1), y + 40 * math.sin(k * 1.1))
        glow(ctx, LIME, 3, 0.8, core=False)
    rect_glow(ctx, 1480, 150, 360, 150, LIME, 26)
    neon_text(ctx, "DAY 3", 1660, 255, 90, LIME)
    neon_text(ctx, "NEVER SLEEP AGAIN?", W / 2, 140, 120, CYAN2, max_w=1350)
    neon_text(ctx, "WHAT HAPPENS TO YOU", W / 2, 1010, 110, GOLD, max_w=1700)
