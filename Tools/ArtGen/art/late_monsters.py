"""Fish, late monsters and their gear"""

from .core import hexc, shade


def fish(body, belly, fin, cooked=False, spots=None, stripes=None):
    """A fish lying left-to-right; cooked ones are browned with grill marks."""
    body, belly, fin = hexc(body), hexc(belly), hexc(fin)
    if cooked:
        body, belly, fin = shade(body, 0.72), shade(belly, 0.8), shade(fin, 0.7)

    def draw(c):
        c.poly([(0.74, 0.50), (0.94, 0.30), (0.90, 0.50), (0.94, 0.70)], fin)  # tail
        c.ellipse(0.10, 0.32, 0.80, 0.70, body)
        c.ellipse(0.16, 0.50, 0.76, 0.70, belly)
        c.poly([(0.36, 0.34), (0.48, 0.20), (0.60, 0.34)], fin)  # dorsal fin
        c.poly([(0.40, 0.58), (0.50, 0.74), (0.54, 0.60)], shade(fin, 0.85))
        if stripes:  # dark bars across the back (perch, mackerel)
            for x in (0.30, 0.42, 0.54, 0.66):
                c.line([(x, 0.36), (x + 0.03, 0.52)], hexc(stripes), 0.03)
        if spots:
            for x, y in ((0.40, 0.42), (0.52, 0.46), (0.62, 0.40), (0.30, 0.46)):
                c.circle(x, y, 0.025, hexc(spots))
        c.circle(0.22, 0.44, 0.04, hexc("#f4efe6"))
        c.circle(0.215, 0.44, 0.02, (20, 14, 10, 255))
        c.line([(0.14, 0.54), (0.20, 0.55)], shade(body, 0.55), 0.015)  # mouth
        if cooked:
            for x in (0.36, 0.48, 0.60):
                c.line([(x, 0.34), (x - 0.06, 0.66)], (60, 34, 18, 255), 0.025)
    return draw


def fish_spot(water, fishc, foam="#bfe2f0"):
    """Fishing spot with a fish leaping out (colour per catch)."""
    water, foam, fishc = hexc(water), hexc(foam), hexc(fishc)

    def draw(c):
        c.ellipse(0.04, 0.40, 0.96, 0.94, shade(water, 0.7))
        c.ellipse(0.06, 0.40, 0.94, 0.90, water)
        c.ellipse(0.20, 0.50, 0.80, 0.80, shade(water, 1.15))
        c.ellipse(0.30, 0.56, 0.70, 0.74, water)
        c.ellipse(0.40, 0.60, 0.60, 0.70, shade(water, 1.25))
        for x, y, r in [(0.26, 0.30, 0.04), (0.34, 0.20, 0.03), (0.72, 0.26, 0.035), (0.66, 0.14, 0.025)]:
            c.circle(x, y, r, foam)
        c.ellipse(0.38, 0.26, 0.66, 0.42, fishc)  # leaping fish
        c.poly([(0.64, 0.34), (0.76, 0.24), (0.74, 0.44)], shade(fishc, 0.8))
        c.circle(0.43, 0.32, 0.018, (20, 14, 10, 255))
    return draw


def reaper():
    """The Reaper (Characters): a hooded black robe, a skull in the hood, a scythe held upright."""
    robe, bone, wood, steel = hexc("#2a2430"), hexc("#e6dcc4"), hexc("#6a4a2e"), hexc("#b8c0c8")

    def draw(c):
        c.ellipse(0.20, 0.88, 0.80, 0.97, (0, 0, 0, 70))
        c.line([(0.78, 0.94), (0.70, 0.08)], wood, 0.045)  # scythe shaft, behind him
        c.poly([(0.70, 0.08), (0.74, 0.14), (0.52, 0.16), (0.30, 0.26), (0.40, 0.16), (0.56, 0.08)], steel)  # blade
        c.poly([(0.70, 0.08), (0.74, 0.14), (0.56, 0.14), (0.62, 0.09)], shade(steel, 1.3))
        c.poly([(0.34, 0.26), (0.62, 0.26), (0.74, 0.92), (0.60, 0.86), (0.50, 0.94), (0.40, 0.86), (0.24, 0.92)], robe)
        c.poly([(0.50, 0.26), (0.62, 0.26), (0.74, 0.92), (0.60, 0.86), (0.50, 0.94)], shade(robe, 0.7))
        c.ellipse(0.32, 0.14, 0.66, 0.50, robe)  # hood
        c.ellipse(0.50, 0.14, 0.66, 0.50, shade(robe, 0.75))
        c.ellipse(0.38, 0.22, 0.60, 0.46, (12, 9, 14, 255))
        c.ellipse(0.41, 0.25, 0.57, 0.43, bone)  # skull
        c.circle(0.455, 0.32, 0.025, (20, 14, 18, 255))
        c.circle(0.525, 0.32, 0.025, (20, 14, 18, 255))
        c.rect(0.46, 0.38, 0.52, 0.41, (20, 14, 18, 255))
        c.line([(0.58, 0.44), (0.72, 0.52)], shade(robe, 0.85), 0.07)  # sleeve to the shaft
        c.circle(0.73, 0.52, 0.035, bone)  # bony hand
        c.line([(0.40, 0.44), (0.30, 0.62)], robe, 0.07)
        c.circle(0.30, 0.63, 0.03, bone)
    return draw
