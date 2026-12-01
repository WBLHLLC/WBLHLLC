---
name: animated-shorts-studio
description: Make original 3D animated vertical shorts (YouTube Shorts, TikTok, Reels) end to end with code — 10 story ideas, the narration script, a cast of cartoon characters, sets, lighting, camera moves, lip-sync, word-highlighted captions, music and sound effects — rendered to a 1080x1920 MP4. Also has a fast lane: flat 2D explainer Shorts (presenter, sticker icons, versus splits, hand-lettered labels, word captions) made by one background command from a short script, for daily volume. Works audio-first (animate to a voiceover the user recorded, e.g. in ElevenLabs, without re-timing it) or generates the voices itself. Uses department agents (story, character, lighting, camera) and an independent critic, and improves each episode version by version instead of shipping the first draft. Use this whenever the user wants to make an animated short, cartoon story, animated history/true-story video, AI animation, faceless animated channel content, or says things like "make me an animation", "animate my voiceover", "turn this script into a cartoon", "give me video ideas for an animated short", even if they don't say "skill" or "3D".
---

# Animated Shorts Studio

Turn an idea — or a finished voiceover — into an original animated vertical short. The engine
renders deterministic Three.js scenes in a headless browser, so every frame is reproducible and
every fix is a small edit to one JSON file.

Working philosophy, learned from creators who grew animated channels fast: **views follow episodes
people find worth sharing, and that comes from iteration and originality, not from the first thing
a prompt produces.** Version 1 is always rough; the job is to get it to its best version with an
honest critic in the loop, and to keep the cast, world and voice the channel's own.

## What the look is (learned from a viral "Claude-only cartoon" tutorial, Nov 2026)
Channels in this format get millions of views with a simple, consistent look: toon-shaded 3D worlds,
thick dark ink outlines on *everything* (not just characters), painted textures with dark seams
(cobblestones, clapboard, shutters), soft depth of field behind the subject, layered backgrounds
(hills, trees, clouds) and fog that melts into the sky. The engine's default `"look": "ink"` does all
of this; see "The ink look" in `references/episode-format.md` to tune it. For history stories use the
`old-town` palette and the `plaza` set (cobbled square + grand building with a named sign). The
workflow that made those videos is the one below: pick from 10 fact-checked ideas → 20–30 s script →
user voices it (ElevenLabs or free) → upload → Claude animates to the untouched voice → MP4.

## Ground rules
- Stories, characters and shots are original. If the user asks for "a short like <channel>", take
  the *format* (short story, simple characters, punchy narration) and give it an original cast and
  world — never recreate another creator's video, characters, or look shot for shot.
- No real, named living people as characters, no brand mascots or logos, nothing graphic or political.
- Anything presented as true is fact-checked (web search) before it's offered; legends are labelled
  "legend says".
- The user's own voiceover is never edited or re-timed — the picture is timed to it.
- Keep the user informed with a task list; show them a contact sheet before any long render.

## Two looks: the ink episode is the house default
WB Legacy Holdings uses the **3D ink episode for all new videos**. Don't ask which look; use the flat
explainer only when the owner asks for it by name ("flat", "2D", "explainer", "fast lane").
| | **3D ink episode** (§1–10 below) | **Flat explainer** (fast lane, next section) |
|---|---|---|
| Looks like | toon 3D world, characters act a story | 2D presenter + sticker icons, VS splits, big text, stamps |
| Best for | stories with characters and places (history, skits, business stories) | facts, animals, science, "did you know", lists |
| Claude's work | writes episode.json, department + critic loop | writes a ~15-line short.json, reviews a 12-line storyboard |
| Time | 20–60 min per Short | ~5–15 min, mostly unattended |

## Fast lane: flat explainer Shorts (learned from a "free Claude Code Shorts kit" tutorial, Nov 2026)
The lesson: keep Claude's context light by letting a local engine do the heavy lifting. Claude only picks
the idea and writes the script; `flat_short.py` voices it, times every word, cuts shots at the pauses
(1.4–3 s each, ~20 shots per 45 s), storyboards each shot automatically (template, label, emoji icon),
picks a seeded art direction (place + colours, so no two Shorts look the same), renders, and mixes.
1. Ideas → 10 numbered, like §2 (fact-check anything presented as true). Length default **45 s ≈ 120–130 words**.
2. Write `shorts/<slug>/short.json` (format in the header of `scripts/flat_short.py`): title, topic or
   `place` (ocean lab space forest city desert history home sky farm), `seed`, `script`, `hero` emoji, and
   5–10 topic `icons` (keyword → emoji) so the storyboard picks the right pictures.
