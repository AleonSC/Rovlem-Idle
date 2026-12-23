"""Skill backdrops: a pixel scene behind a skill's node list (SkillPanel, .node-backdrop). The scenes live in
backdrop_gathering.py, backdrop_workshops.py and backdrop_lava.py (Smithing); the combat styles' and Hitpoints' are
abstract loops (backdrop_styles.py); shared pieces in backdrop_kit.py."""

import os
import random
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from .core import ART, OUT, font, hexc
from .backdrop_kit import H, W, finish
from . import backdrop_devotion as devotion
from . import backdrop_gathering as gathering
from . import backdrop_lava as lava
from . import backdrop_portrait as portrait
from . import backdrop_styles as styles
from . import jobs
from . import living_backdrops as living
from . import living_barn_cat
from . import living_booth
from . import living_areas
from . import living_combat
from . import living_construction
from . import living_devotion
from . import living_divining
from . import living_forage
from . import living_questing
from . import living_quests
from . import living_rooms
from . import living_sailing
from . import living_herblore
from . import living_daily
from . import living_crypt
from . import living_market
from . import living_looks
from . import living_tall
from . import living_spots
from . import living_thieving
from . import living_trees
from . import backdrop_workshops as workshops
from . import backdrop_fx
from . import barn
from . import city_gate
from . import farm_backdrop
from . import farm_chores
from . import cook_strip
from . import craft_strip
from . import fletch_strip
from . import forge_strip
from . import build_strip
from . import sail_strip
from . import farm_strip
from . import menu_hall, menu_scene
from . import mine_strip
from . import fish_strip
from . import first_day
from . import thief_strip
from . import forage_strip
from . import divine_backdrops
from . import divine_strip
from . import hunt_backdrops
from . import hunt_strip
from . import barn_strip
from . import arcana_strip
from . import brew_strip
from . import scribe_strip
from . import quest_strip
from . import pen_strip
from . import shrine_strip
from . import wood_strip
from . import library
from . import pantry
from . import tree_scenes
from . import voyage
from . import workshop
from . import workshop_cat

BLUR = 4  # px of the 432-wide art (about 12 on screen): how soft the scene looks behind a card

# skill id -> draw(rng). A skill without one shows its node list on the plain panel.
BACKDROPS = {
    "woodcutting": gathering.woodcutting,
    "mining": gathering.mining,
    "fishing": gathering.fishing,
    "foraging": gathering.foraging,
    "thieving": gathering.thieving,
    "cartography": gathering.cartography,
    "husbandry": lambda rng: barn.backdrop(12),  # noon; barn.py draws it every half hour (WINDOW_LIGHT)
    "smithing": lava.smithing,
    "cooking": workshops.cooking,
    "crafting": workshops.crafting,
    "fletching": workshops.fletching,
    "inscription": workshops.inscription,
    "devotion": devotion.bare,
    "herblore": workshops.herblore,
    "arcana": workshops.arcana,
    "construction": workshops.construction,
}
# Indoor scenes whose windows (and, in the barn, the light) follow the time of day: skill id -> draw(hour, W, H) before finish.
WINDOW_LIGHT = {"inscription": library.backdrop, "cooking": pantry.backdrop, "husbandry": barn.backdrop,
                "crafting": workshop.backdrop}
# Scenes whose light frames cover (almost) all of them: the still keeps only what never changes, so no pixel is drawn
# twice under the backdrop's opacity, and both leave out what the scene's loops draw (skill id -> cut(img)).
LIGHT_ONLY = {"husbandry": barn.cut, "crafting": lambda img: img}
# Devotion's temple dressed for each patron god (backdrop_devotion.py): Backdrops/devotion_<god id>.
BACKDROPS.update({"devotion_" + g: fn for g, fn in devotion.PATRONS.items()})


