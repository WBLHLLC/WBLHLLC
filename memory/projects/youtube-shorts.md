# YouTube / Shorts content

**Also called:** "the videos", "the Shorts", animated shorts, cartoon shorts
**Status:** Active. Building the production system; first episodes rendered as tests.

## Tools (all in this repo)
| Tool | Where | Use for |
|---|---|---|
| youtube-content-system skill | `.claude/skills/youtube-content-system/` | channel setup, SEO, ideas, scripts, upload checklist, free AI video tools |
| animated-shorts-studio (3D "ink" episodes) | `skills/animated-shorts-studio/` §1-10 | character stories, history, business skits; 20-60 min each |
| animated-shorts-studio flat fast lane | `scripts/flat_short.py` | facts / explainers, one background command, ~5-15 min each |
| first-reader skill | `.claude/skills/first-reader/` | final check of a script/description: where viewers would drop off |
| Packaged skill for claude.ai upload | `dist/animated-shorts-studio.skill` | Customize → Skills → Upload |

## Decisions so far
- Captions: on by default (Shorts retention); the pure-cartoon style without captions is offered.
- Voice: the user's ElevenLabs voiceover is never re-timed. Free fallback: Edge, then Piper (offline).
  Edge is blocked in the cloud sandbox, so cloud test renders use Piper.
- Originality: never recreate another channel's videos, characters or look shot-for-shot.
- History: `old-town` palette + `plaza` set. Facts: flat lane, `place` per topic.
- No third-party "free Claude" gateways (privacy, and the 105K context-cap bug).

## Test episodes
- "The Plumber Who Missed 40 Calls" (3D, `examples/episode.json`): ties to AI Lead Response.
- "The Food That Never Goes Bad" (flat, `examples/flat-short.json`): honey fact.

## Branch
Work lives on `ccr-4559f8bc-76zz01` (merged skills from `ccr-b0093710-8cyrxk` and `ccr-d5428b4a-j9jiqa`).
