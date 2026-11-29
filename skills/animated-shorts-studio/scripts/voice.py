#!/usr/bin/env python3
"""Generate voice lines for an episode and measure them for lip-sync + captions.

    python3 scripts/voice.py ep/episode.json ep/voice            # auto engine
    python3 scripts/voice.py ep/episode.json ep/voice --engine piper

Writes <outdir>/<shot_id>.wav for every shot with a `line`, and <outdir>/voice.json:
    {"engine": "...", "shots": {"s1": {"file", "duration", "envelope": [0..1 per frame], "words": [{w,start,end}]}}}

Engines, tried in this order with --engine auto:
  elevenlabs  needs ELEVENLABS_API_KEY; best quality; real word timings
  edge        free Microsoft neural voices (pip install edge-tts); real word timings
  piper       free, fully offline (pip install piper-tts); voices auto-download
  silent      no audio; durations estimated, so you can still preview timing
Per-character voices come from episode["voice"]["cast"][speaker][engine].
"""
import argparse, asyncio, base64, json, math, os, re, shutil, subprocess, sys, urllib.request, wave
from pathlib import Path

FPS_DEFAULT = 30
DEFAULT_CAST = {  # sensible defaults per slot; override in episode.voice.cast
    "edge": ["en-US-GuyNeural", "en-US-JennyNeural", "en-US-DavisNeural", "en-US-AriaNeural", "en-GB-RyanNeural"],
    "piper": ["en_US-ryan-high", "en_US-amy-medium", "en_US-joe-medium", "en_US-lessac-medium", "en_GB-alan-medium"],
    "elevenlabs": ["pNInz6obpgDQGcFmaJgB", "EXAVITQu4vr4xnSDxMaL", "TxGEqnHWrfWFTfGW9XjX", "21m00Tcm4TlvDq8ikWAM", "ErXwobaYiN019PkySvjV"],
}
PIPER_DIR = Path(os.environ.get("PIPER_VOICES", Path.home() / ".cache" / "piper"))


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"{cmd[0]} failed: {r.stderr[-400:]}")
    return r


