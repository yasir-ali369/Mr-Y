"""Scene library. Each scene draws one narration line: scene(ctx, u, t, line) with u = 0..1 progress
of that line and t = seconds into the line. Every scene acts out exactly what the sentence says."""
import math

from .draw import (AMBER, CYAN, ORANGE, RED, W, H, WHITE, arrow, astronaut, black_hole, clock,
                   dashed_circle, label_box, lerp, pop_text, seg, ship, text)

SCENES = {}


def scene(fn):
    SCENES[fn.__name__] = fn
    return fn


@scene
def bh_hook(ctx, u, t, line):
    """Wide shot: the explorer drifts toward a glowing black hole; the question pops in."""
    z = lerp(0.85, 1.12, u)                       # slow push-in
    ctx.save()
    ctx.translate(W / 2, H / 2)
    ctx.scale(z, z)
    ctx.translate(-W / 2, -H / 2)
    black_hole(ctx, 1290, 470, 150, t)
    ax = lerp(250, 760, ease_in(u))
    ay = lerp(330, 430, u) + math.sin(t * 1.5) * 12
    astronaut(ctx, ax, ay, 84, t, rot=0.5 * math.sin(t * 0.8) + u * 0.8)
    ctx.restore()
    pop_text(ctx, "WHAT IF YOU FELL", W / 2, 150, 84, min(1, u * 2.5), WHITE, AMBER)
    pop_text(ctx, "INTO A BLACK HOLE?", W / 2, 250, 84, min(1, max(0, u - 0.06) * 2.5), AMBER, ORANGE)
    if u > 0.55:
        label_box(ctx, "What would you see?", 520, 780, 34, CYAN, seg(u, 0.55, 0.65))
        label_box(ctx, "Would you survive?", 1400, 780, 34, RED, seg(u, 0.72, 0.82))


def ease_in(u):
    return u * u


@scene
def bh_horizon(ctx, u, t, line):
    """The explorer crosses the dashed EVENT HORIZON; light he gives off curves back in."""
    cx, cy, r = 1060, 560, 190
    black_hole(ctx, cx, cy, r, t)
    hr = r * 1.35
    dashed_circle(ctx, cx, cy, hr, CYAN, seg(u, 0.05, 0.2), t)
    if u > 0.12:
        label_box(ctx, "EVENT HORIZON", cx, cy - hr - 50, 36, CYAN, seg(u, 0.12, 0.22))
    # path: from left, spiralling in
    p = ease_in(seg(u, 0.1, 0.85))
    ang = lerp(math.pi * 1.05, math.pi * 1.55, p)
    rad = lerp(hr + 520, hr - 60, p)
    ax, ay = cx + rad * math.cos(ang), cy + rad * math.sin(ang) * 0.75
    crossed = rad < hr
    astronaut(ctx, ax, ay, 60, t, rot=t * 0.6, alpha=1.0 if not crossed else lerp(1, 0.75, seg(u, 0.7, 1)))
    # light rays from him: escape outward before the line, bend back after
    for i in range(5):
        a = i * 2 * math.pi / 5 + t
        L = 70 + 30 * math.sin(t * 3 + i)
        if not crossed:
            arrow(ctx, ax + 55 * math.cos(a), ay + 55 * math.sin(a), ax + (55 + L) * math.cos(a),
                  ay + (55 + L) * math.sin(a), AMBER, 5, 0.8, 16)
        else:
            tx, ty = ax + (cx - ax) * 0.35, ay + (cy - ay) * 0.35
            arrow(ctx, ax + 50 * math.cos(a), ay + 50 * math.sin(a), tx + 20 * math.cos(a), ty + 20 * math.sin(a),
                  AMBER, 5, 0.8, 16)
    if u > 0.5:
        pop_text(ctx, "POINT OF NO RETURN", 470, 190, 64, seg(u, 0.5, 1), WHITE, RED)
    if u > 0.75:
        pop_text(ctx, "Not even light escapes", 470, 270, 42, seg(u, 0.75, 1), AMBER, None)


