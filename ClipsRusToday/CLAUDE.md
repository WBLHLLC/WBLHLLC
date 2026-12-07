# ClipsRus Today — Claude Code project

Faceless YouTube Shorts channel: **one wild true story from history, every day, told in full (about 1.5–2.5 minutes).**
Owner: Gavin. Keep this business separate from his other businesses. Keep replies short.

Playbook: `.claude/skills/faceless-shorts-business/SKILL.md`. Plans: `plan/` (ideas calendar, scripts, house style, products).

## Daily loop ("make today's Short" / "make day N")
1. Take the next idea from `plan/ideas.md` (prefer one whose anniversary is today).
2. Write the FULL story (Gavin: short versions felt thin): hook in the first line, then setup → what happened (vivid verified details) → aftermath → twist/payoff → closing line. ~250–330 words, no intro/outro. Verify every fact against at least one reliable source; drop anything unverified.
3. Images: download public-domain / CC0 archival images (Wikimedia Commons, Library of Congress) into `assets/images/`, one per scene. Put source URL + license in the scene's `visual` field. Never use copyrighted news photos or film clips.
4. Write `briefs/dayNN-slug.json` (copy `briefs/day01-great-smog.json`): one scene per 1–2 sentences, optional `crop`, `label`, `card` (big text beats).
5. Voice: vidIQ voiceover, voice **George** (`JBFqnCBsd6RMkjVDRZzb`), whole script in ONE take (~28 credits per 1,000 characters, or less). Save to `assets/audio/dayNN-narration.mp3` and set the brief's `audio`.
6. Render: `python tools/render_story.py briefs/dayNN-slug.json` -> one continuous narration, word-synced captions, pans + crossfades -> `output/dayNN-slug.mp4` + `.txt`.
7. Check the video; fix and re-render if needed.
8. Ask Gavin before publishing. Upload in YouTube Studio as a Short using the `.txt` title/description/tags.

## Rules
- Publishing is public: always get Gavin's yes first.
- No AI-generated faces of real people; use real archival images.
- Music: only royalty-free tracks in `assets/music/`.
- Same voice and caption style on every upload.

## Setup (once)
`powershell -ExecutionPolicy Bypass -File tools\setup.ps1`
