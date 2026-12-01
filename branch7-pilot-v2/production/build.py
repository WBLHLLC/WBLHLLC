# Branch 7 ep "Performance Reviews": timeline + frame renderer (AI-painted frames, motion-comic camera)
import json, math, os, sys, subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H, FPS = 1080, 1920, 30
D = json.load(open("ep2.json")); DUR = json.load(open("durs.json"))
F = "/usr/share/fonts/opentype/inter/"
fnt = lambda s, w="ExtraBold": ImageFont.truetype(F + f"Inter-{w}.otf", s)
GAP, TAIL = 0.18, 0.45

# ---------- timeline ----------
def build_timeline():
    ev, t = [], 0.0
    for i, (img, lines, x) in enumerate(D["shots"]):
        e = {"i": i, "img": img, "s": t, "x": x, "lines": []}
        if img == "TITLE" or img == "END": d = x["dur"]
        elif img.startswith("CARD:"): d = 1.15
        else:
            lt = t + x.get("pre", 0.12 if i else 0.3)
            for j, (sp, txt) in enumerate(lines):
                if sp == "ALL":
                    ks = sorted(k for k in DUR if k.startswith(f"{i:02d}_{j}_"))
                    dd = max(DUR[k] + 0.05 * n for n, k in enumerate(ks))
                    e["lines"].append({"sp": sp, "txt": txt, "s": lt, "e": lt + dd, "clips": ks})
                else:
                    k = f"{i:02d}_{j}"; dd = DUR[k]
                    e["lines"].append({"sp": sp, "txt": txt, "s": lt, "e": lt + dd, "clips": [k]})
                lt += dd + GAP
            d = lt - GAP - t + TAIL + (0.35 if x.get("sting") else 0)
        e["e"] = t + d; ev.append(e); t += d
    return {"events": ev, "total": t}

T = build_timeline()
if __name__ == "__main__" and sys.argv[1] == "timeline":
    json.dump(T, open("timeline.json", "w"), indent=0); print("total", round(T["total"], 2)); sys.exit()

# ---------- assets ----------
CACHE = {}
def src(name):
    if name not in CACHE:
        p = f"img/{name}.png" if os.path.exists(f"img/{name}.png") else name
        im = Image.open(p).convert("RGB")
        s = max(W * 1.25 / im.width, H * 1.25 / im.height)
        CACHE[name] = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    return CACHE[name]
ALIAS = {"doug_burrito": "doug_burrito"}

def camera(im, u, mode, shake, tt):
    # u in [0,1] across shot; returns 1080x1920 view
    z0, z1, px, py = {"in": (1.0, 1.10, 0, -0.02), "in2": (1.10, 1.22, 0, -0.04), "out": (1.14, 1.02, 0, 0),
                      "panl": (1.08, 1.08, 0.04, 0), "panr": (1.08, 1.08, -0.04, 0)}[mode]
    ease = u * u * (3 - 2 * u)
    z = z0 + (z1 - z0) * ease
    if shake and tt < 0.45:
        k = (0.45 - tt) / 0.45; z *= 1 + 0.06 * k
    cw, ch = im.width / (1.25 * z), im.height / (1.25 * z)
    cx = im.width / 2 + (px * (ease - 0.5)) * im.width; cy = im.height * 0.47 + (py * (ease - 0.5)) * im.height
    if shake and tt < 0.45:
        k = (0.45 - tt) / 0.45; cx += math.sin(tt * 90) * 22 * k; cy += math.cos(tt * 77) * 16 * k
    cx = min(max(cx, cw / 2), im.width - cw / 2); cy = min(max(cy, ch / 2), im.height - ch / 2)
    return im.transform((W, H), Image.EXTENT, (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2), Image.BILINEAR)

COL = {"GARY": (255, 214, 64), "RICK": (110, 190, 255), "BRENDA": (255, 140, 190), "DOUG": (140, 230, 120),
       "LINDA": (220, 170, 255), "TYLER": (255, 170, 90), "SYNERGY": (90, 230, 255), "ALL": (255, 255, 255)}
CF = fnt(66); NF = fnt(38, "Bold")
def wrap(txt, f, maxw):
    out, cur = [], ""
    for w in txt.split():
        tst = (cur + " " + w).strip()
        if f.getlength(tst) > maxw and cur: out.append(cur); cur = w
        else: cur = tst
    return out + [cur]
def chunks(txt):
    # split into caption cards of <= 2 lines
    import re
    out = []
    for sen in re.split(r"(?<=[.?!])\s+", txt):
        if out and len(wrap(out[-1] + " " + sen, CF, 900)) <= 2: out[-1] += " " + sen; continue
        ls = wrap(sen, CF, 900); out += [" ".join(ls[i:i + 2]) for i in range(0, len(ls), 2)]
    return out
def draw_caption(fr, ln, t):
    cs = chunks(ln["txt"]); n = sum(len(c) for c in cs); span = ln["e"] - ln["s"]; acc = 0
    for c in cs:
        a = ln["s"] + span * acc / n; acc += len(c); b = ln["s"] + span * acc / n
        if a - 0.02 <= t < b + (0.3 if c == cs[-1] else 0): break
    else: return
    d = ImageDraw.Draw(fr); rows = wrap(c.upper() if ln["sp"] == "ALL" else c, CF, 900)
    y0 = 1430 - 40 * (len(rows) - 1)
    name = ln["sp"].title() if ln["sp"] != "ALL" else "EVERYONE"
    nw = NF.getlength(name); pop = min(1, (t - a) / 0.08) if t >= a else 1
    d.rounded_rectangle((540 - nw / 2 - 22, y0 - 72, 540 + nw / 2 + 22, y0 - 16), 16, fill=COL[ln["sp"]])
    d.text((540, y0 - 44), name, font=NF, fill=(20, 20, 30), anchor="mm")
    for r, row in enumerate(rows):
        d.text((540, y0 + r * 84 + (1 - pop) * 14), row, font=CF, fill="white", anchor="ma", stroke_width=8, stroke_fill=(0, 0, 0))

