# episode.json — format reference

The engine renders exactly what this file says. Units are metres; the ground is y = 0;
the camera's default "front" looks from +z toward −z. Sets put their backdrop around z = −4,
so stage actors between z = −2 and z = 2.

## How much a 9:16 frame actually shows (read this before placing anything)
A vertical frame is narrow. Visible half-width at the camera's target, per shot type (default lens):

| shot | distance | lens | visible left/right of target | visible height |
|---|---|---|---|---|
| extreme | 1.7 m | 50 mm | ±0.34 m | ~1.2 m |
| closeup | 2.7 m | 50 mm | ±0.55 m | ~1.9 m |
| medium | 4.2 m | 35 mm | ±1.2 m | ~4.3 m |
| medium-wide | 5.5 m | 35 mm | ±1.6 m | ~5.7 m |
| wide | 8.5 m | 24 mm | ±3.6 m | ~12.7 m |
| establishing | 14 m | 24 mm | ±5.9 m | ~21 m |

Formula: half-width = distance × 0.5625 × 18 / lens(mm). Things closer to the camera than the target
show even less. So: put text props and second characters **within those bounds of the camera
target**, stage two characters in depth (different z, ~1–1.5 m apart in x) rather than side by side,
and if something must be in frame, aim the camera between it and the subject (`"target": [x,y,z]`).
The camera re-aims at its target every frame, so a moving target drags the frame with it, and a
prop placed between camera and target (closer than ~2 m to the camera) will block the subject.

A complete working example lives in `examples/episode.json`.

## Top level

```jsonc
{
  "title": "The Shop With Zero Customers",
  "format": { "width": 1080, "height": 1920, "fps": 30 },   // defaults shown
  "style": {
    "palette": "warm-retro",     // warm-retro | pastel-pop | noir | sunny-suburb | old-town (1850s-1930s, cobbles + shutters)
    "look": "ink",               // ink (default): screen-space ink lines + depth of field | classic: no post pass, faster
    "ink": 1,                    // ink line strength 0-1
    "inkWidth": 2.2,             // line width in px at 1080x1920 (scales with resolution)
    "inkColor": "#17120f",
    "inkFade": [60, 260],        // metres where lines start / finish fading into the distance
    "dof": 1,                    // background blur strength; 0 = everything sharp
    "grain": 0.035,              // 0 disables film grain
    "vignette": 0.38
  },
  "captions": true,              // false to disable burned-in captions
  "captionStyle": { "wordsPerChunk": 3, "y": 0.70, "size": 0.085, "highlight": "#ffd23f", "color": "#ffffff", "uppercase": true },
  "shopName": "BEANS & CO",      // default text for the shop set's sign
  "voice": {
    "speed": 1.05,               // global speaking rate (1 = natural)
    "cast": {                    // per speaker, per engine; omitted = sensible defaults
      "milo":     { "edge": "en-US-GuyNeural",   "piper": "en_US-ryan-high",  "elevenlabs": "<voice_id>" },
      "narrator": { "edge": "en-US-DavisNeural", "piper": "en_US-joe-medium" }
    }
  },
  "characters": { "<id>": { ...character spec... } },
  "shots": [ { ...shot... } ]
}
```

## The "ink" look (how it's made, so you can tune it)
Every frame renders twice: a normal+depth pass and a colour pass. Ink goes on the near side of every
depth jump (silhouettes) and wherever neighbouring normals disagree on one surface (creases: box edges,
window frames, columns), fading out between `inkFade` metres. Then a 48-tap depth-of-field gather
blurs what's off the focus distance; each sample is checked against its own blur radius, so a sharp
subject never smears into the blurred background. Ground, walls and floors use painted grey textures
(cobble, siding, brick, plaster, planks, asphalt, grass, tiles) tinted by the palette colour, mapped in
metres so texel density stays constant. Outdoor sets get a far layer: hills, cypress and round trees,
optional snow-capped mountains (`old-town` has them) and painted cloud cards; fog colour = sky horizon
colour, so distance melts into the sky. Rendering costs ~2x the classic look; use `"look": "classic"` for
quick drafts if time matters.