3. Storyboard check (cheap): `python3 <skill-dir>/scripts/flat_short.py short.json out --stills-only --scale 0.5`
   then read only `out/storyboard.txt` (one line per shot) and glance at `out/stills/contact_sheet.jpg`.
   Fix weak shots with `"shots": {"s4": {"template": "versus", "left": "...", "right": "...", "icon": "…"}}`
   in short.json and re-run (templates: title host closeup icon versus bigtext stamp).
4. Render in the background (Bash `run_in_background`):
   `python3 <skill-dir>/scripts/flat_short.py short.json out [--voiceover user.mp3]` → `out/final.mp4`.
   Use `--from-board` after hand-editing `out/board.json` to skip the voice step. Don't read board.json
   into context; it holds per-frame data.
5. Deliver as in §10 (upload.md, thumbnail frame).
Voices: ElevenLabs if `ELEVENLABS_API_KEY` is set, else free Edge voices, else offline Piper. The user's
own voiceover is used untouched. Volume tip from the tutorial: the free voices and local rendering have
no daily cap; batch several Shorts by running several short.json files one after another.
Don't route Claude Code through third-party "free model" gateways to save money: they see every prompt
and file, and one shown in the tutorial left a hidden setting that capped Claude's context at 105K.

## 0. Setup (once per machine)
```bash
bash <skill-dir>/setup.sh   # three.js, playwright/chromium, numpy, edge-tts, piper, faster-whisper
```
Needs Node 18+, Python 3, ffmpeg. `ELEVENLABS_API_KEY` upgrades generated voices.