@scene
def bh_slow_clock(ctx, u, t, line):
    """Split view: the friend's clock ticks normally; the explorer's clock slows, he turns red, dims and freezes."""
    cx, cy, r = 1380, 600, 170
    black_hole(ctx, cx, cy, r, t)
    dashed_circle(ctx, cx, cy, r * 1.35, CYAN, 0.6, t)
    ship(ctx, 330, 420, 70, t)
    text(ctx, "Your friend", 330, 560, 34, CYAN, 1, anchor="c")
    clock(ctx, 330, 700, 70, t * 3.0, CYAN, 1, "Friend's clock: normal")
    # explorer frozen at the edge
    slow = 1 - seg(u, 0.25, 0.85)
    tint = (1.0, lerp(1, 0.35, seg(u, 0.3, 0.9)), lerp(1, 0.3, seg(u, 0.3, 0.9)))
    ax, ay = cx - r * 1.45, cy - 40
    local_t = t * (0.2 + 0.8 * slow)
    astronaut(ctx, ax, ay, 62, local_t, rot=0.6, tint=tint, alpha=lerp(1, 0.35, seg(u, 0.55, 1)),
              kick=slow)
    hand = 3.0 * (t if u < 0.25 else 0.25 * line["_d"] + (t - 0.25 * line["_d"]) * slow * 0.5)
    clock(ctx, 860, 300, 70, hand, RED, 1, "Your clock (as seen by friend)")
    for k, (msg, a, col) in enumerate((("slower...", 0.25, WHITE), ("redder...", 0.45, RED),
                                       ("dimmer...", 0.62, AMBER), ("frozen.", 0.8, CYAN))):
        if u > a:
            label_box(ctx, msg, 860, 470 + k * 78, 32, col, seg(u, a, a + 0.08))


@scene
def bh_tidal(ctx, u, t, line):
    """Explorer upright above the black hole: a huge red arrow pulls his feet, a small one his head."""
    cx, cy, r = W / 2, 1160, 260
    black_hole(ctx, cx, cy, r, t, tilt=0.22)
    ax, ay = W / 2, 470 + math.sin(t * 1.2) * 6
    st = 1 + 0.12 * seg(u, 0.4, 1)
    astronaut(ctx, ax, ay, 80, t, stretch=st, squeeze=1 / st ** 0.5, kick=0.3)
    k1, k2 = seg(u, 0.25, 0.45), seg(u, 0.4, 0.6)
    arrow(ctx, ax + 190, ay - 90, ax + 190, ay - 90 + 70 * k1, AMBER, 9, k1)
    text(ctx, "head: small pull", ax + 230, ay - 60, 34, AMBER, k1)
    arrow(ctx, ax + 190, ay + 90, ax + 190, ay + 90 + 230 * k2, RED, 14, k2, 34)
    text(ctx, "feet: BIG pull", ax + 230, ay + 210, 40, RED, k2)
    if u > 0.65:
        pop_text(ctx, "TIDAL FORCE", W / 2 - 520, 300, 70, seg(u, 0.65, 1), WHITE, RED)


@scene
def bh_spaghetti(ctx, u, t, line):
    """He stretches longer and thinner like a noodle as he falls; SPAGHETTIFICATION stretches too."""
    cx, cy, r = W / 2 + 380, 760, 200
    black_hole(ctx, cx, cy, r, t)
    p = seg(u, 0.05, 0.9)
    st = lerp(1, 6.0, p ** 1.4)
    sq = lerp(1, 0.28, p)
    ax = lerp(560, cx - r * 0.2, p)
    ay = lerp(330, cy - r * 1.25, p) + math.sin(t * 6) * 8 * p
    ang = math.atan2(cy - ay, cx - ax) - math.pi / 2
    astronaut(ctx, ax, ay, 52, t, rot=ang, stretch=st, squeeze=sq, kick=1 - p)
    word = "SPAGHETTIFICATION"
    if u > 0.45:
        k = seg(u, 0.45, 0.6)
        ctx.save()
        ctx.translate(560, 190)
        ctx.scale(lerp(0.3, 1.0, k), lerp(0.3, 1.0, k) * (1 + 0.25 * seg(u, 0.6, 1)))
        text(ctx, word, 0, 0, 78, AMBER, k, anchor="c", glow=ORANGE)
        ctx.restore()
    if u > 0.25:
        label_box(ctx, "longer + thinner", 560, 780, 36, WHITE, seg(u, 0.25, 0.35))


