"""Video 001 — What If You Fell Into a Black Hole? One scene per narration line; each acts out its sentence.
Keep content above y≈900 (captions live below)."""
import math
import random

import cairocffi as cairo

from .draw import (AMBER, CYAN, ORANGE, RED, W, H, WHITE, arrow, astronaut, black_hole, book, bubble, clock,
                   dashed_circle, dish, earth, galaxy, glow_ball, label_box, lerp, moon, noodle, orbit, pop_text,
                   qmark, ruler, seg, ship, sun, text, wave)
from .scenes import cue, scene

GREEN = (0.35, 0.95, 0.55)


def push(ctx, u, z0=1.0, z1=1.08, cx=W / 2, cy=H / 2):
    z = lerp(z0, z1, u)
    ctx.translate(cx, cy)
    ctx.scale(z, z)
    ctx.translate(-cx, -cy)


# ------------------------------------------------------------------ INTRO (hook)
@scene
def x_hook_float(ctx, u, t, ln):
    ctx.save(); push(ctx, u, 0.9, 1.05)
    black_hole(ctx, 1250, 470, 170, t)
    astronaut(ctx, 520, 470 + math.sin(t * 1.3) * 14, 95, t, rot=0.25 * math.sin(t * 0.7))
    ctx.restore()
    k = cue(ln, "black")
    if u > k:
        label_box(ctx, "BLACK HOLE", 1250, 820, 40, AMBER, seg(u, k, k + 0.1))


@scene
def x_hook_see(ctx, u, t, ln):
    ctx.save(); push(ctx, u, 1.0, 1.35, 1150, 500)
    black_hole(ctx, 1150, 500, 200, t)
    astronaut(ctx, lerp(380, 620, u), 520, 80, t, rot=0.4)
    ctx.restore()
    pop_text(ctx, "WHAT WOULD YOU SEE?", W / 2, 170, 84, min(1, u * 3), WHITE, AMBER)
    for i, (x, y) in enumerate(((300, 330), (1650, 300), (1700, 760))):
        qmark(ctx, x, y, 110, seg(u, 0.2 + i * 0.15, 1), (AMBER, CYAN, ORANGE)[i])


@scene
def x_hook_time(ctx, u, t, ln):
    black_hole(ctx, 1400, 560, 160, t)
    clock(ctx, 560, 470, 150, t * (3 - 2.5 * seg(u, 0.1, 0.5)), CYAN, 1)
    pop_text(ctx, "IS TIME NORMAL?", 560, 200, 66, min(1, u * 3), WHITE, CYAN)
    k = cue(ln, "survive")
    if u > k - 0.25:
        a = seg(u, k - 0.25, k)
        astronaut(ctx, 1150, 520, 60, t, rot=1.0, stretch=1 + 0.8 * a, squeeze=1 - 0.3 * a)
        pop_text(ctx, "COULD YOU SURVIVE?", 1400, 840, 56, seg(u, k - 0.1, 1), RED, RED)


@scene
def x_hook_trip(ctx, u, t, ln):
    # a dotted route with stops: disk → horizon → frozen time → spaghetti → inside
    stops = ["DISK", "HORIZON", "TIME", "SPAGHETTI", "INSIDE"]
    x0, x1, y = 260, 1660, 560
    ctx.save(); ctx.set_dash([14, 12]); ctx.set_source_rgba(1, 1, 1, 0.4); ctx.set_line_width(5)
    ctx.move_to(x0, y); ctx.line_to(x1, y); ctx.stroke(); ctx.restore()
    for i, s in enumerate(stops):
        x = lerp(x0, x1, i / 4)
        k = seg(u, 0.1 + i * 0.12, 0.2 + i * 0.12)
        glow_ball(ctx, x, y, 18, AMBER if i < 4 else RED, alpha=k)
        text(ctx, s, x, y + 80, 34, WHITE, k, anchor="c")
    p = seg(u, 0.1, 0.9)
    astronaut(ctx, lerp(x0, x1, p), y - 120 + math.sin(t * 2) * 8, 55, t, rot=0.2)
    black_hole(ctx, x1 + 120, y - 10, 60, t)
    pop_text(ctx, "STEP BY STEP", W / 2, 230, 76, min(1, u * 3), AMBER, ORANGE)


# ------------------------------------------------------------------ WHAT IS A BLACK HOLE
@scene
def x_star_giant(ctx, u, t, ln):
    k = cue(ln, "giant")
    gr = lerp(40, 260, seg(u, k - 0.1, k + 0.25))
    glow_ball(ctx, 1150, 520, gr, (0.55, 0.75, 1.0), core=(1, 1, 1))
    sun(ctx, 420, 640, 40, t)
    text(ctx, "Our Sun", 420, 740, 32, AMBER, 1, anchor="c")
    k2 = cue(ln, "twenty")
    if u > k2:
        pop_text(ctx, "20x HEAVIER", 1150, 880 - 40, 60, seg(u, k2, 1), WHITE, CYAN)
    pop_text(ctx, "A GIANT STAR", W / 2, 170, 70, min(1, u * 2.5), WHITE, CYAN)


@scene
def x_star_collapse(ctx, u, t, ln):
    k = cue(ln, "collapses")
    c = seg(u, k - 0.05, k + 0.3)
    r = lerp(260, 30, c) + (6 * math.sin(t * 40) if 0.05 < c < 0.95 else 0)
    glow_ball(ctx, W / 2, 520, r, (lerp(0.55, 1.0, c), lerp(0.75, 0.6, c), 1.0 - 0.6 * c), core=(1, 1, 1))
    for i in range(12):                                   # infall arrows
        a = i * math.pi / 6
        R0, R1 = 380, 300
        if c > 0.02:
            arrow(ctx, W / 2 + R0 * math.cos(a), 520 + R0 * math.sin(a), W / 2 + R1 * math.cos(a),
                  520 + R1 * math.sin(a), ORANGE, 6, seg(u, k - 0.05, k + 0.05) * (1 - seg(u, 0.85, 1)), 20)
    label_box(ctx, "OUT OF FUEL", W / 2, 150, 40, RED, seg(u, 0.05, 0.15))


@scene
def x_squeeze(ctx, u, t, ln):
    k = cue(ln, "squeezed")
    c = seg(u, k - 0.05, k + 0.2)
    if c < 0.98:
        glow_ball(ctx, W / 2, 520, lerp(140, 8, c), (1, 0.7, 0.4), core=(1, 1, 1))
    k2 = cue(ln, "gravity")
    if u > k2 - 0.05:
        black_hole(ctx, W / 2, 520, lerp(10, 150, seg(u, k2 - 0.05, k2 + 0.15)), t, hot=seg(u, k2, k2 + 0.2))
    k3 = cue(ln, "light")
    for i in range(8):                                    # light rays try to escape and fall back
        a = i * math.pi / 4 + 0.3
        if u > k3 - 0.1:
            p = seg(u, k3 - 0.1, 1)
            L = 260 * math.sin(p * math.pi)
            arrow(ctx, W / 2 + 180 * math.cos(a), 520 + 180 * math.sin(a), W / 2 + (180 + L) * math.cos(a),
                  520 + (180 + L) * math.sin(a), AMBER, 5, 0.9, 18)
    if u > k3:
        pop_text(ctx, "NOT EVEN LIGHT ESCAPES", W / 2, 180, 62, seg(u, k3, 1), WHITE, RED)


