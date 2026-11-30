#!/usr/bin/env python3
"""One command, one finished 2D explainer Short. Built so Claude's context stays tiny: Claude
writes a ~15-line short.json (title + narration + topic); this script does the rest locally.

    python3 scripts/flat_short.py shorts/<slug>/short.json shorts/<slug>/out [--voiceover vo.mp3]
                                  [--engine auto|elevenlabs|edge|piper|silent] [--scale 1] [--stills-only]

short.json:
    {
      "title": "The Jellyfish That Resets Time",
      "topic": "ocean animals",            # picks the place + colours (or set "place")
      "place": "ocean",                    # ocean lab space forest city desert history home sky farm
      "seed": 7,                           # change it for a different art direction
      "script": "One creature can cheat death forever. ...",
      "hero": "🪼",                        # the story's main emoji: title card + final stamp
      "icons": {"polyp": "🪸", "tissue": "🫧"},  # extra keyword -> emoji for this topic (5-10 is plenty)
      "music": "mystery",                  # playful mystery epic warm none
      "captions": true,
      "host": {"coat": "#e9eef5", "hair": "#2b1d14", "hairStyle": "bun", "glasses": true, "skin": "#f3d3b5"},
      "voice": {"piper": "en_US-ryan-high", "edge": "en-US-GuyNeural", "elevenlabs": "<voice_id>", "speed": 1.05},
      "shots": {"s3": {"template": "versus", "left": "OLD AGE", "right": "SICKNESS", "icon": "⏰", "icon2": "⚠️"}}
    }

Steps: voice (or the user's --voiceover, never re-timed) -> word timings + shot cuts at pauses
(ingest_audio.py, 1.4-3.0 s shots) -> automatic storyboard (template, label, emoji icon per shot)
-> board.json -> render2d.mjs -> assemble.py (music + SFX at -6 dB under the voice) -> final.mp4.
Edit board.json (or short.json "shots") and re-run with --from-board to change any shot.
"""
import argparse, json, os, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

STOP = set("""a an the and or but so of to in on at by for with from as is are was were be been being it its it's this that these those
there here than then they them their he she his her we our you your i me my not no yes do does did done have has had will would can could
just very really into onto over under up down out about after before when while what which who whom whose how why all any each every
more most some such only own same too also even still yet ever never one like""".split())

