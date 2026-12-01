import json, sys, os
sys.path.insert(0, os.path.abspath("../office2")); os.chdir(os.path.abspath("../office2"))
import render3 as V2
os.chdir(os.path.dirname(os.path.abspath(__file__)))
DUR = {l.split()[0]: float(l.split()[1]) for l in open("durs.txt")}
NEW = {"C1": ("RICK", "Nine hours. We've been locked in this room... for nine hours."), "C2": ("DOUG", "I ate the last clue."),
       "C3": ("BRENDA", "There's a raccoon up here!"), "C4": ("GARY", "Nobody panic! The key is somewhere in this room!"),
       "N1": ("GARY", "Welcome to Gary's Escape Room! You have one hour to find the key. Fail, and you're all fired!"),
       "N7": ("RICK", "That's not bonding. That's a hostage situation with name tags."),
       "N18": ("TYLER", "My desk is in the parking lot. It rained Tuesday. My keyboard is a fish tank now."),
       "N34": ("RICK", "Emotionally?! Gary, that's not a lock. That's a feeling!"),
       "N43": ("RICK", "It was on your FACE! All day! I've been staring at it for nine hours thinking it was a weird mole!"),
       "N56": ("RICK", "Can I be the victim?")}
def info(c):
    if c in NEW: return NEW[c]
    n = int(c[1:]); return V2.SPK[n], V2.LINES[n]
