"""Shop (tools, know-how, workers)"""

from .core import hexc, shade
from .icons import _axe_head, _pickaxe_head


METALS = {"bronze": "#c58a45", "iron": "#9aa0a8", "steel": "#c9d6e4", "duskite": "#8a68c0", "starsteel": "#7fe3e0"}


def tool_axe(metal):
    m = hexc(metal)
    return _axe_head(m, shade(m, 0.66), shade(m, 1.4))


def tool_pickaxe(metal):
    m = hexc(metal)
    return _pickaxe_head(m, shade(m, 0.66), shade(m, 1.4))


def tool_harpoon(metal):
    m = hexc(metal)

    def draw(c):
        c.line([(0.14, 0.90), (0.70, 0.30)], hexc("#7a5130"), 0.06)
        c.line([(0.14, 0.90), (0.30, 0.72)], hexc("#d9c79a"), 0.07)  # grip wrap
        c.poly([(0.66, 0.26), (0.90, 0.08), (0.74, 0.34)], m)
        c.poly([(0.66, 0.26), (0.60, 0.20), (0.70, 0.24)], shade(m, 0.72))  # barbs
        c.poly([(0.74, 0.34), (0.80, 0.40), (0.76, 0.30)], shade(m, 0.72))
        c.line([(0.72, 0.24), (0.88, 0.10)], shade(m, 1.5), 0.02)
    return draw


def tool_hammer(metal):
    m = hexc(metal)

    def draw(c):
        c.line([(0.20, 0.90), (0.58, 0.34)], hexc("#7a5130"), 0.07)
        c.poly([(0.36, 0.30), (0.62, 0.08), (0.86, 0.36), (0.60, 0.58)], shade(m, 0.72))
        c.poly([(0.36, 0.30), (0.62, 0.08), (0.78, 0.26), (0.52, 0.48)], m)
        c.line([(0.62, 0.10), (0.84, 0.36)], shade(m, 1.5), 0.025)
    return draw


def tool_pan(metal):
    m = hexc(metal)

    def draw(c):
        c.line([(0.56, 0.46), (0.92, 0.16)], hexc("#5a3b1f"), 0.08)
        c.ellipse(0.06, 0.34, 0.66, 0.86, shade(m, 0.6))
        c.ellipse(0.08, 0.34, 0.64, 0.80, m)
        c.ellipse(0.14, 0.40, 0.58, 0.74, shade(m, 0.8))
        c.ellipse(0.20, 0.44, 0.34, 0.52, shade(m, 1.4))
    return draw


def icon_knowhow():
    """Scroll with a quill: repeatable know-how upgrade."""
    paper, ink = hexc("#e8d6ae"), hexc("#7a5130")

    def draw(c):
        c.rect(0.16, 0.20, 0.76, 0.80, paper)
        c.rect(0.16, 0.20, 0.76, 0.26, shade(paper, 0.8))
        c.ellipse(0.10, 0.12, 0.26, 0.30, shade(paper, 0.7))
        c.ellipse(0.66, 0.72, 0.82, 0.90, shade(paper, 0.7))
        for y in (0.38, 0.48, 0.58):
            c.line([(0.26, y), (0.64, y)], shade(paper, 0.6), 0.03)
        c.line([(0.54, 0.74), (0.92, 0.18)], hexc("#efe3cc"), 0.06)  # quill
        c.line([(0.54, 0.74), (0.60, 0.66)], ink, 0.04)
        c.poly([(0.30, 0.66), (0.40, 0.62), (0.36, 0.74)], hexc("#d9ad55"))  # wax seal
    return draw


def icon_thrift():
    """Ore lump with a green arrow curling back to it: a chance to keep a recipe's materials."""
    ore, arrow = hexc("#8a6a52"), hexc("#79c25a")

    def draw(c):
        c.poly([(0.20, 0.82), (0.16, 0.60), (0.32, 0.44), (0.58, 0.46), (0.72, 0.62), (0.66, 0.84)], ore)
        c.poly([(0.42, 0.46), (0.58, 0.46), (0.72, 0.62), (0.66, 0.84), (0.48, 0.84)], shade(ore, 0.75))
        c.circle(0.32, 0.60, 0.05, hexc("#d98a4a"))
        c.circle(0.52, 0.70, 0.04, hexc("#d98a4a"))
        c.line([(0.30, 0.30), (0.44, 0.14), (0.68, 0.12), (0.84, 0.26), (0.86, 0.46)], arrow, 0.07)
        c.poly([(0.74, 0.42), (0.96, 0.42), (0.85, 0.58)], arrow)  # arrow head, pointing back at the ore
    return draw