# keyword -> emoji. Longest match wins; plural "s" is stripped before lookup.
ICONS = {
    "jellyfish": "🪼", "fish": "🐟", "shark": "🦈", "whale": "🐋", "octopus": "🐙", "crab": "🦀", "shrimp": "🦐", "turtle": "🐢",
    "ocean": "🌊", "sea": "🌊", "wave": "🌊", "water": "💧", "drop": "💧", "rain": "🌧️", "ice": "🧊", "snow": "❄️", "cold": "🥶",
    "sun": "☀️", "hot": "🔥", "heat": "🔥", "fire": "🔥", "burn": "🔥", "explode": "💥", "explosion": "💥", "bomb": "💣", "boom": "💥",
    "moon": "🌙", "star": "⭐", "planet": "🪐", "space": "🚀", "rocket": "🚀", "earth": "🌍", "world": "🌍", "globe": "🌍",
    "time": "⏰", "clock": "⏰", "old": "👴", "age": "⏳", "year": "📅", "day": "📅", "forever": "♾️", "immortal": "♾️", "infinite": "♾️",
    "die": "💀", "death": "💀", "dead": "💀", "kill": "💀", "sick": "🤒", "sickness": "🤒", "virus": "🦠", "germ": "🦠", "disease": "🦠",
    "cell": "🧫", "body": "🧍", "brain": "🧠", "heart": "❤️", "blood": "🩸", "bone": "🦴", "eye": "👁️", "tooth": "🦷", "dna": "🧬", "gene": "🧬",
    "baby": "👶", "egg": "🥚", "grow": "🌱", "root": "🌱", "seed": "🌱", "plant": "🪴", "tree": "🌳", "forest": "🌲", "flower": "🌸", "leaf": "🍃",
    "butterfly": "🦋", "bee": "🐝", "ant": "🐜", "spider": "🕷️", "snake": "🐍", "frog": "🐸", "bird": "🐦", "eagle": "🦅", "owl": "🦉",
    "dog": "🐕", "cat": "🐈", "mouse": "🐁", "rat": "🐀", "cow": "🐄", "pig": "🐖", "horse": "🐎", "lion": "🦁", "tiger": "🐅", "bear": "🐻",
    "elephant": "🐘", "monkey": "🐒", "wombat": "🦫", "poop": "💩", "cube": "🧊", "square": "🟥",
    "money": "💰", "dollar": "💵", "cash": "💵", "rich": "🤑", "gold": "🪙", "coin": "🪙", "bank": "🏦", "price": "🏷️", "cost": "💸", "pay": "💳",
    "sell": "🏷️", "sold": "🏷️", "buy": "🛒", "shop": "🏪", "store": "🏪", "business": "💼", "job": "💼", "work": "💼", "boss": "👔",
    "phone": "📱", "call": "📞", "missed": "📵", "text": "💬", "message": "💬", "email": "📧", "computer": "💻", "robot": "🤖", "ai": "🤖",
    "idea": "💡", "light": "💡", "science": "🔬", "scientist": "🧑‍🔬", "lab": "🧪", "test": "🧪", "experiment": "🧪", "magnet": "🧲",
    "king": "👑", "queen": "👑", "crown": "👑", "castle": "🏰", "war": "⚔️", "sword": "⚔️", "army": "🪖", "soldier": "🪖", "ship": "🚢",
    "boat": "⛵", "car": "🚗", "train": "🚆", "plane": "✈️", "fly": "🪽", "wing": "🪽", "house": "🏠", "home": "🏠", "city": "🏙️", "tower": "🗼",
    "law": "⚖️", "police": "👮", "jail": "🔒", "prison": "🔒", "secret": "🤫", "lie": "🤥", "scam": "🎭", "trick": "🎩", "magic": "🪄",
    "food": "🍔", "eat": "🍽️", "pizza": "🍕", "sugar": "🍬", "candy": "🍬", "salt": "🧂", "coffee": "☕", "milk": "🥛", "bread": "🍞",
    "win": "🏆", "winner": "🏆", "lose": "📉", "growth": "📈", "rise": "📈", "fall": "📉", "danger": "⚠️", "warning": "⚠️", "risk": "⚠️",
    "question": "❓", "why": "❓", "mystery": "🕵️", "detective": "🕵️", "fast": "⚡", "speed": "⚡", "electric": "⚡", "lightning": "⚡",
    "loud": "📢", "sound": "🔊", "music": "🎵", "sleep": "😴", "dream": "💭", "happy": "😄", "sad": "😢", "angry": "😠", "scared": "😱",
    "shrink": "🔻", "tiny": "🔬", "small": "🤏", "huge": "🦣", "giant": "🦣", "big": "🦣", "blob": "🫧", "bubble": "🫧", "transform": "🔄",
    "change": "🔄", "become": "🔄", "back": "🔙", "again": "🔁", "reset": "🔁", "new": "✨", "map": "🗺️", "book": "📖", "paper": "📜",
}
PLACE_BY_TOPIC = [("ocean", "ocean sea fish whale shark jellyfish octopus coral reef"), ("space", "space planet star moon galaxy galaxies astronaut rocket mars"),
                  ("lab", "science lab cell body brain dna chemistry experiment medicine virus"), ("forest", "forest animal tree jungle nature bird insect"),
                  ("city", "city business money phone shop work office tech"), ("desert", "desert sand egypt pyramid camel"),
                  ("history", "history ancient king queen war empire rome medieval castle"), ("farm", "farm cow food plant crop"), ("home", "home family kitchen")]
