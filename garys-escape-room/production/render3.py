import math, sys, random, subprocess, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "short"))
import render as R
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
INK = R.INK
BOLD = R.BOLD
F_CAP = ImageFont.truetype(BOLD, 92)
F_NAME = ImageFont.truetype(BOLD, 54)
F_TITLE = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 34)
F_BIG = ImageFont.truetype(BOLD, 96)
F_LBL = ImageFont.truetype(BOLD, 60)
F_SM = ImageFont.truetype(BOLD, 36)

R.CAST["brenda"] = dict(R.CAST["w3"], shirt=(232, 120, 170))
R.CAST["rick"] = dict(R.CAST["w1"])

NAMES = {
    "boss": ("GARY PRUITT", "Regional Manager"),
    "linda": ("LINDA KOWALSKI", "Sales, 22 years"),
    "acct": ("DOUG FENN", "Accounting"),
    "brenda": ("BRENDA HALE", "Asst. Regional Coordinator (self-appointed)"),
    "intern": ("TYLER", "Intern (unpaid)"),
    "raccoon": ("RACCOON", "Senior Associate"),
    "rick": ("RICK DONOVAN", "Sales, 14 years (against his will)"),
}

LINES = {
 1: "Welcome to Gary's Escape Room! One hour to get out, or you're all fired!",
 2: "Fired? From a fake room? Gary, it's Tuesday! I got stuff to do!",
 3: 'Like what?',
 4: "Like anything else! I'd rather get a root canal, Gary! With no numbing! From you!",
 5: 'Is this even legal?',
 6: "It's team building, Doug. Laws don't apply to bonding.",
 7: "That's what every cult leader says right before they pass out the juice boxes!",
 8: 'Every year this guy reads one article. One! Morale is down. You know what kills morale? Getting locked in a room with Gary!',
 9: 'I volunteer as team captain!',
 10: "Of course you do. You'd volunteer to carry Gary's luggage.",
 11: "I DID carry Gary's luggage. It was an honor.",
 12: 'First clue! I have keys, but open no locks. What am I?',
 13: 'A keyboard.',
 14: 'Who told you?!',
 15: "It's on every popsicle stick. Every one.",
 16: "The kid solved it in one second! Give him your job, Gary. I'm serious. Give the kid the job!",
 17: "Tyler is smart. Too smart. So I moved his desk to the parking lot. He's doing great. He's got a nice tan.",
 18: 'Clue two is taped under the snack table!',
 19: 'What did it look like?',
 20: 'Doug.',
 21: 'It was laminated. I thought it was a cracker.',
 22: 'You thought laminated paper was a cracker? What crackers are you buying, Doug?!',
 23: 'The store brand.',
 24: "That's your problem right there!",
 25: 'Doug has eaten three clues, a warranty card, and my business card. While I was handing it to him. Eye contact the whole time.',
 26: 'Team, we need trust! Trust fall! Doug, catch me!',
 27: 'I got a sandwich.',
 28: 'Wow. He picked the sandwich. Honestly? I respect it.',
 29: 'Great teamwork, everyone.',
 30: 'Final clue! The key is hidden somewhere in this room!',
 31: "Gary, that door doesn't lock. It's never locked.",
 32: 'It locks emotionally, Linda.',
 33: "Emotionally?! You know what locks emotionally? My marriage! I don't need it at work too!",
 34: "Two hours! Two hours! I could've driven to another state! I could've started a new life!",
 35: 'I searched every ceiling tile! I found a raccoon!',
 36: "Leave him. He's been here longer than you.",
 37: 'The raccoon has seniority? The raccoon has a better parking spot than me!',
 38: 'Gary, I really need the bathroom.',
 39: 'Then solve the puzzle, Doug!',
 40: "He's not gonna solve it, Gary! He's gonna eat it!",
 41: "Um. Is it this key? It's taped to your forehead.",
 42: 'Are you kidding me?',
 43: "It was on your FACE! All day! I've been staring at it for two hours thinking it was a weird mole!",
 44: 'Nobody look at me.',
 45: 'Everybody look at him!',
 46: "I taped it there at nine a.m. so I wouldn't lose it. Did I lose it? No. So technically, I'm the only one who did their job today.",
 47: "I'm going home.",
 48: "Linda! The game isn't over!",
 49: "It's six p.m., Gary.",
 50: 'The game is over.',
 51: "Three weeks here. My mom says it's character building. I think she's in on it.",
 52: "You know the worst part? Tomorrow he's gonna do it again. And I'm gonna show up. Why? Because I got a mortgage! That's the real escape room!",
 53: 'Great job, team! Next week: murder mystery!',
 54: "Who's the victim?",
 55: 'Morale.',
 56: "No, Gary. It's gonna be you.",
 57: "I'm bringing snacks.",
}
SPK = {1: 'GARY', 2: 'RICK', 3: 'GARY', 4: 'RICK', 5: 'DOUG', 6: 'GARY', 7: 'RICK', 8: 'RICK', 9: 'BRENDA', 10: 'RICK', 11: 'BRENDA', 12: 'GARY', 13: 'TYLER', 14: 'GARY', 15: 'TYLER', 16: 'RICK', 17: 'GARY', 18: 'GARY', 19: 'DOUG', 20: 'GARY', 21: 'DOUG', 22: 'RICK', 23: 'DOUG', 24: 'RICK', 25: 'BRENDA', 26: 'BRENDA', 27: 'DOUG', 28: 'RICK', 29: 'BRENDA', 30: 'GARY', 31: 'LINDA', 32: 'GARY', 33: 'RICK', 34: 'RICK', 35: 'BRENDA', 36: 'GARY', 37: 'RICK', 38: 'DOUG', 39: 'GARY', 40: 'RICK', 41: 'TYLER', 42: 'RICK', 43: 'RICK', 44: 'GARY', 45: 'RICK', 46: 'GARY', 47: 'LINDA', 48: 'GARY', 49: 'LINDA', 50: 'GARY', 51: 'TYLER', 52: 'RICK', 53: 'GARY', 54: 'DOUG', 55: 'GARY', 56: 'RICK', 57: 'LINDA'}
DUR = {}
for ln in open(os.path.join(os.path.dirname(__file__), "durs.txt")):
    k, v = ln.split(); DUR[int(k[1:])] = float(v)

