# WB Legacy Holdings: instructions + memory for Claude

Hot cache. Details live in `memory/` (glossary, projects, context, learnings). Check here first,
then `memory/glossary.md`, then ask.

## Company
**WBLH** = WB Legacy Holdings LLC, a holding company that builds and owns businesses to keep.
→ `memory/context/company.md`

## Active projects
| Name | What |
|---|---|
| **AI Lead Response** | missed-call text-back, lead follow-up, booking for local service businesses → `memory/projects/ai-lead-response.md` |
| **YouTube / Shorts** | animated + explainer Shorts production system → `memory/projects/youtube-shorts.md` |
| **Brand film** | branch `website-brand-film`, About page video |

## Standing rules
- Content (YouTube, Shorts, scripts, thumbnails, AI video, social posts): load and follow the
  `youtube-content-system` skill in `.claude/skills/`.
- **Free tools first**: try the free tools in that skill before paid ones; say when a step costs money.
- Animated Shorts (cartoon stories, animated history, "animate my voiceover"): use
  `skills/animated-shorts-studio/` (run its `setup.sh` once). Default look is "ink" (outlines on
  everything, painted textures, depth of field, layered backgrounds). History: `old-town` palette + `plaza` set.
- Quick fact/explainer Shorts (daily volume): the skill's flat 2D fast lane,
  `scripts/flat_short.py short.json out`. Keep Claude's context light: read `storyboard.txt`, not `board.json`.
- Final check on any script, description, email or landing copy: the `first-reader` skill
  ("be my first reader"). It reports where readers drop off; it never rewrites.
- Need an AI app (voice agent, RAG bot, scraper, research team)? Start from an awesome-llm-apps
  template (Apache-2.0) → `memory/context/ai-app-library.md`. Read code before installing anything.
- Never route Claude Code through third-party "free model" gateways (they see every prompt and file).
- Never recreate another creator's videos, characters or look shot-for-shot; take the format, make it ours.

## "Learn this" (video links)
Download + transcribe the video, pull out the method, apply it to our tools, then log it in
`memory/learnings/video-lessons.md` (date, link, lessons, what we changed) and update this file if a
rule changes.

## Terms
| Term | Meaning |
|---|---|
| memory bank | this file + `memory/` |
| ink look / flat lane | 3D default style / 2D explainer mode of animated-shorts-studio |
| short.json / episode.json | input for a flat Short / a 3D episode |
| first reader | beta-reader skill in `.claude/skills/first-reader/` |
→ Full glossary: `memory/glossary.md`