# art directions: colour sets the engine reads. seed + place choose one; every Short looks a little different.
ARTS = [
    {"accent": "#4fe3c1", "caption": "#ffd23f", "dark": "#141a2e", "dark2": "#1f2742", "pop": "#ff4f8b", "pop2": "#ff77a8", "vsTop": "#7b5cff", "vsBottom": "#21d4e8", "stamp": "#ff3b5c"},
    {"accent": "#ffd23f", "caption": "#4fe3c1", "dark": "#1b1426", "dark2": "#2a2040", "pop": "#ff8a3d", "pop2": "#ffa766", "vsTop": "#ff5f6d", "vsBottom": "#ffc371", "stamp": "#e63946"},
    {"accent": "#ff7ab6", "caption": "#ffe14d", "dark": "#0f2027", "dark2": "#1c3640", "pop": "#2ec4b6", "pop2": "#5fd8cc", "vsTop": "#3a86ff", "vsBottom": "#8338ec", "stamp": "#ff006e"},
    {"accent": "#a5ff6b", "caption": "#ffb703", "dark": "#1a1a1a", "dark2": "#2a2a2a", "pop": "#fb5607", "pop2": "#ff8040", "vsTop": "#06d6a0", "vsBottom": "#118ab2", "stamp": "#ef476f"},
]
HOSTS = {  # default presenter per place (the channel can fix one in short.json "host")
    "lab": {"coat": "#eef3f8", "hairStyle": "bun", "glasses": True}, "ocean": {"coat": "#eef3f8", "hairStyle": "bun", "glasses": True},
    "space": {"coat": "#e8ecf2", "hairStyle": "short"}, "history": {"coat": "#8a5a35", "shirt": "#f1e4c8", "hairStyle": "short", "pocket": False},
    "forest": {"coat": "#6b8f4e", "shirt": "#f1e4c8", "hairStyle": "short", "hat": "explorer"}, "desert": {"coat": "#c9a46a", "hairStyle": "short", "hat": "explorer"},
    "city": {"coat": "#2f4b7c", "shirt": "#ffffff", "hairStyle": "short", "pocket": False}, "farm": {"coat": "#4f7fbf", "hairStyle": "short", "hat": "cap", "hatColor": "#d94f3d"},
}
TEMPLATES = {"title", "host", "closeup", "icon", "versus", "bigtext", "stamp"}
VS_WORDS = r"\b(vs|versus|instead|but|before|after|than|becomes|turns into|into|not|rather)\b"
NUM_WORDS = r"\b(\d[\d,.]*|hundred|thousand|million|billion|trillion|twice|half|double|triple|percent)\b"


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0: raise RuntimeError(f"failed: {' '.join(map(str, cmd))}\n{r.stderr[-1500:]}")  # main() turns it into a clean exit
    return r.stdout


def content_words(words):
    return [w for w in (re.sub(r"[^\w'-]", "", x).lower() for x in words) if w and w not in STOP and len(w) > 2]


def find_icon(words, exclude=()):
    best = None
    for w in words:
        k = re.sub(r"[^\w]", "", w.lower())
        cands = [k]
        if k.endswith("s"): cands.append(k[:-1])
        if k.endswith("es"): cands.append(k[:-2])
        # no "-ing" stripping: staring -> star, bearing -> bear. Add verb forms to short.json "icons" instead.
        for cand in cands:
            if cand in ICONS and ICONS[cand] not in exclude and (best is None or len(cand) > len(best)): best = cand
    return ICONS[best] if best else None


def label_for(words, n=2):
    cw = content_words(words)
    if not cw: return ""
    ranked = sorted(dict.fromkeys(cw), key=lambda w: (-(w in ICONS or w.rstrip("s") in ICONS), -len(w)))[:n]
    picked = [w for w in dict.fromkeys(cw) if w in ranked]
    while len(" ".join(picked)) > 18 and len(picked) > 1: picked.pop()
    return " ".join(picked).upper()