## 1. Intake — always first
If an audio file is already attached, go straight to **5A**. Otherwise ask (AskUserQuestion if
available, plain text if not) **"Where are we starting from?"**
- **Voiceover ready** → ask for the file *and the script text* (the text makes timing exact and
  captions correctly spelled; Claude can't hear audio without a speech recogniser). Go to 5A.
- **Script ready, need a voice** → tighten it per §3, then offer: record it yourself (recording tips
  below) → 5A, or let the studio voice it → 5B.
- **Need ideas** → §2.

Also ask, if not already clear: target length (default 20–30 s; 30–45 s and 45–60 s allowed —
over 60 s loses the Shorts shelf), channel niche, and captions on/off (default on for Shorts
retention; the pure-cartoon style uses none, with only diegetic text such as signs, so offer both).
If a `channel.json` exists (recurring cast, palette, caption style, voice cast), reuse it so every
episode looks like the same channel.

## 2. Ten ideas
Give exactly 10, numbered, then ask for a number (or "more"). Each idea gets:
- **Title** — 5–8 words, curiosity-driven ("The Flood That Smelled Like Candy").
- **Hook line** — the first spoken sentence: a paradox or absurd fact stated plainly.
- **Twist** — the ironic payoff in one line (it will be the last words of the video).
- **Why it animates well** — the 2–3 big visual moments (a collapse, a chase, a reveal).
- **True / disputed / legend** — say which, plainly.

Mix eras and themes (ancient, medieval, 1800s, modern, science, animals, inventions, disasters,
weird laws, lucky accidents — or the user's niche). Good ideas have one physical cause-and-effect you
can show, an everyman character, escalating stakes, and settings the engine can build (streets,
shops, rooms, offices, parks, plus props). See `references/story.md` for more.

## 3. Script
Narration only, sized at ~3.7 words/s (20 s ≈ 75 words, 30 s ≈ 110, 60 s ≈ 220):
1. **Hook** — sentence 1, no setup.
2. **Setting** — when, where, who, one concrete detail (1–2 lines).
3. **Escalation** — 2–4 beats, each bigger; one exaggeration joke.
4. **Pivot** — "But here's the strange part…" introduces the real mechanism or surprise.
5. **Twist** — short, ironic, the final words.
Plain spoken English, contractions, 8–15-word sentences, numbers as words, never describe what the
viewer already sees. Reply with the script in a copyable block (word count + estimated length), a
one-paragraph shot plan, and — if they'll record it — **recording tips**: one steady, warm narrator;
ElevenLabs works well (a deep narrator voice, speed ~1.05–1.1, stability ~45–55 %); mp3 or wav;
natural pauses at sentence ends; export without music. Then: "Upload the voiceover when it's
ready and I'll make the video." Keep the final script text — it drives the timing.

For multi-character dialogue stories (characters talk on screen), write one line per shot,
≤ 14 words, with the speaker named, and use path 5B so each character gets a voice and lip-sync.

## 4. Project layout
```
shorts/<slug>/
  script.md / script.txt   # beats + exact narration
  episode.json             # the single source of truth the engine renders
  voice/                   # voice.json (+ the user's voiceover copy, or generated lines)
  v1/ v2/ ...              # stills/contact_sheet.jpg, critic.md, episode.json snapshot
  VERSIONS.md              # one line per version: score, what changed, what's next
  final/                   # video.mp4, final.mp4, timeline.json, upload.md
```

## 5. Voice and timing (pick one path)

**5A — Audio-first (the user's voiceover):**
```bash
python3 <skill-dir>/scripts/ingest_audio.py voiceover.mp3 shorts/<slug>/voice \
        --script shorts/<slug>/script.txt --episode shorts/<slug>/episode.json
```
It gets word timings (faster-whisper, corrected to the script's spelling; without whisper it lays
the script over silence-detected speech), splits the narration into one shot per phrase with cuts
in the pauses, and writes `voice/voice.json`, `voice/phrases.md`, and a skeleton `episode.json` with
shots `s1…sN`. Check `phrases.md`: cuts should fall at sentence ends; tune with `--min-shot` /
`--max-shot` and re-run. In this mode **every shot's timing comes from voice.json** — keep the shot
ids and don't add or remove shots (re-run ingest to re-split). Pass `--speaker <character id>` to
make an on-screen character lip-sync to the narration; the default `narrator` is off-screen.

**5B — Generated voices (dialogue or no recording):**
```bash
python3 <skill-dir>/scripts/voice.py shorts/<slug>/episode.json shorts/<slug>/voice
```
ElevenLabs if `ELEVENLABS_API_KEY` is set, else free Edge neural voices, else offline Piper.
Shot length follows line length (+0.6 s padding per shot); re-run with `--only s3,s7` after
editing lines. Budget about 2.4 spoken words per second of video in this mode (a 30 s skit ≈ 70
words over ~9 lines); trim lines or set `voice.speed` (1.05–1.12) if it runs long.

## 6. Build `episode.json` v1
Read `references/episode-format.md` (sets, props and prop animation, actions, camera shots/moves,
lighting, palettes, transitions, shake, sfx, captions). Stage every phrase literally — props carry
the jokes and the facts. Check the visible-width table in episode-format.md before placing text
props or a second character — the 9:16 frame is much narrower than it feels. Vary shot sizes (hook medium/close → wide reveal → two-shot → insert on
the key object → reaction close-up → environment move for the payoff). Time reactions, impacts and sound
effects with **word cues** (`"actionStart": "@burst"`) — they resolve to just before the word. Use light for beats (day =
normal, golden = drama/decline, night/moody = mystery/explanation), `"transition": "flash"` on time
jumps, `"musicStop": true` on the twist shot. (Snapshot to `v1/episode.json` after the department pass below, so the snapshot matches the v1 sheet.)

## 7. Department pass (parallel agents)
Each department improves *its own fields only*, so edits never fight. If you can spawn subagents,
run these three in parallel, each given the episode path, the script, and its section of
`references/departments.md`; otherwise do the passes yourself one after another.

| Department | Owns | Goal |
|---|---|---|
| Character | `characters`, actor `action`/`face`/`pos`/`to`/timing | readable silhouettes, one clear emotion per beat, staging that reads at phone size |
| Lighting & art | `style`, shot `time`/`lighting`/`set`/`props` (incl. `anim`) | mood per beat, separation, props that tell the story |
| Camera | shot `camera`, `shake`, `transition` | variety, motivated moves, caption-safe framing, nothing static for long |

## 8. The version loop
```bash
node <skill-dir>/scripts/render.mjs --episode shorts/<slug>/episode.json \
     --voice shorts/<slug>/voice/voice.json --stills shorts/<slug>/vN/stills --scale 0.5 [--motion]
```
Stills take seconds (one frame per shot; `--motion` gives start/middle/end to judge movement).
Spawn a **fresh critic agent** with the contact sheet, `script.md` and `references/critic.md`; it
scores six categories and returns five concrete fixes tied to shot ids and JSON fields. (No agents?
Critique the sheet yourself as strictly as if someone else made it.) Apply fixes, save
`vN+1/episode.json`, append to `VERSIONS.md`:
```
v3 — 6.8/10 — fixed s2 crop, golden light on payoff, push-in on reveal. Next: s5 staging reads flat.
```
Loop until every category is ≥ 8, or v6, or two versions without progress (then tell the user
what's limiting it). Show the user the sheet at v1 and before the final render — their taste is the
part no agent can supply.

## 9. Render, sound, QA
Render with Bash `run_in_background`. CPU rendering runs roughly 4–8 frames/s at `--scale 0.5` and
1.5–3 frames/s at full res, so a 30 s short takes ~2–4 min as a preview and ~5–12 min full; tell the
user. (`--shots s3,s5` with `--out` renders only those shots as a short clip — for checking, not
patching; always do the final render with all shots.)
```bash
node <skill-dir>/scripts/render.mjs --episode .../episode.json --voice .../voice/voice.json --out .../final/video.mp4
python3 <skill-dir>/scripts/assemble.py .../final/video.mp4 .../final/timeline.json .../final/final.mp4 \
        --episode .../episode.json --music playful|mystery|epic|warm|none|<file>
```
`assemble.py` builds the voice stem (the untouched voiceover, or the generated lines), a
synthesized music bed in the chosen mood, and shot `sfx` (`whoosh pop thunk ting ding sting rumble
crash boing click cash swish drumroll`, or your own files). Music and SFX are locked at **−6 dB (50 %)
under the voice** by gated RMS — no ducking or compression; one linear gain to about −14 LUFS and a
−1 dBFS limiter go on the whole mix. Music stops on the `musicStop` shot with a sting. It prints the
measured levels and a QA of frozen spans (≥ 0.4 s) and black frames — fix any it reports. Then pull a
frame grid (`ffmpeg -i final.mp4 -vf "fps=2,scale=270:-1,tile=6x4" grid.jpg`) and check lip-sync,
caption timing, walks, and that captions never cover faces.

## 10. Deliver
Send `final/final.mp4` with a few lines on what each shot shows, and write `final/upload.md`: 3
title options (curiosity, not clickbait), a 2-line description, 3–5 hashtags, a pinned-comment
question that invites replies, and a thumbnail frame (`ffmpeg -ss <t> -i final.mp4 -frames:v 1
thumb.jpg` at the most expressive moment). Offer the next idea from the list. The `VERSIONS.md`
journey (v1 vs final sheets) is itself great "how I made this" content.

## Troubleshooting
- **Black frames / WebGL error**: render.mjs passes SwiftShader flags; set `CHROME_PATH` to a local
  Chrome/Chromium if Playwright's browser is missing.
- **`three.js missing`**: run `npm install` in the skill directory (or `setup.sh`).
- **Edge voices fail** (TLS/proxy errors in sandboxes): voice.py drops Edge after the first failure
  and uses Piper for the rest. Download extra Piper voices by naming them in `voice.cast`
  (e.g. `en_US-lessac-medium`, `en_GB-alan-medium`); they auto-download.
- **`Cannot find module 'playwright'`**: run `setup.sh` (installs it next to the skill) or
  `npm i playwright && npx playwright install chromium` in the skill directory.
- **"episode shots must match voice.json shots"**: audio-first mode — restore the shot ids from
  `phrases.md`, or re-run ingest_audio.py.
- **Known limits**: characters can't hold props (place a small prop at hand height just in front of
  them); `point` aims along the body (turn the character with `face` in degrees); profile two-shots
  make faces small (angle the pair ~30° toward camera instead of facing each other fully).
- **Something the engine can't express** (a new prop, set, or action): add it to
  `assets/engine/engine.js` — props in `buildProp`, sets in `buildSet`, actions in `actorPose`.
  Keep everything deterministic (`hash()`/`noise1()`, never `Math.random()`).
