---
name: youtube-content-system
description: Use whenever building content for WB Legacy Holdings or its brands, including YouTube channels (faceless or AI-made), long-form story series, Shorts, scripts, titles, descriptions, tags, thumbnails, channel setup, or AI-generated video clips. Covers the 7-day monetization system (channel setup, keyword-led SEO, idea/script/description prompts, upload checklist) and the free AI video generators to use before paying for anything.
---

# YouTube Content System

Learned from two videos (Nov 2026):
1. "Free Claude AI Monetize My YouTube Channel In 7 Days (Full System)", E'Calm. https://youtu.be/ZxTudE4T5fw
2. "I Found 3 FREE & UNLIMITED AI Video Generators Nobody Is Talking About!", AI Jeffrey. https://youtu.be/25GT9sbPBgo

Apply this whenever we build content. The free-first rule: try the free tools in
`references/free-tools.md` before suggesting any paid tool, and say so when a step needs money.

## The core rule (why videos go viral)

YouTube has three jobs, in order: **reach** people (impressions), get the **click**
(title + thumbnail, about 65% of the result comes from the idea), and make them
**watch** (script and retention). Every piece of content we make is checked against all three.

Monetization target: 1,000 subscribers + 4,000 watch hours (long form). The fastest
route is a **serialized story**: one idea split into 10-20+ episodes, posted every
1-2 days, with one recurring main character and one playlist per series.

## 1. Channel setup (do once per channel)

1. Prefer an **aged Google account**. A new account has no history, so YouTube tests
   videos in "suggested" next to other people's videos instead of the home feed.
   The fix for a new account is optimization (tell YouTube what the channel is), not "warming up".
2. myaccount.google.com, then Security: turn on **2-step verification**.
3. YouTube, then Create a channel, then verify (selfie video or ID). Then youtube.com/verify with a phone
   number to unlock long uploads and custom thumbnails.
4. Branding: generate 10 name options, pick one, then 10 descriptions, then logo + banner
   (ChatGPT/any image model is good for images). Edit the prompt so the brand is unique.
   Keep the **main character image** made here; it is reused in every video.
5. Business email in About must be **different** from the channel login email.
6. Watermark: square, transparent "Subscribe" button, whole video.
7. Studio settings:
   - Upload defaults, Visibility: **Unlisted** (so nothing goes public before it's ready).
   - Channel, Advanced: "Made for kids" set to No (middle option); enable **auto-dubbing**.
   - Basic info, **channel keywords**: fill the ~500 characters with high-volume keywords
     from a keyword tool (vidIQ / TubeBuddy), **not** from AI guesses.

## 2. Idea (the click)

Prompt Claude for 10 ideas in the niche, modelled on what already works.
Pick ones that can run as a multi-episode series (e.g. "60 days surviving X").
Also mine Reddit and Quora for ideas. Check search volume in vidIQ: high volume is
fine even with high competition.

Idea prompt (adapt the niche):
```
You are a YouTube strategist for a [NICHE] channel. Give me 10 video ideas that can each
run as a 10-20 episode series. For each: a curiosity-driven title under 60 characters,
the hook in one line, why viewers will click, and how many episodes it supports.
Model them on formats already getting high views in this niche. Number them 1-10.
```

## 3. Script (the watch)

Keep **one pinned chat per series** so the story stays consistent.
Always send the full episode prompt again for each new episode; don't just say "next episode".

```
Write Episode [N] of the series from idea #[X]. Narrated story, [LENGTH] minutes.
Open with a hook in the first 10 seconds; end on a cliffhanger into Episode [N+1].
Keep the main character, setting and rules consistent with earlier episodes.
Plain narration only, no stage directions.
```
A human reads and corrects every script (paste into Google Docs) before production.

## 4. Production

**House style (all new videos, from 2026-12-01): the "ink look".** Produce every new video with the
`animated-shorts-studio` skill (repo `skills/animated-shorts-studio/`, desktop `~/.claude/skills/`)
in its default 3D ink look, with its critic loop and QA. Use the flat 2D lane only when the owner
asks for it. Any clip or image from an AI generator must use this style prompt so it matches:
> toon-shaded 3D cartoon, simple round-headed characters with dot eyes, thick dark ink outlines on every edge, flat colours with 2-3 tone cel shading, painted textures with dark seams, soft depth-of-field background blur, layered hills, trees and painted clouds, fog that melts into the sky, warm readable lighting, vertical 9:16

The routes below are for when the studio can't make a shot (e.g. realistic footage):

- **Free route:** make consistent character images first, then animate image-to-video
  (Google Flow, or the free generators in `references/free-tools.md`), then
  join the clips in CapCut (free). It's slower because of free-tier limits and queues.
- **Paid route (only with budget approval):** an all-in-one script-to-video tool
  (the video uses "Vsub", paid). Upload our own character; animate at least the first 30s.
- Export 60 fps; 2K if budget allows, else 1080p.
- Review the entire video before upload. AI makes errors (e.g. double faces), so regenerate them.

## 5. Thumbnail

House style: the thumbnail is the most expressive frame of our own ink-look video (`ffmpeg -ss <t>`),
or an image generated with the ink-look style prompt from section 4. Never a different art style.

Find 3 thumbnails from a similar channel that are doing well and **model** them (layout,
colour, emotion); never copy them. Swap in our main character (give an image model the
draft thumbnail + character image).

## 6. Upload checklist (every video)

1. Title from the idea step.
2. **Description is keyword-led.** Early search views on a new channel lead to Browse
   (home feed) views. Pick the main keyword + 6-7 related high-volume ones from vidIQ, then:
   ```
   Write a YouTube description for this video. Title: [TITLE]. Keywords to work in
   naturally: [KEYWORDS]. Script: [SCRIPT]. First 2 lines must hook and contain the main
   keyword. Then a 3-4 sentence summary, then 3-5 relevant hashtags.
   ```
3. Thumbnail.
4. Playlist: create one per series (title + description = series title); every episode goes in it.
5. Show more: altered/synthetic content = **Yes** (doesn't hurt reach).
6. Tags: more vidIQ keywords. Category: match the content (e.g. Entertainment).
7. Save as **Unlisted**, then set the video **language**, wait for full processing (HD),
   then publish. Publishing before processing finishes loses early viewers.

## 7. Cadence

Have the first ~5 episodes ready before launch; release every 1-2 days to build
momentum and channel history. Shorts are a second growth lever (YouTube pushes them hard).

## Caveats to tell the user

- Results claimed in the videos (views, RPM, earnings) are the creators' own claims, not verified.
- The free generators change terms often; check the site before relying on its limits.
- Follow YouTube's policies on AI/"inauthentic" mass-produced content: add real story value
  and human editing, and disclose synthetic content.
