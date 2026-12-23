"""Colours, noise, pines and the frame, from the art build's own kits (those of Woodcutting's places)."""

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
from art.living_combat import (V, arr, c, dexp, dsin, fbm, flow, noise, peaks, ridge, sin, smooth, datan2)  # noqa: E402,F401
from art.living_combat_scenes import clouds, disc, flick, mist  # noqa: E402,F401
from art.living_trees import birds, woods  # noqa: E402,F401
from art.living_trees_kit import (FPS, LEVELS, N, P, TAU, feather, fir, grass, ground, hazed, mixc, ramp, rays, rimmed, swayed)  # noqa: E402,F401

BG = (18, 16, 14)
