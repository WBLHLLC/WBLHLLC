---
name: animated-shorts-studio
description: Make original 3D animated vertical shorts (YouTube Shorts, TikTok, Reels) end to end with code — script, cast of cartoon characters, sets, lighting, camera moves, voices, lip-sync, word-highlighted captions — rendered to a 1080x1920 MP4. Uses a team of department agents (story, character, lighting, camera) and an independent critic, and improves each episode version by version (v1 → v6) instead of shipping the first draft. Use this whenever the user wants to make an animated short, cartoon story, AI animation, faceless animated channel content, animated explainer for social, or says things like "make me an animation", "animate this story", "turn this script into a cartoon", "make a short like those animated story channels", even if they don't say "skill" or "3D".
---

# Animated Shorts Studio

Turn an idea into a finished, original animated vertical short. The engine renders deterministic
Three.js scenes in a headless browser, so every frame is reproducible and every fix is a small
edit to one JSON file.

The working philosophy comes from creators who grew animated channels fast: **views follow
episodes people find worth sharing, and that comes from iteration and originality, not from
the first thing a prompt produces.** Version 1 is always rough. The job is to get it to
version 6 with an honest critic in the loop, and to keep the cast, world and voice the
channel's own. Don't recreate another channel's characters, look, or catch-phrases — if the
user asks for "a short like <channel>", take the *format* (short story, simple characters,
punchy captions) and give it an original cast and world.

## 0. Setup (once per machine)

```bash
bash <skill-dir>/setup.sh        # three.js, playwright/chromium, edge-tts, piper
```
Needs Node 18+, Python 3, ffmpeg. `ELEVENLABS_API_KEY` in the environment upgrades the voices;
otherwise free Edge neural voices are used, then offline Piper voices.

## 1. Brief

Get (or infer, and state your assumptions) these before writing anything:
- **Channel niche & audience** — what is this channel *about*? (stories, business lessons, history, kids, comedy…)
- **The idea** — one sentence. If the user gave none, pitch three original ideas and let them pick.
- **Length** — default 30–45 s (8–14 shots). Shorts over 60 s lose the Shorts shelf.
- **Cast** — 1–3 recurring characters. Recurring cast is a channel asset; save them in `channel.json`.
- **The share reason** — why would a viewer send this to a friend? (it's useful, it's relatable,
  it's surprising, it's funny). If you can't answer this, the idea isn't done. See `references/story.md`.

## 2. Project layout

