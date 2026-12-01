import math, subprocess, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
DUR = 27.0
NF = int(DUR * FPS)
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_CAP = ImageFont.truetype(BOLD, 112)
F_LBL = ImageFont.truetype(BOLD, 64)
F_SM = ImageFont.truetype(BOLD, 40)

# ---------------- timing (from silence detection on the voiceover) -------------
SEGS = [
    (0.05, 2.25, "In this town, if you say [let's] [circle] [back]..."),
    (2.77, 4.42, "you have to [physically] circle back."),
    (5.45, 6.89, "My boss said it at [nine] a.m."),
    (7.39, 8.21, "We're [still] walking."),
    (9.20, 10.97, "Accounting [fainted] on lap [forty]."),
    (11.42, 12.55, "Linda brought [snacks]."),
    (12.87, 14.16, "Linda's done this [before]."),
    (15.14, 17.20, "Then the [intern] raised his hand and said..."),
    (18.23, 18.90, "\"can we just...\""),
    (19.73, 20.45, "[decide?]"),
    (21.46, 22.54, "Everyone [froze]."),
    (23.47, 24.48, "Nobody's [ever] said that."),
    (25.20, 26.59, "Now he's the [CEO]."),
]

def build_caps():
    caps = []
    for s, e, text in SEGS:
        toks = []
        for w in text.split():
            hot = "[" in w
            toks.append((w.replace("[", "").replace("]", "").upper(), hot))
        # group into chunks of 1-2 words (short words pair up)
        chunks, i = [], 0
        while i < len(toks):
            if i + 1 < len(toks) and len(toks[i][0]) + len(toks[i + 1][0]) <= 9:
                chunks.append(toks[i:i + 2]); i += 2
            else:
                chunks.append(toks[i:i + 1]); i += 1
        weights = [sum(len(w) + 2 for w, _ in c) for c in chunks]
        tot = sum(weights); t = s
        for c, wt in zip(chunks, weights):
            d = (e - s) * wt / tot
            caps.append((t, t + d, c)); t += d
    # hold each chunk until the next one starts (no blank flicker inside pauses < 0.6s)
    out = []
    for i, (s, e, c) in enumerate(caps):
        nxt = caps[i + 1][0] if i + 1 < len(caps) else DUR
        out.append((s, nxt if nxt - e < 0.6 else e + 0.25, c))
    return out
CAPS = build_caps()

# ---------------- palette & cast ------------------------------------------------
SKIN = [(255, 214, 170), (233, 180, 132), (198, 142, 98), (141, 95, 64), (255, 224, 189)]
CAST = {
    "boss":   dict(skin=SKIN[0], shirt=(250, 250, 250), pants=(40, 44, 60), tie=(220, 40, 50), mustache=True, bald=True),
    "linda":  dict(skin=SKIN[1], shirt=(232, 178, 40), pants=(70, 60, 110), hair=(150, 80, 200), curly=True, glasses="cat", sneakers=True),
    "intern": dict(skin=SKIN[2], shirt=(70, 190, 100), pants=(60, 70, 90), hair=(40, 30, 25), glasses="round", lanyard=True),
    "acct":   dict(skin=SKIN[4], shirt=(120, 170, 230), pants=(50, 55, 70), hair=(120, 80, 40), glasses="square", tie=(40, 60, 140)),
    "w1":     dict(skin=SKIN[3], shirt=(240, 110, 90), pants=(50, 50, 60), hair=(20, 20, 20)),
    "w2":     dict(skin=SKIN[0], shirt=(150, 150, 165), pants=(45, 45, 55), hair=(200, 160, 60)),
    "w3":     dict(skin=SKIN[1], shirt=(90, 120, 200), pants=(40, 40, 50), hair=(60, 35, 20), bun=True),
}
INK = (25, 22, 30)

