using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
{
    /// <summary>Starter content: enough of each skill kind to exercise every system. Placeholder numbers.</summary>
    public static partial class ContentDb
    {
        /// <summary>Adds an area after the last one; it opens on <paramref name="unlockKills"/> kills in the area before.</summary>
        static AreaDef Area(GameContent c, string id, string name, int leagues, int unlockKills, string flavour, params string[] monsters)
        {
            var prev = c.AreaList.Count > 0 ? c.AreaList[c.AreaList.Count - 1] : null;
            var a = new AreaDef { Id = id, Name = name, Leagues = leagues, UnlockArea = prev, UnlockKills = prev != null ? unlockKills : 0, Flavour = flavour };
            a.MonsterIds.AddRange(monsters);
            return c.AddArea(a);
        }

        public static GameContent CreateDefault()
        {
            var c = new GameContent();

            // In order: each part uses what the ones before it added.
            var gearRecipes = Items(c);
            GatheringSkills(c);
            Dictionary<string, string> gatherHome;
            var gathered = GatherPrices(c, out gatherHome); // before processing: recipe prices built from raw materials use the new prices
            ProcessingSkills(c, gearRecipes);
            DevotionSkill(c); // after the skills whose goods it burns
            HerbloreSkill(c); // after Devotion: it brews its ash
            ConstructionSkill(c); // after the skills whose goods it builds with
            Combat(c);
            TrainingSupplies(c); // after the combat skills whose shop sections sell them
            Ribbons(c); // after the monsters: one ribbon each
            CartographyLinks(c); // after every skill: it links Cartography to Inscription, Sailing, Combat and the gathering skills
            SkillAbout(c); // after every skill: About text and Feeds links
            PetsAndShop(c);
            NodeGroups(c);

            // ---- Quests (after areas and skills: bosses live in an area, quest nodes in a skill) ----
            QuestContent(c);
            TutorialContent(c); // after the skills, monsters and NPCs it points at
            GatherYields(c, gathered, gatherHome); // after quests: their gathering nodes (Royal Oak, Copper Seam...) scale too
            RecipePace(c); // after the yields: a recipe's time follows how fast its inputs are gathered
            ForgePace(c); // after RecipePace: forging follows the (paced) smelting of its bars

            // Last, so every skill, monster, pet and quest above gets its achievements.
            Achievements.AddDefaults(c);

            Descriptions.Apply(c);
            return c;
        }

        // ---- Gathering yield (GameRules.GatherYield): gathering outpaces the processing that eats it ----
        // A raw material's guaranteed drop at a Woodcutting, Mining, Fishing or Foraging node is multiplied by the yield
        // for the node's level, and the item sells for its old price over the yield at its lowest node (at least 1),
        // so gathering's coins per hour stay about where they were (items already worth 1-2 can't drop that far: those
        // nodes earn more). Every side source (Sailing, Thieving, monsters, Farming, another gathering skill's node,
        // like Foraging's silverbark) gives as many more as the home skill's best node at its level gained, so it keeps
        // its 50-75% share (CONTENT_RULES); quest bosses, nests and map finds give as many more as the price fell.

        static readonly string[] GatherYieldSkills = { "woodcutting", "mining", "fishing", "foraging" };

        /// <summary>The yield a guaranteed drop of this item gets at a gathering node of this level.</summary>
        static double GatherYieldOf(string itemId, int level)
        {
            return GameRules.GatherYield(level) * (itemId == "coal" ? GameRules.GatherYieldCoal : 1);
        }

        static bool Guaranteed(Drop d) { return d.Chance >= 1 && d.OneOf == null && d.ItemId != "bird_nest"; }

        /// <summary>
        /// Reprices the raw materials of the gathering skills (run before processing, so recipe prices built from them
        /// follow). Returns how far each repriced item's price fell (old / new). Only nodes defined so far count: a later
        /// node's own item (charted mint, which Farming also grows) keeps its price and its yield.
        /// </summary>
        /// <param name="home">Each repriced item's home: the gathering skill of its lowest node (silverbark: Woodcutting,
        /// not Foraging's late thicket).</param>
        static Dictionary<string, double> GatherPrices(GameContent c, out Dictionary<string, string> home)
        {
            var lowest = new Dictionary<string, int>();
            var gatherHome = home = new Dictionary<string, string>();
            foreach (var skillId in GatherYieldSkills)
                foreach (var n in c.Skill(skillId).Nodes)
                    foreach (var d in n.Outputs)
                    {
                        int lvl;
                        if (Guaranteed(d) && (!lowest.TryGetValue(d.ItemId, out lvl) || n.LevelRequired < lvl))
                        {
                            lowest[d.ItemId] = n.LevelRequired;
                            gatherHome[d.ItemId] = skillId;
                        }
                    }
            var fell = new Dictionary<string, double>();
            foreach (var kv in lowest)
            {
                var it = c.Item(kv.Key);
                int old = it.SellValue;
                it.SellValue = Math.Max(1, (int)Math.Round(old / GatherYieldOf(kv.Key, kv.Value)));
                fell[kv.Key] = (double)old / it.SellValue;
            }
            return fell;
        }

        /// <summary>Multiplies every drop of a repriced item, everywhere (run once all content is in). Every factor is
        /// worked out from the content as written before any drop changes.</summary>
        static void GatherYields(GameContent c, Dictionary<string, double> fell, Dictionary<string, string> gatherHome)
        {
            var work = new List<KeyValuePair<List<Drop>, Func<string, double>>>();
            foreach (var s in c.SkillList)
                foreach (var n in s.Nodes)
                {
                    int level = n.LevelRequired;
                    string skillId = s.Id;
                    // The item's own skill: the yield for the node's level. Anyone else's node (Foraging's silverbark,
                    // Sailing, Thieving, Farming): as much more as the home skill's best node at that level gained.
                    work.Add(new KeyValuePair<List<Drop>, Func<string, double>>(n.Outputs, id =>
                        gatherHome[id] == skillId ? GatherYieldOf(id, level) : HomeGain(c, id, level, skillId)));
                }
            foreach (var m in c.MonsterList)
            {
                int level = Math.Max(1, m.CombatLevel);
                work.Add(new KeyValuePair<List<Drop>, Func<string, double>>(m.Drops, id => HomeGain(c, id, level, "combat")));
            }
            Func<string, double> byPrice = id => fell[id];
            foreach (var m in c.QuestBossList) work.Add(new KeyValuePair<List<Drop>, Func<string, double>>(m.Drops, byPrice));
            foreach (var p in c.PoiList) work.Add(new KeyValuePair<List<Drop>, Func<string, double>>(p.Reward, byPrice));
            foreach (var it in c.ItemList) if (it.Contents != null) work.Add(new KeyValuePair<List<Drop>, Func<string, double>>(it.Contents, byPrice));

            var factors = new List<double[]>();
            foreach (var w in work) factors.Add(Factors(w.Key, fell, w.Value));
            for (int i = 0; i < work.Count; i++) ScaleDrops(work[i].Key, factors[i]);
        }

        // ---- Recipe pace (GameRules.GatherAhead): at base, gathering stays a bit ahead of the processing that eats it ----

        /// <summary>
        /// Times every recipe that uses gathered materials off its inputs: its action takes GatherAhead times the seconds
        /// the best base node open at its level (or the lowest one, if none is open yet) needs to gather them, summed
        /// over its gathered inputs (other inputs, like bars, don't count). XP per action and an explicit proficiency XP
        /// scale with the time, so XP per hour stays as written. Quest nodes, plots, jewellery, totems (Totems.CraftSeconds) and Smithing's smelting (a gentle tier curve, written in
        /// ProcessingSkills) keep their times. Recipes from farm and pen goods take at least FishPaceSeconds; Fletching's
        /// bow stringing is set by StringPace.
        /// </summary>
        static void RecipePace(GameContent c)
        {
            var farm = FarmGoods(c);
            foreach (var s in c.SkillList)
            {
                if (Array.IndexOf(GatherYieldSkills, s.Id) >= 0) continue;
                bool farmSkill = s.Id == "farming" || s.Id == "husbandry";
                foreach (var n in s.Nodes)
                {
                    if (n.Inputs.Count == 0 || n.Plot || n.QuestId != null || IsSmelt(n) || IsJewellery(n) || IsTotem(n)) continue;
                    double gather = 0;
                    bool fromFarm = n.Butchers != null;
                    foreach (var i in n.Inputs)
                    {
                        double per = GatherSecondsPerItem(c, i.ItemId, n.LevelRequired);
                        if (per > 0) gather += i.Count * per;
                        if (farm.Contains(i.ItemId)) fromFarm = true;
                    }
                    double seconds = Math.Round(gather * GameRules.GatherAhead, 1);
                    // Farm and pen goods come slowly (a plot or pen at a time): their recipes take at least as long as
                    // cooking the fish of their level, so a harvest lasts.
                    if (fromFarm && !farmSkill) seconds = Math.Max(seconds, FishPaceSeconds(c, n.LevelRequired));
                    if (seconds <= 0) continue;
                    Repace(n, seconds);
                }
            }
            StringPace(c);
        }

        /// <summary>Sets a recipe's time, scaling its XP (and an explicit proficiency XP) so XP per hour stays as written.</summary>
        static void Repace(NodeDef n, double seconds)
        {
            double f = seconds / n.ActionSeconds;
            if (n.ProficiencyXp > 0) n.ProficiencyXp *= f;
            n.Xp = Math.Round(n.Xp * f, 1);
            n.ActionSeconds = seconds;
        }

        /// <summary>Items that come only from Farming and Husbandry (crops, herbs, eggs, milk, wool...) and the meat
        /// butchered from their animals. Items a gathering node also makes (feathers, foraged mint) don't count.</summary>
        static HashSet<string> FarmGoods(GameContent c)
        {
            var farm = new HashSet<string>();
            foreach (var s in c.SkillList)
                foreach (var n in s.Nodes)
                {
                    bool source = s.Id == "farming" || s.Id == "husbandry" ? n.Inputs.Count == 0 : n.Butchers != null;
                    if (!source) continue;
                    foreach (var d in n.Outputs)
                        if (d.Chance >= 1 && d.OneOf == null && d.ItemId != "coins" && GatherSecondsPerItem(c, d.ItemId, 99) <= 0)
                            farm.Add(d.ItemId);
                }
            return farm;
        }

        /// <summary>Seconds to cook the fish of this level: GatherAhead times the slowest plain fishing spot open (one fish
        /// a cast, not charted), so the curve only rises. Farm and pen recipes take at least this long.</summary>
        static double FishPaceSeconds(GameContent c, int level)
        {
            double slowest = 0;
            foreach (var n in c.Skill("fishing").Nodes)
            {
                if (n.LevelRequired > level || n.Inputs.Count > 0 || n.QuestId != null || n.RequiresQuest != null || n.RequiresCharted != '\0' || n.Outputs.Count == 0) continue;
                var d = n.Outputs[0];
                if (d.Chance < 1 || d.OneOf != null || d.Min != 1 || d.Max != 1) continue;
                slowest = Math.Max(slowest, n.ActionSeconds);
            }
            return Math.Round(slowest * GameRules.GatherAhead, 1);
        }

        /// <summary>Fletching strings a bow in as long as it takes to make a plank of the bow's wood (GatherAhead times one
        /// of its logs), so better bows take longer to string; XP per hour stays as written.</summary>
        static void StringPace(GameContent c)
        {
            var carvedFrom = new Dictionary<string, string>(); // unstrung bow -> its log
            foreach (var n in c.Skill("crafting").Nodes)
                foreach (var i in n.Inputs)
                    if (n.Outputs.Count > 0 && n.Outputs[0].ItemId.StartsWith("unstrung_", StringComparison.Ordinal) && i.ItemId.StartsWith("log_", StringComparison.Ordinal))
                        carvedFrom[n.Outputs[0].ItemId] = i.ItemId;
            foreach (var n in c.Skill("fletching").Nodes)
                foreach (var i in n.Inputs)
                {
                    string log;
                    if (!carvedFrom.TryGetValue(i.ItemId, out log)) continue;
                    Repace(n, Math.Round(GatherSecondsPerItem(c, log, n.LevelRequired) * GameRules.GatherAhead, 1));
                }
        }

        /// <summary>Crafting's totems keep their written time (Totems.CraftSeconds: 30s for plain wood up to 10 minutes for elderwood).</summary>
        static bool IsTotem(NodeDef n) { return n.Group == "Totems" || n.Group == "Bone Totems"; }
        static bool IsSmelt(NodeDef n) { return n.Id.StartsWith("smelt_", StringComparison.Ordinal); }
        /// <summary>Crafting's jewellery keeps its written 4s: one bar and one gem a piece, whatever the gem.</summary>
        static bool IsJewellery(NodeDef n) { return n.Group == "Jewellery" || n.Group == "Skilling Jewellery"; }

        /// <summary>
        /// Times and pays every Smithing recipe made from bars (gear, lockpicks, nails, workplaces) off smelting those
        /// bars: it takes GameRules.ForgeTime times the slowest bar's smelt time, plus GameRules.ForgeExtraBar of that per
        /// bar after the first, and pays each bar's smelting XP, so every bar gives the same XP whatever it becomes. The times and XP written
        /// on these recipes are placeholders. Quest nodes keep their own.
        /// </summary>
        static void ForgePace(GameContent c)
        {
            var smithing = c.Skill("smithing");
            var smelt = new Dictionary<string, NodeDef>();
            foreach (var n in smithing.Nodes)
                if (IsSmelt(n)) smelt[n.Outputs[0].ItemId] = n;
            foreach (var n in smithing.Nodes)
            {
                if (n.Inputs.Count == 0 || n.QuestId != null || IsSmelt(n)) continue;
                double slowest = 0, xp = 0;
                long bars = 0;
                bool allBars = true;
                foreach (var i in n.Inputs)
                {
                    NodeDef s;
                    if (!smelt.TryGetValue(i.ItemId, out s)) { allBars = false; break; }
                    slowest = Math.Max(slowest, s.ActionSeconds);
                    bars += i.Count;
                    xp += i.Count * s.Xp;
                }
                if (!allBars) continue;
                n.ActionSeconds = Math.Round(slowest * GameRules.ForgeTime * (1 + GameRules.ForgeExtraBar * (bars - 1)), 1);
                n.Xp = Math.Round(xp, 1);
            }
        }

        /// <summary>Seconds per item at the best base gathering node (no inputs, no quest) open at this level, else at the
        /// lowest one; 0 if no gathering node makes it for sure. Charted-land nodes (Royal Oak, Old-Growth Yew...) are a
        /// bonus for charting, so they only count for an item no other node makes (Marsh Herb Beds' mint).</summary>
        static double GatherSecondsPerItem(GameContent c, string itemId, int level)
        {
            double per = GatherSecondsPerItem(c, itemId, level, false);
            return per > 0 ? per : GatherSecondsPerItem(c, itemId, level, true);
        }

        static double GatherSecondsPerItem(GameContent c, string itemId, int level, bool charted)
        {
            double open = 0, lowest = 0;
            int lowestLevel = int.MaxValue;
            foreach (var skillId in GatherYieldSkills)
                foreach (var n in c.Skill(skillId).Nodes)
                {
                    if (n.Inputs.Count > 0 || n.QuestId != null || n.RequiresQuest != null || n.Outputs.Count == 0) continue;
                    if (!charted && n.RequiresCharted != '\0') continue;
                    var d = n.Outputs[0];
                    if (d.ItemId != itemId || d.OneOf != null || d.Chance < 1) continue;
                    double per = n.ActionSeconds / ((d.Min + d.Max) / 2.0);
                    if (n.LevelRequired <= level && (open == 0 || per < open)) open = per;
                    if (n.LevelRequired < lowestLevel || (n.LevelRequired == lowestLevel && per < lowest)) { lowestLevel = n.LevelRequired; lowest = per; }
                }
            return open > 0 ? open : lowest;
        }

        /// <summary>A skill is an item's home when one of its nodes with no inputs makes it as its main output.</summary>
        static bool IsHome(GameContent c, SkillDef s, string itemId)
        {
            foreach (var n in s.Nodes)
                if (!n.Plot && !n.Animal && n.Inputs.Count == 0 && n.Outputs.Count > 0 && n.Outputs[0].OneOf == null && n.Outputs[0].ItemId == itemId) return true;
            return false;
        }

        /// <summary>How much more of an item the best home node open at this level makes once yields apply (1 when
        /// there's no home node open: the side source is the only way then).</summary>
        static double HomeGain(GameContent c, string itemId, int level, string notSkill)
        {
            double before = HomeRate(c, itemId, level, notSkill, false);
            return before > 0 ? HomeRate(c, itemId, level, notSkill, true) / before : 1;
        }

        /// <summary>Per second of an item from the best node open at this level, with no inputs, of a home skill (not
        /// <paramref name="notSkill"/>, Sailing or Thieving); <paramref name="scaled"/>: once yields apply.</summary>
        static double HomeRate(GameContent c, string itemId, int level, string notSkill, bool scaled)
        {
            double best = 0;
            foreach (var s in c.SkillList)
            {
                if (s.Id == notSkill || s.Id == "sailing" || s.Id == "thieving" || !IsHome(c, s, itemId)) continue;
                bool yields = scaled && Array.IndexOf(GatherYieldSkills, s.Id) >= 0;
                foreach (var n in s.Nodes)
                {
                    if (n.Plot || n.Animal || n.Inputs.Count > 0 || n.LevelRequired > level) continue;
                    foreach (var o in n.Outputs)
                        if (o.OneOf == null && o.ItemId == itemId)
                            best = Math.Max(best, o.Chance * (o.Min + o.Max) / 2.0 / n.ActionSeconds * (yields ? GatherYieldOf(itemId, n.LevelRequired) : 1));
                }
            }
            return best;
        }

        /// <summary>Each drop's factor: for a repriced item <paramref name="factor"/>, a pool ("Random fish") the mean over
        /// its items (items that weren't repriced count as 1), anything else 1.</summary>
        static double[] Factors(List<Drop> drops, Dictionary<string, double> fell, Func<string, double> factor)
        {
            var fs = new double[drops.Count];
            for (int i = 0; i < drops.Count; i++)
            {
                var ids = drops[i].OneOf ?? new[] { drops[i].ItemId };
                double f = 0;
                foreach (var id in ids) f += id != null && fell.ContainsKey(id) ? factor(id) : 1;
                fs[i] = f / ids.Length;
            }
            return fs;
        }

        /// <summary>Gives each drop its factor times as many. A factor under 1.01 changes nothing (an item already worth
        /// 1 elsewhere: its price didn't fall).</summary>
        static void ScaleDrops(List<Drop> drops, double[] factors)
        {
            for (int i = 0; i < drops.Count; i++)
            {
                double f = factors[i];
                if (f < 1.01) continue;
                var d = drops[i];
                // Whole numbers whose mean stays as close as it can to the old mean times f.
                int min = Math.Max(1, (int)Math.Floor(d.Min * f));
                d.Max = Math.Max(min, (int)Math.Round((d.Min + d.Max) * f - min));
                d.Min = min;
                drops[i] = d;
            }
        }

        static TalentDef T(string id, string name, TalentEffect effect, double value)
        {
            return new TalentDef { Id = id, Name = name, Effect = effect, Value = value };
        }

        /// <summary>Lays talents out three to a column, top to bottom; each needs the one above. Ids get the skill's prefix.</summary>
        static void Tree(GameContent c, string skillId, params TalentDef[] talents)
        {
            for (int i = 0; i < talents.Length; i++)
            {
                var t = talents[i];
                t.Id = skillId + "_" + t.Id;
                t.SkillId = skillId;
                t.Col = i / 3;
                t.Row = i % 3;
                if (t.Row > 0) t.Requires = talents[i - 1].Id;
                c.AddTalent(t);
            }
        }

        /// <param name="tier">Armour tier (ArmourTiers) of a helmet, body or legs piece; 0 for anything else.</param>
        static ItemDef Wear(ItemDef it, EquipSlot slot, int accuracy, int strength, int defence, string skillId, int level, int tier = 0)
        {
            it.Equip = new EquipStats { Slot = slot, Accuracy = accuracy, Strength = strength, Defence = defence, SkillId = skillId, Level = level, ArmourTier = tier };
            return it;
        }

        static CosmeticDef Cosmetic(GameContent c, string id, string name, CosmeticSlot slot, long cost, string description, bool isDefault = false)
        {
            return c.AddCosmetic(new CosmeticDef { Id = id, Name = name, Slot = slot, Cost = cost, Description = description, IsDefault = isDefault });
        }

        static PetDef Pet(GameContent c, string id, string name, string skillId, string flavour)
        {
            if (!id.StartsWith("pet_")) id = "pet_" + id;
            return c.AddPet(new PetDef { Id = id, Name = name, SkillId = skillId, Flavour = flavour });
        }

        static ItemDef Item(GameContent c, string id, string name, ItemCategory cat, int value)
        {
            return c.AddItem(new ItemDef { Id = id, Name = name, Category = cat, SellValue = value });
        }

        /// <param name="verb">Work-scene clip verb (anim.py SKILL_VERB); <paramref name="phrase"/> starts the scene caption;
        /// <paramref name="sound"/> is the per-action effect (soundgen.py). Combat skills leave all three null.</param>
        static SkillDef Skill(GameContent c, string id, string name, SkillKind kind, string color,
            string verb = null, string phrase = null, string sound = null)
        {
            return c.AddSkill(new SkillDef { Id = id, Name = name, Kind = kind, Color = color, Verb = verb, Phrase = phrase, Sound = sound });
        }

        static NodeDef Node(SkillDef s, string id, string name, int level, double seconds, double xp, string output)
        {
            var n = s.AddNode(new NodeDef { Id = id, Name = name, LevelRequired = level, ActionSeconds = seconds, Xp = xp });
            n.Outputs.Add(new Drop(output));
            return n;
        }

        static Drop Coins(int min, int max) { return new Drop(ItemIds.Coins, min, max); }

        /// <summary>A pickpocket target: loot on success; on failure minHit..maxHit Stature lost (proficiency-weighted) and a stun.</summary>
        static NodeDef Mark(SkillDef s, string id, string name, int level, double seconds, double xp, int minHit, int maxHit, double stun, params Drop[] loot)
        {
            return Job(s, TheftKind.Pickpocket, id, name, level, seconds, xp, minHit, maxHit, stun, loot);
        }

        /// <summary>A Thieving node of any kind (TheftDef), filed under its kind's header.</summary>
        static NodeDef Job(SkillDef s, TheftKind kind, string id, string name, int level, double seconds, double xp, int minHit, int maxHit, double stun, params Drop[] loot)
        {
            var n = s.AddNode(new NodeDef { Id = id, Name = name, LevelRequired = level, ActionSeconds = seconds, Xp = xp, Group = TheftDef.Group(kind) });
            n.Outputs.AddRange(loot);
            n.Theft = new TheftDef { Kind = kind, MinHit = minHit, MaxHit = maxHit, StunSeconds = stun, Perception = Stealth.PerceptionFor(level) };
            return n;
        }

        /// <summary>A locked chest: like a mark, but every attempt uses up one lockpick (caught or not).</summary>
        static NodeDef Chest(SkillDef s, string id, string name, int level, double seconds, double xp, int minHit, int maxHit, double stun, string pick, params Drop[] loot)
        {
            var n = Job(s, TheftKind.Chest, id, name, level, seconds, xp, minHit, maxHit, stun, loot);
            n.Inputs.Add(new ItemStack(pick, 1));
            return n;
        }

        static NodeDef Recipe(SkillDef s, string id, string name, int level, double seconds, double xp, string output, params ItemStack[] inputs)
        {
            var n = Node(s, id, name, level, seconds, xp, output);
            n.Inputs.AddRange(inputs);
            return n;
        }
    }
}
