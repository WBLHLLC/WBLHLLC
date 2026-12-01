import numpy as np, subprocess, wave, json
T = json.load(open("timeline.json")); SR = 44100; N = int(SR * (T["total"] + 0.5))
vo = np.zeros(N); fx = np.zeros(N); mus = np.zeros(N); rng = np.random.default_rng(3)
def load(f):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16) / 32768.0
def add(b, s, t, g=1.0):
    i = int(t * SR); j = min(len(b), i + len(s))
    if 0 <= i < len(b): b[i:j] += s[:j - i] * g
note = lambda m: 440 * 2 ** ((m - 69) / 12)
def env(n, a=0.01, r=0.05):
    e = np.ones(n); ai = int(a * SR); ri = int(r * SR)
    e[:ai] = np.linspace(0, 1, ai); e[-ri:] = np.linspace(1, 0, ri); return e
def tone(f, d, a=0.3, decay=4, kind="sin"):
    n = int(SR * d); tt = np.arange(n) / SR; ph = 2 * np.pi * f * tt
    w = np.sin(ph) if kind == "sin" else np.sign(np.sin(ph)) * 0.5
    return w * np.exp(-tt * decay) * a
def bell(f, d=1.2, a=0.25):
    n = int(SR * d); tt = np.arange(n) / SR
    return (np.sin(2*np.pi*f*tt) + 0.5*np.sin(2*np.pi*f*2.76*tt) + 0.25*np.sin(2*np.pi*f*5.4*tt)) * np.exp(-tt*3) * a
def noise(d, lp=10):
    n = int(SR * d); return np.convolve(rng.standard_normal(n), np.ones(lp) / lp, "same")
def whoosh(t, a=0.18, d=0.4):
    n = int(SR * d); add(fx, noise(d, 14) * np.sin(np.linspace(0, np.pi, n)) ** 2 * a, max(0, t - d / 2))
def snare(t, a=0.12):
    d = 0.09; n = int(SR * d); add(fx, rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 45) * a, t)
def drumroll(t0, t1):
    t = t0; k = 0
    while t < t1:
        snare(t, 0.05 + 0.1 * (t - t0) / max(0.01, t1 - t0)); t += 0.045; k += 1
def cymbal(t, a=0.25):
    d = 1.6; n = int(SR * d); w = rng.standard_normal(n); w = w - np.convolve(w, np.ones(4) / 4, "same")
    add(fx, w * np.exp(-np.arange(n) / SR * 2.2) * a, t)

ev = T["events"]
cold_end = next(e["s"] for e in ev if e["img"] == "TITLE")
title = next(e for e in ev if e["img"] == "TITLE"); end = ev[-1]

# dialogue
for e in ev:
    for ln in e["lines"]:
        for n, k in enumerate(ln["clips"]):
            add(vo, load(f"lines/{k}.wav"), ln["s"] + 0.05 * n * (1 if len(ln["clips"]) > 1 else 0), 0.75 if len(ln["clips"]) > 1 else 1.0)

# music: Lyria theme on title (and button), Lyria bed under scenes, synth drone in cold open
theme = load("music/theme.mp3"); bed = load("music/bed.mp3")
seg = theme[: int(SR * 7.5)].copy(); seg *= env(len(seg), 0.02, 1.8); add(mus, seg, title["s"] - 0.15, 1.0)
tail = theme[-int(SR * (end["e"] - end["s"] + 0.3)):].copy(); tail *= env(len(tail), 0.4, 0.3); add(mus, tail, end["s"] - 0.3, 1.0)
# bed: loop under day scenes except the reveal stretch
reveal = next(e["s"] for e in ev if e["img"] == "CARD:4:59 PM"); bs = title["e"] + 2.0
t = bs
while t < reveal:
    L = min(len(bed), int(SR * (reveal - t)))
    s = bed[:L].copy() * env(L, 0.6, 0.8); add(mus, s, t, 0.32); t += len(bed) / SR - 0.8