def icon_surplus():
    """Two bars stacked with a gold plus: a chance to make double output."""
    bar, plus = hexc("#c9d6e4"), hexc("#f0c94a")

    def draw(c):
        for dy in (0.0, -0.20):
            c.poly([(0.10, 0.84 + dy), (0.20, 0.66 + dy), (0.68, 0.66 + dy), (0.78, 0.84 + dy)], bar)
            c.poly([(0.20, 0.66 + dy), (0.68, 0.66 + dy), (0.64, 0.60 + dy), (0.24, 0.60 + dy)], shade(bar, 1.15))
            c.rect(0.10, 0.84 + dy, 0.78, 0.88 + dy, shade(bar, 0.6))
        c.rect(0.76, 0.08, 0.86, 0.40, plus)
        c.rect(0.65, 0.19, 0.97, 0.29, plus)
    return draw


def worker_head(cloth, hat):
    cloth, hat, skin = hexc(cloth), hexc(hat), hexc("#d9a878")

    def draw(c):
        c.poly([(0.16, 0.96), (0.24, 0.70), (0.76, 0.70), (0.84, 0.96)], cloth)  # shoulders
        c.poly([(0.50, 0.70), (0.76, 0.70), (0.84, 0.96), (0.50, 0.96)], shade(cloth, 0.75))
        c.circle(0.50, 0.50, 0.20, skin)
        c.poly([(0.28, 0.44), (0.32, 0.26), (0.50, 0.18), (0.68, 0.26), (0.72, 0.44)], hat)
        c.rect(0.22, 0.40, 0.78, 0.46, shade(hat, 0.75))  # brim
        c.circle(0.43, 0.54, 0.025, (20, 14, 10, 255))
        c.circle(0.57, 0.54, 0.025, (20, 14, 10, 255))
        c.line([(0.44, 0.63), (0.56, 0.63)], shade(skin, 0.7), 0.02)
        # "+" badge: an extra pair of hands
        c.rect(0.74, 0.06, 0.84, 0.36, hexc("#79a85a"))
        c.rect(0.64, 0.16, 0.94, 0.26, hexc("#79a85a"))
    return draw


def icon_foreman():
    """Foreman: a worker in a yellow hard hat with a clipboard (keeps the crew working while you're away)."""
    cloth, hat, skin = hexc("#4a5a6a"), hexc("#e0b030"), hexc("#d9a878")
    board, paper = hexc("#8a6a3a"), hexc("#efe3cc")

    def draw(c):
        c.poly([(0.12, 0.96), (0.20, 0.70), (0.72, 0.70), (0.80, 0.96)], cloth)  # shoulders
        c.poly([(0.46, 0.70), (0.72, 0.70), (0.80, 0.96), (0.46, 0.96)], shade(cloth, 0.75))
        c.circle(0.46, 0.50, 0.20, skin)
        # hard hat: dome, ridge and a wide brim
        c.poly([(0.24, 0.42), (0.28, 0.24), (0.46, 0.14), (0.64, 0.24), (0.68, 0.42)], hat)
        c.rect(0.44, 0.14, 0.48, 0.42, shade(hat, 1.2))
        c.rect(0.18, 0.40, 0.74, 0.46, shade(hat, 0.7))
        c.circle(0.39, 0.54, 0.025, (20, 14, 10, 255))
        c.circle(0.53, 0.54, 0.025, (20, 14, 10, 255))
        c.line([(0.40, 0.63), (0.52, 0.63)], shade(skin, 0.7), 0.02)
        # clipboard held up at the side
        c.rect(0.64, 0.52, 0.94, 0.94, board)
        c.rect(0.68, 0.58, 0.90, 0.90, paper)
        c.rect(0.74, 0.50, 0.84, 0.56, hexc("#b8b8b8"))
        for y in (0.66, 0.74, 0.82):
            c.line([(0.71, y), (0.87, y)], shade(paper, 0.6), 0.02)
    return draw


