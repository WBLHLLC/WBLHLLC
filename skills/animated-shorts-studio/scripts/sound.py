#!/usr/bin/env python3
"""Synthesised, royalty-free music beds and sound effects (deterministic, numpy only).

Used by assemble.py; can also be run alone to audition:
    python3 scripts/sound.py music playful 20 out.wav
    python3 scripts/sound.py sfx whoosh out.wav
"""
import sys, wave
import numpy as np

SR = 48000
RNG = np.random.default_rng(7)

# ---------------- building blocks ----------------
def t_(dur): return np.arange(int(dur * SR)) / SR
def env_adsr(n, a=0.005, d=0.1, s=0.6, r=0.1):
    e = np.ones(n) * s; A, D, R = int(a * SR), int(d * SR), int(r * SR)
    A = min(A, n); e[:A] = np.linspace(0, 1, A)
    D = min(D, n - A); e[A:A + D] = np.linspace(1, s, D)
    if R and n > R: e[-R:] *= np.linspace(1, 0, R)
    return e
def lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR); y = np.empty_like(x); acc = 0.0
    # vectorised one-pole via lfilter-free recursion in chunks
    from itertools import accumulate
    y = np.fromiter(accumulate(x * (1 - a), lambda p, v: p * a + v), dtype=np.float64, count=len(x))
    return y
def highpass(x, cutoff): return x - lowpass(x, cutoff)
def noise(n): return RNG.uniform(-1, 1, n)
def midi(m): return 440.0 * 2 ** ((m - 69) / 12)
def place(buf, x, at):
    i = int(at * SR)
    if i >= len(buf): return
    j = min(len(buf), i + len(x)); buf[i:j] += x[: j - i]

# ---------------- instruments ----------------
def pluck(freq, dur=0.35, bright=1.0):
    t = t_(dur); x = sum((1 / k) * np.sin(2 * np.pi * freq * k * t) * np.exp(-t * (6 + k * 3 / bright)) for k in range(1, 6))
    return x * env_adsr(len(t), 0.002, 0.05, 0.8, 0.05)
def pad(freqs, dur):
    t = t_(dur); x = np.zeros_like(t)
    for f in freqs:
        for det in (-0.12, 0.0, 0.12):
            ph = 2 * np.pi * f * 2 ** (det / 12) * t
            x += 0.5 * np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    return x / (len(freqs) * 3) * env_adsr(len(t), 0.25, 0.2, 0.9, 0.3)
def kick(): t = t_(0.28); f = 50 + 90 * np.exp(-t * 30); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11)
def snare(): t = t_(0.18); return (0.7 * highpass(noise(len(t)), 1500) + 0.4 * np.sin(2 * np.pi * 190 * t)) * np.exp(-t * 22)
def hat(): t = t_(0.05); return highpass(noise(len(t)), 6000) * np.exp(-t * 80) * 0.5
def bell(freq, dur=1.2):
    t = t_(dur); return sum(a * np.sin(2 * np.pi * freq * r * t) * np.exp(-t * d) for a, r, d in [(1, 1, 3), (0.5, 2.76, 5), (0.3, 5.4, 8), (0.2, 8.9, 12)])

MOODS = {  # bpm, root midi, progression (scale degrees -> chords), rhythm density
    "playful": dict(bpm=112, root=60, prog=[(0, 4, 7), (5, 9, 12), (7, 11, 14), (5, 9, 12)], drums=True, bass="bounce", lead="pluck"),
    "mystery": dict(bpm=84, root=57, prog=[(0, 3, 7), (0, 3, 8), (-2, 3, 7), (-4, 0, 3)], drums=False, bass="drone", lead="bell"),
    "epic":    dict(bpm=96, root=55, prog=[(0, 3, 7), (-4, 0, 3), (-2, 2, 5), (-5, -1, 2)], drums=True, bass="march", lead="pad"),
    "warm":    dict(bpm=90, root=62, prog=[(0, 4, 7), (-3, 0, 4), (-7, -3, 0), (-5, -1, 2)], drums=False, bass="soft", lead="pluck"),
}

