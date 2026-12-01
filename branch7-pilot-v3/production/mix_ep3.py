import numpy as np, subprocess, wave, json
T = json.load(open("timeline_ep3.json")); SR = 44100; N = int(SR * (T["total"] + 0.5))
vo = np.zeros(N); fx = np.zeros(N); mus = np.zeros(N); rng = np.random.default_rng(5)
def load(f):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16) / 32768.0
def add(b, s, t, g=1.0):
    i = int(t * SR); j = min(len(b), i + len(s))
    if i < 0: s = s[-i:]; i = 0
    if i < len(b): b[i:j] += s[:j - i] * g
note = lambda m: 440 * 2 ** ((m - 69) / 12)
def env(n, a=0.01, r=0.05):
    e = np.ones(n); ai = max(1, int(a * SR)); ri = max(1, int(r * SR)); e[:ai] = np.linspace(0, 1, ai); e[-ri:] = np.linspace(1, 0, ri); return e
def tone(f, d, a=0.3, decay=4, kind="sin"):
    n = int(SR * d); tt = np.arange(n) / SR; ph = 2 * np.pi * f * tt
    return (np.sin(ph) if kind == "sin" else np.sign(np.sin(ph)) * 0.5) * np.exp(-tt * decay) * a
def sweep(f0, f1, d, a=0.3, decay=3):
    n = int(SR * d); tt = np.arange(n) / SR; f = np.linspace(f0, f1, n); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * decay) * a
def bell(f, d=1.2, a=0.25):
    n = int(SR * d); tt = np.arange(n) / SR
    return (np.sin(2*np.pi*f*tt) + 0.5*np.sin(2*np.pi*f*2.76*tt) + 0.25*np.sin(2*np.pi*f*5.4*tt)) * np.exp(-tt*3) * a
def noise(d, lp=10): n = int(SR * d); return np.convolve(rng.standard_normal(n), np.ones(lp) / lp, "same")
def whoosh(t, a=0.18, d=0.4): n = int(SR * d); add(fx, noise(d, 14) * np.sin(np.linspace(0, np.pi, n)) ** 2 * a, t - d / 2)
def thud(t, a=0.6, f=55): add(fx, sweep(f * 2.2, f, 0.35, a, 9) + noise(0.12, 6) * np.exp(-np.arange(int(SR * .12)) / SR * 40)[:int(SR*.12)] * a * 0.5 if False else sweep(f * 2.2, f, 0.35, a, 9), t); add(fx, noise(0.1, 5) * np.exp(-np.arange(int(SR * 0.1)) / SR * 45) * a * 0.6, t)
def bonk(t): add(fx, sweep(420, 260, 0.22, 0.32, 14) + sweep(840, 520, 0.18, 0.12, 18)[:int(SR*0.22)] if False else sweep(420, 260, 0.22, 0.32, 14), t); add(fx, noise(0.05, 3) * 0.15, t)
def boing(t, a=0.16): n = int(SR * 0.45); tt = np.arange(n) / SR; f = 180 + 260 * (1 - np.exp(-tt * 9)) + 30 * np.sin(tt * 60); add(fx, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 5) * a, t)
def snare(t, a=0.12): n = int(SR * 0.09); add(fx, rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 45) * a, t)
def cymbal(t, a=0.25): d = 1.6; n = int(SR * d); w = rng.standard_normal(n); w = w - np.convolve(w, np.ones(4) / 4, "same"); add(fx, w * np.exp(-np.arange(n) / SR * 2.2) * a, t)
def rumble(t0, t1, a=0.05):
    n = int(SR * (t1 - t0)); tt = np.arange(n) / SR; w = noise(t1 - t0, 40) * (1 + 0.5 * np.sin(2 * np.pi * 14 * tt)); add(fx, w * env(n, 0.2, 0.3) * a * 3, t0)
def creak(t): add(fx, sweep(300, 520, 0.5, 0.06, 2) * (1 + 0.6 * np.sign(np.sin(np.arange(int(SR * .5)) / SR * 2 * np.pi * 38))), t)

ev = T["events"]
for e in ev:
    for n, k in enumerate(e["clips"]):
        multi = len(e["clips"]) > 1
        add(vo, load(f"lines/{k}.wav"), e["talkStart"] + (0.04 * n if multi else 0), 0.6 if multi else 1.0)

theme = load("../ep2/music/theme.mp3"); bed = load("../ep2/music/bed.mp3")
title = next(e for e in ev if e["shot"] == "title"); end = ev[-1]
seg = theme[: int(SR * 6.0)].copy(); seg *= env(len(seg), 0.02, 1.6); add(mus, seg, title["s"] - 0.1, 1.1)
tail = theme[-int(SR * (end["e"] - end["s"] + 0.4)):].copy(); tail *= env(len(tail), 0.3, 0.3); add(mus, tail, end["s"] - 0.4, 1.1)
cold_end = title["s"]; n = int(SR * cold_end); tt = np.arange(n) / SR
add(mus, (np.sin(2*np.pi*55*tt) + 0.6*np.sin(2*np.pi*82.4*tt)) * (0.55 + 0.45*np.sin(2*np.pi*0.7*tt)) * np.minimum(1, tt*2) * np.minimum(1, (cold_end - tt) * 3) * 0.5, 0)
reveal_card = next(e for e in ev if e["shot"] == "card" and e["p"].get("text") == "4:59 PM")
t = title["e"] + 1.5
while t < reveal_card["s"]:
    L = min(len(bed), int(SR * (reveal_card["s"] - t))); s = bed[:L].copy() * env(L, 0.5, 0.6); add(mus, s, t, 0.3); t += len(bed) / SR - 0.6