def icon_wiki():
    """Open book with a magnifying glass."""
    cover, page, glass = hexc("#34507a"), hexc("#efe3cc"), hexc("#9fd0e8")

    def draw(c):
        c.poly([(0.06, 0.24), (0.48, 0.30), (0.48, 0.86), (0.06, 0.80)], cover)
        c.poly([(0.52, 0.30), (0.94, 0.24), (0.94, 0.80), (0.52, 0.86)], cover)
        c.poly([(0.10, 0.22), (0.48, 0.28), (0.48, 0.80), (0.10, 0.74)], page)
        c.poly([(0.52, 0.28), (0.90, 0.22), (0.90, 0.74), (0.52, 0.80)], shade(page, 0.9))
        for y in (0.38, 0.48, 0.58):
            c.line([(0.16, y), (0.40, y + 0.03)], shade(page, 0.6), 0.025)
        c.line([(0.74, 0.62), (0.94, 0.88)], hexc("#7a5130"), 0.08)  # handle
        c.circle(0.64, 0.48, 0.17, hexc("#d9ad55"))
        c.circle(0.64, 0.48, 0.12, glass)
        c.circle(0.60, 0.44, 0.04, shade(glass, 1.4))
    return draw


def icon_magnifier():
    """Magnifier tool (phones): a big gold-rimmed lens with a plus, on a wooden handle."""
    glass, rim = hexc("#9fd0e8"), hexc("#d9ad55")

    def draw(c):
        c.line([(0.62, 0.62), (0.90, 0.90)], shade(hexc("#7a5130"), 0.7), 0.16)  # handle
        c.line([(0.62, 0.62), (0.88, 0.88)], hexc("#7a5130"), 0.10)
        c.circle(0.42, 0.42, 0.34, shade(rim, 0.7))
        c.circle(0.42, 0.42, 0.30, rim)
        c.circle(0.42, 0.42, 0.23, glass)
        c.circle(0.34, 0.33, 0.06, shade(glass, 1.5))  # glint
        c.line([(0.30, 0.44), (0.54, 0.44)], hexc("#34507a"), 0.07)  # plus
        c.line([(0.42, 0.32), (0.42, 0.56)], hexc("#34507a"), 0.07)
    return draw


def icon_feedback():
    """Feedback button: a parchment speech bubble with three ink dots."""
    paper, edge, ink = hexc("#e8d6a8"), hexc("#7a5130"), hexc("#34507a")

    def draw(c):
        c.poly([(0.26, 0.70), (0.20, 0.92), (0.46, 0.72)], shade(edge, 0.9))  # tail
        c.ellipse(0.06, 0.14, 0.94, 0.78, edge)
        c.ellipse(0.10, 0.18, 0.90, 0.74, paper)
        c.poly([(0.28, 0.68), (0.25, 0.84), (0.42, 0.70)], paper)
        c.ellipse(0.18, 0.24, 0.62, 0.40, shade(paper, 1.12))  # sheen
        for x in (0.32, 0.50, 0.68):
            c.circle(x, 0.47, 0.065, ink)
    return draw


def icon_palette():
    """Painter's palette with paint blobs and a brush (Appearance menu)."""
    wood = hexc("#b0824e")

    def draw(c):
        c.circle(0.46, 0.54, 0.38, shade(wood, 0.7))
        c.circle(0.46, 0.52, 0.36, wood)
        c.circle(0.60, 0.70, 0.08, (0, 0, 0, 0))  # thumb hole
        for x, y, col in ((0.26, 0.40, "#c2483f"), (0.42, 0.28, "#d9ad55"), (0.62, 0.34, "#4f97bd"), (0.30, 0.62, "#79a85a")):
            c.circle(x, y, 0.08, hexc(col))
            c.circle(x - 0.02, y - 0.02, 0.025, shade(hexc(col), 1.4))
        c.line([(0.70, 0.86), (0.94, 0.30)], hexc("#7a5130"), 0.06)  # brush
        c.line([(0.90, 0.40), (0.96, 0.22)], hexc("#efe3cc"), 0.07)
        c.circle(0.97, 0.18, 0.035, hexc("#9a72c4"))
    return draw


