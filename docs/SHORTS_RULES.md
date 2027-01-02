# MR Y — daily YouTube Shorts (owner rules 2026-12-30, PERMANENT)

The owner (Yasir) asked for the **same automation as the Infinite Uplift daily shorts**, for MR Y:
curious "What if this happened / what if you did that" Shorts, **all MR Y rules the same**, one Short goes
**live every day at 6:00 PM Pakistan time (18:00 Asia/Karachi)**, uploaded through **vidIQ**.
The automation runs from the Claude account where the owner connected vidIQ + the MR Y channel (owner 2026-12-30:
"is account se"). Only ONE account may run it, never two. NEVER upload an MR Y Short to any other channel.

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
   Top quality (owner 2026-12-30: "animation kamal ki ho, har second mein"): a detailed character (moving limbs, face,
   blinking, cloth in the wind), moving background layers, camera moves, something new at least every 2 seconds. Story
   logic must be right (direction, side, clothes stay the same from scene to scene). All text between y 120 and 1560
   and 20 px from the sides (YouTube's buttons cover the rest). `sh001_hole.py` is the quality bar, not a look to copy.
7. **Sound**: Andrew voice (`edge:en-US-AndrewNeural`), music mood that fits the Short (`danger`, `mystery`,
   `calm`, `space`, `earth`, `body`, `adventure` = fast with drums, `arcade` = retro video game, `taiko` = sea legend with big drums, `lullaby` = music box, `synthwave` = neon night drive, or add a new mood in `render.music()`); original **sound effects** on the
   spoken words (`"sfx": [["whoosh", "jump"], ...]`, sounds in `studio/sfx.py`); no subtitles in the video; Y-in-circle
   watermark (automatic).
8. **YouTube text** (video.json `youtube`): title = curiosity title + `#whatif` at the end (NEVER `#shorts`);
   short description (2-3 sentences + comment question); tags; `hashtags` = 3 topic hashtags (publish.py adds
   `#WhatIf #MRY` at the end automatically).
   **Hashtags and description must be relevant and bring the audience (owner 2026-12-30).** Hashtags = words Americans
   really search that are truly in THIS video (big topic + special hook of the video + science field, e.g.
   `#Earth #DeepestHole #Physics`), never generic filler. First sentence of the description = the main search phrase.
   Tags = 12-15 real search phrases. Check with one vidIQ `vidiq_keyword_research` (country US) when credits allow.
9. **Upload settings**: MR Y channel only · public at **18:00 Asia/Karachi** on its date · category Science &
   Technology (28) · language English (US) · not made for kids · altered/synthetic content: **No** (clearly cartoon
   drawings) · no paid promotion.
10. **Schedule**: always keep **4 days of Shorts scheduled ahead**; when 3 or fewer are waiting, make new ones
    (at most 2 per run — quality first). Never upload the same Short twice. Don't message the owner for each Short —
    only in an emergency. A used-up usage limit is no emergency: the next run continues.
   The owner needs to do nothing: no approval, no questions (owner 2026-12-30: "daily short upload meri approval k bagair").
   **vidIQ credits: only 150 a month.** Upload, schedule, post list and status are free. Paid calls (5 each): at most one
   keyword research per Short, one analytics call per weekly report. Below 20 credits: none, use web search.
   **vidIQ free plan: at most 3 YouTube uploads a day** (counted when a draft is published; resets at midnight Pacific =
   1:00 PM Pakistan time). If refused, keep the draft (vidIQ keeps it) and publish it after the reset; never make a second draft.
11. **Weekly report** every Wednesday in Roman Urdu (views, what worked, weak point, what changes next).

## How a Short is made (step by step)
1. Pick the topic (rule 1) and research it. Next free number: `shorts/NNN-slug/`.
2. New scene file `studio/shorts/shNNN_slug.py` (copy the structure of `sh001_hole.py`, but a NEW look):
   scenes named `shN_*` + `thumb_shN` cover. Canvas is vertical 1080x1920 automatically for `shorts/` folders.
   Keep the top-left corner (watermark) clear.
3. `shorts/NNN-slug/video.json` with `"format": "short"`, lines, voice, music, sources, thumbnail, youtube.
4. `python tools/preqa.py shorts/NNN-slug` -> 0 PROBLEM; LOOK at every `out/qa/sheet_NN.png` and fix overlaps,
   empty or dark frames, things too small for a phone. preqa also checks every half second: movement, cut-off or
   overlapping text, cue words that are never spoken. Also watch a silent preview (`STUDIO_PREVIEW=1 python -m studio.render ...`).
5. Commit + push to `main` -> Action **Render video** makes voice + video -> Release `NNN-slug`
   (`https://github.com/yasir-ali369/Mr-Y/releases/download/NNN-slug/NNN-slug.mp4`) and the record on branch `videos`.
   A video with QA problems is NOT published (the Action turns red; fix and push again). Then LOOK at
   `NNN-slug/qa_sheet.jpg` on branch `videos` (one picture per second of the real video) before uploading.
6. Upload with vidIQ (free): `vidiq_video_upload` with that Release mp4 URL -> `vidiq_social_account_list` (YOUTUBE) ->
   `vidiq_social_post_draft_create` (YOUTUBE, categoryId 28, privacyStatus public, containsSyntheticMedia false, title,
   text = description, tags, publishAt) -> check it -> `vidiq_social_post_publish` -> `vidiq_social_post_status`: scheduled for 18:00 Asia/Karachi on the next free date, settings of rule 9, title/description from the Release `youtube.md`
   (first title). Confirm on YouTube that it is scheduled for the right time.
7. Add `{"slug", "date", "youtube_id", "title"}` to `shorts/uploads.json`, a row to "Looks used", commit + push.

## Looks used (never repeat)
| Short | Topic | Look | Music | Date live |
|---|---|---|---|---|
| 001-hole-through-earth | Jump into a hole through the Earth | pop-comic halftone (black outlines, sunburst rays, red/yellow/teal, kid in super suit) | adventure | 2026-12-30 (Zun9KB76ibc) |
| 002-everyone-jumped | All 8 billion people jump at once | layered cut paper (drop shadows, paper grain, teal/coral/mustard, boy in orange hoodie + mint beanie) | adventure | 2026-12-31 (-oll3Y65puY) |
| 003-swim-on-the-moon | Swimming pool on the Moon | retro space-age travel poster (smooth gradients, violet-peach sky, glowing aqua, gold letters, swimmer in striped shirt + yellow cap) | space | 2027-01-01 (U-oWIFkbCp8) |
| 004-size-of-an-ant | Shrinking to the size of an ant | claymation stop motion (puffy plasticine, 12 pictures a second, macro kitchen, pistachio/raspberry/tangerine, girl with top bun + blue overalls) | body | 2027-01-02 (bUhRKWCty4c) |
| 005-earth-had-rings | Earth with rings like Saturn | 16-bit pixel art (180x320 pixel screen, dithered skies, real ring geometry, kid with red cap + corgi) | arcade | 2027-01-03 (Os6FZyIjIus) |
| 006-swallowed-by-whale | Swallowed by a whale (humpback vs sperm whale) | Japanese woodblock print (ink key-lines, bokashi blues, foam waves, wood grain, paper title plates, girl with long ponytail + ochre mask + vermilion wetsuit) | taiko | 2027-01-04 (emYWhZ1yLxM) |
| 007-born-on-mars | Born and raised on Mars | felt and stitch (fuzzy felt, running stitches, patchwork quilt skies, buttons as planets, rust/butterscotch/teal, curly-haired kid in teal jumpsuit with a star) | lullaby | 2027-01-05 (S12Tywatw_Q) |
| 008-gravity-turned-up | Gravity from 1 G to 90 G | neon synthwave (glowing glass tubes, light-grid floor that sags, striped sun, pink/cyan/lime/amber, spiky-haired kid in pink tank top) | synthwave | 2027-01-06 (QEYKkSS2ynU) |

## Weekly reports
- **2026-12-30** (pehli report): Channel par 8 subscribers, 28 din mein 49 views, sab "Black Hole" long video se
  (average 48 second dekhi gayi, video 5:47 ki hai). Kya chala: seedha "What If You..." title. Kamzori: log jaldi chale
  jate hain. Agla badlav: Shorts pehle second se action + har second naya scene; Shorts ke numbers agli report mein.
