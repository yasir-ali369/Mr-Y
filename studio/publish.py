"""Outputs next to the mp4: thumbnail.jpg, subtitles.srt, youtube.md (US-English SEO titles, description with real
chapter timestamps, tags, settings) + the post-render VIDEO QA block."""
import json
import subprocess

import cairocffi as cairo
import numpy as np

from . import draw as D
from .scenes import SCENES


def ts(sec, srt=False):
    sec = max(0.0, sec)
    h, m, s = int(sec // 3600), int(sec % 3600 // 60), sec % 60
    if srt:
        return f"{h:02d}:{m:02d}:{int(s):02d},{int((s % 1) * 1000):03d}"
    return f"{h}:{m:02d}:{int(s):02d}" if h else f"{m}:{int(s):02d}"


def thumbnail(vdir, video, field):
    """High quality: drawn at 3840x2160, scaled down to 1920x1080 (16:9, under YouTube's 2 MB).
    "thumbnail": {"scene": ..., "alts": [...]} -> thumbnail.jpg, thumbnail_2.jpg, ..."""
    from PIL import Image
    th = video.get("thumbnail", {})
    names = [th.get("scene", "thumb_default")] + list(th.get("alts", []))
    SW, SH = (2160, 3840) if D.SHORT else (3840, 2160)
    for k, name in enumerate(names):
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, SW, SH)
        ctx = cairo.Context(surf)
        ctx.scale(SW / D.W, SH / D.H)
        D.paint_background(ctx, field, 3.0)
        SCENES[name](ctx, th)
        surf.flush()
        a = np.ndarray((SH, surf.get_stride() // 4, 4), np.uint8, surf.get_data())[:, :SW]
        im = Image.fromarray(a[:, :, [2, 1, 0]].copy()).resize((SW // 2, SH // 2), Image.LANCZOS)
        im.save(vdir / "out" / ("thumbnail.jpg" if k == 0 else f"thumbnail_{k + 1}.jpg"), quality=93)


def write_extras(vdir, video, lines, total, field):
    out = vdir / "out"
    thumbnail(vdir, video, field)
    # subtitles
    srt, n = [], 1
    for ln in lines:
        srt.append(f"{n}\n{ts(ln['_start'], True)} --> {ts(ln['_start'] + ln['_voice'], True)}\n{ln['say']}\n")
        n += 1
    (out / "subtitles.srt").write_text("\n".join(srt), encoding="utf-8")
    # chapters from lines that start a chapter
    chaps = [(0.0, lines[0].get("chapter", "Intro"))]
    for ln in lines[1:]:
        if ln.get("chapter"):
            chaps.append((ln["_start"], ln["chapter"]))
    yt = video.get("youtube", {})
    titles = yt.get("titles", [video["title"]])
    desc = yt.get("description", "").strip()
    if not D.SHORT:                       # a Short has no chapters
        desc += "\n\nChapters:\n" + "\n".join(f"{ts(t)} {c}" for t, c in chaps)
    # owner rule 2026-12-24: NO sources in the YouTube description (sources stay only in video.json)
    # owner rule 2026-12-28: 5 hashtags = first 3 relevant to this video's topic, last 2 always #WhatIf #MRY
    tags = [h for h in yt.get("hashtags", []) if h.lower() not in ("#whatif", "#mry")][:3]
    desc += "\n\n" + " ".join(tags + ["#WhatIf", "#MRY"])
    md = ["# YouTube upload — " + video["title"], "", "## Titles (pick one)"]
    for t in titles:
        md += ["```", t, "```"]
    md += ["", "## Description", "```", desc.strip(), "```", "", "## Tags", "```", ", ".join(yt.get("tags", [])), "```",
           "", "## Settings", "```", yt.get("settings", "Audience: not made for kids • Category: Science & Technology • "
                                            "Language: English (United States) • Upload thumbnail.jpg • Add subtitles.srt"), "```",
           "", f"Video length: {ts(total)}"]
    (out / "youtube.md").write_text("\n".join(md), encoding="utf-8")


def video_qa(mp4, total, lines, out=None):
    """QA of the finished mp4. Returns the problems; render.py stops (nothing is published) when there are any."""
    probs = []

    def ff(*a):
        return subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mp4), *a, "-f", "null", "-"], capture_output=True, text=True).stderr

    lufs = next((float(x.split()[1]) for x in ff("-af", "ebur128=framelog=quiet").splitlines() if x.strip().startswith("I:")), None)
    if lufs is None or abs(lufs + 14) > 1.5:
        probs.append(f"loudness {lufs} LUFS (target -14)")
    if "black_start" in ff("-vf", "blackdetect=d=0.5:pix_th=0.05", "-an"):
        probs.append("black frames found")
    missing = [i for i, ln in enumerate(lines) if "_wav" not in ln]
    if missing:
        probs.append(f"lines without voice: {missing}")
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(mp4)],
                                     capture_output=True, text=True).stdout)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    if (v["width"], v["height"]) != (D.W, D.H):
        probs.append(f"size {v['width']}x{v['height']}, must be {D.W}x{D.H}")
    dur = float(info["format"]["duration"])
    if abs(dur - total) > 0.7:
        probs.append(f"file is {dur:.1f} s but the story is {total:.1f} s")
    if D.SHORT:
        if dur > 59:
            probs.append(f"Short is {dur:.1f} s with the real voice (max 59)")
        for x in ff("-vf", "freezedetect=n=0.0005:d=0.9", "-an").splitlines():
            if "freeze_start" in x and float(x.split()[-1]) < total - 1.2:
                probs.append(f"picture stands still at {float(x.split()[-1]):.1f} s")
    if D.SHORT and out:                         # one picture per second of the REAL video, to look at before uploading
        rows = -(-int(dur) // 10)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp4), "-vf", f"fps=1,scale=216:-1,tile=10x{rows}",
                        "-frames:v", "1", "-q:v", "4", str(out / "qa_sheet.jpg")], check=True)
    print("===== VIDEO QA =====")
    print(f"length {ts(total)}, lines {len(lines)}, loudness {lufs} LUFS, problems {len(probs)}")
    for p in probs:
        print("PROBLEM:", p)
    print("===== END QA =====", flush=True)
    return probs
