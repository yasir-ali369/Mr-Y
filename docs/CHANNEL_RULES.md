# MR Y — channel rules (owner: Yasir, 2026-12-24). Always follow.

## What the channel is
- **MR Y**: English "What If / Curious Science" channel. **Long videos** (8-12 min) are the main product;
  3-4 Shorts are cut from each long video. Also posted on **Facebook**.
- Focus first: **Space, Human Body, Earth** (first 15-20 videos). Later, by analytics: animals, tech/future,
  everyday science, history what-ifs. Never unrelated topics (cricket, cooking...).
- **2 long videos a week**, permanently. Topics: curiosity hook in the title ("What If...", "What Happens If...").

## Visuals (owner, 2026-12-24)
- **100% our own animation, high quality. No stock needed.** Every sentence (and key words) is acted out on
  screen: if the line says a man falls into a black hole, an animated MR Y explorer really falls in and we see
  exactly what the narration says (stretching, clocks slowing, etc.).
- Every animation is relevant to the line and **unique** — no repeated scene/pose/layout across lines or videos
  (YouTube demonetises template-like, repetitive channels — "inauthentic content").
- The MR Y explorer (astronaut: white suit, amber visor, Y on the chest) appears ONLY in space topics.
  **Owner rule 2026-12-24 (permanent): every character must fit the script.** Earth / human-body / everyday topics use
  ordinary people (a person in pajamas for sleep, townsfolk for Earth, etc.), never the astronaut. Check every scene for this in preqa.
- **No subtitles burned into the video** (owner rule 2026-12-28); subtitles.srt is still made for optional upload.
  Watermark = **only the Y inside a circle** (no "MR"), top-left. 1920x1080, 24 fps.

## Same basic rules as Infinite Uplift (adapted)
- Approval first: never start a new video or a re-render without the owner's ok; tell him the time first.
  Exception: mistakes found in our own post-render QA are fixed and re-rendered right away.
- Research every fact on the web; sources in video.json; if sources disagree, say so in the video.
- **No sources in the YouTube description** of any video (owner rule 2026-12-24). Sources stay only in video.json for our record.
  Health topics: only proven facts, no fake "doctor/expert" AI persona.
- Hook in the first 20-30 s = big curious questions, fast visual changes, no greeting. Open on the main subject.
- Engaging narration: short punchy sentences, mini-cliffhangers, end with a question for the comments.
- Original music per video, voice always clear on top, same loudness start to end (-14 LUFS).
- Subscribe popup = plain red SUBSCRIBE button + finger tap (mid-video bottom-right, end in the centre).
- Full QA after every render (frames, captions, voice level, facts); fix and re-render before sending.
- Delivery in chat, each in its own code block: 3 English titles, SEO description with real chapter timestamps,
  tags, settings. Remind to upload the thumbnail.

## Voice
- English. Owner wanted a curious, deep ("bass") voice. Samples: Actions -> "Voice samples" (Kokoro + Microsoft
  voices) -> release `voice-samples`. The owner's pick goes into `video.json` "voice".

## Music (owner, 2026-12-24)
- **Curious background music in EVERY video, all the way through** (also under the voice, softly ducked):
  original plucked-arpeggio + pad score from `studio/render.py music()`, new key/chords/rhythm per video.

## Owner rules 2026-12-24 (second message) — PERMANENT
- **Primary audience = United States.** All titles, descriptions, tags in **US English**, SEO-friendly; US units
  (miles, °F) in narration; trend research is done for the **US** (what Americans are searching/watching).
- Voice: **Microsoft Andrew** (`edge:en-US-AndrewNeural`) — owner approved.
- **Solid QA before render** (`python tools/preqa.py videos/NNN-slug` = 0 PROBLEM, then look at every contact sheet):
  unique scenes, nothing blank, animation moving, no missing font glyphs, hook questions, end comment + subscribe.
  After render: VIDEO QA block (loudness -14 LUFS, black frames, every line voiced).
- **Background music**: relevant to the topic (mood `space` / `earth` / `body`), a little louder than the demo,
  all through the video.
- **Animation synced to words**: the voice gives word timings (tools/tts.py -> words.json); scenes use
  `cue(line, "word")` so each animation lands on the word that is spoken. Captions use the same timings.
- **Hook** = strong big questions; **mid-video subscribe popup** (automatic, at the line closest to the middle);
  **end** = question for the comments + subscribe. Curious tone; 100% animated.
- **Every video's look fits its topic**: space videos = space palette/props, Earth = earth palette, body = body
  palette (`"theme"` in video.json); animation style never the same as an earlier video.
- **Script**: authentic (sources), easy wording; explain every science word the moment it appears
  ("event horizon - think of it like the edge of a waterfall").
- **Record**: before a new topic, check `VIDEOS.md` (never repeat a topic). mp4 -> GitHub Release `<slug>`;
  thumbnail, youtube.md, subtitles, video.json, QA -> branch `videos/<slug>/`; add a row to VIDEOS.md.

## Owner rules 2026-12-28 — PERMANENT
- **Watermark/logo in the video: remove "MR", only the Y with a circle around it** (`draw.watermark`).
- **No subtitles in the video** (`render.SHOW_CAPTIONS = False`). subtitles.srt stays in the Release (optional).
- **Background music must fit what THAT video demands** (its mood/story), not one generic track: choose the
  `"music"` mood per video — `space`, `earth`, `body`, `danger` (disasters: volcano, asteroid, tsunami), `mystery`
  (unknowns: deep sea, aliens, time), `calm` (sleep, gentle nature) — and add a new mood in `render.music()`
  whenever no existing one fits the video.
- **Hook must be very solid, question-based and INTERACTIVE with the viewer**: talk to "you" and pull them in
  as an adventure, e.g. "Let's go on an adventure. Suppose you're wearing this suit... now what happens?"
  Big curious questions + "you" in the story from the first second, no greeting.
- **Animation (owner is happy with it, keep it this way):** every second the animation moves forward exactly
  with the narration, acting out what is being said at that moment (cue() word sync). Never let it lag or stand still.
- **Description hashtags (5)**: the first 3 must be relevant to THAT video's topic (e.g. #Volcano #VolcanicWinter
  #RingOfFire), the last 2 are always `#WhatIf #MRY`. publish.py enforces the order.

## Owner rules 2026-12-30 — PERMANENT
- **Daily Shorts**: same automation as Infinite Uplift for MR Y — curious What-If Shorts, all rules the same, one live
  every day at **6:00 PM Pakistan time**, uploaded via vidIQ from the Claude account where the owner connects it. Full rules: `docs/SHORTS_RULES.md`; setup: `docs/SHORTS_AUTOMATION.md`.
- **Shorts get the same solid QA as long videos**, excellent animation in every second, music and sound effects that fit
  the topic. Major mistakes are fixed right away. Long videos 001-004 stay as they are (old logo, already uploaded).

## Owner rule 2026-12-31 — PERMANENT
- **Every video's hook must be very strong**: packed with engaging questions, built on human curiosity, and
  interactive with the viewer (talk to "you", give them something to do or imagine, e.g. "push your water bottle
  away and promise you'll never take another sip"). Keep asking the viewer questions through the video too
  ("take a guess...", "when did YOU last drink water?").
