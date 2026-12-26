using System;
using System.Collections.Generic;
using System.Globalization;
using Lemrov.Util;

namespace Lemrov.Save
{
    // Migrations: upgrade older saves step by step to CurrentVersion.
    public static partial class SaveSerializer
    {
        /// <summary>Key = version a save is at; the action upgrades it to key + 1 in place.</summary>
        static readonly Dictionary<int, Action<Dictionary<string, object>>> Migrations =
            new Dictionary<int, Action<Dictionary<string, object>>>
            {
                // v1 -> v2: statistics and pets. Seed the logs from what the profile already has, so items
                // in the bank count as found and skill XP shows in the statistics.
                [1] = d =>
                {
                    var stats = new Dictionary<string, object>();
                    var bank = Json.GetArray(d, "bank");
                    if (bank != null)
                        foreach (var o in bank)
                        {
                            var e = o as Dictionary<string, object>;
                            var id = Json.GetString(e, "id");
                            if (id != null) stats[Stat.ItemGained(id)] = (double)Json.GetLong(e, "n");
                        }
                    var skills = Json.GetObject(d, "skills");
                    if (skills != null)
                        foreach (var kv in skills)
                            stats[Stat.SkillXp(kv.Key)] = Json.GetDouble(kv.Value as Dictionary<string, object>, "xp");
                    d["stats"] = stats;
                    d["pets"] = new Dictionary<string, object>();
                },
                // v2 -> v3: every queue step has a time, and the whole queue fits in 24 hours. "N minutes" steps
                // keep their time; other steps get an hour and keep their limit as an early stop. Steps past
                // the 24 hours are shortened, or dropped once nothing is left.
                [2] = d =>
                {
                    double left = QueueEntry.MaxTotalMinutes * 60.0;
                    var active = Json.GetObject(d, "queueActive");
                    if (active != null) { MigrateQueueStep(active); left -= Math.Max(0, Json.GetDouble(active, "minutes") * 60 - Json.GetDouble(active, "elapsed")); }
                    var queue = Json.GetArray(d, "queue");
                    if (queue == null) return;
                    var kept = new List<object>();
                    foreach (var o in queue)
                    {
                        var e = o as Dictionary<string, object>;
                        if (e == null) continue;
                        MigrateQueueStep(e);
                        long m = Math.Min(Json.GetLong(e, "minutes"), (long)Math.Floor(left / 60));
                        if (m < 1) continue;
                        e["minutes"] = m;
                        left -= m * 60;
                        kept.Add(e);
                    }
                    d["queue"] = kept;
                },
                // v3 -> v4: Attack, Strength and Defence merge into Melee. Their XP adds up (nobody loses progress),
                // and so do their statistics. Their pets and level achievements become Melee's (earliest kept, so no
                // reward is paid twice), history columns merge, and the combat style is dropped.
                [3] = d =>
                {
                    var skills = Json.GetObject(d, "skills");
                    if (skills != null)
                    {
                        double xp = 0;
                        bool any = false;
                        foreach (var id in OldMeleeSkills)
                        {
                            object o;
                            if (!skills.TryGetValue(id, out o)) continue;
                            xp += Json.GetDouble(o as Dictionary<string, object>, "xp");
                            skills.Remove(id);
                            any = true;
                        }
                        if (any) skills[SkillIds.Melee] = new Dictionary<string, object> { { "xp", xp }, { "mastery", new Dictionary<string, object>() } };
                    }

                    var stats = Json.GetObject(d, "stats");
                    if (stats != null)
                        foreach (var key in new List<string>(stats.Keys))
                            foreach (var id in OldMeleeSkills)
                            {
                                if (!key.StartsWith("skill.", StringComparison.Ordinal) || !key.EndsWith("." + id, StringComparison.Ordinal)) continue;
                                string melee = key.Substring(0, key.Length - id.Length) + SkillIds.Melee;
                                object prev;
                                stats[melee] = (stats.TryGetValue(melee, out prev) ? Num(prev) : 0) + Num(stats[key]);
                                stats.Remove(key);
                            }

                    var pets = Json.GetObject(d, "pets");
                    if (pets != null) MergeEarliest(pets, "pet_", "", "found");
                    var ach = Json.GetObject(d, "achievements");
                    if (ach != null)
                        foreach (var lvl in new[] { 10, 25, 50, 75, 99 }) MergeEarliest(ach, "lvl_", "_" + lvl, null);

                    var hist = Json.GetObject(d, "history");
                    var ids = hist != null ? Json.GetArray(hist, "skills") : null;
                    if (ids != null)
                    {
                        // Column i of a sample row is at 4 + i. Old columns add into the first one, renamed to melee.
                        int into = -1;
                        var drop = new List<int>();
                        for (int i = 0; i < ids.Count; i++)
                            if (Array.IndexOf(OldMeleeSkills, ids[i] as string) >= 0) { if (into < 0) into = i; else drop.Add(i); }
                        if (into >= 0)
                        {
                            ids[into] = SkillIds.Melee;
                            var rows = Json.GetArray(hist, "samples");
                            if (rows != null)
                                foreach (var o in rows)
                                {
                                    var r = o as List<object>;
                                    if (r == null || 4 + into >= r.Count) continue;
                                    double sum = Num(r[4 + into]);
                                    foreach (int i in drop) if (4 + i < r.Count) sum += Num(r[4 + i]);
                                    r[4 + into] = sum;
                                    for (int k = drop.Count - 1; k >= 0; k--) if (4 + drop[k] < r.Count) r.RemoveAt(4 + drop[k]);
                                }
                            for (int k = drop.Count - 1; k >= 0; k--) ids.RemoveAt(drop[k]);
                        }
                    }

                    var combat = Json.GetObject(d, "combat");
                    if (combat != null) combat.Remove("style");
                },
                // v4 -> v5: Hitpoints starts at level 1 (100 HP a level) instead of 10 (10 HP a level).
                // Take away the old free start so only XP earned by fighting is kept.
                [4] = d =>
                {
                    var skills = Json.GetObject(d, "skills");
                    var hp = skills != null ? Json.GetObject(skills, SkillIds.Hitpoints) : null;
                    if (hp == null) return;
                    hp["xp"] = Math.Max(0, Json.GetDouble(hp, "xp") - XpTable.XpForLevel(GameRules.OldStartingHitpointsLevel));
                },
                // v5 -> v6: bird nests are searched from the bank, so the Crafting node that did it is gone. An action
                // or queue step on it is dropped (you go idle), and so is its proficiency. Crafting XP earned is kept.
                [5] = d =>
                {
                    const string node = "search_bird_nest";
                    var a = Json.GetObject(d, "action");
                    if (a != null && Json.GetString(a, "node") == node) d.Remove("action");
                    var active = Json.GetObject(d, "queueActive");
                    if (active != null && Json.GetString(active, "node") == node) d.Remove("queueActive");
                    var queue = Json.GetArray(d, "queue");
                    if (queue != null) queue.RemoveAll(o => Json.GetString(o as Dictionary<string, object>, "node") == node);
                    var skills = Json.GetObject(d, "skills");
                    var crafting = skills != null ? Json.GetObject(skills, "crafting") : null;
                    var proficiency = crafting != null ? Json.GetObject(crafting, "mastery") : null;
                    if (proficiency != null) proficiency.Remove(node);
                },
                // v6 -> v7: bark has three tiers. Oak and Yew Bark become Inscription Bark (the middle tier), Elder Bark
                // becomes Silverbark (the high one): bank, recipe picks and item statistics.
                [6] = d =>
                {
                    var bank = Json.GetArray(d, "bank");
                    if (bank != null)
                        foreach (var o in bank)
                        {
                            var e = o as Dictionary<string, object>;
                            string to;
                            if (e != null && OldBark.TryGetValue(Json.GetString(e, "id") ?? "", out to)) e["id"] = to;
                        }
                    var mats = Json.GetObject(d, "materials");
                    if (mats != null)
                        foreach (var key in new List<string>(mats.Keys))
                        {
                            string to;
                            if (OldBark.TryGetValue(mats[key] as string ?? "", out to)) mats[key] = to;
                        }
                    var stats = Json.GetObject(d, "stats");
                    if (stats != null)
                        foreach (var key in new List<string>(stats.Keys))
                            foreach (var kv in OldBark)
                            {
                                if (!key.StartsWith("item.", StringComparison.Ordinal) || !key.EndsWith("." + kv.Key, StringComparison.Ordinal)) continue;
                                string into = key.Substring(0, key.Length - kv.Key.Length) + kv.Value;
                                object prev;
                                stats[into] = (stats.TryGetValue(into, out prev) ? Num(prev) : 0) + Num(stats[key]);
                                stats.Remove(key);
                            }
                },
                // v7 -> v8: glyphs come in tiers (basic, combination, top); Frost is gone.
                [7] = RetireFrost,
                // v8 -> v9: careers (Ranks.cs). The ranks a profile has earned need content (levels, hires), so
                // the save is marked and Game seeds them once on load (Ranks.SeedOldSave).
                [8] = d => { d["seedRanks"] = true; },
                // v9 -> v10: totems are worn in the gear pockets. The active skilling totem goes in the first free pocket,
                // then the combat one, each a stack of one with its charges left; with no free pocket it goes back to the bank.
                [9] = d =>
                {
                    var gear = Json.GetObject(d, "equipment");
                    if (gear == null) d["equipment"] = gear = new Dictionary<string, object>();
                    var stacks = new Dictionary<string, object>();
                    var tot = Json.GetObject(d, "totems");
                    foreach (var kind in new[] { "Skilling", "Combat" })
                    {
                        var e = tot != null ? Json.GetObject(tot, kind) : null;
                        var id = Json.GetString(e, "item");
                        long charges = e != null ? Json.GetLong(e, "charges") : 0;
                        if (id == null || charges <= 0) continue;
                        string slot = !gear.ContainsKey("Pocket") ? "Pocket" : !gear.ContainsKey("Pocket2") ? "Pocket2" : null;
                        if (slot != null)
                        {
                            gear[slot] = id;
                            stacks[slot] = new Dictionary<string, object> { { "n", 1L }, { "charges", charges } };
                            continue;
                        }
                        var bank = Json.GetArray(d, "bank");
                        if (bank == null) d["bank"] = bank = new List<object>();
                        bank.Add(new Dictionary<string, object> { { "id", id }, { "n", 1L } });
                    }
                    d.Remove("totems");
                    d["totemStacks"] = stacks;
                },
                // v10 -> v11: stringing bows and arrows moved from Crafting to the new Fletching skill (craft_X -> fletch_X).
                [10] = MoveArrowsToFletching,
                // v11 -> v12: loadouts you don't wear hold their items instead of noting them.
                [11] = HoldLoadoutItems,
                // v12 -> v13: Crafting carves blank staves (craft_staff_X -> craft_blank_staff_X); Inscription finishes them.
                [12] = BlankStaves,
                // v13 -> v14: Farming's plots stop being one per crop and become a field of plots you plant crops in.
                [13] = FarmField,
                [14] = FarmerRank,
                // v15 -> v16: Farming's field grows to three tiers of plots, each plot unlocked on its own; a farmhand's
                // picking jobs become chores.
                [15] = FarmTiers,
                // v16 -> v17: the paid themes are gone; players colour the interface themselves for free.
                [16] = FreeThemes,
                // v17 -> v18: mastery is renamed Proficiency (save key, achievement and talent ids).
                [17] = RenameMastery,
                // v18 -> v19: Mining's Sapphire Geode is gone (armour went to ten tiers and its level went to Starsteel).
                [18] = RetireGeode,
                // v19 -> v20: the Golden Ram is the Sheep's bred rare now; the Bison takes its place in the large pen.
                [19] = d => { var moved = (Dictionary<string, object>)Remap(d, RamMoves); d.Clear(); foreach (var kv in moved) d[kv.Key] = kv.Value; },
                // v20 -> v21: nails are smithed now (Construction's build_nails_X becomes Smithing's smith_nails_X).
                [20] = NailsToSmithing,
                // v21 -> v22: totems lose their tiers: one totem per wood (totem_oak_3 becomes totem_oak).
                [21] = OneTotemPerWood,
                // v22 -> v23: Cartography's spyglass tool upgrades become spyglass items worn in its gear set.
                [22] = SpyglassesToGear,
                // v23 -> v24: the world map grows to 60x45 with the old map (Homeland) in its middle: tile numbers move.
                [23] = BigWorldMap,
                // v24 -> v25: Construction is learned at the Abandoned Shack (Shack.cs). Anyone who already trained it or
                // furnished a house keeps it: the shack counts as explored and fully repaired.
                [24] = ShackForBuilders,
                // v25 -> v26: node proficiency is earned faster (99 in GameRules.NodeProficiencyHours). Old XP scales by
                // the same factor, as if it had been earned at the new rate: node levels rise, the skill's percent stays.
                [25] = FasterNodeProficiency,
                // v26 -> v27: button cosmetics leave the game; the ones owned are refunded. Outfits and look weapons, free
                // until now, are bought: the ones worn stay yours.
                [26] = d => { RefundButtonLooks(d); KeepWornLook(d); },
                // v27 -> v28: the graphs' samples list only the skills whose XP moved, not every skill every time.
                [27] = PackHistory,
                [28] = KeepOpenedNodes,
                // v29 -> v30: Archery's leather tiers are the owner's list: some sets moved tier, three are gone, three are new.
                [29] = LeatherTiersMoved,
                // v30 -> v31: Sorcery's robes are named for the fabric they're made of, one a tier.
                [30] = RobesRenamed,
                // v31 -> v32: every basic set is made from something you gather: seven sets are replaced, and Wool and the new Thistledown
                // take tiers 3 and 4.
                [31] = SetsFromSkilling,
                // v32 -> v33: the Crocskin set has boots of its own, so Hunter's pair is the Mirecroc Boots.
                [32] = MirecrocBoots,
                // v33 -> v34: ranks are bought in the Shop, so the things they were claimed with are no items any more.
                [33] = RankThingsSold,
                // v34 -> v35: parchment is made at Cartography's Map table, not by Inscription.
                [34] = ParchmentToCartography,
            };

