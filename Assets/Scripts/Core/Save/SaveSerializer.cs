using System;
using System.Collections.Generic;
using System.Globalization;
using Rovlem.Util;

namespace Rovlem.Save
{
    /// <summary>The save is fine but was written by a newer build: never treat it as corrupt.</summary>
    public sealed class SaveTooNewException : FormatException
    {
        public readonly long Version;
        public SaveTooNewException(long version) : base("Save is from a newer game version (" + version + ")") { Version = version; }
    }

    /// <summary>
    /// GameState &lt;-&gt; JSON. Every save carries "version"; older saves run through
    /// <see cref="Migrations"/> step by step before being read, so old profiles keep loading.
    /// To change the format: bump <see cref="CurrentVersion"/>, add a migration from the old number.
    /// </summary>
    public static class SaveSerializer
    {
        public const int CurrentVersion = 13;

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
                // or queue step on it is dropped (you go idle), and so is its mastery. Crafting XP earned is kept.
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
                    var mastery = crafting != null ? Json.GetObject(crafting, "mastery") : null;
                    if (mastery != null) mastery.Remove(node);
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
            };

        /// <summary>v12 -> v13: Crafting's staff recipes make blank staves now (craft_staff_X becomes craft_blank_staff_X,
        /// still Crafting). An action, queue step, foreman or daily task on one follows it, and so do its mastery, material pick and node
        /// statistics.</summary>
        static void BlankStaves(Dictionary<string, object> d)
        {
            const string from = "craft_staff_";
            Func<string, string> moved = id => id != null && id.StartsWith(from, StringComparison.Ordinal) ? "craft_blank_staff_" + id.Substring(from.Length) : null;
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
            var crafting = skills != null ? Json.GetObject(skills, "crafting") : null;
            var mastery = crafting != null ? Json.GetObject(crafting, "mastery") : null;
            if (mastery != null)
                foreach (var node in new List<string>(mastery.Keys))
                {
                    var to = moved(node);
                    if (to != null) AddInto(mastery, node, to);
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

        /// <summary>v7 -> v8: Frost glyphs are gone (Storm is its nearest combination). Items, the recipe (mastery and stats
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
            var mastery = insc != null ? Json.GetObject(insc, "mastery") : null;
            if (mastery != null) AddInto(mastery, node, toNode);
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
        /// An action, queue step or daily task on one follows it (skill and node), and so do its mastery and node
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
            var mastery = crafting != null ? Json.GetObject(crafting, "mastery") : null;
            if (mastery != null)
                foreach (var node in new List<string>(mastery.Keys))
                {
                    var to = moved(node);
                    if (to == null) continue;
                    var fl = Json.GetObject(skills, "fletching");
                    if (fl == null) skills["fletching"] = fl = new Dictionary<string, object> { { "xp", 0.0 } };
                    var fm = Json.GetObject(fl, "mastery");
                    if (fm == null) fl["mastery"] = fm = new Dictionary<string, object>();
                    fm[to] = mastery[node];
                    mastery.Remove(node);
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

        public static string ToJson(GameState s) { return ToJson(s, null); }

        /// <summary>As <see cref="ToJson(GameState)"/>; NaN or infinite numbers (written as 0) are listed in nonFinite.
        /// pretty = false writes it without indentation (export codes).</summary>
        public static string ToJson(GameState s, List<string> nonFinite, bool pretty = true)
        {
            var d = new Dictionary<string, object>();
            d["version"] = (long)CurrentVersion;
            d["profileId"] = s.ProfileId;
            d["profileName"] = s.ProfileName;
            d["createdUtc"] = Time(s.CreatedUtc);
            d["lastSavedUtc"] = Time(s.LastSavedUtc);
            d["clockHighUtc"] = Time(s.ClockHighUtc);
            d["marketUtc"] = Time(s.MarketUtc);
            d["clockDebt"] = s.ClockDebtSeconds;
            d["playTimeSeconds"] = s.PlayTimeSeconds;

            var bank = new List<object>();
            foreach (var it in s.Bank.Items)
                bank.Add(new Dictionary<string, object> { { "id", it.ItemId }, { "n", it.Count } });
            d["bank"] = bank;

            var skills = new Dictionary<string, object>();
            foreach (var kv in s.Skills)
            {
                var mastery = new Dictionary<string, object>();
                foreach (var m in kv.Value.MasteryXp) mastery[m.Key] = m.Value;
                skills[kv.Key] = new Dictionary<string, object> { { "xp", kv.Value.Xp }, { "mastery", mastery } };
            }
            d["skills"] = skills;

            if (s.CurrentAction != null)
            {
                var a = s.CurrentAction;
                d["action"] = new Dictionary<string, object>
                {
                    { "kind", a.Kind }, { "skill", a.SkillId }, { "node", a.NodeId },
                    { "monster", a.MonsterId }, { "timer", a.Timer }, { "monsterHp", a.MonsterHp },
                    { "monsterTimer", a.MonsterTimer }, { "respawn", a.RespawnTimer },
                };
            }

            var stats = new Dictionary<string, object>();
            foreach (var kv in s.Stats.All) stats[kv.Key] = kv.Value;
            d["stats"] = stats;

            var pets = new Dictionary<string, object>();
            foreach (var kv in s.Pets)
                pets[kv.Key] = new Dictionary<string, object>
                {
                    { "found", Time(kv.Value.FoundUtc) }, { "seconds", kv.Value.SkillSeconds },
                    { "actions", kv.Value.SkillActions }, { "offline", kv.Value.FoundOffline },
                };
            d["pets"] = pets;

            var ups = new Dictionary<string, object>();
            foreach (var kv in s.Upgrades) ups[kv.Key] = (long)kv.Value;
            d["upgrades"] = ups;

            d["locked"] = new List<object>(s.LockedItems);
            d["sellSeen"] = new List<object>(s.SellSeen);
            d["bankSeen"] = new List<object>(s.BankSeen);
            var bankTabs = new List<object>();
            foreach (var t in s.BankTabs)
                bankTabs.Add(new Dictionary<string, object> { { "name", t.Name }, { "icon", t.IconId }, { "items", new List<object>(t.Items) } });
            d["bankTabs"] = bankTabs;
            d["bankOrder"] = new List<object>(s.BankOrder);
            d["bankPlaceholderItems"] = new List<object>(s.BankPlaceholderItems);

            var mats = new Dictionary<string, object>();
            foreach (var kv in s.NodeMaterials) mats[kv.Key] = kv.Value;
            d["materials"] = mats;

            var ach = new Dictionary<string, object>();
            foreach (var kv in s.Achievements) ach[kv.Key] = Time(kv.Value);
            d["achievements"] = ach;

            var dl = s.Daily;
            var tasks = new List<object>();
            foreach (var t in dl.Tasks)
                tasks.Add(new Dictionary<string, object>
                {
                    { "kind", t.Kind.ToString() }, { "skill", t.SkillId }, { "target", t.TargetId }, { "amount", t.Amount },
                    { "baseline", t.Baseline }, { "reward", t.RewardCoins }, { "claimed", t.Claimed }, { "announced", t.Announced },
                });
            var h = s.History;
            var samples = new List<object>();
            foreach (var smp in h.Samples)
            {
                var row = new List<object> { Math.Round(smp.T, 1), smp.Coins, smp.Earned, (long)smp.TotalLevel };
                foreach (var x in smp.Xp) row.Add(Math.Round(x, 1));
                samples.Add(row);
            }
            d["history"] = new Dictionary<string, object>
            {
                { "clock", Math.Round(h.Clock, 1) }, { "skills", new List<object>(h.SkillIds) }, { "samples", samples },
            };

            d["daily"] = new Dictionary<string, object>
            {
                { "day", (long)dl.Day }, { "streak", (long)dl.Streak }, { "best", (long)dl.BestStreak },
                { "lastLogin", (long)dl.LastLoginDay }, { "bonus", dl.BonusClaimed }, { "bonusCoins", dl.BonusCoins }, { "tasks", tasks },
            };

            var queue = new List<object>();
            foreach (var e in s.Queue) queue.Add(QueueToJson(e));
            d["queue"] = queue;
            if (s.QueueActive != null) d["queueActive"] = QueueToJson(s.QueueActive);

            // Additive: saves without it load with only the defaults, so no version bump.
            var ownedIds = new List<string>(s.Cosmetics.Owned);
            ownedIds.Sort(StringComparer.Ordinal);
            var owned = new List<object>(ownedIds);
            var equipped = new Dictionary<string, object>();
            foreach (var kv in s.Cosmetics.Equipped) equipped[kv.Key.ToString()] = kv.Value;
            d["cosmetics"] = new Dictionary<string, object> { { "owned", owned }, { "equipped", equipped } };

            d["combat"] = new Dictionary<string, object>
            {
                { "food", s.FoodItemId }, { "hp", s.PlayerHp }, { "spell", s.SpellId },
            };
            // Additive: saves without it load at full Stature with no tea, so no version bump.
            d["thieving"] = new Dictionary<string, object> { { "tea", s.TeaItemId }, { "stature", s.PlayerStature } };
            // Additive: saves without it load with no stances, so no version bump.
            var stances = new Dictionary<string, object>();
            foreach (var kv in s.Stances) stances[kv.Key] = kv.Value;
            ((Dictionary<string, object>)d["combat"])["stances"] = stances;
            // Additive: saves without it load with nothing worn, so no version bump.
            var gear = new Dictionary<string, object>();
            foreach (var kv in s.Equipment) gear[kv.Key.ToString()] = kv.Value;
            d["equipment"] = gear;
            var stacks = new Dictionary<string, object>();
            foreach (var kv in s.TotemStacks)
                if (kv.Value.Count > 0) stacks[kv.Key.ToString()] = new Dictionary<string, object> { { "n", kv.Value.Count }, { "charges", (long)kv.Value.Charges } };
            d["totemStacks"] = stacks;
            // Additive: saves without it adopt what's worn as the current set (Game.NormalizeGearSets).
            var sets = new Dictionary<string, object>();
            foreach (var kv in s.GearSets)
            {
                var presets = new List<object>();
                foreach (var p in kv.Value.Presets)
                {
                    var slots = new Dictionary<string, object>();
                    foreach (var e in p) slots[e.Key.ToString()] = e.Value;
                    presets.Add(slots);
                }
                sets[kv.Key] = new Dictionary<string, object> { { "active", (long)kv.Value.Active }, { "presets", presets } };
            }
            d["gearSets"] = new Dictionary<string, object> { { "worn", s.GearSetWorn }, { "sets", sets } };
            // Additive too: saves without it load with every skill point unspent.
            var talents = new Dictionary<string, object>();
            foreach (var kv in s.Talents) if (kv.Value > 0) talents[kv.Key] = (long)kv.Value;
            d["talents"] = talents;
            // Additive: saves without it open areas from their kills when loaded (Areas.Refresh).
            var areas = new List<string>(s.Areas);
            areas.Sort(StringComparer.Ordinal);
            d["areas"] = new List<object>(areas);
            // Additive: saves without it load with no Reaper waiting, holding nothing, no Mark.
            var keep = new Dictionary<string, object>();
            foreach (var kv in s.Reaper.Keep) if (kv.Value > 0) keep[kv.Key] = kv.Value;
            var reaper = new Dictionary<string, object> { { "offer", new List<object>(s.Reaper.Offer) }, { "keep", keep }, { "mark", s.Reaper.MarkSeconds } };
            if (s.Reaper.Offer.Count > 0) reaper["arrived"] = Time(s.Reaper.ArrivedUtc);
            d["reaper"] = reaper;
            // Additive: saves without it load with no overtime.
            var overtime = new Dictionary<string, object>();
            foreach (var kv in s.Overtime) if (kv.Value > 0) overtime[kv.Key] = kv.Value;
            d["overtime"] = overtime;
            // Additive: saves without it load with every plot freshly planted.
            var plots = new Dictionary<string, object>();
            foreach (var kv in s.Plots) if (kv.Value > 0) plots[kv.Key] = kv.Value;
            d["plots"] = plots;
            // Additive: saves without it load with no foreman sent anywhere.
            var foremen = new Dictionary<string, object>();
            foreach (var kv in s.Foremen)
                if (!string.IsNullOrEmpty(kv.Value.NodeId))
                    foremen[kv.Key] = new Dictionary<string, object> { { "node", kv.Value.NodeId }, { "timer", kv.Value.Timer } };
            d["foremen"] = foremen;
            // Additive: saves without it load with no quest started.
            var quests = new Dictionary<string, object>();
            foreach (var kv in s.Quests)
            {
                var e = new Dictionary<string, object> { { "step", (long)kv.Value.Step }, { "baseline", kv.Value.Baseline }, { "done", kv.Value.Done } };
                if (kv.Value.Choice != null) e["choice"] = kv.Value.Choice;
                if (kv.Value.Done) e["doneAt"] = Time(kv.Value.DoneUtc);
                quests[kv.Key] = e;
            }
            d["quests"] = quests;
            // Additive: saves without it load at every skill's first rank.
            var ranks = new Dictionary<string, object>();
            foreach (var kv in s.Ranks) if (kv.Value > 0) ranks[kv.Key] = (long)kv.Value;
            d["ranks"] = ranks;
            if (s.SeedRanks) d["seedRanks"] = true; // loaded from an old save but not seeded yet (no Game made)
            // Additive: saves without it load with no pressure on Exchange prices.
            var pressure = new Dictionary<string, object>();
            foreach (var kv in s.ExchangePressure) if (kv.Value != 0) pressure[kv.Key] = kv.Value;
            d["exchange"] = pressure;
            // Additive: saves without it load with full stock.
            var taken = new Dictionary<string, object>();
            foreach (var kv in s.ExchangeTaken) if (kv.Value > 0) taken[kv.Key] = kv.Value;
            d["exchangeTaken"] = taken;
            return Json.Write(d, pretty, nonFinite);
        }

        /// <summary>Throws FormatException on unreadable or newer-than-supported saves.</summary>
        public static GameState FromJson(string json)
        {
            var d = Json.ParseObject(json);
            long rawVersion = Json.GetLong(d, "version", 0);
            if (rawVersion < 1) throw new FormatException("Save has no version");
            if (rawVersion > CurrentVersion) throw new SaveTooNewException(rawVersion);
            int version = (int)rawVersion;
            while (version < CurrentVersion)
            {
                Action<Dictionary<string, object>> migrate;
                if (!Migrations.TryGetValue(version, out migrate)) throw new FormatException("No migration from save version " + version);
                migrate(d);
                version++;
            }

            var s = new GameState
            {
                ProfileId = Json.GetString(d, "profileId"),
                ProfileName = Json.GetString(d, "profileName", "Player"),
                CreatedUtc = ParseTime(Json.GetString(d, "createdUtc")),
                LastSavedUtc = ParseTime(Json.GetString(d, "lastSavedUtc")),
                PlayTimeSeconds = Json.GetDouble(d, "playTimeSeconds"),
            };
            if (string.IsNullOrEmpty(s.ProfileId)) throw new FormatException("Save has no profileId");
            s.SeedRanks = Json.GetBool(d, "seedRanks");
            // Additive: older saves start the high-water mark at their last save.
            var high = Json.GetString(d, "clockHighUtc");
            s.ClockHighUtc = high != null ? ParseTime(high) : s.LastSavedUtc;
            // Additive: older saves start the market at the high-water mark, and owe no time.
            var market = Json.GetString(d, "marketUtc");
            s.MarketUtc = market != null ? ParseTime(market) : s.ClockHighUtc;
            s.ClockDebtSeconds = Math.Max(0, Json.GetDouble(d, "clockDebt"));

            var bank = Json.GetArray(d, "bank");
            if (bank != null)
                foreach (var o in bank)
                {
                    var e = o as Dictionary<string, object>;
                    s.Bank.Add(Json.GetString(e, "id"), Json.GetLong(e, "n"));
                }

            var skills = Json.GetObject(d, "skills");
            if (skills != null)
                foreach (var kv in skills)
                {
                    var e = kv.Value as Dictionary<string, object>;
                    var st = s.Skill(kv.Key);
                    st.Xp = Json.GetDouble(e, "xp");
                    var mastery = Json.GetObject(e, "mastery");
                    if (mastery != null)
                        foreach (var m in mastery)
                            st.MasteryXp[m.Key] = m.Value is long ? (long)m.Value : m.Value is double ? (double)m.Value : 0;
                }

            var a = Json.GetObject(d, "action");
            if (a != null)
                s.CurrentAction = new ActionSave
                {
                    Kind = Json.GetString(a, "kind"),
                    SkillId = Json.GetString(a, "skill"),
                    NodeId = Json.GetString(a, "node"),
                    MonsterId = Json.GetString(a, "monster"),
                    Timer = Json.GetDouble(a, "timer"),
                    MonsterHp = Json.GetDouble(a, "monsterHp", -1),
                    // Additive: older saves get a full swing and a live monster, as before.
                    MonsterTimer = Json.GetDouble(a, "monsterTimer", -1),
                    RespawnTimer = Json.GetDouble(a, "respawn", 0),
                };

            var stats = Json.GetObject(d, "stats");
            if (stats != null)
                foreach (var kv in stats)
                    s.Stats.Set(kv.Key, kv.Value is long ? (long)kv.Value : kv.Value is double ? (double)kv.Value : 0);

            var pets = Json.GetObject(d, "pets");
            if (pets != null)
                foreach (var kv in pets)
                {
                    var e = kv.Value as Dictionary<string, object>;
                    s.Pets[kv.Key] = new PetRecord
                    {
                        FoundUtc = ParseTime(Json.GetString(e, "found")),
                        SkillSeconds = Json.GetDouble(e, "seconds"),
                        SkillActions = Json.GetLong(e, "actions"),
                        FoundOffline = Json.GetBool(e, "offline"),
                    };
                }

            var ups = Json.GetObject(d, "upgrades");
            if (ups != null)
                foreach (var kv in ups)
                    if (kv.Value is long && (long)kv.Value > 0) s.Upgrades[kv.Key] = (int)Math.Min(int.MaxValue, (long)kv.Value); // hand-edited saves can't wrap

            var cos = Json.GetObject(d, "cosmetics");
            if (cos != null)
            {
                var owned = Json.GetArray(cos, "owned");
                if (owned != null)
                    foreach (var o in owned)
                        if (o is string) s.Cosmetics.Owned.Add((string)o);
                var equipped = Json.GetObject(cos, "equipped");
                if (equipped != null)
                    foreach (var kv in equipped)
                    {
                        CosmeticSlot slot;
                        if (kv.Value is string && Enum.TryParse(kv.Key, out slot)) s.Cosmetics.Equipped[slot] = (string)kv.Value;
                    }
            }

            var locked = Json.GetArray(d, "locked");
            if (locked != null) foreach (var o in locked) if (o is string) s.LockedItems.Add((string)o);
            var bankTabs = Json.GetArray(d, "bankTabs");
            if (bankTabs != null)
                foreach (var o in bankTabs)
                {
                    var td = o as Dictionary<string, object>;
                    if (td == null) continue;
                    var t = new BankTab { Name = Json.GetString(td, "name") ?? "Tab", IconId = Json.GetString(td, "icon") };
                    var items = Json.GetArray(td, "items");
                    if (items != null) foreach (var it in items) if (it is string && !t.Items.Contains((string)it)) t.Items.Add((string)it);
                    s.BankTabs.Add(t);
                }
            var bankOrder = Json.GetArray(d, "bankOrder");
            if (bankOrder != null) foreach (var o in bankOrder) if (o is string) s.BankOrder.Add((string)o);
            // Additive: older saves had one switch for every item ("bankPlaceholders"). Keep the ghosts they had.
            var phItems = Json.GetArray(d, "bankPlaceholderItems");
            if (phItems != null) { foreach (var o in phItems) if (o is string) s.BankPlaceholderItems.Add((string)o); }
            else if (Json.GetBool(d, "bankPlaceholders", true))
            {
                foreach (var t in s.BankTabs) foreach (var id in t.Items) if (s.Bank.Count(id) <= 0) s.BankPlaceholderItems.Add(id);
                foreach (var id in s.BankOrder) if (s.Bank.Count(id) <= 0) s.BankPlaceholderItems.Add(id);
            }
            // Additive: saves without it count what's already in the bank as seen, so nothing old shows as new.
            var sellSeen = Json.GetArray(d, "sellSeen");
            if (sellSeen != null) { foreach (var o in sellSeen) if (o is string) s.SellSeen.Add((string)o); }
            else foreach (var st in s.Bank.Items) s.SellSeen.Add(st.ItemId);
            var bankSeen = Json.GetArray(d, "bankSeen");
            if (bankSeen != null) { foreach (var o in bankSeen) if (o is string) s.BankSeen.Add((string)o); }
            else foreach (var st in s.Bank.Items) s.BankSeen.Add(st.ItemId);

            var mats = Json.GetObject(d, "materials");
            if (mats != null) foreach (var kv in mats) if (kv.Value is string) s.NodeMaterials[kv.Key] = (string)kv.Value;

            var ach = Json.GetObject(d, "achievements");
            if (ach != null) foreach (var kv in ach) s.Achievements[kv.Key] = ParseTime(kv.Value as string);

            var hist = Json.GetObject(d, "history");
            if (hist != null)
            {
                s.History.Clock = Json.GetDouble(hist, "clock");
                var ids = Json.GetArray(hist, "skills");
                if (ids != null) foreach (var o in ids) if (o is string) s.History.SkillIds.Add((string)o);
                var rows = Json.GetArray(hist, "samples");
                if (rows != null)
                    foreach (var o in rows)
                    {
                        var r = o as List<object>;
                        if (r == null || r.Count < 4) continue;
                        var xp = new double[s.History.SkillIds.Count];
                        for (int i = 0; i < xp.Length && 4 + i < r.Count; i++) xp[i] = Num(r[4 + i]);
                        s.History.Samples.Add(new HistorySample { T = Num(r[0]), Coins = (long)Num(r[1]), Earned = (long)Num(r[2]), TotalLevel = (int)Num(r[3]), Xp = xp });
                    }
            }

            var daily = Json.GetObject(d, "daily");
            if (daily != null)
            {
                s.Daily.Day = Json.GetInt(daily, "day", -1);
                s.Daily.Streak = Json.GetInt(daily, "streak");
                s.Daily.BestStreak = Json.GetInt(daily, "best");
                s.Daily.LastLoginDay = Json.GetInt(daily, "lastLogin", -1);
                s.Daily.BonusClaimed = Json.GetBool(daily, "bonus");
                s.Daily.BonusCoins = Json.GetLong(daily, "bonusCoins");
                var tl = Json.GetArray(daily, "tasks");
                if (tl != null)
                    foreach (var o in tl)
                    {
                        var e = o as Dictionary<string, object>;
                        DailyKind kind;
                        if (e == null || !Enum.TryParse(Json.GetString(e, "kind", ""), out kind)) continue;
                        s.Daily.Tasks.Add(new DailyTask
                        {
                            Kind = kind, SkillId = Json.GetString(e, "skill"), TargetId = Json.GetString(e, "target"),
                            Amount = Json.GetLong(e, "amount"), Baseline = Json.GetDouble(e, "baseline"),
                            RewardCoins = Json.GetLong(e, "reward"), Claimed = Json.GetBool(e, "claimed"), Announced = Json.GetBool(e, "announced"),
                        });
                    }
            }

            var queue = Json.GetArray(d, "queue");
            if (queue != null)
                foreach (var o in queue)
                {
                    var e = QueueFromJson(o as Dictionary<string, object>);
                    if (e != null) s.Queue.Add(e);
                }
            s.QueueActive = QueueFromJson(Json.GetObject(d, "queueActive"));

            var th = Json.GetObject(d, "thieving");
            if (th != null)
            {
                s.TeaItemId = Json.GetString(th, "tea");
                s.PlayerStature = Json.GetDouble(th, "stature", -1);
            }
            var c = Json.GetObject(d, "combat");
            if (c != null)
            {
                s.FoodItemId = Json.GetString(c, "food");
                s.PlayerHp = Json.GetDouble(c, "hp", -1);
                s.SpellId = Json.GetString(c, "spell");
                var stances = Json.GetObject(c, "stances");
                if (stances != null)
                    foreach (var kv in stances)
                    {
                        var id = kv.Value as string;
                        if (id != null) s.Stances[kv.Key] = id;
                    }
            }
            var gear = Json.GetObject(d, "equipment");
            if (gear != null)
                foreach (var kv in gear)
                {
                    EquipSlot slot;
                    if (kv.Value is string && Enum.TryParse(kv.Key, out slot)) s.Equipment[slot] = (string)kv.Value;
                }
            var gs = Json.GetObject(d, "gearSets");
            if (gs != null)
            {
                s.GearSetWorn = Json.GetString(gs, "worn");
                var sets = Json.GetObject(gs, "sets");
                if (sets != null)
                    foreach (var kv in sets)
                    {
                        var e = kv.Value as Dictionary<string, object>;
                        if (e == null) continue;
                        var set = new GearSet { Active = Json.GetInt(e, "active") };
                        var presets = Json.GetArray(e, "presets");
                        for (int i = 0; presets != null && i < presets.Count && i < set.Presets.Length; i++)
                        {
                            var slots = presets[i] as Dictionary<string, object>;
                            if (slots == null) continue;
                            foreach (var sl in slots)
                            {
                                EquipSlot slot;
                                if (sl.Value is string && Enum.TryParse(sl.Key, out slot) && GearSets.InSet(slot)) set.Presets[i][slot] = (string)sl.Value;
                            }
                        }
                        s.GearSets[kv.Key] = set;
                    }
            }
            var areaIds = Json.GetArray(d, "areas");
            if (areaIds != null) foreach (var o in areaIds) if (o is string) s.Areas.Add((string)o);
            var tal = Json.GetObject(d, "talents");
            if (tal != null)
                foreach (var kv in tal)
                {
                    int rank = Json.GetInt(tal, kv.Key);
                    if (rank > 0) s.Talents[kv.Key] = rank;
                }
            // Checked against the worn items by Totems.Normalize when the Game is made (it needs content).
            var stk = Json.GetObject(d, "totemStacks");
            if (stk != null)
                foreach (var kv in stk)
                {
                    EquipSlot slot;
                    var e = kv.Value as Dictionary<string, object>;
                    long n = Json.GetLong(e, "n");
                    int charges = Json.GetInt(e, "charges");
                    if (e != null && n > 0 && charges > 0 && Enum.TryParse(kv.Key, out slot)) s.TotemStacks[slot] = new TotemStack { Count = n, Charges = charges };
                }
            var rp = Json.GetObject(d, "reaper");
            if (rp != null)
            {
                var offer = Json.GetArray(rp, "offer");
                if (offer != null) foreach (var o in offer) if (o is string && !s.Reaper.Offer.Contains((string)o)) s.Reaper.Offer.Add((string)o);
                if (s.Reaper.Offer.Count > 0)
                {
                    var arrived = Json.GetString(rp, "arrived");
                    s.Reaper.ArrivedUtc = arrived != null ? ParseTime(arrived) : s.LastSavedUtc;
                }
                var keep = Json.GetObject(rp, "keep");
                if (keep != null)
                    foreach (var kv in keep)
                    {
                        long n = Json.GetLong(keep, kv.Key);
                        if (n > 0) s.Reaper.Keep[kv.Key] = n;
                    }
                double mark = Json.GetDouble(rp, "mark");
                if (mark > 0 && !double.IsNaN(mark)) s.Reaper.MarkSeconds = Math.Min(GameRules.ReaperMarkSeconds, mark);
            }
            var ot = Json.GetObject(d, "overtime");
            if (ot != null)
                foreach (var kv in ot)
                {
                    double left = Math.Min(GameRules.OvertimeMaxSeconds, Json.GetDouble(ot, kv.Key));
                    if (left > 0) s.Overtime[kv.Key] = left;
                }
            var pl = Json.GetObject(d, "plots");
            if (pl != null)
                foreach (var kv in pl)
                {
                    double grown = Json.GetDouble(pl, kv.Key);
                    if (grown > 0 && !double.IsNaN(grown) && !double.IsInfinity(grown)) s.Plots[kv.Key] = grown;
                }
            var ex = Json.GetObject(d, "exchange");
            if (ex != null)
                foreach (var kv in ex)
                {
                    double p = Json.GetDouble(ex, kv.Key);
                    if (p != 0 && !double.IsNaN(p)) s.ExchangePressure[kv.Key] = p;
                }
            var exTaken = Json.GetObject(d, "exchangeTaken");
            if (exTaken != null)
                foreach (var kv in exTaken)
                {
                    double t = Math.Min(Exchange.StockCap, Json.GetDouble(exTaken, kv.Key));
                    if (t > 0) s.ExchangeTaken[kv.Key] = t;
                }
            var rk = Json.GetObject(d, "ranks");
            if (rk != null)
                foreach (var kv in rk)
                {
                    int r = Json.GetInt(rk, kv.Key);
                    if (r > 0) s.Ranks[kv.Key] = r;
                }
            var fm = Json.GetObject(d, "foremen");
            if (fm != null)
                foreach (var kv in fm)
                {
                    var e = kv.Value as Dictionary<string, object>;
                    string node = Json.GetString(e, "node");
                    if (!string.IsNullOrEmpty(node))
                        s.Foremen[kv.Key] = new ForemanState { NodeId = node, Timer = Math.Max(0, Json.GetDouble(e, "timer")) };
                }
            var qs = Json.GetObject(d, "quests");
            if (qs != null)
                foreach (var kv in qs)
                {
                    var e = kv.Value as Dictionary<string, object>;
                    if (e == null) continue;
                    bool done = Json.GetBool(e, "done");
                    s.Quests[kv.Key] = new QuestProgress
                    {
                        Step = Math.Max(0, Json.GetInt(e, "step")), Baseline = Json.GetDouble(e, "baseline"), Choice = Json.GetString(e, "choice"),
                        Done = done, DoneUtc = done ? ParseTime(Json.GetString(e, "doneAt")) : default(DateTime),
                    };
                }
            return s;
        }

        static Dictionary<string, object> QueueToJson(QueueEntry e)
        {
            return new Dictionary<string, object>
            {
                { "kind", e.Kind }, { "skill", e.SkillId }, { "node", e.NodeId }, { "monster", e.MonsterId },
                { "minutes", (long)e.Minutes }, { "elapsed", e.Elapsed },
                { "limit", e.Limit.ToString() }, { "amount", (long)e.Amount }, { "done", e.Done },
            };
        }

        static QueueEntry QueueFromJson(Dictionary<string, object> o)
        {
            if (o == null) return null;
            QueueLimit limit;
            if (!Enum.TryParse(Json.GetString(o, "limit", "UntilStops"), out limit)) limit = QueueLimit.UntilStops;
            return new QueueEntry
            {
                Kind = Json.GetString(o, "kind", ActionSave.KindSkill), SkillId = Json.GetString(o, "skill"),
                NodeId = Json.GetString(o, "node"), MonsterId = Json.GetString(o, "monster"),
                Minutes = Json.GetInt(o, "minutes"), Elapsed = Json.GetDouble(o, "elapsed"),
                Limit = limit, Amount = Json.GetInt(o, "amount"), Done = Json.GetDouble(o, "done"),
            };
        }

        static string Time(DateTime t) { return t.ToUniversalTime().ToString("o", CultureInfo.InvariantCulture); }

        static DateTime ParseTime(string s)
        {
            DateTime t;
            if (s != null && DateTime.TryParse(s, CultureInfo.InvariantCulture, DateTimeStyles.AdjustToUniversal | DateTimeStyles.AssumeUniversal, out t))
                return DateTime.SpecifyKind(t, DateTimeKind.Utc);
            // A missing or unreadable date counts as "now": the safe side for lastSavedUtc (no offline time granted).
            return DateTime.UtcNow;
        }

        static double Num(object o)
        {
            if (o is long) return (long)o;
            if (o is double) return (double)o;
            if (o is int) return (int)o;
            return 0;
        }
    }
}