# --------------------------- timeline -------------------------------------------
# (kind, line_or_None, shot, params, hold_after)
EV = [
 ("line", 1, "group", {"focus": "boss", "z": 1.15}, 0.1),
 ("line", 2, "close", {"who": "rick", "expr": "angry", "yell": True}, 0.1),
 ("line", 3, "close", {"who": "boss"}, 0.05),
 ("line", 4, "close", {"who": "rick", "expr": "angry", "yell": True}, 0.15),
 ("line", 5, "close", {"who": "acct", "expr": "nervous"}, 0.1),
 ("line", 6, "group", {"focus": "boss", "z": 1.3}, 0.1),
 ("line", 7, "close", {"who": "rick", "expr": "angry"}, 0.35),
 ("beat", None, "title", {}, 2.0),
 ("line", 8, "th", {"who": "rick", "expr": "angry"}, 0.25),
 ("line", 9, "close", {"who": "brenda", "hand": 1}, 0.05),
 ("line", 10, "close", {"who": "rick"}, 0.1),
 ("line", 11, "close", {"who": "brenda", "expr": "happy"}, 0.35),
 ("line", 12, "group", {"focus": "boss", "z": 1.2}, 0.1),
 ("line", 13, "close", {"who": "intern"}, 0.05),
 ("line", 14, "close", {"who": "boss", "expr": "shock", "yell": True}, 0.05),
 ("line", 15, "close", {"who": "intern"}, 0.1),
 ("line", 16, "close", {"who": "rick", "expr": "angry", "yell": True}, 0.3),
 ("line", 17, "th", {"who": "boss"}, 0.25),
 ("line", 18, "group", {"focus": "boss", "z": 1.2}, 0.1),
 ("line", 19, "close", {"who": "acct", "sandwich": True}, 0.05),
 ("line", 20, "close", {"who": "boss", "expr": "tired"}, 0.15),
 ("line", 21, "close", {"who": "acct", "sandwich": True, "expr": "happy"}, 0.1),
 ("line", 22, "close", {"who": "rick", "expr": "angry", "yell": True}, 0.05),
 ("line", 23, "close", {"who": "acct", "sandwich": True}, 0.05),
 ("line", 24, "close", {"who": "rick", "expr": "angry", "yell": True}, 0.3),
 ("line", 25, "th", {"who": "brenda"}, 0.25),
 ("line", 26, "group", {"focus": "brenda", "z": 1.35, "brenda_front": True}, 0.05),
 ("line", 27, "close", {"who": "acct", "sandwich": True}, 0.0),
 ("beat", None, "trustfall", {}, 1.6),
 ("line", 28, "close", {"who": "rick"}, 0.15),
 ("line", 29, "floor", {}, 0.3),
 ("line", 30, "group", {"focus": "boss", "z": 1.25}, 0.1),
 ("line", 31, "close", {"who": "linda", "expr": "tired"}, 0.05),
 ("line", 32, "close", {"who": "boss"}, 0.05),
 ("line", 33, "close", {"who": "rick", "expr": "angry", "yell": True}, 0.1),
 ("beat", None, "stare", {"who": "linda"}, 0.9),
 ("beat", None, "card", {"text": "2 HOURS LATER"}, 1.0),
 ("line", 34, "montage", {}, 0.1),
 ("line", 35, "close", {"who": "brenda", "messy": True}, 0.05),
 ("line", 36, "close", {"who": "boss"}, 0.05),
 ("line", 37, "close", {"who": "rick", "expr": "angry", "yell": True}, 0.1),
 ("beat", None, "raccoon", {}, 1.7),
 ("line", 38, "close", {"who": "acct", "expr": "nervous", "squirm": True}, 0.05),
 ("line", 39, "close", {"who": "boss", "yell": True}, 0.05),
 ("line", 40, "close", {"who": "rick", "expr": "angry", "yell": True}, 0.15),
 ("line", 41, "group", {"focus": "intern", "z": 1.35, "intern_point": True}, 0.0),
 ("beat", None, "keyzoom", {}, 1.9),
 ("line", 42, "close", {"who": "rick", "expr": "shock"}, 0.05),
 ("line", 43, "close", {"who": "rick", "expr": "angry", "yell": True}, 0.1),
 ("line", 44, "close", {"who": "boss", "expr": "nervous"}, 0.05),
 ("line", 45, "group", {"focus": "rick", "z": 1.3}, 0.3),
 ("line", 46, "th", {"who": "boss"}, 0.25),
 ("line", 47, "group", {"focus": "linda", "z": 1.2, "linda_leave": True}, 0.05),
 ("line", 48, "close", {"who": "boss", "yell": True}, 0.05),
 ("line", 49, "door", {}, 0.1),
 ("line", 50, "close", {"who": "boss", "expr": "tired"}, 0.5),
 ("line", 51, "th", {"who": "intern"}, 0.2),
 ("line", 52, "th", {"who": "rick", "expr": "angry"}, 0.3),
 ("line", 53, "group", {"focus": "boss", "z": 1.2, "no_linda": True}, 0.05),
 ("line", 54, "close", {"who": "acct", "sandwich": True}, 0.05),
 ("line", 55, "close", {"who": "boss"}, 0.2),
 ("line", 56, "close", {"who": "rick", "expr": "angry"}, 0.35),
 ("line", 57, "th", {"who": "linda", "snacks": True}, 0.4),
 ("beat", None, "endcard", {}, 2.6),
]
if os.environ.get("CUT") == "short":
    keep = {2, 3, 4, 13, 14, 15, 16, 18, 19, 20, 21, 22, 23, 28, 29, 31, 32, 33, 34, 36, 37, 38}
    _ev = []
    for e in EV:
        if e[1] in keep or (e[1] is None and e[2] in ("trustfall", "stare", "keyzoom")):
            k, ln, shot, p, hold = e
            _ev.append((k, ln, shot, p, min(hold, 0.6) if shot not in ("trustfall", "keyzoom", "stare") else hold * 0.8))
    _ev.append(("beat", None, "endcard", {}, 2.5))
    EV = _ev