def icon_queue():
    """Action queue: a scroll list with numbered steps and an arrow."""
    paper = hexc("#e8d6ae")

    def draw(c):
        c.rect(0.14, 0.12, 0.70, 0.88, paper)
        c.rect(0.14, 0.12, 0.70, 0.18, shade(paper, 0.8))
        for i, y in enumerate((0.30, 0.48, 0.66)):
            c.circle(0.24, y, 0.05, hexc("#d9ad55") if i == 0 else shade(paper, 0.6))
            c.line([(0.34, y), (0.62, y)], shade(paper, 0.55), 0.04)
        c.poly([(0.74, 0.34), (0.92, 0.50), (0.74, 0.66)], hexc("#79a85a"))
        c.rect(0.66, 0.44, 0.76, 0.56, hexc("#79a85a"))
    return draw


def icon_trophy():
    gold = hexc("#e2b23f")

    def draw(c):
        c.ellipse(0.06, 0.20, 0.34, 0.50, shade(gold, 0.7))  # handles
        c.ellipse(0.66, 0.20, 0.94, 0.50, shade(gold, 0.7))
        c.ellipse(0.12, 0.26, 0.28, 0.44, (0, 0, 0, 0))
        c.poly([(0.22, 0.12), (0.78, 0.12), (0.70, 0.50), (0.50, 0.62), (0.30, 0.50)], gold)
        c.poly([(0.50, 0.12), (0.78, 0.12), (0.70, 0.50), (0.50, 0.62)], shade(gold, 0.8))
        c.rect(0.44, 0.60, 0.56, 0.76, shade(gold, 0.75))
        c.rect(0.28, 0.76, 0.72, 0.90, hexc("#6b4426"))
        c.circle(0.40, 0.28, 0.05, shade(gold, 1.5))
    return draw


def icon_calendar():
    """Daily tasks: a calendar page with a check mark."""
    red, paper = hexc("#c2483f"), hexc("#efe3c8")

    def draw(c):
        c.rect(0.14, 0.18, 0.86, 0.90, paper)
        c.rect(0.14, 0.18, 0.86, 0.36, red)
        c.rect(0.14, 0.32, 0.86, 0.36, shade(red, 0.75))
        c.rect(0.28, 0.10, 0.36, 0.26, hexc("#6f6a64"))  # rings
        c.rect(0.64, 0.10, 0.72, 0.26, hexc("#6f6a64"))
        c.rect(0.14, 0.84, 0.86, 0.90, shade(paper, 0.8))
        c.line([(0.32, 0.62), (0.45, 0.75), (0.70, 0.46)], hexc("#4f8a35"), 0.09)
    return draw


def icon_food():
    """Food picker: a roast drumstick on a plate."""
    meat, bone, plate = hexc("#b0602e"), hexc("#efe3c8"), hexc("#8f8478")

    def draw(c):
        c.ellipse(0.06, 0.62, 0.94, 0.92, shade(plate, 0.7))
        c.ellipse(0.06, 0.58, 0.94, 0.86, plate)
        c.ellipse(0.16, 0.62, 0.84, 0.82, shade(plate, 1.25))
        c.line([(0.52, 0.48), (0.82, 0.20)], bone, 0.10)  # bone
        c.circle(0.84, 0.14, 0.07, bone)
        c.circle(0.90, 0.22, 0.07, bone)
        c.ellipse(0.14, 0.30, 0.64, 0.74, shade(meat, 0.7))
        c.ellipse(0.16, 0.28, 0.60, 0.68, meat)
        c.ellipse(0.24, 0.34, 0.42, 0.48, shade(meat, 1.45))  # glaze
    return draw


