"""Draft icons for the Ranged and Magic abilities mockup, drawn with artgen's helpers (not game art yet).
Run: python3 icons.py  (writes ab_<id>.png here)."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "ArtGen"))
from art.core import hexc, shade, render, STYLES
from art.ranged_magic import _ability_plate, _star


def arrow(c, a, b, col="#c9ced6", shaft="#c9a678", fl="#c2483f", w=0.045):
    (x0, y0), (x1, y1) = a, b
    c.line([a, b], hexc(shaft), w)
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; px, py = -uy, ux
    c.poly([(x1 + ux * 0.10, y1 + uy * 0.10), (x1 + px * 0.06, y1 + py * 0.06), (x1 - px * 0.06, y1 - py * 0.06)], hexc(col))
    c.poly([(x0, y0), (x0 + ux * 0.10 + px * 0.06, y0 + uy * 0.10 + py * 0.06), (x0 + ux * 0.10 - px * 0.06, y0 + uy * 0.10 - py * 0.06)], hexc(fl))


def power_shot(c):
    _ability_plate(c, "#e8842e"); arrow(c, (0.20, 0.80), (0.66, 0.34), w=0.06); _star(c, 0.74, 0.26, 0.20, 0.08, 6, hexc("#f3cd75"))
def pinning_shot(c):
    _ability_plate(c, "#6489b3"); arrow(c, (0.22, 0.30), (0.62, 0.62)); c.rect(0.60, 0.66, 0.84, 0.72, hexc("#8a5a32"))
    for x in (0.70, 0.80): c.line([(x, 0.40), (x, 0.52)], hexc("#f3cd75"), 0.04)
def volley(c):
    _ability_plate(c, "#79c85a")
    for dx in (-0.16, 0.0, 0.16): arrow(c, (0.30 + dx, 0.80), (0.50 + dx, 0.30), w=0.035)
def aimed_shot(c):
    _ability_plate(c, "#f3cd75")
    c.circle(0.5, 0.5, 0.30, hexc("#c2483f")); c.circle(0.5, 0.5, 0.21, hexc("#f4efe0")); c.circle(0.5, 0.5, 0.12, hexc("#c2483f"))
    arrow(c, (0.16, 0.84), (0.44, 0.56), w=0.04)
def hunters_mark(c):
    _ability_plate(c, "#c2483f")
    c.line([(0.5, 0.18), (0.5, 0.82)], hexc("#f4efe0"), 0.04); c.line([(0.18, 0.5), (0.82, 0.5)], hexc("#f4efe0"), 0.04)
    c.circle(0.5, 0.5, 0.14, hexc("#c2483f")); c.circle(0.5, 0.5, 0.07, hexc("#fff0c4"))
def kill_shot(c):
    _ability_plate(c, "#8a2a2a"); arrow(c, (0.18, 0.50), (0.66, 0.50), w=0.05)
    c.poly([(0.70, 0.30), (0.86, 0.50), (0.70, 0.70), (0.76, 0.50)], hexc("#c2483f"))
def barrage(c):
    _ability_plate(c, "#e2b23f")
    for y in (0.30, 0.50, 0.70): arrow(c, (0.18, y), (0.66, y), w=0.035)
    c.poly([(0.74, 0.22), (0.60, 0.52), (0.72, 0.52), (0.64, 0.80), (0.86, 0.44), (0.74, 0.44)], hexc("#f3cd75"))

def arcane_bolt(c):
    _ability_plate(c, "#c08af0"); _star(c, 0.5, 0.5, 0.36, 0.14, 4, hexc("#c08af0")); _star(c, 0.5, 0.5, 0.20, 0.08, 4, hexc("#fff0c4"), rot=-45)
def frost_bind(c):
    _ability_plate(c, "#a9c3e0")
    for k in range(3):
        a = math.radians(k * 60)
        c.line([(0.5 - math.cos(a) * 0.32, 0.5 - math.sin(a) * 0.32), (0.5 + math.cos(a) * 0.32, 0.5 + math.sin(a) * 0.32)], hexc("#dcecff"), 0.06)
    c.circle(0.5, 0.5, 0.08, hexc("#7fb0e0"))
def ignite(c):
    _ability_plate(c, "#e8842e")
    c.poly([(0.5, 0.16), (0.72, 0.52), (0.64, 0.80), (0.36, 0.80), (0.28, 0.52)], hexc("#e8842e"))
    c.poly([(0.5, 0.40), (0.62, 0.62), (0.56, 0.78), (0.44, 0.78), (0.38, 0.62)], hexc("#f3cd75"))
def chain_lightning(c):
    _ability_plate(c, "#7fe3e0")
    c.line([(0.30, 0.18), (0.52, 0.42), (0.40, 0.52), (0.66, 0.82)], hexc("#dff8ff"), 0.07)
    c.line([(0.52, 0.42), (0.76, 0.34)], hexc("#7fe3e0"), 0.05); c.line([(0.40, 0.52), (0.22, 0.62)], hexc("#7fe3e0"), 0.05)
def ward(c):
    _ability_plate(c, "#5a82be")
    c.circle(0.5, 0.5, 0.32, hexc("#5a82be")); c.circle(0.5, 0.5, 0.24, hexc("#2a2230")); c.circle(0.5, 0.5, 0.16, hexc("#9fc0ea"))
    _star(c, 0.5, 0.5, 0.12, 0.05, 4, hexc("#fff0c4"))
def soul_siphon(c):
    _ability_plate(c, "#79a85a")
    c.circle(0.36, 0.62, 0.15, hexc("#c2483f")); c.poly([(0.36, 0.38), (0.48, 0.60), (0.24, 0.60)], hexc("#c2483f"))
    c.line([(0.52, 0.60), (0.64, 0.42), (0.76, 0.28)], hexc("#79c85a"), 0.06); c.poly([(0.80, 0.18), (0.82, 0.38), (0.66, 0.30)], hexc("#79c85a"))
def meteor(c):
    _ability_plate(c, "#d0524a")
    for k, w in ((0, 0.10), (0.06, 0.06)): c.line([(0.18 + k, 0.18), (0.56, 0.56)], hexc("#f3cd75" if k else "#e8842e"), w)
    c.circle(0.62, 0.62, 0.17, hexc("#7a3a2a")); c.circle(0.58, 0.58, 0.08, hexc("#d0524a"))

ICONS = {f.__name__: f for f in (power_shot, pinning_shot, volley, aimed_shot, hunters_mark, kill_shot, barrage,
                                 arcane_bolt, frost_bind, ignite, chain_lightning, ward, soul_siphon, meteor)}
for name, fn in ICONS.items():
    render(fn, STYLES["pixel"]).save(os.path.join(HERE, "ab_" + name + ".png"))
print("wrote", len(ICONS))
