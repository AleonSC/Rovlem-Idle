"""Mockup: every enemy redrawn bigger (kit.py the clay, parts.py shared pieces, beasts1-4.py the 19 creatures).
make.py      -> art/ (clips, portraits, you, data.js for page.html), 1-before-after.png, 2-sizes.png, 5-portraits.png
node shot.js -> tmp/, screenshots of page.html; make.py shots -> 3-fights.gif, 4-desktop.png, 6-phone.png
Run from anywhere. Needs Pillow and numpy."""
import json
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
ART = os.path.join(HERE, "art")
FX = os.path.join(ROOT, "Assets", "Resources", "Art", "BackdropFx")
CORE = os.path.join(ROOT, "Assets", "Scripts", "Core", "Content")
YOU = ("iron_sword", "iron_helmet", "iron_platebody", "iron_platelegs", "iron_shield")
FEET = 69  # the row the fighters stand on, in the 72 px high scene
BG, INK, DIM, GOLD = (22, 19, 16), (239, 227, 204), (168, 151, 126), (217, 173, 85)
near = Image.NEAREST


def font(size, bold=True):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else ""), size)


def facts():
    """Names, HP and areas, read from the game's own content files."""
    out, src = {}, "".join(open(os.path.join(CORE, f)).read() for f in ("ContentDb.Monsters.cs", "ContentDb.Quests.cs"))
    for m in re.finditer(r'new MonsterDef\s*\{(.*?)\}', src, re.S):
        g = lambda k: re.search(k + r' = "?([^",}]+)', m.group(1)).group(1).strip()
        out[g("Id")] = dict(name=g("Name"), hp=int(g("Hitpoints")))
    for m in re.finditer(r'Area\(c, "(\w+)", "([^"]+)"(.*?)\);', src):
        for i in re.findall(r'"(\w+)"', m.group(3)):
            if i in out:
                out[i].update(area=m.group(1), place=m.group(2))
    places = {v["area"]: v["place"] for v in out.values() if "area" in v}
    for i, a in dict(grubb="town_outskirts", drowned_lamplighter="hollow_marsh", hollow_star="astral_rift", threshold_titan="astral_rift").items():
        out[i].update(area=a, place=places[a] + " · quest boss")
    return out


def strip(frames):
    w, h = frames[0].size
    s = Image.new("RGBA", (w * len(frames), h))
    for k, f in enumerate(frames):
        s.paste(f, (k * w, 0))
    return s


def art():
    import anim
    from bake import ORDER, bake_all
    os.makedirs(ART, exist_ok=True)
    boxes, info = bake_all(ART), facts()
    strip(anim.fight_kit(YOU)).save(os.path.join(ART, "you.png"))
    for i in ORDER:
        c = anim.monster_clips(i)
        strip(c["idle"] + c["attack"] + c["hit"] + c["death"]).save(os.path.join(ART, i + "_today.png"))
    light = {}
    for a in sorted({v["area"] for v in info.values()}):
        rows = [l.split()[1:] for l in open(os.path.join(FX, "combat_bar_%s.txt" % a)) if l.startswith("light ")]
        assert len(rows) == 48, a
        light[a] = rows
    from kit import Creature
    foes = [dict(id=i, box=boxes[i], half=round(Creature.all[i].wide * Creature.all[i].scale / 2), **info[i]) for i in ORDER]
    with open(os.path.join(ART, "data.js"), "w") as f:
        f.write("const FEET=%d,FOES=%s,LIGHT=%s;\n" % (FEET, json.dumps(foes), json.dumps(light)))
    return foes


def load(n):
    return Image.open(os.path.join(ART, n + ".png")).convert("RGBA")


def first(foe, clip="idle", k=0):
    b = foe["box"][clip]
    return load("%s_%s" % (foe["id"], clip)).crop((k * b[2], 0, (k + 1) * b[2], b[3]))


def today(foe, k=0):
    return load(foe["id"] + "_today").crop((k * 48, 0, k * 48 + 48, 48))


def short(foe):
    return foe["name"].replace("The ", "").replace("Titan at the Threshold", "Threshold Titan")


