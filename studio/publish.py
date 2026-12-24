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
    th = video.get("thumbnail", {})
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1280, 720)
    ctx = cairo.Context(surf)
    ctx.scale(1280 / D.W, 720 / D.H)
    D.paint_background(ctx, field, 3.0)
    SCENES[th.get("scene", "thumb_default")](ctx, th)
    surf.flush()
    a = np.ndarray((720, surf.get_stride() // 4, 4), np.uint8, surf.get_data())[:, :1280]
    from PIL import Image
    Image.fromarray(a[:, :, [2, 1, 0]].copy()).save(vdir / "out" / "thumbnail.jpg", quality=94)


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
    desc += "\n\nChapters:\n" + "\n".join(f"{ts(t)} {c}" for t, c in chaps)
    if video.get("sources"):
        desc += "\n\nSources:\n" + "\n".join(f"- {s}" for s in video["sources"])
    desc += "\n\n" + " ".join(yt.get("hashtags", []))
    md = ["# YouTube upload — " + video["title"], "", "## Titles (pick one)"]
    for t in titles:
        md += ["```", t, "```"]
    md += ["", "## Description", "```", desc.strip(), "```", "", "## Tags", "```", ", ".join(yt.get("tags", [])), "```",
           "", "## Settings", "```", yt.get("settings", "Audience: not made for kids • Category: Science & Technology • "
                                            "Language: English (United States) • Upload thumbnail.jpg • Add subtitles.srt"), "```",
           "", f"Video length: {ts(total)}"]
    (out / "youtube.md").write_text("\n".join(md), encoding="utf-8")


def video_qa(mp4, total, lines):
    probs = []
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mp4), "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    lufs = next((float(x.split()[1]) for x in r.splitlines() if x.strip().startswith("I:")), None)
    if lufs is None or abs(lufs + 14) > 1.5:
        probs.append(f"loudness {lufs} LUFS (target -14)")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mp4), "-vf", "blackdetect=d=0.5:pix_th=0.05", "-an",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    if "black_start" in r:
        probs.append("black frames found")
    missing = [i for i, ln in enumerate(lines) if "_wav" not in ln]
    if missing:
        probs.append(f"lines without voice: {missing}")
    print("===== VIDEO QA =====")
    print(f"length {ts(total)}, lines {len(lines)}, loudness {lufs} LUFS, problems {len(probs)}")
    for p in probs:
        print("PROBLEM:", p)
    print("===== END QA =====")
