"""Paints this mockup's art and writes assets.js (every picture as a data URI, and the furniture table read from the
game's content). Tall rooms come from the game's own painters (Tools/ArtGen/art/construction.py) with bigger sizes.
Run: python3 mockups/home-window/gen.py"""
import base64, io, json, os, random, re, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "Tools", "ArtGen"))
from art import construction as C
from art.core import hexc, shade

ART = os.path.join(REPO, "Assets", "Resources", "Art")
OLD_FLOOR = C.DF_H
W, WALL, H = 272, 96, 208          # 17 columns; 6 wall rows and 7 floor rows of 16 px
C.RH, C.WALL_H, C.DW_H = H, WALL - 1, WALL
C._floorboards.__defaults__ = (WALL,)

IMG = {}
def add(name, img):
    b = io.BytesIO(); img.save(b, "PNG", optimize=True)
    IMG[name] = "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()
def art(path, name=None):
    add(name or os.path.basename(path), Image.open(os.path.join(ART, path + ".png")).convert("RGBA"))

def floor_shade(img):
    """The floor is darker where it meets the wall, so it reads as lying flat."""
    o = Image.new("RGBA", img.size); d = ImageDraw.Draw(o)
    for y, a in ((0, 110), (1, 80), (2, 60), (3, 45), (4, 32), (5, 22), (6, 14), (7, 8)):
        d.line([0, y, W, y], fill=(10, 6, 4, a))
    return Image.alpha_composite(img, o)

# ---- rooms: wall and floor apart, so wallpaper and floors swap
for rid, fn in C.ROOMS.items():
    img = fn(random.Random(rid))
    add("wall_" + rid[5:], img.crop((0, 0, W, WALL)))
    add("floor_" + rid[5:], floor_shade(img.crop((0, WALL, W, H))))

def wall(fn):
    def make(rng): return C._wall(fn)(rng)
    return make

def damask(d, rng): return C._red_damask(d, rng)
def panels(d, rng):
    d.rectangle([0, 0, W, WALL], fill=hexc("#6a4a2a"))
    for x in range(0, W, 16):
        for y0, y1 in ((3, 26), (30, 53), (57, WALL - 6)):
            d.rectangle([x + 2, y0, x + 13, y1], fill=hexc("#7a5632"))
            d.line([x + 2, y0, x + 13, y0], fill=hexc("#8e6a40")); d.line([x + 2, y0, x + 2, y1], fill=hexc("#8e6a40"))
            d.line([x + 13, y0, x + 13, y1], fill=hexc("#4a3018")); d.line([x + 2, y1, x + 13, y1], fill=hexc("#4a3018"))
    return "#4a3018"
def gilded(d, rng):
    sk = C._gilded(d, rng)
    for x in range(0, W, 16):
        for cy in (38, 60, 80):
            cx = x + 8
            d.polygon([(cx, cy - 5), (cx + 4, cy), (cx, cy + 5), (cx - 4, cy)], fill=C.GOLD_DK)
            d.polygon([(cx, cy - 3), (cx + 2, cy), (cx, cy + 3), (cx - 2, cy)], fill=C.GOLD)
    return sk
for k, fn in dict(whitewash=C._whitewash, green_stripes=C._green_stripes, red_damask=damask, oak_panels=panels,
                  marble=C._marble_wall, gilded=gilded).items():
    add("wall_" + k, C._wall(fn)(random.Random(k)))

FH = H - WALL
def strip_floor(fn, k):
    """Repeats the game's 8 px floor strip down the deeper floor, slid sideways so the seams don't line up."""
    out = Image.new("RGBA", (W, FH)); rng = random.Random(k)
    for y in range(0, FH, 8):
        s = C._floor(fn)(random.Random(k + str(y))).crop((0, 1, W, OLD_FLOOR))
        off = 0 if k in ("checker", "parquet") else rng.randrange(0, 24, 6)
        out.paste(s, (-off, y)); out.paste(s.crop((0, 0, off, 8)), (W - off, y))
    return out
