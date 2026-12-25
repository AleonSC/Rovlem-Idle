namespace Lemrov
{
    // The tutorial ("First Day"): Foreman Hale walks a new profile through one loop of the game.
    public static partial class ContentDb
    {
        static TutorialGoal Goal(string statKey, long count, string label, string itemId, string skillId = null, string nodeId = null, string monsterId = null)
        {
            return new TutorialGoal { StatKey = statKey, Count = count, Label = label, ItemId = itemId, SkillId = skillId, NodeId = nodeId, MonsterId = monsterId };
        }

        /// <summary>A goal step's hand-in: what you say, Hale's reply and the button.</summary>
        static void HandIn(TutorialStep s, string line, string reply, string button) { s.DoneLine = line; s.DoneReply = reply; s.DoneButton = button; }

        static TutorialStep TStep(TutorialDef t, string id, string objective, string button, string opens, long coins, params DialogueLine[] lines)
        {
            var s = new TutorialStep { Id = id, Objective = objective, Button = button, Opens = opens, Coins = coins };
            s.Lines.AddRange(lines);
            t.Steps.Add(s);
            return s;
        }

        /// <summary>Where a step's dialog plays: its scene, the place and hour, and its picture on the trail. The hours run
        /// from dawn to night over the day.</summary>
        static void Stage(TutorialStep s, string scene, string place, string icon) { s.Scene = scene; s.Place = place; s.Icon = icon; }

        /// <summary>Nine steps, each teaching one thing: idling a node, switching skills, processing, food, a weapon, combat,
        /// selling, keeping animals, and offline progress. Saves store the step's index: a step added before shipped ones
        /// needs a <see cref="Save.SaveSerializer"/> tutorial order bump (ReadTutorial).</summary>
        static void TutorialContent(GameContent c)
        {
            const string you = DialogueLine.Player;
            const string hale = "hale";
            Npc(c, hale, "Foreman Hale", "Camp foreman");
            var t = c.Tutorial = new TutorialDef { Name = "First Day", NpcId = hale, Scene = "camp", Place = "Hale's camp · dawn" };
            t.Start.Add(Tutorial.Bank);
            t.Start.Add("woodcutting");

            var s = TStep(t, "logs", "Chop 10 Normal Logs", "Let's go", "woodcutting", 50,
                Say(hale, "New face, eh? Welcome to Lemrov."),
                Say(hale, "For some reason, this town has almost every resource known to man, and not enough man. A big win-lose for us."),
                Say(hale, "Think you can help? Those trees won't fell themselves."),
                Say(you, "I can help. Where do I start?"),
                Say(hale, "Pick a tree and swing. Once you start, you keep going on your own, even while you're away. Bring me ten logs."));
            Stage(s, "forest", "The forest · dawn", "Skills/woodcutting");
            s.Goals.Add(Goal(Stat.ItemGained("log_normal"), 10, "Chop Normal Logs", "log_normal", "woodcutting", "tree_normal"));
            s.Reveals.Add("mining");
            HandIn(s, "Ten logs, as asked.", "Let's see... straight and dry. They'll do.", "Show him");

            s = TStep(t, "ore", "Mine 5 Copper Ore", "To the rocks", "mining", 50,
                Say(hale, "Not bad. Everything you gather goes to the Bank, and stays there till you use it."),
                Say(hale, "Now the rocks. One job at a time: start Mining and the axe goes down. Five copper ore."));
            Stage(s, "mine", "The mine · morning", "Skills/mining");
            s.Goals.Add(Goal(Stat.ItemGained("ore_copper"), 5, "Mine Copper Ore", "ore_copper", "mining", "rock_copper"));
            s.Reveals.Add("smithing");
            HandIn(s, "Five copper ore, as asked.", "Good clean ore. You've the knack for it.", "Show him");

            s = TStep(t, "bars", "Smelt 5 Copper Bars", "To the forge", "smithing", 75,
                Say(hale, "Ore's no use in a pile. Take it to the forge."),
                Say(hale, "Smithing eats what Mining brings: each copper bar takes a copper ore from your bank. At Smithing 10, copper and tin make bronze."));
            Stage(s, "forge", "The forge · morning", "Skills/smithing");
            s.Goals.Add(Goal(Stat.ItemGained("bar_copper"), 5, "Smelt Copper Bars", "bar_copper", "smithing", "smelt_copper"));
            s.Reveals.Add("fishing");
            s.Reveals.Add("cooking");
            HandIn(s, "Five copper bars, fresh from the forge.", "Still warm! These will make fine tools one day.", "Show him");

            s = TStep(t, "food", "Catch and cook 10 Shrimp", "Gone fishing", "fishing", 75,
                Say(hale, "Good bars. Now, nobody fights on an empty stomach."),
                Say(hale, "Catch ten shrimp and cook them. Cooked food heals you in a fight, and you eat it on your own when you're hurt."),
                Say(hale, "Mind the fire. A new cook burns some, and burnt food is good for nothing. You burn less as you get better."));
            Stage(s, "shore", "The shore · noon", "Skills/fishing");
            s.Goals.Add(Goal(Stat.ItemGained("raw_shrimp"), 10, "Catch Raw Shrimp", "raw_shrimp", "fishing", "spot_shrimp"));
            s.Goals.Add(Goal(Stat.NodeActions("cook_shrimp"), 10, "Cook Shrimp", "shrimp", "cooking", "cook_shrimp"));
            s.Goals[1].FirstBurns = true; // one burns, so the player meets burning; the other nine don't
            s.Reveals.Add(Tutorial.Combat);
            s.Reveals.Add(Tutorial.Gear);
            s.Reveals.Add(SkillIds.Melee);
            s.Reveals.Add(SkillIds.Ranged);
            s.Reveals.Add(SkillIds.Magic);
            s.Reveals.Add(SkillIds.Hitpoints);
            HandIn(s, "Shrimp, caught and cooked. Well, nine of them.", "Burnt the first, eh? Everyone does. Keep the good ones on you.", "Show him");

            s = TStep(t, "sword", "Smith a Copper Sword", "Back to the forge", "smithing", 50,
                Say(hale, "Good. Before I send you to the yard, you'll want a blade."),
                Say(hale, "Back to the forge: one copper bar makes a copper sword. Just the one, mind. I'm keeping the rest of those bars."),
                Say(hale, "Then put it on. What you wear is under the Gear button at the top."));
            Stage(s, "anvil", "The forge · afternoon", "Items/copper_sword");
            s.Goals.Add(Goal(Stat.ItemGained("copper_sword"), 1, "Smith a Copper Sword", "copper_sword", "smithing", "smith_copper_sword"));
            HandIn(s, "One copper sword.", "Bit soft, but it'll do for straw.", "Show him");

            s = TStep(t, "fight", "Beat 3 Straw Dummies", "To the yard", Tutorial.Combat, 50,
                Say(hale, "Let's see your sword arm. The Training Yard's dummies won't hurt you much."),
                Say(hale, "Fighting runs on its own too. Your weapon picks your style: Melee, Archery or Sorcery. Pick your food with the Food button in the Combat panel."));
            Stage(s, "yard", "Training Yard · evening", "Monsters/straw_dummy");
            s.Goals.Add(Goal(Stat.Kills("straw_dummy"), 3, "Beat Straw Dummies", null, null, null, "straw_dummy"));
            s.Reveals.Add(Tutorial.Shop);
            HandIn(s, "Three dummies down.", "I saw. Straw everywhere.", "Report back");

            s = TStep(t, "sell", "Sell something in the Shop", "To the shop", Tutorial.Shop, 100,
                Say(hale, "Ha! Those dummies won't stand up again in a hurry."),
                Say(hale, "Spare goods are coins. Sell something in the Shop, then save up for better tools and upgrades there."));
            Stage(s, "shop", "The shop · evening", "Items/coins");
            s.Goals.Add(Goal(Stat.CoinsFromSales, 1, "Sell anything", ItemIds.Coins));
            s.Reveals.Add("husbandry");
            HandIn(s, "Sold! Coins in the bank.", "Now you're a proper worker: earning your keep.", "Report back");

            s = TStep(t, "pen", "Buy a Hen and look after it", "To the pen", "husbandry", 150,
                Say(hale, "Coins in your pocket already. Spend a few on something that works while you sleep."),
                Say(hale, "Buy a hen in the Shop and put her in your pen. Tend her: pick Play or Groom and you'll work at it like any job. Feeding takes crops, for later."),
                Say(hale, "A happy hen lays eggs and drops feathers every ten minutes, even while you're away."));
            Stage(s, "pen", "Your pen · dusk", "Items/hen");
            s.Goals.Add(Goal(Stat.ItemGained("hen"), 1, "Buy a Hen", "hen", "husbandry", "hen"));
            s.Goals[0].Place = Tutorial.Shop; // the guide sends you to the Shop's Buy button
            s.Goals.Add(Goal(Stat.AnimalCare, 2, "Tend her (play or groom)", "egg", "husbandry"));
            HandIn(s, "One hen, settled in.", "She'll lay for you now. But leave her a day with no care and she'll stop. Play and groom when you pass by, and once your farm grows potatoes, feed her too.", "Show him");

            s = TStep(t, "farewell", "Talk to Hale", "See you tomorrow", null, 400, // 150 more for finishing: 1,000 in all
                Say(hale, "That's the work. Gather, make, fight, sell, and keep a few animals."),
                Say(hale, "One more thing: leave a job running when you go. You keep at it while you're away, up to a day, and I'll tell you what you made when you're back."),
                Say(you, "And the rest of the camp?"),
                Say(hale, "It's all yours now. Every skill is open in the skill bar, but one: Construction. You'll need a place of your own to build in first."),
                Say(hale, "And look up. See that tear in the sky, past the Spire? Things climb down out of it. Nobody who's gone up has come back."),
                Say(hale, "Someday someone will. Could be you."),
                Say(you, "Have you SEEN my stats? Combat level {combat}. I hit for {maxhit}."),
                Say(hale, "Then you'd best get to work. It's in your quest log, and it isn't going anywhere."),
                Say(hale, "Here's a start: I've heard there's a trading post somewhere nearby. Nobody's put it on a map yet."),
                Say(hale, "Take up Cartography and survey the land around camp. Find it, and you can trade for what you don't gather yourself. It'll help you get ready for the rift."),
                Say(hale, "And folk say there's an empty shack in the fields north-west of camp. Nobody's lived there in years. Claim it, fix it up, and you'd have a home."));
            Stage(s, "night", "The camp · night", "Quests/npc_hale");

            // What the work leaves you with (Hale's offer lists it with the coins).
            t.Keeps.Add(new ItemStack("log_normal", 10));
            t.Keeps.Add(new ItemStack("bar_copper", 4));
            t.Keeps.Add(new ItemStack("copper_sword", 1));
            t.Keeps.Add(new ItemStack("shrimp", 9));
            t.Keeps.Add(new ItemStack(Burning.ItemId, 1));
            t.Keeps.Add(new ItemStack("hen", 1));
        }
    }
}