        /// <summary>v34 -> v35: Inscription's inscribe_parchment is Cartography's draw_parchment, from level 25. Its proficiency, picked
        /// bark and statistics follow it, and so does work on it (running or queued) if Cartography is that far; if not, the work
        /// is dropped. Inscription XP earned from it stays. (No daily task ever asked for it.)</summary>
        static void ParchmentToCartography(Dictionary<string, object> d)
        {
            const string from = "inscribe_parchment", to = "draw_parchment", skillId = "cartography";
            var skills = Json.GetObject(d, "skills");
            var carto = skills != null ? Json.GetObject(skills, skillId) : null;
            bool open = XpTable.LevelForXp(carto != null ? Json.GetDouble(carto, "xp") : 0) >= 25;
            // True when it was work on parchment that can't go on.
            Predicate<object> drop = o =>
            {
                var e = o as Dictionary<string, object>;
                if (e == null || Json.GetString(e, "node") != from) return false;
                e["node"] = to;
                e["skill"] = skillId;
                return !open;
            };
            foreach (var key in new[] { "action", "lastAction", "queueActive" })
                if (drop(Json.GetObject(d, key))) d.Remove(key);
            var queue = Json.GetArray(d, "queue");
            if (queue != null) queue.RemoveAll(drop);

            var inscription = skills != null ? Json.GetObject(skills, "inscription") : null;
            var proficiency = inscription != null ? Json.GetObject(inscription, "proficiency") : null;
            if (proficiency != null && proficiency.ContainsKey(from))
            {
                if (carto == null) skills[skillId] = carto = new Dictionary<string, object> { { "xp", 0.0 } };
                var into = Json.GetObject(carto, "proficiency");
                if (into == null) carto["proficiency"] = into = new Dictionary<string, object>();
                into[to] = proficiency[from];
                proficiency.Remove(from);
            }
            var mats = Json.GetObject(d, "materials");
            if (mats != null && mats.ContainsKey(from)) { mats[to] = mats[from]; mats.Remove(from); }
            var stats = Json.GetObject(d, "stats");
            if (stats != null)
                foreach (var key in new List<string>(stats.Keys))
                    if (key.StartsWith("node.", StringComparison.Ordinal) && key.EndsWith("." + from, StringComparison.Ordinal))
                        AddInto(stats, key, key.Substring(0, key.Length - from.Length) + to);
        }

