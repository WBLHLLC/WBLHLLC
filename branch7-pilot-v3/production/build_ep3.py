import json
exec(open("script_ep3.py").read())
DUR = {l.split()[0]: float(l.split()[1]) for l in open("durs.txt")}
def clips(c):
    sp = T[c][0]
    if sp != "ALL": return [c], DUR[c]
    ks = sorted(k for k in DUR if k.startswith(c + "_")); return ks, max(DUR[k] + 0.04 * i for i, k in enumerate(ks))
TL, t = [], 0.0
for i, (c, shot, p, hold) in enumerate(EV):
    pre = p.get("pre", 0.0)
    if c: ks, dd = clips(c)
    else: ks, dd = [], 0
    d = pre + dd + hold; spk, txt = T[c] if c else (None, None)
    TL.append(dict(i=i, s=t, e=t + d, clip=c, clips=ks, shot=shot, p=p, spk=spk, text=txt, talkStart=t + pre, talkEnd=t + pre + dd)); t += d
caps = []
for e in TL:
    if not e["clip"]: continue
    words = e["text"].upper().split(); ch, k = [], 0
    while k < len(words):
        c = [words[k]]; k += 1
        while k < len(words) and len(" ".join(c + [words[k]])) <= 13 and len(c) < 3: c.append(words[k]); k += 1
        ch.append(" ".join(c))
    w = [len(x) + 3 for x in ch]; tot = sum(w); dur = e["talkEnd"] - e["talkStart"] - 0.05; tt = e["talkStart"] + 0.02
    for x, ww in zip(ch, w): dd = dur * ww / tot; caps.append(dict(a=tt, b=tt + dd, t=x, spk="EVERYONE" if e["spk"] == "ALL" else e["spk"])); tt += dd
names = {"boss": ["GARY PRUITT", "Regional Manager"], "rick": ["RICK DONOVAN", "Sales, 14 years (against his will)"], "brenda": ["BRENDA HALE", "Asst. Regional Coordinator (self-appointed)"],
         "linda": ["LINDA KOWALSKI", "Sales, 22 years"], "intern": ["TYLER", "Intern (unpaid)"], "acct": ["DOUG FENN", "Accounting"]}
json.dump(dict(total=t, events=TL, caps=caps, names=names, ai=dict(start=0, done=0)), open("timeline_ep3.json", "w"))
print("TOTAL", round(t, 2), len(TL))
