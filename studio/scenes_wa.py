"""Video 006 - What If You Stopped Drinking Water? One scene per narration line; each acts out its sentence.
Look: WATERCOLOR wet-to-dry (aquakit). The palette dries from aqua to amber as the hours and days pass.
Ordinary 'glass person' (Body topic) - no astronaut. No captions; keep the top-left corner clear."""
import math
import random

import cairocffi as cairo

from .aquakit import (AMBER, AQUA, DEEP, FOAM, INKT, LEAF, PAPER, RED, RUST, SAND, SKIN, blob, bottle, box, brain,
                      camel, cells, clock, cracks, disc, drop, dunes, font, gauge, glass, heart, kangaroo_rat, kidney,
                      mix, ol, person, pop, sun, tag, title, wash, water, wave_fill)
from .draw import W, H, lerp, seg
from .scenes import cue, scene


def ap(u, line, w, d, dur=0.06):
    k = cue(line, w, d)
    return seg(u, k - 0.02, k + dur)


def floor(ctx, y, d=0.0, a=1.0):
    c = mix((0.85, 0.92, 0.96), SAND, d)
    ctx.new_path()
    ctx.rectangle(0, y, W, H - y)
    ctx.set_source_rgba(*c, a)
    ctx.fill()
    ol(ctx, 4, INKT, 0.5 * a)
    ctx.move_to(0, y)
    ctx.line_to(W, y)
    ctx.stroke()


def table(ctx, x0, x1, y, a=1.0):
    box(ctx, x0, y, x1 - x0, 26, 8, (0.80, 0.62, 0.45), a, 4)
    for lx in (x0 + 40, x1 - 60):
        box(ctx, lx, y + 26, 20, H - y, 4, (0.72, 0.55, 0.40), a, 3)


def bubble(ctx, x, y, w, h, a=1.0, tail=(-1, 1)):
    if a <= 0.01:
        return
    box(ctx, x - w / 2, y - h / 2, w, h, 40, (1, 1, 1), a, 4)
    tx, ty = tail
    blob(ctx, [(x + tx * w * 0.2, y + h / 2 - 4), (x + tx * w * 0.35, y + h / 2 + 50 * ty), (x + tx * w * 0.05, y + h / 2 - 4)],
         (1, 1, 1), a, 4, close=True)


def percent_bar(ctx, x, y, w, h, frac, a=1.0, col=AQUA, label=None):
    box(ctx, x, y, w, h, h / 2, (1, 1, 1), a, 4)
    if frac > 0.01:
        box(ctx, x + 6, y + 6, max(h - 12, (w - 12) * frac), h - 12, (h - 12) / 2, col, a, 0)
    if label:
        tag(ctx, label, x + w / 2, y + h + 40, 28, FOAM, DEEP, a)


# ======================================================================= HOOK
@scene
def wa_hook_push(ctx, u, t, line):
    """You sit at a table; a hand slides the water bottle away to the edge; a big red 'NEVER' stamp lands on 'Ever'."""
    wash(ctx, t, 0.0, seed=11)
    floor(ctx, 900)
    table(ctx, 300, 1620, 700)
    person(ctx, 520, 900, 150, t, level=0.62, face="calm" if u < cue(line, "promise", 0.6) else "wow")
    kp = seg(u, cue(line, "push", 0.35) - 0.03, cue(line, "push", 0.35) + 0.15)
    bx = lerp(900, 1500, kp)
    bottle(ctx, bx, 700, 300, level=0.85, t=t)
    if 0 < kp < 1:
        ol(ctx, 6, DEEP, 0.6)
        for i in range(3):
            ctx.move_to(bx - 200 - i * 40, 560 + i * 40)
            ctx.line_to(bx - 120 - i * 40, 560 + i * 40)
        ctx.stroke()
    ke = pop(u, cue(line, "ever", 0.95) - 0.02)
    if u > cue(line, "ever", 0.95) - 0.03:
        ctx.save()
        ctx.translate(1180, 360)
        ctx.rotate(-0.15)
        ctx.scale(ke, ke)
        box(ctx, -260, -90, 520, 180, 30, (1, 1, 1), 0.9, 0)
        ol(ctx, 12, RED, 1)
        ctx.rectangle(-250, -80, 500, 160)
        ctx.stroke()
        title(ctx, "NEVER", 0, 45, 120, RED, 1, outline=False)
        ctx.restore()
    title(ctx, "A LITTLE EXPERIMENT", 1180, 200, 64, DEEP, ap(u, line, "experiment", 0.15))


@scene
def wa_hook_qs(ctx, u, t, line):
    """Three question bubbles pop on each question: a sandpaper mouth, a slowing brain, an organ with a '?'."""
    wash(ctx, t, 0.08, seed=12)
    clock(ctx, 200, 230, 100, t * 0.3, label="HOUR 1")
    title(ctx, "EASY.", 200, 450, 60, DEEP, ap(u, line, "easy", 0.08))
    items = (("sandpaper", 0.3), ("slow", 0.55), ("first", 0.88))
    for i, (w, d) in enumerate(items):
        k = pop(u, cue(line, w, d) - 0.06)
        x = 640 + i * 430
        ctx.save()
        ctx.translate(x, 560)
        ctx.scale(k, k)
        bubble(ctx, 0, 0, 380, 420, 1, tail=(1 if i else -1, 1))
        if i == 0:
            blob(ctx, [(-120, 0), (0, -60), (120, 0), (0, 70)], (0.95, 0.55, 0.55), 1, 5)
            rnd = random.Random(3)
            for _ in range(40):
                disc(ctx, rnd.uniform(-90, 90), rnd.uniform(-30, 40), 4, SAND, 1, 0)
            title(ctx, "SANDPAPER?", 0, 150, 40, DEEP, 1)
        elif i == 1:
            brain(ctx, 0, -20, 220 * (1 - 0.05 * math.sin(t * 2)))
            title(ctx, "SLOWER?", 0, 150, 40, DEEP, 1)
        else:
            heart(ctx, -70, -20, 70)
            kidney(ctx, 60, -20, 70)
            title(ctx, "?", 0, -60, 120, RED, 1)
            title(ctx, "WHO QUITS FIRST?", 0, 150, 34, DEEP, 1)
        ctx.restore()


@scene
def wa_hook_days(ctx, u, t, line):
    """A calendar flips: 3? 7? 18? each number slams in on the word, with a huge question mark behind."""
    wash(ctx, t, 0.15, seed=13)
    title(ctx, "?", W / 2, 820, 700, mix(AQUA, FOAM, 0.4), 0.6, outline=False)
    title(ctx, "HOW MANY DAYS?", W / 2, 230, 90, DEEP, ap(u, line, "days", 0.45))
    for i, (w, d, n) in enumerate((("three", 0.7, "3?"), ("seven", 0.83, "7?"), ("eighteen", 0.95, "18?"))):
        k = pop(u, cue(line, w, d) - 0.04)
        x = 520 + i * 440
        ctx.save()
        ctx.translate(x, 640)
        ctx.rotate((i - 1) * 0.08)
        ctx.scale(k, k)
        box(ctx, -170, -200, 340, 400, 30, (1, 1, 1), 1, 5)
        box(ctx, -170, -200, 340, 90, 30, RED, 1, 5)
        title(ctx, n, 0, 110, 170, DEEP, 1, outline=False)
        ctx.restore()


@scene
def wa_hook_go(ctx, u, t, line):
    """A glass of water sits safely beside you while a long timeline 'HOUR 1 ... DAY 3' unrolls left to right."""
    wash(ctx, t, 0.05, seed=14)
    glass(ctx, 300, 820, 220, 320, 0.75, t)
    tag(ctx, "JUST IN CASE", 300, 900, 30, FOAM, DEEP, ap(u, line, "case", 0.35))
    k = seg(u, 0.4, 0.95)
    ol(ctx, 10, DEEP, 1)
    ctx.move_to(560, 560)
    ctx.line_to(560 + 1200 * k, 560)
    ctx.stroke()
    marks = ["HOUR 1", "HOUR 6", "DAY 1", "DAY 2", "DAY 3"]
    for i, m in enumerate(marks):
        f = i / 4
        if k >= f:
            x = 560 + 1200 * f
            disc(ctx, x, 560, 22, mix(AQUA, AMBER, f), 1, 4)
            tag(ctx, m, x, 480 if i % 2 == 0 else 640, 28, FOAM, DEEP, 1)
    title(ctx, "LET'S FIND OUT", 1160, 260, 90, DEEP, ap(u, line, "find", 0.55))


# ======================================================================= YOU ARE WATER
@scene
def wa_you_60(ctx, u, t, line):
    """Your glass body fills up with water to 60%; then you wobble like a water balloon on little legs."""
    wash(ctx, t, 0.0, seed=21)
    k60 = seg(u, 0.1, cue(line, "sixty", 0.4) + 0.05)
    wob = ap(u, line, "balloon", 0.85, 0.1)
    person(ctx, 760, 980, 170 * (1 + 0.04 * wob * math.sin(t * 9)), t, level=0.6 * k60, lean=0.15 * wob * math.sin(t * 6),
           face="happy" if wob > 0.5 else "calm")
    ol(ctx, 3, DEEP, 0.7)
    ctx.set_dash([12, 10])
    ctx.move_to(520, 980 - 170 * 4.62 * 0.6)
    ctx.line_to(1100, 980 - 170 * 4.62 * 0.6)
    ctx.stroke()
    ctx.set_dash([])
    title(ctx, f"{int(60 * k60)}%", 1340, 560, 220, DEEP, 0.3 + 0.7 * k60)
    tag(ctx, "OF YOUR BODY IS WATER", 1340, 660, 34, FOAM, DEEP, ap(u, line, "water", 0.55))
    disc(ctx, 1700, 300, 90 * wob * (1 + 0.06 * math.sin(t * 8)), (0.6, 0.85, 0.98), wob, 4)
    tag(ctx, "WATER BALLOON", 1700, 160, 30, FOAM, DEEP, wob)


@scene
def wa_you_organs(ctx, u, t, line):
    """X-ray view: brain and heart glow with 73%, lungs with 83%, then a bone with 31% - labels pop on each word."""
    wash(ctx, t, 0.0, seed=22)
    g = None
    if u > cue(line, "brain", 0.1) - 0.02:
        g = "brain"
    if u > cue(line, "heart", 0.2):
        g = "heart"
    if u > cue(line, "lungs", 0.5) - 0.02:
        g = "lungs"
    person(ctx, 960, 1000, 180, t, level=0.6, organs=["brain", "heart", "lungs", "kidneys"], glow=g)
    tag(ctx, "BRAIN 73%", 560, 260, 36, FOAM, DEEP, ap(u, line, "brain", 0.1))
    tag(ctx, "HEART 73%", 560, 500, 36, FOAM, RED, ap(u, line, "heart", 0.2))
    tag(ctx, "LUNGS 83%", 1380, 420, 36, FOAM, DEEP, ap(u, line, "lungs", 0.5))
    kb = ap(u, line, "bones", 0.85)
    if kb > 0:
        ctx.save()
        ctx.translate(1500, 760)
        ctx.rotate(-0.4)
        box(ctx, -150, -22, 300, 44, 22, (0.98, 0.96, 0.9), kb, 4)
        for sx in (-150, 150):
            for sy in (-22, 22):
                disc(ctx, sx, sy, 30, (0.98, 0.96, 0.9), kb, 4)
        ctx.restore()
        tag(ctx, "BONES 31%", 1500, 900, 36, FOAM, DEEP, kb)


@scene
def wa_you_baby(ctx, u, t, line):
    """A wobbly baby glass figure full to 75% beside a grown-up who slowly 'dries' to about 60%."""
    wash(ctx, t, 0.0, seed=23)
    person(ctx, 640, 980, 80, t, level=0.75, face="happy", arms=0.6 + 0.2 * math.sin(t * 6))
    tag(ctx, "NEWBORN ~75%", 640, 560, 34, FOAM, DEEP, ap(u, line, "newborn", 0.2))
    kd = ap(u, line, "dry", 0.85, 0.2)
    person(ctx, 1260, 980, 160, t, level=lerp(0.75, 0.6, kd), face="calm")
    tag(ctx, "ADULT ~60%", 1260, 180, 34, FOAM, DEEP, kd)
    arrow_y = 700
    ol(ctx, 6, DEEP, ap(u, line, "grow", 0.6))
    ctx.move_to(800, arrow_y)
    ctx.line_to(1060, arrow_y)
    ctx.stroke()
    title(ctx, "WE DRY OUT", 930, 640, 44, AMBER, kd)