        /// <summary>A thing a rank was claimed with up to v33: whose rank it was, and what the bank paid for one.</summary>
        sealed class OldRankThing
        {
            public string Id, Skill, Recipe;
            public int Rank;
            public long Value;
            public OldRankThing(string id, string skill, long value, bool smithed = false, int rank = 1)
            {
                Id = id; Skill = skill; Value = value; Rank = rank; Recipe = (smithed ? "smith_" : "craft_") + id;
            }
        }

        /// <summary>v33 -> v34: the 20 rank items and their recipes are gone; the Shop sells the ranks. Ranks held stay. One of the
        /// next rank's thing in the bank claims that rank if its level (40, 60) is reached; if not, it is kept as "rankThings",
        /// and the rank costs nothing when it is. The rest are paid out at what they sold for. Work on a recipe that's gone,
        /// running, queued or asked for by a daily task, is dropped.</summary>
        static void RankThingsSold(Dictionary<string, object> d)
        {
            var things = new[]
            {
                new OldRankThing("logging_camp", "woodcutting", 150), new OldRankThing("mine_cart", "mining", 200, true), new OldRankThing("rowboat", "fishing", 200),
                new OldRankThing("foragers_basket", "foraging", 60), new OldRankThing("hunting_blind", "hunter", 180), new OldRankThing("crowbar", "thieving", 150, true),
                new OldRankThing("bellows", "smithing", 120), new OldRankThing("iron_stove", "cooking", 160, true), new OldRankThing("tool_chest", "crafting", 70, true),
                new OldRankThing("scribes_desk", "inscription", 180), new OldRankThing("fletchers_bench", "fletching", 160), new OldRankThing("wheelbarrow", "farming", 140, true),
                new OldRankThing("hay_rack", "husbandry", 150), new OldRankThing("altar", "devotion", 220), new OldRankThing("apothecary_table", "herblore", 190),
                new OldRankThing("arcane_lectern", "arcana", 210), new OldRankThing("carpenters_bench", "construction", 200), new OldRankThing("raft", "cartography", 250),
                new OldRankThing("skiff", "sailing", 400), new OldRankThing("ship", "sailing", 2500, false, 2), // after the skiff: both can be claimed in one go
            };
            var bank = Json.GetArray(d, "bank");
            var skills = Json.GetObject(d, "skills");
            var ranks = Json.GetObject(d, "ranks");
            if (ranks == null) d["ranks"] = ranks = new Dictionary<string, object>();
            var kept = new List<object>();
            long coins = 0;
            foreach (var t in things)
            {
                long have = 0;
                if (bank != null)
                    foreach (var o in bank)
                    {
                        var e = o as Dictionary<string, object>;
                        if (e != null && Json.GetString(e, "id") == t.Id) have += Math.Max(0, Json.GetLong(e, "n"));
                    }
                if (have == 0) continue;
                long held = Json.GetLong(ranks, t.Skill);
                if (held < t.Rank)
                {
                    have--;
                    var skill = skills != null ? Json.GetObject(skills, t.Skill) : null;
                    int level = XpTable.LevelForXp(skill != null ? Json.GetDouble(skill, "xp") : 0);
                    if (held == t.Rank - 1 && level >= (t.Rank == 1 ? 40 : 60)) ranks[t.Skill] = (long)t.Rank;
                    else kept.Add(t.Id);
                }
                coins += have * t.Value;
            }
            if (kept.Count > 0) d["rankThings"] = kept;
            var ids = new HashSet<string>();
            var recipes = new HashSet<string>();
            foreach (var t in things) { ids.Add(t.Id); recipes.Add(t.Recipe); }
            RetireItems(d, ids);
            RetireNodes(d, recipes);
            AddCoins(d, coins);
        }

        /// <summary>Takes items that left the game out of the bank, its tabs, order and marks, and the statistics.</summary>
        static void RetireItems(Dictionary<string, object> d, HashSet<string> ids)
        {
            Func<object, bool> gone = o => o is string && ids.Contains((string)o);
            var bank = Json.GetArray(d, "bank");
            if (bank != null) bank.RemoveAll(o => gone(Json.GetString(o as Dictionary<string, object>, "id")));
            foreach (var key in new[] { "locked", "sellSeen", "bankSeen", "bankOrder", "bankPlaceholderItems" })
            {
                var list = Json.GetArray(d, key);
                if (list != null) list.RemoveAll(o => gone(o));
            }
            var tabs = Json.GetArray(d, "bankTabs");
            if (tabs != null)
                foreach (var o in tabs)
                {
                    var tab = o as Dictionary<string, object>;
                    if (tab == null) continue;
                    var items = Json.GetArray(tab, "items");
                    if (items != null) items.RemoveAll(i => gone(i));
                    if (gone(Json.GetString(tab, "icon"))) tab["icon"] = null; // its first item's picture
                }
            DropStats(d, "item.", ids);
            DropStats(d, "dev.spawned.", ids);
        }

        /// <summary>Drops nodes and recipes that left the game: the work on them (you go idle), daily tasks, their proficiency, picked
        /// material and statistics. XP and what they made stay.</summary>
        static void RetireNodes(Dictionary<string, object> d, HashSet<string> nodes)
        {
            Func<object, string, bool> on = (o, key) => { string id = Json.GetString(o as Dictionary<string, object>, key); return id != null && nodes.Contains(id); };
            foreach (var key in new[] { "action", "lastAction", "queueActive" })
                if (on(Json.GetObject(d, key), "node")) d.Remove(key);
            var queue = Json.GetArray(d, "queue");
            if (queue != null) queue.RemoveAll(o => on(o, "node"));
            var daily = Json.GetObject(d, "daily");
            var tasks = daily != null ? Json.GetArray(daily, "tasks") : null;
            if (tasks != null) tasks.RemoveAll(o => on(o, "target"));
            var skills = Json.GetObject(d, "skills");
            if (skills != null)
                foreach (var kv in skills)
                {
                    var proficiency = Json.GetObject(kv.Value as Dictionary<string, object>, "proficiency");
                    if (proficiency != null) foreach (var id in nodes) proficiency.Remove(id);
                }
            var mats = Json.GetObject(d, "materials");
            if (mats != null) foreach (var id in nodes) mats.Remove(id);
            DropStats(d, "node.", nodes);
        }

        /// <summary>Drops the statistics "prefix(...)id" for these ids.</summary>
        static void DropStats(Dictionary<string, object> d, string prefix, HashSet<string> ids)
        {
            var stats = Json.GetObject(d, "stats");
            if (stats == null) return;
            foreach (var key in new List<string>(stats.Keys))
                if (key.StartsWith(prefix, StringComparison.Ordinal) && ids.Contains(key.Substring(key.LastIndexOf('.') + 1))) stats.Remove(key);
        }

        /// <summary>v29 -> v30: every piece of leather becomes the piece worn at the same level now (Studded is Hard Leather, Hard
        /// Leather is Snakeskin, ...), so nobody's gear gets weaker, wherever the save names it: bank, worn, loadouts, proficiency,
        /// statistics. One pass, so the moves don't chain. Hides stay what they are; the Tanned Hide is the Fox Pelt. What you
        /// were crafting, or had queued, stays with the hide it takes if that set still exists (Hard Leather, Frostfur).</summary>
        static void LeatherTiersMoved(Dictionary<string, object> d)
        {
            var moves = new Dictionary<string, string> { { "hide_tanned", "hide_fox" } };
            foreach (var t in new[] {
                new { From = "studded", To = "hardleather" }, new { From = "hardleather", To = "snakeskin" }, new { From = "bogleather", To = "pigskin" },
                new { From = "scaleleather", To = "frostfur" }, new { From = "frostfur", To = "shadowhide" } })
                foreach (var piece in new[] { "_coif", "_chaps", "_body" })
                {
                    moves[t.From + piece] = t.To + piece;
                    moves["craft_" + t.From + piece] = "craft_" + t.To + piece;
                }
            MoveIds(d, moves, "craft_hardleather_", "craft_frostfur_");
        }

