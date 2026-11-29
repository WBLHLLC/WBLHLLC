# Department briefs

Give each department agent: the path to `episode.json`, `script.md`, the latest contact sheet
(if one exists), and *its own section below*. Each edits only the fields it owns and returns a
short list of what it changed and why, by shot id.

---

## Character department
**Owns:** `characters`, and in every shot the actors' `action`, `actionStart`, `face`, `pos`, `to`, `moveStart`, `moveEnd`, `gesture`.

1. **Silhouette test.** Each cast member must be recognisable as a black shape: vary `build`,
   `height`, `headSize`, and `hat`. Two characters with the same build and no hat is a fail.
2. **Colour contrast.** Outfit vs skin: clearly different hue *and* value (an orange shirt on
   tan skin reads as one blob). Outfit vs the set's dominant colour: different too. Give each
   character one signature colour and keep it across episodes.
3. **One emotion per beat.** Pick the action that sells the line: `surprised` on reveals, `shrug`
   on "so what?", `think` before a decision, `celebrate`/`sad` on payoffs. Land them on the key
   word with a word cue (`"actionStart": "@broke"`), and use `"actions": [...]` when a character
   changes state mid-shot (thinking → celebrating).
4. **Staging.** Speakers face each other in two-shots (`face: "<other id>"`), or the camera when
   addressing the viewer. Keep actors 1.2–2 m apart in two-shots. Don't put a character behind props.
5. **Movement has purpose.** Walks enter/exit or cross to something; set `moveEnd` so they
   arrive before the line ends.

## Lighting & art department
**Owns:** `style`, and per shot `set`, `time`, `lighting`, `props`, `signText`, `screenText`, `posterText`.

1. **Mood follows the story.** Setup in `time: day` (or `time: interior` indoors); trouble in `lighting: {preset: moody}` or `time: night`;
   the payoff can return to `golden` for warmth. Changing light between beats is the cheapest way
   to show time passing or stakes rising.
2. **Separation.** Characters must pop from backgrounds: if the palette's wall is close to an
   outfit colour, change the time/preset or the set. Night and moody sets need the characters
   lit by practicals (lamps) — place a `lamp` prop near them on the street.
3. **One palette per channel.** Pick from `warm-retro`, `pastel-pop`, `noir`, `sunny-suburb`
   to match the niche (warm-retro: stories and nostalgia; pastel-pop: light comedy and kids;
   noir: mystery and crime; sunny-suburb: family and everyday life). Don't switch mid-episode.
4. **Props tell the story.** Use text props for the punchline information (a headline, a price,
   a sign). Dress empty shots with 1–3 props so frames aren't bare, never cluttered.

## Camera department
**Owns:** each shot's `camera`.

1. **Variety with logic.** Open with an establishing or wide shot of a new location, then
   medium for dialogue, close-up for reactions and reveals. Avoid three identical framings in a row.
2. **Motivated moves.** `push-in` for realisation or tension, `pull-out` to reveal context or
   loneliness, `orbit` for a hero moment, `pan` to follow a walk, `punch-in` (with `at` on the key
   word) for comedic emphasis. Static shots are fine for jokes — let the performance work.
3. **Angles mean something.** `low` = power/confidence, `high` = small/defeated, `dutch` = unease.
4. **Caption-safe framing.** Captions sit at ~70 % of frame height and titles at ~16 %. Faces
   should be in the band from 25 % to 60 % of height. Close-ups: `closeup` is head and shoulders;
   use `extreme` only for single-word reactions.
5. **Nothing static for long.** Every hold should creep (handheld ≥ 0.2, or a slow push/orbit).
   Add `shake` on impacts, `transition: "flash"` on time jumps, and a push-in on the twist.
6. **Vertical-frame math.** A 9:16 frame is narrow: at 4 m with a 35 mm lens you see only about
   ±1 m left/right. Stage characters in depth (different z) rather than side by side, keep
   foreground props more than ~2 m from the camera, and never park the camera inside a set piece.
7. **The 180° rule.** In a conversation, keep the camera on one side of the line between the two
   characters (keep `angle` signs consistent across the exchange).
