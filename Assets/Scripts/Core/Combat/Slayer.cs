using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
{
    /// <summary>A Slayer poster: defeat <see cref="Amount"/> of one monster, or clear a dungeon that many times.</summary>
    public sealed class SlayerTask
    {
        /// <summary>What it wants: one of the two is set.</summary>
        public string MonsterId, DungeonId;
        public int Amount;
        public int Done;
        /// <summary>The key of the line saying why it's wanted, or null (<see cref="SlayerReasons"/>).</summary>
        public string Why;

        /// <summary>The monster or dungeon id (no two are the same).</summary>
        public string TargetId { get { return DungeonId ?? MonsterId; } }
        public bool IsDungeon { get { return DungeonId != null; } }
        public int Left { get { return Math.Max(0, Amount - Done); } }
    }

    /// <summary>
    /// The Slayer skill's board (saved as <c>"slayer"</c>): the poster you work on, up to three to pick the next from, the
    /// points finished ones paid, and what the points bought. Rules in <c>Game.Slayer.cs</c>.
    /// </summary>
    public sealed class SlayerState
    {
        /// <summary>The poster you work on; null until there is something to hunt.</summary>
        public SlayerTask Current;
        /// <summary>The posters to pick from next.</summary>
        public readonly List<SlayerTask> Board = new List<SlayerTask>();
        /// <summary>The target picked to come next, or null (then one you can handle).</summary>
        public string Picked;
        public long Points;
        /// <summary>Targets torn down: never posted again until put back up.</summary>
        public readonly List<string> Torn = new List<string>();
    }

    /// <summary>What a Slayer level opens (<see cref="Slayer.Unlocks"/>); which field is set says what to show for it.</summary>
    public sealed class SlayerUnlock
    {
        public int Level;
        public string Name, Note;
        public bool Dungeons;
        public string BossId;
        public Outfit Outfit;
    }

    /// <summary>Slayer rules that need no Game: what may be posted, what counts, what the points buy.</summary>
    public static class Slayer
    {
        /// <summary>The Appearance outfit bought with points, and the charm for a pocket.</summary>
        public const string HunterOutfit = "bounty_hunter", Charm = "slayers_charm";
        /// <summary>What finished posters pay, as the player reads it; <see cref="PointsShort"/> where the page says the rest.</summary>
        public const string PointsName = "Slayer bounty points", PointsShort = "bounty points";

        /// <summary>Whether a kill of this monster (in this dungeon, or null) is what the poster you work on wants.</summary>
        public static bool Wants(GameState s, string monsterId, DungeonDef dungeon)
        {
            var t = s.Slayer.Current;
            if (t == null || monsterId == null) return false;
            return t.DungeonId != null ? dungeon != null && dungeon.Id == t.DungeonId : t.MonsterId == monsterId;
        }

        public static bool Wants(GameContent c, GameState s, MonsterDef m) { return m != null && Wants(s, m.Id, c.DungeonOf(m.Id)); }

        /// <summary>Extra damage against this monster (0.1 = +10%) from a Slayer's Charm in a pocket, while your poster wants it.</summary>
        public static double CharmBonus(GameContent c, GameState s, MonsterDef m)
        {
            if (s.Slayer.Current == null || !Wants(c, s, m)) return 0;
            return Math.Max(CharmIn(c, s, EquipSlot.Pocket), CharmIn(c, s, EquipSlot.Pocket2));
        }

        static double CharmIn(GameContent c, GameState s, EquipSlot slot)
        {
            var it = c.Item(Gear.Worn(s, slot));
            return it != null && it.Equip != null ? it.Equip.SlayerDamage : 0;
        }

        /// <summary>Its name on a poster ("Troll", "Troll Cave").</summary>
        public static string TargetName(GameContent c, string targetId)
        {
            var d = c.Dungeon(targetId);
            var m = d == null ? c.Monster(targetId) : null;
            return d != null ? d.Name : m != null ? m.Name : targetId;
        }

        /// <summary>The task in a sentence's end: "defeat 80 Trolls", "clear the Troll Cave 6 times".</summary>
        public static string Describe(GameContent c, SlayerTask t)
        {
            string name = TargetName(c, t.TargetId);
            return t.IsDungeon ? "clear the " + name + " " + t.Amount + " " + Format.Plural("time", t.Amount)
                : "defeat " + Format.Whole(t.Amount) + " " + Plural(name);
        }

        /// <summary>"Trolls", "Wolves" never came up: every monster's plural is an s.</summary>
        public static string Plural(string name) { return name + "s"; }

        /// <summary>Combat level a target is posted by.</summary>
        public static int LevelOf(GameContent c, string targetId)
        {
            var d = c.Dungeon(targetId);
            return d != null ? Dungeons.CombatLevel(c, d) : c.Monster(targetId).CombatLevel;
        }

        /// <summary>How the fights a poster asks for would go at your current stats.</summary>
        public static Threat ThreatOf(GameContent c, GameState s, SlayerTask t)
        {
            return t.IsDungeon ? Dungeons.ThreatOf(c, s, c.Dungeon(t.DungeonId)) : CombatFormulas.ThreatOf(c, s, c.Monster(t.MonsterId));
        }

        /// <summary>Slayer XP a task gives in all, before pets and other bonuses.</summary>
        public static double Xp(GameContent c, GameState s, SlayerTask t)
        {
            if (!t.IsDungeon) return t.Amount * XpPerKill(c.Monster(t.MonsterId));
            var d = c.Dungeon(t.DungeonId);
            double run = 0;
            for (int i = 0; i < Dungeons.FightsInRun(s, d); i++) run += XpPerKill(c.Monster(d.MonsterAt(i)));
            return t.Amount * run;
        }

        public static double XpPerKill(MonsterDef m) { return m.Hitpoints * GameRules.SlayerXpPerHp; }

        public static int Points(SlayerTask t) { return t.IsDungeon ? GameRules.SlayerPointsDungeon : GameRules.SlayerPointsMonster; }

        /// <summary>About how many seconds the rest of a task takes at your current stats (infinite when you can't win).</summary>
        public static double SecondsLeft(GameContent c, GameState s, SlayerTask t)
        {
            return t.Left * (t.IsDungeon ? Dungeons.RunSeconds(c, s, c.Dungeon(t.DungeonId)) : CombatFormulas.SecondsPerKill(c, s, c.Monster(t.MonsterId)));
        }

        /// <summary>Whether this can ever be posted: a monster with a task size (<see cref="MonsterDef.TaskKills"/>; the
        /// training dummies have none) or a dungeon.</summary>
        static bool Postable(GameContent c, string targetId)
        {
            if (c.Dungeon(targetId) != null) return true;
            var m = c.Monster(targetId);
            return m != null && m.TaskKills > 0;
        }

        /// <summary>
        /// What the board may post now, toughest first: monsters of open areas up to <see cref="GameRules.SlayerLevelsAbove"/>
        /// combat levels above yours, the <see cref="GameRules.SlayerPool"/> toughest of them, and dungeons you've found once
        /// Slayer is <see cref="GameRules.SlayerDungeonLevel"/>. Torn-down ones never.
        /// </summary>
        public static List<string> Targets(GameContent c, GameState s)
        {
            var list = new List<string>();
            int reach = CombatStyle.Level(s) + GameRules.SlayerLevelsAbove;
            foreach (var m in c.MonsterList)
            {
                var a = c.AreaOf(m.Id);
                if (m.TaskKills > 0 && a != null && Areas.IsOpen(s, a) && m.CombatLevel <= reach && !s.Slayer.Torn.Contains(m.Id)) list.Add(m.Id);
            }
            var order = new List<string>(list); // List.Sort isn't stable
            list.Sort((x, y) =>
            {
                int by = LevelOf(c, y).CompareTo(LevelOf(c, x));
                return by != 0 ? by : order.IndexOf(x).CompareTo(order.IndexOf(y));
            });
            if (list.Count > GameRules.SlayerPool) list.RemoveRange(GameRules.SlayerPool, list.Count - GameRules.SlayerPool);
            if (s.Level(SkillIds.Slayer) >= GameRules.SlayerDungeonLevel)
                foreach (var d in c.DungeonList)
                    if (Dungeons.IsOpen(s, d) && Dungeons.CombatLevel(c, d) <= reach && !s.Slayer.Torn.Contains(d.Id)) list.Insert(0, d.Id);
            return list;
        }

        /// <summary>The Slayer levels that open something, for the page's strip and the wiki.</summary>
        public static List<SlayerUnlock> Unlocks(GameContent c)
        {
            var list = new List<SlayerUnlock> { new SlayerUnlock { Level = 1, Name = "Slayer tasks", Note = "wanted posters" } };
            if (c.DungeonList.Count > 0) list.Add(new SlayerUnlock { Level = GameRules.SlayerDungeonLevel, Name = "Dungeon tasks", Note = "for dungeons you've found", Dungeons = true });
            foreach (var d in c.DungeonList) list.Add(new SlayerUnlock { Level = d.BossSlayerLevel, Name = c.Monster(d.BossId).Name, Note = "boss of the " + d.Name, BossId = d.BossId });
            var o = MasteryOutfits.For(SkillIds.Slayer);
            if (o != null) list.Add(new SlayerUnlock { Level = MasteryOutfits.Level, Name = o.Name, Note = "mastery outfit", Outfit = o });
            list.Sort((a, b) => a.Level.CompareTo(b.Level));
            return list;
        }

        /// <summary>Drops tasks and torn targets the content no longer has (a save from another version).</summary>
        internal static void Normalize(GameContent c, GameState s)
        {
            var st = s.Slayer;
            if (st.Current != null && !Valid(c, st.Current)) st.Current = null;
            var seen = new HashSet<string>();
            if (st.Current != null) seen.Add(st.Current.TargetId);
            st.Board.RemoveAll(t => !Valid(c, t) || !seen.Add(t.TargetId));
            if (st.Board.Count > GameRules.SlayerPosters) st.Board.RemoveRange(GameRules.SlayerPosters, st.Board.Count - GameRules.SlayerPosters);
            if (st.Picked != null && !st.Board.Exists(t => t.TargetId == st.Picked)) st.Picked = null;
            st.Torn.RemoveAll(id => !Postable(c, id));
            if (st.Torn.Count > GameRules.SlayerTornMax) st.Torn.RemoveRange(GameRules.SlayerTornMax, st.Torn.Count - GameRules.SlayerTornMax);
        }

        static bool Valid(GameContent c, SlayerTask t)
        {
            return t.Amount > 0 && t.Done >= 0 && t.Done < t.Amount && (t.DungeonId == null) != (t.MonsterId == null)
                && (t.IsDungeon ? c.Dungeon(t.DungeonId) != null : c.Monster(t.MonsterId) != null);
        }
    }
}