        /// <summary>Renames ids everywhere in a save, in one pass so moves don't chain. What you are doing, did last or have queued keeps a
        /// recipe whose id starts with one of <paramref name="keepWork"/>: the set still exists and still takes the material you have for it.</summary>
        static void MoveIds(Dictionary<string, object> d, Dictionary<string, string> moves, params string[] keepWork)
        {
            Func<List<Dictionary<string, object>>> work = () =>
            {
                var list = new List<Dictionary<string, object>> { Json.GetObject(d, "action"), Json.GetObject(d, "lastAction"), Json.GetObject(d, "queueActive") };
                var queue = Json.GetArray(d, "queue");
                if (queue != null) foreach (var o in queue) list.Add(o as Dictionary<string, object>);
                return list;
            };
            var kept = new List<string>();
            foreach (var w in work())
            {
                string node = Json.GetString(w, "node");
                kept.Add(node != null && Array.Exists(keepWork, k => node.StartsWith(k, StringComparison.Ordinal)) ? node : null);
            }
            var moved = (Dictionary<string, object>)Remap(d, moves);
            d.Clear();
            foreach (var kv in moved) d[kv.Key] = kv.Value;
            var after = work(); // Remap copies: the same work, in the same order
            for (int i = 0; i < after.Count; i++) if (kept[i] != null) after[i]["node"] = kept[i];
        }

        /// <summary>v30 -> v31: every robe becomes the one worn at the same level now (Apprentice is Linen ... Void is Phoenix; Astral kept its
        /// name), wherever the save names it, and so does its recipe. Glyphs, cloth and wool stay what they are.</summary>
        static void RobesRenamed(Dictionary<string, object> d)
        {
            var moves = new Dictionary<string, string>();
            foreach (var t in new[] {
                new { From = "apprentice", To = "linen" }, new { From = "initiate", To = "cotton" }, new { From = "adept", To = "shroud" },
                new { From = "scholar", To = "wool" }, new { From = "mystic", To = "spidersilk" }, new { From = "sage", To = "harpy" },
                new { From = "arcane", To = "mothsilk" }, new { From = "archmage", To = "wispweave" }, new { From = "void", To = "phoenix" } })
                foreach (var piece in new[] { "_hat", "_robe_bottom", "_robe_top" })
                {
                    moves[t.From + piece] = t.To + piece;
                    moves["craft_" + t.From + piece] = "craft_" + t.To + piece;
                }
            MoveIds(d, moves);
        }

        /// <summary>v31 -> v32: every piece of leather or robe becomes the one worn at the same level now (Shroud is Wool, Wool is
        /// Thistledown, Troll Hide is Crocskin ...), so nobody's gear gets weaker. The materials that made only a set that's gone become
        /// their tier's new one; troll, wyvern and drake hides are still used, and stay. Wool being sewn, or queued, stays Wool: its cloth does.</summary>
        static void SetsFromSkilling(Dictionary<string, object> d)
        {
            var moves = new Dictionary<string, string>
            {
                { "cloth_shroud", "cloth_wool" }, { "cloth_spider", "cloth_lotus" }, { "cloth_harpy", "cloth_seasilk" }, { "cloth_wisp", "cloth_nightbloom" },
                { "cloth_phoenix", "cloth_ember" }, { "hide_scale", "hide_stone" },
            };
            foreach (var t in new[] {
                new { From = "trollhide", To = "crocskin", Robe = false }, new { From = "wyvernhide", To = "stonehide", Robe = false }, new { From = "drakehide", To = "mammoth", Robe = false },
                new { From = "shroud", To = "wool", Robe = true }, new { From = "wool", To = "thistledown", Robe = true }, new { From = "spidersilk", To = "lotus", Robe = true },
                new { From = "harpy", To = "seasilk", Robe = true }, new { From = "wispweave", To = "nightbloom", Robe = true }, new { From = "phoenix", To = "emberweave", Robe = true } })
                foreach (var piece in t.Robe ? new[] { "_hat", "_robe_bottom", "_robe_top" } : new[] { "_coif", "_chaps", "_body" })
                {
                    moves[t.From + piece] = t.To + piece;
                    moves["craft_" + t.From + piece] = "craft_" + t.To + piece;
                }
            MoveIds(d, moves, "craft_wool_");
        }

        /// <summary>v32 -> v33: Hunter's Crocskin Boots are the Mirecroc Boots, wherever the save names them, and so is their recipe.</summary>
        static void MirecrocBoots(Dictionary<string, object> d)
        {
            MoveIds(d, new Dictionary<string, string> { { "crocskin_boots", "mirecroc_boots" }, { "craft_crocskin_boots", "craft_mirecroc_boots" } });
        }

        /// <summary>v28 -> v29: six nodes became hidden finds on one map tile each (NodeDef.HiddenTile). Charting enough of
        /// their land used to open them: a save that had done so keeps them ("map.kept").</summary>
        static void KeepOpenedNodes(Dictionary<string, object> d)
        {
            var map = Json.GetObject(d, "map");
            var charted = map != null ? Json.GetArray(map, "charted") : null;
            if (charted == null) return;
            var count = new Dictionary<char, int>();
            foreach (var o in charted)
            {
                if (!(o is long) || !WorldMap.InRange((int)(long)o)) continue;
                char land = WorldMap.At((int)(long)o);
                int n;
                count.TryGetValue(land, out n);
                count[land] = n + 1;
            }
            var kept = new List<object>();
            foreach (var was in new[] {
                new { Id = "rock_copper_seam", Land = 'C', Tiles = 5 }, new { Id = "tree_royal_oak", Land = 'F', Tiles = 12 },
                new { Id = "marsh_herb_beds", Land = 'M', Tiles = 10 }, new { Id = "spot_mirror_deeps", Land = 'L', Tiles = 6 },
                new { Id = "tree_old_growth_yew", Land = 'P', Tiles = 10 }, new { Id = "rock_starfall_seam", Land = 'X', Tiles = 2 } })
            {
                int n;
                if (count.TryGetValue(was.Land, out n) && n >= was.Tiles) kept.Add(was.Id);
            }
            map["kept"] = kept;
        }

        /// <summary>v26 -> v27: every button look owned gives back what the shop charged for it.</summary>
        static void RefundButtonLooks(Dictionary<string, object> d)
        {
            var prices = new Dictionary<string, long>
            {
                { "button_classic", 0 }, { "button_gilded", 50000 }, { "button_wax_seal", 75000 }, { "button_stone", 50000 }, { "button_scroll", 75000 },
                { "button_iron", 75000 }, { "button_rune", 150000 }, { "button_neon_outline", 150000 }, { "button_neon_fill", 150000 },
                { "button_neon_trail", 200000 }, { "button_glitch", 150000 }, { "button_pixel", 75000 }, { "button_shine", 100000 },
            };
            var cos = Json.GetObject(d, "cosmetics");
            if (cos == null) return;
            var equipped = Json.GetObject(cos, "equipped");
            if (equipped != null) equipped.Remove("Button");
            AddCoins(d, TakeCosmetics(cos, prices));
        }

        /// <summary>v26 -> v27: the outfit and look weapon worn when they became cosmetics to buy are owned. (Gravecloth is the
        /// Reaper's Hall's relic, a mastery outfit comes with level 99, and the defaults are always owned.)</summary>
        static void KeepWornLook(Dictionary<string, object> d)
        {
            var worn = new List<object>();
            var outfit = CharacterLooks.FindOutfit(Json.GetString(d, "outfit"));
            var weapon = CharacterLooks.FindWeapon(Json.GetString(d, "lookWeapon"));
            if (outfit != null && !outfit.IsMastery && outfit.Id != ReaperHall.HoodOutfit) worn.Add(CosmeticDef.OutfitPrefix + outfit.Id);
            if (weapon != null && weapon.Id != CharacterLooks.ToolWeapon) worn.Add(CosmeticDef.WeaponPrefix + weapon.Id);
            if (worn.Count == 0) return;
            var cos = Json.GetObject(d, "cosmetics");
            if (cos == null) d["cosmetics"] = cos = new Dictionary<string, object>();
            var owned = Json.GetArray(cos, "owned");
            if (owned == null) cos["owned"] = owned = new List<object>();
            owned.AddRange(worn);
        }

