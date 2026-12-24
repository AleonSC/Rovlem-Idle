"""Subjects"""

from .look_weapons import ICONS as WEAPON_ICONS
from .item_icons import ITEM_ICONS
from .worn.icons import WORN_ICONS
from .beasts import beast
from .basics import bar, bones, coal, coins, feather, fishing_spot, log, nest, ore, player, shrimp, tree
from .rocks import ROCK_DRAW
from .shop_goods import GOODS
from .pottery import clay, cooking_dish, molten_glass, node_clay, node_sand, sand
from .icons import hint_arrow, icon_anvil, icon_axe, icon_bell, icon_chest, icon_crossed_swords, icon_fish, icon_heart, icon_pack, icon_pickaxe, icon_pot, icon_sword
from .pets import icon_book_check, icon_chart, icon_exchange, icon_medal, icon_paw, pet_beaver, pet_mole, pet_otter, pet_phoenix, pet_raccoon, pet_salamander, pet_wolf
from .shop import METALS, icon_armour, icon_calendar, icon_food, icon_gear, icon_graphs, icon_magnifier, icon_feedback, icon_palette, icon_queue, icon_shop, icon_trading_post, icon_trophy, icon_wiki
from .thieving import STEALTH_ITEMS, _banners, _crates, _gem_sign, _ivy, building, chest, crowbar, lockpick, tower, treasury, vault, _fruit_slice, _plate_fish, _small_cap, bread, gem, icon_mask, pet_ferret, plated, ring, stew
from .townsfolk import person
from .slayer import SUBJECTS as SLAYER
from .hidden import SUBJECTS as HIDDEN
from .gear import GEAR_METALS
from .late_monsters import fish, fish_spot, reaper
from .crafting import AMULET_GEM, GEMS, JEWEL_GEMS, JEWEL_METALS, TOTEM_GEM, TOTEM_WOOD, amulet, gem_ring, icon_spool, pet_magpie, totem, totem_id
from .survival import SURVIVAL_ICONS
from .ranged_magic import icon_bow, icon_fletching, icon_staff, pet_falcon, pet_owl, pet_porcupine, talent_accuracy, talent_crit, talent_evasion, talent_lifesteal, talent_loot, talent_maxhit, talent_speed, talent_xp, ABILITY_ICONS
from .devotion import GODS, INCENSE, PYRE_WOODS, RELICS, altar, ash, god, icon_censer, icon_pyre, incense, pet_ember, pyre, relic
from .herblore import POTIONS, apothecary_table, icon_mortar, pet_toad, potion, vial
from .arcana import SPELLS, arcane_lectern, icon_orb, pet_moth
from .philters import PHILTERS, philter
from .inscription import BARKS, GLYPHS, bark, bark_sheet, glyph, icon_inkwell, pet_octopus
from .foraging import berries, bowstring, bush, cliff_nests, flax, flax_plants, icon_forage, mushroom, mushroom_ring, pet_hedgehog, saplings, starbloom, sunfruit, tea, weeds, burnt_food
from .quest_lantern import drowned_lighthouse, ferry_landing, icon_quest, lantern_glyphs, lantern_warded, pet_wisp, quest_lantern_reeds, reeds_wade
from .quest_star import chart_rift, mine_starstone, quest_hollow_star, star_anchor, star_binding
from .hall import soul_icon, mark_icon, hunger_icon, hourglass_icon, ward_icon, hood_icon, pet_icon, frame_icon
from .quest_tear import quest_beyond_the_tear
from .quest_hen import follow_feathers, grubbs_tooth, hen_coop, henhouse, portrait, quest_hen_thief
from .training import TRAINING_ITEMS
from .style_armour import FABRICS, HIDES, cloth, cotton, hide, thread
from .sailing import DOCK_CHORES, boat, icon_wheel, pet_gull, workplace
from .cartography import TERRAINS, firmament_chip, flat_pebble, icon_map, pet_tortoise, raft, terrain
from .map_table import parchment, scouting_report, sea_chart, treasure_map
from . import hunter
from . import hunter_gear
from .butchery import MEAT_DISHES, RAW_MEAT
from .husbandry import ANIMALS, BARN_CHORES, RARE_ANIMALS, egg, golden_fleece, hay_rack, icon_husbandry, milk, pet_sheepdog, truffle, wool
from .construction import FURNITURE, MATERIALS, REPAIRS, RIBBONS, carpenters_bench, icon_construction, icon_home, pet_badger, ribbon
from .farming import CHORES, FARM_PLOTS, FRUIT_TREES, FRUITS, HERBS, SEEDS, fruit, herb_head, herb_item, planter_crop, sapling, tree_crop, tree_head, baked_potato, cabbage, cheese, compost, custard, icon_compost_bin, emberpepper, fish_pie, icon_watering_can, moonmelon, omelette, onion, pet_rabbit, plot_crop, potato, pumpkin, pumpkin_pie, truffle_pie, seed_pouch, soup, starbread, starwheat, wheat, wheelbarrow, wish_orb, smoke_ring