def _loops():
    """Every whole-scene loop backdrops() asks for, as jobs.ahead calls."""
    both, looks = (False, True), living_looks.LOOK_NAMES
    calls = [(styles.frames, sid, tall) for sid in styles.STYLES for tall in both]
    calls += [(living.frames, sid, tall) for sid in living.SKILLS for tall in both]
    calls += [(living_devotion.frames, god, tall) for god in living_devotion.GODS for tall in both]
    calls += [(living_construction.frames, k, tall) for k in range(len(living_construction.STAGES)) for tall in both]
    calls += [(living_sailing.frames, scene, tall) for scene in living_sailing.SCENES for tall in both]
    calls += [(living_questing.frames, tall) for tall in both] + [(living_herblore.frames, tall, True) for tall in both]
    calls += [(m.frames, sid, look) for m in (living_looks, living_tall) for sid in living_looks.SKILLS for look in looks]
    calls += [(living_daily.frames, look, tall) for look in living_daily.LOOK_NAMES for tall in both]
    calls += [(living_rooms.frames, page, look, tall) for page in living_rooms.SCENES for look in living_rooms.LOOK_NAMES for tall in both]
    calls += [(living_crypt.frames, tall) for tall in both]
    calls += [(living_market.frames, look, tall) for look in living_market.LOOK_NAMES for tall in both]
    calls += [(living_booth.frames, kind, look) for kind in living_booth.KINDS for look in living_booth.LOOKS]
    calls += [(living_spots.frames, look) for look in living_spots.SCENES.values()]
    calls += [(living_trees.frames, key) for key in tree_scenes.TREE_IDS]
    calls += [(living_forage.frames, node) for node in living_forage.SCENES]
    calls += [(living_thieving.frames, place) for place in living_thieving.SCENES.values()]
    calls += [(living_quests.frames, node) for node in living_quests.SCENES]
    return calls


def quest_places(draw, style_fx, imgs):
    """Quest steps with a place of their own (living_quests.py; shown while you work the step), the same way as the plants':
    a still (Art/QuestBackdrops) and, in living light, a loop named by the step's skill; each with its blur."""
    qd, qdb, dl_ = (os.path.join(ART, f) for f in ("QuestBackdrops", "QuestBackdropBlur", "LivingBackdrops"))
    os.makedirs(qd, exist_ok=True)
    os.makedirs(qdb, exist_ok=True)
    for node, (_, skill, _) in living_quests.SCENES.items():
        frames = draw(living_quests.frames, node)
        style_fx["%s_living_%s" % (skill, node)] = {"loops": [("living_" + node, 0, 0, living_quests.FPS, frames)]}
        frames[0].filter(ImageFilter.GaussianBlur(BLUR)).save(os.path.join(dl_, "%s_%s_blur.png" % (skill, node)))
        still = frames[living_quests.STILL]
        still.save(os.path.join(qd, node + ".png"))
        still.filter(ImageFilter.GaussianBlur(BLUR)).save(os.path.join(qdb, node + ".png"))
        imgs.append((node, still))


