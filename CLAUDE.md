# MR Y Studio — instructions for Claude
Owner: Muhammad Yasir Ali (non-technical). Reply in **Roman Urdu**, simple, step by step. Do all repo work yourself.
Read `docs/CHANNEL_RULES.md` first and follow it. Every new owner instruction -> add it to that file in the same push.

## Making a video
1. Topic (owner's, or propose 3-5 researched "What If" topics). Research on the web; sources in video.json (never in the YouTube description).
2. Write `videos/NNN-slug/video.json`: `lines` = [{scene, say}], `voice`, `speed`, `sources`.
   Each line needs a scene that acts out that sentence — add new scene functions to `studio/scenes.py`
   (and new drawing parts to `studio/draw.py`) whenever the story needs them. Never reuse a scene look.
3. Local check (no voice in the sandbox): `python -m studio.render videos/NNN-slug --frames 3,10,...` and LOOK
   at the frames; `STUDIO_PREVIEW=1 python -m studio.render videos/NNN-slug` for a quick silent mp4.
4. Push -> Action "Render video" makes the voice (tools/tts.py), renders and publishes a Release.
5. QA the result, then send the owner the Release link + titles/description/tags in separate code blocks.