end_bed_start = next(e for e in ev if e["clip"] == "A33")["s"]
t = end_bed_start
while t < end["s"]:
    L = min(len(bed), int(SR * (end["s"] - t))); s = bed[:L].copy() * env(L, 0.5, 0.4); add(mus, s, t, 0.3); t += len(bed) / SR - 0.6

for e in ev:
    s, p, sh = e["s"], e["p"], e["shot"]; lt0 = s
    if sh == "card": whoosh(s, 0.2); add(fx, tone(65, 0.6, 0.4, 5), s + 0.04); add(fx, tone(note(84), 0.06, 0.06, 40), s + 0.22); add(fx, tone(note(88), 0.06, 0.06, 40), s + 0.3)
    if sh == "title": whoosh(s, 0.25); cymbal(s + 0.04, 0.2)
    if sh == "endcard": whoosh(s, 0.2)
    if sh == "ai" and not p.get("cold"):
        for k in range(3): add(fx, tone(1320 + 220 * k, 0.06, 0.05, 30), s + 0.03 + k * 0.08)
    if p.get("synIn"): rumble(s, s + 2.3); creak(s + 0.5)
    if p.get("synOut"): rumble(s + 0.4, s + 3.6); creak(s + 2.6)
    if p.get("brendaIn"):
        for k in range(9): add(fx, noise(0.05, 4) * np.exp(-np.arange(int(SR*.05))/SR*60) * 0.12, s + 0.1 + k * 0.17)
        thud(s + 1.72, 0.7, 50)
    for a in p.get("act", []):
        typ, who, at = (list(a) + [0])[:3]
        if typ == "faint": add(fx, sweep(900, 200, 0.45, 0.12, 2), s + at); thud(s + at + 0.42, 0.8, 42)
        if typ == "jump":
            for k in range(3): boing(s + at + k * 0.385, 0.14 * (1 - k * 0.25))
        if typ == "headdesk":
            for k in range(3): bonk(s + at + (k + 0.5) / 2.1)
    if p.get("red"): add(fx, tone(110, 0.7, 0.22, 1.5, "sq") + tone(116, 0.7, 0.18, 1.5, "sq"), e["talkEnd"] + 0.02)
    if p.get("drum"):
        nxt = ev[e["i"] + 1]; t = s + 0.1; end_t = nxt["talkStart"] + 1.0
        while t < end_t: snare(t, 0.04 + 0.1 * (t - s) / (end_t - s)); t += 0.045
        n = int(SR * (end_t - s)); tt = np.arange(n) / SR; add(mus, (np.sin(2*np.pi*55*tt) + 0.5*np.sin(2*np.pi*58.3*tt)) * np.minimum(1, tt) * 0.4, s)
    if e["clip"] == "A28":
        st = e["talkStart"] + 1.0; cymbal(st, 0.3)
        for k, m in enumerate([84, 88, 91]): add(fx, bell(note(m), 1.2, 0.15), st + k * 0.05)
    if e["clip"] == "A29": add(fx, sweep(1200, 150, 0.35, 0.25, 4) * np.sign(np.sin(np.arange(int(SR * .35)) / SR * 2 * np.pi * 70)), s - 0.05)
    if e["clip"] == "A33":
        te = e["talkEnd"]
        for k, (m, d) in enumerate([(67, .14), (67, .14), (67, .14), (72, .7)]):
            add(fx, (tone(note(m), d, .16, 2, "sq") + tone(note(m + 4), d, .1, 2)) * env(int(SR * d), .005, .04), te + 0.05 + k * 0.15)
    if p.get("allYell") and not p.get("allShock"): add(fx, tone(55, 0.35, 0.5, 8), s)
    if p.get("yell") and e["clip"]: add(fx, tone(55, 0.3, 0.35, 9), e["talkStart"])
duck = np.ones(N); win = int(0.12 * SR)
for e in ev:
    if e["clips"]: a = int(e["talkStart"] * SR); b = int(e["talkEnd"] * SR); duck[max(0, a - win):b + win] = 0.5
duck = np.convolve(duck, np.ones(win) / win, "same")
vo = vo / np.max(np.abs(vo)) * 0.95; mus = mus / np.max(np.abs(mus)) * 0.32 * duck; fx = fx / np.max(np.abs(fx)) * 0.5
mix = vo + mus + fx; mix = mix / max(1, np.max(np.abs(mix))) * 0.97
with wave.open("audio_ep3.wav", "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("ok", round(len(mix) / SR, 2))