TL = []  # (start, end, ev, line_start)
t = 0.0
for ev in EV:
    kind, ln, shot, p, hold = ev
    d = (DUR[ln] if ln else 0) + hold
    TL.append((t, t + d, ev))
    t += d
TOTAL = t

def build_caps():
    caps = []
    for s, e, (kind, ln, shot, p, hold) in TL:
        if not ln: continue
        words = LINES[ln].upper().split()
        chunks, i = [], 0
        while i < len(words):
            c = [words[i]]; i += 1
            while i < len(words) and len(" ".join(c + [words[i]])) <= 13 and len(c) < 3:
                c.append(words[i]); i += 1
            chunks.append(" ".join(c))
        wts = [len(c) + 3 for c in chunks]; tot = sum(wts)
        dur = DUR[ln] - 0.05; tt = s + 0.02
        for c, w in zip(chunks, wts):
            dd = dur * w / tot; caps.append((tt, tt + dd, c, SPK[ln])); tt += dd
    return caps
CAPS = build_caps()
SPKCOL = {"GARY": (255, 90, 90), "RICK": (255, 170, 60), "DOUG": (110, 180, 255), "BRENDA": (255, 130, 200), "LINDA": (190, 140, 255), "TYLER": (120, 220, 120)}

# --------------------------- drawing helpers ------------------------------------
def char(name, t, pose="stand", expr="normal", hand=0.0, walk=0.0, sandwich=False):
    angry = expr == "angry"
    im = R.sprite(name, t, pose, "talk" if angry else expr, walk=walk, hand=hand)
    d = ImageDraw.Draw(im, "RGBA")
    if angry:
        cx, cy = 210, 222
        d.line([cx - 40, cy - 34, cx - 10, cy - 20], fill=INK, width=8); d.line([cx + 10, cy - 20, cx + 40, cy - 34], fill=INK, width=8)
        d.ellipse([cx - 58, cy + 6, cx - 30, cy + 22], fill=(240, 90, 90, 120)); d.ellipse([cx + 30, cy + 6, cx + 58, cy + 22], fill=(240, 90, 90, 120))
    if name == "boss":  # the key, taped to his forehead since 9 a.m.
        bob = abs(math.sin(walk)) * 8 if pose == "walk" else 0
        y = 176 - bob
        d.ellipse([186, y - 11, 206, y + 9], outline=(200, 150, 20), width=6)
        d.line([205, y - 1, 236, y - 1], fill=(220, 170, 30), width=6)
        d.line([228, y, 228, y + 9], fill=(220, 170, 30), width=4); d.line([234, y, 234, y + 7], fill=(220, 170, 30), width=4)
        d.polygon([(200, y - 16), (242, y - 4), (238, y + 6), (196, y - 6)], fill=(235, 235, 220, 150))
    if sandwich:
        x, y = 262, 400
        d.rounded_rectangle([x, y, x + 86, y + 26], 10, fill=(225, 180, 110), outline=INK, width=3)
        d.rectangle([x + 4, y + 24, x + 82, y + 32], fill=(110, 190, 80))
        d.rectangle([x + 4, y + 31, x + 82, y + 37], fill=(220, 80, 80))
        d.rounded_rectangle([x, y + 36, x + 86, y + 58], 10, fill=(225, 180, 110), outline=INK, width=3)
    return im

