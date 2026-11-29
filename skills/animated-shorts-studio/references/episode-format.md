# episode.json — format reference

The engine renders exactly what this file says. Units are metres; the ground is y = 0;
the camera's default "front" looks from +z toward −z. Sets put their backdrop around z = −4,
so stage actors between z = −2 and z = 2 and x = −3 and x = 3.

A complete working example lives in `examples/episode.json`.

## Top level

```jsonc
{
  "title": "The Shop With Zero Customers",
  "format": { "width": 1080, "height": 1920, "fps": 30 },   // defaults shown
  "style": {
    "palette": "warm-retro",     // warm-retro | pastel-pop | noir | sunny-suburb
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

## Character spec

| field | values | notes |
|---|---|---|
| `skin`, `hair`, `outfit`, `pants`, `shoes`, `eyeColor` | CSS colours | outfit must contrast with skin and with the set (see departments.md) |
| `hat` | `none` `cap` `beanie` `fedora` `bowler` `tophat` | `hatColor` sets its colour |
| `build` | `slim` `regular` `round` `broad` | silhouette differentiator #1 |
| `height` | 0.7–1.3 | silhouette differentiator #2 (kids ≈ 0.75) |
| `headSize` | 0.8–1.3 | bigger = cuter/younger |
| `mustache`, `beard`, `glasses`, `blush` | booleans | |

## Shot

```jsonc
{
  "id": "s3",                         // stable id; voice files and critic notes refer to it
  "set": "shop",                      // street | shop | room | office | kitchen | park | void
  "time": "golden",                   // day | golden | night | interior  (picks a lighting preset)
  "lighting": { "preset": "moody" },  // optional explicit preset: day golden night interior-warm moody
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
  "actionStart": 0.4,           // seconds; when one-off actions (wave, jump, surprised…) begin
  "face": "camera",             // camera | left | right | away | path | <actor id> | degrees
  "gesture": true               // hand gestures while speaking (default true)
}
```

Actions: `idle` `talk` `walk` `run` `wave` `point` `shrug` `jump` `surprised` `sit` `think`
`celebrate` `sad`. The **speaker's mouth always follows their voice**, whatever the action, and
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

Text props are the cheapest storytelling device you have: a newspaper headline, a price on a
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
  "move": "push-in",         // static | push-in | pull-out | orbit | pan-left | pan-right | crane-up | crane-down | punch-in | handheld
  "amount": 0.6,             // strength of the move (push-in: final distance factor; orbit/pan: degrees/metres)
  "at": 1.2,                 // punch-in: when (s) the snap zoom happens — put it on the key word
  "handheld": 0.25,          // 0 = locked off; default 0.25 adds a little life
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
