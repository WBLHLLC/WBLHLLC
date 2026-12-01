# Lessons learned from videos

One entry per video the owner asked Claude to learn. Newest first. Each says what it taught and
what we built or changed because of it.

## 2026-12-01 · Owner decision
- After the plumber Short: "use this in all new videos". The 3D ink look is now the house style for
  every new video (CLAUDE.md standing rule; youtube-content-system §4-5; studio default). AI generator
  clips and thumbnails use the ink-look style prompt in memory/projects/youtube-shorts.md.

## 2026-11-30 · Code Nova: "100+ AI Apps Repo" (reel, 28 s)
https://www.facebook.com/share/r/1ADwBg826G/
- awesome-llm-apps: 100+ Apache-2.0 AI apps; copy an app's clone command into a coding agent and it
  builds it.
- **Applied:** catalog + WBLH picks in `memory/context/ai-app-library.md`; installed `first-reader`,
  and (owner: "apply to code as well") the code skills `scope-creep-detector`, `dependency-doctor`,
  `commit-archaeologist`. All lessons from the three videos written up as coding practice in
  `memory/context/coding.md`; first use: pinned animated-shorts-studio Python deps (requirements.txt),
  independent code review of the flat lane.

## 2026-11-30 · ReachMora: "Make Viral AI Shorts for FREE with Claude Code (Free Shorts Kit)"
https://www.facebook.com/share/v/1dNjUFsaXA/
- Format: flat 2D explainer Shorts. Recurring presenter, cuts every ~2.4 s (21 shots / 45 s,
  127 words), sticker icons, VS splits, hand-lettered labels, sunburst/stripe/dot backgrounds,
  stamp on the twist, word captions. Each video gets its own colours/places.
- Architecture: Claude only picks the idea + writes the script; a local engine does storyboard,
  drawing, voice and edit in one background command, so Claude's context stays small and the
  free models don't crash. 45 s Short in ~5 min.
- Their "free Claude" routes Claude Code through a third-party free-model gateway that left a hidden
  setting capping context at 105K. **We don't do that** (the gateway sees every prompt and file).
- **Applied:** flat fast lane in animated-shorts-studio: `scripts/flat_short.py` + `assets/engine2d/`.

## 2026-11-30 · ReachMora: "Viral animated YouTube Shorts using ONLY Claude AI"
https://www.facebook.com/share/v/1EAwPpBPhZ/
- Workflow: skill asks start point (voiceover / script / ideas) → length (20-30 s) → 10 fact-checked
  ideas (title, hook, twist, why it animates, true/legend) → script (hook, escalation, twist) →
  user voices it in ElevenLabs → upload → Claude animates to the untouched voice (~30 min, ~1000 frames).
- Look: toon 3D, ink lines on everything via depth+normal edge pass, painted textures with dark
  seams (cobbles, clapboard), DOF background blur, hills/trees/cloud cards, fog = horizon colour.
  Audio: music and SFX at 50 % (-6 dB) of voice, no ducking.
- **Applied:** animated-shorts-studio "ink" look, old-town palette, plaza set (see project file).

## Earlier (before 2026-11-30, from the youtube-content-system skill)
- E'Calm, "Free Claude AI Monetize My YouTube Channel In 7 Days" (https://youtu.be/ZxTudE4T5fw):
  reach → click → watch; serialized stories; keyword-led channel setup.
- AI Jeffrey, "3 FREE & UNLIMITED AI Video Generators" (https://youtu.be/25GT9sbPBgo): free tools first.
