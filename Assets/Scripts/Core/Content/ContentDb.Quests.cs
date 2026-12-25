using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
{
    // Quests, their NPCs, steps and quest-only nodes.
    public static partial class ContentDb
    {
        static NpcDef Npc(GameContent c, string id, string name, string title)
        {
            return c.AddNpc(new NpcDef { Id = id, Name = name, Title = title });
        }

        static DialogueLine Say(string speaker, string text, string ifChoice = null) { return new DialogueLine(speaker, text, ifChoice); }

        static QuestStep Step(QuestDef q, string id, QuestStepKind kind, string objective, double xp, string journal, params DialogueLine[] lines)
        {
            var s = new QuestStep { Id = id, Kind = kind, Objective = objective, Xp = xp, Journal = journal };
            s.Lines.AddRange(lines);
            q.Steps.Add(s);
            return s;
        }

        /// <summary>
        /// A quest-only node for a Node step: idled like any node, but only while its quest is on that step. It gives
        /// its skill XP like a normal node of its level, and a little <paramref name="loot"/> (about a third of a normal node's).
        /// </summary>
        static NodeDef QuestNode(GameContent c, QuestDef q, string skillId, string id, string name, int level, double seconds, double xp, params Drop[] loot)
        {
            var n = c.Skill(skillId).AddQuestNode(new NodeDef { Id = id, Name = name, LevelRequired = level, ActionSeconds = seconds, Xp = xp, QuestId = q.Id, Group = "Quest" });
            n.Outputs.AddRange(loot);
            return n;
        }

        /// <summary>Story quests. Each one: an NPC, requirements, steps told through dialogue, and a payoff (CONTENT_RULES.md).</summary>
        static void QuestContent(GameContent c)
        {
            const string you = DialogueLine.Player;
            Npc(c, "maren", "Maren Vell", "Ferrywoman");
            Npc(c, "tobin", "Tobin Vell", "Maren's brother");
            Npc(c, "lamplighter", "The Drowned Lamplighter", "Keeper of the marsh-lights");
            Npc(c, "odda", "Odda Brisk", "Farmer");
            Npc(c, "grubb", "Grubb", "A very small goblin");

            HenThief(c);
            HollowStar(c);
            BeyondTheTear(c);

            // ---- The Lantern in the Reeds (Hollow Marsh) ----
            var q = c.AddQuest(new QuestDef
            {
                Id = "lantern_in_the_reeds", Name = "The Lantern in the Reeds", Giver = "maren", AreaId = "hollow_marsh", Xp = 3000, Proficiency = 4,
                Summary = "Maren's brother Tobin followed the marsh-lights three nights ago and never came back. She can't leave the ferry. You can.",
            });
            q.Requires.Add(Requirement.AreaOpen("hollow_marsh"));
            q.Requires.Add(Requirement.Skill("foraging", 60));
            q.Requires.Add(Requirement.Skill("inscription", 45));
            q.Requires.Add(Requirement.Skill("crafting", 40));
            q.Requires.Add(Requirement.Skill("thieving", 50));
            q.Requires.Add(Requirement.Combat(60));
            q.Reward.Coins = 5000;
            q.Reward.NodeSkillId = "fishing";
            q.Reward.NodeId = "spot_ferry_landing";

            Step(q, "marens_plea", QuestStepKind.Talk, "Hear Maren out", 250,
                "Maren Vell's brother Tobin followed the marsh-lights into the Hollow Reeds. I said I'd find him.",
                Say("maren", "You came through the Quarry? Then you can handle mud. Please, listen."),
                Say("maren", "Three nights back my brother Tobin saw lights out in the reeds. Little green lanterns, bobbing. He said someone was lost out there and took his own lantern after them."),
                Say("maren", "He hasn't come back. The ferry can't run itself, and I can't swim. Folk say you shouldn't follow the lights."),
                Say(you, "Then I won't follow them. I'll find him."),
                Say("maren", "Start where the reeds grow tallest. If he dropped anything, it'll be there.")).Button = "I'll find him";

            var wade = Step(q, "wade_reeds", QuestStepKind.Node, "Wade the Hollow Reeds (Foraging)", 2000,
                "Deep in the reeds I found Tobin's lantern, cold and wet, with glyphs etched into the glass.",
                Say("maren", "Mind the sinkholes. The reeds close behind you."));
            wade.Node = QuestNode(c, q, "foraging", "quest_wade_reeds", "Wade the Hollow Reeds", 60, 6.0, 46,
                new Drop("mint", 1, 1, 0.3), new Drop("coins", 2, 5));
            wade.Count = 450;
            wade.KeyItem = "Tobin's Lantern";

            var read = Step(q, "read_glyphs", QuestStepKind.Node, "Read the lantern's glyphs (Inscription)", 2000,
                "The glyphs are a binding: a lamplighter, drowned long ago, keeps lost souls in his lantern to light his way. Tobin is one of them now. The glyphs also name his lighthouse.",
                Say(you, "These marks aren't Tobin's. They're old, and they're still warm."),
                Say("maren", "Can you read them? Take Silverbark from my stores if you've none. Old binding glyphs only show up on it."));
            read.Node = QuestNode(c, q, "inscription", "quest_read_glyphs", "Read the Lantern's Glyphs", 45, 7.5, 90,
                new Drop("glyph_smoke", 1, 1, 0.25), new Drop("coins", 2, 5));
            read.Node.Inputs.Add(new ItemStack("bark_silver", 1));
            read.Count = 240;

            var ward = Step(q, "ward_lantern", QuestStepKind.Node, "Ward the lantern (Crafting)", 1000,
                "I set sapphires and Smoke Glyphs into Tobin's lantern. It burns blue now, and the marsh-lights can't pull me in while I carry it.",
                Say(you, "If he binds souls with glyphs, I can ward against him with glyphs. Smoke to hide, sapphires to hold it."));
            ward.Node = QuestNode(c, q, "crafting", "quest_ward_lantern", "Ward the Lantern", 40, 30.0, 300, new Drop("coins", 150, 250));
            ward.Node.Inputs.Add(new ItemStack("sapphire", 2));
            ward.Node.Inputs.Add(new ItemStack("glyph_smoke", 20));
            ward.Count = 1;
            ward.KeyItem = "Warded Lantern";

            var sneak = Step(q, "slip_past", QuestStepKind.Node, "Slip past the Lightkeepers (Thieving)", 2000,
                "I got through the drowned lighthouse by keeping to the dark between the Lightkeepers' lamps. The lamplighter waits at the top.",
                Say("maren", "The lighthouse is half under the water now. Things walk its stairs with lamps for heads. Don't let them see you."));
            sneak.Node = QuestNode(c, q, "thieving", "quest_slip_past", "Slip past the Lightkeepers", 50, 5.0, 40, new Drop("coins", 4, 10));
            sneak.Node.Theft = new TheftDef { MinHit = 30, MaxHit = 150, StunSeconds = 5, Perception = Stealth.PerceptionFor(50) };
            sneak.Count = 240;

            var boss = c.AddQuestBoss(new MonsterDef { Id = "drowned_lamplighter", ArmourTier = 7, Name = "The Drowned Lamplighter", Hitpoints = 2400, MaxHit = 141, AttackLevel = 68, DefenceLevel = 64, AttackSeconds = 2.8 }, "hollow_marsh");
            boss.Drops.Add(new Drop("coins", 600, 1200));
            boss.Drops.Add(new Drop("bar_duskite", 2, 4));
            var fight = Step(q, "lamplighter", QuestStepKind.Boss, "Defeat the Drowned Lamplighter", 3000,
                "I beat the Drowned Lamplighter. His lantern rolled across the floor, full of small green lights. One of them kept knocking against the glass.",
                Say("lamplighter", "Another light come to join my lantern? Good. The marsh is very dark."),
                Say(you, "I came for Tobin Vell."),
                Say("lamplighter", "Then come and take him."));
            fight.Boss = boss;

            var choice = Step(q, "lantern_choice", QuestStepKind.Choice, "Decide what to do with the lantern", 500, null,
                Say(you, "The lantern hums in my hands. Every light in it is someone the marsh took. Tobin's is the one knocking."),
                Say(you, "Break it, and they all go free. Or keep it. A lantern like this could light any fight."));
            var shatter = new QuestChoice
            {
                Id = "shatter", Label = "Shatter the lantern", Hint = "Every soul goes free and Tobin comes home. +5% Foraging speed for good.",
                Journal = "I shattered the lantern. The lights rose out of the reeds, and one of them was Tobin.",
            };
            shatter.Reward.SpeedSkillId = "foraging";
            shatter.Reward.Speed = 0.05;
            var keep = new QuestChoice
            {
                Id = "keep", Label = "Keep the lantern", Hint = "Its power is yours: the Lamplighter's Lantern (off-hand). Tobin stays a light in the reeds.",
                Journal = "I kept the lantern. It lights my way now. Somewhere in it, a light still knocks.",
            };
            keep.Reward.Items.Add(new ItemStack("lamplighter_lantern", 1));
            choice.Choices.Add(shatter);
            choice.Choices.Add(keep);

            Step(q, "landing", QuestStepKind.Talk, "Return to Maren at the landing", 500,
                "Back at the landing. The ferry runs again, and Maren lets me fish from it.",
                Say("tobin", "I remember lights, and cold, and then you. Thank you.", "shatter"),
                Say("maren", "He's home. He's soaked and he won't stop talking, and he's home.", "shatter"),
                Say("maren", "Tobin knows the dry paths through the reeds better than anyone. He'll show you. And the ferry's yours to fish from, any time.", "shatter"),
                Say("maren", "You found him. And you kept him in a box.", "keep"),
                Say(you, "The lantern was too strong to waste.", "keep"),
                Say("maren", "Take the ferry when you like. I'll be on the far side.", "keep")).Button = "Farewell";
        }

        /// <summary>
        /// The Hollow Star (Astral Rift): the endgame quest. A stargazer needs the rift closed; it takes the charting,
        /// mining, inscribing and smithing of a level 90 player, and a fight with what came through.
        /// </summary>
        static void HollowStar(GameContent c)
        {
            const string you = DialogueLine.Player;
            Npc(c, "seren", "Seren Ashby", "Stargazer");
            Npc(c, "hollow_star", "The Hollow Star", "What fell up");
            var q = c.AddQuest(new QuestDef
            {
                Id = "the_hollow_star", Name = "The Hollow Star", Giver = "seren", AreaId = "astral_rift", Xp = 8000, Proficiency = 6,
                Summary = "Every night the rift above the Spire is a little wider, and a little more of the sky is missing. Seren Ashby thinks she knows why.",
            });
            q.Requires.Add(Requirement.AreaOpen("astral_rift"));
            q.Requires.Add(Requirement.Skill("cartography", 70));
            q.Requires.Add(Requirement.Skill("mining", 85));
            q.Requires.Add(Requirement.Skill("inscription", 80));
            q.Requires.Add(Requirement.Skill("smithing", 90));
            q.Requires.Add(Requirement.Combat(90));
            q.Reward.Coins = 25000;
            q.Reward.SpeedSkillId = "mining";
            q.Reward.Speed = 0.05;

            Step(q, "serens_sky", QuestStepKind.Talk, "Hear Seren out", 500,
                "Seren Ashby, a stargazer camped under the Spire, says the rift is a hole where a star used to be. Something pulled it inward. I said I'd help her close it.",
                Say("seren", "Mind the telescope. And the rocks. They float now, have you noticed? They didn't used to."),
                Say("seren", "I've charted this sky for thirty years. There was a star there, the Anchor, right where that tear is. One night it didn't fall down. It fell in."),
                Say("seren", "Ever since, the hole grows. A little every night. Those things you've been fighting are just what climbs through."),
                Say(you, "Can it be closed?"),
                Say("seren", "Stitched, maybe. Pinned, like a tent. But first I need to know exactly how big it is. My knees won't take the climb.")).Button = "I'll help";

            var chart = Step(q, "chart_rift", QuestStepKind.Node, "Chart the rift's edge (Cartography)", 3000,
                "I charted the edge of the rift. Its shape matches the old constellation around the Anchor, and the pieces of the star are scattered across the Spire.",
                Say("seren", "Walk the edge and mark it on my chart. Don't step over. Nobody knows what's on the other side, and the ones who found out didn't say."));
            chart.Node = QuestNode(c, q, "cartography", "quest_chart_rift", "Chart the Rift's Edge", 70, 7.0, 60, new Drop("coins", 3, 6));
            chart.Count = 300;
            chart.KeyItem = "Seren's Star Chart";

            var mine = Step(q, "starstone", QuestStepKind.Node, "Dig up fallen starstone (Mining)", 3000,
                "I dug starstone out of the Spire's slopes: pieces of the Anchor that didn't fall in. They hum, and they all lean towards the rift.",
                Say("seren", "Bits of the Anchor broke off on the way in. If we're to pin the sky shut, we pin it with the star's own stone."));
            mine.Node = QuestNode(c, q, "mining", "quest_mine_starstone", "Dig up Fallen Starstone", 85, 8.0, 64,
                new Drop("ore_starsteel", 1, 1, 0.3), new Drop("coins", 3, 6));
            mine.Count = 200;
            mine.KeyItem = "Starstone shards";

            var bind = Step(q, "binding", QuestStepKind.Node, "Inscribe the star binding (Inscription)", 3000,
                "I wrote soul glyphs into the starstone, one binding at a time. Seren says a star has a soul, of a kind, and the binding is a promise to it.",
                Say(you, "Glyphs hold souls in a lantern. Maybe they can hold a star in its place."),
                Say("seren", "Soul glyphs, then. Write carefully. You're making a promise to something very old."));
            bind.Node = QuestNode(c, q, "inscription", "quest_star_binding", "Inscribe the Star Binding", 80, 8.0, 90,
                new Drop("glyph_void", 1, 1, 0.25), new Drop("coins", 4, 8));
            bind.Node.Inputs.Add(new ItemStack("glyph_soul", 2));
            bind.Count = 150;

            var forge = Step(q, "anchor", QuestStepKind.Node, "Forge the Star Anchor (Smithing)", 2000,
                "I forged the bound starstone into an anchor of astralite and aurorite, taller than I am. It wants to go up.",
                Say("seren", "Now the anchor itself. Astralite for the weight, aurorite to catch the light. It will be the heaviest thing you've ever made."));
            forge.Node = QuestNode(c, q, "smithing", "quest_forge_anchor", "Forge the Star Anchor", 90, 60.0, 2500, new Drop("coins", 400, 600));
            forge.Node.Inputs.Add(new ItemStack("bar_astralite", 10));
            forge.Node.Inputs.Add(new ItemStack("bar_aurorite", 10));
            forge.Count = 1;
            forge.KeyItem = "The Star Anchor";

            var boss = c.AddQuestBoss(new MonsterDef { Id = "hollow_star", ArmourTier = 10, Name = "The Hollow Star", Hitpoints = 9000, MaxHit = 531, AttackLevel = 99, DefenceLevel = 96, AttackSeconds = 3.0 }, "astral_rift");
            boss.Drops.Add(new Drop("coins", 3000, 6000));
            boss.Drops.Add(new Drop("bar_astralite", 3, 6));
            var fight = Step(q, "hollow_star", QuestStepKind.Boss, "Defeat the Hollow Star", 6000,
                "I beat the Hollow Star: the Anchor itself, burned out and turned inside out. Its heart lay on the rocks, still glowing.",
                Say(you, "The anchor's ready. The rift's... moving."),
                Say("hollow_star", "YOU WOULD PIN ME BACK IN THE SKY. I HAVE SEEN WHAT IS BEHIND IT. I AM NOT GOING BACK."),
                Say("seren", "That's the Anchor. Or what's left of it. Hold it off, I'll ready the binding!"));
            fight.Boss = boss;

            var choice = Step(q, "anchor_choice", QuestStepKind.Choice, "Decide what to do with the star's heart", 1000, null,
                Say(you, "The star's heart is in my hands, warm as a hearth. Seren's anchor stands ready."),
                Say("seren", "Set the heart in the anchor and the sky closes for good. Or keep it. I won't pretend that's not tempting."));
            var seal = new QuestChoice
            {
                Id = "seal", Label = "Seal the rift", Hint = "The Anchor goes back in the sky and the rift closes over. +5% Smithing speed for good.",
                Journal = "I set the star's heart in the anchor. It rose on its own, and the sky closed behind it like water.",
            };
            seal.Reward.SpeedSkillId = "smithing";
            seal.Reward.Speed = 0.05;
            var claim = new QuestChoice
            {
                Id = "claim", Label = "Claim the heart", Hint = "Keep its power: the Starward Aegis (off-hand). The rift stays open a crack.",
                Journal = "I kept the star's heart and set it in a shield. The rift is quieter now, but it's still there, watching.",
            };
            claim.Reward.Items.Add(new ItemStack("starward_aegis", 1));
            choice.Choices.Add(seal);
            choice.Choices.Add(claim);

            Step(q, "serens_farewell", QuestStepKind.Talk, "Return to Seren", 1000,
                "Seren taught me to hear starstone hum. I know where to put the pick now, on the Spire and everywhere else.",
                Say("seren", "There. A new star, right where the old one was. I'll have to name it. I'll name it after you.", "seal"),
                Say("seren", "The tear's smaller. Not gone. I'll keep watching it. Someone should.", "claim"),
                Say(you, "If anything else climbs down, I'll be here.", "claim"),
                Say("seren", "All rock hums a little, you know. You've swung a pick at a star. Hold it to your ear, and it'll tell you where to strike.")).Button = "Farewell";
        }

        /// <summary>Beyond the Tear (Astral Rift): Hale points at the tear in the sky at the end of the tutorial, so every
        /// player sees it locked in the Quests panel from day one. It opens with the Astral Rift: stand under the tear, beat
        /// the Titan in its doorway, and meet the Reaper, who keeps a hall on the other side. Dialogue quotes your real
        /// combat level and max hit (<see cref="Dialogue.Fill"/>).</summary>
        static void BeyondTheTear(GameContent c)
        {
            const string you = DialogueLine.Player;
            Npc(c, "reaper", "The Reaper", "Collector of what's owed");
            var q = c.AddQuest(new QuestDef
            {
                Id = "beyond_the_tear", Name = "Beyond the Tear", Giver = "hale", AreaId = "astral_rift", Xp = 8000, Proficiency = 3,
                Summary = "There's a tear in the sky above the Spire. Foreman Hale says nobody who's gone up has come back. Not yet.",
            });
            q.Requires.Add(Requirement.AreaOpen("astral_rift"));
            q.Requires.Add(Requirement.Combat(90));
            q.Reward.Coins = 30000;

            Step(q, "under_the_tear", QuestStepKind.Talk, "Stand under the tear", 1000,
                "I finally made it to the Rift. Hale was right: things climb down. One of them is coming now.",
                Say(you, "Okay. NOW look at my stats. Combat level {combat}. I hit for {maxhit}."),
                Say(you, "...Still a very big hole, though."),
                Say(you, "Something on the other side is moving. Something enormous. And it's standing in the doorway.")).Button = "Hold your ground";

            var titan = c.AddQuestBoss(new MonsterDef { Id = "threshold_titan", ArmourTier = 10, Weakness = SkillIds.Melee, Name = "Titan at the Threshold", Hitpoints = 6500, MaxHit = 352, AttackLevel = 99, DefenceLevel = 98, AttackSeconds = 3.2 }, "astral_rift");
            titan.Drops.Add(new Drop("coins", 3000, 6000));
            titan.Drops.Add(new Drop("bar_astralite", 3, 6));
            var fight = Step(q, "threshold_titan", QuestStepKind.Boss, "Defeat the Titan at the Threshold", 6000,
                "The Titan fell. The tear went quiet, and someone stepped out of it.",
                Say(you, "That's the biggest one yet."),
                Say(you, "Whatever's behind it, I'm not finding out from down here."));
            fight.Boss = titan;

            Step(q, "the_reaper", QuestStepKind.Talk, "Meet who came through", 1000,
                "The Reaper keeps a hall past the Rift. He trades in souls, and I've been sending him plenty.",
                Say("reaper", "You. I know you. I've collected from you before."),
                Say("reaper", "Every enemy you've felled came through my door. You've been very... productive."),
                Say(you, "Are you here to take me?"),
                Say("reaper", "Not today. Today I'm open for business. The door stays open. Come through, and bring souls.")).Button = "Step through";
        }

        /// <summary>The Hen Thief (Lemrov Outskirts): the first quest, for brand-new players. Every step is level 1-5.</summary>
        static void HenThief(GameContent c)
        {
            const string you = DialogueLine.Player;
            var q = c.AddQuest(new QuestDef
            {
                Id = "hen_thief", Name = "The Hen Thief", Giver = "odda", AreaId = "town_outskirts", Xp = 400, Proficiency = 2,
                Summary = "Something keeps stealing Farmer Odda's hens. Six gone this week, and nobody's seen a thing.",
            });
            q.Requires.Add(Requirement.AreaOpen("town_outskirts"));
            q.Requires.Add(Requirement.Skill("foraging", 5));
            q.Reward.Coins = 300;
            q.Reward.NodeSkillId = "foraging";
            q.Reward.NodeId = "henhouse";

            Step(q, "oddas_hens", QuestStepKind.Talk, "Hear Odda out", 100,
                "Farmer Odda has lost six hens. Feathers by the fence, small muddy footprints. I said I'd find the thief.",
                Say("odda", "You! You look like you can hit things. Someone's taking my hens."),
                Say("odda", "Six this week. No blood, no noise. Just feathers by the fence and footprints, little ones, like a child's. Muddy."),
                Say(you, "A fox?"),
                Say("odda", "Foxes don't wear boots. Follow the feathers. I'll be here, counting what's left.")).Button = "I'll find them";

            var trail = Step(q, "follow_feathers", QuestStepKind.Node, "Follow the feathers (Foraging)", 200,
                "The feathers led through the hedges to a burrow under the old mill. It smells of hen and of something worse.",
                Say("odda", "They go off toward the old mill. Mind the nettles."));
            trail.Node = QuestNode(c, q, "foraging", "quest_follow_feathers", "Follow the Feathers", 1, 3.0, 10, new Drop("feather", 1, 1, 0.5));
            trail.Count = 60;

            var bait = Step(q, "bait_trail", QuestStepKind.Bring, "Bait the trail with 10 cooked shrimp", 150,
                "I left a trail of shrimp from the burrow to the coop. Whatever it is, it was hungry enough to sniff at it.",
                Say(you, "Whatever lives in that burrow eats well. Hens, mostly. I'll give it something easier to find."),
                Say("odda", "Shrimp? It'll stink the whole yard out. Fine. Anything."));
            bait.Items.Add(new ItemStack("shrimp", 10));
            bait.Button = "Hand in";

            var watch = Step(q, "stake_out", QuestStepKind.Node, "Stake out the coop (Thieving)", 200,
                "I hid in the straw until the thief came for the shrimp: a goblin, barely knee-high, with a sack bigger than he is.",
                Say(you, "Now I wait in the straw and keep very still."));
            watch.Node = QuestNode(c, q, "thieving", "quest_stake_out", "Stake out the Coop", 1, 3.0, 10, new Drop("coins", 1, 1), new Drop("bread", 1, 1, 0.1));
            watch.Count = 60;
            watch.KeyItem = "A sack of feathers";

            var grubb = c.AddQuestBoss(new MonsterDef { Id = "grubb", Name = "Grubb", Hitpoints = 90, MaxHit = 10, AttackLevel = 4, DefenceLevel = 3, AttackSeconds = 3.2 }, "town_outskirts");
            grubb.Drops.Add(new Drop("coins", 20, 60));
            grubb.Drops.Add(new Drop("bar_bronze", 1, 2));
            var fight = Step(q, "corner_grubb", QuestStepKind.Boss, "Corner the thief", 300,
                "I beat the goblin. His name is Grubb, and he says the hens were for his mum.",
                Say("grubb", "Not my shrimp! Finders keepers!"),
                Say(you, "And the hens?"),
                Say("grubb", "Also finders keepers!"));
            fight.Boss = grubb;

            var choice = Step(q, "grubb_choice", QuestStepKind.Choice, "Decide what to do with Grubb", 50, null,
                Say("grubb", "Don't tell the farmer. She has a pitchfork. I'll go away. Or I can work! I'm very good at finding eggs."),
                Say(you, "He could go home to the hills. Or Odda could use a hand who knows every hiding place in her yard."));
            var packing = new QuestChoice
            {
                Id = "packing", Label = "Send him packing", Hint = "Grubb goes home and the hens come back. +3% Cooking speed for good.",
                Journal = "I sent Grubb back to the hills. By morning, three of the hens had wandered home on their own.",
            };
            packing.Reward.SpeedSkillId = "cooking";
            packing.Reward.Speed = 0.03;
            var stay = new QuestChoice
            {
                Id = "stay", Label = "Let him stay as a farmhand", Hint = "Grubb works for Odda and gives you his lucky tooth: +2 accuracy, +2 strength (amulet).",
                Journal = "Grubb works for Odda now. He gave me his lucky tooth. He says it's lucky because it fell out on its own.",
            };
            stay.Reward.Items.Add(new ItemStack("grubbs_tooth", 1));
            choice.Choices.Add(packing);
            choice.Choices.Add(stay);

            Step(q, "back_to_odda", QuestStepKind.Talk, "Return to Odda", 100,
                "Back at the farm. Odda says I can gather feathers in her henhouse whenever I like.",
                Say("odda", "A goblin. A tiny one. Well. At least he's gone, and some of the girls found their own way home.", "packing"),
                Say("odda", "A goblin farmhand. He found nine eggs I didn't know I had, and he's eaten four of them.", "stay"),
                Say("grubb", "Only the small ones!", "stay"),
                Say("odda", "The henhouse is yours to pick over, feathers and all. Thank you.")).Button = "Farewell";
        }
    }
}