        /// <summary>Takes the listed cosmetics out of the owned ones and returns what they cost together.</summary>
        static long TakeCosmetics(Dictionary<string, object> cos, Dictionary<string, long> prices)
        {
            long refund = 0;
            var owned = Json.GetArray(cos, "owned");
            if (owned == null) return 0;
            var kept = new List<object>();
            foreach (var o in owned)
            {
                long price;
                if (o is string && prices.TryGetValue((string)o, out price)) refund += price;
                else kept.Add(o);
            }
            cos["owned"] = kept;
            return refund;
        }

        /// <summary>Puts coins in the saved bank.</summary>
        static void AddCoins(Dictionary<string, object> d, long coins)
        {
            if (coins <= 0) return;
            var bank = Json.GetArray(d, "bank");
            if (bank == null) d["bank"] = bank = new List<object>();
            foreach (var o in bank)
            {
                var e = o as Dictionary<string, object>;
                if (e == null || Json.GetString(e, "id") != ItemIds.Coins) continue;
                e["n"] = Json.GetLong(e, "n") + coins;
                return;
            }
            bank.Add(new Dictionary<string, object> { { "id", ItemIds.Coins }, { "n", coins } });
        }

        /// <summary>v27 -> v28: each sample's column of XP per skill becomes (column, xp) pairs for those that changed.</summary>
        static void PackHistory(Dictionary<string, object> d)
        {
            var rows = Json.GetArray(Json.GetObject(d, "history"), "samples");
            if (rows == null) return;
            var last = new List<double>();
            for (int r = 0; r < rows.Count; r++)
            {
                var old = rows[r] as List<object>;
                if (old == null || old.Count < 4) continue;
                var row = old.GetRange(0, 4);
                for (int i = 4; i < old.Count; i++) AddIfChanged(row, last, i - 4, Num(old[i]));
                rows[r] = row;
            }
        }

        /// <summary>v25 -> v26: every node's proficiency XP times the new rate over the old one.</summary>
        static void FasterNodeProficiency(Dictionary<string, object> d)
        {
            double k = GameRules.ProficiencyXpPerSecond / GameRules.OldProficiencyXpPerSecond;
            var skills = Json.GetObject(d, "skills");
            if (skills == null) return;
            foreach (var kv in skills)
            {
                var prof = Json.GetObject(kv.Value as Dictionary<string, object>, "proficiency");
                if (prof == null) continue;
                foreach (var key in new List<string>(prof.Keys))
                {
                    var v = prof[key];
                    double xp = v is long ? (long)v : v is double ? (double)v : 0;
                    prof[key] = xp * k;
                }
            }
        }

        /// <summary>v24 -> v25: a save with Construction XP or a furnished house gets the Abandoned Shack explored and repaired.</summary>
        static void ShackForBuilders(Dictionary<string, object> d)
        {
            var skills = Json.GetObject(d, "skills");
            var con = skills != null ? Json.GetObject(skills, Home.SkillId) : null;
            bool built = (con != null && Json.GetDouble(con, "xp") > 0) || Json.GetObject(d, "home") != null;
            if (!built) return;
            var map = Json.GetObject(d, "map");
            if (map == null) d["map"] = map = new Dictionary<string, object>();
            var pois = Json.GetArray(map, "pois");
            if (pois == null) map["pois"] = pois = new List<object>();
            if (!pois.Contains(Shack.PoiId)) pois.Add(Shack.PoiId);
            d["shackRepairs"] = (long)Shack.RepairCount;
        }

        /// <summary>v22 -> v23: each Cartography tool upgrade owned (cartography_tool_X) becomes the item spyglass_X. The
        /// best goes in the weapon slot of the Cartography gear set (worn if you wear that set, else its active loadout),
        /// if that slot is empty; the rest go to the bank. Speed is kept: the best spyglass alone gives what the
        /// stacked tools gave.</summary>
        static void SpyglassesToGear(Dictionary<string, object> d)
        {
            var ups = Json.GetObject(d, "upgrades");
            if (ups == null) return;
            var owned = new List<string>();
            foreach (var m in new[] { "bronze", "iron", "steel", "duskite", "starsteel" })
            {
                string id = "cartography_tool_" + m;
                object v;
                if (!ups.TryGetValue(id, out v)) continue;
                ups.Remove(id);
                if (v is long && (long)v > 0) owned.Add("spyglass_" + m);
            }
            if (owned.Count == 0) return;
            string best = owned[owned.Count - 1];
            Dictionary<string, object> slots = null;
            var gs = Json.GetObject(d, "gearSets");
            if (gs != null && Json.GetString(gs, "worn") == "cartography")
                slots = Json.GetObject(d, "equipment");
            else if (gs != null)
            {
                var sets = Json.GetObject(gs, "sets");
                if (sets == null) gs["sets"] = sets = new Dictionary<string, object>();
                var set = Json.GetObject(sets, "cartography");
                if (set == null) sets["cartography"] = set = new Dictionary<string, object> { { "active", 0L }, { "presets", new List<object> { new Dictionary<string, object>(), new Dictionary<string, object>(), new Dictionary<string, object>() } } };
                var presets = Json.GetArray(set, "presets");
                int active = (int)Json.GetLong(set, "active");
                if (presets != null && active >= 0 && active < presets.Count) slots = presets[active] as Dictionary<string, object>;
            }
            if (slots != null && Json.GetString(slots, "Weapon") == null) { slots["Weapon"] = best; owned.Remove(best); }
            var bank = Json.GetArray(d, "bank");
            if (bank == null) d["bank"] = bank = new List<object>();
            foreach (var id in owned) bank.Add(new Dictionary<string, object> { { "id", id }, { "n", 1L } });
        }

        /// <summary>v23 -> v24: every saved map tile (charted, surveys, survey targets, the tile queue) is renumbered from the
        /// old 20-wide map to its place on the 60x45 world (<see cref="WorldMap.Home"/>).</summary>
        static void BigWorldMap(Dictionary<string, object> d)
        {
            var map = Json.GetObject(d, "map");
            if (map == null) return;
            Func<long, long> move = t => t >= 0 && t < 20 * 15 ? WorldMap.Home((int)(t % 20), (int)(t / 20)) : -1;
            foreach (var key in new[] { "charted", "queue" })
            {
                var list = Json.GetArray(map, key);
                if (list == null) continue;
                var moved = new List<object>();
                foreach (var o in list) if (o is long && move((long)o) >= 0) moved.Add(move((long)o));
                map[key] = moved;
            }
            var surveys = Json.GetObject(map, "surveys");
            if (surveys != null)
            {
                var moved = new Dictionary<string, object>();
                foreach (var kv in surveys)
                {
                    long t;
                    if (long.TryParse(kv.Key, NumberStyles.Integer, CultureInfo.InvariantCulture, out t) && move(t) >= 0)
                        moved[move(t).ToString(CultureInfo.InvariantCulture)] = kv.Value;
                }
                map["surveys"] = moved;
            }
            var targets = Json.GetObject(map, "targets");
            if (targets != null)
            {
                var moved = new Dictionary<string, object>();
                foreach (var kv in targets) if (kv.Value is long && move((long)kv.Value) >= 0) moved[kv.Key] = move((long)kv.Value);
                map["targets"] = moved;
            }
        }

        /// <summary>v21 -> v22: a totem of tier II-V becomes its wood's one totem, wherever the save names it (bank, pockets,
        /// loadouts, actions, queue, proficiency, statistics); counts that land on the same id add up. Two pockets that
        /// now hold the same totem become one stack in pocket 1.</summary>
        static void OneTotemPerWood(Dictionary<string, object> d)
        {
            var moved = (Dictionary<string, object>)Remap(d, Totems.OldTierIds());
            d.Clear();
            foreach (var kv in moved) d[kv.Key] = kv.Value;
            foreach (var key in new[] { "bankOrder", "bankPlaceholderItems", "locked", "sellSeen", "bankSeen" })
            {
                var list = Json.GetArray(d, key);
                if (list == null) continue;
                var seen = new HashSet<string>();
                list.RemoveAll(o => o is string && !seen.Add((string)o));
            }
            var gear = Json.GetObject(d, "equipment");
            var stacks = Json.GetObject(d, "totemStacks");
            if (gear == null || stacks == null) return;
            var p1 = Json.GetString(gear, "Pocket");
            var s1 = Json.GetObject(stacks, "Pocket");
            var s2 = Json.GetObject(stacks, "Pocket2");
            if (p1 == null || p1 != Json.GetString(gear, "Pocket2") || s1 == null || s2 == null) return;
            s1["n"] = Json.GetLong(s1, "n") + Json.GetLong(s2, "n");
            gear.Remove("Pocket2");
            stacks.Remove("Pocket2");
        }

