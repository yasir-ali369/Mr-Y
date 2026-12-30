# MR Y — daily YouTube Shorts (owner rules 2026-12-30, PERMANENT)

The owner (Yasir) asked for the **same automation as the Infinite Uplift daily shorts**, for MR Y:
curious "What if this happened / what if you did that" Shorts, **all MR Y rules the same**, one Short goes
**live every day at 6:00 PM Pakistan time (18:00 Asia/Karachi)**, uploaded through **vidIQ**.
MR Y runs from the owner's **second Claude account** (its own vidIQ account with only the MR Y channel), because
the first Claude account's vidIQ is used by Infinite Uplift. NEVER upload an MR Y Short to any other channel.

## Rules for every Short
1. **Topic**: a curious What-If that is fun in under a minute ("What if you jumped into a hole through the Earth?",
   "What if you sneezed in space?"). Space / human body / Earth / everyday science first. US audience. Claude
   chooses: own idea or a current US trend (vidIQ trending/outliers, few credits). **Never repeat** a topic or
   script — check the table below, `VIDEOS.md` and every `shorts/*/video.json`.
2. **Length 35-55 s** (preqa fails above 59 s). 8-11 lines, short punchy sentences, numbers written as words.
3. **Hook = line 1, interactive, with a question**: talk to "you" as an adventure ("Let's go on an adventure. You
   jump into... What happens?"). No greeting, no intro.
4. **End** = one line with a comment question + subscribe ("Would you do it? Tell me in the comments, and subscribe
   for more!").
5. **Facts**: research on the web; every number from a source; sources ONLY in video.json (never in the description).
6. **Look**: every Short has its **own new animation style and colours that fit its script** (see "Looks used" —
   never reuse one), detailed characters, ordinary people for Earth/body topics (astronaut only in space topics).
   Animation acts out every sentence and moves every second with the narration (`cue(line, "word")`).
7. **Sound**: Andrew voice (`edge:en-US-AndrewNeural`), music mood that fits the Short (`danger`, `mystery`,
   `calm`, `space`, `earth`, `body`, or add a new mood in `render.music()`); no subtitles in the video; Y-in-circle
   watermark (automatic).
8. **YouTube text** (video.json `youtube`): title = curiosity title + `#whatif` at the end (NEVER `#shorts`);
   short description (2-3 sentences + comment question); tags; `hashtags` = 3 topic hashtags (publish.py adds
   `#WhatIf #MRY` at the end automatically).
9. **Upload settings**: MR Y channel only · public at **18:00 Asia/Karachi** on its date · category Science &
   Technology (28) · language English (US) · not made for kids · altered/synthetic content: **No** (clearly cartoon
   drawings) · no paid promotion.
10. **Schedule**: always keep **4 days of Shorts scheduled ahead**; when 3 or fewer are waiting, make new ones
    (at most 2 per run — quality first). Never upload the same Short twice. Don't message the owner for each Short —
    only in an emergency. A used-up usage limit is no emergency: the next run continues.
11. **Weekly report** every Wednesday in Roman Urdu (views, what worked, weak point, what changes next).

## How a Short is made (step by step)
1. Pick the topic (rule 1) and research it. Next free number: `shorts/NNN-slug/`.
2. New scene file `studio/shorts/shNNN_slug.py` (copy the structure of `sh001_hole.py`, but a NEW look):
   scenes named `shN_*` + `thumb_shN` cover. Canvas is vertical 1080x1920 automatically for `shorts/` folders.
   Keep the top-left corner (watermark) clear.
3. `shorts/NNN-slug/video.json` with `"format": "short"`, lines, voice, music, sources, thumbnail, youtube.
4. `python tools/preqa.py shorts/NNN-slug` -> 0 PROBLEM; LOOK at every `out/qa/sheet_NN.png` and fix overlaps,
   empty or dark frames, things too small for a phone. Delete `out/` before committing.
5. Commit + push to `main` -> Action **Render video** makes voice + video -> Release `NNN-slug`
   (`https://github.com/yasir-ali369/Mr-Y/releases/download/NNN-slug/NNN-slug.mp4`) and the record on branch `videos`.
   Check its `===== VIDEO QA =====` (0 problems, -14 LUFS) and a few frames of the mp4.
6. Upload with vidIQ: `vidiq_video_upload` with that Release mp4 URL -> YouTube post on the MR Y channel scheduled
   for 18:00 Asia/Karachi on the next free date, settings of rule 9, title/description from the Release `youtube.md`
   (first title). Confirm on YouTube that it is scheduled for the right time.
7. Add `{"slug", "date", "youtube_id", "title"}` to `shorts/uploads.json`, a row to "Looks used", commit + push.

## Looks used (never repeat)
| Short | Topic | Look | Music | Date live |
|---|---|---|---|---|
| 001-hole-through-earth | Jump into a hole through the Earth | pop-comic halftone (cream newsprint, black outlines, red/yellow/teal) | danger | (not uploaded yet) |
