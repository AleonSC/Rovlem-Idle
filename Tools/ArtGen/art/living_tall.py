"""Portrait (144x256) "living light" scenes for the skills whose living light follows the time of day (living_looks.py),
each drawn upright in its own file, as a 4 s loop per look (night, dawn, day, dusk) like the wide ones. backdrops.py
writes "<skill>_living_<look>_portrait"; LivingLooks.cs plays them on the tall layer in portrait."""

FPS = 12


def frames(sid, look):
    """The portrait loop's 48 frames at a look (edges feathered), for a skill of living_looks.SKILLS. Each is loaded on
    first use, as some draw their base at import."""
    if sid == "farming":
        from . import living_farm
        return living_farm.frames(look, tall=True)
    if sid == "husbandry":
        from . import living_barn
        return living_barn.frames(look, tall=True)
    if sid == "cooking":
        from . import living_pantry
        return living_pantry.frames(look, tall=True)
    if sid == "crafting":
        from . import living_crafting
        return living_crafting.frames(look, tall=True)
    if sid == "inscription":
        from . import living_inscription
        return living_inscription.frames(look, tall=True)
    raise KeyError(sid)