def place(c, spr, x, y, s, rot=0):
    R.place(c, spr, x, y, s, rot=rot)

def head_of(x, y, s):
    return (x, y - 402 * s)

def door(im, x=560, open_=False):
    d = ImageDraw.Draw(im)
    d.rectangle([x - 10, 560, x + 190, 1000], fill=(235, 235, 240))
    if open_:
        d.rectangle([x, 570, x + 180, 1000], fill=(40, 36, 50))
        d.polygon([(x + 180, 570), (x + 230, 600), (x + 230, 1000), (x + 180, 1000)], fill=(170, 120, 80), outline=INK)
    else:
        d.rectangle([x, 570, x + 180, 1000], fill=(170, 120, 80), outline=INK, width=5)
        d.ellipse([x + 145, 780, x + 165, 800], fill=(230, 200, 80), outline=INK, width=3)
        d.rectangle([x + 30, 640, x + 150, 720], fill="white", outline=INK, width=3)
        d.text((x + 90, 664), "ESCAPE", font=ImageFont.truetype(BOLD, 24), fill=(200, 30, 30), anchor="mm")
        d.text((x + 90, 696), "ROOM", font=ImageFont.truetype(BOLD, 24), fill=(200, 30, 30), anchor="mm")

def conf_room(t, evening=False, door_open=False):
    im = R.room(night=False, hh=17 if evening else 9, mm=58 if evening else 5)
    door(im, open_=door_open)
    return im

POS = {"brenda": (320, 1085, .62), "intern": (520, 1085, .62), "linda": (760, 1085, .62),
       "acct": (200, 1580, .85), "rick": (520, 1580, .85), "boss": (860, 1580, .9)}