def icon_armour():
    """Gear picker: a steel breastplate with gold trim."""
    steel, gold = hexc("#a9b0ba"), hexc("#d9a83f")

    def draw(c):
        body = [(0.20, 0.16), (0.38, 0.12), (0.50, 0.22), (0.62, 0.12), (0.80, 0.16),
                (0.90, 0.40), (0.78, 0.46), (0.76, 0.88), (0.24, 0.88), (0.22, 0.46), (0.10, 0.40)]
        c.poly(body, shade(steel, 0.6))
        c.poly([(0.24, 0.20), (0.38, 0.17), (0.50, 0.27), (0.62, 0.17), (0.76, 0.20),
                (0.84, 0.38), (0.72, 0.42), (0.71, 0.84), (0.29, 0.84), (0.28, 0.42), (0.16, 0.38)], steel)
        c.rect(0.48, 0.30, 0.52, 0.84, shade(steel, 0.75))  # centre ridge
        c.poly([(0.30, 0.24), (0.44, 0.30), (0.40, 0.50), (0.30, 0.46)], shade(steel, 1.35))  # shine
        c.rect(0.29, 0.74, 0.71, 0.80, gold)  # belt
        c.rect(0.46, 0.72, 0.54, 0.82, shade(gold, 1.3))
        c.line([(0.38, 0.17), (0.50, 0.27), (0.62, 0.17)], gold, 0.05)  # collar
    return draw


def icon_graphs():
    """Stats graphs: bars with a rising line."""
    def draw(c):
        c.rect(0.12, 0.86, 0.90, 0.92, hexc("#a8977e"))  # axis
        c.rect(0.12, 0.14, 0.18, 0.92, hexc("#a8977e"))
        for x, h, col in ((0.24, 0.28, "#4f97bd"), (0.42, 0.44, "#79a85a"), (0.60, 0.36, "#d99a3f"), (0.76, 0.60, "#9a72c4")):
            c.rect(x, 0.86 - h, x + 0.12, 0.86, hexc(col))
        c.line([(0.22, 0.62), (0.44, 0.48), (0.62, 0.52), (0.86, 0.18)], hexc("#f3cd75"), 0.06)
        c.circle(0.86, 0.18, 0.05, hexc("#f3cd75"))
    return draw


def icon_gear():
    steel = hexc("#a9b0ba")

    def draw(c):
        import math as _m
        for k in range(8):
            a = k * _m.pi / 4
            x, y = 0.5 + _m.cos(a) * 0.34, 0.5 + _m.sin(a) * 0.34
            c.circle(x, y, 0.09, shade(steel, 0.8))
        c.circle(0.5, 0.5, 0.32, steel)
        c.circle(0.5, 0.5, 0.12, hexc("#26201b"))
        c.circle(0.42, 0.40, 0.05, shade(steel, 1.4))
    return draw


def icon_shop():
    """Market stall with an awning."""
    red, cream, wood = hexc("#a8413a"), hexc("#efe3cc"), hexc("#7a5130")

    def draw(c):
        c.rect(0.14, 0.40, 0.20, 0.90, wood)
        c.rect(0.80, 0.40, 0.86, 0.90, wood)
        c.rect(0.10, 0.62, 0.90, 0.72, shade(wood, 1.2))  # counter
        c.rect(0.10, 0.72, 0.90, 0.78, shade(wood, 0.8))
        for i in range(5):
            x0 = 0.08 + i * 0.168
            c.poly([(x0, 0.18), (x0 + 0.168, 0.18), (x0 + 0.168, 0.40), (x0 + 0.084, 0.46), (x0, 0.40)], red if i % 2 == 0 else cream)
        c.rect(0.08, 0.12, 0.92, 0.20, shade(red, 0.8))
        c.circle(0.34, 0.56, 0.07, hexc("#e2b23f"))  # goods
        c.circle(0.50, 0.57, 0.06, hexc("#d27a3c"))
        c.circle(0.64, 0.56, 0.07, hexc("#5f9a43"))
    return draw