@scene
def wa_you_jobs(ctx, u, t, line):
    """Three job panels: blood cells carry food and oxygen, sweat drops cool skin, water cushions a brain like a pillow."""
    wash(ctx, t, 0.0, seed=24)
    for i, (w, d, lab) in enumerate((("carries", 0.25, "DELIVERY"), ("cools", 0.55, "COOLING"), ("cushions", 0.8, "CUSHION"))):
        k = 0.3 + 0.7 * ap(u, line, w, d)
        x = 350 + i * 610
        box(ctx, x - 260, 260, 520, 560, 40, (1, 1, 1), k * 0.9, 4)
        ctx.save()
        rrect = (x - 255, 265, 510, 550)
        ctx.rectangle(*rrect)
        ctx.clip()
        if i == 0:
            box(ctx, x - 255, 470, 510, 140, 0, (0.98, 0.75, 0.78), k, 0)
            for j in range(7):
                cx = x - 255 + ((t * 160 + j * 80) % 580)
                disc(ctx, cx, 540 + 20 * math.sin(j), 26, RED, k, 3)
                if j % 2 == 0:
                    disc(ctx, cx + 30, 500, 10, AQUA, k, 2)
        elif i == 1:
            box(ctx, x - 255, 640, 510, 180, 0, SKIN, k, 3)
            for j in range(5):
                q = (t * 0.6 + j / 5) % 1
                drop(ctx, x - 180 + j * 90, 620 - q * 30, 50, AQUA, k * (1 - q), 2)
                ol(ctx, 3, (0.95, 0.5, 0.3), k * q)
                ctx.move_to(x - 180 + j * 90, 560 - q * 200)
                ctx.curve_to(x - 170 + j * 90, 520 - q * 200, x - 190 + j * 90, 480 - q * 200, x - 180 + j * 90, 440 - q * 200)
                ctx.stroke()
        else:
            disc(ctx, x, 560, 190, (0.7, 0.88, 0.98), k, 4)
            brain(ctx, x, 560 + 8 * math.sin(t * 3), 230)
        ctx.restore()
        tag(ctx, lab, x, 880, 32, FOAM, DEEP, k)


@scene
def wa_you_sweat(ctx, u, t, line):
    """Your skin as an air conditioner: sweat drops sit on a red-hot arm, evaporate into rising wisps, and the arm cools to blue."""
    wash(ctx, t, 0.02, seed=29)
    kc = seg(u, cue(line, "evaporates", 0.45) - 0.05, cue(line, "cools", 0.85) + 0.05)
    arm = mix((0.98, 0.55, 0.45), (0.75, 0.88, 0.98), kc)
    box(ctx, 160, 640, 1100, 260, 130, arm, 1, 6)
    for i in range(7):
        x = 300 + i * 140
        q = (t * 0.5 + i / 7) % 1
        if q < 0.4:
            drop(ctx, x, 620, 60, AQUA, 1, 3)
        else:
            k = (q - 0.4) / 0.6
            ol(ctx, 5, (0.65, 0.85, 1.0), 1 - k)
            ctx.move_to(x, 600 - k * 260)
            ctx.curve_to(x + 25, 560 - k * 260, x - 25, 520 - k * 260, x, 480 - k * 260)
            ctx.stroke()
    box(ctx, 1380, 280, 420, 300, 30, (0.92, 0.95, 0.98), 1, 5)
    for i in range(5):
        ol(ctx, 5, INKT, 1)
        ctx.move_to(1420, 470 + i * 18)
        ctx.line_to(1760, 470 + i * 18)
        ctx.stroke()
    for i in range(4):
        q = (t * 0.8 + i / 4) % 1
        ol(ctx, 5, AQUA, 1 - q)
        ctx.move_to(1460 + i * 90, 600 + q * 120)
        ctx.curve_to(1480 + i * 90, 640 + q * 120, 1440 + i * 90, 680 + q * 120, 1460 + i * 90, 720 + q * 120)
        ctx.stroke()
    tag(ctx, "BUILT-IN AIR CONDITIONER", 1590, 230, 30, FOAM, DEEP, ap(u, line, "conditioner", 0.25))
    title(ctx, "HOT", 360, 1000, 70, RED, 1 - kc)
    title(ctx, "COOL", 1060, 1000, 70, DEEP, kc)


@scene
def wa_you_leak(ctx, u, t, line):
    """You stand still while three leaks show up: sweat drops, a bathroom icon, and wisps on every out-breath."""
    wash(ctx, t, 0.05, seed=25)
    person(ctx, 900, 1000, 170, t, level=0.6 - 0.02 * u, sweat=ap(u, line, "sweat", 0.45))
    tag(ctx, "SWEAT", 1260, 360, 32, FOAM, DEEP, ap(u, line, "sweat", 0.45))
    kb = ap(u, line, "bathroom", 0.7)
    box(ctx, 1320, 600, 220, 260, 30, (1, 1, 1), kb, 4)
    if kb > 0:
        disc(ctx, 1430, 690, 50, AQUA, kb, 4)
        title(ctx, "WC", 1430, 820, 50, DEEP, kb, outline=False)
    kbr = ap(u, line, "breathe", 0.92)
    for i in range(4):
        q = (t * 0.7 + i / 4) % 1
        ol(ctx, 5, (0.6, 0.8, 0.95), kbr * (1 - q))
        x0, y0 = 900 - 130 - q * 260, 1000 - 170 * 4.0 + 40 - q * 40
        ctx.move_to(x0, y0)
        ctx.curve_to(x0 - 40, y0 - 30, x0 - 80, y0 + 30, x0 - 120, y0)
        ctx.stroke()
    tag(ctx, "EVERY BREATH", 450, 300, 32, FOAM, DEEP, kbr)
    title(ctx, "LEAKING ALL DAY", 960, 160, 70, DEEP, ap(u, line, "leaking", 0.12))


@scene
def wa_you_breath(ctx, u, t, line):
    """A cold blue window; your face breathes on it and a foggy patch blooms, made of tiny water droplets (zoom bubble)."""
    wash(ctx, t, 0.0, seed=26, base=(0.86, 0.92, 0.98))
    box(ctx, 700, 160, 900, 760, 20, (0.75, 0.86, 0.96), 1, 8)
    ol(ctx, 8, INKT, 1)
    ctx.move_to(1150, 160)
    ctx.line_to(1150, 920)
    ctx.move_to(700, 540)
    ctx.line_to(1600, 540)
    ctx.stroke()
    for i in range(12):
        rnd = random.Random(i)
        x, y = rnd.uniform(720, 1580), rnd.uniform(180, 900)
        disc(ctx, x, y, rnd.uniform(4, 10), (1, 1, 1), 0.8, 0)
    kf = seg(u, cue(line, "breathe", 0.2), cue(line, "fog", 0.5))
    fx, fy = 960, 640
    g = cairo.RadialGradient(fx, fy, 10, fx, fy, 300 * kf + 1)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.8 * kf)
    g.add_color_stop_rgba(1, 1, 1, 1, 0)
    ctx.set_source(g)
    ctx.arc(fx, fy, 300 * kf + 1, 0, 2 * math.pi)
    ctx.fill()
    person(ctx, 400, 1140, 160, t, level=0.6, lean=0.5)
    kz = ap(u, line, "water", 0.55, 0.1)
    if kz > 0:
        disc(ctx, 1450, 760, 170 * kz, (1, 1, 1), 1, 5)
        for i in range(14):
            rnd = random.Random(40 + i)
            drop(ctx, 1450 + rnd.uniform(-110, 110) * kz, 760 + rnd.uniform(-110, 110) * kz, 34 * kz, AQUA, 1, 2)
        tag(ctx, "TINY WATER DROPS", 1450, 980, 30, FOAM, DEEP, kz)
    tag(ctx, "COLD WINDOW", 1150, 110, 30, FOAM, DEEP, 1)


@scene
def wa_you_kidneys(ctx, u, t, line):
    """Two big kidneys work like filters: a tide of blood pours through (150 quarts) and only a trickle becomes urine."""
    wash(ctx, t, 0.02, seed=27)
    for side in (-1, 1):
        kidney(ctx, 960 + side * 230, 520, 340, 1, flip=side)
    for i in range(16):
        q = (t * 0.5 + i / 16) % 1
        x = lerp(150, 760, q) if i % 2 == 0 else lerp(1770, 1160, q)
        disc(ctx, x, 520 + 60 * math.sin(i), 20, RED, 0.9, 2)
    k150 = seg(u, cue(line, "hundred", 0.3) - 0.05, cue(line, "quarts", 0.4))
    title(ctx, f"{int(150 * k150)} QUARTS / DAY", 960, 230, 80, RED, 0.3 + 0.7 * k150)
    ku = ap(u, line, "urine", 0.9, 0.15)
    for i in range(4):
        q = (t + i / 4) % 1
        drop(ctx, 960, 760 + q * 180, 40, (0.98, 0.9, 0.45), ku * (1 - q), 2)
    tag(ctx, "ONLY 1-2 QUARTS BECOME URINE", 960, 1000, 34, FOAM, DEEP, ku)


@scene
def wa_you_question(ctx, u, t, line):
    """A faucet pouring into your body gets twisted shut; the flow shrinks to a last drip, then a big '0'."""
    wash(ctx, t, 0.05, seed=28)
    k0 = seg(u, cue(line, "drops", 0.6), cue(line, "zero", 0.9))
    box(ctx, 760, 150, 420, 90, 30, (0.75, 0.78, 0.82), 1, 5)
    box(ctx, 1080, 240, 90, 120, 20, (0.75, 0.78, 0.82), 1, 5)
    ctx.save()
    ctx.translate(900, 130)
    ctx.rotate(k0 * 2.5)
    box(ctx, -110, -24, 220, 48, 24, RED, 1, 4)
    ctx.restore()
    wflow = 60 * (1 - k0)
    if wflow > 2:
        box(ctx, 1125 - wflow / 2, 360, wflow, 380, wflow / 2, AQUA, 0.85, 3)
    else:
        q = (t * 1.2) % 1
        drop(ctx, 1125, 380 + q * 300, 50, AQUA, 1 - q, 3)
    person(ctx, 1125, 1060, 70, t, level=0.6, face="wow" if k0 > 0.5 else "calm")
    title(ctx, "0", 520, 760, 400 * k0 + 1, RED, k0)
    tag(ctx, "WATER IN", 520, 380, 34, FOAM, DEEP, 1 - 0.5 * k0)


# ======================================================================= THE FIRST HOURS
@scene
def wa_hr_start(ctx, u, t, line):
    """A big stopwatch starts ticking; you shrug on a sofa, totally normal, the clock hands spinning hours by."""
    wash(ctx, t, 0.08, seed=31)
    floor(ctx, 930, 0.05)
    box(ctx, 200, 640, 760, 220, 60, (0.55, 0.72, 0.85), 1, 5)
    box(ctx, 200, 560, 120, 300, 50, (0.55, 0.72, 0.85), 1, 5)
    box(ctx, 840, 560, 120, 300, 50, (0.55, 0.72, 0.85), 1, 5)
    person(ctx, 580, 860, 120, t, level=0.6, face="happy", arms=0.3 + 0.1 * math.sin(t * 2))
    hrs = 4 * seg(u, 0.1, 1)
    clock(ctx, 1400, 460, 260, hrs, label=f"HOUR {max(1, int(hrs + 1))}")
    title(ctx, "TOTALLY NORMAL", 580, 220, 64, DEEP, ap(u, line, "normal", 0.85))


@scene
def wa_hr_alarm(ctx, u, t, line):
    """Inside your head: tiny sensors sniff salty blood, a dial creeps up, and a red THIRST switch flips on."""
    wash(ctx, t, 0.12, seed=32)
    brain(ctx, 620, 520, 640)
    for i in range(3):
        bx, by = 520 + i * 100, 640
        disc(ctx, bx, by, 26, (0.98, 0.85, 0.3), 1, 3)
        for e in (-8, 8):
            disc(ctx, bx + e, by - 5, 4, INKT, 1, 0)
    ks = seg(u, cue(line, "saltier", 0.55) - 0.1, cue(line, "saltier", 0.55) + 0.05)
    box(ctx, 380, 820, 520, 70, 35, (0.98, 0.78, 0.80), 1, 4)
    rnd = random.Random(5)
    for i in range(int(10 + 30 * ks)):
        x = 400 + ((rnd.uniform(0, 480) + t * 120) % 480)
        disc(ctx, x, 855 + rnd.uniform(-20, 20), 5, (1, 1, 1), 1, 1)
    tag(ctx, "SALTIER BLOOD", 640, 940, 30, FOAM, DEEP, ks)
    kt = seg(u, cue(line, "thirst", 0.95) - 0.03, cue(line, "thirst", 0.95) + 0.04)
    box(ctx, 1250, 340, 320, 440, 40, (1, 1, 1), 1, 5)
    ctx.save()
    ctx.translate(1410, 560)
    ctx.rotate(lerp(0.6, -0.6, kt))
    box(ctx, -30, -140, 60, 160, 30, RED if kt > 0.5 else (0.7, 0.7, 0.75), 1, 4)
    ctx.restore()
    title(ctx, "THIRST", 1410, 280, 80, RED, kt)
    tag(ctx, "SWITCH", 1410, 840, 28, FOAM, DEEP, ap(u, line, "switch", 0.85))


@scene
def wa_hr_you(ctx, u, t, line):
    """Talks to you: a finger points out of the screen, a little calendar card flips 'THIS MORNING? YESTERDAY?'."""
    wash(ctx, t, 0.1, seed=33)
    person(ctx, 520, 1000, 160, t, level=0.58, arms=0.0)
    ol(ctx, 26, INKT, 1)
    ctx.move_to(700, 560)
    ctx.line_to(900, 520)
    ctx.stroke()
    disc(ctx, 920, 516, 34, (0.93, 0.97, 1.0), 1, 5)
    title(ctx, "YOU?", 1120, 300, 120, DEEP, pop(u, cue(line, "you", 0.25) - 0.05))
    for i, (w, d, s) in enumerate((("morning", 0.6, "THIS MORNING?"), ("yesterday", 0.75, "YESTERDAY?"))):
        k = pop(u, cue(line, w, d) - 0.04)
        ctx.save()
        ctx.translate(1300 + i * 120, 560 + i * 200)
        ctx.rotate(-0.05 + i * 0.1)
        ctx.scale(k, k)
        box(ctx, -260, -70, 520, 140, 30, (1, 1, 1), 1, 4)
        title(ctx, s, 0, 20, 48, DEEP, 1, outline=False, max_w=480)
        ctx.restore()
    glass(ctx, 1000, 980, 120, 180, 0.3 + 0.1 * math.sin(t), t)