def face(d, cx, cy, expr, t, spec):
    # cx, cy = head center in sprite coords; head 110x110
    if expr == "shock":
        for ox in (-22, 22):
            d.ellipse([cx + ox - 15, cy - 22, cx + ox + 15, cy + 10], fill="white", outline=INK, width=4)
            d.ellipse([cx + ox - 6, cy - 12, cx + ox + 6, cy], fill=INK)
        d.ellipse([cx - 12, cy + 18, cx + 12, cy + 44], fill=(90, 20, 30), outline=INK, width=3)
    elif expr == "x":
        for ox in (-22, 22):
            d.line([cx + ox - 10, cy - 14, cx + ox + 10, cy + 4], fill=INK, width=6)
            d.line([cx + ox - 10, cy + 4, cx + ox + 10, cy - 14], fill=INK, width=6)
        pts = [(cx - 20 + i * 8, cy + 28 + (6 if i % 2 else 0)) for i in range(6)]
        d.line(pts, fill=INK, width=5)
    elif expr == "tired":
        for ox in (-22, 22):
            d.line([cx + ox - 12, cy - 4, cx + ox + 12, cy - 4], fill=INK, width=6)
            d.arc([cx + ox - 12, cy - 2, cx + ox + 12, cy + 14], 20, 160, fill=(120, 110, 160), width=3)
        d.line([cx - 14, cy + 30, cx + 14, cy + 30], fill=INK, width=5)
    elif expr == "smug":
        for ox in (-22, 22):
            d.ellipse([cx + ox - 8, cy - 12, cx + ox + 8, cy + 4], fill=INK)
            d.rectangle([cx + ox - 12, cy - 16, cx + ox + 12, cy - 5], fill=spec["skin"])
            d.line([cx + ox - 12, cy - 5, cx + ox + 12, cy - 5], fill=INK, width=4)
        d.arc([cx - 6, cy + 10, cx + 26, cy + 34], 10, 120, fill=INK, width=5)
    elif expr == "happy":
        for ox in (-22, 22):
            d.arc([cx + ox - 11, cy - 14, cx + ox + 11, cy + 6], 200, 340, fill=INK, width=6)
        d.chord([cx - 22, cy + 6, cx + 22, cy + 42], 0, 180, fill=(90, 20, 30), outline=INK, width=4)
    elif expr == "nervous":
        for ox in (-22, 22):
            d.ellipse([cx + ox - 8, cy - 12, cx + ox + 8, cy + 4], fill=INK)
        pts = [(cx - 16 + i * 8, cy + 28 + (4 if i % 2 else 0)) for i in range(5)]
        d.line(pts, fill=INK, width=4)
        d.ellipse([cx + 40, cy - 30, cx + 52, cy - 12], fill=(120, 190, 255))  # sweat drop
    else:  # normal / talk
        blink = (t % 3.1) < 0.12
        for ox in (-22, 22):
            if blink:
                d.line([cx + ox - 8, cy - 4, cx + ox + 8, cy - 4], fill=INK, width=5)
            else:
                d.ellipse([cx + ox - 8, cy - 12, cx + ox + 8, cy + 4], fill=INK)
        if expr == "talk" and (t * 9) % 2 < 1:
            d.ellipse([cx - 12, cy + 16, cx + 12, cy + 38], fill=(90, 20, 30), outline=INK, width=3)
        else:
            d.arc([cx - 18, cy + 8, cx + 18, cy + 34], 20, 160, fill=INK, width=5)
    g = spec.get("glasses")
    if g:
        for ox in (-22, 22):
            box = [cx + ox - 18, cy - 20, cx + ox + 18, cy + 12]
            if g == "round": d.ellipse(box, outline=INK, width=5)
            elif g == "square": d.rectangle(box, outline=INK, width=5)
            else: d.polygon([(box[0], box[1] + 4), (box[2] + 4, box[1] - 4), (box[2], box[3]), (box[0] + 2, box[3])], outline=INK, width=5)
        d.line([cx - 4, cy - 6, cx + 4, cy - 6], fill=INK, width=4)
    if spec.get("mustache"):
        d.chord([cx - 30, cy + 2, cx + 30, cy + 30], 180, 360, fill=INK)

