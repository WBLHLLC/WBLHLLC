"""ClipsRus Today story renderer (v2).

One continuous narration (no gaps between sentences), word-synced captions,
slow pans/zooms on archival images, crossfades, and a quiet ambient bed.

Usage:
    python tools/render_story.py briefs/day01-great-smog.json

Narration: if the brief's "audio" file exists (e.g. a voiceover you made in vidIQ /
ElevenLabs), it is used as-is. Otherwise the whole script is read by edge-tts in ONE
take with the brief's "voice". Word timings come from faster-whisper.
"""
import argparse
import asyncio
import difflib
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
XF = 0.5  # crossfade seconds
ROOT = Path(__file__).resolve().parent.parent


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"Command failed:\n{' '.join(map(str, cmd))}\n{r.stderr[-3000:]}")
    return r.stdout


def duration(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "default=nw=1:nk=1", path]).strip())


def font(size):
    for f in ["C:/Windows/Fonts/ariblk.ttf", "C:/Windows/Fonts/arialbd.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


# ---------- narration + timing ----------

def make_narration(text, voice, rate, out):
    import ssl
    import edge_tts
    ca = os.environ.get("CLIPSRUS_CA")  # only needed behind a TLS-inspecting proxy
    if ca:
        import edge_tts.communicate as c
        c.SSL_CTX = ssl.create_default_context(cafile=ca)
    asyncio.run(edge_tts.Communicate(text, voice, rate=rate).save(str(out)))


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def word_times(audio, script_words):
    """Whisper word timestamps mapped back onto the script's own words."""
    import numpy as np
    from faster_whisper import WhisperModel
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(audio), "-f", "s16le", "-ac", "1",
                          "-ar", "16000", "-"], capture_output=True).stdout
    pcm = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    model = WhisperModel("base.en", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(pcm, word_timestamps=True)
    heard = [(w.word.strip(), float(w.start), float(w.end)) for s in segs for w in s.words]
    a = [norm(w) for w in script_words]
    b = [norm(w[0]) for w in heard]
    times = [None] * len(script_words)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            times[blk.a + k] = heard[blk.b + k][1:]
    # fill gaps by interpolation
    total = duration(audio)
    known = [i for i, t in enumerate(times) if t]
    if not known:
        sys.exit("Could not align narration to script.")
    for i in range(len(times)):
        if times[i]:
            continue
        prev = max([k for k in known if k < i], default=None)
        nxt = min([k for k in known if k > i], default=None)
        t0 = times[prev][1] if prev is not None else 0.0
        t1 = times[nxt][0] if nxt is not None else total
        lo, hi = (prev if prev is not None else -1), (nxt if nxt is not None else len(times))
        frac = (i - lo) / (hi - lo)
        st = t0 + (t1 - t0) * frac
        times[i] = (st, st + 0.2)
    return times


# ---------- stills ----------

def load_crop(scene):
    im = Image.open(ROOT / scene["image"]).convert("RGB")
    if scene.get("crop"):
        l, t, r, b = scene["crop"]
        w, h = im.size
        im = im.crop((int(l * w), int(t * h), int(r * w), int(b * h)))
    return im


def still(scene, dst, label):
    """2x-size still (for smooth zoompan): blurred fill + large foreground, or a text card."""
    S = 2
    im = load_crop(scene)
    bg = im.copy()
    s = max(W * S / bg.width, H * S / bg.height)
    bg = bg.resize((math.ceil(bg.width * s), math.ceil(bg.height * s)))
    bg = bg.crop(((bg.width - W * S) // 2, (bg.height - H * S) // 2,
                  (bg.width - W * S) // 2 + W * S, (bg.height - H * S) // 2 + H * S))
    card = scene.get("card")
    bg = bg.filter(ImageFilter.GaussianBlur(30 * S)).point(lambda p: int(p * (0.30 if card else 0.45)))
    d = ImageDraw.Draw(bg)
    if card:
        y = int(H * S * 0.30)
        for txt, size, col in card:
            f = font(size * S)
            while d.textlength(txt, font=f) > W * S * 0.86:
                size -= 4
                f = font(size * S)
            d.text(((W * S - d.textlength(txt, font=f)) / 2, y), txt, font=f, fill=col,
                   stroke_width=5 * S, stroke_fill=(0, 0, 0))
            y += int(size * S * 1.3)
    else:
        fh = int(H * S * 0.60)
        fg = im.resize((int(im.width * fh / im.height), fh))
        if fg.width < W * S * 1.15:  # keep it big enough to pan across
            fw = int(W * S * 1.15)
            fg = im.resize((fw, int(im.height * fw / im.width)))
        bg.paste(fg, ((W * S - fg.width) // 2, int(H * S * 0.42) - fg.height // 2))
    if label:
        f = font(46 * S)
        tw = d.textlength(label, font=f)
        d.rounded_rectangle(((W * S - tw) / 2 - 30 * S, 150 * S, (W * S + tw) / 2 + 30 * S, 230 * S),
                            radius=14 * S, fill=(0, 0, 0))
        d.text(((W * S - tw) / 2, 162 * S), label, font=f, fill=(255, 205, 90))
    bg.save(dst, quality=93)


def clip(i, img, dur, dst):
    frames = int(math.ceil(dur * FPS))
    mode = i % 4
    z = {0: "1+0.10*on/{n}", 1: "1.10-0.10*on/{n}", 2: "1.08", 3: "1.08"}[mode].format(n=frames)
    x = {0: "iw/2-(iw/zoom/2)", 1: "iw/2-(iw/zoom/2)",
         2: f"(iw-iw/zoom)*on/{frames}", 3: f"(iw-iw/zoom)*(1-on/{frames})"}[mode]
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", img, "-vf",
         f"zoompan=z='{z}':x='{x}':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS},format=yuv420p",
         "-frames:v", frames, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", dst])


# ---------- captions (ASS, word-highlight) ----------

def ass_time(t):
    t = max(0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def captions(words, times, dst):
    head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
            "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
            "Alignment, MarginL, MarginR, MarginV, Encoding\n"
            "Style: Cap,Arial Black,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,7,3,"
            "2,70,70,430,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    # group into chunks of <=3 words, breaking after punctuation
    chunks, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        if len(cur) == 3 or re.search(r"[.,!?;:…]$", w):
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    lines = []
    for ci, ch in enumerate(chunks):
        chunk_end = times[chunks[ci + 1][0]][0] if ci + 1 < len(chunks) else times[ch[-1]][1] + 0.4
        chunk_end = min(chunk_end, times[ch[-1]][1] + 0.6)
        for k, wi in enumerate(ch):
            st = times[wi][0]
            en = times[ch[k + 1]][0] if k + 1 < len(ch) else chunk_end
            txt = " ".join(("{\\c&H5ACDFF&}" + re.sub(r"[{}]", "", words[j]).upper() + "{\\c&HFFFFFF&}")
                           if j == wi else re.sub(r"[{}]", "", words[j]).upper() for j in ch)
            lines.append(f"Dialogue: 0,{ass_time(st)},{ass_time(en)},Cap,,0,0,0,,{txt}")
    Path(dst).write_text(head + "\n".join(lines) + "\n", encoding="utf-8")


# ---------- main ----------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("brief")
    a = ap.parse_args()
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found. Run tools/setup.ps1 first.")
    brief = json.loads(Path(a.brief).read_text(encoding="utf-8"))
    slug = re.sub(r"[^a-z0-9]+", "-", brief["id"].lower()).strip("-")
    work = ROOT / "output" / f"_work_{slug}"
    work.mkdir(parents=True, exist_ok=True)
    scenes = brief["scenes"]

    # 1. narration, one take
    audio = ROOT / brief["audio"] if brief.get("audio") else None
    if not (audio and audio.exists()):
        audio = work / "narration.mp3"
        script = " ".join(s["text"] for s in scenes)
        make_narration(script, brief.get("voice", "en-US-AndrewMultilingualNeural"),
                       brief.get("rate", "+0%"), audio)
        print("Narration: edge-tts", brief.get("voice"))
    total = duration(audio)

    # 2. word timings -> scene boundaries
    words, owner = [], []
    for si, s in enumerate(scenes):
        for w in s["text"].split():
            words.append(w)
            owner.append(si)
    times = word_times(audio, words)
    starts = []
    for si in range(len(scenes)):
        first = owner.index(si)
        starts.append(0.0 if si == 0 else max(0.0, times[first][0] - 0.25))
    end_total = total + 1.2
    bounds = starts[1:] + [end_total]

    # 3. scene clips (each extended by XF so crossfades don't eat time)
    parts = []
    for i, s in enumerate(scenes):
        img = work / f"s{i}.jpg"
        still(s, img, s.get("label"))
        dur = bounds[i] - starts[i] + (XF if i < len(scenes) - 1 else 0)
        out = work / f"s{i}.mp4"
        clip(i, img, dur, out)
        parts.append((out, bounds[i] - starts[i]))

    # 4. crossfade chain
    inputs, fl, last, off = [], [], "0:v", 0.0
    for i, (p, _) in enumerate(parts):
        inputs += ["-i", p]
    for i in range(1, len(parts)):
        off += parts[i - 1][1]
        fl.append(f"[{last}][{i}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{i}]")
        last = f"x{i}"
    video = work / "video.mp4"
    if fl:
        run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fl), "-map", f"[{last}]",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", video])
    else:
        shutil.copy(parts[0][0], video)

    # 5. captions + audio mix (narration + quiet ambience + optional music)
    ass = work / "captions.ass"
    captions(words, times, ass)
    final = ROOT / "output" / f"{slug}.mp4"
    music = brief.get("music")
    amb = brief.get("ambience", True)
    ins = ["-i", video, "-i", audio]
    mix = ["[1:a]aresample=44100,apad[n]"]
    labels = ["[n]"]
    if amb:
        ins += ["-f", "lavfi", "-t", f"{end_total:.2f}", "-i", "anoisesrc=color=brown:amplitude=0.5:r=44100"]
        mix.append(f"[2:a]lowpass=f=300,volume=0.10,"
                   f"afade=t=in:d=1.5,afade=t=out:st={end_total-1.5:.2f}:d=1.5[amb]")
        labels.append("[amb]")
    if music and (ROOT / music).exists():
        idx = 3 if amb else 2
        ins += ["-stream_loop", "-1", "-i", ROOT / music]
        mix.append(f"[{idx}:a]volume=0.10,afade=t=out:st={end_total-2:.2f}:d=2[m]")
        labels.append("[m]")
    mix.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0:duration=first[a]")
    sub = str(ass).replace("\\", "/").replace(":", "\\:")
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex",
         f"[0:v]subtitles='{sub}'[v];" + ";".join(mix),
         "-map", "[v]", "-map", "[a]", "-t", f"{end_total:.2f}", "-c:v", "libx264", "-preset", "medium",
         "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", final])

    meta = ROOT / "output" / f"{slug}.txt"
    meta.write_text(f"TITLE: {brief.get('title', '')}\n\nDESCRIPTION:\n{brief.get('description', '')}\n\n"
                    f"TAGS: {', '.join(brief.get('tags', []))}\n", encoding="utf-8")
    print(f"Done: {final}  ({duration(final):.1f}s)\nUpload text: {meta}")


if __name__ == "__main__":
    main()
