"""Short 001 - What If You Jumped Into a Hole Through the Earth?
Look: POP-COMIC HALFTONE. Thick black outlines, halftone dots, flat red / yellow / teal, speed lines, comic bursts.
Vertical 1080x1920. Ordinary kid in a home-made super suit (Earth topic, no astronaut).
Direction rule of the story: he falls in at START (green flag) and must come out at the FAR SIDE (red flag)."""
import math
import random

import cairocffi as cairo

from ..draw import W, H, lerp, note_text, seg, subscribe_button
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
GRASS = (0.45, 0.75, 0.35)
SKIN = (0.98, 0.80, 0.65)
WHT = (1, 1, 1)
PI = math.pi
TAU = 2 * math.pi


# --------------------------------------------------------------------------------------------- drawing parts
def bg(ctx, col):
    ctx.set_source_rgb(*col)
    ctx.paint()


def mix(a, b, k):
    return tuple(lerp(x, y, k) for x, y in zip(a, b))


def ol(ctx, w=8, col=INKK, a=1.0):
    ctx.set_line_width(w)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(*col, a)


def fs(ctx, fill, w=8, a=1.0):
    """Fill + black outline for the current path."""
    ctx.set_source_rgba(*fill, a)
    ctx.fill_preserve()
    if w:
        ol(ctx, w, INKK, a)
        ctx.stroke()
    ctx.new_path()


def poly(ctx, pts, fill, w=8, a=1.0):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    fs(ctx, fill, w, a)


def disc(ctx, x, y, r, fill, w=8, a=1.0, sy=1.0):
    if r <= 0.5:
        return
    ctx.new_path()
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1, sy)
    ctx.arc(0, 0, r, 0, TAU)
    ctx.restore()
    fs(ctx, fill, w, a)


