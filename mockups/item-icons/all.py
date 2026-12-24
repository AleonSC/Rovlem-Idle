"""Every weapon and armour icon of this mockup: {id: Icon}."""
import cloth
import plate
import weapons

ICONS = dict(weapons.ICONS, **plate.ICONS, **cloth.ICONS)