def icon_trading_post():
    """Trading Post: a crossroads signpost (two arrow boards) over a crate and a sack of goods."""
    wood, board, crate, sack, gold = hexc("#6e4a2c"), hexc("#a8763f"), hexc("#8a5a30"), hexc("#c9b48a"), hexc("#e2b23f")

    def draw(c):
        c.rect(0.44, 0.08, 0.54, 0.90, wood)  # the post
        c.poly([(0.16, 0.16), (0.70, 0.16), (0.82, 0.25), (0.70, 0.34), (0.16, 0.34)], board)  # arrow board, pointing right
        c.rect(0.22, 0.23, 0.62, 0.26, shade(board, 0.7))
        c.poly([(0.84, 0.40), (0.32, 0.40), (0.20, 0.49), (0.32, 0.58), (0.84, 0.58)], shade(board, 0.9))  # pointing left
        c.rect(0.38, 0.47, 0.76, 0.50, shade(board, 0.65))
        c.rect(0.08, 0.66, 0.40, 0.92, crate)  # a crate
        c.rect(0.08, 0.66, 0.40, 0.70, shade(crate, 1.25))
        c.line([(0.10, 0.70), (0.38, 0.90)], shade(crate, 0.7), 0.03)
        c.poly([(0.60, 0.92), (0.62, 0.72), (0.70, 0.66), (0.80, 0.66), (0.88, 0.72), (0.92, 0.92)], sack)  # a sack
        c.rect(0.68, 0.62, 0.82, 0.67, shade(sack, 0.75))
        c.circle(0.76, 0.82, 0.06, gold)  # a coin mark on the sack
    return draw


def icon_treatise():
    """A thick leather tome with gold corners and a ribbon: the endless speed line after the encyclopedia."""
    leather, gold, page = hexc("#6a2e2a"), hexc("#d9ad55"), hexc("#efe3cc")

    def draw(c):
        c.poly([(0.18, 0.84), (0.30, 0.92), (0.88, 0.80), (0.76, 0.72)], page)  # page block, seen from the side
        c.poly([(0.18, 0.84), (0.18, 0.20), (0.76, 0.10), (0.76, 0.72)], leather)  # cover
        c.poly([(0.18, 0.84), (0.30, 0.92), (0.30, 0.30), (0.18, 0.20)], shade(leather, 0.7))  # spine
        c.line([(0.24, 0.30), (0.24, 0.86)], gold, 0.03)
        for x, y in ((0.70, 0.14), (0.70, 0.66)):
            c.rect(x - 0.02, y - 0.02, x + 0.06, y + 0.06, gold)  # corners
        c.circle(0.48, 0.44, 0.10, gold)  # seal on the cover
        c.circle(0.48, 0.44, 0.05, shade(leather, 1.2))
        c.line([(0.56, 0.74), (0.60, 0.96)], hexc("#c0392b"), 0.04)  # ribbon
    return draw


def icon_drill():
    """A whistle on a cord over a stopwatch: drilling the hired crew to work faster."""
    brass, steel, face = hexc("#d9ad55"), hexc("#9aa0a8"), hexc("#efe3cc")

    def draw(c):
        c.circle(0.40, 0.60, 0.30, steel)  # stopwatch
        c.circle(0.40, 0.60, 0.23, face)
        c.rect(0.36, 0.22, 0.44, 0.30, steel)  # crown
        c.line([(0.40, 0.60), (0.40, 0.42)], hexc("#3a2a1a"), 0.03)
        c.line([(0.40, 0.60), (0.54, 0.66)], hexc("#c0392b"), 0.03)
        c.line([(0.60, 0.10), (0.78, 0.30)], hexc("#c0392b"), 0.03)  # cord
        c.poly([(0.66, 0.34), (0.94, 0.30), (0.94, 0.46), (0.70, 0.50)], brass)  # whistle
        c.circle(0.70, 0.42, 0.09, shade(brass, 0.8))
        c.rect(0.86, 0.32, 0.90, 0.38, shade(brass, 0.5))
    return draw


def icon_abundance():
    """Three bars heaped with a gold star: surplus past its cap."""
    bar, gold = hexc("#c9d6e4"), hexc("#f0c94a")

    def draw(c):
        for x, dy in ((0.02, 0.0), (0.48, 0.0), (0.25, -0.24)):  # two bars side by side, one on top
            c.poly([(x, 0.90 + dy), (x + 0.05, 0.74 + dy), (x + 0.37, 0.74 + dy), (x + 0.42, 0.90 + dy)], bar)
            c.poly([(x + 0.05, 0.74 + dy), (x + 0.37, 0.74 + dy), (x + 0.34, 0.69 + dy), (x + 0.08, 0.69 + dy)], shade(bar, 1.15))
            c.rect(x, 0.90 + dy, x + 0.42, 0.94 + dy, shade(bar, 0.6))
        c.poly([(0.80, 0.04), (0.85, 0.17), (0.98, 0.18), (0.88, 0.26), (0.92, 0.40), (0.80, 0.32),
                (0.68, 0.40), (0.72, 0.26), (0.62, 0.18), (0.75, 0.17)], gold)
    return draw