@scene
def x_sun_crush(ctx, u, t, ln):
    k = cue(ln, "crush")
    c = seg(u, k - 0.05, k + 0.3)
    sun(ctx, W / 2, 500, lerp(260, 14, c), t)
    # giant hands/presses closing in
    for sgn in (-1, 1):
        x = W / 2 + sgn * lerp(560, 40, c)
        ctx.set_source_rgba(0.6, 0.62, 0.7, 1)
        ctx.rectangle(x - 30 if sgn < 0 else x - 10, 260, 40, 480)
        ctx.fill()
    k2 = cue(ln, "four")
    if u > k2:
        ruler(ctx, W / 2 - 160, W / 2 + 160, 720, "less than 4 miles across", CYAN, seg(u, k2, k2 + 0.1))
    pop_text(ctx, "OUR SUN AS A BLACK HOLE?", W / 2, 170, 60, min(1, u * 2.5), AMBER, ORANGE)


@scene
def x_sizes(ctx, u, t, ln):
    k = cue(ln, "tens")
    k2 = cue(ln, "billions")
    black_hole(ctx, 520, 560, 55, t)
    label_box(ctx, "tens of Suns", 520, 760, 34, CYAN, seg(u, k, k + 0.1))
    s = seg(u, k2 - 0.05, k2 + 0.2)
    black_hole(ctx, 1320, 520, lerp(55, 230, s), t, hot=0.9)
    label_box(ctx, "billions of Suns", 1320, 860, 34, AMBER, seg(u, k2, k2 + 0.1))
    pop_text(ctx, "DIFFERENT SIZES", W / 2, 170, 66, min(1, u * 2.5), WHITE, AMBER)


@scene
def x_sun_orbit(ctx, u, t, ln):
    cx, cy = W / 2, 540
    orbit(ctx, cx, cy, 520, 260, WHITE, 0.4)
    k = cue(ln, "black")
    s = seg(u, k - 0.05, k + 0.15)
    if s < 1:
        sun(ctx, cx, cy, lerp(90, 20, s), t, alpha=1 - s)
    if s > 0:
        black_hole(ctx, cx, cy, 50, t, hot=s)
    a = t * 0.6
    earth(ctx, cx + 520 * math.cos(a), cy + 260 * math.sin(a), 38, t)
    k2 = cue(ln, "orbiting")
    if u > k2:
        pop_text(ctx, "SAME ORBIT", W / 2, 160, 70, seg(u, k2, 1), GREEN, GREEN)


