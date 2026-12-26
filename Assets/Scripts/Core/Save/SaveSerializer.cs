using System;
using System.Collections.Generic;
using System.Globalization;
using Lemrov.Util;

namespace Lemrov.Save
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
    public static partial class SaveSerializer
    {
        public const int CurrentVersion = 35;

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
            d["saveSerial"] = s.SaveSerial;
            if (s.LastExportUtc != DateTime.MinValue) d["lastExportUtc"] = Time(s.LastExportUtc);

            WriteSkillsAndBank(s, d);
            WriteWorld(s, d);
            WriteLook(s, d);
            WriteCombat(s, d);
            WriteSystems(s, d);
            return Json.Write(d, pretty, nonFinite);
        }

        /// <summary>Bank, skills, the current action, stats, pets, upgrades, bank settings and node materials.</summary>
        static void WriteSkillsAndBank(GameState s, Dictionary<string, object> d)
        {
            var bank = new List<object>();
            foreach (var it in s.Bank.Items)
                bank.Add(new Dictionary<string, object> { { "id", it.ItemId }, { "n", it.Count } });
            d["bank"] = bank;

            var skills = new Dictionary<string, object>();
            foreach (var kv in s.Skills)
            {
                var proficiency = new Dictionary<string, object>();
                foreach (var m in kv.Value.ProficiencyXp) proficiency[m.Key] = m.Value;
                skills[kv.Key] = new Dictionary<string, object> { { "xp", kv.Value.Xp }, { "proficiency", proficiency } };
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
                if (a.PenSlot >= 0) { ((Dictionary<string, object>)d["action"])["pen"] = (long)a.PenSlot; ((Dictionary<string, object>)d["action"])["care"] = (long)a.Care; if (a.Round) ((Dictionary<string, object>)d["action"])["round"] = true; }
                if (a.DungeonId != null) { ((Dictionary<string, object>)d["action"])["dungeon"] = a.DungeonId; ((Dictionary<string, object>)d["action"])["fight"] = (long)a.Fight; }
                if (a.Slayer) ((Dictionary<string, object>)d["action"])["slayer"] = true;
                if (a.Spill > 0) ((Dictionary<string, object>)d["action"])["spill"] = (long)a.Spill;
                if (a.CrewTimers != null && a.CrewTimers.Count > 0)
                {
                    var crew = new List<object>();
                    foreach (var t in a.CrewTimers) crew.Add(t);
                    ((Dictionary<string, object>)d["action"])["crew"] = crew;
                }
                if (a.Stayed > 0) ((Dictionary<string, object>)d["action"])["stayed"] = a.Stayed;
            }

            if (s.LastAction != null)
            {
                var l = s.LastAction;
                var last = new Dictionary<string, object> { { "kind", l.Kind }, { "skill", l.SkillId }, { "node", l.NodeId }, { "monster", l.MonsterId } };
                if (l.PenSlot >= 0) { last["pen"] = (long)l.PenSlot; last["care"] = (long)l.Care; if (l.Round) last["round"] = true; }
                if (l.DungeonId != null) last["dungeon"] = l.DungeonId;
                if (l.Slayer) last["slayer"] = true;
                d["lastAction"] = last;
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
                    { "training", (long)kv.Value.Training },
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
            // Hunter's bait. Additive: saves without it load with every box unticked, so no version bump.
            if (s.BaitOn.Count > 0 || s.BaitLeft.Count > 0)
            {
                var left = new Dictionary<string, object>();
                foreach (var kv in s.BaitLeft) left[kv.Key] = (long)kv.Value;
                d["bait"] = new Dictionary<string, object> { { "on", new List<object>(s.BaitOn) }, { "left", left } };
            }
        }

        /// <summary>Devotion, the world map, achievements, history, daily tasks and the queue.</summary>
        static void WriteWorld(GameState s, Dictionary<string, object> d)
        {
            // Devotion (additive): the patron, favor per god and the offering picked for each.
            var favor = new Dictionary<string, object>();
            foreach (var kv in s.Favor) favor[kv.Key] = kv.Value;
            var offerings = new Dictionary<string, object>();
            foreach (var kv in s.Offerings) offerings[kv.Key] = kv.Value;
            var devotion = new Dictionary<string, object> { { "favor", favor }, { "offerings", offerings } };
            if (s.Patron != null) devotion["patron"] = s.Patron;
            var censer = new Dictionary<string, object> { { "burns", (long)s.Censer.Actions } /* key kept: it counted pyre burns before */, { "auto", s.Censer.Auto } };
            if (s.Censer.ItemId != null) censer["item"] = s.Censer.ItemId;
            devotion["censer"] = censer;
            if (s.RiteGod != null && s.RiteSeconds > 0) devotion["rite"] = new Dictionary<string, object> { { "god", s.RiteGod }, { "seconds", s.RiteSeconds } };
            d["devotion"] = devotion;

            // Cartography (additive): charted tiles, surveys on the rest, and each survey node's picked target.
            var charted = new List<object>();
            foreach (int t in s.MapCharted) charted.Add((long)t);
            charted.Sort();
            var sea = new List<object>();
            foreach (int t in s.SeaCharted) sea.Add((long)t);
            sea.Sort();
            var surveys = new Dictionary<string, object>();
            foreach (var kv in s.MapSurveys) surveys[kv.Key.ToString(System.Globalization.CultureInfo.InvariantCulture)] = (long)kv.Value;
            var targets = new Dictionary<string, object>();
            foreach (var kv in s.SurveyTargets) targets[kv.Key] = (long)kv.Value;
            var poiIds = new List<string>(s.PoisExplored);
            poiIds.Sort(System.StringComparer.Ordinal);
            var pois = new List<object>();
            foreach (var id in poiIds) pois.Add(id);
            var poiSurveys = new Dictionary<string, object>();
            foreach (var kv in s.PoiProgress) poiSurveys[kv.Key] = (long)kv.Value;
            var keptIds = new List<string>(s.HiddenKept);
            keptIds.Sort(System.StringComparer.Ordinal);
            var kept = new List<object>();
            foreach (var id in keptIds) kept.Add(id);
            var mapQueue = new List<object>();
            foreach (int t in s.MapQueue) mapQueue.Add((long)t);
            d["map"] = new Dictionary<string, object> { { "charted", charted }, { "surveys", surveys }, { "targets", targets },
                { "pois", pois }, { "poiSurveys", poiSurveys }, { "auto", s.MapAutoExplore }, { "queue", mapQueue }, { "sea", sea }, { "kept", kept } };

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
            var last = new List<double>();
            foreach (var smp in h.Samples)
            {
                var row = new List<object> { Math.Round(smp.T, 1), smp.Coins, smp.Earned, (long)smp.TotalLevel };
                for (int i = 0; i < smp.Xp.Length; i++) AddIfChanged(row, last, i, Math.Round(smp.Xp[i], 1));
                samples.Add(row);
            }
            var offline = new List<object>();
            foreach (var sp in h.Offline) offline.Add(new List<object> { Math.Round(sp.Start, 1), Math.Round(sp.End, 1) });
            d["history"] = new Dictionary<string, object>
            {
                { "clock", Math.Round(h.Clock, 1) }, { "skills", new List<object>(h.SkillIds) }, { "samples", samples },
                { "offline", offline },
            };

            d["daily"] = new Dictionary<string, object>
            {
                { "day", (long)dl.Day }, { "bonus", dl.BonusClaimed }, { "bonusCoins", dl.BonusCoins }, { "tasks", tasks },
            };

            var queue = new List<object>();
            foreach (var e in s.Queue) queue.Add(QueueToJson(e));
            d["queue"] = queue;
            if (s.QueueActive != null) d["queueActive"] = QueueToJson(s.QueueActive);
            d["queueHours"] = (long)s.QueueHoursBought;
            if (s.QueueRunDone > 0) { d["queueRunDone"] = (long)s.QueueRunDone; d["queueRunSeconds"] = s.QueueRunSeconds; }
        }

        /// <summary>A history sample keeps only the skills whose XP moved since the sample before it, as (column, xp)
        /// pairs after its first four numbers: most skills stand still, and all of them in every sample was two thirds
        /// of a save. <paramref name="last"/> holds each column's last value (0 before the first).</summary>
        static void AddIfChanged(List<object> row, List<double> last, int column, double xp)
        {
            while (last.Count <= column) last.Add(0);
            if (last[column] == xp) return;
            last[column] = xp;
            row.Add((long)column);
            row.Add(xp);
        }

        /// <summary>Cosmetics, theme colours and the player's look.</summary>
        static void WriteLook(GameState s, Dictionary<string, object> d)
        {
            // Additive: saves without it load with only the defaults, so no version bump.
            var ownedIds = new List<string>(s.Cosmetics.Owned);
            ownedIds.Sort(StringComparer.Ordinal);
            var owned = new List<object>(ownedIds);
            var equipped = new Dictionary<string, object>();
            foreach (var kv in s.Cosmetics.Equipped) equipped[kv.Key.ToString()] = kv.Value;
            d["cosmetics"] = new Dictionary<string, object> { { "owned", owned }, { "equipped", equipped } };
            // Additive: no "themeColors" = the default theme's colours.
            var colors = new Dictionary<string, object>();
            foreach (var kv in s.Cosmetics.Colors) colors[kv.Key.ToString()] = ThemeColors.Encode(kv.Value);
            if (colors.Count > 0) d["themeColors"] = colors;
            // Additive too: no "look" = the default colours.
            var look = new Dictionary<string, object>();
            foreach (var kv in s.Look.Picked) look[kv.Key.ToString()] = kv.Value;
            if (look.Count > 0) d["look"] = look;
            if (s.Look.Outfit != null) d["outfit"] = s.Look.Outfit; // additive: none = the default outfit
            if (s.Look.Mixed.Count > 0) d["outfitMix"] = s.Look.MixToJson(); // additive: none = the whole outfit
            if (s.Look.Held != null) d["lookHeld"] = s.Look.Held; // additive: none = a mix shows the everyday weapon
            if (s.Look.Weapon != null) d["lookWeapon"] = s.Look.Weapon; // additive: none = the default weapon
            if (s.Look.OwnWeapon) d["ownWeapon"] = true; // additive: none = a mastery outfit shows its own
            if (s.MasterySeen.Count > 0) d["masterySeen"] = new List<object>(s.MasterySeen); // additive: none = none announced yet
        }

        /// <summary>Combat, thieving, stances, worn gear and gear sets, talents, areas and the Reaper.</summary>
        static void WriteCombat(GameState s, Dictionary<string, object> d)
        {
            d["combat"] = new Dictionary<string, object>
            {
                { "food", s.FoodItemId }, { "hp", s.PlayerHp }, { "spell", s.SpellId },
            };
            if (s.ArrowId != null) ((Dictionary<string, object>)d["combat"])["arrow"] = s.ArrowId; // additive: none = always the best held
            // Additive: saves without it load with reports on, so no version bump.
            if (s.ScoutingReportsOff) ((Dictionary<string, object>)d["combat"])["reportsOff"] = true;
            // Additive: saves without it fight with Melee's set (old saves pick it when their Combat set is split).
            if (s.CombatStyle != null) ((Dictionary<string, object>)d["combat"])["style"] = s.CombatStyle;
            // Additive: saves without it load at full Stature with no tea, so no version bump.
            d["thieving"] = new Dictionary<string, object> { { "tea", s.TeaItemId }, { "stature", s.PlayerStature }, { "teaHintDone", s.TeaHintDone } };
            if (s.WorkerStature.Exists(v => v >= 0))
            {
                var workers = new List<object>();
                foreach (var v in s.WorkerStature) workers.Add(v);
                ((Dictionary<string, object>)d["thieving"])["workers"] = workers;
            }
            // Additive: saves without it load with an empty potion belt, so no version bump.
            var potions = new Dictionary<string, object>();
            foreach (var kv in s.Potions)
                potions[kv.Key == PotionKind.Combat ? "combat" : "skilling"] = new Dictionary<string, object>
                    { { "item", kv.Value.ItemId }, { "doses", (long)kv.Value.Doses }, { "auto", kv.Value.Auto } };
            d["potions"] = potions;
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
            d["gearSets"] = new Dictionary<string, object> { { "worn", s.GearSetWorn }, { "last", s.GearSetLast }, { "sets", sets } };
            // Additive too: saves without it load with every skill point unspent.
            var talents = new Dictionary<string, object>();
            foreach (var kv in s.Talents) if (kv.Value > 0) talents[kv.Key] = (long)kv.Value;
            d["talents"] = talents;
            // Additive: saves without it load with no proficiency and empty rotations.
            var prof = new Dictionary<string, object>();
            foreach (var kv in s.StyleProficiency) if (kv.Value > 0) prof[kv.Key] = kv.Value;
            var rot = new Dictionary<string, object>();
            foreach (var kv in s.Rotation) if (kv.Value.Count > 0) rot[kv.Key] = new List<object>(kv.Value);
            d["abilities"] = new Dictionary<string, object> { { "proficiency", prof }, { "rotation", rot } };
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
        }

        /// <summary>Overtime, the farm, foremen, quests, ranks and the exchange.</summary>
        static void WriteSystems(GameState s, Dictionary<string, object> d)
        {
            // Additive: saves without it load with no overtime.
            var overtime = new Dictionary<string, object>();
            foreach (var kv in s.Overtime) if (kv.Value > 0) overtime[kv.Key] = kv.Value;
            d["overtime"] = overtime;
            // Temp workers: seconds left and what that time cost (refunded on the first hire). Additive too.
            var temp = new Dictionary<string, object>();
            foreach (var kv in s.TempWorkers)
            {
                if (kv.Value <= 0) continue;
                double paid;
                s.TempWorkersPaid.TryGetValue(kv.Key, out paid);
                temp[kv.Key] = new Dictionary<string, object> { { "left", kv.Value }, { "paid", paid } };
            }
            d["tempWorkers"] = temp;
            // Farming's field (v14; older saves are migrated by FarmField).
            var plots = new List<object>();
            foreach (var p in s.FarmPlots)
            {
                var e = new Dictionary<string, object> { { "open", p.Open }, { "planted", p.Planted }, { "grown", Math.Max(0, p.Grown) } };
                if (p.CropId != null) e["crop"] = p.CropId;
                if (p.Composted) e["compost"] = true;
                plots.Add(e);
            }
            d["farm"] = new Dictionary<string, object> { { "plots", plots }, { "autoCompost", s.AutoCompost } };
            // Husbandry's pens. Additive: saves without them load with the first small slot open and no animals.
            var pens = new List<object>();
            foreach (var p in s.Pens)
            {
                var e = new Dictionary<string, object> { { "open", p.Open } };
                if (p.AnimalId != null)
                {
                    e["animal"] = p.AnimalId;
                    e["needs"] = new List<object> { p.Needs[0], p.Needs[1], p.Needs[2] };
                    e["maxed"] = new List<object> { p.Maxed[0], p.Maxed[1], p.Maxed[2] };
                    e["grown"] = new List<object> { p.Grown[0], p.Grown[1], p.Grown[2] };
                }
                pens.Add(e);
            }
            // "breed" is additive: a pair from before breeding took time starts at 0.
            var pensOut = new Dictionary<string, object> { { "slots", pens }, { "clock", Math.Max(0, s.PenClock) }, { "breed", Math.Max(0, s.BreedProgress) } };
            // Additive: none = every animal in the bank is new. Each animal is its three needs, which are maxed, then its part-grown produce.
            var stocked = new Dictionary<string, object>();
            foreach (var kv in s.Stocked.ByItem)
            {
                var list = new List<object>();
                foreach (var a in kv.Value) list.Add(new List<object> { a.Needs[0], a.Needs[1], a.Needs[2], a.Maxed[0], a.Maxed[1], a.Maxed[2], a.Grown[0], a.Grown[1], a.Grown[2] });
                stocked[kv.Key] = list;
            }
            if (stocked.Count > 0) pensOut["stocked"] = stocked;
            d["pens"] = pensOut;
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
            if (s.RankThings.Count > 0) d["rankThings"] = new List<object>(s.RankThings); // only from v33 and older saves
            if (s.SeedRanks) d["seedRanks"] = true; // loaded from an old save but not seeded yet (no Game made)
            // Additive: saves without it load with no pressure on Exchange prices.
            var pressure = new Dictionary<string, object>();
            foreach (var kv in s.ExchangePressure) if (kv.Value != 0) pressure[kv.Key] = kv.Value;
            d["exchange"] = pressure;
            // Additive: saves without it load with full stock.
            var taken = new Dictionary<string, object>();
            foreach (var kv in s.ExchangeTaken) if (kv.Value > 0) taken[kv.Key] = kv.Value;
            d["exchangeTaken"] = taken;
            WriteTutorial(s, d);
            WriteHall(s, d);
            WriteSlayer(s, d);
            WriteTrading(s, d);
            WriteWells(s, d);
            WriteHome(s, d);
            WriteNotify(s, d);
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
                ProfileName = Format.PlayerText(Json.GetString(d, "profileName", "Player")),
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
            // Additive: older saves start at serial 0 and have never been exported.
            s.SaveSerial = Math.Max(0, Json.GetLong(d, "saveSerial"));
            var exported = Json.GetString(d, "lastExportUtc");
            s.LastExportUtc = exported != null ? ParseTime(exported) : DateTime.MinValue;

            ReadSkillsAndLook(d, s);
            ReadBankSettings(d, s);
            ReadWorld(d, s);
            ReadCombat(d, s);
            ReadSystems(d, s);
            return s;
        }

        /// <summary>Bank items, skills, the current action, stats, pets, upgrades, cosmetics and the player's look.</summary>
        static void ReadSkillsAndLook(Dictionary<string, object> d, GameState s)
        {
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
                    var proficiency = Json.GetObject(e, "proficiency");
                    if (proficiency != null)
                        foreach (var m in proficiency)
                            st.ProficiencyXp[m.Key] = m.Value is long ? (long)m.Value : m.Value is double ? (double)m.Value : 0;
                }

            // Additive: older saves have no last action, so the idle bar has nothing to resume.
            var la = Json.GetObject(d, "lastAction");
            if (la != null)
                s.LastAction = new ActionSave
                {
                    Kind = Json.GetString(la, "kind"),
                    SkillId = Json.GetString(la, "skill"),
                    NodeId = Json.GetString(la, "node"),
                    MonsterId = Json.GetString(la, "monster"),
                    PenSlot = (int)Json.GetDouble(la, "pen", -1),
                    Care = (int)Json.GetDouble(la, "care", 0),
                    Round = Json.GetBool(la, "round"),
                    DungeonId = Json.GetString(la, "dungeon"),
                    Slayer = Json.GetBool(la, "slayer"),
                };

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
                    // Additive: Husbandry tending (a pen slot and a care); older saves weren't tending.
                    PenSlot = (int)Json.GetDouble(a, "pen", -1),
                    Care = (int)Json.GetDouble(a, "care", 0),
                    Round = Json.GetBool(a, "round"),
                    // Additive: a dungeon run (which fight of it) and a hunt started from the Slayer page.
                    DungeonId = Json.GetString(a, "dungeon"),
                    Fight = Json.GetInt(a, "fight"),
                    Slayer = Json.GetBool(a, "slayer"),
                    // Additive: a Storm Philter's leftover damage; older saves have none.
                    Spill = Json.GetInt(a, "spill"),
                    // Additive: each worker's own swing; older saves start the workers' swings afresh.
                    CrewTimers = ReadDoubles(Json.GetArray(a, "crew")),
                    // Additive: how long you've stayed at a node that settles; older saves start it over.
                    Stayed = Json.GetDouble(a, "stayed", 0),
                };
            if (s.LastAction == null && s.CurrentAction != null)
                s.LastAction = s.CurrentAction.Again(); // older saves: what was running is the last action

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
                        Training = (int)Math.Max(0, Math.Min(PetTraining.MaxLevel, Json.GetLong(e, "training"))),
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

            var colorsObj = Json.GetObject(d, "themeColors");
            if (colorsObj != null)
                foreach (var kv in colorsObj)
                {
                    ThemePart part;
                    ThemePick pick;
                    if (Enum.TryParse(kv.Key, out part) && Enum.IsDefined(typeof(ThemePart), part) && ThemeColors.TryDecode(kv.Value as string, out pick))
                        s.Cosmetics.Colors[part] = pick;
                }

            var lookObj = Json.GetObject(d, "look");
            if (lookObj != null)
                foreach (var kv in lookObj)
                {
                    LookPart part;
                    if (kv.Value is string && Enum.TryParse(kv.Key, out part) && Enum.IsDefined(typeof(LookPart), part))
                        s.Look.Picked[part] = (string)kv.Value;
                }
            s.Look.Outfit = Json.GetString(d, "outfit"); // an unknown id reads as the default (Game.OutfitOf)
            s.Look.MixFromJson(Json.GetObject(d, "outfitMix"));
            s.Look.Held = Json.GetString(d, "lookHeld");
            s.Look.Weapon = Json.GetString(d, "lookWeapon"); // likewise (Game.WeaponOf)
            s.Look.OwnWeapon = Json.GetBool(d, "ownWeapon");
            var mastery = Json.GetArray(d, "masterySeen");
            if (mastery != null) foreach (var o in mastery) if (o is string) s.MasterySeen.Add((string)o);
        }

        /// <summary>Locked items, bank tabs and order, placeholders, what's been seen, and node materials. Needs the bank read first.</summary>
        /// <summary>A JSON array of numbers (whole or not) as doubles; null when missing or empty.</summary>
        static List<double> ReadDoubles(List<object> arr)
        {
            if (arr == null || arr.Count == 0) return null;
            var list = new List<double>();
            foreach (var o in arr) list.Add(o is long ? (long)o : o is double ? (double)o : 0);
            return list;
        }

        static void ReadBankSettings(Dictionary<string, object> d, GameState s)
        {
            var locked = Json.GetArray(d, "locked");
            if (locked != null) foreach (var o in locked) if (o is string) s.LockedItems.Add((string)o);
            var bankTabs = Json.GetArray(d, "bankTabs");
            if (bankTabs != null)
                foreach (var o in bankTabs)
                {
                    var td = o as Dictionary<string, object>;
                    if (td == null) continue;
                    var t = new BankTab { Name = Format.PlayerText(Json.GetString(td, "name")) ?? "Tab", IconId = Json.GetString(td, "icon") };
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
            var bait = Json.GetObject(d, "bait"); // checked against the content by Bait.Normalize when the Game is made
            if (bait != null)
            {
                var on = Json.GetArray(bait, "on");
                if (on != null) foreach (var o in on) if (o is string) s.BaitOn.Add((string)o);
                var left = Json.GetObject(bait, "left");
                if (left != null) foreach (var kv in left) s.BaitLeft[kv.Key] = Json.GetInt(left, kv.Key);
            }
        }

        /// <summary>Devotion, the world map, achievements, history, daily tasks and the queue.</summary>
        static void ReadWorld(Dictionary<string, object> d, GameState s)
        {
            var devotion = Json.GetObject(d, "devotion");
            if (devotion != null)
            {
                s.Patron = Json.GetString(devotion, "patron", null);
                var favor = Json.GetObject(devotion, "favor");
                if (favor != null)
                    foreach (var kv in favor)
                    {
                        double f = kv.Value is double ? (double)kv.Value : kv.Value is long ? (long)kv.Value : 0;
                        if (f > 0 && !double.IsNaN(f) && !double.IsInfinity(f)) s.Favor[kv.Key] = Math.Min(Devotion.MaxFavor, f);
                    }
                var offerings = Json.GetObject(devotion, "offerings");
                if (offerings != null) foreach (var kv in offerings) if (kv.Value is string) s.Offerings[kv.Key] = (string)kv.Value;
                var censer = Json.GetObject(devotion, "censer"); // checked against the content by Incense.Normalize
                if (censer != null)
                {
                    s.Censer.ItemId = Json.GetString(censer, "item", null);
                    s.Censer.Actions = Json.GetInt(censer, "burns");
                    s.Censer.Auto = Json.GetBool(censer, "auto", true);
                }
                var rite = Json.GetObject(devotion, "rite"); // an unknown god is dropped by Game.NormalizeRite
                if (rite != null)
                {
                    double left = Json.GetDouble(rite, "seconds");
                    s.RiteGod = Json.GetString(rite, "god", null);
                    s.RiteSeconds = left > 0 && !double.IsNaN(left) && !double.IsInfinity(left) ? Math.Min(Devotion.RiteMaxSeconds, left) : 0;
                    if (s.RiteSeconds <= 0) s.RiteGod = null;
                }
            }

            var map = Json.GetObject(d, "map");
            if (map != null)
            {
                var charted = Json.GetArray(map, "charted");
                if (charted != null)
                    foreach (var o in charted)
                        if (o is long && WorldMap.InRange((int)(long)o) && WorldMap.Chartable((int)(long)o)) s.MapCharted.Add((int)(long)o);
                var sea = Json.GetArray(map, "sea"); // added 2026-12-20 (v24); older saves have none
                if (sea != null)
                    foreach (var o in sea)
                        if (o is long && WorldMap.InRange((int)(long)o) && WorldMap.IsSea((int)(long)o)) s.SeaCharted.Add((int)(long)o);
                var surveys = Json.GetObject(map, "surveys");
                if (surveys != null)
                    foreach (var kv in surveys)
                    {
                        int tile, n = Json.GetInt(surveys, kv.Key);
                        if (int.TryParse(kv.Key, System.Globalization.NumberStyles.Integer, System.Globalization.CultureInfo.InvariantCulture, out tile)
                            && WorldMap.InRange(tile) && !s.MapCharted.Contains(tile) && !s.SeaCharted.Contains(tile) && n > 0) s.MapSurveys[tile] = n;
                    }
                var targets = Json.GetObject(map, "targets");
                if (targets != null) foreach (var kv in targets) if (kv.Value is long) s.SurveyTargets[kv.Key] = Json.GetInt(targets, kv.Key);
                s.MapAutoExplore = Json.GetBool(map, "auto");
                var mapQueue = Json.GetArray(map, "queue"); // added 2026-12-20; older saves have none (an empty queue)
                if (mapQueue != null)
                    foreach (var o in mapQueue)
                        if (o is long && WorldMap.InRange((int)(long)o) && WorldMap.Chartable((int)(long)o) && !s.MapQueue.Contains((int)(long)o))
                            s.MapQueue.Add((int)(long)o);
                var pois = Json.GetArray(map, "pois");
                if (pois != null) foreach (var o in pois) if (o is string) s.PoisExplored.Add((string)o);
                var kept = Json.GetArray(map, "kept"); // v29
                if (kept != null) foreach (var o in kept) if (o is string) s.HiddenKept.Add((string)o);
                var poiSurveys = Json.GetObject(map, "poiSurveys");
                if (poiSurveys != null)
                    foreach (var kv in poiSurveys)
                    {
                        int n = Json.GetInt(poiSurveys, kv.Key);
                        if (n > 0 && !s.PoisExplored.Contains(kv.Key)) s.PoiProgress[kv.Key] = n;
                    }
            }

            var ach = Json.GetObject(d, "achievements");
            if (ach != null) foreach (var kv in ach) s.Achievements[kv.Key] = ParseTime(kv.Value as string);

            var hist = Json.GetObject(d, "history");
            if (hist != null)
            {
                s.History.Clock = Json.GetDouble(hist, "clock");
                var ids = Json.GetArray(hist, "skills");
                if (ids != null) foreach (var o in ids) if (o is string) s.History.SkillIds.Add((string)o);
                var rows = Json.GetArray(hist, "samples");
                var last = new double[s.History.SkillIds.Count]; // a sample lists only what moved (AddIfChanged)
                if (rows != null)
                    foreach (var o in rows)
                    {
                        var r = o as List<object>;
                        if (r == null || r.Count < 4) continue;
                        for (int i = 4; i + 1 < r.Count; i += 2)
                        {
                            double column = Num(r[i]);
                            if (column >= 0 && column < last.Length) last[(int)column] = Num(r[i + 1]);
                        }
                        var xp = (double[])last.Clone();
                        s.History.Samples.Add(new HistorySample { T = Num(r[0]), Coins = (long)Num(r[1]), Earned = (long)Num(r[2]), TotalLevel = (int)Num(r[3]), Xp = xp });
                    }
                var spans = Json.GetArray(hist, "offline"); // absent in older saves: no offline marks
                if (spans != null)
                    foreach (var o in spans)
                    {
                        var r = o as List<object>;
                        if (r != null && r.Count >= 2) s.History.Offline.Add(new HistorySpan(Num(r[0]), Num(r[1])));
                    }
            }

            var daily = Json.GetObject(d, "daily");
            if (daily != null)
            {
                s.Daily.Day = Json.GetInt(daily, "day", -1);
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
            s.QueueRunDone = Math.Max(0, Json.GetInt(d, "queueRunDone"));
            s.QueueRunSeconds = Math.Max(0, Json.GetDouble(d, "queueRunSeconds"));
            s.QueueHoursBought = Math.Max(0, Math.Min(GameRules.QueueMaxHours - GameRules.QueueBaseHours, Json.GetInt(d, "queueHours")));
        }

        /// <summary>Thieving, combat, worn gear and gear sets, areas, talents and totem stacks.</summary>
        static void ReadCombat(Dictionary<string, object> d, GameState s)
        {
            var th = Json.GetObject(d, "thieving");
            if (th != null)
            {
                s.TeaItemId = Json.GetString(th, "tea");
                s.PlayerStature = Json.GetDouble(th, "stature", -1);
                s.TeaHintDone = Json.GetBool(th, "teaHintDone"); // additive: older saves show the hint once if you've been caught
                // Additive: each worker's hidden Stature; older saves have them all full.
                s.WorkerStature = ReadDoubles(Json.GetArray(th, "workers")) ?? new List<double>();
            }
            var potions = Json.GetObject(d, "potions"); // checked against the content by Potions.Normalize when the Game is made
            if (potions != null)
                foreach (var kind in Potions.Kinds)
                {
                    var p = Json.GetObject(potions, kind == PotionKind.Combat ? "combat" : "skilling");
                    if (p == null) continue;
                    string item = Json.GetString(p, "item"); // null: an empty slot keeping its Auto-drink choice
                    s.Potions[kind] = new PotionSlot { ItemId = item, Doses = Json.GetInt(p, "doses"), Auto = Json.GetBool(p, "auto", true) };
                }
            var c = Json.GetObject(d, "combat");
            if (c != null)
            {
                s.FoodItemId = Json.GetString(c, "food");
                s.PlayerHp = Json.GetDouble(c, "hp", -1);
                s.SpellId = Json.GetString(c, "spell");
                s.ArrowId = Json.GetString(c, "arrow");
                s.ScoutingReportsOff = Json.GetBool(c, "reportsOff");
                s.CombatStyle = Json.GetString(c, "style");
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
                s.GearSetLast = Json.GetString(gs, "last");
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
            var ab = Json.GetObject(d, "abilities");
            if (ab != null)
            {
                var prof = Json.GetObject(ab, "proficiency");
                if (prof != null) foreach (var kv in prof) { double xp = Json.GetDouble(prof, kv.Key); if (xp > 0) s.StyleProficiency[kv.Key] = xp; }
                var rot = Json.GetObject(ab, "rotation");
                if (rot != null)
                    foreach (var kv in rot)
                    {
                        var ids = kv.Value as List<object>;
                        if (ids == null) continue;
                        var list = new List<string>();
                        foreach (var o in ids) if (o is string && !list.Contains((string)o)) list.Add((string)o);
                        s.Rotation[kv.Key] = list;
                    }
            }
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
        }

        /// <summary>The Reaper, overtime, the farm, the exchange, ranks, foremen and quests.</summary>
        static void ReadSystems(Dictionary<string, object> d, GameState s)
        {
            ReadTutorial(d, s);
            ReadHall(d, s);
            ReadSlayer(d, s);
            ReadTrading(d, s);
            ReadWells(d, s);
            ReadHome(d, s);
            ReadNotify(d, s);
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
            var tw = Json.GetObject(d, "tempWorkers");
            if (tw != null)
                foreach (var kv in tw)
                {
                    var o = kv.Value as Dictionary<string, object>;
                    if (o == null) continue;
                    double left = Math.Min(GameRules.OvertimeMaxSeconds, Json.GetDouble(o, "left"));
                    double paid = Json.GetDouble(o, "paid");
                    if (!(left > 0)) continue;
                    s.TempWorkers[kv.Key] = left;
                    s.TempWorkersPaid[kv.Key] = paid > 0 && !double.IsNaN(paid) ? paid : 0;
                }
            var farm = Json.GetObject(d, "farm");
            if (farm != null)
            {
                var fp = Json.GetArray(farm, "plots");
                for (int i = 0; fp != null && i < fp.Count && i < s.FarmPlots.Length; i++)
                {
                    var e = fp[i] as Dictionary<string, object>;
                    if (e == null) continue;
                    double grown = Json.GetDouble(e, "grown");
                    var p = s.FarmPlots[i];
                    p.CropId = Json.GetString(e, "crop");
                    p.Planted = p.CropId != null && Json.GetBool(e, "planted");
                    p.Grown = grown >= 0 && !double.IsNaN(grown) && !double.IsInfinity(grown) ? grown : 0;
                    p.Open = i == 0 || Json.GetBool(e, "open");
                    p.Composted = p.Planted && Json.GetBool(e, "compost"); // additive: older plots had none
                }
                // Additive: saves from before the compost bin start with Auto-compost on.
                s.AutoCompost = !farm.ContainsKey("autoCompost") || Json.GetBool(farm, "autoCompost");
            }
            var pensObj = Json.GetObject(d, "pens");
            if (pensObj != null)
            {
                double clock = Json.GetDouble(pensObj, "clock");
                s.PenClock = clock >= 0 && clock <= GameRules.PenHarvestSeconds ? clock : 0;
                double breed = Json.GetDouble(pensObj, "breed");
                s.BreedProgress = breed >= 0 && breed <= 1 ? breed : 0;
                var ps = Json.GetArray(pensObj, "slots");
                for (int i = 0; ps != null && i < ps.Count && i < s.Pens.Length; i++)
                {
                    var e = ps[i] as Dictionary<string, object>;
                    if (e == null) continue;
                    var p = s.Pens[i];
                    p.Open = i == 0 || Json.GetBool(e, "open");
                    p.AnimalId = Json.GetString(e, "animal");
                    var needs = Json.GetArray(e, "needs");
                    for (int k = 0; k < p.Needs.Length; k++)
                    {
                        double v = needs != null && k < needs.Count && needs[k] is double ? (double)needs[k] : needs != null && k < needs.Count && needs[k] is long ? (long)needs[k] : 0;
                        p.Needs[k] = v >= 0 && v <= 100 && !double.IsNaN(v) ? v : 0;
                    }
                    var maxed = Json.GetArray(e, "maxed"); // additive: older saves have nothing maxed
                    for (int k = 0; k < p.Maxed.Length; k++)
                    {
                        p.Maxed[k] = maxed != null && k < maxed.Count && maxed[k] is bool && (bool)maxed[k];
                        if (p.Maxed[k]) p.Needs[k] = 100;
                    }
                    var grown = Json.GetArray(e, "grown"); // additive: older saves have nothing part-grown
                    for (int k = 0; k < p.Grown.Length; k++) p.Grown[k] = grown != null && k < grown.Count ? Part(grown[k]) : 0;
                }
                var stocked = Json.GetObject(pensObj, "stocked");
                if (stocked != null)
                    foreach (var kv in stocked)
                    {
                        var list = kv.Value as List<object>;
                        if (list == null) continue;
                        foreach (var o in list)
                        {
                            var e = o as List<object>;
                            if (e == null || e.Count < 6) continue;
                            var needs = new double[3];
                            var maxed = new bool[3];
                            for (int k = 0; k < 3; k++)
                            {
                                maxed[k] = e[3 + k] is bool && (bool)e[3 + k];
                                double v = Num(e[k]);
                                needs[k] = maxed[k] ? 100 : v >= 0 && v <= 100 ? v : 0;
                            }
                            var grown = new double[PenSlot.MaxOutputs]; // additive: 6 values before it
                            for (int k = 0; k < grown.Length; k++) grown[k] = e.Count > 6 + k ? Part(e[6 + k]) : 0;
                            s.Stocked.Keep(kv.Key, needs, maxed, grown); // never more than the bank holds
                        }
                    }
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
            var things = Json.GetArray(d, "rankThings");
            if (things != null) foreach (var o in things) if (o is string) s.RankThings.Add((string)o);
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
        }

        static Dictionary<string, object> QueueToJson(QueueEntry e)
        {
            var d = new Dictionary<string, object>
            {
                { "kind", e.Kind }, { "skill", e.SkillId }, { "node", e.NodeId }, { "monster", e.MonsterId },
                { "minutes", (long)e.Minutes }, { "elapsed", e.Elapsed },
                { "limit", e.Limit.ToString() }, { "amount", (long)e.Amount }, { "done", e.Done },
            };
            if (e.DungeonId != null) d["dungeon"] = e.DungeonId;
            if (e.ItemId != null) d["item"] = e.ItemId;
            if (e.OnlyNew) d["onlyNew"] = true;
            return d;
        }

        static QueueEntry QueueFromJson(Dictionary<string, object> o)
        {
            if (o == null) return null;
            QueueLimit limit;
            if (!Enum.TryParse(Json.GetString(o, "limit", "UntilStops"), out limit)) limit = QueueLimit.UntilStops;
            return new QueueEntry
            {
                Kind = Json.GetString(o, "kind", ActionSave.KindSkill), SkillId = Json.GetString(o, "skill"),
                NodeId = Json.GetString(o, "node"), MonsterId = Json.GetString(o, "monster"), DungeonId = Json.GetString(o, "dungeon"),
                Minutes = Json.GetInt(o, "minutes"), Elapsed = Json.GetDouble(o, "elapsed"),
                Limit = limit, Amount = Json.GetInt(o, "amount"), Done = Json.GetDouble(o, "done"),
                ItemId = Json.GetString(o, "item"), OnlyNew = Json.GetBool(o, "onlyNew"),
            };
        }

        /// <summary>The save's "version" without reading the rest (0 when unreadable).</summary>
        public static long PeekVersion(string json) { return PeekLong(json, "version"); }

        /// <summary>The save's "saveSerial" without parsing the whole file (0 when missing or unreadable).</summary>
        public static long PeekSerial(string json) { return PeekLong(json, "saveSerial"); }

        /// <summary>A top-level whole number found by text search: cheap enough to run before every save. Keys are
        /// unique words in a save (no item, skill or stat id is "version" or "saveSerial").</summary>
        static long PeekLong(string json, string key)
        {
            if (json == null) return 0;
            int i = json.IndexOf("\"" + key + "\"", StringComparison.Ordinal);
            if (i < 0) return 0;
            i += key.Length + 2;
            while (i < json.Length && (json[i] == ' ' || json[i] == ':' || json[i] == '\n' || json[i] == '\r' || json[i] == '\t')) i++;
            long v = 0;
            int start = i;
            while (i < json.Length && json[i] >= '0' && json[i] <= '9' && i - start < 18) v = v * 10 + (json[i++] - '0');
            return v;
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

        /// <summary>A saved part of one item: 0 up to (not at) 1, else 0.</summary>
        static double Part(object o) { double v = Num(o); return v >= 0 && v < 1 ? v : 0; }

        static double Num(object o)
        {
            if (o is long) return (long)o;
            if (o is double) return (double)o;
            if (o is int) return (int)o;
            return 0;
        }
    }
}
