"""Original sound effects, synthesised in code (no downloads, no copyright). In video.json a line may carry
"sfx": [["whoosh", "jump"], ["boom", "happens", -0.1], ["ding", 0.0]]
= [sound, spoken word (or seconds from the start of the line), optional shift in seconds]."""
import wave

import numpy as np

SR = 44100
_rng = np.random.default_rng(11)


def _t(d):
    return np.arange(int(d * SR)) / SR


def _noise(n, lo, hi):
    """Band-limited noise."""
    f = np.fft.rfft(_rng.standard_normal(n))
    fr = np.fft.rfftfreq(n, 1 / SR)
    f *= np.exp(-((np.log(np.maximum(fr, 1)) - np.log((lo * hi) ** 0.5)) / (0.5 * np.log(hi / lo) + 0.2)) ** 2)
    x = np.fft.irfft(f, n)
    return x / np.abs(x).max()


def _sweep(t, f0, f1):
    d = t[-1]
    return np.sin(2 * np.pi * (f0 * t + (f1 - f0) * t * t / (2 * d)))


def whoosh():
    t = _t(0.55); e = np.sin(np.pi * t / 0.55) ** 2
    return e * (0.45 * _noise(len(t), 300, 1400) + 0.55 * _noise(len(t), 1200, 5000) * (t / 0.55))


def pop():
    t = _t(0.16)
    return _sweep(t, 320, 1150) * np.exp(-t * 24) * np.clip(t / 0.003, 0, 1)


def boom():
    t = _t(1.1)
    return np.sin(2 * np.pi * (42 * t + 4.5 * (1 - np.exp(-t * 14)))) * np.exp(-t * 3.6) + 0.35 * _noise(len(t), 60, 500) * np.exp(-t * 9)


def ding():
    t = _t(1.0)
    return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in ((1318, .5, 5), (2637, .3, 7), (3951, .15, 10)))


def riser():
    t = _t(1.3); e = (t / 1.3) ** 2 * np.clip((1.3 - t) / 0.04, 0, 1)
    return e * (0.5 * _sweep(t, 180, 900) + 0.5 * _noise(len(t), 800, 5000))


def sizzle():
    t = _t(1.4); e = np.clip(t / 0.15, 0, 1) * np.clip((1.4 - t) / 0.7, 0, 1)
    return 0.7 * e * _noise(len(t), 3000, 9000) * (0.7 + 0.3 * np.sin(2 * np.pi * 23 * t))


def thud():
    t = _t(0.3)
    return np.sin(2 * np.pi * (70 * t + 2.2 * (1 - np.exp(-t * 30)))) * np.exp(-t * 14)


def tick():
    t = _t(0.05)
    return 0.6 * np.sin(2 * np.pi * 2300 * t) * np.exp(-t * 110)


def splash():
    t = _t(0.7)
    return _noise(len(t), 500, 4000) * np.exp(-t * 7) * np.clip(t / 0.01, 0, 1)


def bubbles():
    t = _t(1.1); out = np.zeros(len(t))
    for i in range(11):                                       # rising "bloop" chirps
        a = int((0.02 + i * 0.085 + 0.02 * np.sin(i * 5)) * SR); n = min(len(t) - a, int(0.09 * SR)); q = np.arange(n) / SR
        f0 = 300 + 90 * ((i * 7) % 5)
        out[a:a + n] += (0.6 + 0.4 * np.sin(i * 3)) * np.sin(2 * np.pi * (f0 * q + 3200 * q * q)) * np.exp(-q * 30) * np.clip(q / 0.004, 0, 1)
    return out


def blip():
    """Retro game menu blip."""
    t = _t(0.12)
    return np.tanh(3 * _sweep(t, 520, 780)) * np.exp(-t * 22) * np.clip(t / 0.003, 0, 1)


def coin():
    """Retro game two-note pick-up."""
    t = _t(0.55); f = np.where(t < 0.08, 988.0, 1319.0)
    return np.tanh(2.5 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-np.clip(t - 0.08, 0, None) * 8) * np.clip(t / 0.003, 0, 1)


