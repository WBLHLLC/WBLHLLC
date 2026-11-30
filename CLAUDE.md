# WB Legacy Holdings: instructions for Claude

- Whenever we build content (YouTube, Shorts, scripts, thumbnails, AI video, social posts),
  load and follow the `youtube-content-system` skill in `.claude/skills/`.
- Free tools first: try the free tools listed in that skill before suggesting paid ones.
- Animated Shorts (cartoon stories, animated history, "animate my voiceover"): use the
  `animated-shorts-studio` skill in `skills/animated-shorts-studio/` (run its `setup.sh` once).
  Default look is "ink": outlines on everything, painted textures, depth of field, layered
  backgrounds. Use the `old-town` palette + `plaza` set for history stories.
  For quick fact/explainer Shorts (daily volume), use the skill's flat 2D fast lane:
  `scripts/flat_short.py short.json out` (one command; keep Claude's context light).