        /// <summary>v20 -> v21: the nail recipes moved from Construction to Smithing. An action, queue step or daily task on
        /// one follows it to Smithing, and so do its proficiency and node statistics.</summary>
        static void NailsToSmithing(Dictionary<string, object> d)
        {
            var moves = new Dictionary<string, string>();
            foreach (var m in new[] { "bronze", "iron", "steel" }) moves["build_nails_" + m] = "smith_nails_" + m;
            var moved = (Dictionary<string, object>)Remap(d, moves);
            d.Clear();
            foreach (var kv in moved) d[kv.Key] = kv.Value;
            Func<string, bool> nails = id => id != null && (id.StartsWith("smith_nails_", StringComparison.Ordinal) || id.StartsWith("nails_", StringComparison.Ordinal));
            Action<Dictionary<string, object>, string> follow = (e, key) =>
            {
                if (e != null && Json.GetString(e, "skill") == "construction" && nails(Json.GetString(e, key))) e["skill"] = "smithing";
            };
            foreach (var key in new[] { "action", "queueActive" }) follow(Json.GetObject(d, key), "node");
            var queue = Json.GetArray(d, "queue");
            if (queue != null) foreach (var o in queue) follow(o as Dictionary<string, object>, "node");
            var daily = Json.GetObject(d, "daily");
            var tasks = daily != null ? Json.GetArray(daily, "tasks") : null;
            if (tasks != null) foreach (var o in tasks) follow(o as Dictionary<string, object>, "target");
            var skills = Json.GetObject(d, "skills");
            var con = skills != null ? Json.GetObject(skills, "construction") : null;
            var from = con != null ? Json.GetObject(con, "proficiency") : null;
            if (from == null) return;
            var smith = Json.GetObject(skills, "smithing");
            if (smith == null) skills["smithing"] = smith = new Dictionary<string, object> { { "xp", 0.0 } };
            var to = Json.GetObject(smith, "proficiency");
            if (to == null) smith["proficiency"] = to = new Dictionary<string, object>();
            foreach (var node in new List<string>(from.Keys))
                if (nails(node)) { to[node] = from[node]; from.Remove(node); }
        }

        /// <summary>v19 -> v20: ids that moved when the Golden Ram became the Sheep's rare. A bought Golden Ram becomes a
        /// Bison (the new level 85 animal, same price), a Sun Ram a White Bison, a Cloud Sheep the Golden Ram (the
        /// Sheep's rare), and the ram's meat, dish and recipes the bison's. One pass, so the swaps don't chain.</summary>
        static readonly Dictionary<string, string> RamMoves = new Dictionary<string, string>
        {
            { "golden_ram", "bison" }, { "sun_ram", "white_bison" }, { "cloud_sheep", "golden_ram" },
            { "raw_golden_mutton", "raw_bison" }, { "golden_roast", "bison_roast" },
            { "butcher_golden_ram", "butcher_bison" }, { "cook_golden_roast", "cook_bison_roast" },
        };

        /// <summary>A copy of a save value with every string, key, or key's last dotted part (stat keys) found in
        /// <paramref name="moves"/> renamed. Keys that land on one already there add their numbers.</summary>
        static object Remap(object o, Dictionary<string, string> moves)
        {
            string to;
            var str = o as string;
            if (str != null) return moves.TryGetValue(str, out to) ? to : str;
            var list = o as List<object>;
            if (list != null) { var l = new List<object>(list.Count); foreach (var e in list) l.Add(Remap(e, moves)); return l; }
            var dict = o as Dictionary<string, object>;
            if (dict == null) return o;
            var r = new Dictionary<string, object>();
            foreach (var kv in dict)
            {
                string key = kv.Key;
                int dot = key.LastIndexOf('.');
                if (moves.TryGetValue(key, out to)) key = to;
                else if (dot >= 0 && moves.TryGetValue(key.Substring(dot + 1), out to)) key = key.Substring(0, dot + 1) + to;
                object v = Remap(kv.Value, moves), prev;
                r[key] = r.TryGetValue(key, out prev) && IsNum(prev) && IsNum(v) ? (object)(Num(prev) + Num(v)) : v;
            }
            return r;
        }

        static bool IsNum(object o) { return o is double || o is long || o is int; }

        /// <summary>v18 -> v19: the Sapphire Geode (Mining) is gone. An action, queue step, foreman or daily task on it is
        /// dropped (you go idle), and so are its proficiency and node statistics. Mining XP and the coal and sapphires
        /// it gave are kept.</summary>
        static void RetireGeode(Dictionary<string, object> d)
        {
            const string node = "rock_geode";
            Func<object, bool> on = o => Json.GetString(o as Dictionary<string, object>, "node") == node;
            foreach (var key in new[] { "action", "queueActive" })
                if (on(Json.GetObject(d, key))) d.Remove(key);
            var queue = Json.GetArray(d, "queue");
            if (queue != null) queue.RemoveAll(o => on(o));
            var foremen = Json.GetObject(d, "foremen");
            if (foremen != null)
                foreach (var k in new List<string>(foremen.Keys)) if (on(foremen[k])) foremen.Remove(k);
            var daily = Json.GetObject(d, "daily");
            var tasks = daily != null ? Json.GetArray(daily, "tasks") : null;
            if (tasks != null) tasks.RemoveAll(o => Json.GetString(o as Dictionary<string, object>, "target") == node);
            var skills = Json.GetObject(d, "skills");
            var mining = skills != null ? Json.GetObject(skills, "mining") : null;
            var proficiency = mining != null ? Json.GetObject(mining, "proficiency") : null;
            if (proficiency != null) proficiency.Remove(node);
            var stats = Json.GetObject(d, "stats");
            if (stats != null)
                foreach (var key in new List<string>(stats.Keys))
                    if (key.StartsWith("node.", StringComparison.Ordinal) && key.EndsWith("." + node, StringComparison.Ordinal)) stats.Remove(key);
        }

        /// <summary>v17 -> v18: "mastery" becomes "proficiency": each skill's "mastery" key, the mastery_50/mastery_99
        /// achievements and the melee_weapon_mastery talent move to their new names, keeping their values.</summary>
        static void RenameMastery(Dictionary<string, object> d)
        {
            var skills = Json.GetObject(d, "skills");
            if (skills != null)
                foreach (var kv in skills)
                {
                    var skill = kv.Value as Dictionary<string, object>;
                    if (skill == null || !skill.ContainsKey("mastery")) continue;
                    skill["proficiency"] = skill["mastery"];
                    skill.Remove("mastery");
                }
            RenameKey(Json.GetObject(d, "achievements"), "mastery_50", "proficiency_50");
            RenameKey(Json.GetObject(d, "achievements"), "mastery_99", "proficiency_99");
            RenameKey(Json.GetObject(d, "talents"), "melee_weapon_mastery", "melee_weapon_proficiency");
        }

        static void RenameKey(Dictionary<string, object> d, string from, string to)
        {
            if (d == null || !d.ContainsKey(from)) return;
            d[to] = d[from];
            d.Remove(from);
        }

        /// <summary>v16 -> v17: the paid themes (theme_ember, theme_frost, theme_grove) leave the game. Each one owned is
        /// refunded (its 50,000 coins go back into the bank), and the one worn becomes its preset's colours.</summary>
        static void FreeThemes(Dictionary<string, object> d)
        {
            const long Price = 50000;
            var old = new Dictionary<string, string> { { "theme_ember", "ember" }, { "theme_frost", "frost" }, { "theme_grove", "grove" } };
            var cos = Json.GetObject(d, "cosmetics");
            if (cos == null) return;
            var prices = new Dictionary<string, long>();
            foreach (var id in old.Keys) prices[id] = Price;
            long refund = TakeCosmetics(cos, prices);
            var equipped = Json.GetObject(cos, "equipped");
            var worn = equipped != null ? Json.GetString(equipped, "Theme") : null;
            if (worn != null && old.ContainsKey(worn))
            {
                equipped.Remove("Theme");
                var preset = ThemeColors.Preset(old[worn]);
                var colors = new Dictionary<string, object>();
                foreach (var part in ThemeColors.Parts) colors[part.ToString()] = ThemeColors.Encode(preset.Of(part));
                d["themeColors"] = colors;
            }
            AddCoins(d, refund);
        }

