"""Preview of SkillPanel.AlignLavaShaft: the work scene with 1-3 lanes (you + hired smiths, spread like
WorkScene.PlaceLanes) over the Smithing backdrop shifted so its shaft sits under your furnace. Run: python3 aligned.py"""
import os
from PIL import Image
from skill_backdrop import ROOT, HERE, hexc

A = os.path.join(ROOT, "Assets", "Resources", "Art")
SHAFT, FURN = 432.5, 28.5  # SkillPanel.LavaShaftX, WorkScene.TargetWorldX (smelt)


def panel(n, width=1000, area_h=420):
    bg = Image.open(os.path.join(A, "Backdrops", "smithing.png")).convert("RGBA")
    strip_bg = Image.open(os.path.join(A, "Anim", "bg_smithing.png")).convert("RGBA").resize((384, 144), Image.NEAREST)
    fur = Image.open(os.path.join(A, "Anim", "smelt_bronze_idle.png")).convert("RGBA").crop((0, 0, 48, 48))
    pl = Image.open(os.path.join(A, "Outfits", "knight", "Anim", "player_smith_idle.png")).convert("RGBA").crop((0, 0, 48, 48))
    lane = Image.new("RGBA", (70, 48))
    lane.alpha_composite(fur, (22, 0))
    lane.alpha_composite(pl, (0, 0))
    lane = lane.resize((210, 144), Image.NEAREST)
    out = Image.new("RGBA", (width, 156 + area_h), hexc("#1c1815"))
    for x in range(0, width, 384):
        out.alpha_composite(strip_bg, (x, 0))
    w = width - 24
    gap = (w - n * 210) / (n + 1)
    xs = [12 + gap + i * (210 + gap) for i in range(n)]
    for x in xs:
        out.alpha_composite(lane, (int(x), 0))
    target = xs[0] + 22 * 3 + FURN * 3
    eh = area_h - 14
    at = target  # the node area spans the panel's width
    s = max(width / bg.width, eh / bg.height, at / SHAFT, (width - at) / (bg.width - SHAFT))
    big = bg.resize((round(bg.width * s), round(bg.height * s)), Image.NEAREST)
    x = at - SHAFT * s
    lay = Image.new("RGBA", (width, eh))
    lay.alpha_composite(big, (0, 0), (int(-x), big.height - eh))
    out.alpha_composite(lay, (0, 156))
    return out


if __name__ == "__main__":
    rows = [panel(n) for n in (1, 2, 3)] + [panel(4, 1400)]
    sheet = Image.new("RGBA", (1400, sum(r.height for r in rows) + 20 * 3), hexc("#0c0a08"))
    y = 0
    for r in rows:
        sheet.alpha_composite(r, (0, y))
        y += r.height + 20
    sheet.save(os.path.join(HERE, "aligned_workers.png"))