def dots(ctx, clip, x0, y0, x1, y1, step=26, rmax=9, a=0.25, grad=(0, 1), col=INKK, off=0.0):
    """Halftone shading: dots grow along `grad`; `off` scrolls them vertically."""
    ctx.save()
    ctx.new_path()
    clip(ctx)
    ctx.clip()
    ctx.set_source_rgba(*col, a)
    sh = off % (2 * step)
    for j, y in enumerate(range(int(y0) - 2 * step, int(y1) + step, step)):
        for x in range(int(x0) + j % 2 * step // 2, int(x1) + step, step):
            yy = y + sh
            k = ((x - x0) / max(1, x1 - x0)) * grad[0] + ((yy - y0) / max(1, y1 - y0)) * grad[1]
            r = rmax * max(0.0, min(1.0, k))
            if r > 0.8:
                ctx.new_sub_path()
                ctx.arc(x, yy, r, 0, TAU)
    ctx.fill()
    ctx.restore()


def rays(ctx, x, y, t, c1, c2, n=14, speed=0.25, a=1.0):
    """Comic sunburst turning slowly behind the action."""
    ctx.set_source_rgba(*c1, a)
    ctx.paint()
    ctx.set_source_rgba(*c2, a)
    for i in range(n):
        g = i * TAU / n + t * speed
        ctx.move_to(x, y)
        ctx.line_to(x + 2600 * math.cos(g), y + 2600 * math.sin(g))
        ctx.line_to(x + 2600 * math.cos(g + PI / n), y + 2600 * math.sin(g + PI / n))
        ctx.close_path()
    ctx.fill()


def font(ctx, size):
    ctx.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(max(1, size))


def big(ctx, s, x, y, size, fill=YEL, k=1.0, rot=0.0, max_w=None):
    """Comic lettering that pops in with a bounce (k 0..1). (x, y) = middle of the text."""
    if k <= 0.02:
        return
    font(ctx, size)
    e = ctx.text_extents(s)
    if max_w and e[4] > max_w:
        size *= max_w / e[4]
        font(ctx, size)
        e = ctx.text_extents(s)
    z = k * (1 + 0.35 * math.sin(min(1, k) * PI))
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(z, z)
    bx, by = -e[4] / 2, size * 0.35
    note_text(ctx, s, bx, by - size * 0.72, -bx, by, k)
    ctx.move_to(bx + size * 0.07, by + size * 0.08)
    ctx.text_path(s)
    ol(ctx, size * 0.2)
    ctx.stroke_preserve()
    ctx.fill()
    ctx.move_to(bx, by)
    ctx.text_path(s)
    ol(ctx, size * 0.17)
    ctx.stroke()
    ctx.move_to(bx, by)
    ctx.text_path(s)
    ctx.set_source_rgb(*fill)
    ctx.fill()
    ctx.restore()
    ctx.new_path()


def box(ctx, s, x, y, size=46, k=1.0, fill=PAPER, rot=0.0):
    """Comic caption box, opens like a shutter."""
    if k <= 0.02:
        return
    font(ctx, size)
    e = ctx.text_extents(s)
    w, h = e[4] + size, size * 1.6
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(k, 1)
    ctx.rectangle(-w / 2 + 9, -h / 2 + 9, w, h)
    ctx.set_source_rgb(*INKK)
    ctx.fill()
    ctx.rectangle(-w / 2, -h / 2, w, h)
    fs(ctx, fill, 6)
    note_text(ctx, s, -w / 2, -h / 2, w / 2, h / 2, k)
    ctx.move_to(-e[4] / 2, size * 0.35)
    ctx.set_source_rgb(*INKK)
    ctx.show_text(s)
    ctx.restore()
    ctx.new_path()


def burst(ctx, x, y, r, fill=YEL, spikes=14, t=0.0, a=1.0):
    if r < 2:
        return
    pts = []
    for i in range(spikes * 2):
        g = i * PI / spikes + t * 0.4
        rr = r * ((1 + 0.06 * math.sin(t * 9 + i)) if i % 2 == 0 else 0.7)
        pts.append((x + rr * math.cos(g), y + rr * math.sin(g)))
    poly(ctx, pts, fill, 8, a)


def pop(u, c, d=0.07):
    """0..1 pop that starts on the spoken word (c = cue)."""
    return seg(u, c - 0.01, c + d)


def nth(line, word, n, default):
    """cue() for the n-th time a word is spoken in the line."""
    hits = [w[1] for w in line.get("_words") or [] if w[0].lower().strip(".,?!").startswith(word)]
    return min(0.97, hits[n] / line["_d"]) if len(hits) > n else default


def shake(ctx, t, amp):
    ctx.translate(amp * math.sin(t * 47), amp * math.cos(t * 39))


# --------------------------------------------------------------------------------------------- the kid
def limb(ctx, x, y, a1, a2, L, w, col, tip, tip_r):
    """Two-part bendy limb. Angle 0 = straight down, positive = to the right, PI = straight up."""
    mx, my = x + L * math.sin(a1), y + L * math.cos(a1)
    ex, ey = mx + L * math.sin(a2), my + L * math.cos(a2)
    for ww, c in ((w + 13, INKK), (w, col)):
        ol(ctx, ww, c)
        ctx.move_to(x, y)
        ctx.line_to(mx, my)
        ctx.line_to(ex, ey)
        ctx.stroke()
    disc(ctx, ex, ey, tip_r, tip, 6)


POSES = {   # left arm (upper, lower), right arm, left leg, right leg
    "stand": ((-0.35, -0.15), (0.35, 0.15), (-0.12, -0.05), (0.12, 0.05)),
    "cheer": ((-2.5, -2.9), (2.5, 2.9), (-0.25, -0.05), (0.25, 0.05)),
    "flail": ((-2.1, -2.7), (2.1, 2.7), (-0.6, 0.3), (0.6, -0.3)),
    "fly": ((-2.95, -3.1), (0.5, 0.2), (-0.1, 0.0), (0.12, 0.3)),
}


def kid(ctx, x, y, s, t=0.0, rot=0.0, pose="stand", suit=True, face="smile", wind=(0, 1), run=0.0, squash=1.0, wave=0.0):
    """The hero, head at the top, about 3.4 * s tall. `wind` = where scarf and hair are blown (his own up/down/left/right)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s / 100 / squash ** 0.5, s / 100 * squash)
    la, ra, ll, rl = [list(p) for p in POSES[pose]]
    if pose == "flail":
        for p, ph in ((la, 0), (ra, 1.7), (ll, 3.1), (rl, 4.4)):
            p[0] += 0.45 * math.sin(t * 13 + ph)
            p[1] += 0.55 * math.sin(t * 13 + ph + 0.9)
    elif run:
        r = math.sin(t * 15)
        ll, rl = [0.85 * r, 0.85 * r - 0.7], [-0.85 * r, -0.85 * r - 0.7]
        la, ra = [-0.9 * r, -0.9 * r + 1.3], [0.9 * r, 0.9 * r + 1.3]
    else:
        b = 0.07 * math.sin(t * 5)
        la[0] -= b
        ra[0] += b
    if wave:
        ra = [2.4, 2.9 + 0.55 * math.sin(t * 11)]
    main = TEAL if suit else YEL
    leg = TEAL if suit else (0.2, 0.35, 0.75)
    hand = RED if suit else SKIN
    # scarf (red, flutters in the wind)
    wx, wy = wind
    pts = []
    for i in range(9):
        d = i * 21
        side = 12 * math.sin(t * 14 - i * 0.9) * i / 4
        pts.append((wx * d - wy * side, -52 + wy * d + wx * side))
    for ww, c in ((36, INKK), (23, RED)):
        ol(ctx, ww, c)
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.stroke()
    limb(ctx, -22, 58, *ll, 52, 27, leg, RED if suit else INKK, 19)
    limb(ctx, 22, 58, *rl, 52, 27, leg, RED if suit else INKK, 19)
    limb(ctx, -42, -30, *la, 46, 22, main, hand, 16)
    ctx.new_path()                                                       # body
    ctx.move_to(-46, -52)
    ctx.curve_to(-54, 0, -46, 40, -36, 72)
    ctx.line_to(36, 72)
    ctx.curve_to(46, 40, 54, 0, 46, -52)
    ctx.close_path()
    fs(ctx, main, 7)
    if suit:
        ctx.rectangle(-42, 38, 84, 17)
        fs(ctx, YEL, 5)
        burst(ctx, 0, -6, 27, YEL, 8, 0)
        disc(ctx, 0, -6, 9 + 2 * math.sin(t * 8), WHT, 4)
    limb(ctx, 42, -30, *ra, 46, 22, main, hand, 16)
    ctx.new_path()                                                       # hair behind
    for i in range(5):
        hx = -44 + i * 22
        ctx.move_to(hx - 14, -140)
        ctx.line_to(hx + wx * 26 + 5 * math.sin(t * 16 + i), -176 + wy * 14 + abs(i - 2) * 9)
        ctx.line_to(hx + 16, -140)
    fs(ctx, (0.30, 0.17, 0.10), 6)
    disc(ctx, 0, -108, 56, SKIN, 7)                                      # head
    ctx.new_path()
    ctx.arc(0, -112, 55, PI * 1.03, PI * 1.97)
    ctx.curve_to(30, -146, 10, -132, -8, -142)
    ctx.curve_to(-25, -132, -40, -132, -55, -118)
    ctx.close_path()
    fs(ctx, (0.30, 0.17, 0.10), 6)
    if suit:                                                             # goggles strap
        ol(ctx, 12, RED)
        ctx.move_to(-54, -112)
        ctx.line_to(54, -112)
        ctx.stroke()
    blink = (t % 2.6) < 0.09
    wide = face in ("wow", "scared")
    for ex in (-21, 21):                                                 # eyes
        if suit:
            disc(ctx, ex, -108, 23, (0.82, 0.96, 1.0), 6)
        if blink:
            ol(ctx, 5)
            ctx.move_to(ex - 10, -106)
            ctx.line_to(ex + 10, -106)
            ctx.stroke()
        else:
            disc(ctx, ex, -108, 15 if wide else 12, WHT, 3)
            disc(ctx, ex + 3 * math.sin(t * 2.3), -106 + 3 * math.cos(t * 1.7), 6, INKK, 0)
    ol(ctx, 6)
    for sd in (-1, 1):                                                   # brows
        up = 11 if wide else 0
        ctx.move_to(sd * 10, -136 - up)
        ctx.line_to(sd * 34, -139 - up + (6 if face == "smile" else 9))
    ctx.stroke()
    for sd in (-1, 1):
        disc(ctx, sd * 38, -84, 8, (0.98, 0.55, 0.45), 0, 0.6)
    ctx.new_path()                                                       # mouth
    if face == "wow":
        disc(ctx, 0, -74, 12 + 2 * math.sin(t * 9), (0.45, 0.08, 0.10), 5, sy=1.25)
    elif face == "scared":
        ctx.rectangle(-22, -82, 44, 18)
        fs(ctx, WHT, 5)
        ol(ctx, 3)
        for mx in (-11, 0, 11):
            ctx.move_to(mx, -82)
            ctx.line_to(mx, -64)
        ctx.stroke()
    else:
        ctx.arc(0, -84, 22, 0.05, PI - 0.05)
        ctx.close_path()
        fs(ctx, (0.45, 0.08, 0.10), 5)
        disc(ctx, 0, -70, 8, (0.95, 0.4, 0.4), 0)
    ctx.restore()
    ctx.new_path()


def flag(ctx, x, y, s, col, t):
    ol(ctx, 9)
    ctx.move_to(x, y)
    ctx.line_to(x, y - s)
    ctx.stroke()
    w = 8 * math.sin(t * 8)
    ctx.move_to(x, y - s)
    ctx.curve_to(x + s * 0.3, y - s - w, x + s * 0.5, y - s * 0.8 + w, x + s * 0.8, y - s * 0.75)
    ctx.line_to(x, y - s * 0.5)
    ctx.close_path()
    fs(ctx, col, 6)


def globe(ctx, r, t, glow=0.0):
    """Earth cut open around (0,0) with the tunnel from top to bottom. Land and sea on the rim, moving core."""
    disc(ctx, 0, 0, r * 1.05, (0.25, 0.55, 0.85), 10)
    for a0, a1 in ((-1.9, -1.1), (-0.4, 0.3), (0.9, 1.9), (2.5, 3.3)):
        ol(ctx, r * 0.05, GRASS)
        ctx.arc(0, 0, r * 1.022, a0, a1)
        ctx.stroke()
    disc(ctx, 0, 0, r, CRUST, 7)
    disc(ctx, 0, 0, r * 0.93, MANT, 6)
    for i in range(9):                                       # mantle slowly turning over
        g = i * TAU / 9 + 0.15 * t
        ol(ctx, 9, (0.70, 0.25, 0.12))
        ctx.new_sub_path()
        ctx.arc(r * 0.74 * math.cos(g), r * 0.74 * math.sin(g), r * 0.085, t * 2 + i, t * 2 + i + 4)
        ctx.stroke()
    disc(ctx, 0, 0, r * 0.55, OUTC, 6)
    for i in range(6):
        ol(ctx, 8, YEL)
        ctx.new_sub_path()
        g = i * TAU / 6 - t * 0.9
        ctx.arc(0, 0, r * (0.32 + 0.03 * i), g, g + 0.7)
        ctx.stroke()
    disc(ctx, 0, 0, r * (0.2 + 0.008 * math.sin(t * 7)), INNC, 6)
    dots(ctx, lambda c: c.arc(0, 0, r, 0, TAU), -r, -r, r, r, 24, 9, 0.18, (0.7, 0.3))
    if glow > 0:
        rg = cairo.RadialGradient(0, 0, 0, 0, 0, r * 0.8)
        rg.add_color_stop_rgba(0, 1, 1, 0.8, 0.85 * glow)
        rg.add_color_stop_rgba(1, 1, 0.6, 0.2, 0)
        ctx.set_source(rg)
        ctx.arc(0, 0, r * 0.8, 0, TAU)
        ctx.fill()
    tw = r * 0.085
    ctx.rectangle(-tw, -r * 1.07, tw * 2, r * 2.14)
    fs(ctx, (0.13, 0.10, 0.13), 7)


def cloud(ctx, x, y, s, a=1.0):
    ctx.new_path()
    for dx, dy, r in ((-60, 8, 42), (0, -18, 58), (62, 6, 44)):
        ctx.new_sub_path()
        ctx.arc(x + dx * s, y + dy * s, r * s, 0, TAU)
    ol(ctx, 14, INKK, a)
    ctx.stroke_preserve()
    ctx.set_source_rgba(1, 1, 1, a)
    ctx.fill()


# --------------------------------------------------------------------------------------------- scenes
@scene
def sh1_hook(ctx, u, t, line):
    """He sprints across a park, the super suit snaps on, he leaps into the hole; the camera dives in after him."""
    ks, kj, kh = cue(line, "suit", 0.35), cue(line, "jump", 0.5), cue(line, "happens", 0.9)
    hx, hy = 640, 1300
    z = 1 + 0.12 * u + 5.5 * seg(u, kh, kh + 0.14) ** 2
    ctx.save()
    ctx.translate(hx, hy)
    ctx.scale(z, z)
    ctx.translate(-hx, -hy)
    rays(ctx, 860, 480, t, SKY, mix(SKY, WHT, 0.28))
    burst(ctx, 860, 500, 125, YEL, 16, t)
    disc(ctx, 860, 500, 84, (1, 0.9, 0.4), 7)
    for i, (cx, cy, s) in enumerate(((150, 640, 0.9), (560, 760, 0.6), (980, 700, 0.8))):
        cloud(ctx, (cx - t * 34 * (1 + i * 0.4)) % 1400 - 160, cy, s)
    ctx.move_to(-50, 1130)
    for i in range(13):
        ctx.line_to(-50 + i * 100, 1000 + 60 * math.sin(i * 1.1) + 30 * math.sin(i * 2.7))
    ctx.line_to(W + 200, 1200)
    ctx.line_to(-50, 1200)
    fs(ctx, (0.30, 0.62, 0.42), 8)
    ctx.rectangle(-100, 1120, W + 200, 900)
    fs(ctx, GRASS, 8)
    dots(ctx, lambda c: c.rectangle(-50, 1120, W + 100, 800), 0, 1120, W, H, 30, 11, 0.22)
    rnd = random.Random(4)
    for _ in range(26):                                           # grass moving in the wind
        gx, gy = rnd.uniform(0, W), rnd.uniform(1180, 1880)
        if abs(gx - hx) < 340 and abs(gy - hy) < 130:
            continue
        ol(ctx, 7, (0.22, 0.5, 0.22))
        for d in (-12, 0, 12):
            ctx.move_to(gx + d, gy)
            ctx.line_to(gx + d * 1.8 + 8 * math.sin(t * 4 + gx), gy - 34)
        ctx.stroke()
    disc(ctx, hx, hy, 318, CRUST, 10, sy=0.33)
    disc(ctx, hx, hy + 6, 278, INKK, 0, sy=0.33)
    flag(ctx, hx + 330, hy + 20, 210, (0.2, 0.7, 0.35), t)
    # the kid: sprint -> leap -> gone
    k = seg(u, kj - 0.02, kj + 0.3)
    if k < 1:
        ctx.save()
        ctx.rectangle(-200, -400, W + 400, hy + 400)              # hidden behind the front edge of the hole
        ctx.new_sub_path()
        ctx.save()
        ctx.translate(hx, hy)
        ctx.scale(1, 0.33)
        ctx.arc(0, 0, 278, 0, TAU)
        ctx.restore()
        ctx.clip()
        if k <= 0:
            x = lerp(60, 285, min(1, u / max(0.05, kj)))
            kid(ctx, x, 1110 - 26 * abs(math.sin(t * 15)), 112, t, rot=0.12, run=1, suit=u > ks, wind=(-1, 0.1))
            for i in range(5):                                    # dust from his shoes
                d = (t * 2.4 + i / 5) % 1
                disc(ctx, x - 50 - 170 * d, 1285 - 40 * d, 10 + 26 * d, PAPER, 5, 1 - d)
        else:
            x, y = lerp(285, hx, k), 1110 - 470 * math.sin(min(1, k * 1.25) * PI * 0.8) + 760 * max(0, k - 0.62) ** 1.4 * 2.6
            kid(ctx, x, y, 118, t, rot=k * k * PI, pose="flail" if k > 0.4 else "cheer", face="wow", wind=(0, 1))
        ctx.restore()
    if 0 < u - ks < 0.11:                                         # suit snaps on
        q = (u - ks) / 0.11
        xs = lerp(60, 285, min(1, u / max(0.05, kj)))
        for i in range(12):
            g = i * TAU / 12
            ol(ctx, 13 * (1 - q) + 1, YEL if i % 2 else WHT)
            ctx.move_to(xs + (120 + 160 * q) * math.cos(g), 1090 + (120 + 160 * q) * math.sin(g))
            ctx.line_to(xs + (170 + 190 * q) * math.cos(g), 1090 + (170 + 190 * q) * math.sin(g))
            ctx.stroke()
    ctx.restore()
    if u < kh + 0.02:
        big(ctx, "WHAT IF YOU", W / 2, 235, 118, YEL, 1 - pop(u, kh, 0.03), -0.04)
        big(ctx, "JUMPED IN?", W / 2, 375, 140, RED, 1 - pop(u, kh, 0.03), -0.04)
    q = pop(u, kh, 0.06)
    if q > 0:
        burst(ctx, W / 2, 800, 330 * q, YEL, 16, t)
        big(ctx, "?", W / 2, 800, 440, RED, q, 0.12 * math.sin(t * 8))


@scene
def sh1_drop(ctx, u, t, line):
    """Looking down the shaft: rock rings rush past faster and faster while he tumbles; FASTER! lands on every word."""
    bg(ctx, INKK)
    cx, cy = W / 2 + 60 * math.sin(t * 1.3), 900 + 50 * math.cos(t * 1.1)
    ph = 1.4 * t + 0.9 * t * t
    cols = ((0.42, 0.29, 0.22), (0.55, 0.38, 0.27), (0.36, 0.25, 0.22), (0.62, 0.45, 0.30))
    ctx.save()
    shake(ctx, t, 3 + 9 * u)
    n0 = math.floor(ph)
    for i in range(0, 15):                                        # biggest (nearest) ring first
        z = i + 1 - (ph - n0)
        r = 1500 / (z + 0.35)
        rr = random.Random((n0 + i) % 400)
        pts = []
        for j in range(18):
            g = j * TAU / 18 + rr.uniform(-0.08, 0.08)
            q = r * rr.uniform(0.9, 1.12)
            pts.append((cx + (q * math.cos(g)), cy + (q * math.sin(g))))
        c = mix(cols[(n0 + i) % 4], INKK, min(0.92, z / 11))
        poly(ctx, pts, c, max(2, 11 - z))
    disc(ctx, cx, cy, 80, INKK, 0)
    disc(ctx, cx, cy, 26 + 8 * math.sin(t * 6), ORNG, 0, 0.85)     # the hot core glimmers far below
    rnd = random.Random(9)
    for i in range(34):                                           # speed lines + flying stones
        g = rnd.uniform(0, TAU)
        d = (rnd.random() + ph * 0.55) % 1
        a, b = 170 + 1000 * d * d, 170 + 1000 * d * d + 60 + 260 * d * (0.4 + u)
        if i % 4:
            ol(ctx, 3 + 7 * d, PAPER, 0.75)
            ctx.move_to(cx + a * math.cos(g), cy + a * math.sin(g))
            ctx.line_to(cx + b * math.cos(g), cy + b * math.sin(g))
            ctx.stroke()
        else:
            poly(ctx, [(cx + a * math.cos(g) + (8 + 40 * d) * math.cos(m * 1.3 + t * 5), cy + a * math.sin(g) + (8 + 40 * d) * math.sin(m * 1.3 + t * 5)) for m in range(5)],
                 cols[i % 4], 5)
    ctx.restore()
    kid(ctx, cx + 30 * math.sin(t * 3), cy + 30 + 26 * math.sin(t * 4), 165 - 25 * u, t, rot=2.4 + t * 1.1 + 0.4 * math.sin(t * 3),
        pose="flail", face="wow", wind=(0, 1))
    for i, (d, y, col) in enumerate(((0.4, 1290, YEL), (0.62, 1400, ORNG), (0.82, 1510, RED))):
        k = seg(u, nth(line, "faster", i, d) - 0.02, nth(line, "faster", i, d) + 0.08)
        big(ctx, "FASTER!", W / 2 + (i - 1) * 70, y - 15, 84 + i * 11, col, k, (-0.05, 0.03, -0.03)[i])
    big(ctx, "YOU FALL!", W / 2, 280, 140, YEL, seg(u, 0.02, 0.14), -0.05)


@scene
def sh1_kola(ctx, u, t, line):
    """The camera falls beside him past the drill rig, fossils and gems; the deepest hole ever ends - he flies on."""
    c_end = cue(line, "miles", 0.85)
    dep = 9.0 * (u / max(0.1, c_end)) ** 1.25 if u < c_end else 9.0 + 34 * (u - c_end)
    px = 250
    top = 830 - dep * px                                          # screen y of the surface
    bg(ctx, SKY)
    if top > -500:
        rays(ctx, 800, top - 500, t, SKY, mix(SKY, WHT, 0.28))
        cloud(ctx, 760 - t * 40, top - 470, 0.9)
        cloud(ctx, 200 - t * 25, top - 620, 0.7)
    bands = ((0, GRASS), (0.25, (0.62, 0.45, 0.30)), (2.2, (0.52, 0.36, 0.27)), (4.6, (0.45, 0.33, 0.33)), (7.6, (0.40, 0.24, 0.24)),
             (11.5, (0.52, 0.22, 0.17)))
    for d, col in bands:
        y = top + d * px
        if y > H + 40:
            continue
        ctx.move_to(-30, H + 60)
        for i in range(13):
            ctx.line_to(-30 + i * 95, y + (0 if d == 0 else 26 * math.sin(i * 1.7 + d * 3)))
        ctx.line_to(W + 40, H + 60)
        ctx.close_path()
        fs(ctx, col, 9)
    y0 = max(0, top)
    dots(ctx, lambda c: c.rectangle(0, y0, W, H - y0), 0, y0, W, H, 32, 9, 0.16, (0.3, 0.6), off=-dep * px)
    rnd = random.Random(21)
    for i in range(44):                                           # things buried in the ground
        d, x = 0.9 + i * 0.36, rnd.choice((rnd.uniform(40, 200), rnd.uniform(370, 560), rnd.uniform(930, 1040)))
        y = top + d * px
        kind = rnd.randrange(4)
        if not -80 < y < H + 80:
            continue
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(rnd.uniform(-0.6, 0.6) + 0.06 * math.sin(t * 5 + i))
        if kind == 0:                                             # bone
            for ww, c in ((30, INKK), (18, PAPER)):
                ol(ctx, ww, c)
                ctx.move_to(-34, 0)
                ctx.line_to(34, 0)
                for bx in (-40, 40):
                    ctx.move_to(bx, -11)
                    ctx.line_to(bx, 11)
                ctx.stroke()
        elif kind == 1:                                           # gem
            poly(ctx, [(-32, -10), (-15, -30), (15, -30), (32, -10), (0, 32)], (0.45, 0.9, 0.9), 6)
        elif kind == 2:                                           # ammonite
            disc(ctx, 0, 0, 34, (0.85, 0.7, 0.5), 6)
            ol(ctx, 6)
            for m in range(34):
                g = m * 0.42
                ctx.line_to((30 - m * 0.85) * math.cos(g), (30 - m * 0.85) * math.sin(g))
            ctx.stroke()
        else:
            poly(ctx, [(-36, 12), (-22, -22), (16, -28), (38, 2), (12, 27)], (0.5, 0.45, 0.45), 6)
        ctx.restore()
    # borehole + rig (left), your tunnel (right)
    if top > -420:
        poly(ctx, [(190, top), (270, top - 330), (300, top - 330), (380, top)], RED, 9)
        for m in range(4):
            ol(ctx, 7)
            ctx.move_to(202 + m * 19, top - 50 - m * 78)
            ctx.line_to(368 - m * 19, top - 50 - m * 78)
            ctx.stroke()
    yb = top + 7.6 * px
    ctx.rectangle(268, top, 34, yb - top)
    fs(ctx, INKK, 0)
    ol(ctx, 9, (0.75, 0.75, 0.8))
    ctx.move_to(285, top - 300)
    ctx.line_to(285, yb - 30)
    ctx.stroke()
    poly(ctx, [(255, yb - 45), (315, yb - 45), (285, yb + 25 + 5 * math.sin(t * 40))], (0.8, 0.8, 0.85), 8)
    ctx.rectangle(640, top, 250, H - top + 200)
    fs(ctx, (0.13, 0.10, 0.13), 10)
    for i in range(14):
        yy = (i * 171 - dep * px * 1.25) % (H + 300) - 150
        ol(ctx, 6, PAPER, 0.6)
        xx = 665 + (i * 67) % 205
        if yy > top + 20:
            ctx.move_to(xx, yy)
            ctx.line_to(xx, yy + 110)
            ctx.stroke()
    kid(ctx, 765 + 16 * math.sin(t * 5), 900 + 26 * math.sin(t * 3), 96, t, rot=PI + 0.25 * math.sin(t * 4), pose="flail",
        face="wow" if u < 0.6 else "smile", wind=(0, 1))
    kd = pop(u, cue(line, "deepest", 0.35))
    if kd > 0:
        box(ctx, "DEEPEST HOLE EVER DUG", W / 2, 245, 58, kd)
        big(ctx, "7.5 MILES!", W / 2, 385, 130, YEL, pop(u, cue(line, "seven", 0.7)), -0.04)
    box(ctx, f"{dep:4.1f} MILES DOWN", 330, 1460, 46, 1.0, YEL)


@scene
def sh1_heat(ctx, u, t, line):
    """Rock turns to red mantle, liquid iron, blazing core; a thermometer climbs until it bursts next to the Sun."""
    kc, ks = cue(line, "center", 0.4), cue(line, "sun", 0.92)
    q = min(1.0, u / max(0.1, ks))
    a = 3 * q
    seq = (CRUST, MANT, OUTC, INNC)
    i = min(2, int(a))
    base = mix(seq[i], seq[i + 1], seg(a - i, 0.2, 0.8))
    bg(ctx, base)
    dk = mix(base, RED, 0.35)
    for n in range(20):                                           # lava blobs streaming up past him
        rnd = random.Random(n)
        sp = rnd.uniform(500, 1100)
        y = H + 200 - (rnd.uniform(0, 2400) + t * sp * (0.7 + u)) % 2400
        x = rnd.uniform(0, W) + 40 * math.sin(t * 3 + n)
        disc(ctx, x, y, rnd.uniform(30, 110), dk if n % 3 else mix(base, YEL, 0.6), 7, sy=1.25)
    dots(ctx, lambda c: c.rectangle(0, 0, W, H), 0, 0, W, H, 34, 11, 0.16, (0, 1), RED, off=-t * 900)
    for n in range(7):                                            # heat waves
        ol(ctx, 11, WHT, 0.35)
        x = 330 + n * 110
        for m in range(26):
            y = H - m * 76 - (t * 700) % 76
            ctx.line_to(x + 24 * math.sin(m * 0.8 + t * 6 + n), y)
        ctx.stroke()
    shx = 7 * q
    ctx.save()
    shake(ctx, t, shx)
    gl = cairo.RadialGradient(650, 960, 60, 650, 960, 430)
    gl.add_color_stop_rgba(0, 1, 1, 0.8, 0.8 * q)
    gl.add_color_stop_rgba(1, 1, 0.9, 0.3, 0)
    ctx.set_source(gl)
    ctx.paint()
    kid(ctx, 650 + 24 * math.sin(t * 4), 960 + 24 * math.sin(t * 3), 158, t, rot=PI + 0.3 * math.sin(t * 3), pose="flail",
        face="scared" if u > 0.2 else "wow", wind=(0, 1))
    for n in range(8):                                            # sweat
        d = (t * 1.7 + n / 8) % 1
        g = n * TAU / 8 + 0.4
        x, y = 650 + (150 + 210 * d) * math.cos(g), 1090 + (110 + 200 * d) * math.sin(g) - 260 * d
        disc(ctx, x, y, 14 * (1 - d) + 3, (0.55, 0.85, 1.0), 5, 1, 1.4)
    ctx.restore()
    # thermometer
    tx, t0, t1 = 160, 1370, 560
    ctx.new_path()
    ctx.arc(tx, t1, 48, PI, TAU)
    ctx.line_to(tx + 48, t0)
    ctx.line_to(tx - 48, t0)
    ctx.close_path()
    fs(ctx, PAPER, 9)
    disc(ctx, tx, t0 + 30, 88, RED, 9)
    lv = lerp(t0, t1 - 10, q)
    ctx.rectangle(tx - 26, lv, 52, t0 - lv + 20)
    fs(ctx, RED, 0)
    for n in range(8):
        ol(ctx, 6)
        ctx.move_to(tx + 48, t0 - 60 - n * 95)
        ctx.line_to(tx + 22, t0 - 60 - n * 95)
    ctx.stroke()
    disc(ctx, tx - 28, t0 + 6, 16, WHT, 0, 0.7)
    if u > ks - 0.02:
        w = pop(u, ks, 0.05)
        burst(ctx, tx, t1 - 20, 150 * w, YEL, 12, t)
        for n in range(9):
            g = -PI * n / 8
            disc(ctx, tx + 190 * w * math.cos(g), t1 - 20 + 190 * w * math.sin(g), 14, RED, 5)
    big(ctx, "SO HOT!", W / 2, 260, 150, RED if q < 0.5 else ORNG, pop(u, cue(line, "hot", 0.2)), 0.04 * math.sin(t * 9))
    if u > kc:
        box(ctx, f"{int(10800 * min(1, q) / 100) * 100:,}°F", 650, 1470, 66, pop(u, kc), YEL)
    w = pop(u, ks, 0.05)
    if w > 0:
        burst(ctx, 885, 500, 175 * w, ORNG, 18, t)
        disc(ctx, 885, 500, 112 * w, YEL, 8)
        big(ctx, "= SUN", 885, 500, 74, WHT, w)


@scene
def sh1_speed(ctx, u, t, line):
    """He shoots through the glowing centre like a comet above a giant speedometer that hits 18,000 mph."""
    k_ok, kc, kv0, kv1 = cue(line, "survives", 0.2), cue(line, "center", 0.4), cue(line, "hit", 0.5), cue(line, "hour", 0.93)
    v = seg(u, 0.0, 0.25) * 0.55 + seg(u, kv0, kv1) * 0.45
    rays(ctx, W / 2, 780, t * (1 + 5 * v), YEL, ORNG, 16, 0.5)
    dots(ctx, lambda c: c.rectangle(0, 0, W, H), 0, 0, W, H, 34, 11, 0.2, (0, 1), RED)
    rnd = random.Random(3)
    for i in range(26):                                           # lines rush up: he is still falling DOWN
        L = rnd.uniform(180, 520) * (0.5 + v)
        y = H - (rnd.uniform(0, 2600) + t * 3400 * rnd.uniform(0.7, 1.3) * (0.5 + v)) % (H + L + 200)
        x = rnd.uniform(0, W)
        ol(ctx, rnd.uniform(5, 13), WHT, 0.8)
        ctx.move_to(x, y)
        ctx.line_to(x, y + L)
        ctx.stroke()
    ctx.save()
    shake(ctx, t, 12 * v)
    x, y = W / 2 + 20 * math.sin(t * 5), 720 + 26 * math.sin(t * 4)
    for r, c in ((1.0, RED), (0.72, ORNG), (0.46, YEL)):          # comet flame behind his feet (above him)
        ctx.new_path()
        ctx.move_to(x - 190 * r, y + 60)
        for j in range(7):
            ctx.line_to(x - 190 * r + j * 63 * r, y - (430 if j % 2 else 230) * r * (0.75 + 0.5 * v) - 45 * math.sin(t * 21 + j * 2))
        ctx.line_to(x + 190 * r, y + 60)
        ctx.curve_to(x + 190 * r, y + 350 * r, x - 190 * r, y + 350 * r, x - 190 * r, y + 60)
        fs(ctx, c, 8)
    kid(ctx, x, y + 20, 135, t, rot=PI + 0.08 * math.sin(t * 9), pose="fly", face="smile" if u < kv0 else "wow", wind=(0, 1))
    ctx.restore()
    # speedometer
    cx, cy, R = W / 2, 1450, 400
    ctx.save()
    shake(ctx, t, 6 * seg(u, kv1 - 0.1, kv1))
    ctx.arc(cx, cy, R + 34, PI, TAU)
    ctx.close_path()
    fs(ctx, INKK, 0)
    ctx.arc(cx, cy, R, PI, TAU)
    ctx.close_path()
    fs(ctx, PAPER, 8)
    for a0, a1, c in ((0, 0.4, TEAL), (0.4, 0.75, YEL), (0.75, 1, RED)):
        ol(ctx, 46, c)
        ctx.set_line_cap(cairo.LINE_CAP_BUTT)
        ctx.arc(cx, cy, R - 40, PI + a0 * PI, PI + a1 * PI)
        ctx.stroke()
    for i in range(19):
        g = PI + i / 18 * PI
        ol(ctx, 10 if i % 6 == 0 else 5)
        ctx.move_to(cx + (R - 12) * math.cos(g), cy + (R - 12) * math.sin(g))
        ctx.line_to(cx + (R - (84 if i % 6 == 0 else 58)) * math.cos(g), cy + (R - (84 if i % 6 == 0 else 58)) * math.sin(g))
        ctx.stroke()
    g = PI + PI * min(0.985, v) + 0.03 * math.sin(t * 33) * v
    nx, ny = math.cos(g), math.sin(g)
    poly(ctx, [(cx - 20 * ny, cy + 20 * nx), (cx + (R - 95) * nx, cy + (R - 95) * ny), (cx + 20 * ny, cy - 20 * nx)], RED, 7)
    disc(ctx, cx, cy, 44, INKK, 0)
    ctx.restore()
    box(ctx, f"{int(18000 * v / 100) * 100:,} MPH", cx, 1500, 74, 1, YEL)
    k1 = pop(u, k_ok) * (1 - seg(u, kc - 0.03, kc))
    big(ctx, "SUIT: OK!", W / 2, 250, 130, TEAL, k1, -0.05)
    big(ctx, "THE CENTER!", W / 2, 250, 140, RED, pop(u, kc) * (1 - seg(u, kv0 + 0.05, kv0 + 0.08)), -0.04)
    big(ctx, "18,000 MPH!", W / 2, 250, 142, RED, pop(u, cue(line, "eighteen", 0.6)), 0.03 * math.sin(t * 12))


@scene
def sh1_up(ctx, u, t, line):
    """He crosses the centre; the whole Earth swings round, so 'down' becomes 'up'; he climbs to the FAR side, slower and slower."""
    rays(ctx, W / 2, 890, t, (0.62, 0.88, 0.86), (0.72, 0.93, 0.88), 14)
    r = 440
    flip = seg(u, 0.04, 0.38)
    p = 1 - (1 - min(1, u / 0.95)) ** 2                           # fast first, then slower and slower
    ctx.save()
    ctx.translate(W / 2, 890)
    ctx.rotate(PI * flip)
    globe(ctx, r, t, glow=0.7 * (1 - u))
    flag(ctx, 70, -r * 1.05, 150, (0.2, 0.7, 0.35), t)            # START
    ctx.save()
    ctx.rotate(PI)
    flag(ctx, 70, -r * 1.05, 150, RED, t)                         # FAR SIDE
    ctx.restore()
    d = lerp(-0.25, 0.93, p) * r                                  # away from START
    for i in range(16):
        dd = d - i * (34 * (1 - u) + 9)
        if dd > -r:
            disc(ctx, 6 * math.sin(i + t * 20), dd, max(3, 21 - i * 1.2), (YEL, ORNG, RED)[i % 3], 0, 0.9 - i * 0.05)
    kid(ctx, 0, d, 50, t, rot=PI, pose="fly", face="wow", wind=(0, 1))
    ctx.restore()
    big(ctx, "UP THE OTHER SIDE!", W / 2, 235, 104, YEL, pop(u, 0.03), -0.04, max_w=W - 110)
    lab = 0.38
    if u > lab:
        box(ctx, "START", 740, 1400, 44, pop(u, lab), (0.55, 0.88, 0.6))
        box(ctx, "FAR SIDE", 300, 375, 44, pop(u, lab), (1, 0.6, 0.55))
    k = pop(u, cue(line, "slowing", 0.55))
    if k > 0:
        box(ctx, f"{int(18000 * (1 - p) ** 0.5 / 100) * 100:,} MPH", 760, 1500, 56, k, YEL)


@scene
def sh1_peek(ctx, u, t, line):
    """A beach on the far side: a crab strolls by, the sand shakes, POP - his head shoots out; a stopwatch runs to 38 minutes."""
    kp, kt, k38 = cue(line, "pops", 0.12), cue(line, "trip", 0.6), cue(line, "thirty", 0.8)
    rays(ctx, 250, 640, t, (0.99, 0.80, 0.48), (1.0, 0.87, 0.60), 16)
    burst(ctx, 250, 640, 120, ORNG, 16, t)
    disc(ctx, 250, 640, 80, YEL, 7)
    for i in range(3):                                            # gulls
        gx, gy = (300 + i * 260 + t * 90) % 1250 - 80, 560 + i * 70 + 20 * math.sin(t * 2 + i)
        f = 26 * math.sin(t * 9 + i)
        ol(ctx, 9)
        ctx.move_to(gx - 48, gy - f)
        ctx.curve_to(gx - 22, gy - 26, gx - 8, gy - 12, gx, gy)
        ctx.curve_to(gx + 8, gy - 12, gx + 22, gy - 26, gx + 48, gy - f)
        ctx.stroke()
    for j, (y, c) in enumerate(((930, TEAL), (985, (0.25, 0.75, 0.78)), (1040, (0.60, 0.90, 0.90)))):
        ctx.move_to(-20, 1300)
        for i in range(45):
            ctx.line_to(-20 + i * 26, y + 15 * math.sin(i * 0.7 + t * (3 - j * 0.6) + j))
        ctx.line_to(W + 80, 1300)
        ctx.close_path()
        fs(ctx, c, 7)
    ctx.move_to(-20, H + 20)
    ctx.line_to(-20, 1120)
    ctx.curve_to(300, 1060, 700, 1110, W + 20, 1075)
    ctx.line_to(W + 20, H + 20)
    ctx.close_path()
    fs(ctx, (0.97, 0.87, 0.58), 9)
    dots(ctx, lambda c: c.rectangle(0, 1120, W, 800), 0, 1120, W, H, 30, 10, 0.18)
    # palm
    sw = 14 * math.sin(t * 1.8)
    for ww, c in ((48, INKK), (32, (0.62, 0.42, 0.25))):
        ol(ctx, ww, c)
        ctx.move_to(960, 1180)
        ctx.curve_to(930, 1000, 890, 850, 860 + sw, 700)
        ctx.stroke()
    for i, g in enumerate((-3.3, -2.6, -1.9, -1.1, -0.4, 0.2)):
        g += 0.07 * math.sin(t * 3 + i)
        x0, y0 = 860 + sw, 700
        ex, ey = x0 + 215 * math.cos(g), y0 + 190 * math.sin(g) + 80
        ctx.move_to(x0, y0)
        ctx.curve_to(x0 + 110 * math.cos(g), y0 + 190 * math.sin(g) - 45, ex, ey - 80, ex, ey)
        ctx.curve_to(ex - 30 * math.cos(g), ey - 60, x0 + 90 * math.cos(g), y0 + 100 * math.sin(g), x0, y0)
        fs(ctx, (0.2, 0.62, 0.32), 7)
    # hole, kid
    hx, hy = 480, 1290
    disc(ctx, hx, hy, 235, (0.85, 0.72, 0.42), 9, sy=0.33)
    disc(ctx, hx, hy + 5, 195, INKK, 0, sy=0.33)
    k = seg(u, kp - 0.02, kp + 0.1)
    up = k * (1 + 0.45 * math.sin(k * PI))
    ctx.save()
    ctx.rectangle(-20, 0, W + 40, hy)
    ctx.new_sub_path()
    ctx.save()
    ctx.translate(hx, hy)
    ctx.scale(1, 0.33)
    ctx.arc(0, 0, 195, 0, TAU)
    ctx.restore()
    ctx.clip()
    kid(ctx, hx, hy + 330 - 330 * up + 8 * math.sin(t * 5), 165, t, rot=0.07 * math.sin(t * 4), pose="cheer",
        face="wow" if u < 0.5 else "smile", wind=(0.9, -0.15), squash=1 + 0.18 * math.sin(k * PI))
    ctx.restore()
    if 0 < k and u < kp + 0.3:
        q = seg(u, kp, kp + 0.3)
        rnd = random.Random(5)
        for i in range(22):                                       # sand flies
            g = rnd.uniform(-PI, 0)
            d = q * rnd.uniform(250, 520)
            disc(ctx, hx + d * math.cos(g), hy + d * math.sin(g) * 1.1 + 520 * q * q, rnd.uniform(9, 24) * (1 - 0.5 * q), (0.9, 0.75, 0.42), 5)
    # crab walks by, jumps when he pops out
    cx = 120 + 130 * u + 10 * math.sin(t * 6)
    cy = 1460 - 120 * math.sin(min(1, max(0, (u - kp) / 0.16)) * PI)
    ol(ctx, 9, INKK)
    for sd in (-1, 1):
        for m in range(3):
            ctx.move_to(cx + sd * 30, cy)
            ctx.line_to(cx + sd * (62 + m * 10), cy + 34 - m * 14 + 9 * math.sin(t * 22 + m))
        ctx.move_to(cx + sd * 36, cy - 14)
        ctx.line_to(cx + sd * 62, cy - 52)
    ctx.stroke()
    for sd in (-1, 1):
        disc(ctx, cx + sd * 64, cy - 60, 19 + 3 * math.sin(t * 12), RED, 6)
        disc(ctx, cx + sd * 15, cy - 46, 11, WHT, 5)
    disc(ctx, cx, cy, 48, RED, 7, sy=0.68)
    q = pop(u, kp) * (1 - seg(u, kt - 0.05, kt))
    if q > 0.02:
        burst(ctx, 800, 1010, 150 * q, YEL, 12, t)
        big(ctx, "POP!", 800, 1010, 98, RED, q, -0.1)
    big(ctx, "THE FAR SIDE!", W / 2, 250, 130, TEAL, pop(u, max(kp, cue(line, "far", 0.3))) * (1 - seg(u, kt - 0.04, kt)), -0.04, W - 110)
    # stopwatch
    w = pop(u, kt)
    if w > 0:
        x, y, R = 800, 1290, 200 * w
        m = seg(u, kt, k38 + 0.05)
        disc(ctx, x, y - R - 28 * w, 28 * w, RED, 7)
        disc(ctx, x, y, R + 18 * w, RED, 8)
        disc(ctx, x, y, R, PAPER, 7)
        ctx.move_to(x, y)
        ctx.arc(x, y, R * 0.86, -PI / 2, -PI / 2 + TAU * 38 / 60 * m + 0.001)
        ctx.close_path()
        fs(ctx, YEL, 0)
        for i in range(12):
            g = i * TAU / 12
            ol(ctx, 8)
            ctx.move_to(x + R * 0.8 * math.cos(g), y + R * 0.8 * math.sin(g))
            ctx.line_to(x + R * 0.92 * math.cos(g), y + R * 0.92 * math.sin(g))
            ctx.stroke()
        g = -PI / 2 + TAU * 38 / 60 * m
        ol(ctx, 14, RED)
        ctx.move_to(x, y)
        ctx.line_to(x + R * 0.75 * math.cos(g), y + R * 0.75 * math.sin(g))
        ctx.stroke()
        disc(ctx, x, y, 17 * w, INKK, 0)
        big(ctx, f"{int(38 * m)} MINUTES!", W / 2, 250, 138, RED, w, -0.03)


@scene
def sh1_swing(ctx, u, t, line):
    """His hand slips; he swings from side to side of the planet while days and nights race by. Forever."""
    km, kb = cue(line, "miss", 0.03), cue(line, "back", 0.55)
    day = 0.5 + 0.5 * math.cos(t * 2.1)
    rays(ctx, W / 2, 900, t, mix((0.10, 0.10, 0.30), SKY, day), mix((0.15, 0.14, 0.38), mix(SKY, WHT, 0.3), day), 14)
    rnd = random.Random(8)
    for i in range(40):
        disc(ctx, rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(3, 8) * (1 + 0.4 * math.sin(t * 6 + i)), WHT, 0, max(0, 1 - 2 * day))
    g = t * 2.1 - PI / 2                                           # Sun and Moon circle the Earth
    for off, moon in ((0, False), (PI, True)):
        x, y = W / 2 + 620 * math.sin(g + off + PI / 2) * 0.72, 900 - 610 * math.cos(g + off + PI / 2)
        if moon:
            disc(ctx, x, y, 62, (0.88, 0.88, 0.94), 7)
            disc(ctx, x - 16, y - 12, 14, (0.72, 0.72, 0.8), 0)
            disc(ctx, x + 20, y + 18, 9, (0.72, 0.72, 0.8), 0)
        else:
            burst(ctx, x, y, 100, ORNG, 14, t)
            disc(ctx, x, y, 66, YEL, 6)
    r = 400
    ctx.save()
    ctx.translate(W / 2, 900)
    globe(ctx, r, t)
    flag(ctx, 60, -r * 1.05, 130, RED, t)
    ctx.save()
    ctx.rotate(PI)
    flag(ctx, 60, -r * 1.05, 130, (0.2, 0.7, 0.35), t)
    ctx.restore()

    def pos(tt):
        s = max(0.0, tt - km * line["_d"] - 0.25)
        return -r * 0.98 * math.cos(s * 2.6)

    for i in range(12, 0, -1):
        disc(ctx, 0, pos(t - i * 0.035), 25 - i * 1.4, (YEL, ORNG, RED)[i % 3], 0, 0.85 - i * 0.05)
    vel = pos(t + 0.02) - pos(t - 0.02)
    kid(ctx, 0, pos(t), 54, t, rot=PI if vel > 0.5 else 0, pose="flail", face="scared", wind=(0, 1))
    ctx.restore()
    big(ctx, "OOPS!", W / 2, 250, 170, RED, pop(u, km) * (1 - seg(u, 0.27, 0.31)), -0.07)
    box(ctx, "NO AIR = NOTHING STOPS YOU", W / 2, 1480, 46, pop(u, cue(line, "air", 0.35)))
    kf = cue(line, "forever", 0.9)
    big(ctx, "BACK...", 290, 260, 116, YEL, pop(u, kb) * (1 - seg(u, kf - 0.03, kf)), -0.06)
    big(ctx, "FORTH...", 770, 370, 116, TEAL, pop(u, cue(line, "forth", 0.7)) * (1 - seg(u, kf - 0.03, kf)), 0.05)
    big(ctx, "FOREVER!", W / 2, 300, 170, RED, pop(u, kf), -0.04)


@scene
def sh1_end(ctx, u, t, line):
    """He stands on the turning Earth and waves; YES and NO WAY jump for your vote; the subscribe button gets its tap."""
    rays(ctx, W / 2, 1000, t, SKY, mix(SKY, WHT, 0.35), 16, 0.35)
    for i in range(3):
        cloud(ctx, (200 + i * 420 + t * 60) % 1400 - 160, 700 + 90 * (i % 2), 0.75)
    ctx.save()
    ctx.translate(W / 2, 1720)
    ctx.save()
    ctx.rotate(0.5 * math.sin(t * 0.8))
    globe(ctx, 520, t)
    ctx.restore()
    ctx.restore()
    j = abs(math.sin(t * 4.5))
    kid(ctx, 250, 1090 - 46 * j, 128, t, pose="stand", wave=1, wind=(0.9, 0.2), squash=0.94 + 0.1 * j)
    k = pop(u, 0.02, 0.1)
    if k > 0:
        ctx.save()
        ctx.translate(W / 2, 420)
        ctx.scale(k, k)
        ctx.rotate(0.012 * math.sin(t * 5))
        ctx.new_path()
        ctx.move_to(-440, -200)
        ctx.line_to(440, -200)
        ctx.line_to(440, 170)
        ctx.line_to(-130, 170)
        ctx.line_to(-240, 330)
        ctx.line_to(-250, 170)
        ctx.line_to(-440, 170)
        ctx.close_path()
        fs(ctx, WHT, 11)
        ctx.restore()
    big(ctx, "WOULD YOU", W / 2, 330, 122, RED, k)
    big(ctx, "TAKE THIS RIDE?", W / 2, 480, 122, RED, k, 0, 800)
    kc = cue(line, "comments", 0.5)
    y1 = pop(u, 0.2)
    big(ctx, "YES!", 600, 850 - 26 * abs(math.sin(t * 6)), 120, (0.35, 0.82, 0.4), y1, -0.06)
    big(ctx, "NO WAY!", 790, 1010 - 26 * abs(math.cos(t * 6)), 104, ORNG, pop(u, 0.27), 0.05)
    box(ctx, "COMMENT BELOW", 700, 1160, 52, pop(u, kc), YEL, 0.02 * math.sin(t * 8))
    kb = cue(line, "subscribe", 0.72)
    if u > kb - 0.04:
        ctx.save()
        ctx.translate(W / 2 + 60, 1400)
        ctx.scale(1.55, 1.55)
        subscribe_button(ctx, 0, 0, seg(u, kb - 0.04, 1.0))
        ctx.restore()


@scene
def thumb_sh1(ctx, th):
    """Cover: he dives head-first into the Earth cut in half."""
    rays(ctx, W / 2, 1250, 0.4, YEL, (1.0, 0.72, 0.12), 16)
    ctx.save()
    ctx.translate(W / 2, 1420)
    globe(ctx, 460, 0.4, 0.5)
    ctx.restore()
    kid(ctx, W / 2, 720, 165, 0.35, rot=PI + 0.12, pose="flail", face="wow", wind=(0, 1))
    big(ctx, "WHAT IF YOU", W / 2, 235, 122, WHT, 1, -0.04)
    big(ctx, "JUMPED IN?", W / 2, 385, 150, RED, 1, -0.04)