def backdrops():
    """Art/Backdrops/<skill id>, its blurred copy Art/BackdropBlur/<skill id> (what node cards show of the scene behind
    them: SkillPanel lines it up with the scene), the scenes' ambient animations (Art/BackdropFx, backdrop_fx.py), plus
    Inscription's, Cooking's and Crafting's window light at each time of day (Art/BackdropLight, library.py, pantry.py,
    workshop.py) and Crafting's cat (Art/Workshop), the tall portrait scenes
    (Art/BackdropsPortrait + Art/BackdropPortraitBlur, backdrop_portrait.py), plus out/backdrops_sheet.png (each at 2x)."""
    d = os.path.join(ART, "Backdrops")
    db = os.path.join(ART, "BackdropBlur")
    os.makedirs(d, exist_ok=True)
    os.makedirs(db, exist_ok=True)
    draw = jobs.ahead(_loops())
    imgs = []
    for sid, fn in BACKDROPS.items():
        img = finish(fn(random.Random(sid)))
        (lava.still(img) if sid == "smithing" else img).save(os.path.join(d, sid + ".png"))  # loops fill the gaps
        img.filter(ImageFilter.GaussianBlur(BLUR)).save(os.path.join(db, sid + ".png"))
        imgs.append((sid, img))
    # Combat styles and Hitpoints: an abstract loop (backdrop_styles.py), all of it moving, so the still is empty and
    # the frames play as one BackdropFx loop over it; the cards' blur is its first frame.
    style_fx = {}
    for sid in styles.STYLES:
        frames = draw(styles.frames, sid, False)
        Image.new("RGBA", (W, H), (0, 0, 0, 0)).save(os.path.join(d, sid + ".png"))
        frames[0].filter(ImageFilter.GaussianBlur(BLUR)).save(os.path.join(db, sid + ".png"))
        imgs.append((sid, frames[0]))
        style_fx[sid] = {"loops": [("style_" + sid, 0, 0, styles.FPS, frames)]}
    # "Living light" (Settings): Woodcutting's, Foraging's, Fishing's, Mining's and Fletching's scenes as whole-scene loops, wide and tall
    # (living_backdrops.py), played by BackdropFx ("<skill>_living", "<skill>_living_portrait") over an empty layer;
    # the cards' blurs in Art/LivingBackdrops. The still scenes above stay as they are.
    dl_ = os.path.join(ART, "LivingBackdrops")
    os.makedirs(dl_, exist_ok=True)
    for sid in living.SKILLS:
        for tall in (False, True):
            frames = draw(living.frames, sid, tall)
            tw, th = frames[0].size
            suffix = "_tall" if tall else ""
            frames[0].filter(ImageFilter.GaussianBlur(BLUR)).save(os.path.join(dl_, sid + suffix + "_blur.png"))
            if tw > 432:  # Smithing's 864: in 432 px pieces, so each loop's texture stays within MAX_TEX
                spec = {"loops": [("living_%s%s_%d" % (sid, suffix, k), x, 0, living.FPS, [f.crop((x, 0, min(tw, x + 432), th)) for f in frames])
                                  for k, x in enumerate(range(0, tw, 432))], "scene_w": tw}
            else:
                spec = {"loops": [("living_" + sid + suffix, 0, 0, living.FPS, frames)]}
            spec.update(living.fx(sid, tall))
            if tall:
                spec.update({"scene_w": tw, "scene_h": th})
            style_fx[sid + ("_living_portrait" if tall else "_living")] = spec
            if not tall:
                imgs.append((sid + " (living)", frames[0]))
    # Devotion's temple, a loop per dressing (living_devotion.py): "devotion_living_<god>" ("none": no patron), tall
    # "..._portrait", blurs "devotion_<god>_blur" and "..._tall_blur"; SkillPanel.Living picks your patron's.
    for god in living_devotion.GODS:
        for tall in (False, True):
            frames = draw(living_devotion.frames, god, tall)
            tw, th = frames[0].size
            suffix = "_tall" if tall else ""
            frames[0].filter(ImageFilter.GaussianBlur(BLUR)).save(os.path.join(dl_, "devotion_%s%s_blur.png" % (god, suffix)))
            spec = {"loops": [("living_devotion_%s%s" % (god, suffix), 0, 0, living_devotion.FPS, frames)]}
            if tall:
                spec.update({"scene_w": tw, "scene_h": th})
            style_fx["devotion_living_%s%s" % (god, "_portrait" if tall else "")] = spec
            if not tall and god in ("none", "korrath"):
                imgs.append(("devotion %s (living)" % god, frames[0]))
    # Construction's site, a loop per stage of the build (living_construction.py): "construction_living_s<k>", tall
    # "..._portrait", blurs "construction_s<k>_blur" and "..._tall_blur"; SkillPanel.Living picks the stage by level.
    for k in range(len(living_construction.STAGES)):
        for tall in (False, True):
            frames = draw(living_construction.frames, k, tall)
            tw, th = frames[0].size
            suffix = "_tall" if tall else ""
            frames[0].filter(ImageFilter.GaussianBlur(BLUR)).save(os.path.join(dl_, "construction_s%d%s_blur.png" % (k, suffix)))
            spec = {"loops": [("living_construction_s%d%s" % (k, suffix), 0, 0, living_construction.FPS, frames)]}
            if tall:
                spec.update({"scene_w": tw, "scene_h": th})
            style_fx["construction_living_s%d%s" % (k, "_portrait" if tall else "")] = spec
            if not tall and k in (0, 7):
                imgs.append(("construction lv%d (living)" % living_construction.STAGES[k], frames[0]))
    # Sailing's scenes, each a loop per look (living_sailing.py): "sailing_living_<scene>_<look>", played by SailingBackdrop
    # under its vessel and pier (its stills go to voyage.build below); portrait "sailing_<scene>_living_<look>_portrait"
    # (LivingLooks), its blur "sailing_<scene>_tall_blur".
    seas = {}
    for scene in living_sailing.SCENES:
        for tall in (False, True):
            for look, frames in draw(living_sailing.frames, scene, tall).items():
                spec = {"loops": [("living_sailing_%s%s_%s" % (scene, "_tall" if tall else "", look), 0, 0, living_sailing.FPS, frames)]}
                still = frames[living_sailing.STILL]
                if not tall:
                    seas[scene, look] = still
                else:
                    tw, th = still.size
                    spec.update({"scene_w": tw, "scene_h": th})
                    if look == "day":
                        still.filter(ImageFilter.GaussianBlur(BLUR)).save(os.path.join(dl_, "sailing_%s_tall_blur.png" % scene))
                        if scene == "moored":
                            sail_tall = still
                style_fx[("sailing_%s_living_%s_portrait" if tall else "sailing_living_%s_%s") % (scene, look)] = spec
    # Questing's guild hall (living_questing.py): "questing_living" (+ "_portrait"), behind the Questing page
    # (QuestsPanel.Living); it has no still scene or card blurs.
    for name, spec, frames in living_questing.specs(draw):
        style_fx[name] = spec
        if name == "questing_living":
            imgs.append(("questing (living)", frames[0]))
    # Herblore's brewing loop (living_herblore.py): the same cellar with the brew alive, cross-faded in while you brew.
    for tall in (False, True):
        frames = draw(living_herblore.frames, tall, True)
        tw, th = frames[0].size
        spec = {"loops": [("living_herblore_brew" + ("_tall" if tall else ""), 0, 0, living.FPS, frames)]}
        if tall:
            spec.update({"scene_w": tw, "scene_h": th})
        style_fx["herblore_living_brew" + ("_portrait" if tall else "")] = spec
        if not tall:
            imgs.append(("herblore (brewing)", frames[0]))
    # The living light that follows the hour (living_looks.SKILLS): the scene redrawn and relit at each look, cross-faded
    # by the hour (LivingLooks.cs); the cards' blur from the day look.
    for sid in living_looks.SKILLS:
        for look in living_looks.LOOK_NAMES:
            frames = draw(living_looks.frames, sid, look)
            style_fx["%s_living_%s" % (sid, look)] = {"loops": [("living_%s_%s" % (sid, look), 0, 0, living_looks.FPS, frames)]}
            if look == "day":
                frames[0].filter(ImageFilter.GaussianBlur(BLUR)).save(os.path.join(dl_, sid + "_blur.png"))
                imgs.append((sid + " (living)", frames[0]))
        if living_looks.extra(sid):
            style_fx[sid + "_living_extra"] = living_looks.extra(sid)
        # ...and upright for portrait (living_tall.py), "<skill>_living_<look>_portrait", its blur "<skill>_tall_blur".
        for look in living_looks.LOOK_NAMES:
            frames = draw(living_tall.frames, sid, look)
            tw, th = frames[0].size
            style_fx["%s_living_%s_portrait" % (sid, look)] = {
                "loops": [("living_%s_%s_tall" % (sid, look), 0, 0, living_tall.FPS, frames)], "scene_w": tw, "scene_h": th}
            if look == "day":
                frames[0].filter(ImageFilter.GaussianBlur(BLUR)).save(os.path.join(dl_, sid + "_tall_blur.png"))
    # The Daily tasks page's guild hall (living_daily.py): per look, wide and tall; not a skill, so no still and no blurs.
    for name, spec, frames in living_daily.specs(draw):
        style_fx[name] = spec
        if name.startswith("daily_living_day"):
            imgs.append((name, frames[0]))
    # The Bank's vault and the Shop's store (living_rooms.py), the same way.
    for name, spec, frames in living_rooms.specs(draw):
        style_fx[name] = spec
        if "_living_day" in name:
            imgs.append((name, frames[0]))
    # The Reaper's shop (living_crypt.py) and the Trading Post per look (living_market.py), wide and tall: pages, so no
    # still and no blur (PageScene.cs).
    for page in (living_crypt, living_market):
        for name, spec, frames in page.specs(draw):
            style_fx[name] = spec
            if name in ("reaperhall_living", "trading_living_day", "trading_living_night"):
                imgs.append((name, frames[0]))
    # ...and the Trading Post's merchant at his counter, part of its page at any setting (living_booth.py, TradingPostPanel.Booth.cs).
    for name, spec, frames in living_booth.specs(draw):
        style_fx[name] = spec
    # Fishing's spot scenes in living light (living_spots.py): one loop per Art/Underwater scene, played on the scene
    # layer in place of its still (SkillPanel.Living), and its blur.
    for name, look in living_spots.SCENES.items():
        frames = draw(living_spots.frames, look)
        style_fx["fishing_living_" + name] = {"loops": [("living_fishing_" + look, 0, 0, living_spots.FPS, frames)]}
        frames[0].filter(ImageFilter.GaussianBlur(BLUR)).save(os.path.join(dl_, "fishing_" + name + "_blur.png"))
    # Woodcutting's trees, each one's own place (living_trees.py; shown behind the node list while you chop it, SkillPanel):
    # a still (Art/TreeBackdrops) and, in living light, a loop played the same way; each with its blur.
    td, tdb = os.path.join(ART, "TreeBackdrops"), os.path.join(ART, "TreeBackdropBlur")
    os.makedirs(td, exist_ok=True)
    os.makedirs(tdb, exist_ok=True)
    for key in tree_scenes.TREE_IDS:
        frames = draw(living_trees.frames, key)
        style_fx["woodcutting_living_" + key] = {"loops": [("living_" + key, 0, 0, living_trees.FPS, frames)]}
        frames[0].filter(ImageFilter.GaussianBlur(BLUR)).save(os.path.join(dl_, "woodcutting_" + key + "_blur.png"))
        still = frames[living_trees.STILL]
        still.save(os.path.join(td, key + ".png"))
        still.filter(ImageFilter.GaussianBlur(BLUR)).save(os.path.join(tdb, key + ".png"))
        imgs.append((key, still))
    # Foraging's plants, each one's own place (living_forage.py; shown while you forage it), the same way as the trees: a
    # still (Art/ForageBackdrops) and, in living light, a loop; each with its blur.
    fd, fdb = os.path.join(ART, "ForageBackdrops"), os.path.join(ART, "ForageBackdropBlur")
    os.makedirs(fd, exist_ok=True)
    os.makedirs(fdb, exist_ok=True)
    plants, areas = {}, {}
    for node in living_forage.SCENES:
        plants[node] = frames = draw(living_forage.frames, node)
        style_fx["foraging_living_" + node] = {"loops": [("living_forage_" + node, 0, 0, living_forage.FPS, frames)]}
        frames[0].filter(ImageFilter.GaussianBlur(BLUR)).save(os.path.join(dl_, "foraging_" + node + "_blur.png"))
        still = frames[living_forage.STILL]
        still.save(os.path.join(fd, node + ".png"))
        still.filter(ImageFilter.GaussianBlur(BLUR)).save(os.path.join(fdb, node + ".png"))
        imgs.append((node, still))
    # Thieving's job scenes in living light (living_thieving.py): one loop per place, shared by its jobs, played the
    # same way while you work a job (Thieving has no still job scenes), and each job's blur.
    for job, place in living_thieving.SCENES.items():
        frames = draw(living_thieving.frames, place)
        style_fx["thieving_living_" + job] = {"loops": [("living_thieving_" + place, 0, 0, living_thieving.FPS, frames)]}
        frames[0].filter(ImageFilter.GaussianBlur(BLUR)).save(os.path.join(dl_, "thieving_" + job + "_blur.png"))
    quest_places(draw, style_fx, imgs)
    # Combat's areas in living light: the fight's backdrop (living_combat.py; "combat_bar_<area>": its loop and the light
    # on the fighters, CombatLight.cs) and the area behind the Combat page (living_areas.py; CombatBackdrop.cs), a loop
    # "combat_living_<area>" (tall "..._portrait") with a still for when the setting is off.
    cd = os.path.join(ART, "CombatBackdrops")
    os.makedirs(cd, exist_ok=True)
    for (area, (bar, tints)), (_, wide, tall) in zip(living_combat.build(), living_areas.build()):
        areas[area] = wide, tall
        style_fx["combat_bar_" + area] = {"loops": [("living_combat_bar_" + area, 0, 0, living_combat.FPS, bar)],
                                          "scene_w": bar[0].width, "scene_h": bar[0].height, "lights": tints}
        style_fx["combat_living_" + area] = {"loops": [("living_combat_" + area, 0, 0, living_areas.FPS, wide)]}
        style_fx["combat_living_" + area + "_portrait"] = {
            "loops": [("living_combat_" + area + "_tall", 0, 0, living_areas.FPS, tall)],
            "scene_w": tall[0].width, "scene_h": tall[0].height}
        wide[living_areas.STILL].save(os.path.join(cd, area + ".png"))
        tall[living_areas.STILL].save(os.path.join(cd, area + "_tall.png"))
        imgs.append(("combat " + area, wide[living_areas.STILL]))
    hunt_backdrops.add(style_fx, areas, plants, BLUR)
    for made, img in jobs.run([(divine_backdrops.fx, land, BLUR) for land in living_divining.LANDS]):  # Divination's five lands
        style_fx.update(made)
        imgs.append(img)
    # Sailing: layers of a voyage (Art/Voyage, voyage.py; SailingBackdrop.cs moves them), and the harbour as a still.
    img = voyage.build(BLUR, seas)
    img.save(os.path.join(d, "sailing.png"))
    imgs.append(("sailing", img))
    # Farming: a living farm in layers (Art/Farm, farm_backdrop.py; FarmBackdrop.cs moves them), and it by day as a still.
    img = farm_backdrop.still("day")
    img.save(os.path.join(d, "farming.png"))
    imgs.append(("farming", img))
    farm_backdrop.build(BLUR)  # and its blur, without the hens
    # Farming's plot strip (farm_strip.py; FarmScene.cs): its land per look as loops, the rest in Art/FarmStrip.
    style_fx.update(farm_strip.fx())
    farm_strip.build()
    style_fx.update(mine_strip.fx())  # Mining's work scene (MineStrip.cs): what moves in it; its stills go in Art/MineStrip
    # and each chore's place along it (WorkScene.cs), Woodcutting's (a forest per tree), Fishing's (a water per spot),
    # Foraging's (a place per plant), Thieving's (ten places its jobs share), Hunter's (a place per land), Divination's (a place per kind of wisp, and the hill of omens), Crafting's, Fletching's, Smithing's, Cooking's and Inscription's (a workshop each, one forge, one kitchen, one library, a job per look), Herblore's (six places its potions share), Construction's (one yard, a place per stage of the house), Sailing's (a sea, deck or quay per job), Devotion's (a shrine per god), Husbandry's (a place per pen, PenScene.cs), Arcana's (a place per well, a laboratory for alchemy) and the quest steps' that have one of their own
    for made in jobs.run([(pen_strip.fx,)] + [(m.fx, (one,)) for m, ids in (
            (farm_chores, farm_chores.PLACES), (wood_strip, wood_strip.TREES), (fish_strip, fish_strip.SPOTS),
            (forage_strip, forage_strip.PLANTS), (thief_strip, thief_strip.PLACES), (hunt_strip, hunt_strip.PLACES),
            (barn_strip, barn_strip.PLACES), (craft_strip, craft_strip.LOOKS), (fletch_strip, fletch_strip.LOOKS), (forge_strip, forge_strip.LOOKS), (build_strip, build_strip.PLACES), (cook_strip, cook_strip.LOOKS), (scribe_strip, scribe_strip.LOOKS), (sail_strip, sail_strip.SEAS), (brew_strip, brew_strip.PLACES), (arcana_strip, arcana_strip.PLACES), (shrine_strip, shrine_strip.PLACES), (quest_strip, quest_strip.STEPS), (divine_strip, divine_strip.PLACES)) for one in ids]):
        style_fx.update(made)
    menu_scene.build()  # The title screen (MenuScene.cs): what goes over each place (its view is taller), and what's in front
    jobs.run([(menu_hall.build, size) for size in menu_hall.SIZES])  # and the keep's hall, for who is resting or fighting (KeepHall.cs)
    menu_scene.tops(style_fx)
    style_fx["minestrip"]["tops"] = [menu_scene.mine_top(Image.open(os.path.join(ART, "MineStrip", "rock_copper.png")))]
    for step in quest_strip.MINED:  # rock dug under the open sky
        style_fx["minestrip_" + step]["tops"] = [menu_scene.open_top(step, Image.open(os.path.join(ART, "MineStrip", step + ".png")))]
    style_fx.update(menu_scene.fx())
    for made in jobs.run(city_gate.calls()):  # the launch screen's city gate (CityGate.cs)
        style_fx.update(made)
    for look in city_gate.LOOKS:
        sky = Image.fromarray(farm_strip.tall_sky(look), "RGB").convert("RGBA")
        imgs.append(("city gate " + look, city_gate.preview(look, False, sky.crop((240, 164, 720, 344)))))
    style_fx.update(first_day.fx(style_fx))  # First Day's scenes (TutorialScene.cs), cut from the strips above; also Art/FirstDay
    # Portrait: a simple tall scene per skill (backdrop_portrait.py), shown instead while the game is upright.
    pd, pdb = os.path.join(ART, "BackdropsPortrait"), os.path.join(ART, "BackdropPortraitBlur")
    os.makedirs(pd, exist_ok=True)
    os.makedirs(pdb, exist_ok=True)
    for sid, fn in portrait.SCENES.items():
        img = finish(fn(random.Random(sid)))
        img.save(os.path.join(pd, sid + ".png"))
        img.filter(ImageFilter.GaussianBlur(BLUR)).save(os.path.join(pdb, sid + ".png"))
    sail_tall.save(os.path.join(pd, "sailing.png"))  # Sailing's harbour, held still
    sail_tall.filter(ImageFilter.GaussianBlur(BLUR)).save(os.path.join(pdb, "sailing.png"))
    for sid in styles.STYLES:  # the abstract loops drawn tall: an empty still, played by its own BackdropFx ("_portrait")
        frames = draw(styles.frames, sid, True)
        tw, th = frames[0].size
        Image.new("RGBA", (tw, th), (0, 0, 0, 0)).save(os.path.join(pd, sid + ".png"))
        frames[0].filter(ImageFilter.GaussianBlur(BLUR)).save(os.path.join(pdb, sid + ".png"))
        style_fx[sid + "_portrait"] = {"scene_w": tw, "scene_h": th,
                                      "loops": [("style_" + sid + "_tall", 0, 0, styles.FPS, frames)]}
    # Inscription's, Cooking's and Crafting's windows every half hour, cut down to what changes, laid over the scene (SkillPanel,
    # WindowLight.cs).
    dl = os.path.join(ART, "BackdropLight")
    os.makedirs(dl, exist_ok=True)
    for old in os.listdir(dl):  # all generated: clear renamed ones
        os.remove(os.path.join(dl, old))
    for sid, scene in WINDOW_LIGHT.items():
        frames = [finish(scene(library.frame_hour(i), W, H)) for i in range(library.FRAMES)]
        overlays = library.light_overlays(frames)
        if sid in LIGHT_ONLY:
            overlays = [LIGHT_ONLY[sid](o) for o in overlays]
            still = Image.open(os.path.join(d, sid + ".png")).convert("RGBA")
            changed = overlays[0].getchannel("A").point(lambda v: 255 if v else 0)
            for o in overlays[1:]:
                changed = ImageChops.lighter(changed, o.getchannel("A").point(lambda v: 255 if v else 0))
            still.putalpha(ImageChops.multiply(still.getchannel("A"), ImageChops.invert(changed)))
            LIGHT_ONLY[sid](still).save(os.path.join(d, sid + ".png"))
        for i, img in enumerate(overlays):
            img.save(os.path.join(dl, "%s_%02d.png" % (sid, i)))
    workshop_cat.build()  # Crafting's cat (CraftingCat.cs walks it round the workshop)
    living_barn_cat.build()  # Husbandry's, in living light (BarnCat.cs walks it round the lofts)
    fx = dict(gathering.FX)
    fx["husbandry"] = barn.fx()  # the pens' animals, the cat and a swallow
    fx["inscription"] = {"books": library.BOOK_LANES}  # books flying across the library
    fx.update(style_fx)
    fx["smithing"] = {"scene_w": lava.W, "loops": lava.fx(), "embers": lava.EMBERS}  # the lava works moves
    backdrop_fx.build(fx)  # the twinkles and cart on the mine (Art/BackdropFx)
    dg = os.path.join(ART, "BackdropGlow")  # Devotion: the patron's statue, lit, pulsed over the temple (SkillPanel)
    os.makedirs(dg, exist_ok=True)
    for g, fn in devotion.GLOWS.items():
        fn().save(os.path.join(dg, "devotion_" + g + ".png"))
    pad, cols = 18, 4
    rows = (len(imgs) + cols - 1) // cols
    sheet = Image.new("RGBA", (pad + cols * (W * 2 + pad), 60 + rows * (H * 2 + 30)), hexc("#12100e"))
    dr = ImageDraw.Draw(sheet)
    dr.text((pad, 16), "Skill backdrops (at 2x)", font=font(22, True), fill=hexc("#d9ad55"))
    for i, (sid, img) in enumerate(imgs):
        x, y = pad + (i % cols) * (W * 2 + pad), 60 + (i // cols) * (H * 2 + 30)
        if img.width > W:  # a wide one (Smithing): its middle
            img = img.crop(((img.width - W) // 2, 0, (img.width + W) // 2, H))
        sheet.alpha_composite(img.resize((W * 2, H * 2), Image.NEAREST), (x, y))
        dr.text((x, y + H * 2 + 6), sid, font=font(13), fill=hexc("#a8977e"))
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "backdrops_sheet.png")
    sheet.save(path)
    print(path)
    path = os.path.join(OUT, "voyage_sheet.png")  # voyage.build
    print(path)
    path = os.path.join(OUT, "workshop_sheet.png")
    workshop.sheet().save(path)
    print(path)
    path = os.path.join(OUT, "farm_sheet.png")
    farm_backdrop.sheet().save(path)
    print(path)
