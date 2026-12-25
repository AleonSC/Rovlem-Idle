"""The item icons in the icon standard (CONTENT_RULES.md "Item and gear icons"), a module per kind of thing, on the kit of
art/plain.py; the Shop's tools, outfits and gloves are in shop_goods.py. Id -> SUBJECTS entry."""
from ..husbandry import ANIMALS
from . import animals, cloth, farm, finds, food, furniture, gloves_boots, jewels, magic, materials, places, plate, potions, ribbons, robes, weapons

ITEM_ICONS = {k: ("Items", icon) for m in (materials, weapons, plate, cloth, robes, gloves_boots, food, farm, potions, magic, jewels, finds, furniture, places, ribbons) for k, icon in m.ICONS.items()}
ITEM_ICONS["reapers_scythe"] = (("Items", "Hall"), weapons.ICONS["reapers_scythe"])  # the Hall sells it
ITEM_ICONS["inscribe_parchment"] = ("Nodes", materials.ICONS["parchment"])  # the Map table's recipe
ITEM_ICONS.update({a: (("Items", "Nodes"), icon) for a, icon in animals.ICONS.items()})  # bought, and kept in a pen
ITEM_ICONS.update({"butcher_" + a: ("Nodes", animals.ICONS[a]) for a in ANIMALS})
ITEM_ICONS.update({"draw_" + m: ("Nodes", places.ICONS[m]) for m in ("treasure_map", "scouting_report", "sea_chart")})  # and its other recipes