@scene
def x_no_vacuum(ctx, u, t, ln):
    black_hole(ctx, W / 2, 540, 120, t)
    # vacuum cleaner icon crossed out
    vx, vy = 360, 330
    ctx.set_source_rgba(0.85, 0.3, 0.35, 1)                # body
    ctx.save(); ctx.translate(vx, vy); ctx.scale(1, 0.75); ctx.arc(0, 0, 70, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.set_source_rgba(0.2, 0.2, 0.25, 1)
    for wx in (vx - 40, vx + 40):
        ctx.arc(wx, vy + 50, 16, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.6, 0.62, 0.7, 1); ctx.set_line_width(12)  # hose + nozzle
    ctx.move_to(vx + 60, vy - 20); ctx.curve_to(vx + 160, vy - 120, vx + 220, vy + 20, vx + 200, vy + 120); ctx.stroke()
    ctx.rectangle(vx + 160, vy + 115, 90, 22); ctx.fill()
    k = seg(u, 0.1, 0.25)
    ctx.set_source_rgba(*RED, k); ctx.set_line_width(14)
    ctx.move_to(vx - 100, vy - 90); ctx.line_to(vx + 230, vy + 170); ctx.stroke()
    # rocks: far ones pass by, close one gets pulled in
    for i, (r0, sp) in enumerate(((520, 0.4), (430, 0.55), (300, 0.0))):
        if sp:
            a = t * sp + i
            x, y = W / 2 + r0 * math.cos(a), 540 + r0 * 0.5 * math.sin(a)
        else:
            k2 = cue(ln, "close")
            p = seg(u, k2 - 0.1, 1)
            x, y = lerp(W / 2 + 300, W / 2 + 60, p), lerp(380, 520, p)
        glow_ball(ctx, x, y, 14, (0.7, 0.6, 0.5), core=(0.9, 0.85, 0.8), glow=1.2)
    label_box(ctx, "only grabs what gets TOO CLOSE", 1300, 860, 32, AMBER, seg(u, 0.5, 0.6))


# ------------------------------------------------------------------ THE JOURNEY
@scene
def x_leave_ship(ctx, u, t, ln):
    ship(ctx, 520, 470, 90, t)
    k = cue(ln, "leave")
    p = seg(u, k - 0.1, 1)
    astronaut(ctx, lerp(640, 1180, p), 470 + 40 * math.sin(p * 3), 60, t, wave=1.0 if p < 0.4 else 0.0)
    black_hole(ctx, 1700, 520, 90, t)
    text(ctx, "your friend", 520, 620, 32, CYAN, 1, anchor="c")
    k2 = cue(ln, "suit")
    if u > k2:
        label_box(ctx, "space suit ON", 900, 250, 32, AMBER, seg(u, k2, k2 + 0.1) * (1 - seg(u, 0.7, 0.8)))


@scene
def x_disk_see(ctx, u, t, ln):
    ctx.save(); push(ctx, u, 1.0, 1.25, W / 2, 520)
    black_hole(ctx, W / 2, 520, 160, t)
    ctx.restore()
    astronaut(ctx, 300, 700, 50, t, rot=0.3)
    k = cue(ln, "accretion")
    if u > k:
        label_box(ctx, "ACCRETION DISK", W / 2 + 470, 400, 40, AMBER, seg(u, k, k + 0.1))
        arrow(ctx, W / 2 + 470, 440, W / 2 + 330, 520, AMBER, 6, seg(u, k, k + 0.1), 22)


@scene
def x_disk_explain(ctx, u, t, ln):
    # zoom into the disk: swirling gas + dust particles, thermometer
    cx, cy = W / 2 - 150, 540
    rnd = random.Random(9)
    for i in range(500):
        rr = rnd.uniform(90, 420)
        a = rnd.uniform(0, 6.3) + t * 140 / rr
        x, y = cx + rr * math.cos(a), cy + rr * 0.35 * math.sin(a)
        hot = 1 - (rr - 90) / 330
        ctx.set_source_rgba(1, lerp(0.35, 0.95, hot), lerp(0.1, 0.7, hot), 0.8)
        ctx.arc(x, y, 3 + 3 * hot, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(0, 0, 0); ctx.arc(cx, cy, 80, 0, 2 * math.pi); ctx.fill()
    k = cue(ln, "gas")
    label_box(ctx, "gas + dust", cx, 300, 34, CYAN, seg(u, k, k + 0.1))
    k2 = cue(ln, "heated")
    h = seg(u, k2, k2 + 0.3)
    tx = 1480
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.set_line_width(6)
    ctx.rectangle(tx - 25, 260, 50, 420); ctx.stroke()
    ctx.set_source_rgba(*RED, 1); ctx.rectangle(tx - 18, 674 - 400 * h, 36, 400 * h); ctx.fill()
    glow_ball(ctx, tx, 720, 40, RED, glow=1.5)
    text(ctx, "EXTREMELY HOT", tx, 820, 34, RED, h, anchor="c")


@scene
def x_lens_wrong(ctx, u, t, ln):
    black_hole(ctx, W / 2, 520, 190, t)
    k = cue(ln, "wrong")
    pop_text(ctx, "WAIT... SOMETHING'S WRONG", W / 2, 160, 58, seg(u, k - 0.05, 1), RED, RED)
    k2 = cue(ln, "top")
    k3 = cue(ln, "bottom")
    for kk, y0, lab in ((k2, 520 - 260, "over the top"), (k3, 520 + 260, "under the bottom")):
        a = seg(u, kk - 0.05, kk + 0.1)
        if a > 0:
            ctx.save(); ctx.set_source_rgba(*CYAN, a); ctx.set_line_width(6); ctx.set_dash([16, 10])
            ctx.arc(W / 2, 520, 255, math.pi, 2 * math.pi) if y0 < 520 else ctx.arc(W / 2, 520, 255, 0, math.pi)
            ctx.stroke(); ctx.restore()
            label_box(ctx, lab, W / 2 + 520, y0, 32, CYAN, a)


@scene
def x_lens_why(ctx, u, t, ln):
    # side diagram: star light bending around a black hole toward the eye
    bx, by = W / 2, 520
    black_hole(ctx, bx, by, 90, t, tilt=0.18)
    glow_ball(ctx, 260, by, 26, (1, 0.9, 0.6))
    text(ctx, "light from behind", 260, by + 80, 30, AMBER, 1, anchor="c")
    astronaut(ctx, 1680, by, 50, t, rot=-1.5707)
    p = seg(u, 0.15, 0.75)
    for sgn in (-1, 1):
        ctx.save(); ctx.set_source_rgba(1, 0.9, 0.5, 0.95); ctx.set_line_width(5)
        n = int(60 * p)
        for i in range(n + 1):
            k = i / 60
            x = lerp(290, 1630, k)
            y = by + sgn * 230 * math.sin(k * math.pi) * (1.0 - 0.15 * k)
            (ctx.move_to if i == 0 else ctx.line_to)(x, y)
        ctx.stroke(); ctx.restore()
    k = cue(ln, "lens")
    if u > k:
        # a glass lens icon
        lx, ly = bx, 170
        ctx.save(); ctx.translate(lx, ly); ctx.scale(0.35, 1)
        ctx.set_source_rgba(*CYAN, 0.35 * seg(u, k, k + 0.1)); ctx.arc(0, 0, 70, 0, 2 * math.pi); ctx.fill_preserve()
        ctx.set_source_rgba(*CYAN, seg(u, k, k + 0.1)); ctx.set_line_width(8); ctx.stroke(); ctx.restore()
        text(ctx, "gravity = giant lens", lx + 90, ly + 12, 34, CYAN, seg(u, k, k + 0.1))


@scene
def x_photon_ring(ctx, u, t, ln):
    cx, cy = W / 2, 520
    ctx.set_source_rgb(0, 0, 0); ctx.arc(cx, cy, 150, 0, 2 * math.pi); ctx.fill()
    k = cue(ln, "circles")
    p = seg(u, k - 0.05, k + 0.35)
    # a photon looping once around, then leaving
    ang = -math.pi / 2 + p * 2.6 * math.pi
    rr = 225
    px, py = cx + rr * math.cos(ang), cy + rr * math.sin(ang)
    if p >= 1:
        q = seg(u, k + 0.35, k + 0.55)
        px, py = cx + rr * math.cos(ang) + 900 * q, cy + rr * math.sin(ang)
    ctx.save(); ctx.set_source_rgba(1, 0.95, 0.7, 0.5); ctx.set_line_width(3)
    ctx.arc(cx, cy, rr, -math.pi / 2, ang); ctx.stroke(); ctx.restore()
    glow_ball(ctx, px, py, 10, (1, 0.95, 0.7), glow=3)
    k2 = cue(ln, "photon")
    a = seg(u, k2 - 0.05, k2 + 0.1)
    ctx.set_source_rgba(1, 0.97, 0.85, a); ctx.set_line_width(7); ctx.arc(cx, cy, 158, 0, 2 * math.pi); ctx.stroke()
    if a > 0:
        label_box(ctx, "PHOTON RING", cx, cy + 300, 40, AMBER, a)


@scene
def x_bright_ahead(ctx, u, t, ln):
    # speed lines streaming past; the view ahead brightens; a race car with sound waves bunching up
    rnd = random.Random(4)
    sp = 1 + 4 * u
    for i in range(70):
        y = rnd.uniform(120, 880)
        x = (rnd.uniform(0, W) - t * 600 * sp) % (W + 400) - 200
        ctx.set_source_rgba(1, 1, 1, 0.25); ctx.set_line_width(2)
        ctx.move_to(x, y); ctx.line_to(x + 60 + 40 * sp, y); ctx.stroke()
    glow_ball(ctx, 1500, 420, lerp(60, 140, u), (1, lerp(0.7, 1.0, u), lerp(0.4, 1.0, u)), glow=lerp(2, 4, u))
    astronaut(ctx, 900, 420, 60, t, rot=1.4)
    k = cue(ln, "race")
    if u > k - 0.05:
        a = seg(u, k - 0.05, k + 0.05)
        cx = lerp(1500, 600, seg(u, k, 1))
        ctx.set_source_rgba(*RED, a); ctx.rectangle(cx - 70, 740, 140, 40); ctx.fill()
        for wx in (cx - 45, cx + 45):
            ctx.set_source_rgba(0.1, 0.1, 0.1, a); ctx.arc(wx, 785, 16, 0, 2 * math.pi); ctx.fill()
        for j in range(5):                                # waves squeezed in front (left)
            ctx.set_source_rgba(*CYAN, a * (1 - j / 5)); ctx.set_line_width(4)
            ctx.arc(cx - 80 - j * 22, 760, 30 + j * 6, 2.2, 4.1); ctx.stroke()
        text(ctx, "higher pitch ahead", cx, 700, 30, CYAN, a, anchor="c")
    pop_text(ctx, "BRIGHTER + WHITER", W / 2 - 200, 180, 60, min(1, u * 2.5), WHITE, AMBER)


# ------------------------------------------------------------------ EVENT HORIZON
@scene
def x_horizon_reach(ctx, u, t, ln):
    cx, cy, r = W / 2, 560, 180
    black_hole(ctx, cx, cy, r, t)
    k = cue(ln, "event")
    a = seg(u, k - 0.05, k + 0.1)
    dashed_circle(ctx, cx, cy, r * 1.3, CYAN, a, t, 5)
    if a > 0:
        pop_text(ctx, "THE EVENT HORIZON", cx, 170, 74, seg(u, k, 1), CYAN, CYAN)
    astronaut(ctx, lerp(380, cx - r * 1.6, u), cy - 60, 55, t, rot=0.8)


@scene
def x_waterfall(ctx, u, t, ln):
    # river flows right and drops off a cliff at x=1150
    edge = 1150
    ctx.set_source_rgba(0.12, 0.35, 0.7, 1); ctx.rectangle(0, 520, edge, 140); ctx.fill()
    for i in range(10):
        x = (i * 140 + t * 220) % edge
        ctx.set_source_rgba(1, 1, 1, 0.35); ctx.set_line_width(3); ctx.move_to(x, 560 + (i % 3) * 30)
        ctx.line_to(x + 50, 560 + (i % 3) * 30); ctx.stroke()
    g_x0 = edge
    for i in range(14):                                   # falling water
        x = g_x0 + i * 8
        ctx.set_source_rgba(0.35, 0.6, 1, 0.8); ctx.set_line_width(6)
        ctx.move_to(x, 520); ctx.curve_to(x + 40, 560, x + 50, 700, x + 55, 900); ctx.stroke()
    ctx.set_source_rgba(0.3, 0.22, 0.15, 1); ctx.rectangle(edge, 660, 30, 300); ctx.fill()
    ctx.set_source_rgba(*CYAN, 0.9); ctx.set_line_width(5); ctx.set_dash([12, 8])
    ctx.move_to(edge, 320); ctx.line_to(edge, 520); ctx.stroke(); ctx.set_dash([])
    text(ctx, "EVENT HORIZON", edge, 300, 34, CYAN, 1, anchor="c")
    k = cue(ln, "back")
    # boat 1 turns back before the edge
    b1 = lerp(300, 900, seg(u, 0.05, k)) - lerp(0, 300, seg(u, k, k + 0.2))
    ctx.set_source_rgba(0.9, 0.6, 0.3, 1); ctx.move_to(b1 - 60, 520); ctx.line_to(b1 + 60, 520); ctx.line_to(b1 + 40, 550)
    ctx.line_to(b1 - 40, 550); ctx.close_path(); ctx.fill()
    if u > k:
        label_box(ctx, "can turn back", b1, 460, 28, GREEN, seg(u, k, k + 0.1))
    k2 = cue(ln, "after")
    if u > k2 - 0.05:
        p = seg(u, k2 - 0.05, 1)
        bx = lerp(980, edge + 60, min(1, p * 2))
        by = 520 + max(0, p - 0.5) * 2 * 380
        ctx.set_source_rgba(0.8, 0.3, 0.3, 1); ctx.rectangle(bx - 40, by - 20, 80, 24); ctx.fill()
        label_box(ctx, "nothing can", 1450, 600, 30, RED, seg(u, k2, k2 + 0.1))


@scene
def x_horizon_size(ctx, u, t, ln):
    galaxy(ctx, 420, 520, 300, t, seg(u, 0, 0.2))
    k = cue(ln, "center")
    if u > k:
        arrow(ctx, 520, 360, 430, 500, AMBER, 5, seg(u, k, k + 0.1), 20)
        text(ctx, "galaxy center", 560, 340, 30, AMBER, seg(u, k, k + 0.1))
    cx = 1350
    black_hole(ctx, cx, 520, 170, t)
    k2 = cue(ln, "sixteen")
    a = seg(u, k2 - 0.05, k2 + 0.1)
    ruler(ctx, cx - 230, cx + 230, 820, "about 16 million miles across", CYAN, a)


@scene
def x_cross_calm(ctx, u, t, ln):
    cx, cy, r = W / 2 + 200, 560, 230
    black_hole(ctx, cx, cy, r, t, hot=0.9)
    dashed_circle(ctx, cx, cy, r * 1.25, CYAN, 0.8, t, 5)
    p = seg(u, 0.1, 0.9)
    ax = lerp(250, cx - r * 1.05, p)
    astronaut(ctx, ax, cy - 120, 60, t, rot=0.6, wave=0.6)
    k = cue(ln, "feel")
    if u > k:
        bubble(ctx, ax + 40, cy - 290, 300, 80, "Hmm... nothing?", WHITE, seg(u, k, k + 0.1), 32)


@scene
def x_rocket_fail(ctx, u, t, ln):
    cx, cy, r = W / 2 + 250, 560, 200
    black_hole(ctx, cx, cy, r, t)
    dashed_circle(ctx, cx, cy, r * 1.3, CYAN, 0.7, t, 5)
    ax, ay = cx - r * 1.05, cy - 40
    k = cue(ln, "fired")
    f = seg(u, k - 0.05, k + 0.05)
    # backpack flame pointing away, but he still drifts inward
    if f > 0:
        for i in range(6):
            fl = 70 + 30 * math.sin(t * 30 + i)
            ctx.set_source_rgba(1, 0.6 + 0.06 * i, 0.2, 0.7 * f); ctx.set_line_width(16 - i * 2)
            ctx.move_to(ax + 30, ay); ctx.line_to(ax + 30 + fl * 0.3, ay + fl * 0.2 + i * 3); ctx.stroke()
        arrow(ctx, ax - 40, ay, ax - 220, ay, GREEN, 8, f, 26)
        text(ctx, "full power!", ax - 220, ay - 40, 30, GREEN, f, anchor="c")
    drift = seg(u, k, 1)
    astronaut(ctx, ax + drift * 60, ay + drift * 20, 55, t, rot=1.2, alpha=1 - 0.3 * drift)
    k2 = cue(ln, "never")
    if u > k2:
        pop_text(ctx, "NO WAY OUT", 600, 200, 72, seg(u, k2, 1), RED, RED)


@scene
def x_faster_light(ctx, u, t, ln):
    # speedometer with a light-speed limit line
    cx, cy, R = W / 2, 620, 300
    ctx.set_line_width(26)
    ctx.set_source_rgba(1, 1, 1, 0.15); ctx.arc(cx, cy, R, math.pi, 2 * math.pi); ctx.stroke()
    lim = math.pi + math.pi * 0.85
    ctx.set_source_rgba(*RED, 0.9); ctx.arc(cx, cy, R, lim, 2 * math.pi); ctx.stroke()
    text(ctx, "speed of light", cx + 220, cy - 330, 30, RED, 1, anchor="c")
    k = cue(ln, "faster")
    need = seg(u, k - 0.05, k + 0.3)
    ang = math.pi + math.pi * lerp(0.1, 0.95, need)
    ctx.set_source_rgba(*AMBER, 1); ctx.set_line_width(10)
    ctx.move_to(cx, cy); ctx.line_to(cx + (R - 40) * math.cos(ang), cy + (R - 40) * math.sin(ang)); ctx.stroke()
    glow_ball(ctx, cx, cy, 20, AMBER, glow=1.4)
    text(ctx, "needed to escape", cx, cy + 70, 34, AMBER, need, anchor="c")
    k2 = cue(ln, "nothing")
    if u > k2:
        pop_text(ctx, "IMPOSSIBLE", cx, 190, 80, seg(u, k2, 1), RED, RED)


# ------------------------------------------------------------------ FROZEN IN TIME
@scene
def x_friend_watch(ctx, u, t, ln):
    ship(ctx, 420, 480, 100, t)
    # binocular view circle
    cx, cy = 1250, 500
    ctx.save(); ctx.arc(cx, cy, 300, 0, 2 * math.pi); ctx.clip()
    black_hole(ctx, cx + 80, cy, 120, t)
    astronaut(ctx, cx - 120, cy - 20, 40, t, rot=0.8)
    ctx.restore()
    ctx.set_source_rgba(*CYAN, 1); ctx.set_line_width(8); ctx.arc(cx, cy, 300, 0, 2 * math.pi); ctx.stroke()
    text(ctx, "your friend's view", cx, cy + 360, 34, CYAN, seg(u, 0.1, 0.2), anchor="c")
    arrow(ctx, 600, 470, 930, 480, CYAN, 5, seg(u, 0.2, 0.3), 22)


@scene
def x_watch_slow(ctx, u, t, ln):
    cx, cy, r = 1350, 560, 180
    black_hole(ctx, cx, cy, r, t)
    dashed_circle(ctx, cx, cy, r * 1.3, CYAN, 0.6, t)
    p = seg(u, 0.05, 0.95)
    ax = lerp(500, cx - r * 1.4, 1 - (1 - p) ** 3)
    slow = 1 - p
    astronaut(ctx, ax, cy - 30, 55, t * (0.3 + 0.7 * slow), rot=0.7)
    # big wristwatch close-up ticking slower
    ang = 2 * math.pi * (t * (1.2 * slow + 0.05))
    clock(ctx, 520, 360, 130, ang * 12, RED, 1, "your watch (seen by friend)")
    label_box(ctx, "tick... tick......  tick", 520, 640, 30, WHITE, seg(u, 0.3, 0.4))


@scene
def x_time_dilation(ctx, u, t, ln):
    k = cue(ln, "dilation")
    pop_text(ctx, "TIME DILATION", W / 2, 170, 80, seg(u, k - 0.05, 1), AMBER, ORANGE)
    # two clocks: far away (fast) vs near strong gravity (slow); a gravity well grid under the slow one
    for i in range(9):
        y = 640 + i * 28
        ctx.set_source_rgba(*CYAN, 0.3); ctx.set_line_width(2)
        ctx.move_to(900, y); ctx.curve_to(1150, y, 1250, y + 140 - i * 12, 1350, y + 160 - i * 14)
        ctx.curve_to(1450, y + 140 - i * 12, 1550, y, 1800, y); ctx.stroke()
    black_hole(ctx, 1350, 720, 60, t, tilt=0.2)
    clock(ctx, 480, 520, 140, t * 4, GREEN, 1, "far away: normal")
    k2 = cue(ln, "slow")
    clock(ctx, 1350, 470, 120, t * lerp(4, 0.6, seg(u, k2 - 0.05, k2 + 0.1)), RED, 1, "near gravity: slower")


@scene
def x_red_dim(ctx, u, t, ln):
    cx, cy, r = 1400, 540, 170
    black_hole(ctx, cx, cy, r, t)
    ax, ay = cx - r * 1.45, cy - 30
    k = cue(ln, "redder")
    red = seg(u, k - 0.05, k + 0.2)
    k2 = cue(ln, "dimmer")
    dim = seg(u, k2 - 0.05, k2 + 0.2)
    astronaut(ctx, ax, ay, 60, t * 0.3, rot=0.7, tint=(1, 1 - 0.65 * red, 1 - 0.7 * red), alpha=1 - 0.55 * dim, kick=0.2)
    # light wave climbing out: wavelength stretching
    k3 = cue(ln, "stretched")
    stretch = seg(u, k3 - 0.05, k3 + 0.25)
    wave(ctx, 220, ax - 90, ay, 40, lerp(0.06, 0.018, stretch), t, (1, lerp(0.8, 0.25, stretch), lerp(0.6, 0.2, stretch)), 6)
    label_box(ctx, "light gets stretched = redder", 640, 280, 32, RED, seg(u, k3, k3 + 0.1))


@scene
def x_freeze_fade(ctx, u, t, ln):
    cx, cy, r = W / 2 + 200, 540, 200
    black_hole(ctx, cx, cy, r, t)
    dashed_circle(ctx, cx, cy, r * 1.3, CYAN, 0.6, t)
    k = cue(ln, "freeze")
    fade = seg(u, cue(ln, "fade") - 0.05, 0.95)
    astronaut(ctx, cx - r * 1.3, cy - 20, 55, 0.0, rot=0.75, tint=(1, 0.35, 0.3), alpha=1 - 0.9 * fade, kick=0)
    if u > k:
        label_box(ctx, "FROZEN", cx - r * 1.3, cy - 150, 36, CYAN, seg(u, k, k + 0.1) * (1 - fade))
    k2 = cue(ln, "never")
    if u > k2:
        pop_text(ctx, "NEVER SEEN FALLING IN", 620, 220, 54, seg(u, k2, 1), WHITE, CYAN)


@scene
def x_your_watch(ctx, u, t, ln):
    # close-up of the explorer looking at a normal ticking watch, falling past glowing streaks
    rnd = random.Random(8)
    for i in range(40):
        y = (rnd.uniform(0, H) + t * 500) % (H + 200) - 100
        x = rnd.uniform(0, W)
        ctx.set_source_rgba(1, 0.75, 0.4, 0.25); ctx.set_line_width(3)
        ctx.move_to(x, y); ctx.line_to(x, y - 90); ctx.stroke()
    astronaut(ctx, 700, 500, 150, t, rot=0.1, wave=0.3)
    clock(ctx, 1320, 470, 160, t * 5, GREEN, 1, "your watch: totally normal")
    k = cue(ln, "falling")
    if u > k:
        arrow(ctx, 700, 760, 700, 880, AMBER, 10, seg(u, k, k + 0.1), 30)


@scene
def x_both_right(ctx, u, t, ln):
    k = cue(ln, "both")
    ship(ctx, 380, 420, 70, t)
    clock(ctx, 380, 660, 90, t * 0.4, RED, 1, "friend: you slowed")
    astronaut(ctx, 1520, 430, 70, t, rot=0.2)
    clock(ctx, 1520, 680, 90, t * 4, GREEN, 1, "you: normal")
    if u > k:
        pop_text(ctx, "BOTH ARE RIGHT", W / 2, 470, 70, seg(u, k, 1), AMBER, ORANGE)
    k2 = cue(ln, "relativity")
    if u > k2:
        label_box(ctx, "Einstein's relativity", W / 2, 180, 40, CYAN, seg(u, k2, k2 + 0.1))


# ------------------------------------------------------------------ SPAGHETTIFICATION
@scene
def x_hurt_warn(ctx, u, t, ln):
    shake = 6 * math.sin(t * 50) * seg(u, 0.3, 0.5) * (1 - seg(u, 0.6, 0.8))
    ctx.save(); ctx.translate(shake, 0)
    black_hole(ctx, W / 2, 700, 230, t)
    # warning triangle
    a = seg(u, 0.05, 0.2)
    ctx.set_source_rgba(1, 0.8, 0.1, a); ctx.move_to(W / 2, 140); ctx.line_to(W / 2 + 130, 360); ctx.line_to(W / 2 - 130, 360)
    ctx.close_path(); ctx.fill()
    text(ctx, "!", W / 2, 340, 150, (0.1, 0.1, 0.1), a, anchor="c")
    ctx.restore()
    pop_text(ctx, "THIS COULD HURT", W / 2, 450, 64, seg(u, 0.25, 1), RED, RED)


@scene
def x_feet_first(ctx, u, t, ln):
    black_hole(ctx, W / 2, 1150, 280, t, tilt=0.22)
    ax, ay = W / 2, 430
    astronaut(ctx, ax, ay, 85, t, rot=math.pi, kick=0.3)      # upside down = feet toward the hole
    k = cue(ln, "feet")
    k2 = cue(ln, "head")
    a1 = seg(u, k - 0.05, k + 0.1)
    a2 = seg(u, k2 - 0.05, k2 + 0.1)
    arrow(ctx, ax + 210, ay + 60, ax + 210, ay + 60 + 300 * a1, RED, 16, a1, 36)
    text(ctx, "feet: STRONG pull", ax + 250, ay + 250, 38, RED, a1)
    arrow(ctx, ax - 210, ay - 160, ax - 210, ay - 160 + 80 * a2, AMBER, 9, a2, 24)
    text(ctx, "head: weaker", ax - 560, ay - 110, 36, AMBER, a2)


@scene
def x_tides(ctx, u, t, ln):
    k = cue(ln, "tidal")
    pop_text(ctx, "TIDAL FORCE", W / 2, 160, 74, seg(u, k - 0.05, 1), AMBER, ORANGE)
    ex, ey = 760, 560
    k2 = cue(ln, "moon")
    bulge = seg(u, k2, k2 + 0.3)
    ctx.save(); ctx.translate(ex, ey); ctx.scale(1 + 0.25 * bulge, 1 - 0.08 * bulge)
    ctx.set_source_rgba(0.2, 0.55, 1, 0.45); ctx.arc(0, 0, 190, 0, 2 * math.pi); ctx.fill(); ctx.restore()
    earth(ctx, ex, ey, 160, t)
    mx = lerp(1700, 1450, seg(u, k2 - 0.1, k2 + 0.1))
    moon(ctx, mx, ey, 60)
    text(ctx, "Moon", mx, ey + 110, 32, WHITE, 1, anchor="c")
    k3 = cue(ln, "ocean")
    if u > k3:
        label_box(ctx, "ocean tides", ex, ey + 280, 32, CYAN, seg(u, k3, k3 + 0.1))


@scene
def x_stretch(ctx, u, t, ln):
    black_hole(ctx, W / 2 + 420, 760, 200, t)
    k = cue(ln, "stretched")
    p = seg(u, k - 0.1, 0.95)
    st, sq = lerp(1, 3.8, p), lerp(1, 0.45, p)
    astronaut(ctx, 760, 470, 70, t, rot=-0.7, stretch=st, squeeze=sq, kick=1 - p)
    for sgn in (-1, 1):
        arrow(ctx, 760 + sgn * 40 * math.sin(0.7), 470 - sgn * 40 * math.cos(0.7),
              760 + sgn * (120 + 200 * p) * math.sin(0.7), 470 - sgn * (120 + 200 * p) * math.cos(0.7), RED, 8, p, 24)
    label_box(ctx, "longer", 1080, 260, 34, RED, seg(u, k, k + 0.1))
    label_box(ctx, "thinner", 420, 700, 34, AMBER, seg(u, k + 0.1, k + 0.2))


@scene
def x_spaghetti_book(ctx, u, t, ln):
    k = cue(ln, "spaghettification")
    a = seg(u, k - 0.05, k + 0.1)
    astronaut(ctx, 960, 560, 60, t, rot=-0.6, stretch=lerp(3.0, 4.5, u), squeeze=0.4, alpha=1 - 0.8 * a)
    ctx.save(); ctx.translate(W / 2, 200); ctx.scale(lerp(0.4, 1, a), lerp(0.4, 1, a) * (1 + 0.3 * seg(u, k + 0.1, k + 0.3)))
    text(ctx, "SPAGHETTIFICATION", 0, 0, 86, AMBER, a, anchor="c", glow=ORANGE); ctx.restore()
    for i in range(7):
        noodle(ctx, 330 + i * 34, 330, 380 + i * 30, 700, t + i, alpha=a)
    k2 = cue(ln, "hawking")
    b = seg(u, k2 - 0.05, k2 + 0.1)
    if b > 0:
        book(ctx, 1350, 560, 190, "A Brief|History|of Time", b)
        text(ctx, "Stephen Hawking, 1988", 1350, 820, 34, WHITE, b, anchor="c")


@scene
def x_small_danger(ctx, u, t, ln):
    black_hole(ctx, W / 2, 540, 80, t)
    dashed_circle(ctx, W / 2, 540, 105, CYAN, 0.7, t, 3)
    k = cue(ln, "ten")
    label_box(ctx, "10 to 30 Suns", W / 2, 760, 38, CYAN, seg(u, k, k + 0.1))
    k2 = cue(ln, "dangerous")
    if u > k2 - 0.05:
        a = seg(u, k2 - 0.05, k2 + 0.1)
        ctx.set_source_rgba(*RED, 0.35 * a * (0.6 + 0.4 * math.sin(t * 8))); ctx.arc(W / 2, 540, 300, 0, 2 * math.pi); ctx.fill()
        pop_text(ctx, "MOST DANGEROUS", W / 2, 200, 74, seg(u, k2, 1), RED, RED)
    k0 = cue(ln, "twist")
    if u > k0 - 0.05:
        label_box(ctx, "THE TWIST", 300, 160, 36, AMBER, seg(u, k0 - 0.05, k0 + 0.05) * (1 - seg(u, 0.5, 0.6)))


@scene
def x_small_rip(ctx, u, t, ln):
    cx, cy, r = 1300, 560, 85
    black_hole(ctx, cx, cy, r, t)
    dashed_circle(ctx, cx, cy, r * 1.3, CYAN, 0.8, t, 4)
    text(ctx, "event horizon", cx, cy - 150, 30, CYAN, 1, anchor="c")
    k = cue(ln, "ripped")
    p = seg(u, 0.05, k + 0.1)
    ax = lerp(400, cx - 330, p)
    if u < k:
        st = lerp(1, 4, p)
        astronaut(ctx, ax, cy - 40, 50, t, rot=1.25, stretch=st, squeeze=1 / st ** 0.7)
    else:                                                 # pieces scatter BEFORE the dashed line
        q = seg(u, k, 1)
        rnd = random.Random(2)
        for i in range(18):
            ang = rnd.uniform(-0.6, 0.6)
            d = q * rnd.uniform(60, 220)
            glow_ball(ctx, ax + d * math.cos(ang), cy - 40 + d * math.sin(ang) * 0.5, 6, (0.95, 0.95, 1), glow=1.3,
                      alpha=1 - 0.5 * q)
        label_box(ctx, "before the horizon!", ax, cy + 160, 34, RED, seg(u, k, k + 0.1))


@scene
def x_big_safe(ctx, u, t, ln):
    cx, cy, r = 1500, 560, 360
    black_hole(ctx, cx, cy, r, t, hot=0.85)
    dashed_circle(ctx, cx, cy, r * 1.15, CYAN, 0.8, t, 6)
    k = cue(ln, "millions")
    label_box(ctx, "millions of Suns", 520, 220, 38, AMBER, seg(u, k, k + 0.1))
    k2 = cue(ln, "piece")
    p = seg(u, 0.2, k2 + 0.05)
    astronaut(ctx, lerp(380, cx - r * 1.1, p), cy - 60, 60, t, rot=0.6, wave=1.0 if u > k2 else 0.0)
    if u > k2:
        pop_text(ctx, "IN ONE PIECE", 560, 780, 62, seg(u, k2, 1), GREEN, GREEN)


@scene
def x_nasa_sim(ctx, u, t, ln):
    # a computer screen showing the simulation: camera icon falling toward a black hole
    sx, sy, sw, sh = 360, 170, 1200, 640
    ctx.set_source_rgba(0.1, 0.12, 0.2, 1); ctx.rectangle(sx - 20, sy - 20, sw + 40, sh + 40); ctx.fill()
    ctx.save(); ctx.rectangle(sx, sy, sw, sh); ctx.clip()
    ctx.set_source_rgb(0.01, 0.01, 0.04); ctx.paint()
    black_hole(ctx, sx + sw * 0.62, sy + sh * 0.55, 130, t)
    dashed_circle(ctx, sx + sw * 0.62, sy + sh * 0.55, 170, CYAN, 0.8, t, 4)
    p = seg(u, 0.15, 0.95)
    camx = lerp(sx + 120, sx + sw * 0.62 - 175, p)
    ctx.set_source_rgba(0.85, 0.87, 0.95, 1); ctx.rectangle(camx - 40, sy + sh * 0.55 - 25, 80, 50); ctx.fill()
    ctx.set_source_rgba(*CYAN, 1); ctx.arc(camx + 40, sy + sh * 0.55, 14, 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    ctx.set_source_rgba(0.6, 0.62, 0.7, 1); ctx.rectangle(W / 2 - 40, sy + sh + 20, 80, 60); ctx.fill()
    label_box(ctx, "NASA simulation (2024)", W / 2, 120, 34, CYAN, seg(u, 0.05, 0.15))
    k = cue(ln, "safely")
    if u > k:
        label_box(ctx, "crossed safely", W / 2, 880, 34, GREEN, seg(u, k, k + 0.1))


@scene
def x_thirteen_sec(ctx, u, t, ln):
    k = cue(ln, "thirteen")
    a = seg(u, k - 0.05, k + 0.05)
    if a < 1:
        black_hole(ctx, 1250, 540, 160, t, hot=1 - a)
        dashed_circle(ctx, 1250, 540, 210, CYAN, 1 - a, t, 4)
        cx = lerp(500, 1040, seg(u, 0, k))
        ctx.set_source_rgba(0.85, 0.87, 0.95, 1 - a); ctx.rectangle(cx - 40, 515, 80, 50); ctx.fill()
        label_box(ctx, "crossing...", cx, 440, 32, CYAN, 1 - a)
    secs = max(0, 13 - int(seg(u, k, 0.95) * 13))
    text(ctx, f"{secs:02d}", W / 2, 560, 320, RED if secs < 5 else WHITE, a, anchor="c", glow=RED)
    text(ctx, "SECONDS LEFT", W / 2, 680, 50, WHITE, a, anchor="c")
    k2 = cue(ln, "spaghettification")
    if u > k2:
        for i in range(5):
            noodle(ctx, 300 + i * 30, 250, 350 + i * 25, 800, t + i, alpha=seg(u, k2, k2 + 0.1))
            noodle(ctx, 1500 + i * 30, 250, 1550 + i * 25, 800, t + i * 2, alpha=seg(u, k2, k2 + 0.1))


@scene
def x_pick_big(ctx, u, t, ln):
    black_hole(ctx, 520, 560, 70, t)
    black_hole(ctx, 1350, 520, 240, t, hot=0.85)
    k = cue(ln, "pick")
    a = seg(u, k - 0.05, k + 0.1)
    if a > 0:
        ctx.set_source_rgba(*GREEN, a); ctx.set_line_width(12); ctx.arc(1350, 520, 340, 0, 2 * math.pi); ctx.stroke()
        ctx.set_source_rgba(*RED, a); ctx.set_line_width(12)
        ctx.move_to(420, 460); ctx.line_to(620, 660); ctx.move_to(620, 460); ctx.line_to(420, 660); ctx.stroke()
        pop_text(ctx, "PICK THE BIG ONE", W / 2, 170, 66, seg(u, k, 1), GREEN, GREEN)
    k0 = cue(ln, "advice")
    if u > k0:
        bubble(ctx, 520, 300, 420, 90, "NASA scientist's advice", WHITE, seg(u, k0, k0 + 0.1) * (1 - a), 30)


# ------------------------------------------------------------------ INSIDE
@scene
def x_inside_paths(ctx, u, t, ln):
    cx, cy = W / 2, 540
    ctx.set_source_rgba(0.02, 0.0, 0.03, 1); ctx.arc(cx, cy, 420, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(*CYAN, 0.6); ctx.set_line_width(4); ctx.set_dash([14, 10]); ctx.arc(cx, cy, 420, 0, 2 * math.pi)
    ctx.stroke(); ctx.set_dash([])
    k = cue(ln, "every")
    p = seg(u, k - 0.05, 0.9)
    for i in range(14):
        a = i * 2 * math.pi / 14
        x0, y0 = cx + 400 * math.cos(a), cy + 400 * math.sin(a)
        x1, y1 = lerp(x0, cx, p * 0.9), lerp(y0, cy, p * 0.9)
        arrow(ctx, x0, y0, x1, y1, AMBER, 5, min(1, p * 3), 18)
    glow_ball(ctx, cx, cy, 10, (1, 1, 1), glow=4, alpha=seg(u, 0.6, 0.8))
    k2 = cue(ln, "center")
    if u > k2:
        label_box(ctx, "ALL ROADS LEAD TO THE CENTER", cx, 100, 38, AMBER, seg(u, k2, k2 + 0.1))


@scene
def x_singularity(ctx, u, t, ln):
    cx, cy = W / 2, 520
    k = cue(ln, "singularity")
    p = seg(u, k - 0.1, k + 0.2)
    for i in range(14):                                   # funnel rings shrinking to a point
        rr = lerp(420, 4, (i / 14) ** 0.6) * lerp(1, 0.7, p)
        ctx.set_source_rgba(*CYAN, 0.12 + 0.04 * i); ctx.set_line_width(2)
        ctx.save(); ctx.translate(cx, cy + i * 10 * p); ctx.scale(1, 0.35); ctx.arc(0, 0, rr, 0, 2 * math.pi); ctx.restore()
        ctx.stroke()
    glow_ball(ctx, cx, cy + 140 * p, 8, (1, 1, 1), glow=6)
    if u > k:
        label_box(ctx, "THE SINGULARITY", cx, 150, 44, WHITE, seg(u, k, k + 0.1))
    k2 = cue(ln, "crushed")
    if u > k2:
        text(ctx, "everything crushed into a tiny space", cx, 860, 36, AMBER, seg(u, k2, k2 + 0.1), anchor="c")


@scene
def x_unknown(ctx, u, t, ln):
    glow_ball(ctx, W / 2, 520, 10, (1, 1, 1), glow=6)
    # equations breaking apart
    eqs = ["E = mc²", "F = ma", "∞ ?", "c", "t = ?", "π"]
    rnd = random.Random(3)
    k = cue(ln, "stop")
    br = seg(u, k - 0.05, k + 0.4)
    for i, e in enumerate(eqs):
        a = i * 2 * math.pi / len(eqs)
        r = 300 + 300 * br * rnd.uniform(0.6, 1.2)
        text(ctx, e, W / 2 + r * math.cos(a), 520 + r * 0.55 * math.sin(a), 54, CYAN, 1 - 0.7 * br, anchor="c")
    k2 = cue(ln, "nobody")
    if u > k2:
        pop_text(ctx, "NOBODY KNOWS... YET", W / 2, 180, 70, seg(u, k2, 1), AMBER, ORANGE)
        for i, x in enumerate((420, 1500)):
            qmark(ctx, x, 700, 130, seg(u, k2 + 0.05 * i, 1))


# ------------------------------------------------------------------ SHOULD WE WORRY
@scene
def x_sgr_a(ctx, u, t, ln):
    k = cue(ln, "milky")
    z = seg(u, k, k + 0.4)
    galaxy(ctx, W / 2, 520, lerp(520, 1400, z), t, 1 - 0.7 * z)
    black_hole(ctx, W / 2, 520, lerp(8, 150, z), t, hot=z)
    k2 = cue(ln, "sagittarius")
    if u > k2:
        label_box(ctx, "SAGITTARIUS A*", W / 2, 150, 46, AMBER, seg(u, k2, k2 + 0.1))
    k3 = cue(ln, "four")
    if u > k3:
        label_box(ctx, "about 4 million Suns", W / 2, 820, 36, CYAN, seg(u, k3, k3 + 0.1))


@scene
def x_light_year(ctx, u, t, ln):
    k = cue(ln, "twenty")
    label_box(ctx, "about 27,000 light years away", W / 2, 160, 40, AMBER, seg(u, k, k + 0.1))
    k2 = cue(ln, "light")
    k3 = cue(ln, "year.")
    # a beam of light racing across a timeline of 12 months
    x0, x1, y = 260, 1660, 520
    for m in range(13):
        x = lerp(x0, x1, m / 12)
        ctx.set_source_rgba(1, 1, 1, 0.5); ctx.set_line_width(3); ctx.move_to(x, y - 20); ctx.line_to(x, y + 20); ctx.stroke()
    text(ctx, "1 year", (x0 + x1) / 2, y + 80, 34, WHITE, seg(u, k2, k2 + 0.1), anchor="c")
    p = seg(u, k2, max(k2 + 0.2, k3))
    ctx.set_source_rgba(1, 0.95, 0.6, 0.9); ctx.set_line_width(8); ctx.move_to(x0, y); ctx.line_to(lerp(x0, x1, p), y); ctx.stroke()
    glow_ball(ctx, lerp(x0, x1, p), y, 14, (1, 0.95, 0.6), glow=3)
    k4 = cue(ln, "six")
    if u > k4:
        pop_text(ctx, "ABOUT 6 TRILLION MILES", W / 2, 760, 66, seg(u, k4, 1), CYAN, CYAN)


@scene
def x_eht_image(ctx, u, t, ln):
    # globe with radio dishes, lines converging into a blurry orange ring image
    earth(ctx, 560, 560, 230, t * 0.4)
    k = cue(ln, "radio")
    pts = [(430, 400), (620, 360), (720, 560), (470, 690), (600, 740)]
    for i, (x, y) in enumerate(pts):
        a = seg(u, k - 0.1 + i * 0.03, k + i * 0.03)
        dish(ctx, x, y, 70, a)
        ctx.set_source_rgba(*CYAN, 0.5 * a); ctx.set_line_width(2); ctx.move_to(x, y - 40); ctx.line_to(1350, 470); ctx.stroke()
    k2 = cue(ln, "image")
    b = seg(u, k2 - 0.05, k2 + 0.15)
    for i in range(10):                                   # blurry ring
        ctx.set_source_rgba(1, 0.55 + 0.03 * i, 0.15, 0.12 * b); ctx.set_line_width(24 - i * 2)
        ctx.arc(1350, 470, 150, 0, 2 * math.pi); ctx.stroke()
    ctx.set_source_rgba(0, 0, 0, b); ctx.arc(1350, 470, 95, 0, 2 * math.pi); ctx.fill()
    label_box(ctx, "first image • 2022", 1350, 720, 36, AMBER, b)


@scene
def x_gaia_bh1(ctx, u, t, ln):
    # binary: sun-like star orbiting an invisible black hole
    cx, cy = 1200, 520
    a = t * 0.8
    black_hole(ctx, cx, cy, 70, t, hot=0.35)
    orbit(ctx, cx, cy, 330, 150, WHITE, 0.3)
    sun(ctx, cx + 330 * math.cos(a), cy + 150 * math.sin(a), 34, t)
    k = cue(ln, "gaia")
    label_box(ctx, "GAIA BH1", cx, 220, 46, AMBER, seg(u, k, k + 0.1))
    k2 = cue(ln, "ten")
    if u > k2:
        label_box(ctx, "about 10 Suns", 420, 460, 36, CYAN, seg(u, k2, k2 + 0.1))
    k3 = cue(ln, "fifteen")
    if u > k3:
        label_box(ctx, "about 1,560 light years", 420, 560, 36, CYAN, seg(u, k3, k3 + 0.1))
    text(ctx, "closest known black hole", cx, 820, 34, WHITE, seg(u, 0.05, 0.15), anchor="c")


@scene
def x_safe_earth(ctx, u, t, ln):
    earth(ctx, 480, 540, 150, t)
    black_hole(ctx, 1700, 520, 30, t)
    ctx.set_source_rgba(1, 1, 1, 0.35); ctx.set_line_width(3); ctx.set_dash([10, 14])
    ctx.move_to(650, 540); ctx.line_to(1650, 520); ctx.stroke(); ctx.set_dash([])
    text(ctx, "incredibly far", 1150, 500, 36, CYAN, seg(u, 0.05, 0.15), anchor="c")
    k = cue(ln, "no,")
    if u > k - 0.05:
        pop_text(ctx, "EARTH IS SAFE", 480, 820, 64, seg(u, k - 0.05, 1), GREEN, GREEN)


# ------------------------------------------------------------------ OUTRO
@scene
def x_recap(ctx, u, t, ln):
    pop_text(ctx, "QUICK RECAP", W / 2, 180, 72, min(1, u * 4), AMBER, ORANGE)
    panels = [("glowing, bent sky", cue(ln, "glowing")), ("friend sees you freeze", cue(ln, "friend")),
              ("cosmic spaghetti", cue(ln, "spaghetti"))]
    for i, (lab, k) in enumerate(panels):
        x = 380 + i * 580
        a = seg(u, k - 0.05, k + 0.1)
        ctx.set_source_rgba(0.06, 0.07, 0.16, 0.85 * a); ctx.rectangle(x - 240, 300, 480, 420); ctx.fill()
        ctx.set_source_rgba(*AMBER, a); ctx.set_line_width(4); ctx.rectangle(x - 240, 300, 480, 420); ctx.stroke()
        ctx.save(); ctx.rectangle(x - 240, 300, 480, 420); ctx.clip(); ctx.push_group()
        if i == 0:
            black_hole(ctx, x, 480, 80, t, hot=a)
        elif i == 1:
            astronaut(ctx, x, 480, 55, 0, rot=0.6, tint=(1, 0.4, 0.35), alpha=a)
        else:
            for j in range(6):
                noodle(ctx, x - 90 + j * 30, 360, x - 70 + j * 28, 620, t + j, alpha=a)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()
        text(ctx, lab, x, 780, 32, WHITE, a, anchor="c")


@scene
def x_question(ctx, u, t, ln):
    black_hole(ctx, 520, 520, 120, t * 1.4)
    black_hole(ctx, 1400, 520, 220, t, hot=0.85)
    text(ctx, "SMALL", 520, 760, 44, CYAN, 1, anchor="c")
    text(ctx, "GIANT", 1400, 820, 44, AMBER, 1, anchor="c")
    text(ctx, "OR", W / 2 - 40, 540, 60, WHITE, seg(u, 0.2, 0.3), anchor="c")
    k = cue(ln, "comments")
    if u > k - 0.05:
        bubble(ctx, W / 2, 180, 640, 100, "Tell me in the comments!", WHITE, seg(u, k - 0.05, k + 0.05), 40)


@scene
def x_subscribe_end(ctx, u, t, ln):
    from .draw import subscribe_button
    black_hole(ctx, 1420, 460, 170, t)
    astronaut(ctx, 600, 460 + math.sin(t * 1.4) * 10, 100, t, rot=-0.15, wave=1.0)
    k = cue(ln, "subscribe")
    if u > k - 0.05:
        subscribe_button(ctx, W / 2, 790, seg(u, k - 0.05, k + 0.45))
    k2 = cue(ln, "next")
    if u > k2:
        text(ctx, "Next adventure soon...", 1420, 720, 38, AMBER, seg(u, k2, k2 + 0.1), anchor="c")


# ------------------------------------------------------------------ THUMBNAIL
def _diver(ctx, x, y, tx, ty, s, stretch):
    """explorer seen from behind, stretched head-first toward (tx,ty), with a light trail behind his feet"""
    ang = math.atan2(ty - y, tx - x)
    ux, uy = math.cos(ang), math.sin(ang)
    L = s * stretch * 1.15
    for k in range(7):                                      # streaks trailing behind the feet
        off = (k - 3) * s * 0.16
        bx, by = x - ux * L * 0.75 - uy * off, y - uy * L * 0.75 + ux * off
        ln = s * (2.6 - abs(k - 3) * 0.45)
        g = cairo.LinearGradient(bx, by, bx - ux * ln, by - uy * ln)
        g.add_color_stop_rgba(0, 1, 0.85, 0.6, 0.55)
        g.add_color_stop_rgba(1, 1, 0.5, 0.2, 0.0)
        ctx.set_source(g); ctx.set_line_width(s * 0.07); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(bx, by); ctx.line_to(bx - ux * ln, by - uy * ln); ctx.stroke()
    # glow around him from the disk light
    rg = cairo.RadialGradient(x, y, 0, x, y, s * 3.2)
    rg.add_color_stop_rgba(0, 1, 0.6, 0.25, 0.35); rg.add_color_stop_rgba(1, 1, 0.5, 0.2, 0)
    ctx.set_source(rg); ctx.arc(x, y, s * 3.2, 0, 2 * math.pi); ctx.fill()
    astronaut(ctx, x, y, s, 0.0, rot=ang + math.pi / 2, stretch=stretch, squeeze=0.78,
              tint=(1.0, 0.95, 0.9), round_head=True)


@scene
def thumb_bh(ctx, th):
    """thumbnail A: words left, hole right, explorer diving in from behind"""
    black_hole(ctx, 1450, 520, 320, 2.0)
    _diver(ctx, 1080, 610, 1450, 520, 118, 1.75)
    text(ctx, "WHAT IF", 70, 290, 170, WHITE, 1, glow=AMBER)
    text(ctx, "YOU FELL IN", 70, 480, 150, AMBER, 1, glow=ORANGE, max_w=900)
    text(ctx, "A BLACK", 70, 700, 165, WHITE, 1, glow=RED)
    text(ctx, "HOLE?", 70, 880, 165, RED, 1, glow=ORANGE)


@scene
def thumb_bh_b(ctx, th):
    """thumbnail B: hole in the middle, big words top and bottom, explorer pulled in from the lower left"""
    black_hole(ctx, 1080, 540, 300, 3.1, tilt=0.24)
    _diver(ctx, 720, 660, 1080, 540, 125, 1.8)
    text(ctx, "WHAT IF YOU FELL IN", 960, 175, 140, WHITE, 1, anchor="c", glow=AMBER, max_w=1820)
    text(ctx, "A BLACK HOLE?", 960, 1020, 170, AMBER, 1, anchor="c", glow=ORANGE, max_w=1820)