@scene
def wa_hr_late(ctx, u, t, line):
    """A race: the thirst alarm arrives late; a gauge already reads 1-2% water lost when the alarm bell finally rings."""
    wash(ctx, t, 0.15, seed=34)
    kl = seg(u, cue(line, "one", 0.6) - 0.15, cue(line, "two", 0.7))
    gauge(ctx, 620, 760, 400, 2 * kl)
    kb = ap(u, line, "thirsty", 0.35)
    bx, by = 1400, 450
    ctx.save()
    ctx.translate(bx, by)
    ctx.rotate(0.25 * math.sin(t * 25) * kb)
    blob(ctx, [(-110, 80), (-90, -40), (0, -110), (90, -40), (110, 80)], (0.98, 0.8, 0.3), 1, 5)
    disc(ctx, 0, 100, 24, (0.98, 0.8, 0.3), 1, 4)
    ctx.restore()
    title(ctx, "TOO LATE!", 1400, 760, 70, RED, ap(u, line, "already", 0.6))
    tag(ctx, "ALREADY 1-2% DOWN", 1400, 860, 32, FOAM, DEEP, ap(u, line, "percent", 0.85))


@scene
def wa_hr_save(ctx, u, t, line):
    """Your kidneys hug a bucket of water drops tight; a bathroom-visit counter ticks down: 5, 4, 3..."""
    wash(ctx, t, 0.18, seed=35)
    k = ap(u, line, "holding", 0.45, 0.12)
    kidney(ctx, 700, 560, 380, 1, flip=1)
    for i in range(9):
        a = i / 9 * 2 * math.pi + t
        drop(ctx, 720 + 90 * math.cos(a) * (1 - 0.5 * k), 560 + 120 * math.sin(a) * (1 - 0.5 * k), 50, AQUA, 1, 2)
    for side in (-1, 1):
        ol(ctx, 26, INKT, k)
        ctx.move_to(700 + side * 220, 480)
        ctx.curve_to(700 + side * 160, 380, 700 - side * 40, 400, 720, 470)
        ctx.stroke()
    n = 5 - int(4 * seg(u, cue(line, "less", 0.85) - 0.2, 1))
    box(ctx, 1220, 320, 420, 420, 40, (1, 1, 1), 1, 5)
    title(ctx, str(n), 1430, 640, 260, DEEP, 1, outline=False)
    tag(ctx, "BATHROOM TRIPS", 1430, 800, 32, FOAM, DEEP, 1)
    title(ctx, "SAVE EVERY DROP!", 700, 200, 64, DEEP, ap(u, line, "fights", 0.12))


@scene
def wa_hr_color(ctx, u, t, line):
    """A row of six cups slides along from pale yellow to deep amber; a warning light blinks over the darkest one."""
    wash(ctx, t, 0.2, seed=36)
    cols = [(0.98, 0.97, 0.80), (0.98, 0.94, 0.62), (0.98, 0.86, 0.40), (0.95, 0.76, 0.28), (0.88, 0.62, 0.20), (0.75, 0.45, 0.12)]
    kd = seg(u, cue(line, "darker", 0.2) - 0.05, cue(line, "amber", 0.6))
    for i, c in enumerate(cols):
        x = 360 + i * 240
        k = seg(kd, i / 6 - 0.05, i / 6 + 0.1)
        ctx.save()
        tl, tr, bl, br = (x - 90, 500), (x + 90, 500), (x - 70, 820), (x + 70, 820)
        ctx.new_path()
        ctx.move_to(*tl)
        ctx.line_to(*tr)
        ctx.line_to(*br)
        ctx.line_to(*bl)
        ctx.close_path()
        ctx.set_source_rgba(1, 1, 1, 0.6)
        ctx.fill_preserve()
        ctx.clip()
        wave_fill(ctx, x - 100, x + 100, 560, 830, t, c, 0.3 + 0.7 * k, amp=4, lw=1)
        ctx.restore()
        ctx.new_path()
        ctx.move_to(*tl)
        ctx.line_to(*bl)
        ctx.line_to(*br)
        ctx.line_to(*tr)
        ol(ctx, 4, INKT, 1)
        ctx.stroke()
    tag(ctx, "PALE YELLOW", 360, 900, 30, FOAM, DEEP, ap(u, line, "pale", 0.45))
    tag(ctx, "DEEP AMBER", 1560, 900, 30, FOAM, RUST, ap(u, line, "amber", 0.6))
    kw = ap(u, line, "warning", 0.9)
    if kw > 0:
        on = math.sin(t * 10) > 0
        disc(ctx, 1560, 330, 80, (1, 0.35, 0.25) if on else (0.6, 0.2, 0.15), kw, 6)
        title(ctx, "!", 1560, 365, 100, (1, 1, 1), kw, outline=False)
    title(ctx, "DARKER", 700, 330, 80, AMBER, ap(u, line, "darker", 0.2))


