"""Placeholder sprites for the Smoke Ring mockup (the real ones go through Tools/ArtGen)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'Tools', 'ArtGen'))
from art.core import hexc, shade, render, STYLES
from art.farming import soil_bed, plot_ripe

D = os.path.dirname(__file__)
char, ember = hexc("#2a2420"), hexc("#e0782a")

def head_char(c, x):
    """A blackened stalk with a charred lump on top and a wisp of smoke."""
    c.line([(x, 0.76), (x + 0.02, 0.52)], hexc("#3a3430"), 0.035)
    c.poly([(x, 0.62), (x - 0.10, 0.54), (x - 0.02, 0.66)], hexc("#4a4038"))
    c.ellipse(x - 0.08, 0.40, x + 0.10, 0.54, char)
    c.circle(x + 0.02, 0.47, 0.018, ember)
    c.line([(x + 0.01, 0.40), (x - 0.03, 0.32), (x + 0.02, 0.24)], (160, 160, 160, 140), 0.03)

def growing(c):
    soil_bed(c)
    for x in (0.25, 0.5, 0.75):
        c.line([(x, 0.74), (x, 0.50)], hexc("#3a3430"), 0.035)
        c.poly([(x, 0.56), (x + 0.12, 0.48), (x + 0.03, 0.62)], hexc("#4a4038"))
        c.circle(x, 0.50, 0.02, ember)

def smoke_ring(c):
    band = hexc("#4a4440")
    c.ellipse(0.14, 0.80, 0.86, 0.92, (0, 0, 0, 70))
    c.ellipse(0.20, 0.42, 0.80, 0.86, shade(band, 0.7))
    c.ellipse(0.24, 0.46, 0.76, 0.82, band)
    c.ellipse(0.32, 0.54, 0.68, 0.76, (0, 0, 0, 0))
    c.ellipse(0.33, 0.55, 0.67, 0.75, hexc("#1c1815"))
    c.ellipse(0.40, 0.36, 0.60, 0.52, char)          # a charred stone
    c.circle(0.50, 0.44, 0.04, ember)
    c.circle(0.49, 0.43, 0.015, hexc("#ffc060"))
    smoke = (170, 170, 170, 150)                     # a ring of smoke rising off it
    c.ellipse(0.36, 0.08, 0.64, 0.28, smoke)
    c.ellipse(0.42, 0.13, 0.58, 0.23, (0, 0, 0, 0))

for name, fn in (("charcoal_patch_mid", growing), ("charcoal_patch_ripe", plot_ripe(head_char)), ("smoke_ring", smoke_ring)):
    render(fn, STYLES["pixel"]).save(os.path.join(D, name + ".png"))