n = int(SR * cold_end); tt = np.arange(n) / SR
add(mus, (np.sin(2*np.pi*55*tt) + 0.6*np.sin(2*np.pi*82.4*tt)) * (0.55 + 0.45*np.sin(2*np.pi*0.6*tt)) * np.minimum(1, tt*2) * np.minimum(1, (cold_end - tt) * 3) * 0.5, 0)
for b in np.arange(0.4, cold_end - 0.3, 1.1): add(fx, bell(note(83), 0.9, 0.04), b)
# reveal tension drone (4:59 card -> Linda)
spot = next(e for e in ev if e["img"] == "syn_spot")
n = int(SR * (spot["lines"][0]["s"] - reveal)); tt = np.arange(n) / SR
add(mus, (np.sin(2*np.pi*55*tt) + 0.5*np.sin(2*np.pi*58.3*tt)) * np.minimum(1, tt) * 0.45, reveal)

# sfx per event
for e in ev:
    s, img, x = e["s"], e["img"], e["x"]
    if img.startswith("CARD:"):
        whoosh(s, 0.2); add(fx, tone(65, 0.6, 0.4, 5), s + 0.05)
        add(fx, tone(note(84), 0.06, 0.06, 40), s + 0.25); add(fx, tone(note(88), 0.06, 0.06, 40), s + 0.33)
    if img == "TITLE":
        whoosh(s, 0.25); cymbal(s + 0.05, 0.18)
    if img == "END": whoosh(s, 0.2)
    if x.get("shake"): whoosh(s, 0.12, 0.25); add(fx, tone(55, 0.35, 0.5, 8), s)
    if img.startswith("syn_") and img not in ("syn_dark", "syn_spot"):
        for k in range(3): add(fx, tone(1320 + 220 * k, 0.06, 0.05, 30), s + 0.03 + k * 0.08)
    st = x.get("sting")
    if st == "buzz":
        te = e["lines"][0]["e"]; add(fx, tone(110, 0.7, 0.25, 1.5, "sq") + tone(116, 0.7, 0.2, 1.5, "sq"), te + 0.05)
    if st == "ding":
        te = e["lines"][0]["s"]; cymbal(te - 0.02, 0.3)
        for k, m in enumerate([84, 88, 91]): add(fx, bell(note(m), 1.2, 0.16), te + k * 0.05)
    if st == "fanfare":
        te = e["lines"][0]["e"]
        for k, (m, d) in enumerate([(67, 0.14), (67, 0.14), (67, 0.14), (72, 0.7)]):
            add(fx, (tone(note(m), d, 0.16, 2, "sq") + tone(note(m + 4), d, 0.1, 2)) * env(int(SR * d), 0.005, 0.04), te + 0.05 + k * 0.15)
    if x.get("drumroll"):
        drumroll(e["lines"][0]["e"] + 0.1, spot["lines"][0]["s"] - 0.02)
    if img == "all_shock":  # record scratch
        n = int(SR * 0.35); tt = np.arange(n) / SR
        add(fx, np.sin(2*np.pi*np.cumsum(np.linspace(900, 120, n))/SR) * noise(0.35, 3) * 3 * np.exp(-tt*4) * 0.12, s - 0.05)
    if img == "tyler_lot":
        for k in range(18): add(fx, noise(0.25, 30) * env(int(SR * 0.25), 0.1, 0.1) * 0.01, s + k * 0.12)  # wind
# ducking: lower music under dialogue
duck = np.ones(N); win = int(0.12 * SR)
for e in ev:
    for ln in e["lines"]:
        a = int(ln["s"] * SR); b = int(ln["e"] * SR); duck[max(0, a - win):b + win] = 0.55
duck = np.convolve(duck, np.ones(win) / win, "same")
vo = vo / np.max(np.abs(vo)) * 0.95; mus = mus / np.max(np.abs(mus)) * 0.32 * duck; fx = fx / np.max(np.abs(fx)) * 0.45
mix = vo + mus + fx; mix = mix / max(1, np.max(np.abs(mix))) * 0.97
with wave.open("audio.wav", "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("ok", round(len(mix) / SR, 2))
