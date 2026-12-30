"""Solid QA BEFORE render (channel rule). python tools/preqa.py videos/NNN-slug
Checks: every line has an existing, UNIQUE scene (also not used by an earlier video), hook = questions in the
first lines, sources present, YouTube text present, sentences easy for the voice, length, then draws every line
at 3 moments: blank frames / no animation (frames identical) are PROBLEMS. Contact sheets -> out/qa/."""
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from studio import draw as D  # noqa: E402
from studio import render as R  # noqa: E402
from studio.scenes import SCENES  # noqa: E402

vdir = Path(sys.argv[1])
video = json.loads((vdir / "video.json").read_text(encoding="utf-8"))
lines = video["lines"]
P, Wn = [], []
names = [ln["scene"] for ln in lines]
for i, n in enumerate(names):
    if n not in SCENES:
        P.append(f"line {i}: unknown scene {n}")
dups = {n for n in names if names.count(n) > 1}
if dups:
    P.append(f"scene used twice in this video: {sorted(dups)}")
for other in sorted(vdir.parent.glob("*/video.json")):
    if other.parent == vdir or other.parent.name.startswith("000-"):
        continue
    used = {ln["scene"] for ln in json.loads(other.read_text())["lines"]}
    if used & set(names):
        P.append(f"scenes already used in {other.parent.name}: {sorted(used & set(names))}")
if "?" not in " ".join(ln["say"] for ln in lines[:4]):
    P.append("hook (first 4 lines) has no question")
if not video.get("sources"):
    P.append("no sources")
yt = video.get("youtube", {})
if len(yt.get("titles", [])) < 3 or not yt.get("description") or not yt.get("tags"):
    P.append("youtube titles/description/tags missing")
if not any("comment" in ln["say"].lower() for ln in lines[-3:]):
    P.append("no comment question at the end")
if not any("subscribe" in ln["say"].lower() for ln in lines[-2:]):
    P.append("no subscribe ask at the end")
for i, ln in enumerate(lines):
    for s in re.split(r"(?<=[.?!])\s+", ln["say"]):
        if len(s.split()) > 30:
            Wn.append(f"line {i}: long sentence ({len(s.split())} words) - split it for a natural voice")
    if re.search(r"\d", ln["say"]):
        Wn.append(f"line {i}: digits in narration - write numbers as words")
total = R.build_timeline(vdir, video)
if D.SHORT:
    if total > 59:
        P.append(f"a Short must stay under 59 s (now {total:.0f} s) - cut words")
    elif total < 25:
        Wn.append(f"very short Short: {total:.0f} s")
elif total < 6 * 60:
    Wn.append(f"short for a long video: {total / 60:.1f} min")
if D.SHORT:                                             # extra rules for Shorts (docs/SHORTS_RULES.md)
    if "?" not in lines[0]["say"]:
        P.append("line 0 must be a question hook")
    for tt in yt.get("titles", []):
        if not tt.endswith("#whatif") or "#shorts" in tt.lower() or len(tt) > 100:
            P.append(f"title must end with #whatif, no #shorts, max 100 characters: {tt}")
    if len(yt.get("hashtags", [])) != 3:
        P.append("exactly 3 topic hashtags needed")
    if "http" in yt.get("description", "") or "source" in yt.get("description", "").lower():
        P.append("no sources or links in the description")
    if video.get("music") not in R.MOODS:
        P.append(f"unknown music mood {video.get('music')}")
    from studio.sfx import SFX
    if sum(len(ln.get("sfx", [])) for ln in lines) < len(lines):
        P.append("too few sound effects (at least one per line on average)")
    for i, ln in enumerate(lines):
        for it in ln.get("sfx", []):
            if it[0] not in SFX:
                P.append(f"line {i}: unknown sound {it[0]}")
            if isinstance(it[1], str) and it[1].lower() not in ln["say"].lower():
                P.append(f"line {i}: sfx word '{it[1]}' is not spoken in this line")
    # words the scene waits for must really be spoken, otherwise the animation lands at a guessed moment
    import inspect
    for i, ln in enumerate(lines):
        if ln["scene"] in SCENES:
            for w in re.findall(r'cue\w*\(line, "([^"]+)"', inspect.getsource(SCENES[ln["scene"]])):
                if w.lower() not in ln["say"].lower():
                    P.append(f"line {i} ({ln['scene']}): waits for the word '{w}' but it is not in the sentence")