def music(mood="playful", dur=30.0, stop_at=None):
    m = MOODS.get(mood, MOODS["playful"]); beat = 60 / m["bpm"]; bar = beat * 4
    out = np.zeros(int((dur + 2) * SR))
    nbars = int(dur / bar) + 2
    for b in range(nbars):
        t0 = b * bar
        if stop_at is not None and t0 >= stop_at: break
        ch = m["prog"][b % len(m["prog"])]; root = m["root"]
        place(out, pad([midi(root + c) for c in ch], bar) * 0.35, t0)
        for k in range(4):
            tb = t0 + k * beat
            if m["bass"] == "bounce": place(out, pluck(midi(root - 12 + ch[0] + (7 if k % 2 else 0)), beat * 0.9, 0.6) * 0.5, tb)
            elif m["bass"] == "march": place(out, pluck(midi(root - 12 + ch[0]), beat * 0.6, 0.5) * 0.55, tb); place(out, pluck(midi(root - 12 + ch[0]), beat * 0.3, 0.5) * 0.35, tb + beat * 0.75)
            elif m["bass"] == "soft" and k in (0, 2): place(out, pluck(midi(root - 12 + ch[0]), beat * 1.8, 0.4) * 0.45, tb)
            if m["drums"]:
                if k in (0, 2): place(out, kick() * 0.6, tb)
                if k in (1, 3): place(out, snare() * 0.28, tb)
                place(out, hat() * 0.25, tb + beat / 2)
            if m["lead"] == "pluck" and (b + k) % 3 != 2:
                place(out, pluck(midi(root + 12 + ch[(k + b) % 3]), beat * 0.8) * 0.22, tb + (beat / 2 if k % 2 else 0))
            if m["lead"] == "bell" and k == 0 and b % 2 == 0:
                place(out, bell(midi(root + 12 + ch[2])) * 0.18, tb)
        if m["bass"] == "drone": place(out, pad([midi(root - 12)], bar) * 0.5, t0)
    out = out[: int(dur * SR)]
    if stop_at is not None and stop_at < dur:
        i = int(stop_at * SR); fade = int(0.12 * SR)
        out[i:i + fade] *= np.linspace(1, 0, min(fade, len(out) - i)); out[i + fade:] = 0
        # low drone continues under the twist
        dr = pad([midi(MOODS.get(mood, MOODS["playful"])["root"] - 24)], dur - stop_at) * 0.5
        place(out, dr * np.linspace(1, 0.3, len(dr)), stop_at)
    fo = int(1.0 * SR); out[-fo:] *= np.linspace(1, 0, fo)
    return out

# ---------------- sound effects ----------------
def sfx(name):
    n = name.lower()
    if n == "whoosh":
        t = t_(0.55); x = noise(len(t)); sweep = 300 + 3500 * np.sin(np.pi * t / t[-1]) ** 2
        y = np.zeros_like(x); a = 0.0
        for i in range(0, len(x), 256):  # time-varying lowpass, chunked
            c = np.exp(-2 * np.pi * sweep[i] / SR); seg = x[i:i + 256]; o = np.empty_like(seg)
            for j, v in enumerate(seg): a = a * c + v * (1 - c); o[j] = a
            y[i:i + 256] = o
        return y * np.sin(np.pi * t / t[-1]) * 1.6
    if n == "pop": t = t_(0.09); return np.sin(2 * np.pi * (500 + 900 * t / t[-1]) * t) * np.exp(-t * 40)
    if n == "thunk": t = t_(0.3); return (np.sin(2 * np.pi * (90 * np.exp(-t * 8)) * t) + 0.3 * lowpass(noise(len(t)), 800)) * np.exp(-t * 14)
    if n in ("ting", "ding"): return bell(midi(84 if n == "ting" else 79), 1.0) * 0.6
    if n == "sting":
        t = t_(2.2); hit = np.sin(2 * np.pi * 45 * t) * np.exp(-t * 2.5)
        return hit + pad([midi(48), midi(49), midi(55)], 2.2) * 0.8 * np.exp(-t * 1.2)
    if n == "rumble": t = t_(1.8); return lowpass(noise(len(t)), 120) * 3 * env_adsr(len(t), 0.3, 0.2, 0.8, 0.8)
    if n == "crash": t = t_(1.2); return (highpass(noise(len(t)), 500) * np.exp(-t * 5) + np.sin(2 * np.pi * 60 * t) * np.exp(-t * 8)) * 0.8
    if n == "boing": t = t_(0.5); f = 220 * (1 + 0.5 * np.exp(-t * 6) * np.sin(2 * np.pi * 14 * t)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6)
    if n == "click": t = t_(0.03); return highpass(noise(len(t)), 2000) * np.exp(-t * 200)
    if n == "cash": x = np.zeros(int(0.9 * SR)); place(x, sfx("click"), 0); place(x, bell(midi(88), 0.8) * 0.5, 0.05); return x
    if n == "swish": t = t_(0.25); return highpass(noise(len(t)), 2500) * np.sin(np.pi * t / t[-1]) ** 2
    if n == "drumroll": t = t_(1.2); x = np.zeros(len(t)); [place(x, snare() * (0.3 + 0.5 * k / 40), k * 0.03) for k in range(40)]; return x
    raise ValueError(f"unknown sfx '{name}'. available: whoosh pop thunk ting ding sting rumble crash boing click cash swish drumroll")

SFX_NAMES = "whoosh pop thunk ting ding sting rumble crash boing click cash swish drumroll".split()

def write_wav(path, x, sr=SR):
    x = np.clip(x, -1, 1); st = np.repeat(x[:, None], 2, axis=1) if x.ndim == 1 else x
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((st * 32767).astype("<i2").tobytes())

if __name__ == "__main__":
    kind = sys.argv[1]
    if kind == "music": x = music(sys.argv[2], float(sys.argv[3])); write_wav(sys.argv[4], x / (np.abs(x).max() + 1e-9) * 0.8)
    else: x = sfx(sys.argv[2]); write_wav(sys.argv[3], x / (np.abs(x).max() + 1e-9) * 0.8)
