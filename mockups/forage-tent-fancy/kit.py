"""The small shared bits: colours, looping sine, noise. The rest comes from the art build's own kit (living_pages.py)."""

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
from art.backdrop_styles import dsin  # noqa: E402,F401
from art.living_pages import FPS, N, TAU, Scene, arr, c, sin  # noqa: E402,F401

BG = (18, 16, 14)


def ramp(s):
    return [c("#" + x) for x in s.split()]