def whale():
    """Long low whale song that glides down and up."""
    t = _t(1.7); f = 150 - 55 * np.sin(np.pi * t / 1.7) + 9 * np.sin(2 * np.pi * 5 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * np.sin(np.pi * t / 1.7) ** 1.3


def gulp():
    """Big swallow: low blob that drops, then pops up."""
    t = _t(0.42); f = np.where(t < 0.2, 260 - 800 * t, 100 + 1500 * (t - 0.2))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * (np.exp(-t * 7) + 0.9 * np.exp(-((t - 0.28) / 0.05) ** 2)) * np.clip(t / 0.006, 0, 1) * np.clip((0.42 - t) / 0.05, 0, 1)


def boing():
    """Springy jump: a wobbling note that climbs."""
    t = _t(0.6); f = 170 + 260 * t + 45 * np.sin(2 * np.pi * 15 * t) * np.exp(-t * 4)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)) * np.exp(-t * 5.5) * np.clip(t / 0.004, 0, 1)


def twinkle():
    """Five music-box notes running up."""
    t = _t(1.1); out = np.zeros(len(t))
    for i, f in enumerate((1047, 1319, 1568, 2093, 2637)):
        a = int(i * 0.075 * SR); q = t[: len(t) - a]
        out[a:] += (np.sin(2 * np.pi * f * q) + 0.3 * np.sin(2 * np.pi * 3.01 * f * q) * np.exp(-q * 20)) * np.exp(-q * 7) * np.clip(q / 0.002, 0, 1)
    return out


def ring():
    """Soft old telephone: two quick trills."""
    t = _t(0.75); on = ((t < 0.3) | ((t > 0.4) & (t < 0.7))).astype(float)
    on = np.convolve(on, np.ones(300) / 300, mode="same")
    return on * (np.sin(2 * np.pi * 880 * t) + np.sin(2 * np.pi * 1109 * t)) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 22 * t)))


def zap():
    """Neon tube switching on: a buzzy flicker that settles."""
    t = _t(0.5); on = np.where(t < 0.05, 1, np.where(t < 0.09, 0, np.where(t < 0.15, 1, np.where(t < 0.18, 0, 1))))
    on = np.convolve(on, np.ones(120) / 120, mode="same")
    return on * np.tanh(3 * np.sin(2 * np.pi * 120 * t) + 1.2 * np.sin(2 * np.pi * 1440 * t)) * np.exp(-t * 7) + 0.3 * _noise(len(t), 3000, 9000) * np.exp(-t * 30)


def heartbeat():
    """Lub-dub."""
    t = _t(0.55)
    def b(at, f):
        q = np.clip(t - at, 0, None)
        return (t >= at) * np.sin(2 * np.pi * (f * q + 1.4 * (1 - np.exp(-q * 40)))) * np.exp(-q * 17)
    return b(0, 58) + 0.75 * b(0.2, 70)


def crack():
    """Dry snap: three sharp clicks."""
    t = _t(0.3); out = np.zeros(len(t))
    for a0, v in ((0, 1), (0.045, 0.6), (0.11, 0.8)):
        q = np.clip(t - a0, 0, None)
        out += v * (t >= a0) * np.exp(-q * 90) * (_noise(len(t), 900, 6000) + 0.6 * np.sin(2 * np.pi * 700 * q))
    return out


SFX = {f.__name__: f for f in (whoosh, pop, boom, ding, riser, sizzle, thud, tick, splash, bubbles, blip, coin, whale, gulp, boing, twinkle, ring, zap, heartbeat, crack)}


def track(lines, total, path, cue):
    """Mix every line's sfx into one wav. Returns False when the video uses none."""
    out = np.zeros(int(total * SR) + SR * 2, dtype=np.float32)
    n = 0
    for ln in lines:
        for item in ln.get("sfx", []):
            name, at, shift = item[0], item[1], (item[2] if len(item) > 2 else 0.0)
            sec = at if isinstance(at, (int, float)) else cue(ln, at) * ln["_d"]
            a = max(0, int((ln["_start"] + sec + shift) * SR))
            x = SFX[name]().astype(np.float32)
            x = x / max(1e-6, np.abs(x).max())
            x = x[: max(0, len(out) - a)]
            out[a:a + len(x)] += x
            n += 1
    if not n:
        return False
    out = np.tanh(out[: int(total * SR)] * 0.8)
    with wave.open(str(path), "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((out * 32767).astype(np.int16).tobytes())
    return True