for k, fn in dict(flagstone=C._flagstone, checker=C._checker, parquet=C._parquet, marble=C._marble_floor).items():
    add("floor_" + ("m" if k == "marble" else "") + k, floor_shade(strip_floor(fn, k)))
c = Image.new("RGBA", (W, FH), hexc("#1e2a6a")); d = ImageDraw.Draw(c)
for y in range(0, FH, 8):
    for x in range(4 + 4 * (y // 8 % 2), W, 8):
        d.point((x, y + 4), fill=hexc("#5a5a8a")); d.point((x, y + 3), fill=hexc("#2e3c86")); d.point((x, y + 5), fill=hexc("#2e3c86"))
for i, col in ((4, C.GOLD_DK), (6, C.GOLD), (9, C.GOLD_DK)): d.rectangle([i, i, W - 1 - i, FH - 1 - i], outline=col)
add("floor_royal_carpet", floor_shade(c))

# ---- the rug, now lying flat on a deep floor (the game's is a side-on strip): 3 cells wide, 2 deep
r = Image.new("RGBA", (48, 32)); d = ImageDraw.Draw(r)
d.rectangle([1, 3, 46, 28], fill=hexc("#1c140e")); d.rectangle([2, 4, 45, 27], fill=hexc("#8a2822"))
for y in range(4, 28, 2): d.point((1, y), fill=hexc("#e8d8b0")); d.point((46, y), fill=hexc("#e8d8b0")); d.point((0, y), fill=hexc("#c8b890")); d.point((47, y), fill=hexc("#c8b890"))
d.rectangle([4, 6, 43, 25], outline=C.GOLD_DK); d.rectangle([6, 8, 41, 23], fill=hexc("#a8342c"))
for cx in (13, 24, 35):
    d.polygon([(cx, 11), (cx + 5, 15.5), (cx, 20), (cx - 5, 15.5)], fill=C.GOLD_DK)
    d.polygon([(cx, 13), (cx + 3, 15.5), (cx, 18), (cx - 3, 15.5)], fill=hexc("#8a2822")); d.point((cx, 15), fill=C.GOLD); d.point((cx, 16), fill=C.GOLD)
add("rug_flat", r)

# ---- outside: the house cut open, on its hill (world pixels; the numbers match home.js)
WW, WH, T, HX, HY = 1200, 760, 8, 316, 62
rng = random.Random("home")
o = Image.new("RGBA", (WW, WH)); d = ImageDraw.Draw(o)
G0, G1 = HY + 216 + T + WALL, HY + 216 + T + H + T      # grass: from the hall's wall line down to its floor's edge
sky = ["#5f8fb4", "#6a9abc", "#78a6c2", "#88b2c6", "#9abeca", "#aecbcc", "#c2d6ca", "#d4dec6"]
for i, s in enumerate(sky): d.rectangle([0, i * G0 // 8, WW, (i + 1) * G0 // 8], fill=hexc(s))
for i in range(1, 8):  # dithered bands
    y = i * G0 // 8
    for x in range(0, WW, 2): d.point((x, y - 1), fill=hexc(sky[i])); d.point((x + 1, y), fill=hexc(sky[i - 1]))
def cloud(x, y, w):
    for k in range(w // 7):
        cx, r0 = x + k * 7, rng.randint(5, 10) - abs(k - w // 14)
        d.ellipse([cx - r0 - 3, y - r0, cx + r0 + 3, y + 3], fill=hexc("#e8eee4"))
    d.rectangle([x - 6, y + 1, x + w, y + 4], fill=hexc("#c6d6d6"))
for a in ((60, 90, 90), (210, 190, 60), (720, 60, 100), (960, 130, 80), (1090, 50, 70), (840, 210, 60)): cloud(*a)
import math
for base, amp, per, col, dk in ((44, 16, 150, "#7fa08e", "#769784"), (24, 13, 95, "#5f8a62", "#577f5a"), (9, 6, 60, "#4c7a48", "#446f41")):
    ph = rng.random() * 6
    for x in range(WW):
        y = G0 - base - int(amp * (math.sin(x / per + ph) + .5 * math.sin(x / per * 2.3 + ph * 2)))
        d.line([x, y, x, G0], fill=hexc(col)); d.line([x, y, x, y + 1], fill=hexc(dk))
d.rectangle([0, G0, WW, G1], fill=hexc("#5d8f43"))
for y in range(G0, G1, 3):  # grass, coarser as it comes nearer
    n = 60 + (y - G0)
    for _ in range(n // 2):
        x = rng.randrange(WW); d.line([x, y, x + rng.randint(1, 4), y], fill=hexc(rng.choice(["#548439", "#689b4b", "#4f7d37", "#6fa352"])))
for _ in range(120):
    x, y = rng.randrange(WW), rng.randint(G0 + 6, G1 - 3)
    d.point((x, y), fill=hexc(rng.choice(["#f0e08a", "#e8e8e0", "#d88a9a"]))); d.point((x, y + 1), fill=hexc("#3f6a2c"))
d.rectangle([0, G1, WW, WH], fill=hexc("#4a3526"))   # the earth, cut through
d.rectangle([0, G1, WW, G1 + 2], fill=hexc("#3f6a2c")); d.rectangle([0, G1 + 3, WW, G1 + 6], fill=hexc("#5e4430"))
for _ in range(1500):
    x, y = rng.randrange(WW), rng.randint(G1 + 7, WH - 1)
    d.line([x, y, x + rng.randint(1, 5), y], fill=hexc(rng.choice(["#433022", "#523b2a", "#3c2b1e"])))
for _ in range(110):
    x, y, w = rng.randrange(WW), rng.randint(G1 + 14, WH - 8), rng.randint(4, 13)
    d.ellipse([x - 1, y - 1, x + w + 1, y + w * 2 // 3 + 1], fill=hexc("#2c1f16")); d.ellipse([x, y, x + w, y + w * 2 // 3], fill=hexc(rng.choice(["#6a625a", "#5c554f", "#77705f"])))
    d.line([x + 2, y + 1, x + w - 3, y + 1], fill=hexc("#8a8276"))
def tree(x, y, s, cols):
    d.ellipse([x - s, y - 3, x + s, y + 3], fill=hexc("#43702f"))
    d.rectangle([x - 4, y - s, x + 3, y], fill=hexc("#1c140e")); d.rectangle([x - 3, y - s, x + 2, y - 1], fill=hexc("#6a4a30")); d.line([x - 3, y - s, x - 3, y - 1], fill=hexc("#8a6442"))
    blobs = [(x + rng.randint(-s * 2 // 3, s * 2 // 3), y - s - rng.randint(0, s), rng.randint(s // 3, s * 3 // 5)) for _ in range(9)]
    for bx, by, r0 in blobs: d.ellipse([bx - r0 - 1, by - r0 - 1, bx + r0 + 1, by + r0 + 1], fill=hexc("#1f2c18"))
    for k, off in enumerate((0, 2, 5)):
        for bx, by, r0 in blobs:
            q = r0 - off
            if q > 1: d.ellipse([bx - q - k, by - q - k * 2, bx + q - k * 2, by + q - k * 3], fill=hexc(cols[k]))
    for _ in range(s * 4):
        bx, by, r0 = rng.choice(blobs); a = rng.random() * 6.3; q = rng.random() * r0
        d.line([bx + math.cos(a) * q, by + math.sin(a) * q, bx + math.cos(a) * q + 1, by + math.sin(a) * q], fill=hexc(rng.choice(cols)))
GR = ("#2f5a30", "#41753a", "#5a9148"); OR = ("#6e4a20", "#a06a28", "#c89238")
for x, y, s, cc in ((60, G0 + 12, 30, GR), (128, G0 + 34, 36, GR), (262, G0 + 16, 32, GR), (205, G0 + 6, 22, OR), (930, G0 + 10, 28, GR), (1010, G0 + 30, 38, GR), (1120, G0 + 14, 30, OR), (1175, G0 + 40, 36, GR)): tree(x, y, s, cc)
for x0, x1 in ((0, HX - 4), (HX + 576, WW)):  # a fence along the front
    y = G1 - 22
    d.rectangle([x0, y + 4, x1, y + 6], fill=hexc("#7a5a3a")); d.line([x0, y + 7, x1, y + 7], fill=hexc("#2c2016"))
    d.rectangle([x0, y + 11, x1, y + 13], fill=hexc("#7a5a3a")); d.line([x0, y + 14, x1, y + 14], fill=hexc("#2c2016"))
    for x in range(x0 + 6, x1 - 4, 14):
        d.rectangle([x - 1, y - 2, x + 4, y + 18], fill=hexc("#2c2016")); d.rectangle([x, y - 1, x + 3, y + 17], fill=hexc("#8e6a46")); d.line([x, y - 1, x, y + 17], fill=hexc("#a88258"))
def shingles(poly):
    m = Image.new("L", (WW, WH)); ImageDraw.Draw(m).polygon(poly, fill=255)
    s = Image.new("RGBA", (WW, WH)); q = ImageDraw.Draw(s)
    y0, y1 = min(p[1] for p in poly), max(p[1] for p in poly)
    for row, y in enumerate(range(y0, y1 + 1, 6)):
        for x in range(HX - 40 - 5 * (row % 2), HX + 640, 10):
            c0 = shade(hexc("#8a4636"), rng.uniform(.82, 1.12))
            q.rectangle([x, y, x + 9, y + 5], fill=c0); q.line([x, y + 5, x + 9, y + 5], fill=hexc("#4a221c")); q.line([x + 9, y, x + 9, y + 5], fill=hexc("#5a2a22")); q.line([x, y, x + 8, y], fill=shade(c0, 1.15))
    o.paste(s, (0, 0), m); ImageDraw.Draw(o).line(poly + [poly[0]], fill=hexc("#1c120c"), width=2)
d.rectangle([HX + 48, 8, HX + 70, HY], fill=hexc("#1c120c")); d.rectangle([HX + 49, 9, HX + 69, HY], fill=hexc("#7a7068"))
for y in range(12, HY, 5): d.line([HX + 49, y, HX + 69, y], fill=hexc("#544c46"))
d.rectangle([HX + 46, 6, HX + 72, 10], fill=hexc("#5c544e"))
shingles([(HX - 14, HY + 6), (HX + 50, 14), (HX + 238, 14), (HX + 302, HY + 6)])
LY = HY + 216
shingles([(HX + 284, LY - 58), (HX + 420, LY - 58), (HX + 584, LY + 6), (HX + 284, LY + 6)])
def timber(x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=hexc("#1c120c")); d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=hexc("#5e4028"))
    if x1 - x0 > y1 - y0:
        d.line([x0 + 1, y0 + 1, x1 - 1, y0 + 1], fill=hexc("#80593a")); d.line([x0 + 1, y1 - 2, x1 - 1, y1 - 2], fill=hexc("#452e1c"))
        for x in range(x0 + 34, x1, 68): d.line([x, y0 + 2, x, y1 - 2], fill=hexc("#38251a")); d.point((x - 2, y0 + 3), fill=hexc("#aab0b8")); d.point((x + 2, y0 + 3), fill=hexc("#aab0b8"))
    else:
        d.line([x0 + 1, y0 + 1, x0 + 1, y1 - 1], fill=hexc("#80593a")); d.line([x1 - 2, y0 + 1, x1 - 2, y1 - 1], fill=hexc("#452e1c"))
timber(HX, HY, HX + 288 - 1, HY + 216 + T - 1); timber(HX, HY + 216, HX + 568 - 1, HY + 432 + T - 1); timber(HX, HY + 432, HX + 288 - 1, HY + 648 + T - 1)
add("outside", o.convert("P", palette=Image.ADAPTIVE, colors=200).convert("RGB"))

# ---- the furniture table, from the game's content
src = open(os.path.join(REPO, "Assets/Scripts/Core/Content/ContentDb.Construction.cs")).read()
desc = dict(re.findall(r'\{ "(\w+)", "((?:[^"\\]|\\.)*)" \}', open(os.path.join(REPO, "Assets/Scripts/Core/Content/Descriptions.cs")).read()))
NAMES = {"cloth": "Cloth", "thread": "Thread", "weeds": "Weeds", "bar_gold": "Gold Bar", "bar_steel": "Steel Bar"}
for i, n in re.findall(r'Part\("(\w+)", "([^"]+)"', src): NAMES[i] = n
for m in ("copper", "bronze", "iron", "steel"): NAMES["nails_" + m] = m.capitalize() + " Nails"
rows, mats = [], set()
for ln in src.splitlines():
    m = re.match(r'\s*(Piece|Board|Door)\("(\w+)", "([^"]+)", (\d+), (.*)\),\s*$', ln)
    if not m: continue
    kind, iid, name, lv, rest = m.groups()
    ins = [(a, int(b)) for a, b in re.findall(r'S\("(\w+)", (\d+)\)', rest)]
    k = {"Piece": (re.search(r"FurnitureKind\.(\w+)", rest) or [0, ""])[1].lower(), "Board": "wall", "Door": "door"}[kind]
    nums = re.findall(r"(?<![\w\"])(\d+)(?=, )", rest.split("S(")[0])
    w = int(nums[0]) if nums else 2
    rows.append(dict(id=iid, name=name, lv=int(lv), kind=k, w=w, pegs=int(nums[1]) if kind == "Board" else 0,
                     opens=(re.search(r"Home\.(\w+)", rest)[1].lower() if kind == "Door" else None), ins=ins, text=desc.get(iid, "")))
    mats |= {a for a, _ in ins}; art("Items/" + iid)
for m in sorted(mats): art("Items/" + m)
RIB = {"goblin": "Goblin", "skeleton": "Skeleton", "troll": "Troll", "bandit": "Bandit", "wyvern": "Wyvern"}
for k in RIB: art("Items/ribbon_" + k)
for p in ("Skills/home", "Skills/construction", "Items/coins", "Ui/icon_close", "Ui/icon_time", "Ui/icon_xp", "Ui/icon_trash", "Ui/lock", "Ui/plank_wood", "Ui/chevron_left",
          "Ui/chevron_right", "Ui/icon_plus", "Ui/icon_minus", "Anim/player_walk", "Anim/player_look_none"): art(p)
for k in ("tail_l", "tail_r"): add(k, Image.open(os.path.join(HERE, "..", "wiki-compact", k + ".png")).convert("RGBA"))  # the ribbon, gold
with open(os.path.join(HERE, "assets.js"), "w") as f:
    f.write("// Written by gen.py: don't edit.\nconst ART=" + json.dumps(IMG, separators=(",", ":")).replace('","', '",\n"') + ";\nconst ITEMS=" + json.dumps(rows, indent=0) + ";\nconst NAMES=" + json.dumps(NAMES) + ";\nconst RIB=" + json.dumps(RIB) + ";\n")
print(len(IMG), "pictures", len(rows), "pieces", os.path.getsize(os.path.join(HERE, "assets.js")) // 1024, "KB")
if len(sys.argv) > 1:
    pv = o.copy()
    for rid, x, y in (("upstairs", 0, 0), ("hall", 0, 1), ("workshop", 1, 1), ("cellar", 0, 2)):
        for n, dy in (("wall_", 0), ("floor_", WALL)):
            pv.paste(Image.open(io.BytesIO(base64.b64decode(IMG[n + rid].split(",")[1]))), (HX + T + 280 * x, HY + T + 216 * y + dy))
    pv.convert("RGB").save(sys.argv[1])
    print([ (r["id"], r["kind"], r["w"], r["pegs"], r["opens"]) for r in rows], [r["id"] for r in rows if not r["text"]])
