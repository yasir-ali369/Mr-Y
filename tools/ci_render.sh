#!/usr/bin/env bash
# One video: QA -> voice -> render + QA of the mp4 -> Release + record on branch "videos".
# Any error stops here, BEFORE the old Release is touched.
set -euo pipefail
v="${1%/}"; slug=$(basename "$v"); out="$v/out"
mkdir -p "$out"
python tools/preqa.py "$v"
python tools/tts.py "$v"
python tools/preqa.py "$v"          # again, now with the real voice timings
python -m studio.render "$v" 2>&1 | tee "$out/render.log"
[ -s "$out/$slug.mp4" ]

gh release delete "$slug" -y --cleanup-tag || true
gh release create "$slug" "$out/$slug.mp4" "$out/"thumbnail*.jpg "$out/subtitles.srt" "$out/youtube.md" \
  --title "$slug" --notes-file "$out/youtube.md"

# record (thumbnail, YouTube text, subtitles, QA) -> 'videos' branch, one folder per video; retry if another run pushed first
git config user.name "github-actions"; git config user.email "github-actions@users.noreply.github.com"
for try in 1 2 3 4 5; do
  rm -rf /tmp/vb; git worktree prune
  if git fetch origin +videos:refs/remotes/origin/videos; then git worktree add --detach /tmp/vb origin/videos
  else git worktree add --orphan -b "videos-$RANDOM" /tmp/vb; fi
  mkdir -p "/tmp/vb/$slug"
  cp "$out/"thumbnail*.jpg "$out/subtitles.srt" "$out/youtube.md" "$v/video.json" "/tmp/vb/$slug/"
  if [ -f "$out/qa_sheet.jpg" ]; then cp "$out/qa_sheet.jpg" "/tmp/vb/$slug/"; fi
  sed -n '/===== VIDEO QA/,/===== END QA/p' "$out/render.log" > "/tmp/vb/$slug/qa.txt"
  echo "https://github.com/${GITHUB_REPOSITORY}/releases/tag/$slug" > "/tmp/vb/$slug/video-link.txt"
  git -C /tmp/vb add -A
  git -C /tmp/vb diff --cached --quiet && exit 0
  git -C /tmp/vb commit -qm "Published: $v"
  git -C /tmp/vb push origin HEAD:refs/heads/videos && exit 0
  sleep $((try * 5))
done
exit 1