SUBJECTS = {
    # Items (one per ItemDef id)
    "log_normal": ("Items", log("#8a5a32", "#dcb47c")),
    "log_oak": ("Items", log("#6e4a2a", "#c99a5c")),
    "log_willow": ("Items", log("#7a7444", "#d6cc8a")),
    "log_maple": ("Items", log("#7a4a2a", "#e0b070")),
    "log_yew": ("Items", log("#5a3a28", "#c88a5a")),
    "log_ironwood": ("Items", log("#4f5560", "#a8aeb8")),
    "log_elderwood": ("Items", log("#4a3a5a", "#c8a8e0")),
    "bird_nest": ("Items", nest()),
    "wish_orb_1": ("Items", wish_orb(1)),
    "wish_orb_2": ("Items", wish_orb(2)),
    "wish_orb_3": ("Items", wish_orb(3)),
    "wish_orb_4": ("Items", wish_orb(4)),
    "wish_orb_5": ("Items", wish_orb(5)),
    "wish_orb_6": ("Items", wish_orb(6)),
    "wish_orb_7": ("Items", wish_orb(7)),
    "ore_copper": ("Items", ore("#6d6762", "#d27a3c")),
    "ore_tin": ("Items", ore("#6d6762", "#cfd6de")),
    "ore_iron": ("Items", ore("#6d6762", "#a8563c")),
    "coal": ("Items", coal()),
    "clay": ("Items", clay()),
    "sand": ("Items", sand()),
    "cooking_dish": ("Items", cooking_dish()),
    "molten_glass": ("Items", molten_glass()),
    "rock_clay": ("Nodes", node_clay),
    "rock_sand": ("Nodes", node_sand),
    "bar_copper": ("Items", bar("#d06a3c")),
    "bar_bronze": ("Items", bar("#c98a3d")),
    "bar_iron": ("Items", bar("#9aa0a8")),
    "bar_steel": ("Items", bar("#7f97b4")),
    "ore_silver": ("Items", ore("#6d6762", "#d4dae2")),
    "ore_gold": ("Items", ore("#6d6762", "#f0c848")),
    "bar_silver": ("Items", bar("#c4ccd6")),
    "bar_gold": ("Items", bar("#d9a830")),
    "ore_titanium": ("Items", ore("#5e5a58", "#e4e0d8")),
    "ore_duskite": ("Items", ore("#4f4a55", "#8a68c0")),
    "ore_starsteel": ("Items", ore("#3f4650", "#7fe3e0")),
    "ore_skyshard": ("Items", ore("#353e52", "#3f9fd8")),
    "ore_aurorite": ("Items", ore("#3d4a48", "#8ff0b0")),
    "bar_titanium": ("Items", bar("#b8b2a6")),
    "bar_duskite": ("Items", bar("#6e52a0")),
    "bar_starsteel": ("Items", bar("#5cc8cc")),
    "bar_starforged": ("Items", bar("#3f9fd8")),
    "bar_aurorite": ("Items", bar("#6fd89a")),
    "ore_astralite": ("Items", ore("#1e2032", "#c9c4ff")),
    "bar_astralite": ("Items", bar("#3a3a78")),
    "raw_shrimp": ("Items", shrimp("#d9a39a")),
    "shrimp": ("Items", shrimp("#ee7a45")),
    "feather": ("Items", feather()),
    "bones": ("Items", bones()),
    "coins": ("Items", coins()),
    # Gathering nodes (processing nodes use their output item's sprite)
    "tree_normal": ("Nodes", tree("#5f9a43")),
    "tree_oak": ("Nodes", tree("#4a7d34", shape="oak")),
    "tree_willow": ("Nodes", tree("#9aab4a", trunk="#6a5a36", shape="willow")),
    "tree_maple": ("Nodes", tree("#d0692e", trunk="#6b4426")),
    "tree_yew": ("Nodes", tree("#2f5a3a", trunk="#5a3a28", shape="pine")),
    "tree_ironwood": ("Nodes", tree("#5f7f8a", trunk="#4f5560", shape="oak")),
    "tree_elderwood": ("Nodes", tree("#9a72c4", trunk="#4a3a5a", shape="willow")),
    **{rock_id: ("Nodes", draw) for rock_id, draw in ROCK_DRAW.items()},  # rocks.py: ore as it sits in stone
    "spot_shrimp": ("Nodes", fishing_spot()),
    # Monsters and the player
    "straw_dummy": ("Monsters", beast("straw_dummy")),
    "wooden_dummy": ("Monsters", beast("wooden_dummy")),
    "armoured_dummy": ("Monsters", beast("armoured_dummy")),
    "chicken": ("Monsters", beast("chicken")),
    "field_cow": ("Monsters", beast("field_cow")),
    "goblin": ("Monsters", beast("goblin")),
    "player": ("Characters", player()),
    "reaper": ("Characters", reaper()),
    # Skill and menu icons
    "woodcutting": ("Skills", icon_axe()),
    "mining": ("Skills", icon_pickaxe()),
    "fishing": ("Skills", icon_fish()),
    "smithing": ("Skills", icon_anvil()),
    "cooking": ("Skills", icon_pot()),
    "melee": ("Skills", icon_sword()),
    "hitpoints": ("Skills", icon_heart()),
    "bank": ("Skills", icon_chest()),
    "combat": ("Skills", icon_crossed_swords()),
    "pets": ("Skills", icon_paw()),
    "completion": ("Skills", icon_book_check()),
    "statistics": ("Skills", icon_chart()),
    "proficiency": ("Skills", icon_medal()),  # the two proficiency achievements
    "shop": ("Skills", icon_shop()),
    "exchange": ("Skills", icon_exchange()),
    "trading": ("Skills", icon_trading_post()),  # the sidebar's Trading Post entry
    "queue": ("Skills", icon_queue()),
    "achievements": ("Skills", icon_trophy()),
    "settings": ("Skills", icon_gear()),
    "daily": ("Skills", icon_calendar()),
    "graphs": ("Skills", icon_graphs()),
    "food": ("Skills", icon_food()),
    "gear": ("Skills", icon_armour()),
    "magnifier": ("Skills", icon_magnifier()),
    "feedback": ("Skills", icon_feedback()),
    "bread": ("Items", bread()),
    **{g: ("Items", gem(col)) for g, col in GEMS.items()},
    "gold_ring": ("Items", ring()),
    "npc_farmer": ("Nodes", person("farmer")),
    "npc_fisherman": ("Nodes", person("fisherman")),
    "npc_guard": ("Nodes", person("guard")),
    "npc_merchant": ("Nodes", person("merchant")),
    "npc_noble": ("Nodes", person("noble")),
    "npc_knight": ("Nodes", person("knight")),
    "npc_archmage": ("Nodes", person("archmage")),
    "npc_treasurer": ("Nodes", person("treasurer")),
    "npc_courier": ("Nodes", person("courier")),
    "npc_banker": ("Nodes", person("banker")),
    "chest_farmhouse": ("Nodes", chest("#9a6a3a", "#6a5a4a", lock="#8a7a6a")),
    "chest_tackle_box": ("Nodes", chest("#4a7a6a", "#c58a45", lock="#c58a45")),
    "chest_guardhouse": ("Nodes", chest("#6b4426", "#9aa0a8", lock="#9aa0a8")),
    "chest_strongbox": ("Nodes", chest("#5a4a3a", "#2e3036", lock="#c9d6e4")),
    "chest_noble_coffer": ("Nodes", chest("#8a2f3a", "#e2b23f", gold="#efe3cc")),
    "chest_footlocker": ("Nodes", chest("#3f4a5a", "#c9ced6", lock="#8a68c0")),
    "chest_royal_strongbox": ("Nodes", chest("#5a2a6a", "#e2b23f", gold="#e2b23f", lock="#7fe3e0")),
    "breakin_townhouse": ("Nodes", building("#c8b49a", "#8a3a2a")),
    "breakin_warehouse": ("Nodes", building("#8a6a4a", "#5a5a62", door="#3a2a1a", extra=_crates)),
    "breakin_jeweller": ("Nodes", building("#d8cbb8", "#2f4a6a", windows=3, extra=_gem_sign)),
    "breakin_barracks": ("Nodes", building("#8a8494", "#4a4450", windows=3, extra=_banners)),
    "breakin_estate": ("Nodes", building("#e6dcc8", "#3a5a4a", windows=3, extra=_ivy)),
    "heist_bank_vault": ("Nodes", vault()),
    "heist_wizard_tower": ("Nodes", tower()),
    "heist_royal_treasury": ("Nodes", treasury()),
    **{("lockpicks" if m == "bronze" else "lockpick_" + m): ("Items", lockpick(METALS[m])) for m in ("bronze", "iron", "steel", "duskite", "starsteel")},
    "lockpick_copper": ("Items", lockpick("#d06a3c")),
    "crowbar": ("Items", crowbar()),
    **{k: ("Items", f()) for k, f in STEALTH_ITEMS.items()},
    "thieving": ("Skills", icon_mask()),
    "pet_thieving": ("Pets", pet_ferret()),
    "wiki": ("Skills", icon_wiki()),
    "appearance": ("Skills", icon_palette()),
    **GOODS,  # the Shop's Skills shelves: tools, upgrades, crew, skilling outfits and gloves (shop_goods.py)
    # Pets (one per skill, id pet_<skill>)
    "pet_woodcutting": ("Pets", pet_beaver()),
    "pet_mining": ("Pets", pet_mole()),
    "pet_fishing": ("Pets", pet_otter()),
    "pet_smithing": ("Pets", pet_salamander()),
    "pet_cooking": ("Pets", pet_raccoon()),
    "pet_melee": ("Pets", pet_wolf()),
    "pet_hitpoints": ("Pets", pet_phoenix()),
    **ITEM_ICONS,  # weapons, armour and other gear (item_icons/)
    **WORN_ICONS,  # the sets not redrawn yet
    # Training supplies (the shop's rations and training glyph)
    **{k: ("Items", v) for k, v in TRAINING_ITEMS.items()},
    "bandit": ("Monsters", beast("bandit")),
    "wild_ox": ("Monsters", beast("wild_ox")),
    "skeleton": ("Monsters", beast("skeleton")),
    "barrow_viper": ("Monsters", beast("barrow_viper")),
    "troll": ("Monsters", beast("troll")),
    "giant_spider": ("Monsters", beast("giant_spider")),
    "wyvern": ("Monsters", beast("wyvern")),
    "snow_wolf": ("Monsters", beast("snow_wolf")),
    "harpy": ("Monsters", beast("harpy")),
    "gem_moth": ("Monsters", beast("gem_moth")),
    "will_o_wisp": ("Monsters", beast("will_o_wisp")),
    "phoenix": ("Monsters", beast("phoenix")),
    # Fish (raw and cooked), their fishing spots, late monsters and their rare gear
    "raw_trout": ("Items", fish("#8a9a6a", "#e8d8b8", "#6a7a4a", spots="#3a3a2a")),
    "trout": ("Items", fish("#8a9a6a", "#e8d8b8", "#6a7a4a", cooked=True, spots="#3a3a2a")),
    "spot_trout": ("Nodes", fish_spot("#4a8a9a", "#8a9a6a")),
    "raw_salmon": ("Items", fish("#b8c0c8", "#f08a6a", "#8a929a", spots=None)),
    "salmon": ("Items", fish("#b8c0c8", "#f08a6a", "#8a929a", cooked=True, spots=None)),
    "spot_salmon": ("Nodes", fish_spot("#3f7fa6", "#b8c0c8")),
    "raw_pike": ("Items", fish("#5a7a3a", "#d8e0a8", "#8a6a2a", spots="#c8d890")),
    "pike": ("Items", fish("#5a7a3a", "#d8e0a8", "#8a6a2a", cooked=True, spots="#c8d890")),
    "spot_pike": ("Nodes", fish_spot("#3a6a4a", "#5a7a3a")),
    # Cartography's links (ContentDb.CartographyLinks): the Map table's parchment and maps, and the charted-land nodes
    "parchment": ("Items", parchment()),
    "inscribe_parchment": ("Nodes", parchment()),
    "treasure_map": ("Items", treasure_map()),
    "scouting_report": ("Items", scouting_report()),
    "sea_chart": ("Items", sea_chart()),
    "draw_treasure_map": ("Nodes", treasure_map()),
    "draw_scouting_report": ("Nodes", scouting_report()),
    "draw_sea_chart": ("Nodes", sea_chart()),
    "spot_mirror_deeps": ("Nodes", fish_spot("#24506a", "#5a7a3a")),
    "tree_royal_oak": ("Nodes", tree("#3f7a2a", trunk="#5a3a20", shape="oak", sparkle="#f0d060")),
    "tree_old_growth_yew": ("Nodes", tree("#1f4a2e", trunk="#4a2e20", shape="pine", marks="#2e1c12")),
    "marsh_herb_beds": ("Nodes", bush("#b08ad8", leaf="#3f6a4a")),
    "raw_sea_bass": ("Items", fish("#6a7a8a", "#e0e6ea", "#3a4a5a", stripes="#4a5866")),
    "sea_bass": ("Items", fish("#6a7a8a", "#e0e6ea", "#3a4a5a", cooked=True, stripes="#4a5866")),
    "spot_sea_bass": ("Nodes", fish_spot("#2f5f86", "#6a7a8a")),
    "raw_catfish": ("Items", fish("#5a4a3a", "#c8b898", "#3a2e24", spots="#7a6a52")),
    "catfish": ("Items", fish("#5a4a3a", "#c8b898", "#3a2e24", cooked=True, spots="#7a6a52")),
    "spot_catfish": ("Nodes", fish_spot("#3a5a5a", "#5a4a3a")),
    "raw_glimmerfin": ("Items", fish("#4fb0c8", "#d8f4fa", "#e0c04a", spots="#fff6c0")),
    "glimmerfin": ("Items", fish("#4fb0c8", "#d8f4fa", "#e0c04a", cooked=True, spots="#fff6c0")),
    "spot_glimmerfin": ("Nodes", fish_spot("#2f8a9a", "#4fb0c8")),
    "raw_moonray": ("Items", fish("#5a5a8a", "#c8c8e8", "#8a8ac8", spots="#eaeaff")),
    "moonray": ("Items", fish("#5a5a8a", "#c8c8e8", "#8a8ac8", cooked=True, spots="#eaeaff")),
    "fish_stew": ("Items", stew()),
    "glazed_moonray": ("Items", plated([_plate_fish("#4a4a6e", "#f0a838"), _fruit_slice(0.80, 0.72)])),
    "starfeast": ("Items", plated([_plate_fish("#4a4a6e", "#f0a838", x0=0.10, x1=0.62, y=0.52), _small_cap(0.76, 0.58),
                                   _fruit_slice(0.26, 0.74, 0.06), _fruit_slice(0.44, 0.76, 0.06)],
                                  plate="#e8d8a0", sparkle="#fff6c0")),
    "spot_moonray": ("Nodes", fish_spot("#2a3f6a", "#5a5a8a")),
    "raw_perch": ("Items", fish("#7a9a3a", "#e8e0a0", "#e0702a", stripes="#2f3f1a")),
    "perch": ("Items", fish("#7a9a3a", "#e8e0a0", "#e0702a", cooked=True, stripes="#2f3f1a")),
    "spot_perch": ("Nodes", fish_spot("#3f7a5a", "#7a9a3a")),
    "raw_mackerel": ("Items", fish("#3a7a9a", "#eef2f4", "#5a6a7a", stripes="#1a2a3a")),
    "mackerel": ("Items", fish("#3a7a9a", "#eef2f4", "#5a6a7a", cooked=True, stripes="#1a2a3a")),
    "spot_mackerel": ("Nodes", fish_spot("#2a5f8a", "#3a7a9a")),
    "raw_sturgeon": ("Items", fish("#6a6458", "#d8d0c0", "#4a463e", spots="#c8c0a8")),
    "sturgeon": ("Items", fish("#6a6458", "#d8d0c0", "#4a463e", cooked=True, spots="#c8c0a8")),
    "raw_anglerfish": ("Items", fish("#2f4a3a", "#9ab8a0", "#1f3028", spots="#b8ff9a")),
    "anglerfish": ("Items", fish("#2f4a3a", "#9ab8a0", "#1f3028", cooked=True, spots="#b8ff9a")),
    "spot_sturgeon_falls": ("Nodes", fish_spot("#4a8ab0", "#6a6458", foam="#f0faff")),
    "spot_anglerfish": ("Nodes", fish_spot("#14233a", "#2f4a3a", foam="#b8ff9a")),
    "spot_leviathan_pool": ("Nodes", fish_spot("#2a1a4a", "#2f4a3a", foam="#e0c0ff")),
    "spot_sturgeon": ("Nodes", fish_spot("#355a6a", "#6a6458")),
    "stone_golem": ("Monsters", beast("stone_golem")),
    "wraith": ("Monsters", beast("wraith")),
    "frost_giant": ("Monsters", beast("frost_giant")),
    "elder_drake": ("Monsters", beast("elder_drake")),
    "rift_stalker": ("Monsters", beast("rift_stalker")),
    "astral_titan": ("Monsters", beast("astral_titan")),
    "cave_hound": ("Monsters", beast("cave_hound")),
    "troll_digger": ("Monsters", beast("troll_digger")),
    "old_mossback": ("Monsters", beast("old_mossback")),
    # The Astral Rift's rare jewellery (worn at 90)
    "rift_ring": ("Items", gem_ring("#7ff0e0", "#7a4ad8")),
    "titan_heart": ("Items", amulet("#4a5490", "#f0a040")),
    # Crafting: skill icon, pet, knife tools, totems, amulets and the ring
    "crafting": ("Skills", icon_spool()),
    "pet_crafting": ("Pets", pet_magpie()),
    **{totem_id(w, bone): ("Items", totem(col, bone, TOTEM_GEM[w])) for w, col in TOTEM_WOOD.items() for bone in (False, True)},
    **{"%s_amulet" % m: ("Items", amulet(GEAR_METALS[m], GEMS[AMULET_GEM[m]])) for m in AMULET_GEM},
    **{g + "_ring": ("Items", gem_ring(col)) for g, col in GEMS.items()},
    **{"%s_%s_band" % (m, g): ("Items", gem_ring(GEMS[g], col)) for m, col in JEWEL_METALS.items() for g in JEWEL_GEMS},
    **{"%s_%s_pendant" % (m, g): ("Items", amulet(col, GEMS[g])) for m, col in JEWEL_METALS.items() for g in JEWEL_GEMS},
    # Inscription: bark trees and bark, glyphs, skill icon, pet, stylus tools
    "tree_birch": ("Nodes", tree("#8fc45a", trunk="#ece6da", marks="#2a2622")),
    "tree_silverbark": ("Nodes", tree("#a8c8e0", trunk="#c8d0dc", shape="oak", sparkle="#f2f8ff")),
    **{"bark_" + b: ("Items", bark(*v)) for b, v in BARKS.items()},
    "bark_inscription": ("Items", bark_sheet()),
    **{"glyph_" + g: ("Items", glyph(g)) for g in GLYPHS},
    "inscription": ("Skills", icon_inkwell()),
    "pet_inscription": ("Pets", pet_octopus()),
    # Devotion (ContentDb.DevotionSkill): pyres (node art), ash, the gods' portraits and relics, the altar, censers, icon, pet
    **{"pyre_" + w: ("Nodes", pyre(w)) for w in PYRE_WOODS},
    "ash": ("Items", ash()),
    **{i: ("Items", incense(i)) for i in INCENSE},
    **{r: ("Items", relic(r)) for r in RELICS},
    **{"god_" + g: ("Gods", god(g)) for g in GODS},
    "altar": ("Items", altar()),
    "devotion": ("Skills", icon_pyre()),
    "icon_censer": ("Ui", icon_censer()),  # the Censer window's button on Devotion's scene
    "icon_bell": ("Ui", icon_bell()),  # Notifications: the Settings tab and the first-launch question
    "pet_devotion": ("Pets", pet_ember()),
    # Herblore (ContentDb.HerbloreSkill): potions, the vial, the apothecary table, pestles, icon, pet
    **{p: ("Items", potion(p)) for p in POTIONS},
    "vial": ("Items", vial()),
    "apothecary_table": ("Items", apothecary_table()),
    "herblore": ("Skills", icon_mortar()),
    "pet_herblore": ("Pets", pet_toad()),
    # Arcana (ContentDb.ArcanaSkill): the wells' spells (node art), the Arcane Lectern, wands, icon, pet
    **{n: ("Nodes", fn()) for n, fn in SPELLS.items()},
    **{p: ("Items", philter(p)) for p in PHILTERS},
    "arcane_lectern": ("Items", arcane_lectern()),
    "arcana": ("Skills", icon_orb()),
    "pet_arcana": ("Pets", pet_moth()),
    # Fletching: skill icon, pet, whittling knife tools (its arrows are with the bows below)
    "fletching": ("Skills", icon_fletching()),
    "pet_fletching": ("Pets", pet_porcupine()),
    # Ranged and Magic: skill icons, pets, a bow and a staff per wood, and one icon per skill-tree effect
    "ranged": ("Skills", icon_bow()),
    "magic": ("Skills", icon_staff()),
    "pet_ranged": ("Pets", pet_falcon()),
    "pet_magic": ("Pets", pet_owl()),
    # Tier 0 weapons (Training Yard drops, no ammo)
    # The Astral Bow and Staff: elderwood set with astralite (worn at 95)
    **{name: ("Talents", fn()) for name, fn in (
        ("accuracy", talent_accuracy), ("maxhit", talent_maxhit), ("evasion", talent_evasion), ("speed", talent_speed),
        ("crit", talent_crit), ("lifesteal", talent_lifesteal), ("loot", talent_loot), ("xp", talent_xp))},
    **{name: ("Talents", fn()) for name, fn in SURVIVAL_ICONS.items()},  # Hitpoints' Survival tree
    **{name: ("Abilities", fn()) for name, fn in ABILITY_ICONS.items()},
    # Foraging: plants, their produce, the bowstring, skill icon, pet and sickle tools
    "flax": ("Items", flax()),
    "bowstring": ("Items", bowstring()),
    "wild_berries": ("Items", berries()),
    "mushroom": ("Items", mushroom()),
    "weeds": ("Items", weeds()),
    "burnt_food": ("Items", burnt_food()),
    "compost": ("Items", compost()),
    "smoke_ring": ("Items", smoke_ring()),
    "icon_compost_bin": ("Ui", icon_compost_bin()),
    "hint_arrow": ("Ui", hint_arrow()),  # points at a button to teach it (SlotButton.SetHint: the tea button)
    "icon_tea": ("Ui", tea("#a8642a", garnish="#4f8a3a")),  # the Tea window's button on theft skills' scenes
    "icon_pack": ("Ui", icon_pack()),  # Combat: the button that shows and hides the loadout bar
    **{name: ("Ui", fn) for name, fn in WEAPON_ICONS.items()},  # Appearance -> Weapon picker  # the compost strip on Farming's field
    "sunfruit": ("Items", sunfruit()),
    "glowcap": ("Items", mushroom(cap="#3a5aa8", stalk="#c8d8f0", glow="#7fe3e0")),
    "starbloom": ("Items", starbloom()),
    # Teas (Cooking): restore Stature while thieving.
    "nettle_tea": ("Items", tea("#7a9a3a", garnish="#4f8a3a")),
    "berry_tea": ("Items", tea("#b0344f", garnish="#7a2a8a")),
    "mushroom_brew": ("Items", tea("#7a5a3a", vessel="mug", body="#9aa0a6")),
    "sunfruit_tea": ("Items", tea("#f0a030", garnish="#3f7a3a")),
    "glowcap_brew": ("Items", tea("#4fc8d0", vessel="mug", body="#3a5aa8", glow="#7fe3e0")),
    "starbloom_tonic": ("Items", tea("#c8c0ff", vessel="vial", body="#d8e8f0", glow="#fff0c4")),
    "mint_tea": ("Items", tea("#8ad07a", garnish="#5fc06a")),
    "sage_tea": ("Items", tea("#a8b07a", vessel="mug", body="#b8805a", garnish="#8aa88a")),
    "thyme_tea": ("Items", tea("#c0a050", garnish="#6a9a4a")),
    "lavender_tea": ("Items", tea("#b89ae0", body="#f0ecf8", garnish="#9a6ad8")),
    "moonleaf_tonic": ("Items", tea("#c8e0ff", vessel="vial", body="#e0ecf8", glow="#eef6ff")),
    "sunfruit_bush": ("Nodes", bush("#f0a030", leaf="#3f7a3a")),
    "cliffside_nests": ("Nodes", cliff_nests()),
    "glowcap_hollow": ("Nodes", mushroom_ring(cap="#3a5aa8", moss="#2f4a3a", glow="#7fe3e0")),
    "silverbark_thicket": ("Nodes", saplings()),
    "starbloom_glade": ("Nodes", flax_plants(rows=2, flowers="#e8e4ff", stem="#4f8a4a", soil="#3a3050", glow="#c8c0ff")),
    "flax_patch": ("Nodes", flax_plants()),
    "berry_bush": ("Nodes", bush("#c2384a")),
    "nesting_hedge": ("Nodes", bush(None, leaf="#3f6b3a", feathers=True)),
    "mushroom_ring": ("Nodes", mushroom_ring()),
    "flax_field": ("Nodes", flax_plants(rows=2)),
    "foraging": ("Skills", icon_forage()),
    "pet_foraging": ("Pets", pet_hedgehog()),
    # Quests: the Questing skill icon and pet, each quest's icon, NPC portraits, quest nodes, bosses and rewards
    "questing": ("Skills", icon_quest()),
    "pet_questing": ("Pets", pet_wisp()),
    "lantern_in_the_reeds": ("Quests", quest_lantern_reeds()),
    "npc_maren": ("Quests", portrait("#d9a878", "#6a4a2a", "#3f5a6a", scarf="#a8413a")),
    "npc_tobin": ("Quests", portrait("#e0b48e", "#8a5a2a", "#5f7a3a", cap="#4a5a3a")),
    "npc_lamplighter": ("Quests", portrait("#a8c4b0", "#3a4a48", "#2f4a48", hat="#1f2f2e", glow="#9fe870", beard=True)),
    "quest_wade_reeds": ("Nodes", reeds_wade()),
    "quest_read_glyphs": ("Nodes", lantern_glyphs()),
    "quest_ward_lantern": ("Nodes", lantern_warded()),
    "quest_slip_past": ("Nodes", drowned_lighthouse()),
    "drowned_lamplighter": ("Monsters", beast("drowned_lamplighter")),
    "spot_ferry_landing": ("Nodes", ferry_landing()),
    "hen_thief": ("Quests", quest_hen_thief()),
    "npc_odda": ("Quests", portrait("#e8b890", "#b8b0a0", "#7a6a3a", scarf="#5a7a9a")),
    "npc_grubb": ("Quests", portrait("#7aae48", "#3f5a2a", "#6a4a2a", glow="#f2d23c")),
    # The tutorial's Foreman Hale: weathered, grey-bearded, a leather cap and a work coat.
    "npc_hale": ("Quests", portrait("#d8a47c", "#8a8278", "#7a5a34", cap="#5a4028", beard=True)),
    "quest_follow_feathers": ("Nodes", follow_feathers()),
    "quest_stake_out": ("Nodes", hen_coop()),
    "grubb": ("Monsters", beast("grubb")),
    "grubbs_tooth": ("Items", grubbs_tooth()),
    "henhouse": ("Nodes", henhouse()),
    "the_hollow_star": ("Quests", quest_hollow_star()),
    "npc_seren": ("Quests", portrait("#c48e64", "#d8d4e0", "#2a2a5a", hat="#1e2240", glow="#7ff0e0")),
    "npc_hollow_star": ("Quests", beast("hollow_star")),
    "quest_chart_rift": ("Nodes", chart_rift()),
    "quest_mine_starstone": ("Nodes", mine_starstone()),
    "quest_star_binding": ("Nodes", star_binding()),
    "quest_forge_anchor": ("Nodes", star_anchor()),
    "hollow_star": ("Monsters", beast("hollow_star")),
    "beyond_the_tear": ("Quests", quest_beyond_the_tear()),
    "npc_reaper": ("Quests", reaper()),
    "threshold_titan": ("Monsters", beast("threshold_titan")),
    # The Reaper's Hall: souls and each offer's icon (Art/Hall/<offer id>); the scythe and the shade are an item and a pet too.
    "soul": ("Hall", soul_icon()),
    "hall": ("Skills", soul_icon()),  # the sidebar's Reaper's Hall entry
    "mark_for_death": ("Hall", mark_icon()),
    "reapers_hunger": ("Hall", hunger_icon()),
    "borrowed_time": ("Hall", hourglass_icon()),
    "soul_ward": ("Hall", ward_icon()),
    "gravecloth_hood": ("Hall", hood_icon()),
    "frame_grave": ("Hall", frame_icon()),
    "pet_lantern_shade": (("Pets", "Hall"), pet_icon()),
    "cotton_bush": ("Nodes", bush("#f4f0e8", leaf="#5f7a3a")),
    "cotton": ("Items", cotton()),
    # Style armour: hides, thread and leather (Ranged), cloth and robes (Magic)
    "thread": ("Items", thread()),
    "cloth": ("Items", cloth()),
    **{f: ("Items", draw()) for f, draw in FABRICS.items()},
    **{h: ("Items", hide(*v)) for h, v in HIDES.items()},
    # Sailing: voyages (other people's boats, your skiff, your ship), the boats Crafting builds, icon, pet, compasses
    "crew_ferry": ("Nodes", boat("ferry", hull="#6b4a2e", water="#2f6f9a")),
    "crew_fishing_boat": ("Nodes", boat("fishing", hull="#4a6a7a", cloth="#d9c8a0", water="#2f6f9a")),
    "crew_merchant_ship": ("Nodes", boat("merchant", hull="#7a3a2a", cloth="#efe8da", water="#2a6390")),
    "sail_coastal_run": ("Nodes", boat("skiff", water="#3a7fa0", extra="rocks")),
    "sail_island_hop": ("Nodes", boat("skiff", water="#2f9aa8", extra="island")),
    "sail_river_trade": ("Nodes", boat("skiff", water="#4a7a6a", extra="reeds")),
    "sail_chart_waters": ("Nodes", boat("skiff", water="#2a6390", extra="buoy")),
    "sail_trade_route": ("Nodes", boat("ship", hull="#7a5130", water="#2a6390")),
    "sail_far_isles": ("Nodes", boat("ship", hull="#6b4426", cloth="#f4ead2", water="#2f9aa8", extra="island")),
    "sail_edge_of_map": ("Nodes", boat("ship", hull="#3e3a44", cloth="#c8c0b0", water="#1f3a52", extra="storm")),
    "sail_firmament": ("Nodes", boat("ship", hull="#2e3a54", cloth="#dfe8f2", water="#16324c", extra="firmament")),
    **{w: ("Items", workplace(w)) for w in ("logging_camp", "mine_cart", "rowboat", "foragers_basket",
                                               "bellows", "iron_stove", "tool_chest", "scribes_desk", "fletchers_bench", "hunting_blind")},
    **hunter.SUBJECTS,
    **hunter_gear.SUBJECTS,
    "skiff": ("Items", boat("skiff", water=None)),
    "ship": ("Items", boat("ship", water=None)),
    "sailing": ("Skills", icon_wheel()),
    # Farming (ContentDb.Farming): crops, the plots in their ripe stage (their growth stages are in anim.py), dishes
    "potato": ("Items", potato()),
    "onion": ("Items", onion()),
    "cabbage": ("Items", cabbage()),
    "wheat": ("Items", wheat()),
    "pumpkin": ("Items", pumpkin()),
    "moonmelon": ("Items", moonmelon()),
    "emberpepper": ("Items", emberpepper()),
    "starwheat": ("Items", starwheat()),
    **{sid: ("Items", seed_pouch(crop(), sd)) for sid, (crop, sd) in SEEDS.items()},
    "baked_potato": ("Items", baked_potato()),
    "vegetable_soup": ("Items", soup("#c8a050", ((0.32, 0.49, 0.05, "#e6d4a0"), (0.50, 0.47, 0.045, "#c8743a"), (0.66, 0.50, 0.05, "#8cc05a")))),
    "pumpkin_pie": ("Items", pumpkin_pie()),
    "ember_stew": ("Items", soup("#b8402a", ((0.32, 0.49, 0.05, "#e6d4a0"), (0.50, 0.47, 0.045, "#ff9a3a"), (0.66, 0.50, 0.05, "#d83a26")))),
    "starbread": ("Items", starbread()),
    "omelette": ("Items", omelette()),
    "custard": ("Items", custard()),
    "cheese": ("Items", cheese()),
    "fish_pie": ("Items", fish_pie()),
    "truffle_pie": ("Items", truffle_pie()),
    "wheelbarrow": ("Items", wheelbarrow()),
    **{n: ("Nodes", plot_crop(h, 3)) for n, h in FARM_PLOTS.items()},
    # a farmhand's chores
    **{n: ("Nodes", fn()) for n, (fn, _) in CHORES.items()},
    **{n: ("Nodes", fn()) for n, (fn, _) in DOCK_CHORES.items()},
    # herb planters: the herbs, their seeds (a pouch with the herb on it), the planter ripe
    **{h: ("Items", herb_item(h)) for h in HERBS},
    **{h + "_seed": ("Items", seed_pouch(herb_item(h), HERBS[h][3])) for h in HERBS},
    **{h + "_planter": ("Nodes", planter_crop(herb_head(h), 3)) for h in HERBS},
    # fruit trees: the fruit, the sapling, the tree in fruit
    **{f: ("Items", fruit(col, shape)) for f, (col, shape) in FRUITS.items()},
    **{FRUIT_TREES[t][0] + "_sapling": ("Items", sapling(FRUIT_TREES[t][1])) for t in FRUIT_TREES},
    **{t: ("Nodes", tree_crop(tree_head(leaf, col, shape), 3)) for t, (_, leaf, col, shape) in FRUIT_TREES.items()},
    "farming": ("Skills", icon_watering_can()),
    "pet_farming": ("Pets", pet_rabbit()),
    # Husbandry: each animal (the item bought and the node kept in a pen), its produce, the barn chores, icon, pet, pitchforks
    **{a: (("Items", "Nodes"), fn()) for a, (fn, _) in ANIMALS.items()},
    **{a: (("Items", "Nodes"), fn()) for a, (fn, _) in RARE_ANIMALS.items()},
    **{n: ("Nodes", fn()) for n, (fn, _) in BARN_CHORES.items()},
    "egg": ("Items", egg()),
    "wool": ("Items", wool()),
    "milk": ("Items", milk()),
    "truffle": ("Items", truffle()),
    "golden_fleece": ("Items", golden_fleece()),
    "hay_rack": ("Items", hay_rack()),
    "husbandry": ("Skills", icon_husbandry()),
    "pet_husbandry": ("Pets", pet_sheepdog()),
    # Butchery (Cooking): butcher_<animal> shows the animal; the raw meat and the dishes cooked from it
    **{"butcher_" + a: ("Nodes", fn()) for a, (fn, _) in ANIMALS.items()},
    **{m: ("Items", fn) for m, fn in RAW_MEAT.items()},
    **{d: ("Items", fn) for d, fn in MEAT_DISHES.items()},
    # Cartography: a survey node per terrain, icon, pet, spyglasses and the raft (Surveyor's workplace)
    **{n: ("Nodes", terrain(n)) for n in TERRAINS},
    "flat_pebble": ("Items", flat_pebble()),
    "firmament_chip": ("Items", firmament_chip()),
    "cartography": ("Skills", icon_map()),
    "pet_cartography": ("Pets", pet_tortoise()),
    "raft": ("Items", raft()),
    "pet_sailing": ("Pets", pet_gull()),
    # Construction (ContentDb.Construction.cs): materials, side-on furniture (also the house's room art), ribbons,
    # the bench, icon, pet, saws; and the top-bar Home button
    **{k: ("Items", fn) for k, fn in MATERIALS.items()},
    **{k: ("Items", fn()) for k, fn in FURNITURE.items()},
    **{k: ("Nodes", fn()) for k, fn in REPAIRS.items()},  # the Abandoned Shack's repairs (Shack.cs)
    **{"ribbon_" + m: ("Items", ribbon(m)) for m in RIBBONS},
    "carpenters_bench": ("Items", carpenters_bench()),
    "construction": ("Skills", icon_construction()),
    "pet_construction": ("Pets", pet_badger()),
    "home": ("Skills", icon_home()),
    **HIDDEN,  # the hidden places of the map, and the wild hive's honeycomb (hidden.py)
    **SLAYER,  # Slayer and the Troll Cave: icon, pet, the points shop, chests (slayer.py)
}

SAMPLE = ["log_normal", "ore_copper", "bar_bronze", "raw_shrimp", "tree_normal", "chicken"]