        /// <summary>v15 -> v16: the field's count of open plots becomes an "open" flag on each plot (the old five are the
        /// vegetable beds, in the same order), and the farmhand's picking jobs become chores: an action, queue step,
        /// foreman or daily task on one moves to its chore, and so do its proficiency and node statistics.</summary>
        static void FarmTiers(Dictionary<string, object> d)
        {
            var farm = Json.GetObject(d, "farm");
            if (farm != null)
            {
                int open = Math.Max(1, Json.GetInt(farm, "open", 1));
                var plots = Json.GetArray(farm, "plots");
                if (plots == null) farm["plots"] = plots = new List<object>();
                while (plots.Count < open) plots.Add(new Dictionary<string, object> { { "planted", false }, { "grown", 0.0 } });
                for (int i = 0; i < plots.Count; i++)
                {
                    var e = plots[i] as Dictionary<string, object>;
                    if (e != null) e["open"] = i < open;
                }
                farm.Remove("open");
            }
            var chores = new Dictionary<string, string>
            {
                { "pick_potatoes", "pull_weeds" }, { "pick_onions", "till_soil" }, { "pick_cabbages", "gather_water" },
                { "reap_wheat", "plant_seeds" }, { "pick_pumpkins", "mend_fences" },
            };
            RenameNodes(d, "farming", id => { string to; return id != null && chores.TryGetValue(id, out to) ? to : null; });
        }

        /// <summary>v14 -> v15: Farming's field needs the Farmer rank now (a Farmhand picks crops instead). A save that
        /// already worked its field (something planted, or a plot bought) keeps it: Farming starts at Farmer.</summary>
        static void FarmerRank(Dictionary<string, object> d)
        {
            var farm = Json.GetObject(d, "farm");
            if (farm == null) return;
            bool worked = Json.GetInt(farm, "open") > 1;
            var plots = Json.GetArray(farm, "plots");
            if (plots != null)
                foreach (var o in plots)
                {
                    var p = o as Dictionary<string, object>;
                    if (p != null && Json.GetBool(p, "planted")) worked = true;
                }
            if (!worked) return;
            var ranks = Json.GetObject(d, "ranks");
            if (ranks == null) d["ranks"] = ranks = new Dictionary<string, object>();
            if (Json.GetInt(ranks, "farming") < 1) ranks["farming"] = 1L;
        }

        /// <summary>v13 -> v14: the old "plots" (crop node id → seconds grown, one plot per crop) become "farm": the
        /// crops that were growing fill the new field's plots in order and those plots open (at least one). A crop
        /// that doesn't fit gives its seed back.</summary>
        static void FarmField(Dictionary<string, object> d)
        {
            var seeds = new Dictionary<string, string>
            {
                { "potato_patch", "potato_seed" }, { "onion_patch", "onion_seed" }, { "cabbage_patch", "cabbage_seed" },
                { "wheat_field", "wheat_seed" }, { "pumpkin_patch", "pumpkin_seed" }, { "moonmelon_patch", "moonmelon_seed" },
                { "emberpepper_patch", "emberpepper_seed" }, { "starwheat_field", "starwheat_seed" },
            };
            var plots = new List<object>();
            var old = Json.GetObject(d, "plots");
            if (old != null)
                foreach (var kv in old)
                {
                    if (plots.Count < 5) // the field had five plots then
                    {
                        plots.Add(new Dictionary<string, object> { { "crop", kv.Key }, { "planted", true }, { "grown", Json.GetDouble(old, kv.Key) } });
                        continue;
                    }
                    string seed;
                    if (!seeds.TryGetValue(kv.Key, out seed)) continue;
                    var bank = Json.GetArray(d, "bank");
                    if (bank == null) d["bank"] = bank = new List<object>();
                    bank.Add(new Dictionary<string, object> { { "id", seed }, { "n", 1L } });
                }
            d.Remove("plots");
            d["farm"] = new Dictionary<string, object> { { "open", (long)Math.Max(1, plots.Count) }, { "plots", plots } };
        }

        /// <summary>v12 -> v13: Crafting's staff recipes make blank staves now (craft_staff_X becomes craft_blank_staff_X,
        /// still Crafting). An action, queue step, foreman or daily task on one follows it, and so do its proficiency, material pick and node
        /// statistics.</summary>
        static void BlankStaves(Dictionary<string, object> d)
        {
            const string from = "craft_staff_";
            RenameNodes(d, "crafting", id => id != null && id.StartsWith(from, StringComparison.Ordinal) ? "craft_blank_staff_" + id.Substring(from.Length) : null);
        }

        /// <summary>Moves nodes of one skill to new ids (moved: the new id, or null to keep it): the action, queue steps,
        /// foremen, daily tasks, proficiency, material picks and node statistics.</summary>
        static void RenameNodes(Dictionary<string, object> d, string skillId, Func<string, string> moved)
        {
            Action<Dictionary<string, object>, string> move = (e, key) =>
            {
                var to = e != null ? moved(Json.GetString(e, key)) : null;
                if (to != null) e[key] = to;
            };
            foreach (var key in new[] { "action", "queueActive" }) move(Json.GetObject(d, key), "node");
            var queue = Json.GetArray(d, "queue");
            if (queue != null) foreach (var o in queue) move(o as Dictionary<string, object>, "node");
            var foremen = Json.GetObject(d, "foremen");
            if (foremen != null) foreach (var kv in foremen) move(kv.Value as Dictionary<string, object>, "node");
            var daily = Json.GetObject(d, "daily");
            var tasks = daily != null ? Json.GetArray(daily, "tasks") : null;
            if (tasks != null) foreach (var o in tasks) move(o as Dictionary<string, object>, "target");
            var skills = Json.GetObject(d, "skills");
            var skill = skills != null ? Json.GetObject(skills, skillId) : null;
            var proficiency = skill != null ? Json.GetObject(skill, "mastery") : null;
            if (proficiency != null)
                foreach (var node in new List<string>(proficiency.Keys))
                {
                    var to = moved(node);
                    if (to != null) AddInto(proficiency, node, to);
                }
            var mats = Json.GetObject(d, "materials");
            if (mats != null)
                foreach (var node in new List<string>(mats.Keys))
                {
                    var to = moved(node);
                    if (to != null) { mats[to] = mats[node]; mats.Remove(node); }
                }
            var stats = Json.GetObject(d, "stats");
            if (stats != null)
                foreach (var key in new List<string>(stats.Keys))
                {
                    int dot = key.LastIndexOf('.');
                    var to = dot >= 0 && key.StartsWith("node.", StringComparison.Ordinal) ? moved(key.Substring(dot + 1)) : null;
                    if (to != null) AddInto(stats, key, key.Substring(0, dot + 1) + to);
                }
        }

        /// <summary>v11 -> v12: every loadout but the worn one (worn set, active loadout) takes its items out of the bank.
        /// A piece the bank no longer has is dropped from the loadout. An item filling several slots (an outfit) is one.</summary>
        static void HoldLoadoutItems(Dictionary<string, object> d)
        {
            var gs = Json.GetObject(d, "gearSets");
            var sets = gs != null ? Json.GetObject(gs, "sets") : null;
            if (sets == null) return;
            string worn = Json.GetString(gs, "worn");
            var bank = Json.GetArray(d, "bank") ?? new List<object>();
            foreach (var kv in sets)
            {
                var e = kv.Value as Dictionary<string, object>;
                var presets = e != null ? Json.GetArray(e, "presets") : null;
                if (presets == null) continue;
                int active = Json.GetInt(e, "active");
                for (int i = 0; i < presets.Count; i++)
                {
                    var slots = presets[i] as Dictionary<string, object>;
                    if (slots == null || (kv.Key == worn && i == active)) continue;
                    var ids = new List<string>();
                    foreach (var sl in slots) if (sl.Value is string && !ids.Contains((string)sl.Value)) ids.Add((string)sl.Value);
                    foreach (var id in ids)
                    {
                        Dictionary<string, object> stack = null;
                        foreach (var o in bank) { var b = o as Dictionary<string, object>; if (b != null && Json.GetString(b, "id") == id && Json.GetLong(b, "n") > 0) stack = b; }
                        if (stack != null) { stack["n"] = Json.GetLong(stack, "n") - 1; continue; }
                        foreach (var key in new List<string>(slots.Keys)) if (slots[key] as string == id) slots.Remove(key);
                    }
                }
            }
            bank.RemoveAll(o => { var b = o as Dictionary<string, object>; return b != null && Json.GetLong(b, "n") <= 0; });
        }