def card(text, u):
    fr = Image.new("RGB", (W, H), (22, 28, 48)); d = ImageDraw.Draw(fr)
    for y in range(0, H, 6): d.line((0, y, W, y), fill=(26, 33, 56))
    sl = min(1, u / 0.18); sl = sl * sl * (3 - 2 * sl); x = 540 + (1 - sl) * 700
    tm, _, lab = text.partition(" · ")
    d.text((x, 860), tm, font=fnt(150), fill=(255, 214, 64), anchor="mm")
    if lab: d.text((x, 1010), lab, font=fnt(72, "Bold"), fill="white", anchor="mm")
    d.text((540, 1700), "BRANCH 7", font=fnt(40, "Bold"), fill=(120, 130, 160), anchor="mm")
    return fr

def blurbg(name):
    k = "blur_" + name
    if k not in CACHE:
        im = Image.open(name).convert("RGB"); s = max(W / im.width, H / im.height)
        im = im.resize((round(im.width * s), round(im.height * s))).crop((0, 0, W, H)) if False else im.resize((round(im.width * s), round(im.height * s)))
        l = (im.width - W) // 2; t = (im.height - H) // 2
        CACHE[k] = im.crop((l, t, l + W, t + H)).filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.45))
    return CACHE[k].copy()

def title(u, tt):
    fr = blurbg("/home/user/WBLHLLC/branch7-pilot/ai-art/cast_lineup.jpg")
    cast = Image.open("/home/user/WBLHLLC/branch7-pilot/ai-art/cast_lineup.jpg").convert("RGB")
    cw = int(W * (1.0 + 0.05 * u)); cast = cast.resize((cw, int(cast.height * cw / cast.width)))
    fr.paste(cast, ((W - cw) // 2, 1040)); d = ImageDraw.Draw(fr)
    s = min(1, tt / 0.25); sc = 1 + 0.35 * (1 - s)
    f = fnt(int(190 * sc)); d.text((540, 600), "BRANCH 7", font=f, fill="white", anchor="mm", stroke_width=10, stroke_fill=(20, 28, 60))
    if tt > 0.45: d.text((540, 790), "“Performance Reviews”", font=fnt(70, "Bold"), fill=(255, 214, 64), anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))
    return fr

def endcard(u, tt):
    fr = blurbg("/home/user/WBLHLLC/branch7-pilot/ai-art/poster.jpg")
    p = Image.open("/home/user/WBLHLLC/branch7-pilot/ai-art/poster.jpg").convert("RGB"); pw = 820
    p = p.resize((pw, int(p.height * pw / p.width))); fr.paste(p, ((W - pw) // 2, 150)); d = ImageDraw.Draw(fr)
    d.text((540, 1460), "NEXT WEEK", font=fnt(56, "Bold"), fill=(255, 214, 64), anchor="mm")
    d.text((540, 1560), "“Reply All”", font=fnt(110), fill="white", anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
    if tt > 0.8: d.text((540, 1740), "Follow so you don't get replaced.", font=fnt(46, "Bold"), fill=(200, 210, 230), anchor="mm")
    return fr

MODES = ["in", "panl", "out", "in", "panr", "in2"]
def frame(t):
    e = next(x for x in T["events"] if x["s"] <= t < x["e"]) if t < T["total"] else T["events"][-1]
    u = (t - e["s"]) / (e["e"] - e["s"]); tt = t - e["s"]; img = e["img"]
    if img == "TITLE": return title(u, tt)
    if img == "END": return endcard(u, tt)
    if img.startswith("CARD:"): return card(img[5:], u)
    x = e["x"]; mode = x.get("zoom") or ("in" if "_th" in img else MODES[e["i"] % len(MODES)])
    fr = camera(src(img), u, mode, x.get("shake"), tt)
    if img in ("syn_dark", "table_shock", "rick_who", "syn_clock"):  # cold-open grade + letterbox tag
        d = ImageDraw.Draw(fr); d.text((60, 120), "● MONDAY · 8:58 AM", font=fnt(34, "Bold"), fill=(255, 80, 80))
    if "_th" in img or img in ("gary_printer", "gary_tear", "rick_th"):
        d = ImageDraw.Draw(fr); who = {"g": ("GARY PRUITT", "Regional Manager"), "r": ("RICK DONOVAN", "Sales")}[img[0]]
        if tt < 2.2 and img in ("gary_th1", "rick_th"):
            d.rectangle((0, 1180, 640, 1300), fill=(20, 28, 60)); d.rectangle((0, 1180, 14, 1300), fill=(255, 214, 64))
            d.text((40, 1196), who[0], font=fnt(46), fill="white"); d.text((40, 1252), who[1], font=fnt(32, "Bold"), fill=(255, 214, 64))
    for ln in e["lines"]:
        if ln["s"] - 0.02 <= t < ln["e"] + 0.3: draw_caption(fr, ln, t)
    return fr

if __name__ == "__main__" and sys.argv[1] == "render":
    a, b, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                          "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for n in range(a, b):
        frame(n / FPS).save(p.stdin, "JPEG", quality=92)
    p.stdin.close(); p.wait()
if __name__ == "__main__" and sys.argv[1] == "still":
    for t in sys.argv[2:]: frame(float(t)).save(f"still_{t}.jpg", quality=85)