def before_after(foes):
    """1-before-after.png: all 19, today (3x) and new (2x), at the sizes the fight shows them."""
    cw, ch, cols = 460, 210, 4
    rows = -(-len(foes) // cols)
    s = Image.new("RGB", (cw * cols, ch * rows), BG)
    d = ImageDraw.Draw(s)
    for n, foe in enumerate(foes):
        x, y = n % cols * cw, n // cols * ch
        d.rectangle((x + 4, y + 4, x + cw - 5, y + ch - 5), fill=(46, 42, 36))
        d.line((x + 160, y + 14, x + 160, y + ch - 40), fill=(74, 66, 54))
        a, b = today(foe).resize((144, 144), near), first(foe)
        b = b.resize((b.width * 2, b.height * 2), near)
        s.paste(a, (x + 10, y + ch - 36 - 138), a)
        s.paste(b, (x + 160 + (cw - 166 - b.width) // 2, y + ch - 36 + foe["box"]["idle"][1] * 2), b)
        d.text((x + 16, y + ch - 30), "Today", DIM, font(13, False))
        d.text((x + 172, y + ch - 31), foe["name"], GOLD, font(15))
    s.save(os.path.join(HERE, "1-before-after.png"), optimize=True)


def sizes(foes):
    """2-sizes.png: you at the new size, then everyone at theirs."""
    lines, wide = (foes[:7], foes[7:13], foes[13:]), 1330
    s = Image.new("RGB", (wide, 206 * len(lines)), BG)
    d = ImageDraw.Draw(s)
    you = load("you").crop((7 * 48, 0, 8 * 48, 48))
    you = you.crop(you.getbbox())
    you = you.resize((you.width * 2, you.height * 2), near)
    for r, line in enumerate(lines):
        base = 206 * r + 168
        d.rectangle((0, base - 4, wide, base + 6), fill=(58, 50, 40))
        gap = (wide - 110 - sum(max(124, f["box"]["idle"][2] * 2) for f in line)) // (len(line) + 1)
        s.paste(you, (24, base - you.height + 2), you)
        d.text((24 + you.width // 2, base + 22), "You", GOLD, font(14), anchor="mm")
        x = 110 + gap
        for foe in line:
            b = first(foe)
            b = b.resize((b.width * 2, b.height * 2), near)
            cell = max(124, b.width)
            s.paste(b, (x + (cell - b.width) // 2, base + foe["box"]["idle"][1] * 2), b)
            d.text((x + cell // 2, base + 22), short(foe), INK, font(13), anchor="mm")
            x += cell + gap
    s.save(os.path.join(HERE, "2-sizes.png"), optimize=True)


def portraits(foes):
    """5-portraits.png: the 32x32 icon, today and new, at 96 px and at the monster card's 48 px."""
    s = Image.new("RGB", (10 * 160, 2 * 210), BG)
    d = ImageDraw.Draw(s)
    for n, foe in enumerate(foes):
        x, y = n % 10 * 160 + 8, n // 10 * 210 + 8
        d.rectangle((x, y, x + 143, y + 193), fill=(46, 42, 36), outline=(90, 75, 60))
        old = Image.open(os.path.join(ROOT, "Assets", "Resources", "Art", "Monsters", foe["id"] + ".png")).convert("RGBA")
        new = load(foe["id"])
        s.paste(new.resize((96, 96), near), (x + 24, y + 10), new.resize((96, 96), near))
        for im, dx in ((old, 16), (new, 80)):
            q = im.resize((48, 48), near)
            s.paste(q, (x + dx, y + 114), q)
        d.text((x + 72, y + 178), short(foe), INK, font(11), anchor="mm")
    s.save(os.path.join(HERE, "5-portraits.png"), optimize=True)


def shots():
    """The page's screenshots (shot.js) put together: 3-fights.gif, 4-desktop.png, 6-phone.png."""
    tmp = lambda n: Image.open(os.path.join(HERE, "tmp", n + ".png")).convert("RGB")
    w, h = tmp("wide-0-0").size
    s = Image.new("RGB", (w + 130, (h * 2 + 34) * 4 - 26), BG)
    d = ImageDraw.Draw(s)
    for i in range(4):
        for now in (0, 1):
            y = i * (h * 2 + 34) + now * (h + 8)
            s.paste(tmp("wide-%d-%d" % (i, now)), (130, y))
            d.text((64, y + h // 2), ("Today", "New")[now], (DIM, GOLD)[now], font(28), anchor="mm")
    s = s.resize((s.width * 3 // 4, s.height * 3 // 4), Image.LANCZOS)
    s.save(os.path.join(HERE, "4-desktop.png"), optimize=True)
    w, h = tmp("phone-0").size
    s = Image.new("RGB", (w * 2 + 16, h * 2 + 16), BG)
    for i in range(4):
        s.paste(tmp("phone-%d" % i), (i % 2 * (w + 16), i // 2 * (h + 16)))
    s.save(os.path.join(HERE, "6-phone.png"), optimize=True)
    frames = []
    for k in range(48):
        cells = [tmp("gif-%02d-%d" % (k, i)) for i in range(6)]
        w, h = cells[0].size
        f = Image.new("RGB", (w * 3 + 12, h * 2 + 6), BG)
        for i, c in enumerate(cells):
            f.paste(c, (i % 3 * (w + 6), i // 3 * (h + 6)))
        frames.append(f.quantize(256, dither=0))
    frames[0].save(os.path.join(HERE, "3-fights.gif"), save_all=True, append_images=frames[1:], duration=100, loop=0)


if __name__ == "__main__":
    if sys.argv[1:] == ["shots"]:
        shots()
    else:
        foes = art()
        before_after(foes), sizes(foes), portraits(foes)