def storyboard(short, voice):
    seed = int(short.get("seed", 1)); topic = (short.get("topic") or short.get("title") or "").lower()
    # whole words with an optional plural: "sharks" matches shark, "research" no longer matches sea, "startup" not star
    place = short.get("place") or next((p for p, kws in PLACE_BY_TOPIC if any(re.search(rf"\b{k}(s|es)?\b", topic) for k in kws.split())), "lab")
    art = dict(ARTS[seed % len(ARTS)]); art.update({"place": place, "ink": "#141824", "grain": 0.06}); art.update(short.get("art", {}))
    host = {"skin": "#f3d3b5", "hair": "#2b1d14", **HOSTS.get(place, HOSTS["lab"]), **short.get("host", {})}
    ICONS.update({k.lower(): v for k, v in short.get("icons", {}).items()})
    hero = short.get("hero")
    ids = list(voice["shots"].keys()); shots = []; last = None; cycle = ["host", "icon", "host", "closeup", "icon", "bigtext"]; ci = seed
    for i, sid in enumerate(ids):
        v = voice["shots"][sid]; text = v["text"]; words = text.split(); low = text.lower()
        icon = find_icon(words); tpl = None; extra = {}
        if i == 0: tpl = "title"; icon = hero or icon
        elif i == len(ids) - 1: icon = icon or hero; tpl = "stamp" if icon else "bigtext"; extra["stamp"] = label_for(words, 1) or "WOW"
        elif re.search(VS_WORDS, text, re.I) and last != "versus":
            m = re.search(VS_WORDS, text, re.I); left, right = text[:m.start()].split(), text[m.end():].split()
            if content_words(left) and content_words(right):
                tpl = "versus"; extra = {"left": label_for(left, 2) or "BEFORE", "right": label_for(right, 2) or "AFTER",
                                         "icon": find_icon(left) or icon or "❓", "icon2": find_icon(right, exclude=(find_icon(left),)) or icon or "✨"}
        if not tpl and re.search(NUM_WORDS, text, re.I) and last != "bigtext" and len(words) <= 14: tpl = "bigtext"
        if not tpl:
            for _ in range(6):
                c = cycle[ci % len(cycle)]; ci += 1
                if c == last or (c == "icon" and not icon) or (c == "bigtext" and len(words) > 9): continue
                tpl = c; break
            tpl = tpl or "host"
        shot = {"id": sid, "start": v["start"], "duration": v["duration"], "template": tpl, "label": label_for(words),
                "icon": icon, "words": v["words"], "env": v.get("envelope", []),
                "bg": ["dots", "stripes", "burst"][(i + seed) % 3] if tpl in ("icon", "stamp") else None, **extra}
        shot["sfx"] = [{"name": {"title": "whoosh", "versus": "swish", "stamp": "thunk", "bigtext": "pop", "icon": "pop"}.get(tpl, "whoosh"), "at": 0.0, "gain": 0.8}]
        if tpl == "versus": shot["sfx"].append({"name": "pop", "at": round(v["duration"] * 0.27, 2), "gain": 0.7})
        if tpl == "stamp": shot["sfx"] = [{"name": "thunk", "at": round(min(0.6, v["duration"] * 0.4), 2), "gain": 0.9}]
        ov = short.get("shots", {}).get(sid, {})
        if not isinstance(ov, dict): raise RuntimeError(f'short.json "shots"."{sid}" must be an object like {{"icon": "🐙"}}')
        if "template" in ov and not isinstance(ov["template"], str): raise RuntimeError(f'short.json "shots"."{sid}"."template" must be a name like "versus"')
        if ov.get("template") and ov["template"] not in TEMPLATES:
            print(f"  warning: {sid} template '{ov['template']}' unknown (use {', '.join(sorted(TEMPLATES))}); kept '{tpl}'", file=sys.stderr)
            ov = {k: x for k, x in ov.items() if k != "template"}
        shot.update(ov)  # Claude's overrides win
        shots.append(shot); last = shot["template"]
    unknown = sorted(set(short.get("shots", {})) - set(ids))
    if unknown: print(f"  warning: overrides for {', '.join(unknown)} ignored: this narration has shots s1-s{len(ids)} (see storyboard.txt)", file=sys.stderr)
    if len(shots) > 1 and short.get("musicStop", True): shots[-1]["musicStop"] = True
    return {"title": short.get("title", ""), "fps": voice.get("fps", 30), "total": voice["duration"], "track": voice["track"],
            "captions": short.get("captions", True), "art": art, "host": host, "shots": shots}


