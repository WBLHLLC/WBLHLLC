#!/usr/bin/env python3
"""Mix voice lines (and optional music / sound effects) onto a rendered video.

    python3 scripts/assemble.py ep/v3/video.mp4 ep/v3/timeline.json ep/v3/final.mp4 [--music bed.mp3] [--music-volume 0.12]

timeline.json is written by render.mjs next to the video. Each shot's audio file is
placed at (shot.start + shot.voiceOffset). Music is ducked under speech and faded out.
Optional sound effects: put "sfx": [{"file": "whoosh.wav", "at": 0.0, "volume": 0.8}]
on a shot in episode.json and pass --episode so they are mixed in at shot-relative times.
"""
import argparse, json, subprocess, sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("timeline"); ap.add_argument("out")
    ap.add_argument("--music"); ap.add_argument("--music-volume", type=float, default=0.12)
    ap.add_argument("--episode", help="episode.json, only needed for per-shot sfx")
    a = ap.parse_args()
    tl = json.loads(Path(a.timeline).read_text())
    ep = json.loads(Path(a.episode).read_text()) if a.episode else {"shots": []}
    sfx_by_id = {s.get("id"): s.get("sfx", []) for s in ep.get("shots", [])}

    inputs, parts, labels = ["-i", a.video], [], []
    idx = 1
    for s in tl["shots"]:
        if s.get("audio"):
            ms = int((s["start"] + s.get("voiceOffset", 0)) * 1000)
            inputs += ["-i", s["audio"]]
            parts.append(f"[{idx}:a]adelay={ms}|{ms},aformat=channel_layouts=stereo[v{idx}]"); labels.append(f"[v{idx}]"); idx += 1
        for fx in sfx_by_id.get(s["id"], []) or []:
            ms = int((s["start"] + fx.get("at", 0)) * 1000)
            inputs += ["-i", fx["file"]]
            parts.append(f"[{idx}:a]adelay={ms}|{ms},volume={fx.get('volume', 0.8)},aformat=channel_layouts=stereo[v{idx}]"); labels.append(f"[v{idx}]"); idx += 1
    if not labels and not a.music:
        print("no audio in timeline; copying video", file=sys.stderr)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", a.video, "-c", "copy", a.out], check=True); return
    total = tl["total"]
    speech = "".join(labels)
    if labels:
        parts.append(f"{speech}amix=inputs={len(labels)}:normalize=0:dropout_transition=0,apad=whole_dur={total}[speech]")
    if a.music:
        inputs += ["-stream_loop", "-1", "-i", a.music]
        m = idx
        parts.append(f"[{m}:a]aformat=channel_layouts=stereo,volume={a.music_volume},atrim=0:{total},afade=t=out:st={max(0, total - 1.2)}:d=1.2[mus]")
        if labels:
            parts.append("[speech]asplit[sp1][sp2]")
            parts.append("[mus][sp1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[duck]")
            parts.append("[sp2][duck]amix=inputs=2:normalize=0[mix]")
        else:
            parts.append("[mus]anull[mix]")
    else:
        parts.append("[speech]anull[mix]")
    parts.append("[mix]loudnorm=I=-14:TP=-1.5:LRA=11[aout]")  # platform-friendly loudness
    cmd = ["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(parts),
           "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{total:.3f}", "-movflags", "+faststart", a.out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(r.stderr[-1500:])
    print(json.dumps({"final": a.out, "seconds": round(total, 2), "voice_lines": len(labels)}))


if __name__ == "__main__":
    main()
