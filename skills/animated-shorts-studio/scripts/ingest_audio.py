#!/usr/bin/env python3
"""Audio-first mode: time an episode to a voiceover the user recorded (e.g. in ElevenLabs).

    python3 scripts/ingest_audio.py voiceover.mp3 shorts/<slug>/voice [--script script.txt] [--episode shorts/<slug>/episode.json]

The user's audio is never edited or re-timed — the picture is timed to it.
1. Word timings: faster-whisper word timestamps if installed (pip install faster-whisper);
   the script text (if given) replaces the recognised words so captions are spelled right.
   Without whisper, script words are spread over speech segments found by silence detection.
2. Words are grouped into phrases (one shot each) at sentence ends; phrases shorter than
   --min-shot are merged forward, longer than --max-shot are split at commas.
3. Shot boundaries sit in the middle of the pauses, so shots tile the whole track exactly.

Writes <outdir>/voice.json (mode "track") and, if --episode does not exist yet, a skeleton
episode.json with one narrated shot per phrase for you to stage. Shot ids must stay as written:
render.mjs takes every shot's timing from voice.json.
"""
import argparse, difflib, json, math, re, shutil, subprocess, sys
from pathlib import Path

import numpy as np

SR = 16000


def decode(path, sr=SR):
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32)


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def whisper_words(audio):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return None
    model = WhisperModel("small.en", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(audio, word_timestamps=True, vad_filter=False)
    out = []
    for s in segs:
        for w in s.words or []:
            out.append({"w": w.word.strip(), "start": float(w.start), "end": float(w.end)})
    return out


def speech_segments(audio, thresh_db=-38, min_sil=0.18):
    hop = int(SR * 0.01)
    n = len(audio) // hop
    rms = np.sqrt(np.mean(audio[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms / (rms.max() + 1e-12))
    on = db > thresh_db
    segs, start, quiet = [], None, 0
    for i, v in enumerate(on):
        if v:
            if start is None: start = i
            quiet = 0
        elif start is not None:
            quiet += 1
            if quiet * 0.01 >= min_sil:
                segs.append((start * 0.01, (i - quiet + 1) * 0.01)); start, quiet = None, 0
    if start is not None: segs.append((start * 0.01, n * 0.01))
    return segs


def syllables(w):
    w = norm(w)
    if re.fullmatch(r"\d+", w): return max(2, len(w))
    return max(1, len(re.findall(r"[aeiouy]+", w)) - (1 if w.endswith("e") and len(w) > 3 else 0))


def spread_script(script_words, segs):
    """No ASR: lay script words across detected speech by syllable weight."""
    total = sum(e - s for s, e in segs) or 1
    weights = [syllables(w) + (1.5 if re.search(r"[.!?]$", w) else 0.6 if re.search(r"[,;:]$", w) else 0) for w in script_words]
    W = sum(weights)
    def at(x):  # map cumulative speech time -> absolute time
        for s, e in segs:
            if x <= e - s: return s + x
            x -= e - s
        return segs[-1][1]
    out, acc = [], 0.0
    for w, k in zip(script_words, weights):
        d = k / W * total
        out.append({"w": w, "start": at(acc), "end": at(acc + d * 0.9)}); acc += d
    return out


def align_script(asr, script_words):
    """Give script words the timings of the recognised words they match."""
    a, b = [norm(w["w"]) for w in asr], [norm(w) for w in script_words]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    times = [None] * len(b)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            times[blk.b + k] = (asr[blk.a + k]["start"], asr[blk.a + k]["end"])
    # interpolate gaps between known neighbours
    known = [i for i, t in enumerate(times) if t]
    if not known: return None
    for i in range(len(times)):
        if times[i]: continue
        lo = max([k for k in known if k < i], default=None); hi = min([k for k in known if k > i], default=None)
        s = times[lo][1] if lo is not None else 0.0
        e = times[hi][0] if hi is not None else times[lo][1] + 0.4
        span = (hi if hi is not None else len(times)) - (lo if lo is not None else -1)
        pos = i - (lo if lo is not None else -1)
        t0 = s + (e - s) * (pos - 1) / span; t1 = s + (e - s) * pos / span
        times[i] = (t0, t1)
    return [{"w": w, "start": t[0], "end": t[1]} for w, t in zip(script_words, times)]


def phrases(words, min_shot, max_shot):
    groups, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r"[.!?…]['\"”]?$", w["w"]): groups.append(cur); cur = []
    if cur: groups.append(cur)
    # split long phrases at commas
    out = []
    for g in groups:
        while g and g[-1]["end"] - g[0]["start"] > max_shot:
            cut = None
            for i, w in enumerate(g[:-1]):
                if re.search(r"[,;:—-]$", w["w"]) and w["end"] - g[0]["start"] >= min_shot: cut = i
            if cut is None:
                mid = g[0]["start"] + (g[-1]["end"] - g[0]["start"]) / 2
                cut = max(0, min(len(g) - 2, next(i for i, w in enumerate(g) if w["end"] >= mid)))
            out.append(g[: cut + 1]); g = g[cut + 1:]
        if g: out.append(g)
    # merge short phrases forward
    merged = []
    for g in out:
        if merged and (merged[-1][-1]["end"] - merged[-1][0]["start"]) < min_shot:
            merged[-1] = merged[-1] + g
        else:
            merged.append(g)
    if len(merged) > 1 and merged[-1][-1]["end"] - merged[-1][0]["start"] < min_shot * 0.7:
        merged[-2] += merged.pop()
    return merged


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio"); ap.add_argument("outdir")
    ap.add_argument("--script", help="text file with the exact narration (recommended)")
    ap.add_argument("--episode", help="episode.json path; a skeleton is written if it does not exist")
    ap.add_argument("--speaker", default="narrator", help="who speaks (a character id makes them lip-sync)")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--min-shot", type=float, default=1.3)
    ap.add_argument("--max-shot", type=float, default=4.5)
    a = ap.parse_args()

    src = Path(a.audio).resolve()
    out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)
    track = out / ("voiceover" + src.suffix.lower())
    if src != track.resolve(): shutil.copyfile(src, track)  # keep the user's file byte-for-byte
    audio = decode(track)
    total = len(audio) / SR
    script_words = Path(a.script).read_text().split() if a.script else None

    asr = whisper_words(audio)
    if asr and script_words:
        words, method = align_script(asr, script_words) or asr, "whisper+script"
    elif asr:
        words, method = asr, "whisper"
    elif script_words:
        words, method = spread_script(script_words, speech_segments(audio) or [(0, total)]), "script+silence"
    else:
        sys.exit("No speech recogniser (pip install faster-whisper) and no --script given. Claude can't hear audio: provide the script text.")

    groups = phrases(words, a.min_shot, a.max_shot)
    # envelope for lip-sync (per frame, 0..1)
    hop = SR // a.fps; nfr = math.ceil(total * a.fps)
    pad = np.zeros(nfr * hop, dtype=np.float32); pad[: len(audio)] = audio[: nfr * hop]
    env = np.sqrt(np.mean(pad.reshape(nfr, hop) ** 2, axis=1)); env = env / (env.max() + 1e-9)
    env = np.where(env < 0.06, 0, np.minimum(1, env ** 0.6))

    shots, bounds = {}, []
    for i, g in enumerate(groups):
        start = 0.0 if i == 0 else (groups[i - 1][-1]["end"] + g[0]["start"]) / 2
        end = total if i == len(groups) - 1 else (g[-1]["end"] + groups[i + 1][0]["start"]) / 2
        # snap to frames so shots tile the timeline exactly
        start, end = round(start * a.fps) / a.fps, round(end * a.fps) / a.fps
        bounds.append((start, end))
        sid = f"s{i + 1}"
        f0, f1 = int(round(start * a.fps)), int(round(end * a.fps))
        shots[sid] = {"start": start, "end": end, "duration": round(end - start, 4),
                      "text": " ".join(w["w"] for w in g),
                      "words": [{"w": w["w"].strip("\"'“”()"), "start": round(w["start"] - start, 3), "end": round(w["end"] - start, 3)} for w in g],
                      "envelope": [round(float(v), 3) for v in env[f0:f1]]}
    vj = {"mode": "track", "track": str(track.resolve()), "duration": round(total, 4), "fps": a.fps,
          "speaker": a.speaker, "method": method, "shots": shots}
    (out / "voice.json").write_text(json.dumps(vj))

    lines = [f"| {sid} | {s['start']:.2f}–{s['end']:.2f} | {s['duration']:.2f}s | {s['text']} |" for sid, s in shots.items()]
    (out / "phrases.md").write_text("| shot | time | length | words |\n|---|---|---|---|\n" + "\n".join(lines) + "\n")

    if a.episode and not Path(a.episode).exists():
        ep = {"title": "", "format": {"width": 1080, "height": 1920, "fps": a.fps}, "style": {"palette": "warm-retro"},
              "captions": True, "characters": {},
              "shots": [{"id": sid, "line": {"speaker": a.speaker, "text": s["text"]}, "set": "void", "actors": [], "camera": {"shot": "medium"}}
                        for sid, s in shots.items()]}
        Path(a.episode).parent.mkdir(parents=True, exist_ok=True)
        Path(a.episode).write_text(json.dumps(ep, indent=2))
    print(json.dumps({"voice_json": str(out / "voice.json"), "method": method, "seconds": round(total, 2),
                      "shots": len(shots), "phrases": str(out / "phrases.md")}))


if __name__ == "__main__":
    main()