def group(t, p, line_t):
    im = conf_room(t, evening=p.get("linda_leave") or p.get("no_linda"))
    pos = dict(POS)
    if p.get("brenda_front"): pos["brenda"] = (520, 1580, .9); pos.pop("rick")
    if p.get("no_linda"): pos.pop("linda")
    if p.get("linda_leave"):
        lx = 760 - min(1, line_t / 1.6) * 110
        pos["linda"] = (lx, 1085, .62)
    focus = p.get("focus")
    for n in ("brenda", "intern", "linda"):
        if n in pos and pos[n][1] < 1200:
            x, y, s = pos[n]
            e = "talk" if n == focus else ("smug" if n == "linda" else "normal")
            pose = "walk" if (n == "linda" and p.get("linda_leave")) else "stand"
            hand = 1 if (n == "intern" and p.get("intern_point")) else 0
            place(im, char(n, t, "point" if hand else pose, e, hand=hand, walk=t * 6), x, y, s)
    R.table(im)
    for n in ("acct", "rick", "brenda", "boss"):
        if n in pos and pos[n][1] > 1200:
            x, y, s = pos[n]
            e = ("angry" if n == "rick" else "talk") if n == focus else ("tired" if n == "rick" else "normal")
            hand = 1 if (n == "boss" and focus == "boss") or (n == "brenda" and p.get("brenda_front")) else 0
            place(im, char(n, t, "point" if n == "boss" and hand else "stand", e, hand=hand, sandwich=(n == "acct")), x, y, s)
    fx, fy, fs = pos.get(focus, (540, 1300, .8))
    hx, hy = head_of(fx, fy, fs)
    return im, (hx, hy + 120)

def close(t, p, line_t, talking):
    who = p["who"]
    if who == "boss" and p.get("yell"): talking = True
    im = conf_room(t, evening=False)
    if p.get("messy"):
        d = ImageDraw.Draw(im)
        for k in range(30):
            rx, ry = random.Random(k).randint(200, 900), random.Random(k + 99).randint(300, 900)
            d.ellipse([rx, ry, rx + 8, ry + 8], fill=(200, 200, 200))
    expr = p.get("expr", "normal")
    if talking and expr in ("normal",): expr = "talk"
    if not talking and expr == "angry": expr = "tired"
    x = 540
    if p.get("squirm"): x += math.sin(t * 20) * 14
    if p.get("yell"): x += math.sin(t * 40) * 6
    place(im, char(who, t, "stand", expr, hand=p.get("hand", 0), sandwich=p.get("sandwich", False)), x, 1624, 2.0)
    if p.get("messy"):
        d = ImageDraw.Draw(im)
        for k in range(14):
            a = k * 0.45
            d.line([540 + 120 * math.cos(a), 560 + 60 * math.sin(a), 540 + 160 * math.cos(a), 520 + 80 * math.sin(a)], fill=(120, 70, 100), width=10)
        d.rectangle([600, 470, 700, 500], fill=(230, 230, 230), outline=INK, width=3)  # ceiling tile chunk
    return im, (540, 820)

def th(t, p, talking):
    who = p["who"]
    pal = {"boss": (196, 176, 140), "linda": (150, 175, 160), "brenda": (190, 170, 200), "intern": (160, 170, 195), "rick": (200, 160, 150)}[who]
    im = Image.new("RGBA", (W, H), pal + (255,))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 120): d.line([x, 0, x, H], fill=tuple(c - 10 for c in pal), width=3)
    # blinds window
    d.rectangle([40, 260, 420, 900], fill=(230, 235, 240), outline=(240, 240, 245), width=14)
    for y in range(280, 890, 26): d.line([54, y, 406, y], fill=(200, 205, 215), width=10)
    # filing cabinet
    d.rectangle([800, 760, 1040, 1300], fill=(150, 155, 165), outline=INK, width=5)
    for y in (800, 960, 1120):
        d.rectangle([815, y, 1025, y + 140], outline=INK, width=4); d.rectangle([890, y + 20, 950, y + 36], fill=(80, 80, 90))
    if who == "boss":
        d.rectangle([520, 280, 760, 470], fill=(240, 230, 200), outline=(120, 90, 50), width=12)
        d.text((640, 330), "MANAGER", font=F_SM, fill=INK, anchor="mm"); d.text((640, 372), "OF THE", font=ImageFont.truetype(BOLD, 26), fill=INK, anchor="mm")
        d.text((640, 414), "MONTH", font=F_SM, fill=INK, anchor="mm")
        d.text((640, 452), "(self-awarded)", font=ImageFont.truetype(BOLD, 18), fill=(90, 90, 90), anchor="mm")
    expr = ("angry" if p.get("expr") == "angry" else "talk") if talking else ("smug" if who == "linda" else "normal")
    jx = math.sin(t * 38) * 5 if (talking and p.get("expr") == "angry") else 0
    place(im, char(who, t, "stand", expr), 560 + jx, 1720, 2.1)
    if p.get("snacks"):
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([700, 1180, 880, 1420], 16, fill=(230, 50, 60), outline=INK, width=6)
        d.text((790, 1300), "CHIPS", font=F_SM, fill="white", anchor="mm", stroke_width=3, stroke_fill=INK)
    if p.get("boom"):
        d = ImageDraw.Draw(im)
        bob = 10 * math.sin(t * 2)
        d.line([300, -10, 470, 150 + bob], fill=(60, 60, 60), width=12)
        d.rounded_rectangle([430, 120 + bob, 560, 190 + bob], 30, fill=(110, 110, 110), outline=INK, width=4)
    return im, (560, 860)

