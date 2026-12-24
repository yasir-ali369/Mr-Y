"""MR Y brand v2 — raster 3D: bevel lighting from a height map, lit extrusion, a few elegant cracks leaking light,
volumetric light beams (zoom blur), a light-green orbit ring. Banner: no channel-name text, a neural brain,
energy particles streaming out of the logo.  python tools/brand2.py -> assets/brand/"""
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
GREEN = np.array([0.45, 1.0, 0.62], np.float32)
CYAN = np.array([0.55, 0.92, 1.0], np.float32)
WHITE = np.array([1.0, 1.0, 1.0], np.float32)

# wider notch between the arms (owner: more space in the centre of the Y)
Y_PTS = [(140, 140), (365, 140), (500, 400), (635, 140), (860, 140), (600, 565), (600, 870), (400, 870), (400, 565)]


def mask_of(pts, N, sc, ox, oy):
    s = cairo.ImageSurface(cairo.FORMAT_A8, N[0], N[1])
    c = cairo.Context(s)
    c.new_path()
    for i, (x, y) in enumerate(pts):
        (c.move_to if i == 0 else c.line_to)(ox + x * sc, oy + y * sc)
    c.close_path()
    c.fill()
    s.flush()
    return np.ndarray((N[1], s.get_stride()), np.uint8, s.get_data())[:, :N[0]].astype(np.float32) / 255


def shift(a, dx, dy):
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(a, M, (a.shape[1], a.shape[0]))


def zoom_blur(layer, cx, cy, steps=28, amount=0.55):
    """light beams streaming away from (cx, cy)"""
    acc = np.zeros_like(layer)
    for i in range(steps):
        z = 1 + amount * i / steps
        M = np.float32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]])
        acc += cv2.warpAffine(layer, M, (layer.shape[1], layer.shape[0])) * (1 - i / steps)
    return acc / steps * 2.2


def add_glow(img, layer, sigmas=((0, 1.0), (4, 0.8), (14, 0.6), (40, 0.45))):
    out = img.copy()
    for s, w in sigmas:
        out += (layer if s == 0 else cv2.GaussianBlur(layer, (0, 0), s)) * w
    return out


def cracks_layer(N, sc, ox, oy, seed):
    """2 elegant fractures from the notch + 1 on the stem: returns (groove mask, light mask)"""
    rnd = random.Random(seed)
    paths = []
    for (sx, sy, ang0, n) in ((500, 405, 1.6, 7), (470, 600, 2.2, 5), (560, 720, 0.9, 4)):
        pts = [(sx, sy)]
        ang = ang0
        for _ in range(n):
            ang += rnd.uniform(-0.55, 0.55)
            L = rnd.uniform(28, 55)
            pts.append((pts[-1][0] + L * math.cos(ang), pts[-1][1] + L * math.sin(ang)))
            if rnd.random() < 0.3:                         # small branch
                b = [pts[-1]]
                a2 = ang + rnd.choice((-1, 1)) * rnd.uniform(0.6, 1.1)
                for _ in range(2):
                    b.append((b[-1][0] + 30 * math.cos(a2), b[-1][1] + 30 * math.sin(a2)))
                paths.append((b, 0.6))
        paths.append((pts, 1.0))
    groove = cairo.ImageSurface(cairo.FORMAT_A8, N[0], N[1])
    light = cairo.ImageSurface(cairo.FORMAT_A8, N[0], N[1])
    for surf, w in ((groove, 6.5), (light, 2.2)):
        c = cairo.Context(surf)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        for pts, k in paths:
            c.new_path()
            for i, (x, y) in enumerate(pts):
                (c.move_to if i == 0 else c.line_to)(ox + x * sc, oy + y * sc)
            c.set_line_width(w * k * sc)
            c.stroke()
        surf.flush()
    g = np.ndarray((N[1], groove.get_stride()), np.uint8, groove.get_data())[:, :N[0]].astype(np.float32) / 255
    l = np.ndarray((N[1], light.get_stride()), np.uint8, light.get_data())[:, :N[0]].astype(np.float32) / 255
    return g, l


