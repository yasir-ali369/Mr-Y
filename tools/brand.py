"""MR Y brand art: 3D cracked electric-blue Y logo + YouTube banner (2560x1440, safe area 1546x423).
python tools/brand.py  -> assets/brand/"""
import math
import random
import sys
from pathlib import Path

import cairocffi as cairo
import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from studio import draw as D  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "assets" / "brand"
OUT.mkdir(parents=True, exist_ok=True)
BLUE = (0.10, 0.55, 1.0)
CYAN = (0.55, 0.92, 1.0)
WHITE = (0.92, 0.98, 1.0)

Y_PTS = [(230, 170), (420, 170), (500, 320), (580, 170), (770, 170), (585, 525), (585, 830), (415, 830), (415, 525)]


def surf_to_np(s):
    s.flush()
    a = np.ndarray((s.get_height(), s.get_stride() // 4, 4), np.uint8, s.get_data())[:, :s.get_width()]
    return a[:, :, [2, 1, 0]].astype(np.float32) / 255.0, a[:, :, 3].astype(np.float32) / 255.0


def poly(ctx, pts, sc, ox, oy, dx=0, dy=0):
    ctx.new_path()
    for i, (x, y) in enumerate(pts):
        (ctx.move_to if i == 0 else ctx.line_to)(ox + x * sc + dx, oy + y * sc + dy)
    ctx.close_path()


def bolt(ctx, x0, y0, x1, y1, rnd, depth=5, disp=60):
    """fractal lightning segment"""
    if depth == 0:
        ctx.move_to(x0, y0)
        ctx.line_to(x1, y1)
        return
    mx, my = (x0 + x1) / 2 + rnd.uniform(-disp, disp), (y0 + y1) / 2 + rnd.uniform(-disp, disp)
    bolt(ctx, x0, y0, mx, my, rnd, depth - 1, disp / 2)
    bolt(ctx, mx, my, x1, y1, rnd, depth - 1, disp / 2)
    if depth >= 3 and rnd.random() < 0.35:                # side branch
        bx, by = mx + rnd.uniform(-disp, disp) * 1.5, my + rnd.uniform(-disp, disp) * 1.5
        bolt(ctx, mx, my, bx, by, rnd, depth - 2, disp / 3)


def glow(img_rgb, layer_rgb, layer_a, sizes=((0, 1.0), (9, 0.9), (31, 0.7), (91, 0.55))):
    """add a glowing light layer (screen-like additive blend with several blur radii)"""
    out = img_rgb.copy()
    base = layer_rgb * layer_a[..., None]
    for k, w in sizes:
        b = base if k == 0 else cv2.GaussianBlur(base, (0, 0), k / 3)
        out = out + b * w
    return np.clip(out, 0, 1)


def draw_y(S, sc, ox, oy, seed=7, depth=None):
    """Return (rgb, alpha) of the 3D cracked Y on transparent, plus its glow layer."""
    depth = depth or int(85 * sc)
    body = cairo.ImageSurface(cairo.FORMAT_ARGB32, S[0], S[1])
    c = cairo.Context(body)
    # extrusion (towards bottom-right), darker as it goes back
    for d in range(depth, 0, -1):
        k = d / depth
        poly(c, Y_PTS, sc, ox, oy, d * 0.55, d * 0.85)
        c.set_source_rgb(0.02 + 0.10 * (1 - k), 0.10 + 0.32 * (1 - k), 0.30 + 0.55 * (1 - k))
        c.fill()
    # front face: deep electric gradient
    poly(c, Y_PTS, sc, ox, oy)
    g = cairo.LinearGradient(ox + 230 * sc, oy + 170 * sc, ox + 770 * sc, oy + 830 * sc)
    g.add_color_stop_rgb(0.0, 0.35, 0.8, 1.0)
    g.add_color_stop_rgb(0.45, 0.07, 0.45, 1.0)
    g.add_color_stop_rgb(1.0, 0.02, 0.18, 0.62)
    c.set_source(g)
    c.fill_preserve()
    # bevel: bright rim
    c.set_line_width(7 * sc)
    c.set_source_rgba(0.75, 0.95, 1.0, 0.9)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.stroke()
    # inner face sheen
    poly(c, Y_PTS, sc, ox, oy)
    c.save()
    c.clip()
    sh = cairo.LinearGradient(ox, oy + 170 * sc, ox, oy + 520 * sc)
    sh.add_color_stop_rgba(0, 1, 1, 1, 0.28)
    sh.add_color_stop_rgba(1, 1, 1, 1, 0.0)
    c.set_source(sh)
    c.paint()
    # cracks (dark grooves on the face)
    rnd = random.Random(seed)
    cracks = []
    starts = [(500, 320), (500, 600), (330, 250), (690, 250), (500, 760), (450, 450), (560, 420)]
    for sx, sy in starts:
        for _ in range(3):
            pts = [(sx, sy)]
            ang = rnd.uniform(0, 2 * math.pi)
            for _ in range(rnd.randint(4, 8)):
                ang += rnd.uniform(-0.9, 0.9)
                L = rnd.uniform(20, 70)
                pts.append((pts[-1][0] + L * math.cos(ang), pts[-1][1] + L * math.sin(ang)))
            cracks.append(pts)
    for pts in cracks:
        c.new_path()
        for i, (x, y) in enumerate(pts):
            (c.move_to if i == 0 else c.line_to)(ox + x * sc, oy + y * sc)
        c.set_line_width(6 * sc)
        c.set_source_rgba(0.0, 0.02, 0.08, 0.95)
        c.stroke()
    c.restore()
    rgb, a = surf_to_np(body)
    # light pouring out of the cracks + rays
    gl = cairo.ImageSurface(cairo.FORMAT_ARGB32, S[0], S[1])
    q = cairo.Context(gl)
    poly(q, Y_PTS, sc, ox, oy)
    q.save()
    q.clip()
    for pts in cracks:
        q.new_path()
        for i, (x, y) in enumerate(pts):
            (q.move_to if i == 0 else q.line_to)(ox + x * sc, oy + y * sc)
        q.set_line_width(3.2 * sc)
        q.set_source_rgba(*WHITE, 1)
        q.stroke()
    q.restore()
    for pts in cracks:                                     # rays escaping from crack points
        for (x, y) in pts[1::2]:
            ang = math.atan2(y - 500, x - 500) + rnd.uniform(-0.3, 0.3)
            L = rnd.uniform(60, 220) * sc
            x0, y0 = ox + x * sc, oy + y * sc
            rg = cairo.LinearGradient(x0, y0, x0 + L * math.cos(ang), y0 + L * math.sin(ang))
            rg.add_color_stop_rgba(0, *CYAN, 0.55)
            rg.add_color_stop_rgba(1, *CYAN, 0.0)
            q.set_source(rg)
            q.set_line_width(rnd.uniform(1.5, 4) * sc)
            q.move_to(x0, y0)
            q.line_to(x0 + L * math.cos(ang), y0 + L * math.sin(ang))
            q.stroke()
    grgb, ga = surf_to_np(gl)
    bl = cairo.ImageSurface(cairo.FORMAT_ARGB32, S[0], S[1])
    q = cairo.Context(bl)
    # electric bolts crawling around the letter (drawn BEHIND it)
    for i in range(6):
        a0 = rnd.choice(Y_PTS)
        a1 = rnd.choice(Y_PTS)
        q.new_path()
        bolt(q, ox + a0[0] * sc + rnd.uniform(-60, 60) * sc, oy + a0[1] * sc + rnd.uniform(-60, 60) * sc,
             ox + a1[0] * sc + rnd.uniform(-90, 90) * sc, oy + a1[1] * sc + rnd.uniform(-90, 90) * sc, rnd, 6, 70 * sc)
        q.set_line_width(2.6 * sc)
        q.set_source_rgba(*CYAN, 0.9)
        q.stroke()
    brgb, ba = surf_to_np(bl)
    return rgb, a, grgb, ga, brgb, ba


def logo(size=2000):
    S = (size, size)
    img = np.zeros((size, size, 3), np.float32)
    # solid black with the faintest blue aura behind the letter
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    r = np.hypot(xx - size / 2, yy - size * 0.5) / size
    img += np.clip(0.22 - r * 0.5, 0, 1)[..., None] * np.array([0.05, 0.25, 0.6], np.float32)
    sc = size / 1000 * 0.92
    ox, oy = size / 2 - 500 * sc, size / 2 - 500 * sc - size * 0.01
    rgb, a, grgb, ga, brgb, ba = draw_y(S, sc, ox, oy)
    # drop shadow / floor reflection glow
    sh = cv2.GaussianBlur(a, (0, 0), size / 60)
    sh = np.roll(np.roll(sh, int(size * 0.03), 0), int(size * 0.02), 1)
    img = img * (1 - 0.6 * sh[..., None])
    img = glow(img, np.full_like(rgb, 0) + np.array(BLUE, np.float32), cv2.GaussianBlur(a, (0, 0), size / 90) * 0.55,
               sizes=((0, 0.0), (int(size / 25) | 1, 1.0)))
    img = glow(img, brgb, ba)
    # floor reflection of the letter (faded, flipped)
    refl = np.flipud(rgb * a[..., None])
    shift = int(size * 0.66)
    rr = np.zeros_like(img); rr[shift:] = refl[:size - shift] if False else np.flipud(rgb * a[..., None])[size - (size - shift) - int(size*0.17):size - int(size*0.17)][:size-shift]
    fade = np.clip(1 - (np.arange(size) - shift) / (size * 0.18), 0, 1)[:, None, None]
    img = img + rr * fade * 0.18
    img = img * (1 - a[..., None]) + rgb * a[..., None]
    img = glow(img, grgb, ga)
    out = (np.clip(img, 0, 1) * 255).astype(np.uint8)
    cv2.imwrite(str(OUT / f"logo_{size}.png"), out[:, :, ::-1])
    cv2.imwrite(str(OUT / "logo_800.png"), cv2.resize(out, (800, 800), interpolation=cv2.INTER_AREA)[:, :, ::-1])
    return out


# ---------------------------------------------------------------- banner props
def brain(ctx, cx, cy, s, t=0.0):
    for side in (-1, 1):
        ctx.save()
        ctx.translate(cx + side * s * 0.02, cy)
        ctx.scale(side, 1)
        ctx.new_path()
        ctx.move_to(0, -s * 0.55)
        ctx.curve_to(s * 0.55, -s * 0.75, s * 1.05, -s * 0.35, s * 0.95, s * 0.1)
        ctx.curve_to(s * 0.9, s * 0.55, s * 0.45, s * 0.7, 0, s * 0.5)
        ctx.close_path()
        g = cairo.RadialGradient(s * 0.4, -s * 0.2, s * 0.05, s * 0.4, 0, s * 1.0)
        g.add_color_stop_rgba(0, 0.6, 0.9, 1, 0.55)
        g.add_color_stop_rgba(1, 0.05, 0.3, 0.9, 0.25)
        ctx.set_source(g)
        ctx.fill_preserve()
        ctx.set_source_rgba(*CYAN, 0.95)
        ctx.set_line_width(s * 0.03)
        ctx.stroke()
        rnd = random.Random(4)
        for _ in range(9):                                 # folds
            x, y = rnd.uniform(s * 0.12, s * 0.8), rnd.uniform(-s * 0.45, s * 0.4)
            ctx.move_to(x, y)
            for _ in range(3):
                x += rnd.uniform(-s * 0.15, s * 0.15)
                y += rnd.uniform(-s * 0.12, s * 0.12)
                ctx.curve_to(x + s * 0.05, y - s * 0.06, x - s * 0.05, y + s * 0.06, x, y)
            ctx.set_line_width(s * 0.018)
            ctx.set_source_rgba(*WHITE, 0.7)
            ctx.stroke()
        ctx.restore()


def key(ctx, x, y, s, rot):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    g = cairo.LinearGradient(-s, 0, s, 0)
    g.add_color_stop_rgb(0, 1.0, 0.85, 0.4)
    g.add_color_stop_rgb(1, 0.85, 0.55, 0.1)
    ctx.set_source(g)
    ctx.set_line_width(s * 0.16)
    ctx.arc(-s * 0.6, 0, s * 0.32, 0, 2 * math.pi)
    ctx.stroke()
    ctx.rectangle(-s * 0.3, -s * 0.07, s * 1.2, s * 0.14)
    ctx.fill()
    for dx in (0.55, 0.75):
        ctx.rectangle(s * dx, 0, s * 0.1, s * 0.25)
        ctx.fill()
    ctx.restore()


def keyhole(ctx, x, y, s):
    ctx.set_source_rgba(*CYAN, 0.9)
    ctx.set_line_width(s * 0.06)
    ctx.arc(x, y, s, 0, 2 * math.pi)
    ctx.stroke()
    ctx.set_source_rgba(0.85, 0.97, 1, 0.95)
    ctx.arc(x, y - s * 0.15, s * 0.28, 0, 2 * math.pi)
    ctx.fill()
    ctx.move_to(x - s * 0.14, y - s * 0.05)
    ctx.line_to(x + s * 0.14, y - s * 0.05)
    ctx.line_to(x + s * 0.22, y + s * 0.5)
    ctx.line_to(x - s * 0.22, y + s * 0.5)
    ctx.close_path()
    ctx.fill()


def dna(ctx, x0, y0, x1, y1, s):
    n = 40
    for strand in (0, math.pi):
        ctx.new_path()
        for i in range(n + 1):
            k = i / n
            x, y = D.lerp(x0, x1, k), D.lerp(y0, y1, k)
            nx, ny = -(y1 - y0), (x1 - x0)
            L = math.hypot(nx, ny)
            off = s * math.sin(k * 4 * math.pi + strand)
            (ctx.move_to if i == 0 else ctx.line_to)(x + nx / L * off, y + ny / L * off)
        ctx.set_source_rgba(0.5, 1.0, 0.75, 0.9)
        ctx.set_line_width(5)
        ctx.stroke()
    for i in range(0, n, 2):
        k = i / n
        x, y = D.lerp(x0, x1, k), D.lerp(y0, y1, k)
        nx, ny = -(y1 - y0), (x1 - x0)
        L = math.hypot(nx, ny)
        o = s * math.sin(k * 4 * math.pi)
        ctx.move_to(x + nx / L * o, y + ny / L * o)
        ctx.line_to(x - nx / L * o, y - ny / L * o)
        ctx.set_source_rgba(1, 1, 1, 0.45)
        ctx.set_line_width(3)
        ctx.stroke()


def atom(ctx, x, y, s, t=0.0):
    for i in range(3):
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(i * math.pi / 3)
        ctx.scale(1, 0.35)
        ctx.arc(0, 0, s, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgba(1, 0.6, 0.85, 0.9)
        ctx.set_line_width(4)
        ctx.stroke()
    D.glow_ball(ctx, x, y, s * 0.16, (1, 0.5, 0.8), glow=2.5)


def banner():
    BW, BH = 2560, 1440
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, BW, BH)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(0, 0, 0)
    ctx.paint()
    rnd = random.Random(21)
    for _ in range(2200):                                  # star field
        x, y = rnd.uniform(0, BW), rnd.uniform(0, BH)
        rr = rnd.choice([0.6, 0.9, 1.2, 1.6, 2.4])
        ctx.set_source_rgba(0.8, 0.9, 1, rnd.uniform(0.3, 0.9))
        ctx.arc(x, y, rr, 0, 2 * math.pi)
        ctx.fill()
    for (x, y, r, col) in ((500, 500, 700, (0.05, 0.2, 0.6)), (2100, 900, 750, (0.35, 0.08, 0.5)),
                           (1280, 720, 600, (0.02, 0.25, 0.55))):
        g = cairo.RadialGradient(x, y, 0, x, y, r)
        g.add_color_stop_rgba(0, *col, 0.45)
        g.add_color_stop_rgba(1, *col, 0)
        ctx.set_source(g)
        ctx.arc(x, y, r, 0, 2 * math.pi)
        ctx.fill()
    # glowing crack / rift across the middle: everything bursts out of it
    rift = [(380, 760)]
    while rift[-1][0] < 2200:
        rift.append((rift[-1][0] + rnd.uniform(50, 110), 720 + rnd.uniform(-70, 70)))
    rift = [(0, 700)]
    while rift[-1][0] < 520:
        rift.append((rift[-1][0] + rnd.uniform(40, 90), 720 + rnd.uniform(-60, 60)))
    rift2 = [(2040, 720)]
    while rift2[-1][0] < BW:
        rift2.append((rift2[-1][0] + rnd.uniform(40, 90), 720 + rnd.uniform(-60, 60)))
    for rf in (rift, rift2):
        for w, a in ((60, 0.08), (30, 0.15), (14, 0.4), (5, 1.0)):
            ctx.new_path()
            for i, (x, y) in enumerate(rf):
                (ctx.move_to if i == 0 else ctx.line_to)(x, y)
            ctx.set_source_rgba(*CYAN, a)
            ctx.set_line_width(w)
            ctx.stroke()
    # objects flying out (kept outside the central safe text area 507..2053 x 508..932 where possible)
    D.galaxy(ctx, 330, 330, 260, 0.0)
    D.black_hole(ctx, 2230, 360, 120, 1.0)
    D.earth(ctx, 2290, 1080, 140, 1.0)
    D.moon(ctx, 2080, 1230, 45)
    D.sun(ctx, 260, 1130, 90, 1.0)
    brain(ctx, 1420, 300, 130)
    for i in range(18):                                   # neurons firing around the brain
        ang = i * 2 * math.pi / 18
        D.glow_ball(ctx, 1420 + 230 * math.cos(ang), 300 + 150 * math.sin(ang), 4, CYAN, glow=3)
    key(ctx, 640, 1110, 120, -0.5)
    keyhole(ctx, 880, 1170, 70)
    dna(ctx, 1480, 1000, 1880, 1320, 45)
    atom(ctx, 1150, 1180, 90)
    D.astronaut(ctx, 780, 330, 80, 1.0, rot=-0.4, wave=1.0)
    for i in range(14):                                   # sparks shooting from the rift
        x, y = 690, 720
        ang = rnd.uniform(0, 2 * math.pi)
        L = rnd.uniform(220, 380)
        g = cairo.LinearGradient(x, y, x + L * math.cos(ang), y + L * math.sin(ang))
        g.add_color_stop_rgba(0, *WHITE, 0.9)
        g.add_color_stop_rgba(1, *CYAN, 0)
        ctx.set_source(g)
        ctx.set_line_width(rnd.uniform(2, 5))
        ctx.move_to(x, y)
        ctx.line_to(x + L * math.cos(ang), y + L * math.sin(ang))
        ctx.stroke()
    # central text (inside the 1546x423 safe area): logo Y + MR Y + tagline
    img, _ = surf_to_np(surf)
    sc = 0.36
    ox, oy = 690 - 500 * sc, 720 - 500 * sc
    rgb, a, grgb, ga, brgb, ba = draw_y((BW, BH), sc, ox, oy, seed=3)
    img = glow(img, np.zeros_like(rgb) + np.array(BLUE, np.float32), cv2.GaussianBlur(a, (0, 0), 25) * 0.6,
               sizes=((0, 0.0), (61, 1.0)))
    img = glow(img, brgb, ba)
    img = img * (1 - a[..., None]) + rgb * a[..., None]
    img = glow(img, grgb, ga)
    txt = cairo.ImageSurface(cairo.FORMAT_ARGB32, BW, BH)
    t = cairo.Context(txt)
    D.text(t, "MR Y", 900, 760, 190, (0.95, 0.98, 1.0), 1, glow=BLUE)
    D.text(t, "WHAT IF? • REAL SCIENCE, ANIMATED", 912, 850, 52, CYAN, 1)
    D.text(t, "SPACE  •  YOUR BODY  •  PLANET EARTH", 912, 920, 40, (1.0, 0.75, 0.25), 1)
    trgb, ta = surf_to_np(txt)
    img = img * (1 - ta[..., None]) + trgb * ta[..., None]
    out = (np.clip(img, 0, 1) * 255).astype(np.uint8)
    cv2.imwrite(str(OUT / "banner_2560x1440.png"), out[:, :, ::-1])
    # preview with the YouTube safe areas drawn (for checking only)
    prev = out.copy()
    cv2.rectangle(prev, (507, 508), (2053, 932), (255, 80, 80), 3)
    cv2.imwrite(str(OUT / "banner_safe_area_preview.png"), cv2.resize(prev, (1280, 720))[:, :, ::-1])


if __name__ == "__main__":
    logo()
    banner()
    print("brand ->", OUT)
