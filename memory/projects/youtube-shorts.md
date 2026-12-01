# YouTube / Shorts content

**Also called:** "the videos", "the Shorts", animated shorts, cartoon shorts
**Status:** Active. Building the production system; first episodes rendered as tests.

## Tools (all in this repo)
| Tool | Where | Use for |
|---|---|---|
| youtube-content-system skill | `.claude/skills/youtube-content-system/` | channel setup, SEO, ideas, scripts, upload checklist, free AI video tools |
| animated-shorts-studio (3D "ink" episodes) | `skills/animated-shorts-studio/` §1-10 | character stories, history, business skits; 20-60 min each |
| animated-shorts-studio flat fast lane | `scripts/flat_short.py` | only when the owner asks for flat/2D; one background command, ~5-15 min |
| first-reader skill | `.claude/skills/first-reader/` | final check of a script/description: where viewers would drop off |
| Desktop kit / claude.ai packages | `dist/wblh-claude-kit.zip`, `dist/skills/*.skill` | install on GW_Workspace / Customize → Skills → Upload |

## Decisions so far
- **2026-12-01: the ink look is the house style for all new videos** (owner: "use this in all new
  videos", after seeing the plumber Short). Default pipeline: animated-shorts-studio 3D ink episode →
  department pass → critic loop → full render → QA → upload.md. Flat 2D lane only on request.
  Published narration: ElevenLabs or the owner's own recording; Piper is draft-only.
  Ink-look style prompt for AI image/video generators (Runway, Fal, Higgsfield, thumbnails), so
  outside clips and thumbnails match:
  > toon-shaded 3D cartoon, simple round-headed characters with dot eyes, thick dark ink outlines on every edge, flat colours with 2-3 tone cel shading, painted textures with dark seams, soft depth-of-field background blur, layered hills, trees and painted clouds, fog that melts into the sky, warm readable lighting, vertical 9:16
  Pair it with the episode's palette words (e.g. "old-town palette: cream clapboard, teal shutters,
  cobblestones" or "sunny suburb: yellow, coral, teal") and the recurring character's description.
- Captions: on by default (Shorts retention); the pure-cartoon style without captions is offered.
- Voice: the user's ElevenLabs voiceover is never re-timed. Free fallback: Edge, then Piper (offline).
  Edge is blocked in the cloud sandbox, so cloud test renders use Piper.
- Originality: never recreate another channel's videos, characters or look shot-for-shot.
- History: `old-town` palette + `plaza` set. Facts and explainers also use the ink look now; flat lane only on request.
- No third-party "free Claude" gateways (privacy, and the 105K context-cap bug).

## Test episodes
- "The Plumber Who Missed 40 Calls" (3D ink, `examples/episode.json`): ties to AI Lead Response. **The reference for the house style.** Rendered 2026-11-30 (39 s, Piper draft voices; needs ElevenLabs narration before publishing).
- "The Food That Never Goes Bad" (flat, `examples/flat-short.json`): honey fact.

## Branch
Work lives on `ccr-4559f8bc-76zz01` (merged skills from `ccr-b0093710-8cyrxk` and `ccr-d5428b4a-j9jiqa`).