def render_y(N, sc, ox, oy, seed=5, ring=True, soft=False):
    """Returns (rgb over black, alpha, beams_layer)."""
    W_, H_ = N
    M = mask_of(Y_PTS, N, sc, ox, oy)
    img = np.zeros((H_, W_, 3), np.float32)
    alpha = np.zeros((H_, W_), np.float32)
    # --- lit extrusion (towards bottom-right)
    depth = int(70 * sc)
    for d in range(depth, 0, -1):
        k = d / depth
        m = shift(M, d * 0.45, d * 0.75)
        col = np.array([0.02 + 0.06 * (1 - k), 0.12 + 0.30 * (1 - k), 0.35 + 0.45 * (1 - k)], np.float32)
        img = img * (1 - m[..., None]) + col * m[..., None]
        alpha = np.maximum(alpha, m)
    # side edge highlight (rim where the side meets the background)
    # --- front face bevel from a height map
    dist = cv2.distanceTransform((M > 0.5).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    bevel = 26 * sc
    h = np.clip(dist / bevel, 0, 1)
    h = np.sin(h * math.pi / 2)
    h = cv2.GaussianBlur(h, (0, 0), 1.6 * max(1.0, sc))
    gy, gx = np.gradient(h * bevel * 1.4)
    nrm = np.dstack([-gx, -gy, np.ones_like(h)])
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    L = np.array([-0.55, -0.65, 0.55], np.float32)
    L /= np.linalg.norm(L)
    diff = np.clip((nrm * L).sum(2), 0, 1)
    Hh = L + np.array([0, 0, 1], np.float32)
    Hh /= np.linalg.norm(Hh)
    spec = np.clip((nrm * Hh).sum(2), 0, 1) ** 60
    yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
    t = np.clip((yy - (oy + 140 * sc)) / (730 * sc), 0, 1)[..., None]
    base = (1 - t) * np.array([0.30, 0.72, 1.0], np.float32) + t * np.array([0.02, 0.22, 0.80], np.float32)
    face = base * (0.30 + 0.85 * diff[..., None]) + spec[..., None] * WHITE * 1.1
    # glossy reflection band across the upper face
    band = np.clip(1 - np.abs((yy - (oy + 300 * sc)) - (xx - (ox + 500 * sc)) * 0.35) / (55 * sc), 0, 1)
    face += band[..., None] * 0.12 * (h[..., None] > 0.95)
    # --- cracks
    g, l = cracks_layer(N, sc, ox, oy, seed)
    g *= M
    l *= M
    face = face * (1 - 0.85 * g[..., None])
    img = img * (1 - M[..., None]) + face * M[..., None]
    alpha = np.maximum(alpha, M)
    light = l[..., None] * (0.5 * WHITE + 0.2 * GREEN + 0.3 * CYAN)
    img = add_glow(img, light, ((0, 1.6), (3, 1.1), (10, 0.8), (28, 0.5)))
    # --- beams: from the cracks and the bevel highlights, streaming outward
    cx, cy = ox + 500 * sc, oy + 520 * sc
    # back-light: a bright rim just outside the letter + the crack light, smeared outward = visible light shafts
    rim = np.clip(cv2.GaussianBlur(M, (0, 0), 6 * sc) * 2 - M * 1.6, 0, 1)
    rnd = np.random.default_rng(seed)
    streak = np.zeros_like(M)
    for _ in range(26):                                   # uneven shafts (not a flat glow)
        ang = rnd.uniform(0, 2 * math.pi)
        x2, y2 = cx + 900 * sc * math.cos(ang), cy + 900 * sc * math.sin(ang)
        cv2.line(streak, (int(cx), int(cy)), (int(x2), int(y2)), float(rnd.uniform(0.3, 1.0)), int(rnd.uniform(4, 16) * sc), cv2.LINE_AA)
    streak = cv2.GaussianBlur(streak, (0, 0), 5 * sc)
    if soft:                                              # owner: only a little light, evenly from the whole Y
        src = rim * 0.9 + cv2.GaussianBlur(l, (0, 0), 2 * sc) * 0.5
        beams = cv2.GaussianBlur(zoom_blur(src, cx, cy, 48, 0.22), (0, 0), 3 * sc) * 0.55
    else:
        src = rim * (0.35 + 0.9 * streak) + cv2.GaussianBlur(l, (0, 0), 2) * 1.6
        beams = cv2.GaussianBlur(zoom_blur(src, cx, cy, 64, 1.25), (0, 0), 2.5) * 1.9
    beams_rgb = beams[..., None] * (0.6 * CYAN + 0.4 * WHITE)
    return img, alpha, beams_rgb, (cx, cy)


def ring_layers(N, cx, cy, rx, ry, rot, width):
    """light-green orbit ring split into back (behind the Y) and front halves"""
    out = []
    for front in (False, True):
        s = cairo.ImageSurface(cairo.FORMAT_A8, N[0], N[1])
        c = cairo.Context(s)
        c.translate(cx, cy)
        c.rotate(rot)
        c.scale(1, ry / rx)
        c.set_line_width(width * rx / ry * 0.35)
        a0, a1 = (0, math.pi) if front else (math.pi, 2 * math.pi)
        c.arc(0, 0, rx, a0, a1)
        c.stroke()
        s.flush()
        out.append(np.ndarray((N[1], s.get_stride()), np.uint8, s.get_data())[:, :N[0]].astype(np.float32) / 255)
    return out


def logo(N=2000, SS=2):
    """rendered at SS x size and scaled down (clean edges, no banding)"""
    R = N * SS
    S = (R, R)
    sc = R / 1000 * 0.78
    ox, oy = R / 2 - 500 * sc, R / 2 - 520 * sc
    y, a, beams, (cx, cy) = render_y(S, sc, ox, oy, soft=True)
    img = np.zeros((R, R, 3), np.float32)
    yy, xx = np.mgrid[0:R, 0:R].astype(np.float32)
    r = np.hypot(xx - R / 2, (yy - R * 0.52) * 1.1) / R
    img += np.clip(0.26 - r * 0.55, 0, 1)[..., None] * np.array([0.02, 0.10, 0.30], np.float32)   # faint aura
    back, front = ring_layers(S, R / 2, R * 0.53, R * 0.43, R * 0.11, -0.30, R * 0.0075)
    img = add_glow(img, back[..., None] * GREEN * 0.6, ((0, 1.0), (5 * SS, 0.6), (18 * SS, 0.35)))
    img = img + beams
    # even, soft outer glow all around the letter (same strength on every side)
    halo1 = cv2.GaussianBlur(a, (0, 0), R / 140)
    halo2 = cv2.GaussianBlur(a, (0, 0), R / 45)
    img += (halo1 * 0.45 + halo2 * 0.30)[..., None] * np.array([0.10, 0.45, 1.0], np.float32)
    # thin bright rim light on the silhouette
    rim = np.clip(cv2.GaussianBlur(a, (0, 0), 1.5 * SS) - a * 0.98, 0, 1) * 2.2
    img += rim[..., None] * np.array([0.6, 0.9, 1.0], np.float32)
    img = img * (1 - a[..., None]) + y * a[..., None]
    img = add_glow(img, front[..., None] * GREEN * 0.85, ((0, 1.0), (5 * SS, 0.7), (18 * SS, 0.4)))
    ang = 0.55
    px = R / 2 + R * 0.43 * math.cos(ang) * math.cos(-0.30) - R * 0.11 * math.sin(ang) * math.sin(-0.30)
    py = R * 0.53 + R * 0.43 * math.cos(ang) * math.sin(-0.30) + R * 0.11 * math.sin(ang) * math.cos(-0.30)
    dot = np.zeros((R, R), np.float32)
    cv2.circle(dot, (int(px), int(py)), int(R * 0.007), 1.0, -1, cv2.LINE_AA)
    img = add_glow(img, dot[..., None] * (0.6 * WHITE + 0.4 * GREEN), ((0, 1.2), (6 * SS, 0.8), (22 * SS, 0.5)))
    img = img / (1 + 0.15 * img)                          # gentle tone-map: no blown-out whites
    out = (np.clip(img * 1.12, 0, 1) * 255).astype(np.uint8)
    out = cv2.resize(out, (N, N), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(OUT / f"logo_{N}.png"), out[:, :, ::-1])
    cv2.imwrite(str(OUT / "logo_800.png"), cv2.resize(out, (800, 800), interpolation=cv2.INTER_AREA)[:, :, ::-1])


# ---------------------------------------------------------------- banner
def brain_mask(W_, H_, cx, cy, s):
    m = np.zeros((H_, W_), np.uint8)
    for (dx, dy, rx, ry, ang) in ((-0.45, -0.15, 0.62, 0.45, -10), (0.35, -0.2, 0.68, 0.5, 8), (0.65, 0.2, 0.42, 0.33, 25),
                                  (-0.6, 0.25, 0.38, 0.3, -20), (0.0, 0.3, 0.55, 0.32, 0), (0.25, 0.62, 0.22, 0.2, 0)):
        cv2.ellipse(m, (int(cx + dx * s), int(cy + dy * s)), (int(rx * s), int(ry * s)), ang, 0, 360, 255, -1)
    return m


def neural_brain(img, cx, cy, s, seed=8):
    """brain made of glowing neurons and connections"""
    H_, W_ = img.shape[:2]
    m = brain_mask(W_, H_, cx, cy, s)
    rnd = random.Random(seed)
    pts = []
    while len(pts) < 150:
        x, y = rnd.uniform(cx - 1.2 * s, cx + 1.2 * s), rnd.uniform(cy - 0.8 * s, cy + 0.9 * s)
        if 0 <= int(y) < H_ and 0 <= int(x) < W_ and m[int(y), int(x)]:
            pts.append((x, y))
    lines = np.zeros((H_, W_), np.float32)
    nodes = np.zeros((H_, W_), np.float32)
    for i, (x, y) in enumerate(pts):
        near = sorted(pts, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)[1:4]
        for (x2, y2) in near:
            cv2.line(lines, (int(x), int(y)), (int(x2), int(y2)), 0.55, 2, cv2.LINE_AA)
        cv2.circle(nodes, (int(x), int(y)), rnd.choice((3, 4, 5, 7)), 1.0, -1, cv2.LINE_AA)
    edge = cv2.Canny(m, 50, 150).astype(np.float32) / 255
    edge = cv2.GaussianBlur(edge, (0, 0), 1.2) * 1.5
    cv2.line(lines, (int(cx), int(cy - 0.62 * s)), (int(cx + 0.05 * s), int(cy + 0.55 * s)), 0.6, 3, cv2.LINE_AA)  # midline
    col_l = np.array([0.25, 0.65, 1.0], np.float32)
    img = add_glow(img, lines[..., None] * col_l, ((0, 1.0), (3, 0.7), (12, 0.4)))
    img = add_glow(img, edge[..., None] * CYAN, ((0, 1.0), (4, 0.8), (16, 0.5)))
    img = add_glow(img, nodes[..., None] * (0.6 * WHITE + 0.4 * GREEN), ((0, 1.2), (5, 0.9), (16, 0.6)))
    fill = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 6)
    return img + fill[..., None] * np.array([0.02, 0.10, 0.25], np.float32)


