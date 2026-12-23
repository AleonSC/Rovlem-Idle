"""Arcana's philters (ContentDb.PhilterRows; mockups/philters): a cut-glass decanter on a gold foot with a jewelled stopper and a
sign alight in the brew, where Herblore's flasks are round or tall and corked. How each is cast: arcana_poses.distil."""
import math

from .core import hexc, shade

# recipe -> the potion it starts from, its glyph, how many (ContentDb.Arcana.cs)
RECIPES = {
    "distill_storm_philter": ("lavender_focus", "storm", 4), "distill_mist_philter": ("barkskin_tonic", "steam", 4),
    "distill_mirror_philter": ("thyme_haste", "smoke", 5), "distill_midas_philter": ("moonleaf_fortune", "magma", 5),
    "distill_void_philter": ("glowcap_fury", "void", 4), "distill_star_philter": ("starfruit_swiftness", "soul", 4),
}
# philter: the brew's dark / mid / light, the sign's colour, the sign ("#" bright, "+" half)
PHILTERS = {
    "storm_philter": (("#1d2f6e", "#3a62c8", "#7fb0ff"), "#fff3a0", ["....##.", "...##..", "..##...", ".#####.", "...##..", "..##...", ".##....", ".#....."]),
    "mist_philter": (("#5c7488", "#94b2c4", "#cfe2ea"), "#ffffff", [".......", ".###..#", "#..##+.", ".......", ".+##..#", "#...##.", ".......", "..###+."]),
    "mirror_philter": (("#5a2f86", "#9a5ecb", "#d9b2f6"), "#ffffff", ["...+...", "#..+..#", "##.+.##", "###+###", "###+###", "##.+.##", "#..+..#", "...+..."]),
    "midas_philter": (("#8a4a10", "#d98a1e", "#f8c84a"), "#fff4b8", ["..###..", ".#+++#.", "#+###+#", "#+#..+#", "#+#..+#", "#+###+#", ".#+++#.", "..###.."]),
    "void_philter": (("#120a20", "#2c1650", "#5a2f98"), "#d68cff", ["..###..", ".#...#.", "#..+..#", "#.+.+.#", "#.+.+.#", "#..+..#", ".#...#.", "..###.."]),
    "star_philter": (("#0e4a5c", "#1f93a0", "#6fe0d0"), "#fffbe0", ["...#...", "...#...", "..+#+..", "#######", ".+###+.", ".##.##.", ".#...#.", "......."]),
}
BODY = [4, 5, 7, 8, 9, 10, 10, 11, 11, 10, 10, 9, 8, 7, 6, 5]  # half widths, rows 12 to 27
GOLD, GLASS = [hexc(c) for c in ("#8a5a20", "#d9a03c", "#ffe08a")], hexc("#d4e8f0")


def philter(philter_id):
    cols, glow, sign = PHILTERS[philter_id]
    dark, mid, light = (hexc(c) for c in cols)
    glow = hexc(glow)

    def draw(c):
        d = c.d

        def row(y, h, col):
            d.line((16 - h, y, 15 + h, y), fill=col)
        for i, h in enumerate((1, 2, 3, 3, 2)):  # the stopper's jewel
            row(1 + i, h, mid)
            d.point((16 - h, 1 + i), fill=light)
            d.point((15 + h, 1 + i), fill=dark)
        d.point([(15, 2), (14, 3)], fill=(255, 255, 255))
        row(6, 3, GOLD[2])
        row(7, 4, GOLD[1])
        for y in (8, 9, 10):  # the neck
            row(y, 3, shade(GLASS, .62))
            row(y, 2, GLASS)
        row(11, 5, GOLD[1])
        d.line((11, 11, 15, 11), fill=GOLD[2])
        for i, h in enumerate(BODY):
            y = 12 + i
            row(y, h, shade(GLASS, .6))
            row(y, h - 1, GLASS)
            for x in range(17 - h, 15 + h):
                if y >= 15:
                    v = math.sin(x * .55 + y * .8) + .5 * math.sin(x * .3 - y * .6)
                    d.point((x, y), fill=light if y == 15 or v > 1.05 else mid if v > -.35 else dark)
        for y, x in enumerate((9, 8, 7, 7, 7)):  # a glint down the left facet
            d.point((x, 16 + y), fill=(255, 255, 255, 230))
        for i, line in enumerate(sign):
            for j, ch in enumerate(line):
                if ch != ".":
                    d.point((12 + j, 17 + i), fill=glow if ch == "#" else tuple((a + b) // 2 for a, b in zip(glow, light)))
        for s in (0, 1):  # gold claws up the sides
            for k, (x, y) in enumerate(((10, 27), (9, 26), (8, 25), (7, 24))):
                d.point((x if not s else 31 - x, y), fill=GOLD[2 - (k + s) % 2])
        row(28, 5, GOLD[0])
        row(29, 7, GOLD[1])
        row(30, 8, GOLD[0])
        d.line((9, 29, 14, 29), fill=GOLD[2])
    return draw
