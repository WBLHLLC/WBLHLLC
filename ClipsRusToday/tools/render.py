"""ClipsRus Today Short renderer.

Turns a brief (briefs/*.json) into a finished 1080x1920 Short:
narration (edge-tts, free) + slow-zoom archival images + bold captions + optional music.

Usage:
    python tools/render.py briefs/day01.json
    python tools/render.py briefs/day01.json --no-tts     # silent test render
"""
import argparse
import asyncio
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageFilter, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
ROOT = Path(__file__).resolve().parent.parent
DEFAULT_VOICE = "en-US-GuyNeural"


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"Command failed:\n{' '.join(map(str, cmd))}\n{r.stderr[-2000:]}")
    return r.stdout


def duration(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
               "-of", "default=nw=1:nk=1", str(path)])
    return float(out.strip())


async def tts(text, voice, rate, out_mp3):
    import edge_tts
    await edge_tts.Communicate(text, voice, rate=rate).save(str(out_mp3))


def fit_image(src, dst):
    """Cover 1080x1920 with a blurred fill behind the full image (no awkward crops)."""
    im = Image.open(src).convert("RGB")
    if im.size == (W, H):  # full-frame cards are used as-is
        im.save(dst, quality=95)
        return
    bg = im.copy()
    s = max(W / bg.width, H / bg.height)
    bg = bg.resize((math.ceil(bg.width * s), math.ceil(bg.height * s)))
    bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2,
                  (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
    bg = bg.filter(ImageFilter.GaussianBlur(40)).point(lambda p: int(p * 0.45))
    s = min(W / im.width, (H * 0.62) / im.height)
    fg = im.resize((int(im.width * s), int(im.height * s)))
    bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
    bg.save(dst, quality=95)


def placeholder(dst, label):
    im = Image.new("RGB", (W, H), (30, 26, 22))
    d = ImageDraw.Draw(im)
    d.text((80, H // 2), f"[image: {label}]", fill=(200, 190, 170), font=font(48))
    im.save(dst)


def font(size):
    for f in ["C:/Windows/Fonts/ariblk.ttf", "C:/Windows/Fonts/arialbd.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def caption_png(text, dst):
    """Bold white caption with black outline, lower-middle of frame."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = font(78)
    words, lines, cur = text.upper().split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) > W - 160 and cur:
            lines.append(cur)
            cur = w
        else:
            cur = t
    lines.append(cur)
    y = int(H * 0.70)
    for ln in lines:
        x = (W - d.textlength(ln, font=f)) / 2
        d.text((x, y), ln, font=f, fill=(255, 255, 255), stroke_width=8, stroke_fill=(0, 0, 0))
        y += 96
    im.save(dst)


def chunks(text, n=3):
    words = text.split()
    return [" ".join(words[i:i + n]) for i in range(0, len(words), n)]


def render_scene(i, scene, work, voice, rate, no_tts):
    text = scene["text"]
    audio = work / f"s{i}.mp3"
    if no_tts:
        dur = max(1.5, len(text.split()) / 2.6)
        run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
             "-t", f"{dur:.2f}", str(audio)])
    else:
        asyncio.run(tts(text, voice, rate, audio))
    dur = duration(audio) + 0.15

    img = work / f"s{i}.jpg"
    src = ROOT / scene.get("image", "")
    if scene.get("image") and src.exists():
        fit_image(src, img)
    else:
        placeholder(img, scene.get("image") or scene.get("visual", "missing"))

    # caption chunks, timed by word share
    caps = chunks(text)
    total_words = len(text.split())
    inputs, filters, t = ["-i", str(img)], [], 0.0
    frames = int(dur * FPS)
    zoom_dir = "min(zoom+0.0006,1.12)" if i % 2 == 0 else "if(eq(on,0),1.12,max(zoom-0.0006,1.0))"
    filters.append(f"[0:v]scale={W*2}:{H*2},zoompan=z='{zoom_dir}':x='iw/2-(iw/zoom/2)':"
                   f"y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS}[base]")
    last = "base"
    for k, c in enumerate(caps):
        png = work / f"s{i}_c{k}.png"
        caption_png(c, png)
        inputs += ["-i", str(png)]
        span = dur * len(c.split()) / total_words
        filters.append(f"[{last}][{k+1}:v]overlay=0:0:enable='between(t,{t:.2f},{t+span:.2f})'[v{k}]")
        last, t = f"v{k}", t + span
    out = work / f"s{i}.mp4"
    run(["ffmpeg", "-y", *inputs, "-i", str(audio), "-filter_complex", ";".join(filters),
         "-map", f"[{last}]", "-map", f"{len(caps)+1}:a", "-t", f"{dur:.2f}",
         "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS),
         "-c:a", "aac", "-ar", "44100", "-ac", "2", str(out)])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("brief")
    ap.add_argument("--no-tts", action="store_true")
    a = ap.parse_args()
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found. Run tools/setup.ps1 first.")

    brief = json.loads(Path(a.brief).read_text(encoding="utf-8"))
    slug = re.sub(r"[^a-z0-9]+", "-", brief["id"].lower()).strip("-")
    work = ROOT / "output" / f"_work_{slug}"
    work.mkdir(parents=True, exist_ok=True)
    voice = brief.get("voice", DEFAULT_VOICE)
    rate = brief.get("rate", "+0%")

    parts = [render_scene(i, s, work, voice, rate, a.no_tts) for i, s in enumerate(brief["scenes"])]
    lst = work / "list.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")
    joined = work / "joined.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(joined)])

    final = ROOT / "output" / f"{slug}.mp4"
    music = brief.get("music")
    if music and (ROOT / music).exists():
        run(["ffmpeg", "-y", "-i", str(joined), "-stream_loop", "-1", "-i", str(ROOT / music),
             "-filter_complex", "[1:a]volume=0.12[m];[0:a][m]amix=inputs=2:duration=first[a]",
             "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", str(final)])
    else:
        shutil.copy(joined, final)

    meta = ROOT / "output" / f"{slug}.txt"
    meta.write_text(f"TITLE: {brief.get('title','')}\n\nDESCRIPTION:\n{brief.get('description','')}\n\n"
                    f"TAGS: {', '.join(brief.get('tags', []))}\n", encoding="utf-8")
    print(f"Done: {final}  ({duration(final):.1f}s)\nUpload text: {meta}")


if __name__ == "__main__":
    main()
