import numpy as np, subprocess, wave, json
T = json.load(open("timeline3.json")); SR = 44100; N = int(SR * T["total"]) + SR
vo = np.zeros(N); fx = np.zeros(N); mus = np.zeros(N)
def load(f):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16) / 32768.0
def add(b, s, t):
    i = int(t * SR); j = min(len(b), i + len(s));
    if i < len(b): b[i:j] += s[:j - i]
note = lambda m: 440 * 2 ** ((m - 69) / 12)
rng = np.random.default_rng(5)
def pluck(f, dur=0.45, amp=0.3):
    n = int(SR * dur); p = max(2, int(SR / f)); b = rng.uniform(-1, 1, p); y = np.zeros(n)
    for i in range(n): y[i] = b[i % p]; b[i % p] = 0.996 * 0.5 * (b[i % p] + b[(i + 1) % p])
    return y * amp
def tune(t0, t1, root=60):
    ch = [[0, 4, 7], [5, 9, 12], [7, 11, 14], [0, 4, 7]]; e = 0.22; t = t0; k = 0
    while t < t1 - 0.2:
        c = ch[(k // 8) % 4]; add(mus, pluck(note(root + c[[0, 1, 2, 1, 0, 2, 1, 2][k % 8]] + 12), 0.5, 0.25), t)
        if k % 4 == 0: add(mus, pluck(note(root + c[0] - 12), 0.9, 0.3), t)
        t += e; k += 1
def whoosh(t, a=0.18, d=0.35):
    n = int(SR * d); w = np.convolve(rng.standard_normal(n), np.ones(14) / 14, 'same') * np.sin(np.linspace(0, np.pi, n)) ** 2 * a; add(fx, w, max(0, t - d / 2))
def hit(t, f=55, a=0.8, d=0.9):
    n = int(SR * d); tt = np.arange(n) / SR; add(fx, (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.5 * tt)) * np.exp(-tt * 4) * a + rng.standard_normal(n) * np.exp(-tt * 18) * 0.25, t)
for e in T["events"]:
    s, en, sh = e["s"], e["e"], e["shot"]
    if e["clip"]: add(vo, load(f"lines/{e['clip']}.wav"), s)
    if sh in ("title", "card", "endcard", "raccoon", "keyzoom", "th") or (e["p"].get("banner")): whoosh(s, 0.12 if sh == "th" else 0.18)
    if sh == "title": hit(s, 49, 0.9, 1.4)
    if sh == "card": hit(s, 65, 0.5, 0.7)
    if sh == "montage": tune(s, en)
    if sh == "endcard": tune(s, en, 62)
    if sh == "trustfall": n = int(SR * 0.4); tt = np.arange(n) / SR; add(fx, (np.sin(2 * np.pi * 60 * tt) * 0.9 + rng.standard_normal(n) * 0.3) * np.exp(-tt * 12), s + 0.95)
    if sh == "timesup":
        n = int(SR * 0.9); tt = np.arange(n) / SR; add(fx, np.sign(np.sin(2 * np.pi * 130 * tt)) * 0.22 * np.minimum(1, (0.9 - tt) * 8), s)
    if sh == "keyzoom":
        for k, (m, d) in enumerate([(38, 0.45), (37, 0.45), (31, 1.5)]):
            n = int(SR * d); tt = np.arange(n) / SR; f = note(m); add(fx, (np.sign(np.sin(2 * np.pi * f * tt)) * 0.3 + np.sin(2 * np.pi * f * 2 * tt) * 0.3) * np.exp(-tt * 1.5) * 0.5, s + 0.05 + k * 0.42)
# cold-open drone (events with cold flag) + heartbeat
cold_end = next(e["s"] for e in T["events"] if e["shot"] == "title")
n = int(SR * cold_end); tt = np.arange(n) / SR
drone = (np.sin(2 * np.pi * 55 * tt) + 0.6 * np.sin(2 * np.pi * 82.4 * tt) + 0.3 * np.sin(2 * np.pi * 58 * tt)) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.7 * tt)) * np.minimum(1, tt * 2)
add(mus, drone * 0.25, 0)
for b in np.arange(0.1, cold_end, 0.85):
    for o, a in ((0, 0.6), (0.18, 0.4)):
        m = int(SR * 0.15); u = np.arange(m) / SR; add(fx, np.sin(2 * np.pi * 48 * u) * np.exp(-u * 30) * a, b + o)
# ticking clock in the last 30% of the countdown
tm = T["timer"]; t0 = tm["start"] + 0.7 * (tm["zero"] - tm["start"])
for k, tk in enumerate(np.arange(t0, tm["zero"], 0.5)):
    m = int(SR * 0.03); u = np.arange(m) / SR; add(fx, rng.standard_normal(m) * np.exp(-u * 200) * (0.25 if k % 2 else 0.18), tk)
vo = vo / np.max(np.abs(vo)) * 0.95; mus = mus / np.max(np.abs(mus)) * 0.3; fx = fx / max(1e-9, np.max(np.abs(fx))) * 0.55
mix = vo + mus + fx; mix = mix / max(1, np.max(np.abs(mix))) * 0.97
with wave.open("audio3.wav", "w") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("ok")
