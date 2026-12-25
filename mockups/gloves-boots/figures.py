"""You in a set, with the game's own renderer (Tools/ArtGen)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("ARTGEN", os.path.join(HERE, "..", "..", "Tools", "ArtGen")))
from art.worn import looks as L  # noqa: E402
from art.worn.pixels import SKIN, mix  # noqa: E402
import pieces as P  # noqa: E402

KIND = {"copper": "plate", "titanium": "plate", "astralite": "plate", "leather": "leather", "crocskin": "leather", "rifthide": "leather", "linen": "robes", "lotus": "robes", "astral": "robes"}
PARTS = {"plate": ("platelegs", "platebody", "helmet"), "leather": ("chaps", "body", "coif"), "robes": ("robe_bottom", "robe_top", "hat")}
WAY = {"plate": "melee", "leather": "ranged", "robes": "magic"}
WEAPON = {"copper": "copper_sword", "titanium": "titanium_sword", "astralite": "astralite_sword", "leather": "crude_bow", "crocskin": "bow_maple", "rifthide": "bow_astral",
          "linen": "crude_staff", "lotus": "staff_maple", "astral": "staff_astral"}


def glove(t):
    p = L.LOOKS["%s_%s" % (t, PARTS[KIND[t]][1])].pal
    hand, rim = P.HANDS[t]
    return (mix(p["2"], (255, 248, 226, 255), 0.14) if hand == "G2" else p[hand]), p[rim]


def figure(t, full, weapon=True):
    """full: with the set's gloves and boots, else bare hands and plain shoes."""
    legs, body, head = (L.LOOKS["%s_%s" % (t, q)] for q in PARTS[KIND[t]])
    im = L.ground()
    im.alpha_composite(L._worn(L.Look("legs", P.LEGS.get(t, legs.art), legs.pal), 0))
    if full:
        im.alpha_composite(L._worn(L.Look("boots", P.BOOTS[t], body.pal), 0))
    im.alpha_composite(L._worn(body, 0))
    im.alpha_composite(L._worn(head, 0))
    way = WAY[KIND[t]]
    if weapon:
        look = L.LOOKS[WEAPON[t]]
        im.alpha_composite(L.HELD[look.kind](look, 0, 0))
    im.alpha_composite(L.hands(way, 0, 0, glove(t) if full else (SKIN, SKIN if KIND[t] == "plate" else body.glove[1])))
    return im
