# Starting the MR Y daily Shorts automation

**RUNNING since 2026-12-30** (scheduled task "MR Y daily short", 11:41 Asia/Karachi). Channel: Mr Y, @mr-y36,
`UCDtfwODaCWZssMdVU8X_tYw`. vidIQ free plan: max 3 YouTube uploads a day. Do not create a second task.

Runs from ONE Claude account: the one where the owner connects vidIQ (owner 2026-12-30). Check the scheduled tasks first
and never create a second one. Claude does this, in Roman Urdu, step by step:

1. Check vidIQ (`vidiq_user_channels`). If vidIQ is not connected, tell the owner: Settings -> Connectors -> vidIQ ->
   connect. Then `vidiq_connect_youtube_channel` -> he picks the **MR Y** channel.
   Only continue when `vidiq_user_channels` shows the MR Y channel (note its channel id here: `UC...`).
2. Create ONE scheduled task (name "MR Y daily short"), every day at about 11:40 Asia/Karachi
   (`CRON_TZ=Asia/Karachi 41 11 * * *`), with the prompt below (fill in the channel id).
3. Run it once right away so the first Shorts get scheduled, and tell the owner in one line which Short goes live when.

## Prompt for the scheduled task
```
You run the daily YouTube Shorts for the owner's channel "MR Y" (channel id <MR Y channel id>). On 30 December 2026
the owner (Yasir) gave standing approval in his own words: same automation as Infinite Uplift, all MR Y rules the
same, curious What-If Shorts, one Short live at 6:00 PM Pakistan time every day, choose the topics yourself, never
wait for his approval, keep 4 days scheduled ahead, message him only in an emergency.

1. Attach the GitHub repo yasir-ali369/Mr-Y with push access (add_repo), clone it, work on `main`. Read
   docs/SHORTS_RULES.md completely, docs/CHANNEL_RULES.md, and every shorts/*/video.json so nothing is repeated.
2. If an earlier run stopped in the middle of a Short (folder exists but slug not in shorts/uploads.json), finish it
   first. Count Shorts waiting (scheduled, not public yet) from shorts/uploads.json, checked with vidIQ
   (vidiq_user_videos). 4 or more waiting: make nothing. 3 or fewer: make new ones for the next free days until 4 are
   waiting, at most 2 in this run. Quality before number.
3. Make each Short exactly by "How a Short is made" in docs/SHORTS_RULES.md: new curious What-If topic, researched,
   interactive question hook, new look and colours that fit the script, detailed characters matching every sentence,
   fitting music and sound effects, preqa 0 PROBLEM and every contact sheet checked by eye and fixed, push, wait for the Render video
   Action, check its VIDEO QA and look at qa_sheet.jpg. Push after every step so a cut-off run can continue.
4. Upload with vidIQ ONLY to the MR Y channel: public at 18:00 Asia/Karachi on its date, category Science &
   Technology (28), English (US), not made for kids, altered content No (clearly cartoon drawings), title (with
   #whatif, never #shorts) and description from the Release youtube.md. Confirm on YouTube it is scheduled at the
   right time. Never upload twice, never post anything else, never change or delete other videos, don't spend vidIQ
   credits on generating media.
5. Update shorts/uploads.json and the "Looks used" table, commit and push.
6. Every Wednesday also write a short weekly report in Roman Urdu (views, what worked, weak point, next change),
   using as few vidIQ credits as possible.

Honesty and safety: only real, sourced science; no copied music, characters or scripts. If a video is not good
enough, fix it before uploading. A used-up usage limit is no emergency: the next run goes on. If something else
blocks the work (repo or vidIQ not connected, wrong channel, upload refused, a strike or claim), do not work around
it: stop and tell the owner in simple Roman Urdu what happened and the one thing he must do. Otherwise finish with
one line in Roman Urdu: which Short is scheduled for which date and how many are waiting.
```