@scene
def bh_compare(ctx, u, t, line):
    """Small black hole stretches him BEFORE the horizon; a supermassive one lets him cross in one piece."""
    a = seg(u, 0.0, 0.4)
    b = seg(u, 0.45, 0.95)
    # left: small, stellar
    lx, ly, lr = 470, 600, 70
    black_hole(ctx, lx, ly, lr, t)
    dashed_circle(ctx, lx, ly, lr * 1.35, CYAN, 0.8, t, 3)
    text(ctx, "SMALL black hole", lx, 300, 44, WHITE, 1, anchor="c")
    text(ctx, "about 10x our Sun", lx, 350, 30, CYAN, 1, anchor="c")
    st = lerp(1, 4.2, a)
    astronaut(ctx, lx - 230 + 60 * a, ly - 40, 34, t, rot=1.2, stretch=st, squeeze=1 / st ** 0.6)
    if a > 0.6:
        label_box(ctx, "stretched before the horizon", lx, 800, 28, RED, seg(u, 0.25, 0.35))
    # right: supermassive
    rx, ry, rr = 1420, 640, 230
    black_hole(ctx, rx, ry, rr, t, hot=0.85)
    dashed_circle(ctx, rx, ry, rr * 1.35, CYAN, 0.8, t, 4)
    text(ctx, "SUPERMASSIVE black hole", rx, 280, 44, WHITE, 1, anchor="c")
    text(ctx, "millions of Suns", rx, 330, 30, AMBER, 1, anchor="c")
    p = b
    ax = lerp(rx - rr * 2.4, rx - rr * 0.95, p)
    astronaut(ctx, ax, ry - 30, 34, t, rot=1.1, wave=1.0 if p > 0.6 else 0.0)
    if p > 0.65:
        label_box(ctx, "crosses in one piece", rx, 860, 28, CYAN, seg(u, 0.75, 0.85))


@scene
def bh_outro(ctx, u, t, line):
    """Explorer waves in front of the black hole: question to the audience + subscribe button."""
    from .draw import subscribe_button
    black_hole(ctx, 1400, 520, 170, t)
    astronaut(ctx, 640, 500 + math.sin(t * 1.4) * 10, 90, t, rot=-0.15, wave=1.0)
    pop_text(ctx, "Would you take the trip?", W / 2, 170, 70, seg(u, 0.02, 1), WHITE, AMBER)
    if u > 0.3:
        text(ctx, "Tell me in the comments", 1400, 800, 38, AMBER, seg(u, 0.3, 0.4), anchor="c")
    if u > 0.5:
        subscribe_button(ctx, 640, 790, seg(u, 0.5, 1.0))


def cue(line, word, default=0.5):
    """Fraction of the line (0..1) at which `word` is spoken -> animation lands exactly on the word.
    Uses the real voice timings (tools/tts.py words.json) when present, otherwise the text position."""
    d = line.get("_d") or 1.0
    key = word.lower()
    for w in line.get("_words") or []:
        if w[0].lower().strip(".,?!:;\"'").startswith(key):
            return min(0.98, w[1] / d)
    say = line.get("say", "").lower()
    i = say.find(key)
    if i < 0:
        return default
    return min(0.98, (i / max(1, len(say))) * (line.get("_voice", d) / d))


from . import scenes_bh  # noqa: E402,F401  (video 001 scenes)
from . import scenes_es  # noqa: E402,F401  (video 002 scenes)
from . import scenes_sl  # noqa: E402,F401  (video 003 scenes)
from . import scenes_vo  # noqa: E402,F401  (video 004 scenes)
from . import scenes_mo  # noqa: E402,F401
from . import shorts  # noqa: E402,F401  (YouTube Shorts scenes)
from . import scenes_wa  # noqa: E402,F401  (video 006)