        /// <summary>v7 -> v8: Frost glyphs are gone (Storm is its nearest combination). Items, the recipe (proficiency and stats
        /// add into Storm's; an action or queue step on it is dropped, since Storm takes other inputs), daily tasks and
        /// the Frost Blast spell move to Storm.</summary>
        static void RetireFrost(Dictionary<string, object> d)
        {
            const string item = "glyph_frost", toItem = "glyph_storm", node = "inscribe_frost", toNode = "inscribe_storm";
            var bank = Json.GetArray(d, "bank");
            if (bank != null)
                foreach (var o in bank)
                {
                    var e = o as Dictionary<string, object>;
                    if (e != null && Json.GetString(e, "id") == item) e["id"] = toItem;
                }
            var a = Json.GetObject(d, "action");
            if (a != null && Json.GetString(a, "node") == node) d.Remove("action");
            var active = Json.GetObject(d, "queueActive");
            if (active != null && Json.GetString(active, "node") == node) d.Remove("queueActive");
            var queue = Json.GetArray(d, "queue");
            if (queue != null) queue.RemoveAll(o => Json.GetString(o as Dictionary<string, object>, "node") == node);
            var skills = Json.GetObject(d, "skills");
            var insc = skills != null ? Json.GetObject(skills, "inscription") : null;
            var proficiency = insc != null ? Json.GetObject(insc, "mastery") : null;
            if (proficiency != null) AddInto(proficiency, node, toNode);
            var mats = Json.GetObject(d, "materials");
            if (mats != null) mats.Remove(node);
            var stats = Json.GetObject(d, "stats");
            if (stats != null)
                foreach (var key in new List<string>(stats.Keys))
                {
                    if (key.EndsWith("." + item, StringComparison.Ordinal)) AddInto(stats, key, key.Substring(0, key.Length - item.Length) + toItem);
                    else if (key.EndsWith("." + node, StringComparison.Ordinal)) AddInto(stats, key, key.Substring(0, key.Length - node.Length) + toNode);
                }
            var daily = Json.GetObject(d, "daily");
            var tasks = daily != null ? Json.GetArray(daily, "tasks") : null;
            if (tasks != null)
                foreach (var o in tasks)
                {
                    var e = o as Dictionary<string, object>;
                    var t = e != null ? Json.GetString(e, "target") : null;
                    if (t == item) e["target"] = toItem;
                    else if (t == node) e["target"] = toNode;
                }
            var combat = Json.GetObject(d, "combat");
            if (combat != null && Json.GetString(combat, "spell") == "frost_blast") combat["spell"] = "storm_blast";
        }

        /// <summary>v10 -> v11: the bow and arrow recipes are Fletching's now (craft_X becomes fletch_X); Crafting carves the
        /// bows unstrung and keeps the bowstring.
        /// An action, queue step or daily task on one follows it (skill and node), and so do its proficiency and node
        /// statistics. Crafting XP already earned from them is kept.</summary>
        static void MoveArrowsToFletching(Dictionary<string, object> d)
        {
            Func<string, string> moved = id => id != null && (id.StartsWith("craft_arrow_", StringComparison.Ordinal) || id.StartsWith("craft_bow_", StringComparison.Ordinal)
                || id == "craft_crude_bow") ? "fletch_" + id.Substring("craft_".Length) : null;
            Action<Dictionary<string, object>, string> move = (e, key) =>
            {
                var to = moved(Json.GetString(e, key));
                if (to == null) return;
                e[key] = to;
                if (e.ContainsKey("skill")) e["skill"] = "fletching";
            };
            foreach (var key in new[] { "action", "queueActive" })
            {
                var e = Json.GetObject(d, key);
                if (e != null) move(e, "node");
            }
            var queue = Json.GetArray(d, "queue");
            if (queue != null) foreach (var o in queue) { var e = o as Dictionary<string, object>; if (e != null) move(e, "node"); }
            var daily = Json.GetObject(d, "daily");
            var tasks = daily != null ? Json.GetArray(daily, "tasks") : null;
            if (tasks != null) foreach (var o in tasks) { var e = o as Dictionary<string, object>; if (e != null) move(e, "target"); }
            var skills = Json.GetObject(d, "skills");
            var crafting = skills != null ? Json.GetObject(skills, "crafting") : null;
            var proficiency = crafting != null ? Json.GetObject(crafting, "mastery") : null;
            if (proficiency != null)
                foreach (var node in new List<string>(proficiency.Keys))
                {
                    var to = moved(node);
                    if (to == null) continue;
                    var fl = Json.GetObject(skills, "fletching");
                    if (fl == null) skills["fletching"] = fl = new Dictionary<string, object> { { "xp", 0.0 } };
                    var fm = Json.GetObject(fl, "mastery");
                    if (fm == null) fl["mastery"] = fm = new Dictionary<string, object>();
                    fm[to] = proficiency[node];
                    proficiency.Remove(node);
                }
            var stats = Json.GetObject(d, "stats");
            if (stats != null)
                foreach (var key in new List<string>(stats.Keys))
                {
                    int dot = key.LastIndexOf('.');
                    var to = dot >= 0 && key.StartsWith("node.", StringComparison.Ordinal) ? moved(key.Substring(dot + 1)) : null;
                    if (to != null) AddInto(stats, key, key.Substring(0, dot + 1) + to);
                }
        }

        /// <summary>Adds the number at <paramref name="from"/> into <paramref name="to"/> and removes <paramref name="from"/>.</summary>
        static void AddInto(Dictionary<string, object> d, string from, string to)
        {
            object v, prev;
            if (!d.TryGetValue(from, out v)) return;
            d[to] = (d.TryGetValue(to, out prev) ? Num(prev) : 0) + Num(v);
            d.Remove(from);
        }

        /// <summary>v6 -> v7: retired bark ids and what they became.</summary>
        static readonly Dictionary<string, string> OldBark = new Dictionary<string, string>
        {
            { "bark_oak", "bark_inscription" }, { "bark_yew", "bark_inscription" }, { "bark_elder", "bark_silver" },
        };

        /// <summary>Skills merged into Melee by the v3 -> v4 migration.</summary>
        static readonly string[] OldMeleeSkills = { "attack", "strength", "defence" };

        /// <summary>v3 -> v4: replace prefix+old+suffix entries with one prefix+melee+suffix entry, keeping the earliest.
        /// Entries are timestamps, or objects holding one under <paramref name="timeKey"/>.</summary>
        static void MergeEarliest(Dictionary<string, object> d, string prefix, string suffix, string timeKey)
        {
            object best = null;
            DateTime bestTime = DateTime.MaxValue;
            foreach (var id in OldMeleeSkills)
            {
                object o;
                string key = prefix + id + suffix;
                if (!d.TryGetValue(key, out o)) continue;
                d.Remove(key);
                var t = ParseTime(timeKey == null ? o as string : Json.GetString(o as Dictionary<string, object>, timeKey));
                if (best == null || t < bestTime) { best = o; bestTime = t; }
            }
            string melee = prefix + SkillIds.Melee + suffix;
            if (best != null && !d.ContainsKey(melee)) d[melee] = best;
        }

        static void MigrateQueueStep(Dictionary<string, object> e)
        {
            if (Json.GetString(e, "limit") == "Minutes")
            {
                e["minutes"] = (long)Json.GetInt(e, "amount");
                e["elapsed"] = Json.GetDouble(e, "done");
                e["limit"] = "UntilStops";
                e["amount"] = 0L;
                e["done"] = 0.0;
            }
            else e["minutes"] = 60L;
        }
    }
}
