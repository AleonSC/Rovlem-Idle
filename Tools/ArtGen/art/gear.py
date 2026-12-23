"""Gear"""

from .shop import METALS


# Smithed gear metals, one per armour tier: the tool tiers plus the gear-only ones (no shop tool).
GEAR_METALS = {"copper": "#d06a3c", **METALS, "titanium": "#b8b2a6", "starforged": "#3f9fd8", "aurorite": "#8ff0b0", "astralite": "#5a5ab8"}