def to_wav(src, dst):
    sh(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-ac", "1", "-ar", "24000", "-sample_fmt", "s16", str(dst)])


def measure(wav_path, fps):
    with wave.open(str(wav_path)) as w:
        sr, n = w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    import array
    a = array.array("h", raw)
    hop = sr // fps
    env = []
    for i in range(0, len(a), hop):
        seg = a[i:i + hop]
        env.append(math.sqrt(sum(x * x for x in seg) / max(1, len(seg))) / 32768 if seg else 0)
    peak = max(env) or 1
    # shape: gate noise, compress so syllables read as open/close on a cartoon mouth
    env = [0 if v / peak < 0.06 else min(1.0, (v / peak) ** 0.6) for v in env]
    # trim trailing/leading silence for duration
    return n / sr, [round(v, 3) for v in env]


def estimate_words(text, dur):
    ws = text.split()
    weights = [len(re.sub(r"[^\w']", "", w)) + 2 + (3 if re.search(r"[.,!?;:]$", w) else 0) for w in ws]
    total, t, out = sum(weights) or 1, 0.0, []
    for w, k in zip(ws, weights):
        d = k / total * dur
        out.append({"w": w.strip("\"'()"), "start": round(t, 3), "end": round(t + d * 0.92, 3)})
        t += d
    return out


def chars_to_words(chars, starts, ends):
    words, cur, s = [], "", None
    for c, a, b in zip(chars, starts, ends):
        if c.isspace():
            if cur: words.append({"w": cur, "start": s, "end": prev_end}); cur = ""
            continue
        if not cur: s = a
        cur += c; prev_end = b
    if cur: words.append({"w": cur, "start": s, "end": prev_end})
    return words


# ---------------- engines ----------------
def tts_elevenlabs(text, voice_id, out_mp3):
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key: raise RuntimeError("ELEVENLABS_API_KEY not set")
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps",
        data=json.dumps({"text": text, "model_id": os.environ.get("ELEVENLABS_MODEL", "eleven_multilingual_v2")}).encode(),
        headers={"xi-api-key": key, "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        d = json.load(r)
    Path(out_mp3).write_bytes(base64.b64decode(d["audio_base64"]))
    al = d.get("alignment") or {}
    return chars_to_words(al.get("characters", []), al.get("character_start_times_seconds", []), al.get("character_end_times_seconds", []))


def tts_edge(text, voice, out_mp3):
    import edge_tts
    async def run():
        words = []
        try:
            com = edge_tts.Communicate(text, voice, boundary="WordBoundary")
        except TypeError:
            com = edge_tts.Communicate(text, voice)
        with open(out_mp3, "wb") as f:
            async for ch in com.stream():
                if ch["type"] == "audio": f.write(ch["data"])
                elif ch["type"] == "WordBoundary":
                    s = ch["offset"] / 1e7; words.append({"w": ch["text"], "start": round(s, 3), "end": round(s + ch["duration"] / 1e7, 3)})
        return words
    words = asyncio.run(run())
    if os.path.getsize(out_mp3) == 0: raise RuntimeError("edge-tts returned no audio")
    return words


def piper_model(name):
    PIPER_DIR.mkdir(parents=True, exist_ok=True)
    onnx = PIPER_DIR / f"{name}.onnx"
    if not onnx.exists():
        lang, rest = name.split("-", 1); spk, q = rest.rsplit("-", 1); fam = lang.split("_")[0]
        base = f"https://huggingface.co/rhasspy/piper-voices/resolve/main/{fam}/{lang}/{spk}/{q}/{name}"
        for ext in (".onnx", ".onnx.json"):
            print(f"  downloading piper voice {name}{ext}", file=sys.stderr)
            urllib.request.urlretrieve(base + ext, PIPER_DIR / f"{name}{ext}")
    return onnx


def tts_piper(text, voice, out_wav):
    exe = shutil.which("piper")
    if not exe: raise RuntimeError("piper not installed (pip install piper-tts)")
    r = subprocess.run([exe, "-m", str(piper_model(voice)), "-f", str(out_wav)], input=text, capture_output=True, text=True)
    if r.returncode != 0 or not Path(out_wav).exists(): raise RuntimeError(r.stderr[-300:])
    return []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode"); ap.add_argument("outdir")
    ap.add_argument("--engine", default="auto", choices=["auto", "elevenlabs", "edge", "piper", "silent"])
    ap.add_argument("--only", help="comma list of shot ids to (re)generate")
    a = ap.parse_args()
    ep = json.loads(Path(a.episode).read_text())
    fps = ep.get("format", {}).get("fps", FPS_DEFAULT)
    out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)
    vj = out / "voice.json"
    prev = json.loads(vj.read_text()) if vj.exists() else {"shots": {}}
    only = set(a.only.split(",")) if a.only else None
    cast_cfg = ep.get("voice", {}).get("cast", {})
    speakers = []
    for s in ep["shots"]:
        sp = (s.get("line") or {}).get("speaker")
        if sp and sp not in speakers: speakers.append(sp)

    order = [a.engine] if a.engine != "auto" else (["elevenlabs"] if os.environ.get("ELEVENLABS_API_KEY") else []) + ["edge", "piper", "silent"]
    result, used, dead = {"shots": dict(prev.get("shots", {}))}, set(), set()
    for i, s in enumerate(ep["shots"]):
        sid = s.get("id", f"s{i+1}"); line = s.get("line")
        if not line or not line.get("text"): continue
        if only and sid not in only: continue
        text, sp = line["text"], line.get("speaker", "narrator")
        slot = speakers.index(sp) if sp in speakers else 0
        err = None
        for eng in [e for e in order if e not in dead]:
            try:
                voice = (cast_cfg.get(sp, {}) or {}).get(eng) or DEFAULT_CAST.get(eng, [""])[slot % 5]
                wav = out / f"{sid}.wav"
                if eng == "silent":
                    dur = len(text.split()) / 2.6
                    result["shots"][sid] = {"file": None, "duration": round(dur, 3), "envelope": None, "words": estimate_words(text, dur), "engine": "silent"}
                    used.add(eng); break
                tmp = out / f"{sid}.raw"
                if eng == "elevenlabs": words = tts_elevenlabs(text, voice, tmp)
                elif eng == "edge": words = tts_edge(text, voice, tmp)
                else: words = tts_piper(text, voice, tmp)
                speed = float(line.get("speed", ep.get("voice", {}).get("speed", 1.0)))
                if abs(speed - 1.0) > 0.01:
                    sh(["ffmpeg", "-loglevel", "error", "-y", "-i", str(tmp), "-filter:a", f"atempo={speed}", str(out / f"{sid}.sped.wav")])
                    os.replace(out / f"{sid}.sped.wav", tmp); words = [{**w, "start": w["start"] / speed, "end": w["end"] / speed} for w in words]
                to_wav(tmp, wav); tmp.unlink(missing_ok=True)
                dur, env = measure(wav, fps)
                result["shots"][sid] = {"file": str(wav.resolve()), "duration": round(dur, 3), "envelope": env,
                                        "words": words or estimate_words(text, dur), "engine": eng, "voice": voice}
                used.add(eng); break
            except Exception as e:  # fall through to the next engine, and stop retrying it for later lines
                err = e; dead.add(eng); print(f"  [{sid}] {eng} failed, skipping it from now on: {str(e)[:160]}", file=sys.stderr)
        else:
            raise SystemExit(f"no voice engine worked for {sid}: {err}")
        print(f"  {sid} ({sp}) {result['shots'][sid]['engine']}: {result['shots'][sid]['duration']:.2f}s", file=sys.stderr)
    result["engine"] = ",".join(sorted(used)) or prev.get("engine")
    vj.write_text(json.dumps(result))
    print(json.dumps({"voice_json": str(vj), "engines": result["engine"], "lines": len(result["shots"])}))


if __name__ == "__main__":
    main()
