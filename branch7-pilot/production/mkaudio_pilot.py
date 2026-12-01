import numpy as np, subprocess, wave, json
T = json.load(open("timeline_pilot.json")); SR = 44100; N = int(SR * T["total"]) + SR
vo = np.zeros(N); fx = np.zeros(N); mus = np.zeros(N); rng = np.random.default_rng(7)
def load(f):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16) / 32768.0
def add(b, s, t):
    i = int(t * SR); j = min(len(b), i + len(s))
    if 0 <= i < len(b): b[i:j] += s[:j - i]
note = lambda m: 440 * 2 ** ((m - 69) / 12)
def tone(f, d, a=0.3, decay=4, kind="sin"):
    n = int(SR * d); tt = np.arange(n) / SR; w = np.sin(2 * np.pi * f * tt) if kind == "sin" else np.sign(np.sin(2 * np.pi * f * tt)) * 0.5
    return w * np.exp(-tt * decay) * a
def bell(f, d=1.2, a=0.25):
    n = int(SR * d); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 2.76 * tt) + 0.25 * np.sin(2 * np.pi * f * 5.4 * tt)) * np.exp(-tt * 3) * a
def pluck(f, dur=0.45, amp=0.3):
    n = int(SR * dur); p = max(2, int(SR / f)); b = rng.uniform(-1, 1, p); y = np.zeros(n)
    for i in range(n): y[i] = b[i % p]; b[i % p] = 0.996 * 0.5 * (b[i % p] + b[(i + 1) % p])
    return y * amp
def holiday(t0, t1, amp=1.0):
    mel = [76, 76, 76, None, 76, 76, 76, None, 76, 79, 72, 74, 76, None, None, None]   # simple festive motif (original)
    ch = [[60, 64, 67], [65, 69, 72], [67, 71, 74], [60, 64, 67]]; e = 0.2; t = t0; k = 0
    while t < t1 - 0.2:
        c = ch[(k // 16) % 4]
        if k % 4 == 0: add(mus, pluck(note(c[0] - 12), 0.9, 0.3 * amp), t)
        if k % 2 == 0: add(mus, pluck(note(c[(k // 2) % 3]), 0.4, 0.14 * amp), t)
        m = mel[k % 16]
        if m: add(mus, bell(note(m), 0.6, 0.1 * amp), t)
        add(fx, rng.standard_normal(int(SR * 0.04)) * np.exp(-np.arange(int(SR * 0.04)) / SR * 90) * 0.04 * amp, t)  # sleigh shaker
        t += e; k += 1
def whoosh(t, a=0.16, d=0.35):
    n = int(SR * d); w = np.convolve(rng.standard_normal(n), np.ones(14) / 14, 'same') * np.sin(np.linspace(0, np.pi, n)) ** 2 * a; add(fx, w, max(0, t - d / 2))
cold_end = next(e["s"] for e in T["events"] if e["shot"] == "title")
for e in T["events"]:
    s, en, sh, p = e["s"], e["e"], e["shot"], e["p"]
    if e["clip"]: add(vo, load(f"lines/{e['clip']}.wav"), s)
    if sh in ("card", "title", "th", "thermo", "giftcard") or p.get("banner"): whoosh(s, 0.1 if sh == "th" else 0.16)
    if sh == "title":
        for k, m in enumerate([84, 88, 91, 96]): add(fx, bell(note(m), 1.4, 0.18), s + k * 0.07)
        add(fx, tone(49, 1.2, 0.7, 3), s)
    if sh == "card": add(fx, tone(65, 0.7, 0.35, 5), s)
    if sh == "ai" and not p.get("cold"):
        for k in range(3): add(fx, tone(1320 + 220 * k, 0.07, 0.07, 30), s + 0.05 + k * 0.09)
    if p.get("aiDone"):
        for k, (m, d) in enumerate([(38, 0.4), (37, 0.4), (31, 1.4)]): add(fx, tone(note(m), d, 0.32, 1.6, "sq") + tone(note(m) * 2, d, 0.15, 1.6), s - 0.05 + k * 0.38)
    if p.get("screen") == "crashing":
        te = e["talkEnd"]
        for k in range(4): add(fx, tone(880 - 150 * k, 0.12, 0.12, 8, "sq"), te - 0.9 + k * 0.16)
        n = int(SR * 0.8); tt = np.arange(n) / SR; add(fx, np.sin(2 * np.pi * np.cumsum(np.linspace(400, 40, n)) / SR) * np.exp(-tt * 3) * 0.25, te - 0.1)
    if sh == "giftcard":
        te = e["talkEnd"]
        for k, (m, d) in enumerate([(55, 0.32), (54, 0.32), (53, 0.32), (52, 1.0)]):
            n = int(SR * d); tt = np.arange(n) / SR; f = note(m) * (1 + 0.012 * np.sin(2 * np.pi * 6 * tt) * (k == 3))
            w = (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.4 + np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.minimum(1, tt * 30) * np.exp(-tt * (1.2 if k == 3 else 3))
            add(fx, w * 0.18, te + 0.05 + k * 0.3)
    if sh == "endcard": holiday(s, en, 1.0)
# tense cold open drone
n = int(SR * cold_end); tt = np.arange(n) / SR
add(mus, (np.sin(2 * np.pi * 55 * tt) + 0.6 * np.sin(2 * np.pi * 82.4 * tt)) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.6 * tt)) * np.minimum(1, tt * 2) * 0.22, 0)
for b in np.arange(0.3, cold_end - 0.3, 1.2): add(fx, bell(note(83), 0.9, 0.05), b)
# party bed (Friday party scenes, excluding cold open)
ps = [e for e in T["events"] if e["p"].get("party") and not e["p"].get("cold")]
if ps: holiday(ps[0]["s"], ps[-1]["e"], 0.35)
vo = vo / np.max(np.abs(vo)) * 0.95; mus = mus / np.max(np.abs(mus)) * 0.28; fx = fx / np.max(np.abs(fx)) * 0.5
mix = vo + mus + fx; mix = mix / max(1, np.max(np.abs(mix))) * 0.97
with wave.open("audio_pilot.wav", "w") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("ok")
