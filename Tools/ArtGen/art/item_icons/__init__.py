"""The item icons in the icon standard (CONTENT_RULES.md "Item and gear icons"), a module per kind of thing, on the kit of
art/plain.py; the Shop's tools, outfits and gloves are in shop_goods.py. Id -> SUBJECTS entry."""
from . import cloth, farm, finds, food, jewels, magic, materials, plate, potions, robes, weapons

ITEM_ICONS = {k: ("Items", icon) for m in (materials, weapons, plate, cloth, robes, food, farm, potions, magic, jewels, finds) for k, icon in m.ICONS.items()}
ITEM_ICONS["reapers_scythe"] = (("Items", "Hall"), weapons.ICONS["reapers_scythe"])  # the Hall sells it
ITEM_ICONS["inscribe_parchment"] = ("Nodes", materials.ICONS["parchment"])  # the Map table's recipe