@scene
def wa_hr_focus(ctx, u, t, line):
    """You at a desk doing a puzzle; at 2% the puzzle pieces drift apart and a simple 2+2 sum gets a question mark."""
    wash(ctx, t, 0.25, seed=37)
    floor(ctx, 940, 0.2)
    table(ctx, 260, 1100, 760)
    person(ctx, 480, 940, 120, t, level=0.5, face="sad" if u > 0.5 else "calm")
    kd = seg(u, cue(line, "slip", 0.3) - 0.05, 1)
    for i in range(6):
        px = 760 + (i % 3) * 80 + kd * 60 * math.cos(i * 2 + t * 0.5)
        py = 680 + (i // 3) * 60 + kd * 40 * math.sin(i * 3 + t * 0.5)
        box(ctx, px, py, 72, 52, 10, [AQUA, RED, LEAF, (0.98, 0.8, 0.3), DEEP, AMBER][i], 1, 3)
    title(ctx, "2%", 1450, 300, 160, AMBER, ap(u, line, "two", 0.1))
    box(ctx, 1230, 450, 440, 240, 30, (1, 1, 1), 1, 4)
    title(ctx, "2 + 2 = ?", 1450, 600, 80, DEEP, 1, outline=False)
    tag(ctx, "ATTENTION + PROBLEM SOLVING: WORSE", 1450, 780, 30, FOAM, RED, ap(u, line, "attention", 0.55))


# ======================================================================= DAY ONE
@scene
def wa_d1_mouth(ctx, u, t, line):
    """A big cartoon mouth: the pink tongue dries and cracks, strings of sticky spit stretch, the last swallow struggles."""
    wash(ctx, t, 0.35, seed=41)
    kd = seg(u, 0.05, cue(line, "dry", 0.4))
    tongue = mix((0.95, 0.5, 0.55), (0.85, 0.6, 0.5), kd)
    blob(ctx, [(560, 520), (960, 380), (1360, 520), (960, 820)], (0.55, 0.15, 0.2), 1, 6)
    blob(ctx, [(700, 640), (960, 560), (1220, 640), (960, 780)], tongue, 1, 5)
    for i in range(6):
        box(ctx, 680 + i * 95, 450 - 10 * math.sin(i), 70, 60, 14, (1, 1, 1), 1, 3)
    if kd > 0.4:
        cracks(ctx, 760, 600, 1160, 740, kd, seed=4, n=6)
    ks = ap(u, line, "sticky", 0.3)
    for i in range(3):
        x = 800 + i * 160
        ol(ctx, 3, (1, 1, 1), ks)
        ctx.move_to(x, 470)
        ctx.curve_to(x - 10, 540 + 10 * math.sin(t * 3 + i), x + 10, 560, x, 620)
        ctx.stroke()
    title(ctx, "DAY 1", 300, 220, 90, AMBER, 1)
    tag(ctx, "STICKY  •  DRY", 960, 950, 36, FOAM, RUST, ks)


@scene
def wa_d1_headache(ctx, u, t, line):
    """Your head with a throbbing red ring that pulses harder; a gauge needle jumps to 3-4%."""
    wash(ctx, t, 0.38, seed=42)
    kp = ap(u, line, "pound", 0.85, 0.1)
    person(ctx, 700, 1250, 260, t, level=0.45, d=0.35, face="sad")
    for i in range(3):
        r = 200 + i * 60 + 30 * math.sin(t * (6 + 4 * kp))
        ol(ctx, 10, RED, (0.35 + 0.5 * kp) * (1 - i / 3))
        ctx.arc(700, 210 + 1250 - 260 * 4.0 - 210, r, 0, 2 * math.pi)
        ctx.stroke()
    gauge(ctx, 1450, 760, 320, 3.5 * seg(u, 0.2, cue(line, "four", 0.6)))
    title(ctx, "POUND! POUND!", 1450, 260, 70, RED, kp)


@scene
def wa_d1_tired(ctx, u, t, line):
    """You slump in a chair, battery icon draining to red; a plate of food slides away untouched."""
    wash(ctx, t, 0.4, seed=43)
    floor(ctx, 920, 0.35)
    person(ctx, 640, 920, 140, t, level=0.42, d=0.35, face="sad", lean=-0.25 * seg(u, 0, 0.4))
    kb = seg(u, 0.05, 0.6)
    box(ctx, 1150, 280, 420, 200, 30, (1, 1, 1), 1, 6)
    box(ctx, 1570, 340, 30, 80, 10, INKT, 1, 0)
    lvl = 1 - kb
    box(ctx, 1170, 300, max(30, 380 * lvl), 160, 20, LEAF if lvl > 0.4 else RED, 1, 0)
    tag(ctx, "WEAK  •  TIRED", 1360, 540, 34, FOAM, RUST, ap(u, line, "weak", 0.15))
    kh = ap(u, line, "hungry", 0.8)
    px = lerp(1200, 1500, kh)
    disc(ctx, px, 800, 110, (1, 1, 1), 1, 5)
    disc(ctx, px - 30, 790, 40, (0.85, 0.45, 0.3), 1, 3)
    disc(ctx, px + 35, 810, 30, LEAF, 1, 3)
    tag(ctx, "NOT HUNGRY", px, 960, 30, FOAM, DEEP, kh)


@scene
def wa_d1_night(ctx, u, t, line):
    """Night bedroom: you toss in bed under a moon window, a clock reads 3 AM, cracked lips close-up bubble."""
    wash(ctx, t, 0.45, seed=44, base=(0.18, 0.22, 0.36), strength=0.4)
    box(ctx, 1400, 140, 340, 300, 20, (0.10, 0.14, 0.28), 1, 6)
    disc(ctx, 1570, 290, 70, (0.98, 0.95, 0.8), 1, 3)
    box(ctx, 200, 640, 1000, 160, 40, (0.45, 0.5, 0.7), 1, 5)
    box(ctx, 160, 520, 80, 340, 30, (0.55, 0.4, 0.3), 1, 5)
    ctx.save()
    ctx.translate(700, 640)
    ctx.rotate(-math.pi / 2 + 0.1 * math.sin(t * 2))
    person(ctx, 0, 0, 80, t, level=0.4, d=0.45, face="sad")
    ctx.restore()
    blob(ctx, [(240, 700), (700, 600), (1180, 700), (1150, 760), (260, 760)], (0.6, 0.65, 0.85), 1, 4)
    clock(ctx, 1570, 620, 100, 3, label="3 AM")
    kl = ap(u, line, "lips", 0.5, 0.1)
    if kl > 0:
        disc(ctx, 980, 330, 170 * kl, (1, 1, 1), 1, 5)
        blob(ctx, [(880, 330), (980, 290), (1080, 330), (980, 370)], (0.85, 0.45, 0.45), kl, 4)
        cracks(ctx, 900, 300, 1060, 360, kl, seed=8, n=5)
    tag(ctx, "SANDPAPER SWALLOW", 980, 560, 30, FOAM, RUST, ap(u, line, "swallow", 0.85))


@scene
def wa_d1_hot(ctx, u, t, line):
    """Hot desert sun blazes; you sweat buckets - a measuring jug beside you fills to 1.5 liters while a clock spins one hour."""
    wash(ctx, t, 0.6, seed=45)
    sun(ctx, 1650, 180, 110, t=t)
    dunes(ctx, 820, t, 1, 0.6)
    person(ctx, 640, 980, 150, t, level=0.5, d=0.4, sweat=1.0, face="sad")
    kj = seg(u, cue(line, "sweat", 0.6) - 0.05, cue(line, "hour", 0.95))
    glass(ctx, 1100, 980, 220, 340, 0.1 + 0.8 * kj, t)
    tag(ctx, f"{1.5 * kj:.1f} LITERS", 1100, 560, 36, FOAM, DEEP, 0.3 + 0.7 * kj)
    clock(ctx, 1450, 640, 110, kj, label="1 HOUR")
    title(ctx, "WAY FASTER IN HEAT", 760, 220, 70, RUST, ap(u, line, "faster", 0.3))


@scene
def wa_d1_car(ctx, u, t, line):
    """A parked car glowing hot under the sun with a warning thermometer; an athlete pants on a scorching track."""
    wash(ctx, t, 0.6, seed=46)
    sun(ctx, 620, 170, 90, t=t)
    floor(ctx, 860, 0.7)
    cx, cy = 560, 860
    blob(ctx, [(cx - 300, cy - 40), (cx - 260, cy - 160), (cx - 100, cy - 260), (cx + 140, cy - 260), (cx + 260, cy - 150),
               (cx + 320, cy - 40)], (0.85, 0.3, 0.3), 1, 5)
    box(ctx, cx - 140, cy - 240, 220, 90, 20, (0.8, 0.9, 0.98), 1, 4)
    for wx in (cx - 180, cx + 180):
        disc(ctx, wx, cy - 20, 60, INKT, 1, 0)
        disc(ctx, wx, cy - 20, 26, (0.7, 0.7, 0.75), 1, 0)
    for i in range(5):
        ol(ctx, 4, (1, 0.5, 0.3), 0.6)
        x = cx - 200 + i * 100
        ctx.move_to(x, cy - 300)
        ctx.curve_to(x + 15, cy - 340, x - 15, cy - 380, x + 5 * math.sin(t * 5 + i), cy - 420)
        ctx.stroke()
    tag(ctx, "NEVER LEAVE A CHILD IN A HOT CAR", 560, 980, 30, (1, 0.9, 0.85), RED, ap(u, line, "car", 0.2))
    ka = ap(u, line, "athlete", 0.4)
    person(ctx, 1380, 860, 130, t, level=0.45, d=0.5, sweat=ka, face="sad", lean=0.3 * math.sin(t * 6) * ka, arms=0.2)
    kh = ap(u, line, "hours", 0.9)
    title(ctx, "IN JUST HOURS", 1380, 300, 70, RED, kh)


@scene
def wa_mid_sub(ctx, u, t, line):
    """Mid-video break: you hold the pushed-away bottle at arm's length, sweating, and give a hopeful thumbs up."""
    wash(ctx, t, 0.4, seed=47)
    person(ctx, 760, 980, 160, t, level=0.45, d=0.35, arms=0.8 + 0.15 * math.sin(t * 6), face="happy")
    bottle(ctx, 1150 + 20 * math.sin(t * 2), 760, 260, level=0.85, t=t, rot=0.2 * math.sin(t))
    title(ctx, "STILL HOLDING OUT?", 960, 220, 76, DEEP, ap(u, line, "holding", 0.25))
    tag(ctx, "THIRSTY FOR SCIENCE", 1350, 420, 32, FOAM, DEEP, ap(u, line, "science", 0.55))


# ======================================================================= DAY TWO
@scene
def wa_d2_blood(ctx, u, t, line):
    """Inside a blood vessel: red cells float freely in juice-like plasma, then crowd up thick like a smoothie."""
    wash(ctx, t, 0.6, seed=51)
    title(ctx, "DAY 2", 300, 200, 90, AMBER, 1)
    kt = seg(u, cue(line, "thicker", 0.5) - 0.1, cue(line, "smoothie", 0.8))
    box(ctx, -20, 380, W + 40, 420, 0, mix((0.98, 0.8, 0.8), (0.75, 0.25, 0.25), kt), 1, 6)
    rnd = random.Random(7)
    n = int(18 + 50 * kt)
    sp = 200 * (1 - 0.7 * kt)
    for i in range(n):
        x = (rnd.uniform(0, W) + t * sp) % (W + 100) - 50
        y = rnd.uniform(420, 760)
        disc(ctx, x, y, 34, RED, 1, 3)
        disc(ctx, x, y, 12, (0.7, 0.15, 0.2), 1, 0)
    for i, (w, d, lab, x) in enumerate((("juice", 0.95, "JUICE", 480), ("smoothie", 0.8, "SMOOTHIE", 1440))):
        tag(ctx, lab, x, 900, 36, FOAM, DEEP if i == 0 else RED, ap(u, line, w, d) if i else 1 - kt)
    title(ctx, "THICKER BLOOD", 1250, 220, 70, RED, ap(u, line, "thicker", 0.5))


@scene
def wa_d2_heart(ctx, u, t, line):
    """A heart pumps thick blood uphill with effort; a heart-rate monitor line speeds up; BPM climbs."""
    wash(ctx, t, 0.62, seed=52)
    kf = seg(u, 0.1, cue(line, "faster", 0.6))
    rate = 1.2 + 2.0 * kf
    beat = 1 + 0.12 * max(0, math.sin(t * rate * 2 * math.pi)) ** 4
    heart(ctx, 560, 520, 300 * beat)
    for side in (-1, 1):
        drop(ctx, 560 + side * 220, 300, 50, AQUA, 0.6 * (1 - kf), 2)
    box(ctx, 960, 400, 820, 340, 30, (0.08, 0.16, 0.2), 1, 5)
    ol(ctx, 5, (0.4, 1.0, 0.6), 1)
    for i in range(161):
        x = 980 + i * 4.9
        ph = (i / 160 * 4 * rate + t * rate) % 1
        y = 570 - (160 if 0.48 < ph < 0.52 else (-40 if 0.52 < ph < 0.56 else 0))
        (ctx.move_to if i == 0 else ctx.line_to)(x, y)
    ctx.stroke()
    bpm = int(70 + 45 * kf)
    title(ctx, f"{bpm} BPM", 1370, 860, 80, RED, 1)
    tag(ctx, "WORKING HARDER", 560, 860, 32, FOAM, RUST, ap(u, line, "harder", 0.45))


@scene
def wa_d2_dizzy(ctx, u, t, line):
    """You stand up and the whole room tilts and spins with stars around your head; gauge reaches 5-8%."""
    wash(ctx, t, 0.65, seed=53)
    ks = ap(u, line, "spins", 0.3, 0.15)
    ctx.save()
    ctx.translate(700, 560)
    ctx.rotate(0.12 * math.sin(t * 3) * ks)
    ctx.translate(-700, -560)
    floor(ctx, 920, 0.6)
    box(ctx, 200, 260, 260, 360, 10, (0.85, 0.75, 0.6), 1, 5)
    box(ctx, 980, 300, 200, 160, 10, (0.75, 0.85, 0.95), 1, 5)
    person(ctx, 700, 920, 140, t, level=0.38, d=0.55, face="dizzy" if ks > 0.3 else "calm", lean=0.25 * math.sin(t * 4) * ks)
    ctx.restore()
    for i in range(5):
        a = t * 3 + i * 2 * math.pi / 5
        x, y = 700 + 130 * math.cos(a), 920 - 140 * 4.0 - 100 + 40 * math.sin(a)
        drop(ctx, x, y, 30, (0.98, 0.85, 0.3), ks, 2, shine=False)
    gauge(ctx, 1450, 760, 320, 6.5 * seg(u, 0.25, cue(line, "eight", 0.65)))
    tag(ctx, "DIZZY  •  EXHAUSTED", 1450, 260, 34, FOAM, RUST, ap(u, line, "dizziness", 0.8))


@scene
def wa_d2_mood(ctx, u, t, line):
    """A buzzing fly, a dripping-dry tap and a phone ping each make you angrier: a grumpy cloud swells over your head."""
    wash(ctx, t, 0.66, seed=54)
    person(ctx, 900, 1000, 160, t, level=0.36, d=0.58, face="sad")
    kc = seg(u, 0.1, 0.9)
    blob(ctx, [(900 - 200 * kc, 110), (900, 40), (900 + 200 * kc, 110), (900 + 160 * kc, 190), (900 - 160 * kc, 190)],
         (0.45, 0.45, 0.5), 0.3 + 0.7 * kc, 4)
    if kc > 0.5:
        ol(ctx, 6, (0.98, 0.85, 0.3), 1)
        ctx.move_to(890, 195)
        ctx.line_to(860, 230)
        ctx.line_to(900, 230)
        ctx.line_to(870, 255)
        ctx.stroke()
    fx, fy = 1300 + 120 * math.cos(t * 4), 400 + 80 * math.sin(t * 7)
    disc(ctx, fx, fy, 14, INKT, ap(u, line, "tiny", 0.85) * 0.8 + 0.2, 0)
    for e in (-1, 1):
        disc(ctx, fx + e * 12, fy - 10, 10, (0.9, 0.95, 1.0), 0.8, 2)
    title(ctx, "GRRR!", 1350, 760, 90, RED, ap(u, line, "cranky", 0.2))
    tag(ctx, "CRANKY  •  IRRITABLE", 440, 400, 32, FOAM, RUST, ap(u, line, "irritable", 0.45))


@scene
def wa_d2_cells(ctx, u, t, line):
    """Microscope circle: plump round cells wrinkle and shrink as arrows pull water out of them into the blood."""
    wash(ctx, t, 0.68, seed=55)
    disc(ctx, 760, 560, 400, (0.96, 0.95, 0.9), 1, 10)
    ctx.save()
    ctx.arc(760, 560, 395, 0, 2 * math.pi)
    ctx.clip()
    ks = seg(u, cue(line, "shrinking", 0.3) - 0.05, 1)
    cells(ctx, 400, 200, 720, 720, ks, t, 1, n=14, d=0.6 * ks)
    ctx.restore()
    for i in range(4):
        q = (t * 0.6 + i / 4) % 1
        drop(ctx, lerp(1000, 1400, q), 400 + i * 90, 40, AQUA, (1 - q) * ap(u, line, "pulled", 0.6), 2)
    box(ctx, 1450, 330, 360, 420, 40, (0.98, 0.8, 0.8), 1, 5)
    tag(ctx, "TO YOUR BLOOD", 1630, 800, 30, FOAM, RED, ap(u, line, "blood", 0.85))
    tag(ctx, "CELLS SHRINK", 760, 1010, 34, FOAM, RUST, ap(u, line, "shrinking", 0.3))


@scene
def wa_d2_brain(ctx, u, t, line):
    """Your brain inside the skull shrinks a little from the walls; a thought bubble turns foggy and slow-moving."""
    wash(ctx, t, 0.7, seed=56)
    disc(ctx, 700, 560, 380, (0.98, 0.95, 0.88), 1, 8)
    ks = seg(u, cue(line, "shrink", 0.2) - 0.05, cue(line, "shrink", 0.2) + 0.3)
    brain(ctx, 700, 560, 560, shrink=ks, col=mix((0.98, 0.70, 0.75), (0.85, 0.6, 0.55), ks))
    kf = ap(u, line, "foggy", 0.75, 0.15)
    bx = 1400
    blob(ctx, [(bx - 260, 450), (bx - 160, 300), (bx + 40, 280), (bx + 240, 360), (bx + 260, 520), (bx + 80, 620), (bx - 180, 600)],
         (1, 1, 1), 1, 5)
    for i in range(int(8 * kf)):
        rnd = random.Random(i)
        disc(ctx, bx + rnd.uniform(-200, 200), 450 + rnd.uniform(-120, 120), rnd.uniform(40, 80), (0.8, 0.8, 0.85), 0.5 * kf, 0)
    title(ctx, "IDEA", bx + 30 * math.sin(t * 0.5) * (1 - kf), 480, 70, DEEP, 1 - 0.6 * kf, outline=False)
    tag(ctx, "FOGGY & SLOW", bx, 760, 34, FOAM, RUST, kf)


@scene
def wa_d2_guess(ctx, u, t, line):
    """Game-show guess: three doors - HEART, BRAIN, KIDNEYS - light up one by one; a spotlight sweeps across them."""
    wash(ctx, t, 0.72, seed=57)
    title(ctx, "YOUR GUESS?", 960, 200, 90, DEEP, ap(u, line, "guess", 0.1))
    items = (("heart", 0.55, "HEART", RED), ("brain", 0.68, "BRAIN", (0.98, 0.7, 0.75)), ("kidneys", 0.8, "KIDNEYS", (0.75, 0.35, 0.4)))
    sx = 960 + 520 * math.sin(t * 1.6)
    g = cairo.RadialGradient(sx, 600, 10, sx, 600, 300)
    g.add_color_stop_rgba(0, 1, 1, 0.8, 0.5)
    g.add_color_stop_rgba(1, 1, 1, 0.8, 0)
    ctx.set_source(g)
    ctx.paint()
    for i, (w, d, lab, c) in enumerate(items):
        x = 440 + i * 520
        k = 0.6 + 0.4 * ap(u, line, w, d)
        box(ctx, x - 200, 320, 400, 560, 30, (1, 1, 1), k, 5)
        if i == 0:
            heart(ctx, x, 560, 150, a=k)
        elif i == 1:
            brain(ctx, x, 560, 300, a=k)
        else:
            kidney(ctx, x - 50, 560, 150, k, flip=-1)
            kidney(ctx, x + 50, 560, 150, k, flip=1)
        tag(ctx, lab, x, 800, 34, FOAM, DEEP, k)
    tag(ctx, "HOLD THAT THOUGHT", 960, 980, 34, FOAM, DEEP, ap(u, line, "hold", 0.9))


# ======================================================================= DAY THREE
@scene
def wa_d3_kidneys(ctx, u, t, line):
    """DANGER ZONE banner; the kidneys (the answer!) glow red, their filter drips slower and slower to nothing."""
    wash(ctx, t, 0.85, seed=61)
    title(ctx, "DAY 3", 300, 200, 90, RUST, 1)
    kz = ap(u, line, "danger", 0.25)
    box(ctx, 560, 120, 1200, 140, 30, (0.98, 0.85, 0.3), kz, 6)
    for i in range(10):
        ol(ctx, 20, INKT, kz)
        x = 580 + i * 120
        ctx.move_to(x, 255)
        ctx.line_to(x + 60, 125)
        ctx.stroke()
    title(ctx, "DANGER ZONE", 1160, 225, 80, RED, kz)
    kk = ap(u, line, "kidneys", 0.85)
    for side in (-1, 1):
        kidney(ctx, 960 + side * 220, 620, 320, 1, flip=side, col=mix((0.75, 0.35, 0.4), (0.95, 0.2, 0.2), kk))
    if kk > 0:
        g = cairo.RadialGradient(960, 620, 50, 960, 620, 500)
        g.add_color_stop_rgba(0, 1, 0.2, 0.1, 0.25 * kk * (0.6 + 0.4 * math.sin(t * 6)))
        g.add_color_stop_rgba(1, 1, 0.2, 0.1, 0)
        ctx.set_source(g)
        ctx.paint()
    q = (t * 0.3) % 1
    drop(ctx, 960, 820 + q * 120, 36, (0.85, 0.6, 0.2), (1 - q) * (1 - 0.8 * kk), 2)
    tag(ctx, "THE ANSWER: KIDNEYS", 960, 1000, 34, FOAM, RED, kk)


@scene
def wa_d3_confused(ctx, u, t, line):
    """Your shadow splits into blurry doubles, signs in the room scramble their letters; gauge needle hits 10%."""
    wash(ctx, t, 0.86, seed=62)
    kc = seg(u, 0.1, cue(line, "confused", 0.55))
    for i in range(3):
        off = (i - 1) * 40 * kc * math.sin(t * 2 + i)
        person(ctx, 660 + off, 1000, 150, t, level=0.3, d=0.8, face="dizzy", a=1.0 if i == 1 else 0.35 * kc)
    words = "EXIT" if kc < 0.5 else "XTIE"
    box(ctx, 340, 200, 300, 120, 20, LEAF, 1, 4)
    title(ctx, words, 490, 285, 70, (1, 1, 1), 1, outline=False)
    gauge(ctx, 1450, 760, 320, 10 * seg(u, 0.2, cue(line, "ten", 0.15) + 0.1))
    tag(ctx, "CONFUSION", 1450, 260, 36, FOAM, RED, kc)
    tag(ctx, "EVEN A SEIZURE", 1450, 360, 30, FOAM, RED, ap(u, line, "seizure", 0.9))


@scene
def wa_d3_sweat(ctx, u, t, line):
    """The sweat taps run dry (last drop falls), and a big thermometer's red column climbs into the danger zone."""
    wash(ctx, t, 0.88, seed=63)
    sun(ctx, 300, 200, 80, t=t)
    person(ctx, 760, 1000, 160, t, level=0.25, d=0.85, face="sad")
    ks = seg(u, cue(line, "stop", 0.45) - 0.05, cue(line, "stop", 0.45) + 0.1)
    for i in range(3):
        q = (t * 0.8 + i / 3) % 1
        drop(ctx, 900 + i * 40, 380 + q * 200, 40, AQUA, (1 - q) * (1 - ks), 2)
    tag(ctx, "SWEAT: STOPPED", 1000, 300, 32, FOAM, RED, ks)
    kt = seg(u, cue(line, "temperature", 0.7) - 0.05, 1)
    tx, ty = 1500, 220
    box(ctx, tx - 50, ty, 100, 560, 50, (1, 1, 1), 1, 5)
    disc(ctx, tx, ty + 600, 90, RED, 1, 5)
    hgt = 160 + 380 * kt
    box(ctx, tx - 26, ty + 560 - hgt, 52, hgt + 20, 26, RED, 1, 0)
    for i in range(6):
        ol(ctx, 3, INKT, 1)
        ctx.move_to(tx + 50, ty + 80 + i * 80)
        ctx.line_to(tx + 80, ty + 80 + i * 80)
        ctx.stroke()
    title(ctx, "TOO HOT", tx, ty - 30, 60, RED, kt)


@scene
def wa_d3_pressure(ctx, u, t, line):
    """A blood-pressure cuff gauge whose needle sinks while a garden hose of a vessel goes thin and floppy."""
    wash(ctx, t, 0.88, seed=64)
    kp = seg(u, cue(line, "drops", 0.35) - 0.05, 1)
    cx, cy, r = 600, 600, 300
    disc(ctx, cx, cy, r, (1, 1, 1), 1, 8)
    for i in range(9):
        a = math.pi * 0.75 + i / 8 * math.pi * 1.5
        ol(ctx, 5, INKT, 1)
        ctx.move_to(cx + r * 0.8 * math.cos(a), cy + r * 0.8 * math.sin(a))
        ctx.line_to(cx + r * 0.92 * math.cos(a), cy + r * 0.92 * math.sin(a))
        ctx.stroke()
    a = math.pi * 0.75 + lerp(0.6, 0.1, kp) * math.pi * 1.5 + 0.02 * math.sin(t * 10)
    ol(ctx, 12, RED, 1)
    ctx.move_to(cx, cy)
    ctx.line_to(cx + r * 0.7 * math.cos(a), cy + r * 0.7 * math.sin(a))
    ctx.stroke()
    disc(ctx, cx, cy, 24, INKT, 1, 0)
    tag(ctx, "BLOOD PRESSURE DROPS", cx, cy + r + 70, 34, FOAM, RED, ap(u, line, "pressure", 0.25))
    th = lerp(140, 40, kp)
    pts = [(x, 560 + 60 * math.sin(x / 90 + t) * kp) for x in range(1080, 1820, 20)]
    for w, c in ((th + 12, INKT), (th, (0.95, 0.45, 0.45))):
        ol(ctx, w, c, 1)
        ctx.new_path()
        for i, p in enumerate(pts):
            (ctx.move_to if i == 0 else ctx.line_to)(*p)
        ctx.stroke()
    tag(ctx, "NOT ENOUGH BLOOD LEFT", 1450, 800, 32, FOAM, RED, ap(u, line, "enough", 0.75))


@scene
def wa_d3_organs(ctx, u, t, line):
    """Your body silhouette as a power panel: organ lights switch off one by one; a gauge needle crosses 15-25%."""
    wash(ctx, t, 0.92, seed=65)
    person(ctx, 640, 1010, 170, t, level=0.18, d=0.95, organs=["brain", "heart", "lungs", "kidneys"], face="sad")
    ko = seg(u, cue(line, "shutting", 0.2) - 0.03, cue(line, "one", 0.35) + 0.2)
    names = ["KIDNEYS", "LIVER", "BRAIN", "HEART"]
    for i, nm in enumerate(names):
        off = ko > (i + 1) / 5
        y = 260 + i * 130
        disc(ctx, 1100, y, 34, (0.5, 0.5, 0.5) if off else LEAF, 1, 4)
        tag(ctx, nm, 1260, y, 30, FOAM, DEEP, 1, anchor="l")
    gauge(ctx, 1560, 920, 260, lerp(10, 20, seg(u, 0.4, 1)), label="15-25% = FATAL")
    title(ctx, "SHUTTING DOWN", 1400, 160, 70, RED, ap(u, line, "shutting", 0.2))


@scene
def wa_d3_rule(ctx, u, t, line):
    """The famous 'RULE OF 3 DAYS' poster is stamped, then three dials (heat, health, activity) twist it around."""
    wash(ctx, t, 0.8, seed=66)
    kr = 0.55 + 0.45 * pop(u, cue(line, "rule", 0.2) - 0.03)
    ctx.save()
    ctx.translate(620, 520)
    ctx.scale(kr, kr)
    box(ctx, -330, -300, 660, 600, 30, (1, 1, 1), 1, 6)
    title(ctx, "~3 DAYS", 0, 40, 120, DEEP, 1, outline=False, max_w=600)
    title(ctx, "WITHOUT WATER", 0, 170, 48, DEEP, 1, outline=False)
    ctx.restore()
    for i, (w, d, lab, c) in enumerate((("heat", 0.75, "HEAT", (1, 0.6, 0.2)), ("health", 0.83, "HEALTH", LEAF),
                                         ("active", 0.93, "ACTIVITY", AQUA))):
        k = ap(u, line, w, d)
        x, y = 1450, 300 + i * 260
        disc(ctx, x, y, 90, (1, 1, 1), 0.3 + 0.7 * k, 5)
        a = -math.pi / 2 + k * (1.5 + i) + 0.2 * math.sin(t * 2 + i)
        ol(ctx, 10, c, 0.3 + 0.7 * k)
        ctx.move_to(x, y)
        ctx.line_to(x + 70 * math.cos(a), y + 70 * math.sin(a))
        ctx.stroke()
        tag(ctx, lab, x + 220, y, 30, FOAM, DEEP, 0.3 + 0.7 * k)


# ======================================================================= HOW LONG
@scene
def wa_long_range(ctx, u, t, line):
    """A slider from 2 DAYS (hot sun icon) to 1 WEEK (cool shade icon) with a wobbling marker that can't settle."""
    wash(ctx, t, 0.5, seed=71)
    title(ctx, "NO EXACT NUMBER", 960, 240, 90, DEEP, ap(u, line, "exact", 0.25))
    box(ctx, 300, 560, 1320, 60, 30, (1, 1, 1), 1, 5)
    g = cairo.LinearGradient(300, 0, 1620, 0)
    g.add_color_stop_rgba(0, 1, 0.55, 0.25, 1)
    g.add_color_stop_rgba(1, 0.3, 0.7, 0.9, 1)
    ctx.set_source(g)
    box(ctx, 310, 570, 1300, 40, 20, (1, 1, 1), 0, 0)
    from .aquakit import rrect
    rrect(ctx, 310, 570, 1300, 40, 20)
    ctx.set_source(g)
    ctx.fill()
    sun(ctx, 300, 420, 70, t=t)
    disc(ctx, 1620, 420, 70, (0.6, 0.8, 0.95), 1, 4)
    tag(ctx, "~2 DAYS", 300, 720, 34, FOAM, RUST, ap(u, line, "two", 0.65))
    tag(ctx, "~1 WEEK", 1620, 720, 34, FOAM, DEEP, ap(u, line, "week", 0.8))
    mx = 960 + 500 * math.sin(t * 1.3) * math.sin(t * 0.7)
    drop(ctx, mx, 520, 90, AQUA, 1, 4)
    tag(ctx, "DEPENDS ON CONDITIONS", 960, 880, 32, FOAM, DEEP, ap(u, line, "conditions", 0.9))


@scene
def wa_long_guess(ctx, u, t, line):
    """A quiz card with a big question mark and a countdown ring; answer options A 4 days, B 9 days, C 18 days wobble."""
    wash(ctx, t, 0.5, seed=72)
    title(ctx, "TAKE A GUESS!", 960, 210, 90, DEEP, ap(u, line, "guess", 0.3))
    for i, s in enumerate(("4 DAYS?", "9 DAYS?", "18 DAYS?")):
        k = pop(u, 0.04 + i * 0.1)
        ctx.save()
        ctx.translate(420 + i * 540, 560 + 15 * math.sin(t * 2 + i))
        ctx.scale(k, k)
        box(ctx, -220, -110, 440, 220, 40, (1, 1, 1), 1, 5)
        title(ctx, s, 0, 25, 64, DEEP, 1, outline=False)
        ctx.restore()
    q = seg(u, 0.1, 1)
    ol(ctx, 14, RED, 1)
    ctx.arc(960, 870, 80, -math.pi / 2, -math.pi / 2 + 2 * math.pi * (1 - q))
    ctx.stroke()
    title(ctx, "?", 960, 900, 90, DEEP, 1, outline=False)


@scene
def wa_long_record(ctx, u, t, line):
    """1979: a small cold basement cell with a barred window; a tally of days on the wall counts up to 18."""
    wash(ctx, t, 0.45, seed=73, base=(0.86, 0.88, 0.9))
    box(ctx, 300, 160, 1320, 760, 20, (0.72, 0.75, 0.8), 1, 6)
    for i in range(8):
        for j in range(5):
            box(ctx, 320 + i * 162 + (j % 2) * 80, 180 + j * 140, 150, 120, 6, (0.78, 0.8, 0.85), 1, 2)
    box(ctx, 1260, 240, 240, 180, 10, (0.5, 0.6, 0.75), 1, 5)
    for i in range(4):
        ol(ctx, 10, INKT, 1)
        ctx.move_to(1290 + i * 60, 240)
        ctx.line_to(1290 + i * 60, 420)
        ctx.stroke()
    title(ctx, "1979", 560, 300, 90, DEEP, ap(u, line, "nineteen", 0.15))
    tag(ctx, "AUSTRIA", 560, 400, 32, FOAM, DEEP, ap(u, line, "austria", 0.35))
    kd = int(18 * seg(u, cue(line, "survived", 0.7) - 0.1, cue(line, "eighteen", 0.85) + 0.05))
    for i in range(kd):
        x = 700 + (i // 5) * 120 + (i % 5) * 18
        ol(ctx, 6, INKT, 1)
        if i % 5 == 4:
            ctx.move_to(x - 80, 560)
            ctx.line_to(x + 10, 640)
        else:
            ctx.move_to(x, 540)
            ctx.line_to(x, 660)
        ctx.stroke()
    title(ctx, f"{kd} DAYS", 960, 820, 90, RED, 1 if kd else 0)
    person(ctx, 450, 900, 70, t, level=0.4, d=0.4, face="sad")


@scene
def wa_long_outlier(ctx, u, t, line):
    """A bell curve of survival times: most people bunched near 3 days, one tiny dot far out at 18 labelled 'RARE'."""
    wash(ctx, t, 0.45, seed=74)
    x0, x1, by = 260, 1660, 820
    ol(ctx, 5, INKT, 1)
    ctx.move_to(x0, by)
    ctx.line_to(x1, by)
    ctx.stroke()
    k = seg(u, 0.05, 0.6)
    ctx.new_path()
    ctx.move_to(x0, by)
    for i in range(101):
        x = x0 + (x1 - x0) * i / 100
        dd = (i / 100) * 20
        y = by - 480 * math.exp(-((dd - 3.5) / 1.8) ** 2) * k
        ctx.line_to(x, y)
    ctx.line_to(x1, by)
    ctx.close_path()
    ctx.set_source_rgba(*AQUA, 0.6)
    ctx.fill_preserve()
    ol(ctx, 5, INKT, 1)
    ctx.stroke()
    for d, lab in ((3, "3"), (7, "7"), (18, "18")):
        x = x0 + (x1 - x0) * d / 20
        tag(ctx, lab + " DAYS", x, by + 60, 26, FOAM, DEEP, 1)
    kr = ap(u, line, "rare", 0.3)
    rx = x0 + (x1 - x0) * 18 / 20
    disc(ctx, rx, by - 20, 18, RED, kr, 3)
    tag(ctx, "RARE EXCEPTION", rx - 40, by - 120, 30, FOAM, RED, kr)
    tag(ctx, "COOL CELL • BARELY MOVING", 960, 200, 32, FOAM, DEEP, ap(u, line, "cool", 0.5))
    title(ctx, "NOT A TARGET!", 700, 330, 70, RED, ap(u, line, "target", 0.35))


@scene
def wa_long_food(ctx, u, t, line):
    """A balance: a plate of food on one side marked WEEKS, a glass of water marked DAYS; an alarm siren on the water."""
    wash(ctx, t, 0.4, seed=75)
    cx, cy = 960, 520
    tilt = 0.18 * ap(u, line, "days", 0.55)
    box(ctx, cx - 30, cy, 60, 400, 10, (0.6, 0.6, 0.65), 1, 4)
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(tilt)
    box(ctx, -560, -14, 1120, 28, 14, (0.75, 0.75, 0.8), 1, 4)
    for side, lab in ((-1, "WEEKS"), (1, "DAYS")):
        ol(ctx, 4, INKT, 1)
        ctx.move_to(side * 520, 0)
        ctx.line_to(side * 520 - 120, 200)
        ctx.move_to(side * 520, 0)
        ctx.line_to(side * 520 + 120, 200)
        ctx.stroke()
        box(ctx, side * 520 - 170, 200, 340, 24, 12, (0.75, 0.75, 0.8), 1, 4)
    ctx.restore()
    lx, ly = cx - 520 * math.cos(tilt), cy - 520 * math.sin(tilt) + 200
    disc(ctx, lx, ly - 60, 110, (1, 1, 1), 1, 4)
    disc(ctx, lx - 30, ly - 70, 40, (0.85, 0.45, 0.3), 1, 3)
    tag(ctx, "FOOD: WEEKS", lx, ly + 90, 30, FOAM, DEEP, ap(u, line, "weeks", 0.3))
    rx, ry = cx + 520 * math.cos(tilt), cy + 520 * math.sin(tilt) + 200
    glass(ctx, rx, ry, 150, 220, 0.7, t)
    tag(ctx, "WATER: DAYS", rx, ry + 90, 30, FOAM, RED, ap(u, line, "days", 0.55))
    ke = ap(u, line, "emergency", 0.9)
    title(ctx, "THE REAL EMERGENCY", 960, 200, 70, RED, ke)


@scene
def wa_long_why(ctx, u, t, line):
    """Your body as a house: a big basement pantry full of fat 'batteries' vs a water tank that's just... missing."""
    wash(ctx, t, 0.4, seed=76)
    blob(ctx, [(500, 400), (960, 120), (1420, 400)], (0.85, 0.5, 0.4), 1, 5)
    box(ctx, 560, 400, 800, 520, 10, (0.98, 0.94, 0.85), 1, 5)
    ol(ctx, 4, INKT, 1)
    ctx.move_to(960, 400)
    ctx.line_to(960, 920)
    ctx.stroke()
    kf = ap(u, line, "fat", 0.55)
    for i in range(6):
        x, y = 620 + (i % 3) * 100, 600 + (i // 3) * 140
        box(ctx, x, y, 80, 110, 14, (0.98, 0.85, 0.35), 0.3 + 0.7 * kf, 4)
        box(ctx, x + 25, y - 14, 30, 16, 4, INKT, 0.3 + 0.7 * kf, 0)
    tag(ctx, "ENERGY STORED AS FAT", 760, 470, 26, FOAM, DEEP, kf)
    kw = ap(u, line, "backup", 0.85)
    ctx.set_dash([14, 12])
    box(ctx, 1020, 560, 280, 300, 30, (1, 1, 1), 0.3 + 0.7 * kw, 4)
    ctx.set_dash([])
    title(ctx, "?", 1160, 760, 160, RED, kw)
    tag(ctx, "NO WATER TANK", 1160, 470, 26, FOAM, RED, kw)


@scene
def wa_long_risk(ctx, u, t, line):
    """A baby and a grandparent glass figure with warning badges; the grandparent's thirst-alarm bell is tiny and quiet."""
    wash(ctx, t, 0.4, seed=77)
    person(ctx, 520, 980, 80, t, level=0.7, face="calm")
    tag(ctx, "BABIES", 520, 560, 32, FOAM, DEEP, ap(u, line, "babies", 0.05))
    person(ctx, 1200, 980, 150, t, level=0.5, face="calm", lean=-0.1)
    ol(ctx, 8, (0.6, 0.45, 0.3), 1)
    ctx.move_to(1350, 980)
    ctx.line_to(1340, 640)
    ctx.curve_to(1340, 600, 1390, 600, 1390, 640)
    ctx.stroke()
    tag(ctx, "OLDER ADULTS", 1200, 180, 32, FOAM, DEEP, ap(u, line, "older", 0.2))
    kb = ap(u, line, "weaker", 0.65)
    s = lerp(90, 30, kb)
    blob(ctx, [(1560 - s, 520), (1560 - s * 0.8, 520 - s * 1.3), (1560, 520 - s * 1.8), (1560 + s * 0.8, 520 - s * 1.3), (1560 + s, 520)],
         (0.98, 0.8, 0.3), 1, 4)
    tag(ctx, "THIRST ALARM: WEAKER", 1560, 620, 28, FOAM, RED, kb)
    title(ctx, "HIGHER RISK", 640, 330, 64, RED, ap(u, line, "risk", 0.15))


# ======================================================================= SEAWATER
@scene
def wa_sea_q(ctx, u, t, line):
    """You drift on a tiny raft in an endless blue ocean under the sun - water everywhere, not a drop to drink."""
    wash(ctx, t, 0.3, seed=81, base=(0.86, 0.94, 0.98))
    sun(ctx, 1600, 180, 80, t=t)
    from .aquakit import wave_fill as wf
    wf(ctx, -20, W + 20, 640, H + 10, t, (0.18, 0.55, 0.80), 1, amp=18, lw=4)
    rx, ry = 900, 650 + 12 * math.sin(t * 2)
    ctx.save()
    ctx.translate(rx, ry)
    ctx.rotate(0.06 * math.sin(t * 1.5))
    box(ctx, -220, -20, 440, 50, 12, (0.75, 0.55, 0.35), 1, 4)
    person(ctx, 0, -20, 80, t, level=0.45, d=0.3, face="sad", arms=0.3)
    ctx.restore()
    title(ctx, "LOST AT SEA", 600, 230, 80, DEEP, ap(u, line, "lost", 0.2))
    title(ctx, "DRINK THE OCEAN?", 960, 960, 70, (1, 1, 1), ap(u, line, "ocean", 0.9), outline=False)


@scene
def wa_sea_salt(ctx, u, t, line):
    """Two beakers side by side: seawater piled with salt crystals vs your urine with less salt; a kidney says 'can't!'."""
    wash(ctx, t, 0.3, seed=82)
    ks = ap(u, line, "salty", 0.3, 0.12)
    for i, (x, lab, n, c) in enumerate(((560, "SEAWATER", 60, (0.25, 0.6, 0.85)), (1360, "YOUR URINE (MAX)", 12, (0.98, 0.88, 0.45)))):
        glass(ctx, x, 880, 340, 480, 0.75, t, d=0.0 if i == 0 else 0.4)
        ctx.save()
        ctx.rectangle(x - 170, 400, 340, 480)
        ctx.clip()
        rnd = random.Random(i)
        for j in range(int(n * (0.3 + 0.7 * ks)) if i == 0 else n):
            sx, sy = x + rnd.uniform(-130, 130), rnd.uniform(560, 860)
            box(ctx, sx, sy, 14, 14, 2, (1, 1, 1), 1, 2)
        ctx.restore()
        tag(ctx, lab, x, 960, 30, FOAM, DEEP, ap(u, line, "seawater", 0.2) if i == 0 else ap(u, line, "urine", 0.75))
    kidney(ctx, 960, 400, 160, 1, flip=1)
    title(ctx, "LESS SALTY ONLY", 960, 230, 60, RED, ap(u, line, "less", 0.85))


@scene
def wa_sea_worse(ctx, u, t, line):
    """Math in cups: 1 cup of seawater in, more than 1 cup of water out; your body's tank drops; THIRSTIER!"""
    wash(ctx, t, 0.35, seed=83)
    glass(ctx, 360, 760, 220, 300, 0.75, t, d=0.0)
    tag(ctx, "IN: 1 CUP SEAWATER", 360, 840, 28, FOAM, DEEP, 1)
    ol(ctx, 14, DEEP, 1)
    ctx.move_to(620, 640)
    ctx.line_to(780, 640)
    ctx.move_to(740, 600)
    ctx.line_to(790, 640)
    ctx.line_to(740, 680)
    ctx.stroke()
    kp = ap(u, line, "pee", 0.45, 0.12)
    for j in range(2):
        glass(ctx, 1000 + j * 240, 760, 220, 300, 0.75 if j == 0 else 0.4 * kp, t, d=0.3)
    tag(ctx, "OUT: MORE THAN 1 CUP", 1120, 840, 28, FOAM, RED, kp)
    kt = seg(u, cue(line, "thirstier", 0.85) - 0.1, 1)
    person(ctx, 1640, 1000, 110, t, level=lerp(0.5, 0.25, kt), d=0.3 + 0.4 * kt, face="sad")
    title(ctx, "THIRSTIER!", 960, 240, 90, RED, kt)


# ======================================================================= CHAMPIONS
@scene
def wa_champ_rat(ctx, u, t, line):
    """Moonlit desert dune: a kangaroo rat hops in, and a crossed-out water bowl shows it never drinks."""
    wash(ctx, t, 0.7, seed=91)
    dunes(ctx, 760, t, 1, 0.6)
    kh = seg(u, 0.05, cue(line, "kangaroo", 0.55) + 0.05)
    x = lerp(-200, 900, kh)
    kangaroo_rat(ctx, x, 1000, 150, t, 1, hop=t * 6 * (1 - kh) + math.pi * (kh >= 1))
    tag(ctx, "KANGAROO RAT", 900, 560, 40, FOAM, DEEP, ap(u, line, "kangaroo", 0.55))
    kn = ap(u, line, "never", 0.85)
    disc(ctx, 1450, 900, 110, (0.75, 0.8, 0.9), 1, 5)
    disc(ctx, 1450, 890, 80, AQUA, 1, 3)
    if kn > 0:
        ol(ctx, 14, RED, kn)
        ctx.move_to(1330, 780)
        ctx.line_to(1570, 1020)
        ctx.stroke()
    tag(ctx, "NEVER DRINKS WATER", 1450, 700, 32, FOAM, RED, kn)
    title(ctx, "WATER CHAMPION", 700, 220, 76, DEEP, ap(u, line, "better", 0.2))


@scene
def wa_champ_seeds(ctx, u, t, line):
    """Three tricks: seeds glinting with tiny water drops, an underground burrow cool and blue, a tiny concentrated drop."""
    wash(ctx, t, 0.7, seed=92)
    for i, (w, d, lab) in enumerate((("seeds", 0.2, "WATER FROM SEEDS"), ("burrow", 0.55, "COOL BURROW"), ("concentrated", 0.85, "SUPER-CONCENTRATED URINE"))):
        k = 0.3 + 0.7 * ap(u, line, w, d)
        x = 350 + i * 610
        box(ctx, x - 260, 260, 520, 560, 40, (1, 1, 1), 0.9 * k, 4)
        if i == 0:
            for j in range(9):
                sx, sy = x - 120 + (j % 3) * 120, 420 + (j // 3) * 110
                blob(ctx, [(sx - 30, sy), (sx, sy - 24), (sx + 30, sy), (sx, sy + 24)], (0.85, 0.7, 0.4), k, 3)
                drop(ctx, sx + 20, sy - 30 + 6 * math.sin(t * 3 + j), 24, AQUA, k, 2)
        elif i == 1:
            box(ctx, x - 255, 380, 510, 435, 0, (0.75, 0.62, 0.45), k, 0)
            blob(ctx, [(x - 200, 650), (x - 60, 560), (x + 100, 600), (x + 200, 700), (x, 760)], (0.35, 0.55, 0.75), k, 4)
            kangaroo_rat(ctx, x, 720, 70, t, k)
        else:
            drop(ctx, x, 540, 120, (0.98, 0.8, 0.3), k, 4)
            title(ctx, "SUPER STRONG", x, 720, 40, RUST, k)
        tag(ctx, lab, x, 880, 26, FOAM, DEEP, k)


@scene
def wa_champ_camel(ctx, u, t, line):
    """A camel trudges a week of desert days, then lowers its head at an oasis and a 30-gallon meter fills in 13 minutes."""
    wash(ctx, t, 0.7, seed=93)
    sun(ctx, 1700, 160, 70, t=t)
    dunes(ctx, 820, t, 1, 0.6)
    kd = seg(u, cue(line, "drink", 0.6) - 0.05, cue(line, "minutes", 0.95))
    blob(ctx, [(1050, 960), (1250, 900), (1500, 930), (1450, 1010), (1100, 1010)], (0.3, 0.6, 0.85), 1, 4)
    camel(ctx, 760, 1000, 140, t, 1, drink=kd)
    tag(ctx, "A WEEK OR MORE WITHOUT WATER", 700, 300, 32, FOAM, DEEP, ap(u, line, "week", 0.35))
    box(ctx, 1600, 320, 120, 460, 30, (1, 1, 1), 1, 5)
    box(ctx, 1612, 768 - 436 * kd, 96, 436 * kd + 1, 24, AQUA, 1, 0)
    tag(ctx, f"{int(30 * kd)} GALLONS", 1660, 840, 30, FOAM, DEEP, 0.3 + 0.7 * kd)
    clock(ctx, 1350, 420, 80, 13 / 60 * kd * 12, label="13 MIN")


@scene
def wa_champ_hump(ctx, u, t, line):
    """X-ray of the camel's hump: you expect a water tank (crossed out) but find yellow fat inside instead."""
    wash(ctx, t, 0.65, seed=94)
    camel(ctx, 900, 1000, 220, t, 1, drink=0.0)
    kx = ap(u, line, "tank", 0.55)
    if kx > 0:
        disc(ctx, 780, 1000 - 220 * 1.75, 150, (0.6, 0.8, 0.95), 0.8 * kx * (1 - ap(u, line, "fat", 0.9)), 4)
        ol(ctx, 14, RED, kx)
        ctx.move_to(650, 470)
        ctx.line_to(910, 690)
        ctx.stroke()
    kf = ap(u, line, "fat", 0.9)
    disc(ctx, 790, 1000 - 220 * 1.7, 130 * kf, (0.98, 0.88, 0.45), kf, 4)
    tag(ctx, "NOT WATER", 500, 300, 34, FOAM, RED, kx)
    tag(ctx, "IT'S FAT!", 1300, 300, 40, FOAM, DEEP, kf)


@scene
def wa_champ_us(ctx, u, t, line):
    """Back to you: a daily refill counter on a fridge-style calendar - every day has a water drop checked off."""
    wash(ctx, t, 0.2, seed=95)
    person(ctx, 520, 1000, 160, t, level=0.6, face="happy")
    box(ctx, 900, 220, 820, 640, 30, (1, 1, 1), 1, 5)
    box(ctx, 900, 220, 820, 110, 30, AQUA, 1, 5)
    title(ctx, "REFILL EVERY DAY", 1310, 300, 50, (1, 1, 1), 1, outline=False)
    k = seg(u, 0.1, 0.95)
    for i in range(14):
        x, y = 980 + (i % 7) * 108, 420 + (i // 7) * 200
        box(ctx, x - 40, y - 50, 80, 120, 10, FOAM, 1, 3)
        if i / 14 < k:
            drop(ctx, x, y + 10, 60, AQUA, 1, 2)


# ======================================================================= HOW MUCH
@scene
def wa_much_q(ctx, u, t, line):
    """A huge measuring jug with a question mark; you stand beside it scratching your head."""
    wash(ctx, t, 0.0, seed=101)
    glass(ctx, 1100, 960, 420, 640, 0.4 + 0.1 * math.sin(t), t)
    for i in range(6):
        ol(ctx, 4, INKT, 1)
        ctx.move_to(920, 900 - i * 100)
        ctx.line_to(980, 900 - i * 100)
        ctx.stroke()
    title(ctx, "?", 1100, 560, 260, DEEP, pop(u, 0.5))
    person(ctx, 520, 980, 150, t, level=0.6, arms=0.6, face="wow")
    title(ctx, "HOW MUCH?", 960, 180, 90, DEEP, ap(u, line, "much", 0.4))


@scene
def wa_much_mayo(ctx, u, t, line):
    """Two rows of cups fill one by one: 15.5 for men, 11.5 for women; little food and juice icons join the cups."""
    wash(ctx, t, 0.0, seed=102)
    km = seg(u, cue(line, "men", 0.15), cue(line, "fifteen", 0.35) + 0.1)
    kw = seg(u, cue(line, "women", 0.55), cue(line, "eleven", 0.65) + 0.1)
    for row, (k, n, lab, y) in enumerate(((km, 15.5, "MEN ~15.5 CUPS", 420), (kw, 11.5, "WOMEN ~11.5 CUPS", 720))):
        tag(ctx, lab, 300, y - 40, 32, FOAM, DEEP, 0.3 + 0.7 * k)
        for i in range(16):
            if i >= math.ceil(n):
                break
            x = 560 + i * 82
            full = (i + 1) <= n * k + 0.001
            part = 0.5 if (i + 1) > n else 1.0
            glass(ctx, x, y + 60, 60, 100, (0.75 * part) if full else 0.0, t)
    kf = ap(u, line, "food", 0.9)
    disc(ctx, 1700, 900, 60, (0.4, 0.75, 0.4), kf, 4)
    disc(ctx, 1700, 900, 45, (0.95, 0.45, 0.45), kf, 3)
    tag(ctx, "INCLUDES FOOD & DRINKS", 1500, 1010, 28, FOAM, DEEP, kf)
    tag(ctx, "MAYO CLINIC", 1600, 180, 28, FOAM, DEEP, ap(u, line, "mayo", 0.05))


@scene
def wa_much_food(ctx, u, t, line):
    """A pie chart fills 20% with a watermelon slice, cucumber and soup bowl popping in on each word."""
    wash(ctx, t, 0.0, seed=103)
    cx, cy, r = 620, 560, 330
    disc(ctx, cx, cy, r, AQUA, 1, 6)
    k = seg(u, 0.1, cue(line, "twenty", 0.25) + 0.1)
    ctx.new_path()
    ctx.move_to(cx, cy)
    ctx.arc(cx, cy, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * 0.2 * k)
    ctx.close_path()
    ctx.set_source_rgba(*LEAF, 1)
    ctx.fill_preserve()
    ol(ctx, 6, INKT, 1)
    ctx.stroke()
    title(ctx, "20%", cx + 120, cy - 120, 70, (1, 1, 1), k)
    tag(ctx, "FROM FOOD", cx, cy + r + 60, 32, FOAM, DEEP, k)
    for i, (w, d) in enumerate((("watermelon", 0.7), ("cucumbers", 0.82), ("soup", 0.95))):
        kk = pop(u, cue(line, w, d) - 0.04)
        x = 1200 + i * 230
        ctx.save()
        ctx.translate(x, 560)
        ctx.scale(kk, kk)
        if i == 0:
            ctx.new_path()
            ctx.arc(0, -40, 110, 0, math.pi)
            ctx.close_path()
            ctx.set_source_rgba(0.95, 0.35, 0.4, 1)
            ctx.fill_preserve()
            ol(ctx, 5, INKT, 1)
            ctx.stroke()
            ol(ctx, 12, LEAF, 1)
            ctx.arc(0, -40, 110, 0, math.pi)
            ctx.stroke()
        elif i == 1:
            box(ctx, -40, -140, 80, 260, 40, LEAF, 1, 5)
        else:
            ctx.new_path()
            ctx.arc(0, -20, 100, 0, math.pi)
            ctx.close_path()
            ctx.set_source_rgba(1, 1, 1, 1)
            ctx.fill_preserve()
            ol(ctx, 5, INKT, 1)
            ctx.stroke()
            box(ctx, -95, -40, 190, 30, 10, (0.95, 0.7, 0.35), 1, 3)
        ctx.restore()


@scene
def wa_much_eight(ctx, u, t, line):
    """Eight glasses line up in a neat row with a check mark, then a slider shows 'YOUR NUMBER' moving around."""
    wash(ctx, t, 0.0, seed=104)
    k = seg(u, 0.05, cue(line, "eight", 0.25) + 0.1)
    for i in range(8):
        if i / 8 < k:
            glass(ctx, 320 + i * 180, 640, 120, 180, 0.75, t)
    title(ctx, "8 GLASSES?", 960, 260, 90, DEEP, ap(u, line, "eight", 0.25))
    kr = ap(u, line, "reasonable", 0.55)
    if kr > 0:
        ol(ctx, 18, LEAF, kr)
        ctx.move_to(1640, 360)
        ctx.line_to(1700, 420)
        ctx.line_to(1820, 280)
        ctx.stroke()
    kd = ap(u, line, "depends", 0.85)
    box(ctx, 420, 820, 1080, 40, 20, (1, 1, 1), kd, 4)
    drop(ctx, 960 + 380 * math.sin(t * 1.4), 800, 70, AQUA, kd, 3)
    tag(ctx, "YOUR NUMBER DEPENDS ON YOU", 960, 940, 32, FOAM, DEEP, kd)


@scene
def wa_much_more(ctx, u, t, line):
    """Three extra-cup badges: a blazing sun, a running shoe, and a thermometer for being sick - each adds a glass."""
    wash(ctx, t, 0.05, seed=105)
    title(ctx, "DRINK MORE WHEN...", 960, 200, 76, DEEP, ap(u, line, "more", 0.15))
    for i, (w, d, lab) in enumerate((("hot", 0.4, "IT'S HOT"), ("exercise", 0.65, "YOU EXERCISE"), ("sick", 0.95, "YOU'RE SICK"))):
        k = 0.25 + 0.75 * ap(u, line, w, d)
        x = 380 + i * 580
        box(ctx, x - 230, 320, 460, 460, 40, (1, 1, 1), k, 5)
        if i == 0:
            sun(ctx, x, 520, 90, k, t)
        elif i == 1:
            blob(ctx, [(x - 140, 600), (x - 120, 470), (x - 20, 470), (x + 40, 540), (x + 150, 580), (x + 150, 630), (x - 140, 630)],
                 RED, k, 5)
        else:
            box(ctx, x - 25, 400, 50, 260, 25, (1, 1, 1), k, 5)
            disc(ctx, x, 680, 50, RED, k, 5)
            box(ctx, x - 12, 480, 24, 200, 12, RED, k, 0)
        tag(ctx, lab, x, 720, 30, FOAM, DEEP, k)
        glass(ctx, x + 160, 900, 80, 120, 0.75 * k, t)


@scene
def wa_much_coffee(ctx, u, t, line):
    """A drinks shelf: milk carton, juice box, tea cup and coffee mug slide in with check marks; a water glass gets a crown."""
    wash(ctx, t, 0.05, seed=106)
    box(ctx, 160, 760, 1600, 40, 10, (0.8, 0.62, 0.45), 1, 4)
    items = (("milk", 0.12, (1, 1, 1)), ("juice", 0.22, (0.98, 0.65, 0.2)), ("tea", 0.32, (0.75, 0.5, 0.3)), ("coffee", 0.45, (0.45, 0.28, 0.18)))
    for i, (w, d, c) in enumerate(items):
        k = pop(u, cue(line, w, d) - 0.04)
        x = 330 + i * 300
        ctx.save()
        ctx.translate(x, 760)
        ctx.scale(k, k)
        if i == 0:
            box(ctx, -60, -260, 120, 260, 10, c, 1, 5)
            blob(ctx, [(-60, -260), (0, -320), (60, -260)], c, 1, 4)
        elif i == 1:
            box(ctx, -70, -220, 140, 220, 10, c, 1, 5)
            ol(ctx, 6, INKT, 1)
            ctx.move_to(30, -220)
            ctx.line_to(50, -290)
            ctx.stroke()
        else:
            box(ctx, -80, -170, 160, 170, 40, (1, 1, 1), 1, 5)
            box(ctx, -66, -150, 132, 40, 10, c, 1, 0)
            ol(ctx, 8, INKT, 1)
            ctx.arc(95, -95, 35, -math.pi / 2, math.pi / 2)
            ctx.stroke()
        ctx.restore()
        if k > 0.9:
            ol(ctx, 10, LEAF, 1)
            ctx.move_to(x - 30, 860)
            ctx.line_to(x, 890)
            ctx.line_to(x + 50, 830)
            ctx.stroke()
    kb = ap(u, line, "best", 0.9)
    glass(ctx, 1560, 760, 160, 260, 0.8, t)
    if kb > 0:
        blob(ctx, [(1490, 450), (1500, 380), (1530, 420), (1560, 360), (1590, 420), (1620, 380), (1630, 450)], (0.98, 0.82, 0.3), kb, 4)
    tag(ctx, "WATER = BEST", 1560, 900, 30, FOAM, DEEP, kb)
    title(ctx, "THEY ALL COUNT", 800, 200, 70, DEEP, ap(u, line, "count", 0.55))


@scene
def wa_much_color(ctx, u, t, line):
    """A simple color check card: pale yellow gets a green smiley, dark yellow gets a 'drink up' water glass."""
    wash(ctx, t, 0.05, seed=107)
    title(ctx, "THE COLOR CHECK", 960, 190, 76, DEEP, ap(u, line, "check", 0.1))
    for i, (w, d, c, lab) in enumerate((("pale", 0.5, (0.98, 0.95, 0.65), "GREAT!"), ("dark", 0.8, (0.88, 0.65, 0.2), "DRINK UP!"))):
        k = 0.3 + 0.7 * ap(u, line, w, d)
        x = 600 + i * 720
        box(ctx, x - 260, 300, 520, 520, 40, (1, 1, 1), k, 5)
        disc(ctx, x, 520, 150, c, k, 5)
        if i == 0:
            disc(ctx, x + 180, 340, 60, LEAF, k, 4)
            ol(ctx, 6, (1, 1, 1), k)
            ctx.arc(x + 180, 335, 30, 0.3, math.pi - 0.3)
            ctx.stroke()
        else:
            glass(ctx, x + 200, 420, 90, 130, 0.75 * k, t)
        tag(ctx, lab, x, 760, 34, FOAM, DEEP if i == 0 else RUST, k)


@scene
def wa_much_thirst(ctx, u, t, line):
    """Your body sends a polite text message: 'Hey, water please?' - you reply with a glass and a thumbs up."""
    wash(ctx, t, 0.05, seed=108)
    person(ctx, 480, 1000, 160, t, level=0.55, face="calm")
    box(ctx, 900, 200, 640, 760, 60, (0.15, 0.2, 0.28), 1, 6)
    box(ctx, 930, 260, 580, 640, 30, (0.95, 0.97, 1), 1, 0)
    k1 = pop(u, cue(line, "listen", 0.1))
    ctx.save()
    ctx.translate(1100, 400)
    ctx.scale(k1, k1)
    box(ctx, -150, -60, 340, 120, 30, (0.85, 0.9, 0.95), 1, 3)
    title(ctx, "WATER PLEASE?", 20, 15, 34, DEEP, 1, outline=False)
    ctx.restore()
    k2 = pop(u, cue(line, "asking", 0.7))
    ctx.save()
    ctx.translate(1340, 620)
    ctx.scale(k2, k2)
    box(ctx, -160, -60, 320, 120, 30, AQUA, 1, 3)
    title(ctx, "ON IT!", 0, 15, 40, (1, 1, 1), 1, outline=False)
    ctx.restore()
    drop(ctx, 1220, 800, 70 * k2, AQUA, k2, 3)


@scene
def wa_much_toomuch(ctx, u, t, line):
    """A person chugging from a gallon jug gets a gentle red 'whoa, slow down' hand; the jug sets down to a sensible glass."""
    wash(ctx, t, 0.05, seed=109)
    kd = ap(u, line, "too", 0.75, 0.2)
    person(ctx, 600, 1000, 160, t, level=0.75, face="wow", arms=0.6)
    bottle(ctx, lerp(870, 820, kd), lerp(110, 960, kd), lerp(420, 280, kd), level=0.95, t=t, rot=lerp(-2.4, 0, kd))
    if kd > 0:
        glass(ctx, 1000, 960, 120, 180, 0.7, t)
    k = ap(u, line, "crazy", 0.15)
    ctx.save()
    ctx.translate(1400, 520)
    ctx.scale(k + 0.001, k + 0.001)
    disc(ctx, 0, 0, 220, RED, 1, 6)
    box(ctx, -60, -120, 120, 200, 40, (1, 1, 1), 1, 4)
    for i in range(4):
        box(ctx, -60 + i * 32, -170, 26, 70, 13, (1, 1, 1), 1, 3)
    ctx.restore()
    title(ctx, "SLOW DOWN!", 1400, 860, 70, RED, k)
    tag(ctx, "TOO MUCH CAN BE A PROBLEM TOO", 960, 160, 32, FOAM, RED, kd)


# ======================================================================= RECAP
def recap_frame(ctx, u, t, line, d, label, draw):
    wash(ctx, t, d, seed=111 + int(d * 10))
    title(ctx, "RECAP", 960, 175, 60, DEEP, 0.9)
    box(ctx, 360, 220, 1200, 680, 50, (1, 1, 1), 0.92, 5)
    draw(ctx)
    title(ctx, label, 960, 990, 66, mix(DEEP, RUST, d), 1)


@scene
def wa_recap1(ctx, u, t, line):
    """Recap card 1: a calm person with a tiny thirst bell starting to ring over the head; clock at hour 3."""
    def dr(c):
        person(c, 760, 860, 120, t, level=0.6, face="calm")
        kb = ap(u, line, "alarm", 0.9)
        c.save()
        c.translate(760, 860 - 120 * 4.0 - 120)
        c.rotate(0.3 * math.sin(t * 25) * kb)
        blob(c, [(-50, 40), (-40, -20), (0, -55), (40, -20), (50, 40)], (0.98, 0.8, 0.3), 1, 4)
        c.restore()
        clock(c, 1260, 560, 140, 1 + 3 * seg(u, 0, 1))
        for i in range(3):
            q = (t * 0.5 + i / 3) % 1
            drop(c, 560 + i * 60, 700 - q * 120, 30, AQUA, 1 - q, 2)
    recap_frame(ctx, u, t, line, 0.1, "FIRST HOURS: THIRST ALARM", dr)


@scene
def wa_recap2(ctx, u, t, line):
    """Recap card 2: dry mouth, pounding head rings and scattered focus puzzle pieces pop in order."""
    def dr(c):
        for i, (w, d) in enumerate((("mouth", 0.35), ("head", 0.6), ("focus", 0.85))):
            k = 0.3 + 0.7 * ap(u, line, w, d)
            x = 560 + i * 400
            if i == 0:
                blob(c, [(x - 110, 560), (x, 470), (x + 110, 560), (x, 640)], (0.85, 0.55, 0.5), k, 5)
                cracks(c, x - 80, 520, x + 80, 600, k, seed=2, n=4)
            elif i == 1:
                for j in range(3):
                    ol(c, 8, RED, k * (1 - j / 3))
                    c.arc(x, 560, 70 + j * 40 + 10 * math.sin(t * 8), 0, 2 * math.pi)
                    c.stroke()
            else:
                for j in range(4):
                    box(c, x - 70 + (j % 2) * 80 + 20 * math.sin(t + j), 500 + (j // 2) * 70, 60, 50, 8,
                        [AQUA, RED, LEAF, AMBER][j], k, 3)
    recap_frame(ctx, u, t, line, 0.35, "DAY 1: DRY, ACHING, FOGGY", dr)


@scene
def wa_recap3(ctx, u, t, line):
    """Recap card 3: thick red blood, a racing heart monitor blip, shrinking wrinkled cells."""
    def dr(c):
        k = seg(u, 0.1, 0.9)
        heart(c, 620, 560, 140 * (1 + 0.12 * max(0, math.sin(t * 9)) ** 4))
        cells(c, 980, 380, 460, 360, 0.3 + 0.6 * k, t, 1, n=6, d=0.5)
    recap_frame(ctx, u, t, line, 0.6, "DAY 2: THICK BLOOD, RACING HEART", dr)


@scene
def wa_recap4(ctx, u, t, line):
    """Recap card 4: a red-hot thermometer, organ lights going dark, and a sun icon with a 'just hours' clock."""
    def dr(c):
        box(c, 560, 320, 70, 420, 35, (1, 1, 1), 1, 4)
        disc(c, 595, 760, 60, RED, 1, 4)
        box(c, 575, 380, 40, 380, 20, RED, 1, 0)
        ko = seg(u, 0.1, 0.6)
        for i in range(4):
            disc(c, 860 + i * 110, 560, 36, (0.5, 0.5, 0.5) if ko > (i + 1) / 5 else LEAF, 1, 4)
        kh = ap(u, line, "heat", 0.85)
        sun(c, 1380, 460, 60, kh, t)
        clock(c, 1380, 680, 70, t * 2, kh)
    recap_frame(ctx, u, t, line, 0.85, "DAY 3: DANGER", dr)


@scene
def wa_recap_lesson(ctx, u, t, line):
    """A plain glass of water in a spotlight; water lines flow out of it into a glowing glass person - every part lit up."""
    wash(ctx, t, 0.0, seed=120)
    g = cairo.RadialGradient(560, 700, 20, 560, 700, 500)
    g.add_color_stop_rgba(0, 1, 1, 0.9, 0.7)
    g.add_color_stop_rgba(1, 1, 1, 0.9, 0)
    ctx.set_source(g)
    ctx.paint()
    glass(ctx, 560, 900, 240, 360, 0.75, t)
    tag(ctx, "BORING?", 560, 980, 32, FOAM, DEEP, ap(u, line, "boring", 0.2))
    kf = seg(u, cue(line, "keeping", 0.6) - 0.1, 1)
    for i in range(6):
        q = (t * 0.6 + i / 6) % 1
        x = lerp(700, 1250, q)
        drop(ctx, x, 600 - 160 * math.sin(q * math.pi), 40, AQUA, kf * (1 - abs(q - 0.5) * 1.6), 2)
    person(ctx, 1400, 1000, 160, t, level=0.4 + 0.3 * kf, face="happy", organs=["brain", "heart", "lungs", "kidneys"],
           glow="heart")
    title(ctx, "KEEPING YOU ALIVE", 1100, 200, 76, DEEP, ap(u, line, "alive", 0.9))


@scene
def wa_end_drink(ctx, u, t, line):
    """You pull the bottle back across the table and take a big gulp; your glass body refills with a splash."""
    wash(ctx, t, 0.0, seed=121)
    floor(ctx, 900)
    table(ctx, 300, 1620, 700)
    kg = seg(u, 0.05, cue(line, "grab", 0.2) + 0.1)
    ks = seg(u, cue(line, "sip", 0.6) - 0.05, cue(line, "sip", 0.6) + 0.15)
    person(ctx, 620, 900, 150, t, level=lerp(0.45, 0.7, ks), face="happy" if ks > 0.5 else "calm", arms=0.55 * kg)
    bx = lerp(1500, 860, kg)
    bottle(ctx, bx, lerp(700, 380, ks), 280, level=lerp(0.85, 0.55, ks), t=t, rot=-1.2 * ks)
    if ks > 0.5:
        for i in range(6):
            a = -math.pi / 2 + (i - 2.5) * 0.4
            drop(ctx, 620 + 200 * math.cos(a) * ks, 330 + 120 * math.sin(a) * ks, 40, AQUA, 1 - ks * 0.5, 2)
    title(ctx, "YOU EARNED IT!", 1250, 260, 76, DEEP, ap(u, line, "earned", 0.9))


@scene
def wa_end_q(ctx, u, t, line):
    """A comment card with glass icons to tap: 0, 1-3, 4-7, 8+ glasses today - 'be honest' winks at the end."""
    wash(ctx, t, 0.0, seed=122)
    title(ctx, "HOW MANY GLASSES TODAY?", 960, 200, 76, DEEP, 0.4 + 0.6 * ap(u, line, "glasses", 0.4))
    for i, s in enumerate(("0", "1-3", "4-7", "8+")):
        k = pop(u, 0.02 + i * 0.07)
        x = 360 + i * 400
        ctx.save()
        ctx.translate(x, 560 + 12 * math.sin(t * 2 + i))
        ctx.scale(k, k)
        box(ctx, -160, -180, 320, 360, 40, (1, 1, 1), 1, 5)
        glass(ctx, 0, 60, 120, 180, [0.05, 0.3, 0.55, 0.8][i], t)
        title(ctx, s, 0, 150, 56, DEEP, 1, outline=False)
        ctx.restore()
    tag(ctx, "TELL ME IN THE COMMENTS", 960, 860, 36, FOAM, DEEP, ap(u, line, "comments", 0.2))
    title(ctx, "BE HONEST ;)", 960, 990, 60, RED, ap(u, line, "honest", 0.95))


@scene
def wa_end_sub(ctx, u, t, line):
    """Final shot: you raise a glass in a toast, fully refilled, as the subscribe button lands in the centre."""
    wash(ctx, t, 0.0, seed=123)
    person(ctx, 520, 1000, 160, t, level=0.7, face="happy", arms=0.9)
    glass(ctx, 811, 420, 110, 160, 0.75, t)
    from .draw import subscribe_button
    ks = cue(line, "subscribe", 0.1)
    if u > ks:
        subscribe_button(ctx, W / 2 + 300, 460, seg(u, ks, ks + 0.45))
    title(ctx, "SEE YOU ON THE NEXT ONE!", W / 2 + 330, 780, 60, DEEP, seg(u, 0.75, 0.85))


# ======================================================================= THUMBNAILS
@scene
def thumb_wa(ctx, th):
    """Thumbnail A: half-full glass person turning amber at the bottom, a pushed-away bottle, big title."""
    wash(ctx, 0.3, 0.5, seed=130)
    person(ctx, 1450, 1060, 200, 0.3, level=0.28, d=0.8, face="sad")
    bottle(ctx, 1080, 1000, 340, level=0.85, t=0.3, rot=0.15)
    ol(ctx, 16, RED, 1)
    ctx.move_to(940, 640)
    ctx.line_to(1230, 1010)
    ctx.stroke()
    title(ctx, "WHAT IF YOU", 120, 250, 110, DEEP, 1, anchor="l")
    title(ctx, "STOPPED", 120, 420, 160, RED, 1, anchor="l")
    title(ctx, "DRINKING WATER?", 120, 570, 110, DEEP, 1, anchor="l", max_w=1000)


@scene
def thumb_wa_b(ctx, th):
    """Thumbnail B: a countdown 'DAY 3' with a cracked, almost-empty glass and a dry desert floor."""
    wash(ctx, 0.3, 0.9, seed=131)
    sun(ctx, 1700, 170, 110, t=0.3)
    box(ctx, -20, 820, W + 40, 300, 0, (0.90, 0.68, 0.40), 1, 0)
    rnd = random.Random(4)
    ol(ctx, 6, (0.55, 0.32, 0.15), 1)
    for _ in range(26):
        x, y = rnd.uniform(0, W), rnd.uniform(840, H)
        ctx.move_to(x, y)
        for _ in range(3):
            x += rnd.uniform(-120, 120)
            y += rnd.uniform(-25, 25)
            ctx.line_to(x, y)
        ctx.stroke()
    glass(ctx, 1400, 960, 380, 560, 0.08, 0.3, d=0.9)
    title(ctx, "DAY 3", 120, 330, 240, RED, 1, anchor="l")
    title(ctx, "WITHOUT WATER", 120, 500, 110, DEEP, 1, anchor="l", max_w=1050)