def sprite(name, t=0.0, pose="stand", expr="normal", walk=0.0, hand=0.0):
    """Return an RGBA sprite (420x640) with feet at bottom center (210, 620)."""
    s = CAST[name]
    im = Image.new("RGBA", (420, 640), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fx, fy = 210, 620
    sw = math.sin(walk) * 18 if pose == "walk" else 0
    bob = abs(math.sin(walk)) * 8 if pose == "walk" else 0
    hip = fy - 150
    # legs
    for side, k in ((-1, 1), (1, -1)):
        lx = fx + side * 30 + k * sw
        d.rounded_rectangle([lx - 22, hip - bob, lx + 22, fy - bob * 0], 10, fill=s["pants"])
        shoe = (245, 245, 245) if s.get("sneakers") else (35, 30, 30)
        d.rounded_rectangle([lx - 26, fy - 22, lx + 28, fy], 10, fill=shoe, outline=INK if s.get("sneakers") else None, width=3)
    top = hip - 180 - bob
    # arms (behind torso edges)
    for side in (-1, 1):
        ax = fx + side * 82
        if side == 1 and hand > 0:  # raised right arm
            ang = math.radians(-160 * hand)
            x2 = ax + math.sin(-ang) * 0 + 150 * math.cos(math.radians(-90 + (1 - hand) * 90)) * 0
            ex = ax + 10 + 0 * hand
            ey = top + 20 - 170 * hand
            d.line([ax, top + 30, ex, ey], fill=s["shirt"], width=44)
            d.ellipse([ex - 24, ey - 24, ex + 24, ey + 24], fill=s["skin"], outline=INK, width=3)
            if pose == "point":
                d.rounded_rectangle([ex - 7, ey - 58, ex + 7, ey - 10], 6, fill=s["skin"], outline=INK, width=3)
        else:
            swing = -sw if pose == "walk" else 0
            d.rounded_rectangle([ax - 22 + swing * 0.6, top + 10, ax + 22 + swing * 0.6, top + 150], 18, fill=s["shirt"], outline=INK, width=3)
            d.ellipse([ax - 22 + swing * 0.6, top + 132, ax + 22 + swing * 0.6, top + 176], fill=s["skin"], outline=INK, width=3)
    # torso
    d.rounded_rectangle([fx - 72, top, fx + 72, hip + 10 - bob], 22, fill=s["shirt"], outline=INK, width=4)
    if s.get("tie"):
        d.polygon([(fx, top + 8), (fx - 14, top + 30), (fx, top + 120), (fx + 14, top + 30)], fill=s["tie"], outline=INK)
    if s.get("lanyard"):
        d.line([fx - 34, top + 4, fx, top + 80, fx + 34, top + 4], fill=(40, 110, 220), width=6)
        d.rounded_rectangle([fx - 20, top + 76, fx + 20, top + 122], 5, fill="white", outline=INK, width=3)
    if name == "linda":
        d.line([fx, top + 10, fx, hip], fill=(190, 140, 25), width=6)
        for yy in range(int(top) + 40, int(hip), 40): d.ellipse([fx - 7, yy, fx + 7, yy + 14], fill=(120, 80, 20))
    # head
    hx, hy = fx, top - 72
    if s.get("curly"):
        for a in range(0, 360, 30):
            r = math.radians(a)
            d.ellipse([hx + 68 * math.cos(r) - 34, hy - 8 + 60 * math.sin(r) - 34, hx + 68 * math.cos(r) + 34, hy - 8 + 60 * math.sin(r) + 34], fill=s["hair"], outline=INK, width=3)
    d.rounded_rectangle([hx - 62, hy - 62, hx + 62, hy + 62], 30, fill=s["skin"], outline=INK, width=4)
    if s.get("hair") and not s.get("curly"):
        d.chord([hx - 64, hy - 70, hx + 64, hy + 10], 180, 360, fill=s["hair"], outline=INK, width=4)
        if s.get("bun"): d.ellipse([hx - 24, hy - 100, hx + 24, hy - 54], fill=s["hair"], outline=INK, width=4)
    if s.get("bald"):
        d.arc([hx - 40, hy - 52, hx - 10, hy - 30], 200, 320, fill=(255, 245, 230), width=6)
    face(d, hx, hy + 4, expr, t, s)
    return im

def place(canvas, spr, x, y, scale=1.0, rot=0, shadow=True):
    if rot: spr = spr.rotate(rot, expand=True, resample=Image.BICUBIC)
    w, h = int(spr.width * scale), int(spr.height * scale)
    spr = spr.resize((max(1, w), max(1, h)), Image.BILINEAR)
    if shadow and not rot:
        sd = ImageDraw.Draw(canvas, "RGBA")
        sd.ellipse([x - 110 * scale, y - 14 * scale, x + 110 * scale, y + 14 * scale], fill=(0, 0, 0, 50))
    if rot: canvas.alpha_composite(spr, (int(x - w / 2), int(y - h / 2)))
    else: canvas.alpha_composite(spr, (int(x - w / 2), int(y - 620 * scale)))

# ---------------- backgrounds ----------------------------------------------------
def clock(d, cx, cy, r, hh, mm):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill="white", outline=INK, width=8)
    for i in range(12):
        a = math.radians(i * 30)
        d.line([cx + math.sin(a) * r * .78, cy - math.cos(a) * r * .78, cx + math.sin(a) * r * .9, cy - math.cos(a) * r * .9], fill=INK, width=5)
    ah = math.radians((hh % 12 + mm / 60) * 30); am = math.radians(mm * 6)
    d.line([cx, cy, cx + math.sin(ah) * r * .5, cy - math.cos(ah) * r * .5], fill=INK, width=10)
    d.line([cx, cy, cx + math.sin(am) * r * .75, cy - math.cos(am) * r * .75], fill=INK, width=6)

