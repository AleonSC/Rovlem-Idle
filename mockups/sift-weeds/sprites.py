"""Placeholder sprite for the Sift Weeds mockup (the real one goes through Tools/ArtGen)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'Tools', 'ArtGen'))
from art.core import hexc, shade, render, STYLES

def sieve(c):
    rim, mesh = hexc("#9a6a3a"), hexc("#c9b48a")
    c.ellipse(0.10, 0.80, 0.90, 0.94, (0, 0, 0, 70))
    c.ellipse(0.10, 0.36, 0.90, 0.80, shade(rim, 0.7))
    c.ellipse(0.16, 0.40, 0.84, 0.72, shade(mesh, 0.6))
    for i in range(5):
        x = 0.24 + i * 0.13
        c.line([(x, 0.44), (x, 0.70)], mesh, 0.015)
    for i in range(3):
        y = 0.48 + i * 0.08
        c.line([(0.20, y), (0.80, y)], mesh, 0.015)
    c.line([(0.36, 0.42), (0.30, 0.20)], hexc("#7a8a4a"), 0.04)  # weeds sticking out
    c.line([(0.52, 0.42), (0.56, 0.16)], hexc("#a89a4a"), 0.04)
    c.circle(0.64, 0.30, 0.05, hexc("#c9a46a"))  # a seed bouncing out

render(sieve, STYLES["pixel"]).save(os.path.join(os.path.dirname(__file__), "sieve.png"))
