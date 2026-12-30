"""Short 001 - What If You Jumped Into a Hole Through the Earth?
Look: POP-COMIC HALFTONE. Cream newsprint, thick black outlines, halftone dot shading, flat red / yellow / teal,
speed lines and comic burst panels. Vertical 1080x1920. Ordinary person (Earth topic), no astronaut."""
import math
import random

import cairocffi as cairo

from ..draw import W, H, lerp, seg
from ..scenes import cue, scene

PAPER = (0.98, 0.94, 0.84)
INKK = (0.08, 0.07, 0.10)
RED = (0.90, 0.20, 0.18)
YEL = (1.00, 0.82, 0.18)
TEAL = (0.10, 0.62, 0.66)
ORNG = (0.98, 0.55, 0.15)
CRUST = (0.55, 0.40, 0.28)
MANT = (0.86, 0.36, 0.18)
OUTC = (0.98, 0.62, 0.15)
INNC = (1.00, 0.90, 0.40)
SKY = (0.55, 0.82, 0.95)


def paper(ctx, t, col=PAPER, dots=True):
    ctx.set_source_rgb(*col)
    ctx.paint()
    if dots:
        ctx.set_source_rgba(0, 0, 0, 0.05)
        for y in range(0, H, 36):
            for x in range((y // 36) % 2 * 18, W, 36):
                ctx.arc(x, y, 3, 0, 2 * math.pi)
                ctx.fill()


def ol(ctx, w=8, col=INKK):
    ctx.set_line_width(w)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgb(*col)


def poly(ctx, pts, fill, w=8, a=1.0):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(*fill, a)
    ctx.fill_preserve()
    if w:
        ol(ctx, w)
        ctx.stroke()
    ctx.new_path()


def disc(ctx, x, y, r, fill, w=8, a=1.0):
    if r <= 0.5:
        return
    ctx.new_path()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.set_source_rgba(*fill, a)
    ctx.fill_preserve()
    if w:
        ol(ctx, w)
        ctx.stroke()
    ctx.new_path()


def halftone(ctx, clip, x0, y0, x1, y1, step=22, rmax=8, col=INKK, a=0.35, grad=(1, 0)):
    """Comic shading: dot size grows along `grad` direction."""
    ctx.save()
    clip(ctx)
    ctx.clip()
    ctx.set_source_rgba(*col, a)
    gx, gy = grad
    for y in range(int(y0), int(y1), step):
        for x in range(int(x0) + (int(y) // step) % 2 * step // 2, int(x1), step):
            k = ((x - x0) / max(1, x1 - x0)) * gx + ((y - y0) / max(1, y1 - y0)) * gy
            r = rmax * max(0.0, min(1.0, k))
            if r > 0.6:
                ctx.arc(x, y, r, 0, 2 * math.pi)
                ctx.fill()
    ctx.restore()


def font(ctx, size):
    ctx.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(max(1, size))


def comic_text(ctx, s, x, y, size, fill=YEL, a=1.0, rot=0.0, max_w=None):
    """Big comic lettering: yellow fill, thick black outline, offset shadow."""
    if a <= 0.01 or size < 2:
        return
    font(ctx, size)
    e = ctx.text_extents(s)
    if max_w and e[4] > max_w:
        size *= max_w / e[4]
        font(ctx, size)
        e = ctx.text_extents(s)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.move_to(-e[4] / 2 + size * 0.06, size * 0.06)
    ctx.text_path(s)
    ctx.set_source_rgba(*INKK, a)
    ctx.fill()
    ctx.move_to(-e[4] / 2, 0)
    ctx.text_path(s)
    ctx.set_source_rgba(*fill, a)
    ctx.fill_preserve()
    ctx.set_line_width(max(2, size * 0.07))
    ctx.set_source_rgba(*INKK, a)
    ctx.stroke()
    ctx.restore()
    ctx.new_path()


def burst(ctx, x, y, r, fill=YEL, a=1.0, spikes=14, t=0.0):
    pts = []
    for i in range(spikes * 2):
        ang = i * math.pi / spikes + t * 0.3
        rr = r * (1 if i % 2 == 0 else 0.7)
        pts.append((x + rr * math.cos(ang), y + rr * math.sin(ang)))
    poly(ctx, pts, fill, 8, a)


def box(ctx, s, x, y, size=46, a=1.0, fill=PAPER):
    """Comic caption box with black border."""
    if a <= 0.01:
        return
    font(ctx, size)
    e = ctx.text_extents(s)
    w, h = e[4] + size * 1.0, size * 1.6
    poly(ctx, [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)], fill, 6, a)
    ctx.move_to(x - e[4] / 2, y + e[3] / 2 - 4)
    ctx.set_source_rgba(*INKK, a)
    ctx.show_text(s)
    ctx.new_path()


def speed_lines(ctx, t, n=26, a=0.5, vertical=True, seed=2):
    rnd = random.Random(seed)
    ol(ctx, 6)
    for i in range(n):
        x = rnd.uniform(0, W)
        L = rnd.uniform(140, 420)
        y = (rnd.uniform(0, H) - t * 2400 * rnd.uniform(0.7, 1.3)) % (H + L) - L
        ctx.set_source_rgba(*INKK, a)
        ctx.move_to(x, y)
        ctx.line_to(x, y + L)
        ctx.stroke()


def kid(ctx, x, y, s, t=0.0, rot=0.0, arms=1.0, legs=0.5, suit=False, face="wow"):
    """Comic person (head at top), size s ~ height/3. arms 1 = up, 0 = down."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s / 100, s / 100)
    body = (0.95, 0.85, 0.3) if not suit else (0.92, 0.92, 0.95)
    for side in (-1, 1):                                     # legs
        ol(ctx, 22)
        ctx.move_to(side * 18, 60)
        ctx.line_to(side * (30 + 30 * legs * math.sin(t * 9 + side)), 160)
        ctx.stroke()
        ol(ctx, 14, (0.2, 0.35, 0.75))
        ctx.move_to(side * 18, 60)
        ctx.line_to(side * (30 + 30 * legs * math.sin(t * 9 + side)), 160)
        ctx.stroke()
    for side in (-1, 1):                                     # arms
        ang = -math.pi / 2 + side * (0.5 + (1 - arms) * 2.2) + 0.15 * math.sin(t * 10 + side)
        ex, ey = side * 40 + 95 * math.cos(ang), -30 + 95 * math.sin(ang)
        ol(ctx, 20)
        ctx.move_to(side * 40, -30)
        ctx.line_to(ex, ey)
        ctx.stroke()
        ol(ctx, 12, (0.98, 0.80, 0.65))
        ctx.move_to(side * 40, -30)
        ctx.line_to(ex, ey)
        ctx.stroke()
    poly(ctx, [(-48, -50), (48, -50), (40, 70), (-40, 70)], body, 7)                  # shirt / suit
    if suit:
        poly(ctx, [(-48, -10), (48, -10), (46, 10), (-46, 10)], RED, 5)
    disc(ctx, 0, -100, 52, (0.98, 0.80, 0.65), 7)                                      # head
    if suit:
        disc(ctx, 0, -100, 66, (0.8, 0.95, 1.0), 6, a=0.45)                           # helmet bubble
    ctx.new_path()
    ctx.arc(0, -128, 50, math.pi * 1.05, math.pi * 1.95)                              # hair
    ctx.set_source_rgb(0.25, 0.15, 0.1)
    ctx.fill()
    for ex in (-18, 18):
        disc(ctx, ex, -104, 8, (1, 1, 1), 3)
        disc(ctx, ex, -104, 3.5, INKK, 0)
    if face == "wow":
        disc(ctx, 0, -76, 11, INKK, 0)
    else:
        ol(ctx, 5)
        ctx.arc(0, -86, 16, 0.3, math.pi - 0.3)
        ctx.stroke()
    ctx.restore()


def earth_cut(ctx, x, y, r, a=1.0, tunnel=True, glow=0.0):
    """Earth cross-section: crust, mantle, outer and inner core, with a tunnel straight through."""
    disc(ctx, x, y, r, CRUST, 10, a)
    disc(ctx, x, y, r * 0.94, MANT, 6, a)
    disc(ctx, x, y, r * 0.55, OUTC, 6, a)
    disc(ctx, x, y, r * 0.19, INNC, 6, a)
    if glow > 0:
        rg = cairo.RadialGradient(x, y, 0, x, y, r * 0.7)
        rg.add_color_stop_rgba(0, 1, 1, 0.8, 0.8 * glow)
        rg.add_color_stop_rgba(1, 1, 0.6, 0.2, 0)
        ctx.set_source(rg)
        ctx.arc(x, y, r * 0.7, 0, 2 * math.pi)
        ctx.fill()
    halftone(ctx, lambda c: c.arc(x, y, r, 0, 2 * math.pi), x - r, y - r, x + r, y + r, step=24, rmax=9, a=0.22 * a,
             grad=(0.7, 0.3))
    if tunnel:
        poly(ctx, [(x - 26, y - r - 4), (x + 26, y - r - 4), (x + 26, y + r + 4), (x - 26, y + r + 4)], (0.12, 0.1, 0.12), 6, a)


def top_title(ctx, s, a=1.0, y=290):
    comic_text(ctx, s, W / 2, y, 92, YEL, a, rot=-0.04, max_w=W - 120)


# --------------------------------------------------------------------------------------------- scenes
@scene
def sh1_hook(ctx, u, t, line):
    """Kid at the edge of a black tunnel in green grass; on 'jump' the kid leaps in; a big comic '?' bursts out."""
    paper(ctx, t, SKY, dots=False)
    poly(ctx, [(0, 1100), (W, 1100), (W, H), (0, H)], (0.45, 0.75, 0.35), 8)
    halftone(ctx, lambda c: c.rectangle(0, 1100, W, H - 1100), 0, 1100, W, H, step=28, rmax=10, a=0.25, grad=(0, 1))
    ctx.new_path()
    ctx.save()
    ctx.translate(W / 2, 1300)
    ctx.scale(1, 0.32)
    ctx.arc(0, 0, 300, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(0.08, 0.07, 0.1)
    ctx.fill_preserve()
    ol(ctx, 10)
    ctx.stroke()
    kj = cue(line, "jump", 0.3)
    k = seg(u, kj - 0.03, kj + 0.5)
    kx = lerp(250, W / 2, k)
    ky = 1040 - 260 * math.sin(k * math.pi) + 420 * max(0, k - 0.6) / 0.4
    if k < 0.95:
        kid(ctx, kx, ky, 120, t, rot=k * 2.5, arms=0.4 + 0.6 * k, legs=0.6)
    box(ctx, "LET'S GO ON AN ADVENTURE", W / 2, 520, 48, seg(u, 0.0, 0.08))
    kq = seg(u, cue(line, "happens", 0.85) - 0.04, cue(line, "happens", 0.85) + 0.05)
    if kq > 0:
        burst(ctx, W / 2, 820, 170 * kq, YEL, 1, t=t)
        comic_text(ctx, "?", W / 2, 890, 210 * kq, RED)
    top_title(ctx, "A HOLE THROUGH EARTH", seg(u, 0.05, 0.2))


@scene
def sh1_drop(ctx, u, t, line):
    """Falling down the dark tunnel: speed lines rush up, the kid tumbles, FASTER panels stack on each word."""
    paper(ctx, t, (0.16, 0.13, 0.15), dots=False)
    poly(ctx, [(140, -20), (W - 140, -20), (W - 140, H + 20), (140, H + 20)], (0.32, 0.22, 0.18), 10)
    halftone(ctx, lambda c: c.rectangle(140, 0, W - 280, H), 140, 0, W - 140, H, step=26, rmax=10, a=0.35, grad=(1, 0))
    sp = 0.3 + 1.5 * u
    speed_lines(ctx, t * sp, 30, 0.5)
    kid(ctx, W / 2 + 40 * math.sin(t * 3), 980, 150, t, rot=math.sin(t * 2) * 0.4 + math.pi, arms=1, legs=1)
    words = (("faster", 0.45, 1500), ("faster", 0.7, 1650), ("faster", 0.9, 1800))
    found = 0
    for i, (w, d, y) in enumerate(words):
        k = seg(u, d - 0.08, d)
        comic_text(ctx, "FASTER!", W / 2 + (i - 1) * 60, y - 120, 70 + i * 30, (YEL, ORNG, RED)[i], k, rot=-0.08 + i * 0.08)
        found += 1
    box(ctx, "YOU FALL...", W / 2, 360, 56, seg(u, 0.0, 0.1))


@scene
def sh1_kola(ctx, u, t, line):
    """Side view of the crust: a tiny drill rig on top, a thin 7.5-mile borehole; you zoom far below its tip."""
    paper(ctx, t, SKY, dots=False)
    poly(ctx, [(-10, 520), (W + 10, 520), (W + 10, H + 10), (-10, H + 10)], CRUST, 10)
    halftone(ctx, lambda c: c.rectangle(0, 520, W, H), 0, 520, W, H, step=26, rmax=11, a=0.3, grad=(0, 1))
    # drill rig
    poly(ctx, [(240, 520), (300, 320), (360, 520)], (0.7, 0.7, 0.75), 7)
    ol(ctx, 6)
    for k in range(4):
        ctx.move_to(250 + k * 15, 480 - k * 50)
        ctx.line_to(350 - k * 15, 480 - k * 50)
    ctx.stroke()
    kb = seg(u, 0.0, cue(line, "dug", 0.5))
    ol(ctx, 12, (0.1, 0.1, 0.12))
    ctx.move_to(300, 520)
    ctx.line_to(300, 520 + 520 * kb)
    ctx.stroke()
    box(ctx, "DEEPEST HOLE EVER DUG", 560, 900, 40, seg(u, cue(line, "deepest", 0.3) - 0.03, cue(line, "deepest", 0.3) + 0.05))
    comic_text(ctx, "7.5 MILES", 560, 1010, 80, YEL, seg(u, cue(line, "seven", 0.75) - 0.04, cue(line, "seven", 0.75) + 0.05))
    # you, in your own tunnel, zooming past
    poly(ctx, [(W - 260, 520), (W - 200, 520), (W - 200, H + 10), (W - 260, H + 10)], (0.12, 0.1, 0.12), 6)
    yy = lerp(600, 1750, seg(u, 0.05, 0.95))
    kid(ctx, W - 230, yy, 46, t, rot=math.pi, arms=1, legs=1)
    ol(ctx, 5)
    for k in range(5):
        ctx.move_to(W - 250 + k * 10, yy - 140 - k * 10)
        ctx.line_to(W - 250 + k * 10, yy - 260 - k * 20)
    ctx.stroke()
    top_title(ctx, "ZOOM!", seg(u, 0.0, 0.1), y=240)


@scene
def sh1_heat(ctx, u, t, line):
    """Earth cut in half; the layers light up from crust to core; a sun icon pops up beside the glowing centre."""
    paper(ctx, t)
    r = 430
    kh = seg(u, cue(line, "hot", 0.2) - 0.05, cue(line, "center", 0.5))
    earth_cut(ctx, W / 2, 1000, r, glow=kh)
    yy = lerp(1000 - r, 1000, seg(u, 0.0, 0.9))
    kid(ctx, W / 2, yy, 26, t, rot=math.pi, arms=1, legs=1)
    for i in range(int(14 * kh)):
        rnd = random.Random(i)
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(120, 360)
        ol(ctx, 6, RED)
        x0, y0 = W / 2 + rr * math.cos(a), 1000 + rr * math.sin(a)
        ctx.move_to(x0, y0)
        ctx.curve_to(x0 + 12, y0 - 20, x0 - 12, y0 - 40, x0 + (6 * math.sin(t * 6 + i)), y0 - 60)
        ctx.stroke()
    ks = seg(u, cue(line, "sun", 0.85) - 0.05, cue(line, "sun", 0.85) + 0.06)
    if ks > 0:
        burst(ctx, 860, 430, 120 * ks, ORNG, t=t, spikes=16)
        disc(ctx, 860, 430, 74 * ks, YEL, 7)
        box(ctx, "AS HOT AS THE SUN'S SURFACE", 470, 470, 34, ks)
    top_title(ctx, "HOT! HOT! HOT!", seg(u, cue(line, "hot", 0.2) - 0.03, cue(line, "hot", 0.2) + 0.06))
    box(ctx, "CENTER", W / 2, 1000 + r + 80, 40, kh)


@scene
def sh1_speed(ctx, u, t, line):
    """A shiny heat suit snaps on; then a giant speedometer needle swings up to 18,000 MPH at the centre."""
    paper(ctx, t, (0.98, 0.9, 0.7))
    kk = seg(u, cue(line, "suit", 0.2) - 0.04, cue(line, "suit", 0.2) + 0.06)
    kid(ctx, 300, 700, 120, t, arms=0.9, legs=0.2, suit=kk > 0.5, face="smile")
    if 0 < kk < 1:
        burst(ctx, 300, 600, 220 * kk, YEL, 1 - kk, t=t)
    box(ctx, "HEAT SUIT ON", 300, 1000, 40, kk)
    cx, cy, R = W / 2 + 120, 1450, 330
    ctx.new_path()
    ctx.arc(cx, cy, R, math.pi, 2 * math.pi)
    ctx.close_path()
    ctx.set_source_rgb(1, 1, 1)
    ctx.fill_preserve()
    ol(ctx, 10)
    ctx.stroke()
    for i in range(7):
        a = math.pi + i / 6 * math.pi
        ol(ctx, 6)
        ctx.move_to(cx + (R - 10) * math.cos(a), cy + (R - 10) * math.sin(a))
        ctx.line_to(cx + (R - 50) * math.cos(a), cy + (R - 50) * math.sin(a))
        ctx.stroke()
    kv = seg(u, 0.3, cue(line, "hour", 0.9))
    a = math.pi + kv * math.pi * 0.95 + 0.02 * math.sin(t * 30) * kv
    ol(ctx, 14, RED)
    ctx.move_to(cx, cy)
    ctx.line_to(cx + (R - 70) * math.cos(a), cy + (R - 70) * math.sin(a))
    ctx.stroke()
    disc(ctx, cx, cy, 26, INKK, 0)
    mph = int(18000 * kv / 100) * 100
    comic_text(ctx, f"{mph:,} MPH", cx, cy + 140, 96, YEL, seg(u, 0.25, 0.35))
    top_title(ctx, "SUPER FAST", seg(u, cue(line, "eighteen", 0.6) - 0.04, cue(line, "eighteen", 0.6) + 0.05), y=260)


@scene
def sh1_up(ctx, u, t, line):
    """Earth cross-section with a red arrow path: you pass the centre and shoot up, the arrow getting thinner as you slow."""
    paper(ctx, t)
    r = 470
    earth_cut(ctx, W / 2, 960, r)
    q = seg(u, 0.0, 0.95)
    y = lerp(960, 960 - r + 40, 1 - (1 - q) ** 2)
    for i in range(12):
        f = i / 12
        yy = lerp(960 + 200, y, f)
        disc(ctx, W / 2, yy, 6 + 14 * (1 - f) * (1 - q), RED, 0, a=0.8)
    kid(ctx, W / 2, y + 60, 30, t, rot=0, arms=1, legs=0.5)
    box(ctx, "SLOWING DOWN...", W / 2, 1600, 50, seg(u, cue(line, "slowing", 0.7) - 0.04, cue(line, "slowing", 0.7) + 0.05))
    top_title(ctx, "UP THE OTHER SIDE!", seg(u, 0.0, 0.12))


@scene
def sh1_peek(ctx, u, t, line):
    """Your head pops out of a hole on the far side of the world (palm tree, beach); a clock badge: 38 MINUTES."""
    paper(ctx, t, (0.98, 0.78, 0.45), dots=False)
    disc(ctx, 830, 380, 110, YEL, 8)
    poly(ctx, [(0, 1150), (W, 1100), (W, H), (0, H)], (0.95, 0.85, 0.55), 8)
    halftone(ctx, lambda c: c.rectangle(0, 1100, W, H - 1100), 0, 1100, W, H, step=26, rmax=9, a=0.2, grad=(0, 1))
    ol(ctx, 26, (0.5, 0.33, 0.2))
    ctx.move_to(180, 1150)
    ctx.curve_to(200, 950, 240, 800, 300, 700)
    ctx.stroke()
    for a in (-2.6, -2.0, -1.2, -0.5):
        poly(ctx, [(300, 700), (300 + 200 * math.cos(a) - 30, 700 + 200 * math.sin(a) + 40), (300 + 210 * math.cos(a), 700 + 210 * math.sin(a))],
             (0.2, 0.6, 0.3), 6)
    ctx.new_path()
    ctx.save()
    ctx.translate(W / 2 + 100, 1250)
    ctx.scale(1, 0.3)
    ctx.arc(0, 0, 160, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(0.08, 0.07, 0.1)
    ctx.fill_preserve()
    ol(ctx, 8)
    ctx.stroke()
    kp = seg(u, cue(line, "pops", 0.15) - 0.04, cue(line, "pops", 0.15) + 0.08)
    ctx.save()
    ctx.rectangle(0, 0, W, 1250)
    ctx.clip()
    kid(ctx, W / 2 + 100, 1250 + 260 - 260 * kp, 110, t, arms=0.8 * kp, legs=0, face="wow")
    ctx.restore()
    if kp > 0.5:
        burst(ctx, W / 2 + 330, 880, 100, YEL, 1, t=t, spikes=10)
        comic_text(ctx, "POP!", W / 2 + 330, 905, 60, RED)
    kt = seg(u, cue(line, "trip", 0.6) - 0.04, cue(line, "trip", 0.6) + 0.06)
    disc(ctx, W / 2, 1600, 130 * kt, PAPER, 8)
    if kt > 0.3:
        ol(ctx, 10)
        ctx.move_to(W / 2, 1600)
        ctx.line_to(W / 2 + 70 * math.cos(-math.pi / 2 + t * 4), 1600 + 70 * math.sin(-math.pi / 2 + t * 4))
        ctx.stroke()
    comic_text(ctx, "38 MINUTES", W / 2, 1830, 96, YEL, seg(u, cue(line, "thirty", 0.85) - 0.04, cue(line, "thirty", 0.85) + 0.05))
    top_title(ctx, "OTHER SIDE OF EARTH", seg(u, 0.0, 0.12))


@scene
def sh1_swing(ctx, u, t, line):
    """The kid misses the edge and swings back and forth through the planet like a pendulum, a dotted trail behind."""
    paper(ctx, t)
    r = 470
    earth_cut(ctx, W / 2, 1000, r)
    km = seg(u, cue(line, "miss", 0.05) - 0.02, cue(line, "back", 0.4))
    ph = math.cos(t * 1.8) if km > 0 else 1.0
    y = 1000 - (r - 30) * ph
    ctx.set_dash([4, 22])
    ol(ctx, 8, RED)
    ctx.move_to(W / 2, 1000 - r + 30)
    ctx.line_to(W / 2, 1000 + r - 30)
    ctx.stroke()
    ctx.set_dash([])
    kid(ctx, W / 2, y, 30, t, rot=0 if ph > 0 else math.pi, arms=1, legs=1)
    for i, (s, yy) in enumerate((("BACK...", 400), ("...AND FORTH", 1640))):
        k = seg(u, cue(line, "forth" if i else "back", 0.6) - 0.05, cue(line, "forth" if i else "back", 0.6) + 0.05)
        comic_text(ctx, s, W / 2, yy, 84, (YEL, TEAL)[i], k, rot=(-0.06, 0.06)[i])
    box(ctx, "FOREVER!", W / 2, 1820, 54, seg(u, cue(line, "forever", 0.9) - 0.04, cue(line, "forever", 0.9) + 0.04), fill=YEL)


@scene
def sh1_end(ctx, u, t, line):
    """Kid waving on top of a cartoon Earth with a comic speech bubble 'Would you take this ride?' and a subscribe button."""
    paper(ctx, t, SKY, dots=False)
    earth_cut(ctx, W / 2, 1650, 560, tunnel=True)
    kid(ctx, W / 2 - 200, 1010, 90, t, arms=0.9 + 0.1 * math.sin(t * 8), legs=0, face="smile")
    pts = [(120, 340), (W - 120, 340), (W - 120, 720), (420, 720), (330, 860), (340, 720), (120, 720)]
    poly(ctx, pts, (1, 1, 1), 9, seg(u, 0.0, 0.1))
    comic_text(ctx, "WOULD YOU", W / 2, 490, 92, RED, seg(u, 0.0, 0.1))
    comic_text(ctx, "TAKE THIS RIDE?", W / 2, 630, 92, RED, seg(u, 0.0, 0.1), max_w=W - 300)
    box(ctx, "TELL ME IN THE COMMENTS", W / 2, 230, 42, seg(u, cue(line, "comments", 0.5) - 0.04, cue(line, "comments", 0.5) + 0.04),
        fill=YEL)
    from ..draw import subscribe_button
    ks = cue(line, "subscribe", 0.75)
    if u > ks - 0.05:
        ctx.save()
        ctx.translate(W / 2 + 180, 1180)
        ctx.scale(1.3, 1.3)
        subscribe_button(ctx, 0, 0, seg(u, ks - 0.05, 1.0))
        ctx.restore()


@scene
def thumb_sh1(ctx, th):
    """Cover: a kid diving head-first into an Earth cut in half, title in comic letters."""
    paper(ctx, 0.3)
    earth_cut(ctx, W / 2, 1250, 560, glow=0.6)
    kid(ctx, W / 2, 560, 110, 0.3, rot=math.pi, arms=1, legs=0.8)
    speed_lines(ctx, 0.3, 20, 0.35)
    comic_text(ctx, "WHAT IF YOU", W / 2, 230, 110, YEL, rot=-0.04)
    comic_text(ctx, "JUMPED IN?", W / 2, 370, 130, RED, rot=-0.04)
