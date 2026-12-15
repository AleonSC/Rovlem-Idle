using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
{
    /// <summary>Starter content: enough of each skill kind to exercise every system. Placeholder numbers.</summary>
    public static partial class ContentDb
    {
        static AreaDef Area(GameContent c, string id, string name, int leagues, string unlockMonster, int unlockKills, string flavour, params string[] monsters)
        {
            var a = new AreaDef { Id = id, Name = name, Leagues = leagues, UnlockMonsterId = unlockMonster, UnlockKills = unlockKills, Flavour = flavour };
            a.MonsterIds.AddRange(monsters);
            return c.AddArea(a);
        }

        public static GameContent CreateDefault()
        {
            var c = new GameContent();

            // In order: each part uses what the ones before it added.
            var gearRecipes = Items(c);
            GatheringSkills(c);
            var gathered = GatherPrices(c); // before processing: recipe prices built from raw materials use the new prices
            ProcessingSkills(c, gearRecipes);
            Combat(c);
            CartographyLinks(c); // after every skill: it links Cartography to Inscription, Sailing, Combat and the gathering skills
            PetsAndShop(c);
            NodeGroups(c);

            // ---- Quests (after areas and skills: bosses live in an area, quest nodes in a skill) ----
            QuestContent(c);
            GatherYields(c, gathered); // after quests: their gathering nodes (Royal Oak, Copper Seam...) scale too

            // Last, so every skill, monster, pet and quest above gets its achievements.
            Achievements.AddDefaults(c);

            Descriptions.Apply(c);
            return c;
        }

        // ---- Gathering yield (GameRules.GatherYield): gathering outpaces the processing that eats it ----
        // A raw material's guaranteed drop at a Woodcutting, Mining, Fishing or Foraging node is multiplied by the yield
        // for the node's level, and the item sells for its old price over the yield at its lowest node (at least 1),
        // so gathering's coins per hour stay about where they were (items already worth 1-2 can't drop that far: those
        // nodes earn more). Sailing and Thieving give their materials as many more as the home skill's best node at
        // their level gained, so they stay at 50-75% of its rate (CONTENT_RULES); other sources (monster drops, nests, map finds) give as
        // many more as the price fell (old / new price), so they stay worth what they were.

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
        static Dictionary<string, double> GatherPrices(GameContent c)
        {
            var lowest = new Dictionary<string, int>();
            foreach (var skillId in GatherYieldSkills)
                foreach (var n in c.Skill(skillId).Nodes)
                    foreach (var d in n.Outputs)
                    {
                        int lvl;
                        if (Guaranteed(d) && (!lowest.TryGetValue(d.ItemId, out lvl) || n.LevelRequired < lvl)) lowest[d.ItemId] = n.LevelRequired;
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

        /// <summary>Multiplies every drop of a repriced item, everywhere (run once all content is in).</summary>
        static void GatherYields(GameContent c, Dictionary<string, double> fell)
        {
            var home = new HashSet<string>(GatherYieldSkills);
            // Sailing and Thieving first, while the home nodes are as they were: their share of the home rate holds.
            foreach (var s in c.SkillList)
                if (s.Id == "sailing" || s.Id == "thieving")
                    foreach (var n in s.Nodes)
                    {
                        int level = n.LevelRequired;
                        ScaleDrops(n.Outputs, fell, id => HomeRate(c, id, level, true) / Math.Max(1e-9, HomeRate(c, id, level, false)));
                    }
            foreach (var s in c.SkillList)
                if (home.Contains(s.Id))
                    foreach (var n in s.Nodes)
                    {
                        int level = n.LevelRequired;
                        ScaleDrops(n.Outputs, fell, id => GatherYieldOf(id, level));
                    }
            Func<string, double> byPrice = id => fell[id];
            foreach (var m in c.MonsterList) ScaleDrops(m.Drops, fell, byPrice);
            foreach (var m in c.QuestBossList) ScaleDrops(m.Drops, fell, byPrice);
            foreach (var p in c.PoiList) ScaleDrops(p.Reward, fell, byPrice);
            foreach (var it in c.ItemList) if (it.Contents != null) ScaleDrops(it.Contents, fell, byPrice);
        }

        /// <summary>Per second of an item from the best node open at this level, with no inputs, of any skill but Sailing
        /// and Thieving; <paramref name="scaled"/>: as it will be once <see cref="GatherYields"/> has run. With no such
        /// node the item's own yield at this level stands in (the rates' ratio is all that's used).</summary>
        static double HomeRate(GameContent c, string itemId, int level, bool scaled)
        {
            double best = 0;
            foreach (var s in c.SkillList)
            {
                if (s.Id == "sailing" || s.Id == "thieving") continue;
                bool home = Array.IndexOf(GatherYieldSkills, s.Id) >= 0;
                foreach (var n in s.Nodes)
                {
                    if (n.Plot || n.Inputs.Count > 0 || n.LevelRequired > level) continue;
                    foreach (var o in n.Outputs)
                        if (o.OneOf == null && o.ItemId == itemId)
                            best = Math.Max(best, o.Chance * (o.Min + o.Max) / 2.0 / n.ActionSeconds * (scaled && home ? GatherYieldOf(itemId, n.LevelRequired) : 1));
                }
            }
            return best > 0 ? best : scaled ? GatherYieldOf(itemId, level) : 1;
        }

        /// <summary>Gives each drop of a repriced item <paramref name="factor"/> times as many. A pool ("Random fish")
        /// takes the mean over its items; items that weren't repriced count as 1. A factor under 1.01 changes nothing
        /// (items already worth 1 elsewhere: their price didn't fall).</summary>
        static void ScaleDrops(List<Drop> drops, Dictionary<string, double> fell, Func<string, double> factor)
        {
            for (int i = 0; i < drops.Count; i++)
            {
                var d = drops[i];
                var ids = d.OneOf ?? new[] { d.ItemId };
                double f = 0;
                bool any = false;
                foreach (var id in ids)
                {
                    if (id == null || !fell.ContainsKey(id)) { f += 1; continue; }
                    any = true;
                    f += factor(id);
                }
                f /= ids.Length;
                if (!any || f < 1.01) continue;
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

        static ItemDef Wear(ItemDef it, EquipSlot slot, int accuracy, int strength, int defence, string skillId, int level)
        {
            it.Equip = new EquipStats { Slot = slot, Accuracy = accuracy, Strength = strength, Defence = defence, SkillId = skillId, Level = level };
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

        /// <summary>A pickpocket target: loot on success; on failure minHit..maxHit Stature lost (mastery-weighted) and a stun.</summary>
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
