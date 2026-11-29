#!/usr/bin/env python3
"""Mix voice + music + sound effects onto a rendered video, then QA the result.

    python3 scripts/assemble.py ep/final/video.mp4 ep/final/timeline.json ep/final/final.mp4 \
        --episode ep/episode.json [--music playful|mystery|epic|warm|none|<file.mp3>] [--music-level -6]

Level rules (the voice is the star, and it is never edited or re-timed):
- Voice stem = the user's voiceover track (audio-first mode) or the generated lines placed at
  their shot times.
- Music sits at --music-level dB (default -6 dB = 50 %) below the voice's gated RMS. It stops on
  the first shot with "musicStop": true (the twist), where a low drone and a sting take over.
- SFX come from each shot's "sfx": [{"name": "whoosh", "at": 0.0, "gain": 1.0}] (or "file":
  path). They sit at the same level as the music, with peaks capped at 0.7x the voice peak.
- One linear gain to about -14 LUFS plus a -1 dBFS peak limiter goes on the whole mix — no
  ducking or compression, so the voice/music ratio stays exactly as set.
- QA: reports frozen spans (>= 0.4 s) and black frames in the video.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sound  # noqa: E402

SR = sound.SR


def decode(path):
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).astype(np.float64)


def gated_rms(x):
    hop = SR // 20; n = len(x) // hop
    if n == 0: return 1e-9
    r = np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, axis=1))
    gate = r > r.max() * 10 ** (-40 / 20)
    return float(np.sqrt(np.mean(r[gate] ** 2))) if gate.any() else 1e-9


def db(x): return 20 * np.log10(max(x, 1e-12))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("timeline"); ap.add_argument("out")
    ap.add_argument("--episode"); ap.add_argument("--music", default="none")
    ap.add_argument("--music-level", type=float, default=-6.0)
    ap.add_argument("--sfx-level", type=float, default=-6.0)
    ap.add_argument("--music-volume", type=float, help=argparse.SUPPRESS)  # old flag, ignored: levels are locked to the voice
    a = ap.parse_args()
    tl = json.loads(Path(a.timeline).read_text())
    ep = json.loads(Path(a.episode).read_text()) if a.episode else {"shots": []}
    total = float(tl["total"]); N = int(round(total * SR))
    by_id = {s.get("id"): s for s in ep.get("shots", [])}

    # ---- voice stem ----
    voice = np.zeros(N)
    if tl.get("track"):
        v = decode(tl["track"]); voice[: min(N, len(v))] = v[:N]
    for s in tl["shots"]:
        if s.get("audio"):
            sound.place(voice, decode(s["audio"]), s["start"] + s.get("voiceOffset", 0))
    has_voice = np.abs(voice).max() > 1e-4
    v_rms, v_peak = gated_rms(voice), float(np.abs(voice).max() or 1)

    # ---- music stem ----
    stop_at = next((s["start"] for s in tl["shots"] if (by_id.get(s["id"], {}).get("musicStop") or s.get("musicStop"))), None)
    music = np.zeros(N)
    if a.music and a.music != "none":
        if Path(a.music).exists():
            m = decode(a.music); reps = int(np.ceil(N / max(1, len(m)))); music = np.tile(m, reps)[:N]
            if stop_at is not None: i = int(stop_at * SR); f = int(0.12 * SR); music[i:i + f] *= np.linspace(1, 0, len(music[i:i + f])); music[i + f:] = 0
            music[-SR:] *= np.linspace(1, 0, min(SR, N))
        else:
            music = sound.music(a.music, total, stop_at)[:N]
            music = np.pad(music, (0, N - len(music)))

    # ---- sfx stem ----
    sfx = np.zeros(N)
    if stop_at is not None and (a.music != "none"): sound.place(sfx, sound.sfx("sting"), stop_at)
    for s in tl["shots"]:
        for fx in (s.get("sfx") if "sfx" in s else by_id.get(s["id"], {}).get("sfx")) or []:  # timeline has word cues resolved
            clip = decode(fx["file"]) if fx.get("file") else sound.sfx(fx["name"])
            sound.place(sfx, clip * float(fx.get("gain", 1.0)), s["start"] + float(fx.get("at", 0)))

    # ---- level lock ----
    ref = v_rms if has_voice else 0.1
    if np.abs(music).max() > 0: music *= ref * 10 ** (a.music_level / 20) / gated_rms(music)
    if np.abs(sfx).max() > 0:
        sfx *= ref * 10 ** (a.sfx_level / 20) / gated_rms(sfx)
        cap = 0.7 * (v_peak if has_voice else 0.5)
        if np.abs(sfx).max() > cap: sfx *= cap / np.abs(sfx).max()
    mix = voice + music + sfx
    report = {"voice_rms_db": round(db(v_rms), 1) if has_voice else None,
              "music_vs_voice_db": round(db(gated_rms(music)) - db(v_rms), 1) if np.abs(music).max() > 0 and has_voice else None,
              "sfx_vs_voice_db": round(db(gated_rms(sfx)) - db(v_rms), 1) if np.abs(sfx).max() > 0 and has_voice else None}

    tmp = Path(a.out).with_suffix(".mix.wav"); sound.write_wav(tmp, np.clip(mix, -1, 1))
    # measure loudness, then one linear gain + peak limiter
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(tmp), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    lufs = float(m[-1]) if m else -20.0
    gain = -14.0 - lufs
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", a.video, "-i", str(tmp),
                        "-filter_complex", f"[1:a]volume={gain:.2f}dB,alimiter=limit=0.891:attack=5:release=50:level=false[a]",
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                        "-t", f"{total:.3f}", "-movflags", "+faststart", a.out], capture_output=True, text=True)
    tmp.unlink(missing_ok=True)
    if r.returncode != 0: sys.exit(r.stderr[-1500:])

    # ---- QA: frozen spans and black frames ----
    q = subprocess.run(["ffmpeg", "-hide_banner", "-i", a.out, "-vf", "freezedetect=n=0.002:d=0.4,blackdetect=d=0.1:pix_th=0.08", "-an", "-f", "null", "-"], capture_output=True, text=True)
    frozen = re.findall(r"freeze_start: ([\d.]+).*?\n.*?freeze_duration: ([\d.]+)", q.stderr, re.S)
    black = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", q.stderr)
    black = [b for b in black if float(b[0]) > 0.35 and float(b[1]) < total - 0.45]  # ignore intended fade in/out
    report.update({"final": a.out, "seconds": round(total, 2), "loudness_gain_db": round(gain, 1),
                   "qa_frozen_spans": [f"{float(s):.2f}s for {float(d):.2f}s" for s, d in frozen],
                   "qa_black_spans": [f"{float(s):.2f}-{float(e):.2f}s" for s, e in black]})
    print(json.dumps(report))


if __name__ == "__main__":
    main()
