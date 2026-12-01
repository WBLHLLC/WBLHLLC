import json
DUR = {l.split()[0]: float(l.split()[1]) for l in open("durs.txt")}
T = {
"C1": ("GARY", "Before we open the holiday bonus... one of you is being replaced. By the A.I."),
"C2": ("RICK", "In December?! Gary, you can't replace people in December! That's the one month we're nice!"),
"C3": ("SYNERGY", "Calculating... who is least necessary."), "C4": ("DOUG", "Please don't say Doug."),
"A1": ("GARY", "Great news, team! Corporate sent us an A.I. assistant. Her name is Synergy, and she's here to help!"),
"A2": ("RICK", "Help? Nothing from corporate has ever been here to help! Last year they sent a ping pong table instead of raises!"),
"A3": ("SYNERGY", "Hello, team. I have read all of your emails. Rick, you have typed 'per my last email' four hundred times."),
"A4": ("RICK", "Because nobody reads my last email!"), "A5": ("SYNERGY", "Doug. Your calendar says 'lunch' from eleven to three."),
"A6": ("DOUG", "It's a big lunch."), "A7": ("GARY", "And on Friday, Synergy decides who gets the holiday bonus... and who gets replaced."),
"A8": ("LINDA", "Gary, I've been quiet quitting since 2009. No robot can quit quieter than me."),
"A9": ("RICK", "Everybody's scared the A.I. will take their job. Not me. Take it! I'll stay home and watch it answer my emails. I'll cc myself so I feel included."),
"A10": ("BRENDA", "Reminder! Secret Santa! Twenty dollar limit!"),
"A11": ("RICK", "Twenty dollars? That's a dozen eggs, Brenda! What am I supposed to buy, half a candle?"),
"A12": ("BRENDA", "It's about the thought!"), "A13": ("RICK", "My thought is I can't afford Secret Santa."),
"A14": ("BRENDA", "I bought Gary's gift in July. I wrapped it in July. It's a mug that says Best Boss. I bought six. In case he breaks one."),
"A15": ("TYLER", "Why do we have to come into the office if we're all on video calls anyway?"), "A16": ("GARY", "Culture, Tyler."),
"A17": ("RICK", "I drove forty minutes to join a video call with the guy sitting next to me! He's on mute! I can hear him!"),
"A18": ("SYNERGY", "Productivity scores are in. Brenda. One hundred and four percent."), "A19": ("BRENDA", "Yes! Wait. How is that even possible?"),
"A20": ("SYNERGY", "You answer emails at three a.m. Please seek help."), "A21": ("SYNERGY", "Tyler. Ninety-eight percent. Rick. Seventy-one percent."),
"A22": ("RICK", "Seventy-one? That's a C minus! I'm getting a C minus from a toaster!"), "A23": ("SYNERGY", "Doug. Snack detected."),
"A24": ("DOUG", "That's not a snack. That's emotional support."),
"A25": ("GARY", "I'm not worried. I'm management. Twenty years. I know where the good stapler is. Can a robot find the good stapler? Probably. But it would have to ask me first."),
"A26": ("LINDA", "Can your robot fix the thermostat?"), "A27": ("SYNERGY", "The thermostat is not connected to anything. It has never been connected to anything."),
"A28": ("LINDA", "I've been turning that dial for twenty-two years."),
"A29": ("SYNERGY", "Analysis complete. The most replaceable position is... Regional Manager."), "A30": ("GARY", "What?!"),
"A31": ("SYNERGY", "Ninety percent of his emails say 'let's circle back.' I can circle back faster."),
"A32": ("RICK", "The robot said what we've all been thinking for nine years!"), "A33": ("GARY", "Synergy. Plan the holiday party. Budget: forty dollars."),
"A34": ("SYNERGY", "Forty dollars. Error. Error. Joy not found."), "A35": ("GARY", "And THAT is why you need a human manager."),
"A36": ("TYLER", "Gary... you crashed her on purpose."), "L44": ("GARY", "Nobody look at me."), "A37": ("GARY", "Okay! Holiday bonuses!"),
"A38": ("RICK", "Is it money? Please tell me it's money."), "A39": ("GARY", "It's a fifteen-dollar gift card... to our own store."),
"A40": ("RICK", "So they're paying me in my own office supplies?!"), "A41": ("LINDA", "I'm regifting mine for Secret Santa. Twenty-dollar limit. I'm five short."),
"A42": ("RICK", "Best part of the holidays? Ten whole days where nobody walks up to my desk and says 'quick question.' That's my gift."),
"A43": ("TYLER", "Synergy works from the parking lot now too. She likes it. She says it's quieter out here."),
}
PC = {"party": True, "cold": True}; P = {"party": True}; PX = {"party": True, "crash": True}
EV = [
 ("C1", "group", dict(PC, focus="boss", z=1.25), 0.15), ("C2", "close", dict(PC, who="rick", expr="angry", yell=True), 0.1),
 ("C3", "ai", dict(PC, screen="analyze"), 0.1), ("C4", "close", dict(PC, who="acct", expr="nervous"), 0.35),
 (None, "title", {}, 1.8), (None, "card", {"text": "3 DAYS EARLIER", "sub": "MONDAY"}, 1.2),
 ("A1", "group", {"focus": "boss", "z": 1.2, "aiStart": True}, 0.1), ("A2", "close", {"who": "rick", "expr": "angry", "yell": True}, 0.1),
 ("A3", "ai", {"screen": "face"}, 0.05), ("A4", "close", {"who": "rick", "expr": "angry", "yell": True}, 0.15),
 ("A5", "ai", {"screen": "text", "text": "LUNCH", "sub": "11:00 AM - 3:00 PM"}, 0.05), ("A6", "close", {"who": "acct"}, 0.3),
 ("A7", "group", {"focus": "boss", "z": 1.3}, 0.1), ("A8", "close", {"who": "linda"}, 0.35), ("A9", "th", {"who": "rick", "expr": "angry"}, 0.25),
 ("A10", "close", {"who": "brenda", "hand": 1, "banner": "SECRET SANTA: $20 LIMIT"}, 0.05), ("A11", "close", {"who": "rick", "expr": "angry", "yell": True}, 0.05),
 ("A12", "close", {"who": "brenda", "expr": "happy"}, 0.05), ("A13", "close", {"who": "rick"}, 0.3), ("A14", "th", {"who": "brenda", "mugs": True}, 0.25),
 (None, "card", {"text": "WEDNESDAY", "sub": "SCORES DAY"}, 0.9),
 ("A15", "close", {"who": "intern"}, 0.05), ("A16", "close", {"who": "boss"}, 0.05), ("A17", "close", {"who": "rick", "expr": "angry", "yell": True}, 0.3),
 ("A18", "ai", {"screen": "text", "text": "104%", "sub": "BRENDA", "banner": "PRODUCTIVITY SCORES"}, 0.05), ("A19", "close", {"who": "brenda", "expr": "happy"}, 0.05),
 ("A20", "ai", {"screen": "text", "text": "3:00 AM", "sub": "LAST EMAIL SENT"}, 0.2), ("A21", "ai", {"screen": "text", "text": "71%", "sub": "RICK"}, 0.05),
 ("A22", "close", {"who": "rick", "expr": "angry", "yell": True}, 0.15), ("A23", "ai", {"screen": "text", "text": "SNACK", "sub": "DETECTED"}, 0.05),
 ("A24", "close", {"who": "acct"}, 0.3), ("A25", "th", {"who": "boss"}, 0.25), ("A26", "close", {"who": "linda"}, 0.05),
 ("A27", "thermo", {}, 0.05), ("A28", "close", {"who": "linda", "expr": "tired", "slowpush": True}, 0.6),
 (None, "card", {"text": "FRIDAY", "sub": "HOLIDAY PARTY"}, 1.1),
 ("C1", "group", dict(P, focus="boss", z=1.15, wide=True), 0.15),
 ("A29", "ai", dict(P, screen="text", text="REGIONAL", sub="MANAGER", aiDone=True), 0.1), ("A30", "close", dict(P, who="boss", expr="shock", yell=True), 0.1),
 ("A31", "ai", dict(P, screen="face"), 0.1), ("A32", "close", dict(P, who="rick", expr="happy"), 0.15), ("A33", "close", dict(P, who="boss", expr="smug"), 0.05),
 ("A34", "ai", dict(P, screen="crashing"), 0.5), ("A35", "close", dict(PX, who="boss", expr="smug"), 0.1), ("A36", "close", dict(PX, who="intern"), 0.05),
 ("L44", "close", dict(PX, who="boss", expr="nervous"), 0.4), ("A37", "group", dict(PX, focus="boss", z=1.25, envelope=True), 0.05),
 ("A38", "close", dict(PX, who="rick"), 0.05), ("A39", "giftcard", PX, 0.2), ("A40", "close", dict(PX, who="rick", expr="angry", yell=True), 0.3),
 ("A41", "th", {"who": "linda", "giftcard": True}, 0.25), ("A42", "th", {"who": "rick"}, 0.3), ("A43", "th", {"who": "intern", "synergyLot": True}, 0.4),
 (None, "endcard", {}, 2.8),
]
TL, t = [], 0.0
for i, (c, shot, p, hold) in enumerate(EV):
    d = (DUR[c] if c else 0) + hold; spk, txt = T[c] if c else (None, None)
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
ai0 = next(e["s"] for e in TL if e["p"].get("aiStart")); ai1 = next(e["s"] for e in TL if e["p"].get("aiDone"))
names = {"boss": ["GARY PRUITT", "Regional Manager"], "rick": ["RICK DONOVAN", "Sales, 14 years (against his will)"], "brenda": ["BRENDA HALE", "Asst. Regional Coordinator (self-appointed)"],
         "linda": ["LINDA KOWALSKI", "Sales, 22 years"], "intern": ["TYLER", "Intern (unpaid)"], "acct": ["DOUG FENN", "Accounting"]}
json.dump(dict(total=t, events=TL, caps=caps, names=names, ai=dict(start=ai0, done=ai1)), open("timeline_pilot.json", "w"))
print("TOTAL", round(t, 2), len(TL))
