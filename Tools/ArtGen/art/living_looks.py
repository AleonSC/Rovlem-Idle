"""The way in to the skills whose living light (Settings → Living light backdrops) follows the time of day: Farming
(living_farm.py), Husbandry (living_barn.py), Cooking (living_pantry.py), Crafting (living_crafting.py) and Inscription
(living_inscription.py). Their upright scenes come from living_tall.py.

Each has a 48-frame loop per look (DayLight: night, dawn, day, dusk): "<skill>_living_<look>" (BackdropFx).
SkillPanel.Living (LivingLooks.cs) cross-fades the two looks the hour falls between, on one clock."""

FPS = 12
LOOK_NAMES = ("night", "dawn", "day", "dusk")  # DayLight.Night .. Dusk
SKILLS = ("husbandry", "farming", "cooking", "crafting", "inscription")


def frames(sid, look):
    """The loop's 48 frames for a skill of SKILLS at a look (edges feathered). Each is loaded on first use, as some draw
    their base at import."""
    if sid == "husbandry":
        from . import living_barn
        return living_barn.frames(look)
    if sid == "farming":
        from . import living_farm
        return living_farm.frames(look)
    if sid == "cooking":
        from . import living_pantry
        return living_pantry.frames(look)
    if sid == "crafting":
        from . import living_crafting
        return living_crafting.frames(look)
    if sid == "inscription":
        from . import living_inscription
        return living_inscription.frames(look)
    raise KeyError(sid)


def extra(sid):
    """BackdropFx extras over the looks: the swallow in Husbandry's barn."""
    if sid != "husbandry":
        return None
    from . import living_barn
    return living_barn.extra()