def make_voice(short, out, engine):
    import voice as V
    text = (short.get("script") or "").strip(); vc = short.get("voice", {}); speed = float(vc.get("speed", 1.05))
    order = ["elevenlabs", "edge", "piper"] if engine == "auto" else [engine]
    for eng in order:
        try:
            if eng == "elevenlabs": raw = out / "narration.mp3"; V.tts_elevenlabs(text, vc.get("elevenlabs", V.DEFAULT_CAST["elevenlabs"][0]), raw)
            elif eng == "edge": raw = out / "narration.mp3"; V.tts_edge(text, vc.get("edge", "en-US-GuyNeural"), raw)
            elif eng == "piper": raw = out / "narration_raw.wav"; V.tts_piper(text, vc.get("piper", "en_US-ryan-high"), raw)
            else: raise RuntimeError("silent voice is not supported for flat shorts; use piper (free, offline)")
            filt = f"atempo={speed}" if abs(speed - 1) > 0.01 else "anull"
            run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(raw), "-af", filt, "-ar", "44100", "-ac", "1", str(out / "narration.wav")])
            print(f"  voice: {eng}", file=sys.stderr); return out / "narration.wav", eng
        except Exception as e:
            print(f"  voice engine {eng} failed: {str(e)[:160]}", file=sys.stderr)
    sys.exit("no voice engine worked: run setup.sh (installs piper + edge-tts) or pass --voiceover")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("short"); ap.add_argument("out")
    ap.add_argument("--voiceover", help="the user's own narration (never edited or re-timed)")
    ap.add_argument("--engine", default="auto", choices=["auto", "elevenlabs", "edge", "piper"])
    ap.add_argument("--scale", default="1"); ap.add_argument("--stills-only", action="store_true")
    ap.add_argument("--from-board", action="store_true", help="re-render from an edited out/board.json")
    ap.add_argument("--min-shot", default="1.4"); ap.add_argument("--max-shot", default="3.0")
    a = ap.parse_args()
    try: build(a)
    except RuntimeError as e: sys.exit(str(e))


def build(a):
    short = json.loads(Path(a.short).read_text()); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    if not isinstance(short, dict) or not isinstance(short.get("shots", {}), dict) or not isinstance(short.get("script") or "", str):
        raise RuntimeError('short.json must be an object with "script" as text and "shots" as an object (see the header of flat_short.py)')
    if not a.from_board and not a.voiceover and not (short.get("script") or "").strip():
        raise RuntimeError("short.json has no \"script\": write the narration (or pass --voiceover with your own recording)")
    board_p = out / "board.json"
    if not a.from_board:
        (out / "script.txt").write_text((short.get("script") or "").strip() + "\n")
        if a.voiceover:
            track = out / ("voiceover" + Path(a.voiceover).suffix); eng = "user voiceover"
            if not (track.exists() and track.resolve() == Path(a.voiceover).resolve()): shutil.copy(a.voiceover, track)
        else: track, eng = make_voice(short, out, a.engine)
        run([sys.executable, str(HERE / "ingest_audio.py"), str(track), str(out / "voice"), "--script", str(out / "script.txt"),
             "--min-shot", a.min_shot, "--max-shot", a.max_shot])
        voice = json.loads((out / "voice" / "voice.json").read_text())
        if not voice.get("shots"): raise RuntimeError("no speech found in the voice track, so there is nothing to cut to (is it silent or music only?)")
        board = storyboard(short, voice); board["voiceEngine"] = eng
        board_p.write_text(json.dumps(board, ensure_ascii=False, indent=1))
    board = json.loads(board_p.read_text())
    summary = [f"{s['id']} {s['template']:8} {s.get('icon') or ''} {s.get('label', '')}" for s in board["shots"]]
    (out / "storyboard.txt").write_text("\n".join(summary) + "\n")
    node = ["node", str(HERE / "render2d.mjs"), "--board", str(board_p), "--scale", a.scale]
    sheet = json.loads(run(node + ["--stills", str(out / "stills")]).strip().splitlines()[-1])["contact_sheet"]
    if a.stills_only:
        print(json.dumps({"board": str(board_p), "contact_sheet": sheet, "storyboard": str(out / "storyboard.txt")})); return
    run(node + ["--out", str(out / "video.mp4")])
    mix = run([sys.executable, str(HERE / "assemble.py"), str(out / "video.mp4"), str(out / "timeline.json"), str(out / "final.mp4"),
               "--episode", str(board_p), "--music", short.get("music", "mystery")])
    words = len((short.get("script") or "").split())
    print(json.dumps({"video": str(out / "final.mp4"), "contact_sheet": sheet, "seconds": round(board["total"], 1), "words": words,
                      "shots": len(board["shots"]), "place": board["art"]["place"], "voice": board.get("voiceEngine")}))
    print(mix.strip().splitlines()[-1] if mix.strip() else "", file=sys.stderr)


if __name__ == "__main__":
    main()
