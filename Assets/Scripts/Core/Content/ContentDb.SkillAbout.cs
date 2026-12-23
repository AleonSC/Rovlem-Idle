namespace Lemrov
{
    public static partial class ContentDb
    {
        /// <summary>
        /// Every skill's About window text (SkillDef.About and Flavor: broad strokes, no numbers or controls) and where
        /// its goods go (SkillDef.Feeds). The detailed rules stay on each skill as HowTo (the wiki). Runs after every
        /// skill is added.
        /// </summary>
        static void SkillAbout(GameContent c)
        {
            About(c, "woodcutting",
                "Fell the trees of the realm for timber and bark. Almost everything carved or written begins here: bows and staves start life as logs, and magic glyphs are inked onto bark.",
                "Deeper forests hold rarer woods, and now and then a bird's nest tumbles from the branches.")
                .Feed("crafting", "logs").Feed("fletching", "logs").Feed("inscription", "bark").Feed("devotion", "logs").Feed("herblore", "bark").Feed("construction", "logs").Feed(Wells.SkillId, "logs");
            About(c, "mining",
                "Break open the rocks of the land for ore, coal and the odd gem. Every bar the smith pours, and so every piece of metal gear, begins in the mine.",
                "The deeper seams hold stranger metals, harder to cut and worth far more.")
                .Feed("smithing", "ore, coal").Feed("crafting", "gems, clay, sand").Feed("construction", "clay").Feed(Wells.SkillId, "ore, coal, sand");
            About(c, "fishing",
                "Work the rivers, lakes and coasts for fish. Cooked into meals, your catch is what keeps you standing in a fight.",
                "Patient anglers find stranger things in deeper water.")
                .Feed("cooking", "raw fish");
            About(c, "foraging",
                "Gather what grows wild: fibres, feathers, herbs and fruit. A little of everything, feeding half the crafts in the land.",
                "Unfamiliar plants fight back at first; a practised hand learns to pick them clean.")
                .Feed("crafting", "flax, cotton").Feed("fletching", "feathers").Feed("cooking", "herbs").Feed("inscription", "silverbark").Feed("herblore", "weeds, berries, fungi").Feed("devotion", "herbs for incense");
            About(c, Bait.SkillId,
                "Set traps in the meadow, the woods, the marsh and the high snows, and wait for the beasts to come. They give hides, horn, fur and fangs, and now and then a little musk.",
                "Every beast has one food it can't resist. A patient hunter finds out which.")
                .Feed("crafting", "hides, horn, fur").Feed("fletching", "fangs, feathers").Feed("herblore", "musk").Feed("devotion", "musk").Feed("cooking", "raw meat");
            About(c, Omens.SkillId,
                "Draw energy out of wisps with a wand and a jar: life from the grove, fire from the vents, dusk from the barrows and starlight from the rift. One energy surges at a time. Read an omen with what you gather, and a small part of the future is settled.",
                "The bowl never lies. It only chuckles."); // what it makes, it uses itself: the omens
            About(c, "thieving",
                "Live by quick hands and quiet feet: pick pockets, crack chests, break into homes and, in time, plan heists. The surest road to coin, but every mark watches back.",
                "Getting caught costs you your standing; a good cup of tea helps you carry on.")
                .Feed("farming", "seeds");
            About(c, "sailing",
                "Go to sea: crew other people's boats, then sail a vessel of your own and, one day, captain a ship with a crew of your own.",
                "The longer the voyage, the richer the hold.")
                .Feed("farming", "herb seeds");
            About(c, "cartography",
                "Explore the world map and chart it, tile by tile. Each charted tile opens the land around it.",
                "Every terrain asks for its own survey; the far edges of the map hold the strangest country.");
            About(c, "farming",
                "Work the land: start on other people's farms, then tend beds, herb planters and orchards of your own. Crops grow by themselves while you do anything else.",
                "Seeds turn up everywhere: in loot, in nests, in strangers' pockets.")
                .Feed("cooking", "vegetables, herbs").Feed("hitpoints", "fruit").Feed("crafting", "bones").Feed("herblore", "herbs, fruit").Feed("devotion", "herbs for incense").Feed("construction", "weeds").Feed(Wells.SkillId, "bones");
            About(c, "husbandry",
                "Raise animals: start mucking out other people's barns, then keep pens of your own. Fed, played with and groomed, your animals give eggs, feathers, wool and milk all by themselves.",
                "A happy pen gives everything it has; a neglected one, next to nothing.")
                .Feed("fletching", "feathers").Feed("crafting", "hides").Feed("cooking", "eggs, milk");
            About(c, "smithing",
                "Smelt ore into bars at the furnace, then work them on the anvil into weapons and armour. The smith is the backbone of any warrior's kit.",
                "Better metals ask more of your hammer, and repay it with tougher gear.")
                .Feed("melee", "weapons, armour").Feed("crafting", "bars").Feed("fletching", "bars").Feed("thieving", "lockpicks").Feed("construction", "nails, bars");
            About(c, "cooking",
                "Turn raw fish, crops, herbs and butchered meat into hearty meals and calming teas. Food keeps you fighting; tea steadies your nerve on a job.",
                "Finer ingredients make richer dishes.")
                .Feed("hitpoints", "food").Feed("thieving", "teas").Feed("crafting", "hides");
            About(c, "crafting",
                "The workshop at the heart of it all: carve bows and staves, sew robes and leathers, set gems into jewellery and build the tools other trades depend on.",
                "Totems carved here quietly speed the learning of other skills.")
                .Feed("fletching", "bows, strings").Feed("inscription", "staves").Feed("magic", "robes").Feed("ranged", "leathers").Feed("sailing", "boats").Feed("cooking", "dishes").Feed("herblore", "vials").Feed("construction", "cloth, thread, glass");
            About(c, "fletching",
                "String bows and make arrows. Every shot a ranger fires starts on the fletcher's bench.",
                "Finer woods and metals make bows that hit harder and arrows that fly truer.")
                .Feed("ranged", "bows, arrows");
            About(c, "inscription",
                "Write magic glyphs onto bark, bind them into stronger ones and inscribe staves. Every spell a mage casts burns glyphs made here.",
                "Rarer barks hold greater power.")
                .Feed("magic", "glyphs, staves").Feed("crafting", "glyphs").Feed("cartography", "parchment").Feed(Wells.SkillId, "glyphs");
            About(c, "devotion",
                "Serve the gods of the realm. Choose one as your patron (more open up as you level), each with their own domain: harvest, trade, the sea, the forge, luck, war or death. Burn logs on the pyres with the offerings they favour to win their favour; the more favour, the stronger their blessing on your skills or in battle.\n\nIncense: roll the pyres' Ash, mixed with a herb for the better kinds, into incense sticks and light one in the censer. A lit stick helps every burn for a number of Devotion actions (making incense doesn't count), and each kind helps differently: more favour, spared offerings, faster burns, more relics, or favour shared with the other gods. Turn on Auto-light and the next stick is lit from your bank when one burns out.\n\nLater, dedicate Husbandry animals on the Altar for a Rite: your patron's full blessing for hours, whatever your favour.",
                "Favour fades with time, so keep the fires burning.")
                .Feed("herblore", "ash");
            About(c, "herblore",
                "Brew herbs, weeds and the odd monster part into potions. A combat potion sharpens every swing; a skilling potion speeds the work of every trade.",
                "Rare herbs from the farm and the wild make the strongest brews.")
                .Feed("melee", "combat potions").Feed("ranged", "combat potions").Feed("magic", "combat potions").Feed(Wells.SkillId, "potions");
            About(c, Wells.SkillId,
                "Magic for everything but swinging a staff. Cast wells that keep another trade going for hours, watering the farm, heating the forge, filling the sails; transmute one material into another in the alchemy circle; and turn a finished potion into a philter, which boosts nothing but bends a rule.",
                "A full well hums. An empty one only sulks.")
                .Feed("smithing", "ore, coal").Feed("crafting", "molten glass").Feed("melee", "philters").Feed("ranged", "philters").Feed("magic", "philters");
            About(c, "construction",
                "Saw planks and fire bricks, then build furniture for a house of your own. Arrange it room by room, and open new rooms with doors.",
                "Most of it is just for show, but a ribbon board full of trophies makes the monsters they came from a little easier to beat.");
            About(c, "melee",
                "Fight up close with blade and club, clad in armour from the forge. Grows with every battle you fight in this style.",
                "Some monsters fear cold steel more than arrows or spells.");
            About(c, "ranged",
                "Fight from a distance with a bow. Every shot looses an arrow, so keep the fletcher busy.",
                "Some monsters can't stand being struck from afar.");
            About(c, "magic",
                "Fight with staff and spell. Every cast burns glyphs, so keep the scribes at work.",
                "Some monsters have no answer to the arcane.");
            About(c, "hitpoints",
                "Your health. It grows with every fight, whatever style you use, so you can stand up to tougher foes.",
                "Food heals what the fight takes away.");
            About(c, SkillIds.Slayer,
                "Take a poster off the board and hunt what it wants. Every kill it asks for trains Slayer, and a finished task pays Slayer bounty points for charms, outfits and fresh posters.",
                "The deeper the cave, the better the hunter it asks for.");
            About(c, "questing",
                "Help the people of the land with their troubles. Taking on quests and seeing them through is the only way to grow it.",
                "The later quests ask for a seasoned adventurer.");
        }

        static SkillDef About(GameContent c, string skillId, string about, string flavor)
        {
            var s = c.Skill(skillId);
            s.About = about;
            s.Flavor = flavor;
            return s;
        }
    }
}
