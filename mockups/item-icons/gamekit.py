"""Lets the mockup's modules use the game's own kit (Tools/ArtGen/art)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../Tools/ArtGen"))
