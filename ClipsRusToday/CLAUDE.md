# ClipsRus Today — Claude Code project

Faceless YouTube Shorts channel: **one wild true story from history, every day, under 40 seconds.**
Owner: Gavin. Keep this business separate from his other businesses. Keep replies short.

Playbook: `.claude/skills/faceless-shorts-business/SKILL.md`. Plans: `plan/` (ideas calendar, scripts, house style, products).

## Daily loop ("make today's Short" / "make day N")
1. Take the next idea from `plan/ideas.md` (prefer one whose anniversary is today).
2. Use its script from `plan/scripts.md`, or write one with the skill's script prompt (<90 words, 2-second hook, no intro/outro). Verify every [VERIFY] fact against a reliable source first.
3. Images: download public-domain / CC0 archival images (Wikimedia Commons, Library of Congress) into `assets/images/`, one per scene. Put source URL + license in the scene's `visual` field. Never use copyrighted news photos or film clips.
4. Write `briefs/dayNN-slug.json` (copy `briefs/day01.example.json`), one scene per sentence.
5. Render: `python tools/render.py briefs/dayNN-slug.json` -> `output/dayNN-slug.mp4` + `.txt` upload text.
6. Check the video; fix and re-render if needed.
7. Ask Gavin before publishing. Upload in YouTube Studio as a Short using the `.txt` title/description/tags.

## Rules
- Publishing is public: always get Gavin's yes first.
- No AI-generated faces of real people; use real archival images.
- Music: only royalty-free tracks in `assets/music/`.
- Same voice and caption style on every upload.

## Setup (once)
`powershell -ExecutionPolicy Bypass -File tools\setup.ps1`