def icon_signal_flags():
    """Two flag poles, a red and a gold pennant, on a little mound: points of interest need fewer surveys."""
    pole, red, gold, ground = hexc("#7a5130"), hexc("#c2483f"), hexc("#e0b04a"), hexc("#6a8a4a")

    def draw(c):
        c.ellipse(0.10, 0.80, 0.90, 0.98, ground)
        c.ellipse(0.16, 0.80, 0.84, 0.90, shade(ground, 1.2))
        for x, flag, h in ((0.30, red, 0.10), (0.62, gold, 0.24)):
            c.line([(x, 0.88), (x, h)], pole, 0.05)
            c.circle(x, h - 0.01, 0.03, shade(gold, 1.2))  # pole knob
            c.poly([(x + 0.02, h + 0.04), (x + 0.30, h + 0.12), (x + 0.02, h + 0.22)], flag)
            c.poly([(x + 0.02, h + 0.13), (x + 0.30, h + 0.12), (x + 0.02, h + 0.22)], shade(flag, 0.75))
    return draw


def icon_drafting_table():
    """A slanted drafting board with a map pinned to it and dividers on top: the Map table draws two."""
    wood, paper, ink, brass = hexc("#8c6238"), hexc("#e8d6aa"), hexc("#c2483f"), hexc("#e0b04a")

    def draw(c):
        c.line([(0.20, 0.70), (0.14, 0.96)], shade(wood, 0.7), 0.06)  # legs
        c.line([(0.80, 0.62), (0.86, 0.96)], shade(wood, 0.7), 0.06)
        c.poly([(0.06, 0.44), (0.94, 0.28), (0.94, 0.62), (0.06, 0.78)], wood)
        c.poly([(0.06, 0.74), (0.94, 0.58), (0.94, 0.64), (0.06, 0.80)], shade(wood, 0.7))
        c.poly([(0.14, 0.46), (0.86, 0.33), (0.86, 0.56), (0.14, 0.70)], paper)
        c.line([(0.22, 0.60), (0.38, 0.50), (0.54, 0.56), (0.74, 0.42)], ink, 0.03)  # a route
        c.circle(0.74, 0.42, 0.035, ink)
        c.line([(0.50, 0.06), (0.40, 0.40)], shade(brass, 0.9), 0.03)  # dividers
        c.line([(0.50, 0.06), (0.62, 0.38)], brass, 0.03)
        c.circle(0.50, 0.07, 0.04, shade(brass, 1.2))
    return draw


def icon_fixative_ink():
    """A squat ink pot with a quill in it and a drop running back in: a chance to keep a draw's materials."""
    glass, ink, quill, arrow = hexc("#3a4a78"), hexc("#1c2440"), hexc("#ece4d0"), hexc("#79c25a")

    def draw(c):
        c.poly([(0.18, 0.56), (0.70, 0.56), (0.78, 0.92), (0.10, 0.92)], glass)
        c.poly([(0.44, 0.56), (0.70, 0.56), (0.78, 0.92), (0.48, 0.92)], shade(glass, 0.75))
        c.rect(0.26, 0.44, 0.62, 0.56, shade(glass, 1.3))  # neck
        c.rect(0.22, 0.62, 0.34, 0.84, shade(glass, 1.5))  # shine
        c.ellipse(0.28, 0.42, 0.60, 0.50, ink)
        c.line([(0.42, 0.46), (0.86, 0.06)], quill, 0.06)  # the feather
        c.line([(0.52, 0.38), (0.80, 0.12)], shade(quill, 0.8), 0.025)
        c.line([(0.06, 0.40), (0.06, 0.20), (0.20, 0.10)], arrow, 0.05)  # back into the pot
        c.poly([(0.16, 0.04), (0.28, 0.12), (0.16, 0.18)], arrow)
    return draw
