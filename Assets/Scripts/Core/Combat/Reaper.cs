using System;
using System.Collections.Generic;

namespace Rovlem
{
    /// <summary>
    /// The Reaper's claim on the player (saved as <c>"reaper"</c>). Dying in combat brings him:
    /// <list type="bullet">
    /// <item>Wearing gear: he waits (<see cref="Offer"/>) until you give him one piece of what you wore. It goes to his Keep,
    /// where you can buy it back for a toll (<see cref="Reaper.Toll"/>). Combat is locked while he waits.</item>
    /// <item>Wearing nothing: he leaves the Reaper's Mark instead (<see cref="MarkSeconds"/>): less combat XP for a while
    /// of fighting.</item>
    /// </list>
    /// A death offline leaves him waiting for when the player comes back. Rules in <c>Game.Reaper.cs</c>.
    /// </summary>
    public sealed class ReaperState
    {
        /// <summary>The pieces worn at death that he'll take one of. Not empty = he awaits your choice.</summary>
        public readonly List<string> Offer = new List<string>();
        /// <summary>When he came (game clock, so simulated time offline): "he has waited 3h".</summary>
        public DateTime ArrivedUtc;
        /// <summary>Items he holds, by id: bought back one at a time for a toll.</summary>
        public readonly Dictionary<string, long> Keep = new Dictionary<string, long>();
        /// <summary>Seconds of fighting left on the Reaper's Mark (only combat time runs it down).</summary>
        public double MarkSeconds;
    }

    /// <summary>Reaper rules that need no Game: tolls, the Mark's XP cut, what counts as worn.</summary>
    public static class Reaper
    {
        public static bool Awaits(GameState s) { return s.Reaper.Offer.Count > 0; }
        public static bool Marked(GameState s) { return s.Reaper.MarkSeconds > 0; }

        /// <summary>Coins to buy one of this item back from his Keep.</summary>
        public static long Toll(ItemDef item)
        {
            long share = item == null ? 0 : (long)Math.Ceiling(item.SellValue * GameRules.ReaperTollShare);
            return Math.Max(GameRules.ReaperTollMin, share);
        }

        /// <summary>The gear worn now, each piece once (an outfit fills three slots); pockets (totems) don't count.</summary>
        public static List<string> WornGear(GameState s)
        {
            var list = new List<string>();
            foreach (var slot in Gear.Slots)
            {
                if (Totems.IsPocket(slot)) continue;
                var id = Gear.Worn(s, slot);
                if (id != null && !list.Contains(id)) list.Add(id);
            }
            return list;
        }

        /// <summary>XP multiplier from the Mark: cut for combat skills while it lasts, else 1.</summary>
        public static double XpMultiplier(GameContent c, GameState s, string skillId)
        {
            if (!Marked(s)) return 1;
            var sk = c.Skill(skillId);
            return sk != null && sk.Kind == SkillKind.Combat ? 1 - GameRules.ReaperMarkXpCut : 1;
        }

        public static long KeepCount(GameState s)
        {
            long n = 0;
            foreach (var kv in s.Reaper.Keep) n += kv.Value;
            return n;
        }
    }
}
