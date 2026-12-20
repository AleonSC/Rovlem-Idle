"""Big-map mockup: a 60x45 world with today's map (Homeland) in the middle, painted by Tools/ArtGen's world map code."""
import sys, os, json, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "Tools", "ArtGen"))
from art import worldmap as wm
C, R, OX, OY = 60, 45, 20, 15
home = wm.grid()
g = [["W"] * C for _ in range(R)]
def blob(cx, cy, rx, ry, seed, fill):
    for r in range(R):
        for c in range(C):
            d = ((c - cx) / rx) ** 2 + ((r - cy) / ry) ** 2
            d += (wm.fbm(c * 10, r * 10, 40, seed) - 0.5) * 0.9
            if d < 1: g[r][c] = fill(c, r)
def zone(c, r, seed, opts):
    v = wm.fbm(c * 10, r * 10, 55, seed)
    return opts[min(len(opts) - 1, int(v * len(opts) * 1.3 - 0.15 * len(opts)) if v > 0.12 else 0)]
# West: the Westmarch, joined to Homeland's west coast
blob(10, 24, 11, 8, 7, lambda c, r: zone(c, r, 31, "GHMFPH"))
# East: the Riverlands, joined at Homeland's east edge
blob(48, 23, 8, 6, 9, lambda c, r: zone(c, r, 41, "GAFGFC"))
# North: a frozen continent across the sea
blob(30, 5, 20, 5, 13, lambda c, r: zone(c, r, 51, "PHSSXP"))
# South: scattered isles
for (cx, cy, rx, ry, s) in [(16, 37, 4, 2.5, 3), (27, 39, 2.5, 1.8, 5), (44, 36, 3.5, 2.5, 17), (52, 41, 2.2, 1.6, 19), (6, 40, 2.5, 2, 23)]:
    blob(cx, cy, rx, ry, s, lambda c, r: zone(c, r, s + 100, "GAFG"))
# far west isle
blob(2, 12, 2.2, 3, 29, lambda c, r: zone(c, r, 77, "FPG"))
# keep a sea channel around Homeland's north/south, then paste Homeland
for r in range(R):
    for c in range(C):
        if OY - 2 <= r < OY and OX - 1 <= c <= OX + 20 and r < OY: g[r][c] = "W"
        if OY + 13 <= r <= OY + 16 and OX <= c < OX + 20: g[r][c] = "W"
for r, row in enumerate(home):
    for c, ch in enumerate(row):
        g[OY + r][OX + c] = ch
# open the land joins: west (Homeland rows 5-12) and east (rows 6-8)
for r in range(OY + 5, OY + 13):
    for c in range(OX - 3, OX):
        if g[r][c] == "W": g[r][c] = "G" if r % 3 else "M"
for r in range(OY + 6, OY + 9):
    for c in range(OX + 20, OX + 23):
        if g[r][c] == "W": g[r][c] = "G"
rows = ["".join(r) for r in g]
wm.grid = lambda: rows
wm.world_map().save("big_world.png")
json.dump({"rows": rows, "ox": OX, "oy": OY}, open("world.json", "w"))
print("\n".join(rows))