def banner():
    BW, BH = 2560, 1440
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, BW, BH)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(0, 0, 0)
    ctx.paint()
    rnd = random.Random(31)
    for _ in range(2600):
        x, y = rnd.uniform(0, BW), rnd.uniform(0, BH)
        rr = rnd.choice([0.5, 0.8, 1.1, 1.5, 2.2])
        ctx.set_source_rgba(0.85, 0.92, 1, rnd.uniform(0.25, 0.9))
        ctx.arc(x, y, rr, 0, 2 * math.pi)
        ctx.fill()
    for (x, y, r, col) in ((420, 380, 650, (0.05, 0.18, 0.55)), (2180, 1050, 700, (0.30, 0.06, 0.45)),
                           (1280, 720, 520, (0.02, 0.22, 0.50))):
        g = cairo.RadialGradient(x, y, 0, x, y, r)
        g.add_color_stop_rgba(0, *col, 0.5)
        g.add_color_stop_rgba(1, *col, 0)
        ctx.set_source(g)
        ctx.arc(x, y, r, 0, 2 * math.pi)
        ctx.fill()
    # the science world around (kept to the edges)
    D.galaxy(ctx, 300, 300, 240, 0.0)
    D.black_hole(ctx, 2260, 330, 115, 1.0)
    D.earth(ctx, 2300, 1090, 135, 1.0)
    D.moon(ctx, 2070, 1240, 42)
    D.sun(ctx, 250, 1140, 85, 1.0)
    D.astronaut(ctx, 640, 1130, 70, 1.0, rot=0.35, wave=1.0)
    s = surf
    s.flush()
    img = np.ndarray((BH, s.get_stride() // 4, 4), np.uint8, s.get_data())[:, :BW, [2, 1, 0]].astype(np.float32) / 255
    img = neural_brain(img, 2000, 470, 140)
    # DNA + atom as glowing line art
    lay = np.zeros((BH, BW), np.float32)
    for i in range(160):
        k = i / 159
        x = 560 + 260 * k
        for ph in (0, math.pi):
            y = 330 + 70 * math.sin(k * 4 * math.pi + ph)
            cv2.circle(lay, (int(x), int(y)), 3, 1.0, -1, cv2.LINE_AA)
        if i % 10 == 0:
            cv2.line(lay, (int(x), int(330 + 70 * math.sin(k * 4 * math.pi))),
                     (int(x), int(330 - 70 * math.sin(k * 4 * math.pi))), 0.5, 2, cv2.LINE_AA)
    img = add_glow(img, lay[..., None] * GREEN, ((0, 1.0), (4, 0.7), (14, 0.4)))
    at = np.zeros((BH, BW), np.float32)
    for k in range(3):
        cv2.ellipse(at, (1820, 1150), (110, 36), k * 60, 0, 360, 1.0, 3, cv2.LINE_AA)
    cv2.circle(at, (1820, 1150), 14, 1.0, -1, cv2.LINE_AA)
    img = add_glow(img, at[..., None] * np.array([1.0, 0.55, 0.85], np.float32), ((0, 1.0), (4, 0.7), (14, 0.45)))
    # key + glowing keyhole: "unlock"
    kh = np.zeros((BH, BW), np.float32)
    cv2.circle(kh, (1000, 1180), 70, 1.0, 4, cv2.LINE_AA)
    cv2.circle(kh, (1000, 1165), 18, 1.0, -1, cv2.LINE_AA)
    cv2.fillPoly(kh, [np.array([[990, 1170], [1010, 1170], [1020, 1215], [980, 1215]], np.int32)], 1.0, cv2.LINE_AA)
    img = add_glow(img, kh[..., None] * CYAN, ((0, 1.0), (5, 0.8), (18, 0.5)))
    # the Y logo in the centre of the safe area
    N = (BW, BH)
    sc = 0.52
    ox, oy = BW / 2 - 500 * sc, 720 - 505 * sc
    y, a, beams, (cx, cy) = render_y(N, sc, ox, oy, seed=4, soft=True)
    back, front = ring_layers(N, BW / 2, 735, 470, 115, -0.28, 13)
    img = add_glow(img, back[..., None] * GREEN * 0.75, ((0, 1.0), (5, 0.8), (18, 0.5)))
    # energy particles streaming out of the logo towards every icon (the "points coming out")
    pts = np.zeros((BH, BW), np.float32)
    targets = [(300, 300), (2260, 330), (2000, 470), (2300, 1090), (250, 1140), (690, 330), (1820, 1150), (1000, 1180),
               (640, 1130), (1280, 120), (1280, 1350), (120, 720), (2440, 720)]
    for (tx, ty) in targets:
        n = 34
        for j in range(n):
            k = (j + rnd.random() * 0.6) / n
            bx = cx + (tx - cx) * k + 40 * math.sin(k * 7 + tx) * (1 - k)
            by = cy + (ty - cy) * k + 40 * math.cos(k * 6 + ty) * (1 - k)
            if abs(bx - cx) < 280 and abs(by - cy) < 260:
                continue
            cv2.circle(pts, (int(bx), int(by)), int(1 + 3 * (1 - k)), float(0.35 + 0.65 * (1 - k)), -1, cv2.LINE_AA)
    img = add_glow(img, pts[..., None] * (0.6 * CYAN + 0.4 * WHITE), ((0, 1.0), (3, 0.8), (10, 0.5)))
    img = img + beams
    img += (cv2.GaussianBlur(a, (0, 0), 10) * 0.45 + cv2.GaussianBlur(a, (0, 0), 32) * 0.3)[..., None] * np.array([0.10, 0.45, 1.0], np.float32)
    img = img * (1 - a[..., None]) + y * a[..., None]
    img = add_glow(img, front[..., None] * GREEN * 0.95, ((0, 1.0), (5, 0.9), (18, 0.55)))
    # one short line under the logo (no channel name, as the owner asked)
    t = cairo.ImageSurface(cairo.FORMAT_ARGB32, BW, BH)
    c = cairo.Context(t)
    D.text(c, "WHAT", BW / 2 - 330, 760, 120, (0.92, 0.97, 1.0), 1, anchor="r", glow=(0.1, 0.5, 1.0))
    D.text(c, "IF?", BW / 2 + 330, 760, 120, (0.55, 1.0, 0.7), 1, anchor="l", glow=(0.2, 0.9, 0.5))
    t.flush()
    ta = np.ndarray((BH, t.get_stride() // 4, 4), np.uint8, t.get_data())[:, :BW]
    trgb, tal = ta[:, :, [2, 1, 0]].astype(np.float32) / 255, ta[:, :, 3].astype(np.float32) / 255
    img = img * (1 - tal[..., None]) + trgb * tal[..., None] / np.maximum(tal[..., None], 1e-3) * tal[..., None]
    out = (np.clip(img, 0, 1) * 255).astype(np.uint8)
    cv2.imwrite(str(OUT / "banner_2560x1440.png"), out[:, :, ::-1])
    prev = out.copy()
    cv2.rectangle(prev, (507, 508), (2053, 932), (255, 80, 80), 3)
    cv2.imwrite(str(OUT / "banner_safe_area_preview.png"), cv2.resize(prev, (1280, 720))[:, :, ::-1])


if __name__ == "__main__":
    logo()
    banner()
    print("ok")