Work in a folder per episode (default `shorts/<slug>/` in the user's project):

```
shorts/<slug>/
  script.md            # beat sheet + lines (story dept)
  episode.json         # the single source of truth the engine renders
  voice/               # generated lines + voice.json (timings, lip-sync envelopes)
  v1/ v2/ ...          # per version: stills/contact_sheet.jpg, critic.md, episode.json snapshot
  VERSIONS.md          # one line per version: score, what changed, what's next
  final/               # video.mp4, final.mp4, timeline.json, upload.md
```
If a `channel.json` exists one level up (cast, palette, caption style, voice cast), start from it
so every episode looks like the same channel.

## 3. Story pass → `script.md`

Read `references/story.md`. Write a beat sheet: hook (0–2 s), setup, turn, payoff, button.
One line of dialogue/narration per shot, ≤ 14 words each, written to be *heard*. Pick the
shot list next to each line (set, who's in it, what they do).

## 4. Build `episode.json` v1

Read `references/episode-format.md` for the full schema (sets, props, actions, camera shots
and moves, lighting presets, palettes, captions). Translate the script shot by shot. Keep v1
simple — correct story, rough staging. Copy it to `v1/episode.json`.

## 5. Department pass (parallel agents)

Each department improves *its own fields only*, which keeps edits from fighting. If you can
spawn subagents, run these three in parallel, each given the episode path, the script, and its
section of `references/departments.md`; otherwise do the passes yourself one after another.

| Department | Owns | Goal |
|---|---|---|
| Character | `characters`, actor `action`/`face`/`pos`/`to` | readable silhouettes, clear emotion per beat, staging that reads at phone size |
| Lighting & art | `style`, shot `time`, `lighting`, `set`, `props` | mood per beat, contrast that separates characters from backgrounds |
| Camera | shot `camera` | variety, motivated moves, framing that leaves room for captions |

Merge their edits into `episode.json` (they touch disjoint fields, so merging is a union).

## 6. Voice

```bash
python3 <skill-dir>/scripts/voice.py shorts/<slug>/episode.json shorts/<slug>/voice
```
Re-run with `--only s3,s7` after editing just those lines. Shot length follows line length
automatically, so re-run voice before rendering whenever lines change.

## 7. The version loop (this is the whole game)

```bash
node <skill-dir>/scripts/render.mjs --episode shorts/<slug>/episode.json \
     --voice shorts/<slug>/voice/voice.json --stills shorts/<slug>/vN/stills --scale 0.5
```
Stills take seconds: one frame per shot plus `contact_sheet.jpg`. Add `--motion` to get
start/middle/end frames per shot when judging movement.

Then get an **independent critique**: spawn a fresh critic agent (no knowledge of your intentions
beyond the script) with the contact sheet image, `script.md`, and `references/critic.md`. It
scores six categories 1–10 and returns the top five concrete fixes, each tied to a shot id and a
JSON field. A fresh agent matters: whoever built the scene sees what they meant, not what's on
screen. If you can't spawn agents, view the contact sheet yourself and score strictly against the
rubric as if someone else made it.

Apply the fixes, save `vN+1/episode.json`, append to `VERSIONS.md`:
```
v3 — 6.8/10 — fixed s2 close-up crop, warmer golden-hour on payoff, added push-in on reveal. Next: s5 staging reads flat.
```
Loop until every category scores ≥ 8, or you reach v6, or improvements stall for two versions
(then tell the user what's limiting it). Show the user the contact sheet at least at v1 and at
the final version — their taste is the part no agent can supply, so ask what they'd change.

## 8. Motion check, then final render

Render a half-res preview (`--out shorts/<slug>/vN/preview.mp4 --scale 0.5`), pull a frame grid
(`ffmpeg -i preview.mp4 -vf "fps=2,scale=270:-1,tile=6x3" grid.jpg`) and check: walks don't slide
or clip through props, mouths move only on the speaker, captions stay in sync and never cover
faces, cuts land on line boundaries. Fix, then render full-res and mix:

```bash
node <skill-dir>/scripts/render.mjs --episode .../episode.json --voice .../voice/voice.json --out .../final/video.mp4
python3 <skill-dir>/scripts/assemble.py .../final/video.mp4 .../final/timeline.json .../final/final.mp4 \
        [--music bed.mp3 --music-volume 0.12] [--episode .../episode.json  # for per-shot sfx]
```
Full-res renders at roughly 3–8 frames/s on a CPU; tell the user the expected wait for long episodes.

## 9. Deliver

Give the user `final/final.mp4` and write `final/upload.md` with: 3 title options (curiosity, not
clickbait), a 2-line description, 3–5 hashtags, a pinned-comment question that invites replies,
and the thumbnail frame (`ffmpeg -ss <t> -i final.mp4 -frames:v 1 thumb.jpg` at the most
expressive moment). Include the `VERSIONS.md` journey — v1 vs final contact sheets are themselves
great "how I made this" content, which is what made the original creator's channel take off.

## Troubleshooting
- **Black frames / WebGL error**: Chromium needs SwiftShader; render.mjs passes the flags. Set
  `CHROME_PATH` to a local Chrome/Chromium if Playwright's browser is missing.
- **`three.js missing`**: run `npm install` in the skill directory (or `setup.sh`).
- **Edge voices fail behind a proxy**: they use websockets; the script falls back to Piper automatically.
- **Something the engine can't express** (a new prop, set, or action): add it to
  `assets/engine/engine.js` — props live in `buildProp`, sets in `buildSet`, actions in
  `actorPose`. Keep everything deterministic (use `hash()`/`noise1()`, never `Math.random()`).