def lower_third(c, who, a):
    if a <= 0: return
    n, ttl = NAMES[who]
    d = ImageDraw.Draw(c, "RGBA")
    x0 = 50 - (1 - a) * 600
    tw = max(d.textlength(n, font=F_NAME), d.textlength(ttl, font=F_TITLE)) + 70
    d.rectangle([x0, 1350, x0 + tw, 1490], fill=(255, 255, 255, 235))
    d.rectangle([x0, 1350, x0 + 14, 1490], fill=(220, 40, 50))
    d.text((x0 + 40, 1395), n, font=F_NAME, fill=INK, anchor="lm")
    d.text((x0 + 40, 1452), ttl, font=F_TITLE, fill=(70, 70, 80), anchor="lm")

def bullpen(t):
    im = Image.new("RGBA", (W, H), (180, 200, 215, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 1000, W, H], fill=(120, 110, 140))
    d.rectangle([0, 980, W, 1004], fill=(235, 235, 240))
    d.rectangle([120, 220, 960, 360], fill=(30, 60, 120), outline=INK, width=6)
    d.text((540, 270), "MIDSTATE OFFICE SUPPLY", font=ImageFont.truetype(BOLD, 52), fill="white", anchor="mm")
    d.text((540, 325), "BRANCH 7", font=F_SM, fill=(255, 210, 60), anchor="mm")
    for (n, x, y) in (("linda", 270, 1180), ("acct", 810, 1180), ("brenda", 270, 1620), ("intern", 810, 1620)):
        place(im, char(n, t, "stand", "normal", sandwich=(n == "acct")), x, y, 0.62)
        dd = ImageDraw.Draw(im)
        dd.rectangle([x - 170, y - 90, x + 170, y + 10], fill=(150, 100, 65), outline=INK, width=5)
        dd.rectangle([x + 60, y - 200, x + 170, y - 100], fill=(50, 55, 70), outline=INK, width=5)
        dd.rectangle([x + 105, y - 100, x + 125, y - 90], fill=(50, 55, 70))
    place(im, char("boss", t, "walk", "talk", walk=t * 6), 540 + 200 * math.sin(t * 0.6), 1500, 0.8)
    return im, (540, 1000)

def montage(t, lt):
    im = conf_room(t)
    d = ImageDraw.Draw(im)
    R.clock(d, 800, 330, 110, 9 + lt * 0.6, (lt * 600) % 60)
    place(im, char("intern", t, "stand", "tired"), 520, 1250, .62)
    R.table(im)
    place(im, char("acct", t, "stand", "x", sandwich=True), 520, 1040, .55, rot=90)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([110, 1500, 520, 1640], 60, fill=(130, 80, 180), outline=INK, width=5)
    place(im, char("linda", t, "stand", "smug"), 150, 1570, .55, rot=-90)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([110, 1540, 470, 1660], 50, fill=(150, 95, 200), outline=INK, width=5)
    # brenda: only legs dangling from ceiling
    for k, lx in enumerate((640, 700)):
        sw = 20 * math.sin(t * 4 + k)
        d.rounded_rectangle([lx + sw, 0, lx + 40 + sw, 300], 12, fill=(40, 40, 50), outline=INK, width=4)
        d.rounded_rectangle([lx - 6 + sw, 290, lx + 52 + sw, 320], 10, fill=(30, 25, 25))
    place(im, char("boss", t, "point", "talk", hand=1), 860, 1600, .92)
    return im, (540, 1100)