def room(night=False, hh=9, mm=0):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(im)
    wall = (164, 196, 222) if not night else (96, 112, 150)
    d.rectangle([0, 0, W, 1000], fill=wall)
    for x in range(0, W, 90): d.line([x, 0, x, 1000], fill=tuple(c - 8 for c in wall), width=3)
    d.rectangle([0, 1000, W, H], fill=(120, 110, 140) if not night else (80, 74, 100))
    for y in range(1000, H, 60): d.line([0, y, W, y], fill=(105, 96, 125) if not night else (70, 64, 90), width=2)
    d.rectangle([0, 980, W, 1004], fill=(235, 235, 240))
    # window
    sky = (150, 215, 255) if not night else (20, 24, 60)
    d.rounded_rectangle([60, 180, 470, 700], 10, fill=sky, outline=(240, 240, 245), width=18)
    rng = random.Random(4)
    for bx in range(80, 460, 60):
        bh = rng.randint(120, 320)
        d.rectangle([bx, 682 - bh, bx + 50, 682], fill=(110, 130, 160) if not night else (35, 40, 70))
        if night:
            for wy in range(682 - bh + 20, 670, 34):
                for wx in (bx + 10, bx + 30):
                    if rng.random() < .5: d.rectangle([wx, wy, wx + 10, wy + 14], fill=(255, 220, 120))
    if night: d.ellipse([360, 220, 430, 290], fill=(255, 250, 220))
    d.line([265, 180, 265, 700], fill=(240, 240, 245), width=14)
    clock(d, 800, 330, 110, hh, mm)
    # plant
    d.rounded_rectangle([900, 840, 1010, 990], 16, fill=(200, 110, 70), outline=INK, width=4)
    for a in (-40, -15, 10, 35):
        r = math.radians(a - 90)
        d.ellipse([955 + 90 * math.cos(r) - 40, 840 + 110 * math.sin(r) - 70, 955 + 90 * math.cos(r) + 40, 840 + 110 * math.sin(r) + 70], fill=(70, 170, 90), outline=INK, width=4)
    return im

