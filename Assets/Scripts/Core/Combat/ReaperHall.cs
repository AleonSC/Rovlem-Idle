using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// The Reaper's Hall (saved as <c>"hall"</c>): his store past the tear, opened by the quest Beyond the Tear. From then
    /// on every kill sends him souls (the monster's armour tier, at least 1), and souls buy boons, protection and relics.
    /// Rules in <c>Game.ReaperHall.cs</c>.
    /// </summary>
    public sealed class SoulState
    {
        public long Souls;
        /// <summary>Mark for Death: the marked monster and the kills left on the mark (0: none).</summary>
        public string MarkMonster;
        public int MarkKills;
        /// <summary>Reaper's Hunger: seconds of fighting left on the combat XP boost.</summary>
        public double HungerSeconds;
        /// <summary>Borrowed Time charges held (each lives through one killing blow).</summary>
        public int Borrowed;
        /// <summary>Soul Ward held: the next death takes nothing.</summary>
        public bool Ward;
        /// <summary>Relics bought (each once, for good).</summary>
        public readonly HashSet<string> Relics = new HashSet<string>();
    }

    public enum HallGroup { Boon, Protection, Relic }

    /// <summary>Something the Reaper sells. Relics give an item, outfit, frame or pet (<see cref="Gives"/>).</summary>
    public sealed class HallOffer
    {
        public readonly string Id, Name, Effect;
        public readonly HallGroup Group;
        public readonly long Price;
        /// <summary>Relics: the item, outfit, cosmetic or pet id it unlocks.</summary>
        public readonly string Gives;

        public HallOffer(string id, string name, HallGroup group, long price, string effect, string gives = null)
        {
            Id = id; Name = name; Group = group; Price = price; Effect = effect; Gives = gives;
        }
    }

    /// <summary>Hall rules that need no Game: souls per kill, the offers, the mark's boosted drops.</summary>
    public static class ReaperHall
    {
        public const string QuestId = "beyond_the_tear";
        public const string Mark = "mark_for_death", Hunger = "reapers_hunger", Borrowed = "borrowed_time", Ward = "soul_ward";
        public const string Scythe = "reapers_scythe", Hood = "gravecloth_hood", Frame = "frame_grave", Shade = "pet_lantern_shade";
        /// <summary>The Appearance outfit the hood unlocks (CharacterLooks.Outfits).</summary>
        public const string HoodOutfit = "gravecloth";

        public static readonly HallOffer[] Offers =
        {
            new HallOffer(Mark, "Mark for Death", HallGroup.Boon, 500, "Pick a monster: its rare drops are twice as likely for your next 100 kills of it."),
            new HallOffer(Hunger, "Reaper's Hunger", HallGroup.Boon, 300, "+10% combat XP for 1 hour of fighting."),
            new HallOffer(Borrowed, "Borrowed Time", HallGroup.Boon, 250, "Live through one killing blow on 1 HP. Hold up to 3."),
            new HallOffer(Ward, "Soul Ward", HallGroup.Protection, 800, "Your next death, he takes nothing. Hold one at a time."),
            new HallOffer(Scythe, "Reaper's Scythe", HallGroup.Relic, 20000, "Melee weapon, worn at 95. Hits harder than astralite.", "reapers_scythe"),
            new HallOffer(Hood, "Gravecloth Hood", HallGroup.Relic, 6000, "Appearance outfit: your face in shadow, two pale eyes.", HoodOutfit),
            new HallOffer(Frame, "Grave Edges", HallGroup.Relic, 3000, "Card frame: bone-pale edges with a soul's glow.", "frame_grave"),
            new HallOffer(Shade, "Lantern Shade", HallGroup.Relic, 30000, "Pet: +3% combat XP in every style.", "pet_lantern_shade"),
        };

        public static HallOffer Offer(string id)
        {
            foreach (var o in Offers) if (o.Id == id) return o;
            return null;
        }

        public static bool Open(GameState s) { return Quests.IsDone(s, QuestId); }

        /// <summary>Souls a kill of this monster sends: its armour tier, at least 1.</summary>
        public static int SoulsFor(MonsterDef m) { return m == null ? 0 : Math.Max(1, m.ArmourTier); }

        /// <summary>A drop the Mark for Death doubles: one that is rare or very rare (under 5%).</summary>
        public static bool IsRare(Drop d) { return d.Chance < GameRules.HallRareBelow; }

        /// <summary>The monster's drops with the rare ones twice as likely (the mark's roll).</summary>
        public static IList<Drop> Marked(IList<Drop> drops)
        {
            var list = new List<Drop>(drops.Count);
            foreach (var d in drops)
            {
                var x = d;
                if (IsRare(d)) x.Chance = Math.Min(1, d.Chance * GameRules.HallMarkDropFactor);
                list.Add(x);
            }
            return list;
        }

        /// <summary>The monster's rarest drop (the mark picker shows it), or null with none rare.</summary>
        /// <remarks>Its ribbon (Home.cs) doesn't count: every monster has one, so it would always be the rarest.</remarks>
        public static Drop? Rarest(MonsterDef m)
        {
            Drop? best = null;
            if (m == null) return null;
            foreach (var d in Drop.Listed(m.Drops))
                if (IsRare(d) && !d.ItemId.StartsWith(Home.RibbonPrefix) && (best == null || d.Chance < best.Value.Chance)) best = d;
            return best;
        }

        /// <summary>Souls to buy one item back from his Keep: its coin toll over the souls' sale price, rounded up.</summary>
        public static long SoulToll(ItemDef item)
        {
            return Math.Max(1, (long)Math.Ceiling(Reaper.Toll(item) / (double)GameRules.HallSoulSellCoins));
        }

        /// <summary>XP multiplier from the Hunger: up for combat skills while it lasts, else 1.</summary>
        public static double HungerBonus(GameContent c, GameState s, string skillId)
        {
            if (s.Hall.HungerSeconds <= 0) return 0;
            var sk = c.Skill(skillId);
            return sk != null && sk.Kind == SkillKind.Combat ? GameRules.HallHungerXp : 0;
        }

        /// <summary>Whether a relic is bought.</summary>
        public static bool Owns(GameState s, string offerId) { return s.Hall.Relics.Contains(offerId); }

        /// <summary>The hood's outfit can be picked in Appearance only once bought (MasteryOutfits.Locked asks this too).</summary>
        public static bool OutfitLocked(GameState s, string outfitId) { return outfitId == HoodOutfit && !Owns(s, Hood); }
    }
}