# draw every line at 3 moments
D.set_theme(video.get("theme", "space"))
field = D.make_starfield(seed=sum(map(ord, vdir.name)))
qa = vdir / "out" / "qa"
qa.mkdir(parents=True, exist_ok=True)
cap = []
thumbs = []
for i, ln in enumerate(lines):
    fr = []
    for k in (0.15, 0.55, 0.92):
        T = ln["_start"] + ln["_d"] * k
        fr.append(R.frame_at(T, lines, field, 0.25, cap))
    a, b, c = [f.astype(np.int16) for f in fr]
    if np.abs(a - c).mean() < 0.8 and np.abs(a - b).mean() < 0.8:
        P.append(f"line {i} ({ln['scene']}): no visible animation")
    import cairocffi as cairo
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, fr[0].shape[1], fr[0].shape[0])
    cc = cairo.Context(surf); cc.scale(0.25, 0.25); D.paint_background(cc, field, ln["_start"] + ln["_d"] * 0.15); D.watermark(cc)
    surf.flush()
    bg = np.ndarray((surf.get_height(), surf.get_stride() // 4, 4), np.uint8, surf.get_data())[:, :surf.get_width(), [2, 1, 0]]
    diff = np.abs(fr[0].astype(np.int16) - bg.astype(np.int16)).max(axis=2)
    if (diff > 25).mean() < 0.004:
        P.append(f"line {i} ({ln['scene']}): starts blank (only background at 15%)")
    f0 = R.frame_at(ln["_start"] + ln["_d"] * 0.04, lines, field, 0.25, cap).astype(np.int16)
    surf.flush()
    if (np.abs(f0 - bg.astype(np.int16)).max(axis=2) > 25).mean() < 0.004:
        P.append(f"line {i} ({ln['scene']}): nearly empty in its first moment (4%) - show something from the start")
    for fr_ in fr:
        lum = (0.2126 * fr_[..., 0] + 0.7152 * fr_[..., 1] + 0.0722 * fr_[..., 2]) / 255
        if (lum < 0.05).mean() > 0.95:
            P.append(f"line {i} ({ln['scene']}): frame too dark (would count as a black frame) - brighten the background")
            break
    thumbs.append(fr)
if D.SHORT:                                             # every half second: does the picture move? is all text readable?
    seen, prev, T = set(), None, lines[0]["_start"]
    while T < lines[-1]["_start"] + lines[-1]["_d"]:
        i = max(k for k, ln in enumerate(lines) if ln["_start"] <= T)
        cut = i + 1 < len(lines) and T > lines[i + 1]["_start"] - R.XF
        D.TEXT_LOG = []
        f = R.frame_at(T, lines, field, 0.25, cap).astype(np.int16)
        tx, D.TEXT_LOG = D.TEXT_LOG, None
        if prev is not None and np.abs(f - prev).mean() < 0.6:
            P.append(f"{T:.1f} s ({lines[i]['scene']}): picture almost stands still")
        prev = f
        for a, t1 in enumerate([] if cut else tx):
            s, x0, y0, x1, y1 = t1
            if x0 < 20 or x1 > D.W - 20 or y0 < 120 or y1 > 1560:
                seen.add(f"{lines[i]['scene']}: text '{s}' is cut off or under YouTube's buttons (keep x 20-{D.W - 20}, y 120-1560)")
            for s2, a0, b0, a1, b1 in tx[a + 1:]:
                if min(x1, a1) - max(x0, a0) > 8 and min(y1, b1) - max(y0, b0) > 8:
                    seen.add(f"{lines[i]['scene']}: text '{s}' overlaps '{s2}'")
        T += 0.5
    P += sorted(seen)
per = 4 if D.SHORT else 8
for s in range(0, len(thumbs), per):
    rows = thumbs[s:s + per]
    th_, tw_ = rows[0][0].shape[:2]
    sheet = Image.new("RGB", (tw_ * 3, th_ * len(rows)))
    for r, fr in enumerate(rows):
        for c, f in enumerate(fr):
            sheet.paste(Image.fromarray(f), (c * tw_, r * th_))
    sheet.save(qa / f"sheet_{s // per:02d}.png")
if D.MISSING:
    P.append(f"characters the font cannot draw (would show as boxes): {''.join(sorted(D.MISSING))}")
print(f"== PRE-RENDER QA {vdir.name}: {len(lines)} lines, ~{total / 60:.1f} min, {len(P)} problems, {len(Wn)} warnings")
for p in P:
    print("  PROBLEM:", p)
for w in Wn:
    print("  warn:", w)
print("  contact sheets:", qa)
sys.exit(1 if P else 0)