## Word cues (the easy way to time anything)
Any time field — actor `actionStart`/`moveStart`/`moveEnd`, `actions[].at`, camera `at`, `shake[].at`,
`sfx[].at`, prop `anim.start`/`anim.end` — accepts either seconds from the start of the shot or a
**word cue**: `"@burst"` (first time "burst" is spoken in this shot), `"@the#2"` (2nd occurrence),
`"@burst+0.3"` / `"@burst-0.2"` (offset in seconds). Cues resolve to 0.05 s before the word is heard,
which is where reactions and impacts should land. Prefer cues over raw numbers: they survive voice
regeneration and you never need to account for the 0.25 s lead-in generated lines get.

## channel.json (optional, one level above episodes)
Reuse across episodes so the channel looks consistent: copy its fields into each new episode.
```jsonc
{ "name": "Pocket Money Club", "niche": "money lessons for teens",
  "style": { "palette": "pastel-pop", "grain": 0.03 }, "captionStyle": { "highlight": "#ffd23f" },
  "characters": { "remy": { ... }, "nia": { ... } },          // character specs, as below
  "voice": { "cast": { "narrator": { "edge": "en-US-DavisNeural" }, "remy": { ... } }, "speed": 1.05 },
  "music": "playful" }
```

## Character spec

| field | values | notes |
|---|---|---|
| `skin`, `hair`, `outfit`, `pants`, `shoes`, `eyeColor` | CSS colours | outfit must contrast with skin and with the set (see departments.md) |
| `hat` | `none` `cap` `beanie` `fedora` `bowler` `tophat` | `hatColor` sets its colour |
| `build` | `slim` `regular` `round` `broad` | silhouette differentiator #1 |
| `height` | 0.7–1.3 | silhouette differentiator #2 (kids ≈ 0.75) |
| `headSize` | 0.8–1.3 | bigger = cuter/younger |
| `mustache`, `beard`, `glasses`, `blush` | booleans | |
| `hairStyle` | `short` (default) `bun` `ponytail` `puffs` `long` | silhouette differentiator #3 — siblings in the same uniform need it |

## Shot

```jsonc
{
  "id": "s3",                         // stable id; voice files and critic notes refer to it
  "set": "shop",                      // street | shop | plaza | room | office | kitchen | park | void
                                      // plaza = cobbled square + grand building (hotel/bank/palace): "signText" names it
  "time": "golden",                   // day | golden | night | interior — picks a lighting preset; for
                                      // interior-warm or moody use "lighting": {"preset": ...} instead
  "lighting": { "preset": "moody",    // optional explicit preset: day golden night interior-warm moody
                "overrides": { "hemi": ["#8a9aff", "#30283a", 1.0], "key": ["#ffc48a", 3.0, [-4, 6, 3]] } },
                // overrides replace preset parts: sky [top,bottom], hemi [sky,ground,intensity],
                // key [colour,intensity,[x,y,z]], rim [colour,intensity], fog [colour,near,far],
                // practicals (lamp intensity). Raise hemi intensity if faces go too dark.
  "line": { "speaker": "milo", "text": "So I opened a shop with zero customers.", "speed": 1.0 },
  "duration": 2.5,                    // optional; normally derived from the voice line (+0.6 s padding)
  "title": "Day 1",                   // optional yellow title card (use on the hook shot); "\n" for 2 lines
  "titleY": 0.16,                     // title card vertical position (0 top … 1 bottom)
  "signText": "BEANS & CO",           // shop set: sign text
  "screenText": "$0.00",              // office set: monitor text
  "posterText": "★",                  // room/office/kitchen: framed picture text
  "actors": [ { ...actor... } ],
  "props":  [ { ...prop... } ],
  "camera": { ...camera... },
  "transition": "flash",              // white flash at the cut — use on time jumps
  "shake": [ { "at": 2.17, "amount": 1.5 } ],   // camera kick on impacts (seconds within the shot)
  "musicStop": true,                  // the twist: music cuts to a low drone + sting here
  "sfx": [ { "name": "crash", "at": 2.15, "gain": 1.0 }, { "file": "/abs/door.wav", "at": 0.4 } ]
}
```

### Actor

```jsonc
{
  "id": "milo",                 // key into "characters"
  "pos": [0, 0, 0],             // start position
  "to": [3, 0, 0],              // with walk/run: end position
  "moveStart": 0, "moveEnd": 2, // seconds within the shot (default: whole shot)
  "action": "talk",
  "actionStart": "@wow",        // seconds or word cue; when the action begins (poses ease in over ~0.3 s)
  "actions": [ { "action": "think", "at": 0 }, { "action": "celebrate", "at": "@sweet" } ],  // sequence instead of one action
  "easeWalk": true,             // walk/run: ease in/out of the move (false = constant speed)
  "face": "camera",             // camera | left | right | away | path | <actor id> | degrees (walks default to "path")
  "gesture": true               // hand gestures while speaking (default true)
}
```