COLD = {"cold": True, "chaos": True}
CH = {"chaos": True, "evening": True}
BC = {"brendaCeil": True, "lindaBag": True, "evening": True}
BN = {"brendaCeil": True, "noLinda": True, "evening": True}
EV = [
 ("C1", "coldwide", COLD, 0.25), ("C2", "colddoug", COLD, 0.2), ("C3", "coldlegs", COLD, 0.15), ("C4", "close", dict(COLD, who="boss", yell=True), 0.35),
 (None, "title", {}, 1.7), (None, "card", {"text": "9 HOURS EARLIER"}, 1.3),
 ("N1", "group", {"focus": "boss", "z": 1.2, "timer": 1}, 0.1),
 ("L02", "close", {"who": "rick", "expr": "angry", "yell": True}, 0.1), ("L03", "close", {"who": "boss"}, 0.05),
 ("L04", "close", {"who": "rick", "expr": "angry", "yell": True}, 0.15), ("L05", "close", {"who": "acct", "expr": "nervous"}, 0.1),
 ("L06", "group", {"focus": "boss", "z": 1.3}, 0.1), ("N7", "close", {"who": "rick", "expr": "angry"}, 0.35),
 ("L08", "th", {"who": "rick", "expr": "angry"}, 0.25), ("L09", "close", {"who": "brenda", "hand": 1}, 0.05),
 ("L10", "close", {"who": "rick"}, 0.1), ("L11", "close", {"who": "brenda", "expr": "happy"}, 0.35),
 ("L12", "group", {"focus": "boss", "z": 1.2, "banner": "CLUE 1 OF 3", "clue": "1/3"}, 0.1), ("L13", "close", {"who": "intern"}, 0.05),
 ("L14", "close", {"who": "boss", "expr": "shock", "yell": True}, 0.05), ("L15", "close", {"who": "intern"}, 0.1),
 ("L16", "close", {"who": "rick", "expr": "angry", "yell": True}, 0.3), ("L17", "th", {"who": "boss"}, 0.2), ("N18", "th", {"who": "intern", "fish": True}, 0.3),
 ("L18", "group", {"focus": "boss", "z": 1.2, "banner": "CLUE 2 OF 3", "clue": "2/3"}, 0.1), ("L19", "close", {"who": "acct"}, 0.05),
 ("L20", "close", {"who": "boss", "expr": "tired"}, 0.15), ("L21", "close", {"who": "acct", "expr": "happy"}, 0.1),
 ("L22", "close", {"who": "rick", "expr": "angry", "yell": True}, 0.05), ("L23", "close", {"who": "acct"}, 0.05),
 ("L24", "close", {"who": "rick", "expr": "angry", "yell": True}, 0.3), ("L25", "th", {"who": "brenda"}, 0.25),
 ("L26", "group", {"focus": "brenda", "brenda_front": True}, 0.05), ("L27", "close", {"who": "acct"}, 0.0),
 (None, "trustfall", {}, 1.6), ("L28", "close", {"who": "rick"}, 0.15), ("L29", "floor", {}, 0.3),
 ("L30", "group", {"focus": "boss", "z": 1.25, "banner": "FINAL CLUE", "clue": "3/3"}, 0.1), ("L31", "close", {"who": "linda", "expr": "tired"}, 0.05),
 ("L32", "close", {"who": "boss"}, 0.05), ("N34", "close", {"who": "rick", "expr": "angry", "yell": True}, 0.1),
 (None, "stare", {"who": "linda"}, 0.9), (None, "timesup", {"banner": "TIME'S UP!"}, 1.4),
 (None, "card", {"text": "8 HOURS LATER"}, 1.1), (None, "montage", {"chaos": True}, 2.6),
 ("C1", "chaoswide", CH, 0.2), ("C2", "colddoug", CH, 0.15), ("C3", "coldlegs", CH, 0.1), (None, "raccoon", CH, 1.7),
 ("L36", "close", dict(BC, who="boss"), 0.05), ("L37", "close", dict(BC, who="rick", expr="angry", yell=True), 0.15),
 ("C4", "group", dict(BC, focus="boss", z=1.25), 0.1),
 ("L38", "close", dict(BC, who="acct", expr="nervous", squirm=True), 0.05), ("L39", "close", dict(BC, who="boss", yell=True), 0.05),
 ("L40", "close", dict(BC, who="rick", expr="angry", yell=True), 0.15), ("L41", "group", dict(BC, focus="intern", z=1.35, intern_point=True), 0.0),
 (None, "keyzoom", BC, 1.9), ("L42", "close", dict(BC, who="rick", expr="shock", keyShock=True), 0.05), ("N43", "close", dict(BC, who="rick", expr="angry", yell=True), 0.1),
 ("L44", "close", dict(BC, who="boss", expr="nervous"), 0.05), ("L45", "group", dict(BC, focus="rick", z=1.3, lookAtGary=True), 0.3),
 ("L46", "th", {"who": "boss"}, 0.25), ("L47", "group", dict(brendaCeil=True, evening=True, focus="linda", z=1.2, linda_leave=True), 0.05),
 ("L48", "close", dict(BN, who="boss", yell=True), 0.05), ("L49", "door", {"evening": True}, 0.1), ("L50", "close", dict(BN, who="boss", expr="tired"), 0.5),
 ("L51", "th", {"who": "intern"}, 0.2), ("L52", "th", {"who": "rick", "expr": "angry"}, 0.3),
 ("L53", "group", {"focus": "boss", "z": 1.2, "noLinda": True, "evening": True}, 0.05), ("L54", "close", {"who": "acct", "noLinda": True, "evening": True}, 0.05),
 ("L55", "close", {"who": "boss", "noLinda": True, "evening": True}, 0.25), ("N56", "close", {"who": "rick", "expr": "happy", "noLinda": True, "evening": True}, 0.4),
 ("L57", "th", {"who": "linda", "snacks": True}, 0.4), (None, "endcard", {}, 2.8),
]
TL, t = [], 0.0
for i, (c, shot, p, hold) in enumerate(EV):
    d = (DUR[c] if c else 0) + hold
    spk, txt = info(c) if c else (None, None)
    TL.append(dict(i=i, s=t, e=t + d, clip=c, shot=shot, p=p, spk=spk, text=txt, talkEnd=t + (DUR[c] if c else 0))); t += d
caps = []
for e in TL:
    if not e["clip"]: continue
    words = e["text"].upper().split(); ch, k = [], 0
    while k < len(words):
        c = [words[k]]; k += 1
        while k < len(words) and len(" ".join(c + [words[k]])) <= 13 and len(c) < 3: c.append(words[k]); k += 1
        ch.append(" ".join(c))
    w = [len(x) + 3 for x in ch]; tot = sum(w); dur = DUR[e["clip"]] - 0.05; tt = e["s"] + 0.02
    for x, ww in zip(ch, w): dd = dur * ww / tot; caps.append(dict(a=tt, b=tt + dd, t=x, spk=e["spk"])); tt += dd
ts = next(e["s"] for e in TL if e["p"].get("timer")); tz = next(e["s"] for e in TL if e["shot"] == "timesup")
mo = next(e for e in TL if e["shot"] == "montage"); kz = next(e["s"] for e in TL if e["shot"] == "keyzoom")
names = {k: list(v) for k, v in V2.NAMES.items()}
json.dump(dict(total=t, events=TL, caps=caps, names=names, timer=dict(start=ts, zero=tz, mStart=mo["s"], mEnd=mo["e"], key=kz)), open("timeline3.json", "w"))
print("TOTAL", round(t, 2), "events", len(TL))