def raccoon(t, lt):
    im = Image.new("RGBA", (W, H), (225, 225, 220, 255))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 270): d.line([x, 0, x, H], fill=(170, 170, 165), width=8)
    for y in range(0, H, 270): d.line([0, y, W, y], fill=(170, 170, 165), width=8)
    d.rectangle([270, 540, 810, 1080], fill=(25, 22, 30))
    yy = 900 - min(1, lt / 0.5) * 160
    d.polygon([(380, yy - 140), (430, yy - 250), (480, yy - 140)], fill=(120, 120, 125), outline=INK)
    d.polygon([(600, yy - 140), (650, yy - 250), (700, yy - 140)], fill=(120, 120, 125), outline=INK)
    d.rounded_rectangle([340, yy - 180, 740, yy + 160], 120, fill=(140, 140, 145), outline=INK, width=6)
    d.rounded_rectangle([360, yy - 80, 720, yy + 10], 45, fill=(35, 32, 38))
    for ex in (450, 630):
        d.ellipse([ex - 32, yy - 66, ex + 32, yy - 2], fill="white"); d.ellipse([ex - 12, yy - 44, ex + 12, yy - 20], fill=INK)
    d.ellipse([510, yy + 50, 570, yy + 95], fill=INK)
    d.rectangle([270, 1080, 810, 1300], fill=(140, 140, 145))
    return im, (540, 900)