Actions: `idle` `talk` `walk` `run` `wave` `point` `shrug` `jump` `surprised` `sit` `think`
`facepalm` `celebrate` `sad`. The **speaker's mouth always follows their voice**, whatever the action, and
everyone blinks and breathes. Only the shot's `line.speaker` lip-syncs.

### Props

`{ "type": ..., "pos": [x,y,z], "rot": degrees, "scale": 1, "color": "#..." }`

| type | extra fields |
|---|---|
| `crate`, `tree`, `lamp`, `car`, `bench`, `table` | `color` |
| `sign`, `poster`, `newspaper`, `screen` | `text` (use `\n` for lines), `w`, `h`, `bg`, `fg` |
| `box` | `w`, `h`, `d`, `color` — a generic block for anything else |
| `cylinder`, `sphere` | `r`, `h`, `color` — tanks, towers, boulders, balls |
| `wave` | `w`, `h`, `color` — a rolling blob of liquid (floods, slime, crowds of anything) |

**Prop animation** — any prop can move, turn, grow, bob and spin during its shot:
```jsonc
{ "type": "wave", "pos": [-14, 0, 0.5], "w": 10, "h": 3, "color": "#5a3214",
  "anim": { "to": [4, 0, 0.5], "start": 0.2, "end": 3.6,   // seconds within the shot
            "ease": "linear",                               // inout (default) | out | linear
            "rotTo": 160, "spin": 90,                       // degrees; spin = degrees per second
            "tiltTo": 18,                                   // roll in degrees (toppling things)
            "scaleTo": 4.6, "scaleAxes": [0, 1, 0],         // grow (here: only upward)
            "bob": 0.15 } }                                 // floating bob in metres
```
Use it for set pieces: a tank tipping (`tiltTo`), a wave rising (`scaleTo` on y) then rolling
(`to`), debris swept along (`to` + `spin` + `bob`), a sign dropping in (`pos` high → `to` low, `ease: "out"`).

Text auto-fits the prop: up to ~4 short lines work if `h` is tall enough (the texture follows the
prop's w:h). For more text, use several props. Text props are the cheapest storytelling device you have: a newspaper headline, a price on a
screen, a sign on a door. Use them for the payoff.

### Camera

```jsonc
{
  "shot": "medium",          // establishing | wide | medium-wide | medium | closeup | extreme | over-shoulder | top
  "target": "milo",          // actor id, or [x,y,z], or use "targets": ["milo","rosa"] / "all" for a two-shot
  "over": "rosa",            // with over-shoulder: whose shoulder
  "angle": -20,              // degrees around the target (0 = front, + = camera to the right)
  "low": true, "high": true, // low angle = powerful/heroic, high angle = small/vulnerable
  "lens": 35,                // mm; defaults 24 wide, 35 medium, 50 close
  "distance": 3.2,           // override shot distance
  "height": 0.5,             // raise/lower the camera relative to the target (metres)
  "move": "push-in",         // static | push-in | pull-out | orbit | pan-left | pan-right | crane-up | crane-down | punch-in | handheld
  "amount": 0.6,             // strength of the move (push-in: final distance factor; orbit/pan: degrees/metres)
  "at": 1.2,                 // punch-in: when (s) the snap zoom happens — put it on the key word
  "handheld": 0.25,          // 0 = locked off; default 0.25 adds a little life
  "focus": "milo",           // depth of field focuses on the camera target by default; an actor id or metres overrides
  "aperture": 1,             // per-shot blur strength (0 sharp, 1.5 dreamy); overrides style.dof
  "dutch": 8                 // roll in degrees for unease
}
```

## Timeline rules
- **Audio-first mode** (voice.json written by ingest_audio.py): every shot's start and length come
  from the voiceover; `duration` is ignored and shot ids must match `voice/phrases.md`.
- Shots play back to back with hard cuts; the episode fades in from and out to black.
- Shot length = voice length + 0.25 s lead + 0.35 s tail unless `duration` is set. Silent shots
  default to 2 s — give them a `duration`.
- Captions are generated from the voice word timings (real timings from ElevenLabs/Edge,
  estimated for Piper) and burned in, 3 words at a time, active word highlighted.
