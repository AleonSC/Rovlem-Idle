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

        /// <summary>Eight steps, each teaching one thing: idling a node, switching skills, processing, food, combat,
        /// selling, keeping animals, and offline progress. Saves store the step's index: a step added before shipped ones
        /// needs a <see cref="Save.SaveSerializer"/> tutorial order bump (ReadTutorial).</summary>
        static void TutorialContent(GameContent c)
        {
            const string you = DialogueLine.Player;
            const string hale = "hale";
            Npc(c, hale, "Foreman Hale", "Camp foreman");
            var t = c.Tutorial = new TutorialDef { Name = "First Day", NpcId = hale };
            t.Start.Add(Tutorial.Bank);
            t.Start.Add("woodcutting");

            var s = TStep(t, "logs", "Chop 10 Normal Logs", "Let's go", "woodcutting", 50,
                Say(hale, "New face, eh? Welcome to Lemrov."),
                Say(hale, "For some reason, this town has almost every resource known to man, and not enough man. A big win-lose for us."),
                Say(hale, "Think you can help? Those trees won't fell themselves."),
                Say(you, "I can help. Where do I start?"),
                Say(hale, "Pick a tree and swing. Once you start, you keep going on your own, even while you're away. Bring me ten logs."));
            s.Goals.Add(Goal(Stat.ItemGained("log_normal"), 10, "Chop Normal Logs", "log_normal", "woodcutting", "tree_normal"));
            s.Reveals.Add("mining");
            HandIn(s, "Ten logs, as asked.", "Let's see... straight and dry. They'll do.", "Show him");

            s = TStep(t, "ore", "Mine 5 Copper and 5 Tin", "To the rocks", "mining", 50,
                Say(hale, "Not bad. Everything you gather goes to the Bank, and stays there till you use it."),
                Say(hale, "Now the rocks. One job at a time: start Mining and the axe goes down. Five copper, five tin."));
            s.Goals.Add(Goal(Stat.ItemGained("ore_copper"), 5, "Mine Copper Ore", "ore_copper", "mining", "rock_copper"));
            s.Goals.Add(Goal(Stat.ItemGained("ore_tin"), 5, "Mine Tin Ore", "ore_tin", "mining", "rock_tin"));
            s.Reveals.Add("smithing");
            HandIn(s, "Copper and tin, five of each.", "Good clean ore. You've the knack for it.", "Show him");

            s = TStep(t, "bars", "Smelt 5 Copper Bars", "To the forge", "smithing", 75,
                Say(hale, "Ore's no use in a pile. Take it to the forge."),
                Say(hale, "Smithing eats what Mining brings: each copper bar takes a copper ore from your bank. Keep the tin: at Smithing 10, copper and tin make bronze."));
            s.Goals.Add(Goal(Stat.ItemGained("bar_copper"), 5, "Smelt Copper Bars", "bar_copper", "smithing", "smelt_copper"));
            s.Reveals.Add("fishing");
            s.Reveals.Add("cooking");
            HandIn(s, "Five copper bars, fresh from the forge.", "Still warm! These will make fine tools one day.", "Show him");

            s = TStep(t, "food", "Catch and cook 5 Shrimp", "Gone fishing", "fishing", 75,
                Say(hale, "Good bars. Now, nobody fights on an empty stomach."),
                Say(hale, "Catch some shrimp and cook them. Cooked food heals you in a fight, and you eat it on your own when you're hurt."));
            s.Goals.Add(Goal(Stat.ItemGained("raw_shrimp"), 5, "Catch Raw Shrimp", "raw_shrimp", "fishing", "spot_shrimp"));
            s.Goals.Add(Goal(Stat.ItemGained("shrimp"), 5, "Cook Shrimp", "shrimp", "cooking", "cook_shrimp"));
            s.Items.Add(new ItemStack("shrimp", 10)); // food for the fight step
            s.Reveals.Add(Tutorial.Combat);
            s.Reveals.Add(Tutorial.Gear);
            s.Reveals.Add(SkillIds.Melee);
            s.Reveals.Add(SkillIds.Ranged);
            s.Reveals.Add(SkillIds.Magic);
            s.Reveals.Add(SkillIds.Hitpoints);
            HandIn(s, "Shrimp, caught and cooked.", "Smells right. Keep a few on you.", "Show him");

            s = TStep(t, "fight", "Beat 3 Straw Dummies", "To the yard", Tutorial.Combat, 100,
                Say(hale, "Let's see your sword arm. The Training Yard's dummies won't hurt you much."),
                Say(hale, "Fighting runs on its own too. Your weapon picks your style: Melee, Ranged or Magic. Pick your food with the Food button in the Combat panel."));
            s.Goals.Add(Goal(Stat.Kills("straw_dummy"), 3, "Beat Straw Dummies", null, null, null, "straw_dummy"));
            s.Reveals.Add(Tutorial.Shop);
            HandIn(s, "Three dummies down.", "I saw. Straw everywhere.", "Report back");

            s = TStep(t, "sell", "Sell something in the Shop", "To the shop", Tutorial.Shop, 100,
                Say(hale, "Ha! Those dummies won't stand up again in a hurry."),
                Say(hale, "Spare goods are coins. Sell something in the Shop, then save up for better tools and upgrades there."));
            s.Goals.Add(Goal(Stat.CoinsFromSales, 1, "Sell anything", ItemIds.Coins));
            s.Reveals.Add("husbandry");
            HandIn(s, "Sold! Coins in the bank.", "Now you're a proper worker: earning your keep.", "Report back");

            s = TStep(t, "pen", "Buy a Hen and look after it", "To the pen", "husbandry", 150,
                Say(hale, "Coins in your pocket already. Spend a few on something that works while you sleep."),
                Say(hale, "Buy a hen in the Shop and put her in your pen. Tend her: pick Play or Groom and you'll work at it like any job. Feeding takes crops, for later."),
                Say(hale, "A happy hen lays eggs and drops feathers every ten minutes, even while you're away."));
            s.Goals.Add(Goal(Stat.ItemGained("hen"), 1, "Buy a Hen", "hen", "husbandry", "hen"));
            s.Goals[0].Place = Tutorial.Shop; // the guide sends you to the Shop's Buy button
            s.Goals.Add(Goal(Stat.AnimalCare, 2, "Tend her (play or groom)", "egg", "husbandry"));
            HandIn(s, "One hen, settled in.", "She'll lay for you now. Keep her happy and she'll keep you in eggs.", "Show him");

            s = TStep(t, "farewell", "Talk to Hale", "See you tomorrow", null, 250,
                Say(hale, "That's the work. Gather, make, fight, sell, and keep a few animals."),
                Say(hale, "One more thing: leave a job running when you go. You keep at it while you're away, up to a day, and I'll tell you what you made when you're back."),
                Say(you, "And the rest of the camp?"),
                Say(hale, "It's all yours now. Every skill is open in the sidebar."),
                Say(hale, "And look up. See that tear in the sky, past the Spire? Things climb down out of it. Nobody who's gone up has come back."),
                Say(hale, "Someday someone will. Could be you."),
                Say(you, "Have you SEEN my stats? Combat level {combat}. I hit for {maxhit}."),
                Say(hale, "Then you'd best get to work. It's in your quest log, and it isn't going anywhere."));
            s.Items.Add(new ItemStack("hen", 1)); // a second hen for the pen
        }
    }
}