# --------------------------- frame --------------------------------------------------
def frame(i):
    t = i / FPS
    random.seed(i)
    ev, s = None, 0
    for (a, b, e) in TL:
        if a <= t < b: ev, s = e, a; break
    if ev is None: ev, s = TL[-1][2], TL[-1][0]
    kind, ln, shot, p, hold = ev
    lt = t - s
    talking = ln is not None and lt < DUR[ln]
    z, lower, overlay = 1.04, None, []
    if shot == "establish":
        im, c = bullpen(t); z = 1.04 + 0.03 * lt
        overlay.append(("A DOCUMENTARY", 1700, (255, 255, 255)))
    elif shot == "title":
        im = Image.new("RGBA", (W, H), (12, 12, 16, 255)); c = (540, 960); z = 1.0
        d = ImageDraw.Draw(im)
        a = min(1, lt / 0.5)
        col = tuple(int(255 * a) for _ in range(3))
        d.text((540, 880), "GARY'S", font=F_BIG, fill=col, anchor="mm")
        d.text((540, 1000), "ESCAPE ROOM", font=F_BIG, fill=(int(255 * a), int(60 * a), int(60 * a)), anchor="mm")
        d.text((540, 1110), "a Midstate Office Supply documentary", font=F_TITLE, fill=tuple(int(170 * a) for _ in range(3)), anchor="mm")
    elif shot == "th":
        im, c = th(t, p, talking); lower = p["who"]
        z = 1.04 + 0.02 * lt
    elif shot == "group":
        im, c = group(t, p, lt)
        zt = p.get("z", 1.2)
        k = min(1, lt / 0.6)
        z = 1.04 + (zt - 1.04) * (k * k * (3 - 2 * k))
    elif shot == "close":
        im, c = close(t, p, lt, talking)
        z = 1.06 + (0.25 if (not talking and lt > DUR[ln] + 0.1 and hold >= 1) else 0)
    elif shot == "floor":
        im = conf_room(t); c = (540, 1300); z = 1.15
        place(im, char("brenda", t, "stand", "talk" if talking else "tired"), 560, 1520, 1.0, rot=90)
        place(im, char("acct", t, "stand", "normal", sandwich=True), 860, 1450, .85)
    elif shot == "trustfall":
        im = conf_room(t); c = (620, 1100)
        ang = min(1, max(0, (lt - 0.5) / 0.5)) ** 2 * 90
        place(im, char("acct", t, "stand", "normal" if lt < 1.0 else "shock", sandwich=True), 860 if lt < 0.6 else 960, 1580, .9)
        spr = char("brenda", t, "stand", "shock" if ang > 10 else "smug", hand=1 if ang < 5 else 0)
        if ang < 1:
            place(im, spr, 540, 1580, .9)
        else:
            rot = spr.rotate(-ang, expand=True, center=(210, 620), resample=Image.BICUBIC)
            sc = .9
            rot = rot.resize((int(rot.width * sc), int(rot.height * sc)))
            px = 540 - rot.width / 2 + math.sin(math.radians(ang)) * 300 * sc
            py = 1580 - rot.height / 2 - math.cos(math.radians(ang)) * 300 * sc + 300 * sc * (ang / 90) * 0.3
            im.alpha_composite(rot, (int(px), int(py)))
        if lt > 1.0:
            d = ImageDraw.Draw(im)
            d.text((760, 1350), "THUD.", font=F_BIG, fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=INK)
        z = 1.08 + (0.05 if 1.0 < lt < 1.15 else 0)
    elif shot == "stare":
        im, c = close(t, {"who": p["who"], "expr": "tired"}, lt, False)
        k = min(1, lt / 0.15); z = 1.06 + 0.5 * k
    elif shot == "card":
        im = Image.new("RGBA", (W, H), (12, 12, 16, 255)); c = (540, 960); z = 1.0
        ImageDraw.Draw(im).text((540, 960), p["text"], font=F_BIG, fill=(255, 214, 40), anchor="mm")
    elif shot == "montage":
        im, c = montage(t, lt); z = 1.06
    elif shot == "raccoon":
        im, c = raccoon(t, lt); z = 1.04; lower = "raccoon" if lt > 0.6 else None
    elif shot == "keyzoom":
        im, c = close(t, {"who": "boss", "expr": "normal"}, lt, False)
        k = min(1, lt / 0.25); z = 1.06 + 2.2 * (k * k)
        c = (540 + 26, 820 - 210)
        if lt > 0.5:
            overlay.append(("9:00 AM. KEY SECURED.", 1480, (255, 70, 70)))
    elif shot == "door":
        im = conf_room(t, evening=True, door_open=True); c = (650, 900); z = 1.25
        place(im, char("linda", t, "stand", "talk" if talking else "smug"), 650, 1010, .62)
    elif shot == "endcard":
        im = Image.new("RGBA", (W, H), (12, 12, 16, 255)); c = (540, 960); z = 1.0
        d = ImageDraw.Draw(im)
        d.text((540, 820), "NEXT WEEK:", font=F_LBL, fill=(200, 200, 200), anchor="mm")
        d.text((540, 940), "MURDER MYSTERY", font=F_BIG, fill=(255, 60, 60), anchor="mm")
        d.text((540, 1060), "(the victim is morale)", font=F_TITLE, fill=(170, 170, 170), anchor="mm")
        d.text((540, 1300), "FOLLOW FOR EPISODE 2", font=F_LBL, fill=(255, 214, 40), anchor="mm")
    # handheld documentary camera
    jx = math.sin(t * 1.7) * 7 + math.sin(t * 3.3) * 3
    jy = math.cos(t * 1.3) * 6 + math.sin(t * 2.9) * 3
    if shot in ("title", "card", "endcard"): jx = jy = 0
    cw, ch = W / z, H / z
    x0 = min(max(c[0] + jx - cw / 2, 0), W - cw); y0 = min(max(c[1] + jy - ch / 2, 0), H - ch)
    im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)
    if lower:
        lower_third(im, lower, min(1, lt / 0.3) if lt < 3.5 else max(0, 1 - (lt - 3.5) / 0.3))
    d = ImageDraw.Draw(im)
    for text, y, col in overlay:
        d.text((540, y), text, font=F_LBL, fill=col, anchor="mm", stroke_width=7, stroke_fill=INK)
    for a, b, txt, spk in CAPS:
        if a <= t < b:
            pop = min(1, (t - a) / 0.06)
            f = ImageFont.truetype(BOLD, int(92 * (0.88 + 0.12 * pop)))
            d.text((540, 1645), spk, font=ImageFont.truetype(BOLD, 48), fill=SPKCOL[spk], anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
            d.text((540, 1740), txt, font=f, fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
            break
    return im.convert("RGB")

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "info":
        print("TOTAL", round(TOTAL, 2))
        for a, b, e in TL: print(f"{a:7.2f} {b:7.2f} {e[0]} {e[1]} {e[2]}")
    elif mode == "stills":
        ts = [float(x) for x in sys.argv[2:]]
        for tt in ts: frame(int(tt * FPS)).resize((360, 640)).save(f"st_{tt:06.1f}.png")
    else:
        a, b, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(frame(i).tobytes())
        p.stdin.close(); p.wait()
