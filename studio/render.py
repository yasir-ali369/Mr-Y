"""MR Y renderer: video.json -> timeline (one scene per narration line) -> cairo frames -> mp4 with voice,
original music + sound effects, thumbnail and upload notes.

python -m studio.render videos/000-demo-black-hole            # full render (voice wavs if present)
STUDIO_PREVIEW=1 python -m studio.render videos/...           # 0.5 scale, quick look
python -m studio.render videos/... --frames 3,12,30           # just save a few frames (seconds) as PNG
"""
import json
import os
import subprocess
import sys
import wave
from pathlib import Path

import cairocffi as cairo
import numpy as np

from . import draw as D
from . import sfx
from .scenes import SCENES, cue

FPS = 24
XF = 0.22 if D.SHORT else 0.35          # crossfade between lines (s)


def wav_len(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


def build_timeline(vdir, video):
    lines = video["lines"]
    t = 0.3 if D.SHORT else 0.6        # a breath of picture before the first word
    for i, ln in enumerate(lines):
        wavp = vdir / "voice" / f"{i:03d}.wav"
        if wavp.exists():
            d = wav_len(wavp)
            ln["_wav"] = str(wavp)
            wj = vdir / "voice" / f"{i:03d}.words.json"
            if wj.exists():
                ln["_words"] = json.loads(wj.read_text())
        else:
            d = len(ln["say"].split()) / 2.55 + 0.3       # estimate (silent preview)
        ln["_start"], ln["_voice"] = t, d
        ln["_d"] = d + ln.get("pause", 0.22 if D.SHORT else 0.45)
        t += ln["_d"]
    return t + (0.8 if D.SHORT else 1.2)


SHOW_CAPTIONS = False   # subtitles stay only in subtitles.srt (optional upload)


def caption_chunks(say, start, dur, wt=None):
    words = say.split()
    if wt and len(wt) == len(words):
        times = [start + w[1] for w in wt]
    else:
        weights = [len(w) + 2 for w in words]
        tot = sum(weights)
        times, acc = [], 0
        for wgt in weights:
            times.append(start + dur * acc / tot)
            acc += wgt
        if wt:                                   # different tokenisation: map by order of appearance
            j = 0
            for i, w in enumerate(words):
                key = w.strip(".,?!:;\"'").lower()
                for k in range(j, len(wt)):
                    if wt[k][0].lower().strip(".,?!:;\"'") == key:
                        times[i] = start + wt[k][1]
                        j = k + 1
                        break
    chunks, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        if len(cur) >= 6 or w.endswith((".", "?", "!", ",")) and len(cur) >= 3:
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    return words, times, chunks


MOODS = ("space", "earth", "body", "danger", "mystery", "calm", "adventure", "arcade", "taiko", "lullaby", "synthwave")


def music(total, path, seed=1, bpm=96, mood="space", drop=0.0):
    """Original CURIOUS score (owner rule 2026-12-24: curious background music in every video, all the way through):
    a soft plucked arpeggio (marimba-like) over a warm pad and sub, playful-mysterious chords.
    The seed (video slug) changes key, chord order and rhythm, so every video gets its own track."""
    sr = 44100
    n = int(total * sr)
    t = np.arange(n) / sr
    rng = np.random.default_rng(seed)
    key = 220.0 * 2 ** (rng.integers(-3, 4) / 12)
    prog = [[0, 3, 7, 10], [-4, 0, 3, 7], [-7, -3, 0, 5], [-2, 2, 5, 9]]   # i7 - VI - iv(add) - VII: curious
    if mood == "earth":                                   # warmer, open, major-ish wonder
        prog = [[0, 4, 7, 11], [5, 9, 12, 16], [-3, 0, 4, 7], [7, 11, 14, 17]]
        bpm = 100
    elif mood == "body":                                  # light, playful, pulse-like
        prog = [[0, 4, 7, 9], [-3, 0, 4, 7], [5, 9, 12, 14], [7, 11, 14, 16]]
        bpm = 108
    elif mood == "danger":                                # disasters (volcano, asteroid, tsunami): dark, tense, driving
        prog = [[0, 3, 7, 12], [1, 5, 8, 13], [-2, 3, 7, 10], [0, 3, 6, 12]]
        bpm = 112
        key = 110.0 * 2 ** (rng.integers(-2, 3) / 12)
    elif mood == "mystery":                               # unknowns (deep sea, aliens, time): slow, suspended
        prog = [[0, 2, 7, 10], [-4, -1, 3, 7], [-5, 0, 2, 7], [-2, 2, 5, 10]]
        bpm = 84
    elif mood == "calm":                                  # gentle wonder (sleep, nature): soft and slow
        prog = [[0, 4, 7, 14], [5, 9, 12, 16], [-5, -1, 2, 7], [-3, 0, 4, 11]]
        bpm = 76
    elif mood == "adventure":                             # fast, heroic, fun (falling, flying, racing): full beat
        prog = [[0, 3, 7, 12], [-4, 0, 3, 8], [3, 7, 10, 15], [-2, 2, 5, 10]]
        bpm = 126
    elif mood == "arcade":                                # retro video game: bouncy, bright chip-tune
        prog = [[0, 4, 7, 12], [-3, 0, 4, 9], [5, 9, 12, 17], [7, 11, 14, 19]]
        bpm = 128
    elif mood == "taiko":                                 # old sea legend: plucked strings on a five-note scale + big drums
        prog = [[0, 5, 7, 12], [-4, 0, 3, 8], [0, 7, 8, 12], [-5, 2, 3, 7]]
        bpm = 104
    elif mood == "lullaby":                               # music box over a toy bass: cosy, childlike wonder
        prog = [[0, 4, 7, 12], [-3, 0, 4, 9], [5, 9, 12, 16], [-5, 2, 7, 11]]
        bpm = 112
        key = 261.6 * 2 ** (rng.integers(-2, 3) / 12)
    elif mood == "synthwave":                             # neon night drive: pulsing saw bass, gated snare, minor chords
        prog = [[0, 3, 7, 12], [-4, 0, 3, 8], [-2, 2, 5, 10], [-5, 0, 3, 7]]
        bpm = 110
    beat = 60.0 / bpm
    order = rng.permutation(len(prog)).tolist() if mood not in ("adventure", "arcade") else [0, 1, 2, 3]
    out = np.zeros(n, dtype=np.float32)
    bar = beat * 4
    step = beat / 2                                          # 8th-note plucks
    pattern = [0, 2, 1, 3, 2, 1, 3, 2] if rng.random() < 0.5 else [0, 1, 2, 3, 2, 3, 1, 2]
    pl_len = int(1.2 * sr)
    tt = np.arange(pl_len) / sr
    for k in range(int(total / step) + 1):
        start = k * step
        if start >= total - 1:
            break
        ch = prog[order[int(start // bar) % len(prog)]]
        f = key * 2 ** ((ch[pattern[k % 8]] + 12 * (k % 16 >= 8)) / 12)
        env = np.exp(-tt * 6.5) * np.clip(tt / 0.004, 0, 1)
        tone = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 4 * f * tt) * np.exp(-tt * 18)) * env
        if mood == "arcade":                              # soft square wave instead of the marimba
            tone = np.tanh(2.2 * np.sin(2 * np.pi * f * tt)) * np.exp(-tt * 9) * np.clip(tt / 0.003, 0, 1) * 0.55
        if mood == "taiko":                               # bright string pluck with a tiny bend instead of the marimba
            fb = f * (1 + 0.012 * np.exp(-tt * 30))
            ph = 2 * np.pi * np.cumsum(fb) / sr
            tone = sum(np.sin(h * ph) * np.exp(-tt * (3.5 + 2.2 * h)) / h for h in (1, 2, 3, 4, 5)) * np.clip(tt / 0.002, 0, 1) * 0.8
        if mood == "lullaby":                             # music-box tine: clear bell with a metallic tick
            tone = (np.sin(2 * np.pi * 2 * f * tt) + 0.28 * np.sin(2 * np.pi * 5.4 * f * tt) * np.exp(-tt * 14) + 0.3 * np.sin(2 * np.pi * f * tt)) * np.exp(-tt * 4.2) * np.clip(tt / 0.002, 0, 1)
        if mood == "synthwave":                           # soft detuned saw lead
            tone = sum(np.sin(2 * np.pi * h * f * dt * tt) / h for h in (1, 2, 3, 4) for dt in (0.997, 1.003)) * np.exp(-tt * 7) * np.clip(tt / 0.006, 0, 1) * 0.5
        vel = 0.10 if k % 2 == 0 else 0.07
        a = int(start * sr)
        e = min(n, a + pl_len)
        out[a:e] += (vel * tone[: e - a]).astype(np.float32)
    for b in range(int(total / bar) + 1):                    # pad + sub per bar
        ch = prog[order[b % len(prog)]]
        a, e = int(b * bar * sr), int(min(n, (b + 1) * bar * sr + 0.5 * sr))
        if a >= n:
            break
        tb = t[a:e] - b * bar
        env = np.clip(tb / 0.6, 0, 1) * np.clip((bar + 0.5 - tb) / 0.6, 0, 1)
        for semi in ch[:3]:
            fpad = key / 2 * 2 ** (semi / 12)
            out[a:e] += (0.045 * env * (np.sin(2 * np.pi * fpad * tb) + 0.3 * np.sin(2 * np.pi * 2.005 * fpad * tb))).astype(np.float32)
        out[a:e] += (0.08 * env * np.sin(2 * np.pi * key / 4 * 2 ** (ch[0] / 12) * tb)).astype(np.float32)
    if mood == "danger":                                  # low drum pulse on every beat = tension
        dl = int(0.35 * sr); td = np.arange(dl) / sr
        drum = (np.sin(2 * np.pi * (55 + 60 * np.exp(-td * 30)) * td) * np.exp(-td * 9)).astype(np.float32)
        for k in range(int(total / beat)):
            a = int(k * beat * sr); e = min(n, a + dl)
            out[a:e] += 0.16 * drum[: e - a] * (1.0 if k % 4 == 0 else 0.55)
    if mood == "adventure":                               # drums + driving bass start at `drop` (second line), hook stays light
        def hit(at, x, vol):
            a = int(at * sr); e = min(n, a + len(x))
            if a < n:
                out[a:e] += (vol * x[: e - a]).astype(np.float32)
        tk = np.arange(int(0.28 * sr)) / sr
        kick = np.sin(2 * np.pi * (48 * tk + 3.2 * (1 - np.exp(-tk * 32)))) * np.exp(-tk * 11)
        ns = rng.standard_normal(len(tk))
        snare = (ns - np.convolve(ns, np.ones(12) / 12, mode="same")) * np.exp(-tk * 20) * 0.5 + np.sin(2 * np.pi * 190 * tk) * np.exp(-tk * 26) * 0.5
        hat = np.diff(ns, prepend=0) * np.exp(-tk * 75) * 0.4
        tb8 = np.arange(int(step * sr)) / sr
        for k in range(int(total / step)):
            at = k * step
            if at > total - 1.2:
                break
            if at < drop:
                if k % 4 == 0:
                    hit(at, kick, 0.12)
                continue
            if k % 4 == 0 or k % 16 == 11:
                hit(at, kick, 0.26)
            if k % 8 == 4:
                hit(at, snare, 0.16)
            hit(at, hat, 0.05 if k % 2 else 0.03)
            f = key / 4 * 2 ** (prog[order[int(at // bar) % len(prog)]][0] / 12)
            bass = (np.sin(2 * np.pi * f * tb8) + 0.4 * np.sin(4 * np.pi * f * tb8)) * np.exp(-tb8 * 5) * np.clip(tb8 / 0.005, 0, 1)
            hit(at, bass, 0.15)
    if mood == "arcade":                                  # triangle bass + light noise beat, from the second line on
        tb8 = np.arange(int(step * sr)) / sr
        ns = rng.standard_normal(len(tb8))
        for k in range(int(total / step)):
            at = k * step
            if at > total - 1.2:
                break
            a = int(at * sr); e = min(n, a + len(tb8))
            f = key / 2 * 2 ** (prog[order[int(at // bar) % len(prog)]][0] / 12) * (2 if k % 4 == 3 else 1)
            tri = 2 / np.pi * np.arcsin(np.sin(2 * np.pi * f / 2 * tb8)) * np.exp(-tb8 * 4) * np.clip(tb8 / 0.004, 0, 1)
            out[a:e] += (0.15 * tri[: e - a]).astype(np.float32)
            if at >= drop:
                hit = np.diff(ns, prepend=0) * np.exp(-tb8 * (22 if k % 4 == 2 else 80))
                out[a:e] += ((0.05 if k % 4 == 2 else 0.02) * hit[: e - a]).astype(np.float32)
                if k % 4 == 0:
                    out[a:e] += (0.2 * np.sin(2 * np.pi * (50 * tb8 + 2.6 * (1 - np.exp(-tb8 * 30)))) * np.exp(-tb8 * 12))[: e - a].astype(np.float32)
    if mood == "lullaby":                                 # plucked toy bass on 1 and 3 + a soft shaker, from the second line on
        tb = np.arange(int(0.6 * sr)) / sr
        ns = np.diff(rng.standard_normal(len(tb)), prepend=0)
        for k in range(int(total / step)):
            at = k * step
            if at > total - 1.2 or at < drop:
                continue
            a = int(at * sr); e = min(n, a + len(tb))
            if k % 4 == 0:
                f = key / 2 * 2 ** (prog[order[int(at // bar) % len(prog)]][0 if k % 8 == 0 else 2] / 12)
                f = f / 2 if f > 200 else f
                out[a:e] += (0.15 * (np.sin(2 * np.pi * f * tb) + 0.35 * np.sin(4 * np.pi * f * tb)) * np.exp(-tb * 6) * np.clip(tb / 0.006, 0, 1))[: e - a].astype(np.float32)
            out[a:e] += ((0.022 if k % 2 else 0.010) * ns * np.exp(-tb * 60) * np.clip(tb / 0.008, 0, 1))[: e - a].astype(np.float32)
    if mood == "synthwave":                               # rolling bass from the start, drums from the second line on
        tb = np.arange(int(step * sr)) / sr
        tk = np.arange(int(0.34 * sr)) / sr
        ns = rng.standard_normal(len(tk))
        kick = np.sin(2 * np.pi * (46 * tk + 3.0 * (1 - np.exp(-tk * 30)))) * np.exp(-tk * 10)
        snare = (0.55 * np.diff(ns, prepend=0) * np.where(tk < 0.22, 1, np.exp(-(tk - 0.22) * 90)) * np.exp(-tk * 6) + 0.5 * np.sin(2 * np.pi * 185 * tk) * np.exp(-tk * 22))
        for k in range(int(total / step)):
            at = k * step
            if at > total - 1.2:
                break
            f = key / 4 * 2 ** (prog[order[int(at // bar) % len(prog)]][0] / 12) * (2 if k % 8 == 7 else 1)
            bass = sum(np.sin(2 * np.pi * h * f * tb) / h for h in (1, 2, 3, 4, 5)) * np.exp(-tb * 6) * np.clip(tb / 0.005, 0, 1)
            parts = [(0.12 if at >= drop else 0.07, bass)]
            if at >= drop:
                parts += [(0.25, kick)] if k % 4 == 0 else []
                parts += [(0.13, snare)] if k % 8 == 4 else []
                parts += [(0.03, np.diff(ns, prepend=0) * np.exp(-tk * 80))] if k % 2 else []
            for v, x in parts:
                a = int(at * sr); e = min(n, a + len(x))
                out[a:e] += (v * x[: e - a]).astype(np.float32)
    if mood == "taiko":                                   # don - don - doko - don, starts at `drop`
        dl = int(0.5 * sr); td = np.arange(dl) / sr
        nz = np.convolve(rng.standard_normal(dl), np.ones(20) / 20, mode="same")
        for k in range(int(total / step)):
            v = {0: 1.0, 3: 0.55, 4: 0.8, 6: 0.45, 7: 0.45}.get(k % 8, 0)
            at = k * step
            if not v or at > total - 1.2 or (at < drop and k % 8):
                continue
            f0 = 62 if k % 8 in (0, 4) else 88
            x = np.sin(2 * np.pi * (f0 * td + 2.4 * (1 - np.exp(-td * 28)))) * np.exp(-td * 8) + 0.6 * nz * np.exp(-td * 45)
            a = int(at * sr); e = min(n, a + dl)
            out[a:e] += (0.24 * v * x[: e - a]).astype(np.float32)
    if mood == "space":                                   # airy high shimmer = cosmic feel
        sh = rng.standard_normal(n).astype(np.float32)
        sh = np.convolve(sh, np.ones(8) / 8, mode="same")
        out += (0.012 * sh * (0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * t))).astype(np.float32)
    out /= max(1e-6, np.abs(out).max()) / 0.5
    out *= (np.clip(t / 2, 0, 1) * np.clip((total - t) / 2.5, 0, 1)).astype(np.float32)
    with wave.open(str(path), "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((out * 32767).astype(np.int16).tobytes())


def voice_track(lines, total, path):
    sr = 44100
    out = np.zeros(int(total * sr) + sr, dtype=np.float32)
    have = False
    for ln in lines:
        if "_wav" not in ln:
            continue
        with wave.open(ln["_wav"]) as w:
            assert w.getframerate() == sr and w.getnchannels() == 1, "voice wavs must be 44.1k mono"
            x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32767
        a = int(ln["_start"] * sr)
        out[a:a + len(x)] += x[: len(out) - a]
        have = True
    if have:
        with wave.open(str(path), "w") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
    return have


def to_rgb(surf):
    surf.flush()
    a = np.ndarray((surf.get_height(), surf.get_stride() // 4, 4), np.uint8, surf.get_data())[:, :surf.get_width()]
    return a[:, :, [2, 1, 0]].copy()      # BGRA -> RGB


def frame_at(T, lines, field, scale, cap):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(D.W * scale), int(D.H * scale))
    ctx = cairo.Context(surf)
    ctx.scale(scale, scale)
    D.paint_background(ctx, field, T)
    # which line(s)
    idx = 0
    for i, ln in enumerate(lines):
        if T >= ln["_start"] - (0.6 if i == 0 else 0):
            idx = i
    def draw_line(i, alpha):
        ln = lines[i]
        lt = max(0.0, T - ln["_start"])
        u = min(1.0, lt / ln["_d"])
        ctx.push_group()
        SCENES[ln["scene"]](ctx, u, lt, ln)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(alpha)
    nxt = idx + 1
    if nxt < len(lines) and T > lines[nxt]["_start"] - XF:
        k = (T - (lines[nxt]["_start"] - XF)) / XF
        if not D.SHORT:
            draw_line(idx, 1 - k)
        # next line drawn at u=0 during the crossfade
        ln = lines[nxt]
        if D.SHORT:                                   # Shorts: clean fast panel wipe (a crossfade looks muddy on a phone)
            e = k * k * (3 - 2 * k)
            dx, dy = ((0, 1), (1, 0), (0, -1), (-1, 0))[nxt % 4]
            draw_line(idx, 1.0)
            ctx.save()
            ctx.translate(dx * (1 - e) * D.W, dy * (1 - e) * D.H)
            ctx.rectangle(0, 0, D.W, D.H)
            ctx.clip()
            SCENES[ln["scene"]](ctx, 0.0, 0.0, ln)
            ctx.restore()
            D.watermark(ctx)
            return to_rgb(surf)
        ctx.push_group()
        SCENES[ln["scene"]](ctx, 0.0, 0.0, ln)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(k)
    else:
        draw_line(idx, 1.0)
    D.watermark(ctx)
    mid = getattr(frame_at, "mid", None)               # mid-video subscribe popup, bottom-right (channel rule)
    if mid and mid <= T <= mid + 4.5:
        ctx.save()
        ctx.translate(D.W - 260, D.H - 330)
        ctx.scale(0.62, 0.62)
        D.subscribe_button(ctx, 0, 0, (T - mid) / 4.5)
        ctx.restore()
    # captions
    for words, times, chunks, end in (cap if SHOW_CAPTIONS else []):   # owner rule 2026-12-28: no subtitles in the video
        if times[0] - 0.05 <= T <= end:
            active = max(i for i, tm in enumerate(times) if tm <= T + 0.02) if T >= times[0] else 0
            ch = next(c for c in chunks if active in c)
            D.caption(ctx, [words[i] for i in ch], ch.index(active))
            break
    return to_rgb(surf)


def main():
    vdir = Path(sys.argv[1])
    video = json.loads((vdir / "video.json").read_text(encoding="utf-8"))
    lines = video["lines"]
    for ln in lines:
        assert ln["scene"] in SCENES, f"unknown scene {ln['scene']}"
    total = build_timeline(vdir, video)
    cap = [caption_chunks(ln["say"], ln["_start"], ln["_voice"], ln.get("_words")) + (ln["_start"] + ln["_voice"] + 0.25,)
           for ln in lines]
    D.set_theme(video.get("theme", "space"))
    field = D.make_starfield(seed=sum(map(ord, vdir.name)))
    # mid-video subscribe: at the line boundary closest to the middle
    mids = [ln["_start"] for ln in lines]
    frame_at.mid = min(mids, key=lambda x: abs(x - total / 2)) + 0.8 if len(lines) > 6 and not D.SHORT else None
    preview = os.environ.get("STUDIO_PREVIEW") == "1"
    scale = 0.5 if preview else 1.0
    out = vdir / "out"
    out.mkdir(exist_ok=True)
    if "--frames" in sys.argv:
        secs = [float(x) for x in sys.argv[sys.argv.index("--frames") + 1].split(",")]
        from PIL import Image
        for s in secs:
            Image.fromarray(frame_at(s, lines, field, scale, cap)).save(out / f"frame_{s:05.1f}.png")
        print("frames ->", out)
        return
    print(f"{vdir.name}: {len(lines)} lines, {total:.1f}s")
    mpath, vpath = out / "music.wav", out / "voice.wav"
    music(total, mpath, seed=sum(map(ord, vdir.name)), mood=video.get("music", "space"),
          drop=lines[1]["_start"] if len(lines) > 1 else 0.0)
    has_voice = voice_track(lines, total, vpath)
    spath = out / "sfx.wav"
    has_sfx = sfx.track(lines, total, spath, cue)
    if has_sfx:                                          # effects ride on the music stem, so both duck under the voice
        mixed = out / "bed.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mpath), "-i", str(spath), "-filter_complex",
                        "[0:a][1:a]amix=inputs=2:normalize=0:weights=1 0.55,alimiter=limit=0.95", str(mixed)], check=True)
        mpath = mixed
    w, h = int(D.W * scale), int(D.H * scale)
    silent = out / "silent.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                          "-preset", "veryfast" if preview else "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                          str(silent)], stdin=subprocess.PIPE)
    nfr = int(total * FPS)
    for f in range(nfr):
        p.stdin.write(frame_at(f / FPS, lines, field, scale, cap).tobytes())
        if f % (FPS * 10) == 0:
            print(f"  {f / FPS:5.1f}s / {total:.1f}s", flush=True)
    p.stdin.close()
    if p.wait():
        sys.exit("ffmpeg could not encode the picture")
    final = out / f"{vdir.name}.mp4"
    if has_voice:
        flt = ("[1:a]volume=0.42[m];[2:a]asplit[v1][v2];[m][v1]sidechaincompress=threshold=0.06:ratio=1.8:release=500[md];"
               "[md][v2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9[a]")
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", str(mpath), "-i", str(vpath),
               "-filter_complex", flt, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
               "-t", f"{total:.3f}", str(final)]             # sound ends exactly with the picture
    else:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", str(mpath), "-map", "0:v", "-map", "1:a",
               "-af", "volume=0.5", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(final)]
    subprocess.run(cmd, check=True)
    silent.unlink()
    from .publish import write_extras, video_qa
    write_extras(vdir, video, lines, total, field)
    print("done ->", final, "(voice)" if has_voice else "(no voice: preview)")
    if has_voice:
        if video_qa(final, total, lines, out):
            sys.exit(1)                                  # a video with problems is never published


if __name__ == "__main__":
    main()