def table(canvas, y=1150, w=720, h=230):
    d = ImageDraw.Draw(canvas)
    cx = W // 2
    d.rounded_rectangle([cx - w // 2, y - h // 2, cx + w // 2, y + h // 2], h // 2, fill=(150, 95, 60), outline=INK, width=6)
    d.rounded_rectangle([cx - w // 2 + 20, y - h // 2 + 14, cx + w // 2 - 20, y + h // 2 - 40], h // 2, fill=(178, 118, 74))
    d.rectangle([cx - w // 2 + 60, y + h // 2 - 6, cx + w // 2 - 60, y + h // 2 + 30], fill=(110, 68, 42), outline=INK, width=5)
    # props
    for px, kind in ((cx - 220, "cup"), (cx - 40, "laptop"), (cx + 170, "cup"), (cx + 60, "paper")):
        py = y - 30
        if kind == "cup":
            d.rounded_rectangle([px, py - 44, px + 40, py], 6, fill="white", outline=INK, width=4)
            d.arc([px + 30, py - 36, px + 56, py - 10], 270, 90, fill=INK, width=5)
        elif kind == "laptop":
            d.polygon([(px, py), (px + 110, py), (px + 96, py - 70), (px + 14, py - 70)], fill=(200, 205, 215), outline=INK)
        else:
            d.rectangle([px, py - 8, px + 80, py], fill="white", outline=INK, width=3)

LABELS = []
def label(canvas, text, y=230, color=(255, 214, 40)):
    LABELS.append((text, y, color))

def draw_labels(canvas):
    d = ImageDraw.Draw(canvas)
    for text, y, color in LABELS:
        d.text((W // 2, y), text, font=F_LBL, fill=color, anchor="mm", stroke_width=7, stroke_fill=INK)
    LABELS.clear()

def vignette(canvas, strength=170, spot=None):
    m = Image.new("L", (W, H), strength)
    md = ImageDraw.Draw(m)
    cx, cy, r = spot or (W // 2, H // 2, 700)
    md.ellipse([cx - r, cy - r * 1.3, cx + r, cy + r * 1.3], fill=0)
    m = m.filter(ImageFilter.GaussianBlur(120))
    dark = Image.new("RGBA", (W, H), (10, 8, 20, 255)); dark.putalpha(m)
    canvas.alpha_composite(dark)

# ---------------- scenes ---------------------------------------------------------
ORBIT = ["w1", "acct", "linda", "w2", "intern", "w3", "boss"]

def orbit_scene(t, night=False, hh=9, mm=0, speed=0.55, expr="normal", skip=None, lap=None):
    im = room(night, hh, mm)
    cx, cy, rx, ry = W // 2, 1160, 420, 190
    pts = []
    for i, n in enumerate(ORBIT):
        if n == skip: continue
        a = t * speed + i * 2 * math.pi / len(ORBIT)
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        sc = 0.62 + 0.22 * (math.sin(a) + 1) / 2
        e = expr if n != "linda" else ("smug" if expr != "normal" else "normal")
        pts.append((y, n, x, sc, e, a))
    pts.sort()
    drawn_table = False
    for y, n, x, sc, e, a in pts:
        if not drawn_table and y > cy:
            table(im); drawn_table = True
        place(im, sprite(n, t, "walk", e, walk=t * 7 + a * 3), x, y, sc)
    if not drawn_table: table(im)
    return im

def scene(t):
    # returns (image, zoom, zoom_center)
    if t < 2.5:  # 1: boss announces
        im = room()
        for i, (n, x) in enumerate((("w1", 300), ("acct", 470), ("w3", 640), ("intern", 800))):
            place(im, sprite(n, t, "stand", "normal"), x, 1180, 0.62)
        table(im, y=1240)
        place(im, sprite("boss", t, "point", "talk", hand=min(1, t / 0.4)), 860, 1420, 0.85)
        label(im, "CONFERENCE ROOM B")
        return im, 1.0 + 0.06 * t / 2.5, (760, 1100)
    if t < 5.2:  # 2: they start circling
        tt = t - 2.5
        im = orbit_scene(tt + 0.2, speed=0.25 + 0.15 * tt)
        label(im, "LAP 1")
        return im, 1.05, (540, 1050)
    if t < 7.1:  # 3: boss close-up, finger circles
        tt = t - 5.2
        im = room(hh=9, mm=0)
        sp = sprite("boss", t, "point", "talk", hand=1)
        place(im, sp, 560, 1684, 2.2)
        d = ImageDraw.Draw(im)
        a = tt * 9
        fx, fy = 590 + 60 * math.cos(a), 590 + 40 * math.sin(a)
        d.arc([672, 400, 852, 540], 0, (tt * 520) % 360, fill=(255, 255, 255), width=10)
        label(im, "9:00 AM", y=170)
        return im, 1.0 + 0.05 * tt, (540, 700)
    if t < 9.05:  # 4: night, still walking
        tt = t - 7.1
        im = orbit_scene(tt + 3, night=True, hh=11, mm=47, speed=0.4, expr="tired")
        label(im, "11:47 PM", y=170); label(im, "LAP 39", y=270, color=(255, 255, 255))
        return im, 1.05 + 0.03 * tt, (540, 1050)
    if t < 11.25:  # 5: accounting fainted
        tt = t - 9.05
        im = orbit_scene(tt + 6, night=True, hh=0, mm=12, speed=0.35, expr="tired", skip="acct")
        place(im, sprite("acct", t, "stand", "x"), 520, 1700, 1.05, rot=90)
        d = ImageDraw.Draw(im)
        for i, (px, py, r) in enumerate(((260, 1700, -12), (700, 1690, 15), (640, 1780, -5))):
            d.rectangle([px, py, px + 90, py + 60], fill="white", outline=INK, width=3)
            for k in range(3): d.line([px + 10, py + 15 + k * 14, px + 80, py + 15 + k * 14], fill=(160, 160, 170), width=3)
        label(im, "LAP 40", y=170); label(im, "ACCOUNTING", y=1880, color=(255, 255, 255))
        return im, 1.08, (500, 1300)
    if t < 15.0:  # 6: Linda came prepared
        tt = t - 11.25
        im = orbit_scene(tt + 9, night=True, hh=1, mm=30, speed=0.3, expr="tired", skip="linda")
        vignette(im, 140, (540, 1300, 520))
        place(im, sprite("linda", t, "walk", "smug" if tt > 1.2 else "normal", walk=t * 6), 540, 1700, 1.2)
        d = ImageDraw.Draw(im)
        bx, by = 690, 1180 + 6 * math.sin(t * 6)
        d.rounded_rectangle([bx, by, bx + 150, by + 190], 14, fill=(230, 50, 60), outline=INK, width=5)
        d.text((bx + 75, by + 95), "CHIPS", font=F_SM, fill="white", anchor="mm", stroke_width=3, stroke_fill=INK)
        if tt > 1.2:
            label(im, "SHE CAME PREPARED", y=1800, color=(255, 255, 255))
        label(im, "LINDA", y=170)
        return im, 1.0 + 0.04 * tt, (540, 1200)
    if t < 21.0:  # 7: intern raises hand
        tt = t - 15.0
        im = room(night=True, hh=2, mm=58)
        hand = min(1, max(0, (tt - 0.6) / 0.6))
        expr = "nervous" if t < 19.7 else "talk"
        place(im, sprite("intern", t, "stand", expr, hand=hand), 540, 1960, 2.6)
        vignette(im, 200, (540, 900, 560))
        label(im, "THE INTERN", y=170)
        z = 1.0 + 0.03 * tt + (0.18 if t > 19.7 else 0)
        return im, z, (540, 820)
    if t < 25.0:  # 8: everyone frozen
        tt = t - 21.0
        im = room(night=True, hh=3, mm=0)
        row = [("w1", 170), ("linda", 360), ("boss", 560), ("w3", 760), ("w2", 930)]
        for n, x in row:
            place(im, sprite(n, t, "stand", "shock"), x, 1330, 0.85)
        d = ImageDraw.Draw(im)
        my = 1000 + min(1, tt / 0.5) ** 2 * 300
        d.rounded_rectangle([640, my, 700, my + 66], 8, fill="white", outline=INK, width=4)
        if tt > 0.5:
            for k in range(6):
                a = math.radians(200 + k * 28)
                d.ellipse([670 + math.cos(a) * 80 - 12, 1330 + math.sin(a) * 50 - 12, 670 + math.cos(a) * 80 + 12, 1330 + math.sin(a) * 50 + 12], fill=(110, 70, 40))
        label(im, "SILENCE.", y=170, color=(255, 255, 255))
        sh = 14 if tt < 0.35 else 0
        return im, 1.06, (540 + random.randint(-sh, sh), 1150 + random.randint(-sh, sh))
    # 9: CEO
    tt = t - 25.0
    im = Image.new("RGBA", (W, H), (30, 36, 80, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 1200], fill=(250, 190, 120))
    rng = random.Random(9)
    for bx in range(0, W, 110):
        bh = rng.randint(380, 900)
        d.rectangle([bx, 1200 - bh, bx + 96, 1200], fill=(70, 80, 130))
        for wy in range(1200 - bh + 30, 1180, 60):
            for wx in (bx + 18, bx + 58): d.rectangle([wx, wy, wx + 20, wy + 30], fill=(255, 230, 150))
    for x in range(0, W, 270): d.rectangle([x, 0, x + 18, 1200], fill=(40, 40, 50))
    d.rectangle([0, 1200, W, H], fill=(90, 60, 50))
    d.rounded_rectangle([290, 640, 790, 1500], 90, fill=(80, 40, 30), outline=INK, width=8)
    place(im, sprite("intern", t, "stand", "happy"), 540, 1760, 1.6)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([90, 1380, 990, 1520], 20, fill=(120, 70, 40), outline=INK, width=8)
    d.rectangle([60, 1500, 1020, H], fill=(100, 58, 32), outline=INK, width=8)
    d.rounded_rectangle([390, 1300, 690, 1390], 12, fill=(240, 200, 70), outline=INK, width=6)
    d.text((540, 1345), "CEO", font=F_LBL, fill=INK, anchor="mm")
    for k in range(10):
        a = t * 3 + k
        sx, sy = 540 + 420 * math.cos(a * 1.3 + k), 900 + 500 * math.sin(a * 0.9 + k * 2)
        r = 10 + 8 * abs(math.sin(t * 6 + k))
        d.polygon([(sx, sy - r * 2), (sx + r * .5, sy - r * .5), (sx + r * 2, sy), (sx + r * .5, sy + r * .5), (sx, sy + r * 2), (sx - r * .5, sy + r * .5), (sx - r * 2, sy), (sx - r * .5, sy - r * .5)], fill=(255, 240, 150))
    label(im, "CORNER OFFICE", y=170)
    return im, 1.0 + 0.05 * tt, (540, 1000)

def caption(canvas, t):
    for s, e, words in CAPS:
        if s <= t < e:
            pop = min(1.0, (t - s) / 0.08)
            sc = 0.85 + 0.15 * pop
            font = ImageFont.truetype(BOLD, int(112 * sc))
            d = ImageDraw.Draw(canvas)
            parts = [(w, (255, 60, 60) if hot else (255, 255, 255)) for w, hot in words]
            widths = [d.textlength(w, font=font) for w, _ in parts]
            gap = 28 * sc
            total = sum(widths) + gap * (len(parts) - 1)
            if total > W - 80:  # stack
                y = 1520 - 60 * (len(parts) - 1)
                for (w, c) in parts:
                    d.text((W // 2, y), w, font=font, fill=c, anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0)); y += 125
            else:
                x = W / 2 - total / 2
                for (w, c), wd in zip(parts, widths):
                    d.text((x, 1520), w, font=font, fill=c, anchor="lm", stroke_width=10, stroke_fill=(0, 0, 0)); x += wd + gap
            return

def frame(i):
    t = i / FPS
    random.seed(i); LABELS.clear()
    im, z, (zx, zy) = scene(t)
    if z != 1.0:
        cw, ch = W / z, H / z
        x0 = min(max(zx - cw / 2, 0), W - cw); y0 = min(max(zy - ch / 2, 0), H - ch)
        im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)
    draw_labels(im)
    caption(im, t)
    return im.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for tt in [1.0, 3.5, 6.0, 8.0, 10.0, 13.5, 16.5, 20.0, 22.0, 26.0]:
            frame(int(tt * FPS)).resize((360, 640)).save(f"still_{tt:05.1f}.png")
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "video.mp4"], stdin=subprocess.PIPE)
    for i in range(NF):
        p.stdin.write(frame(i).tobytes())
        if i % 90 == 0: print(i, flush=True)
    p.stdin.close(); p.wait()
