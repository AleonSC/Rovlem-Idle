using System;

namespace Lemrov
{
    public sealed partial class Game
    {
        // ---------------- Devotion (Devotion.cs): patron, offerings, favor, relics ----------------

        /// <summary>A god's blessing tier changed (god id, new tier), by burning or by fading.</summary>
        public event Action<GodDef, int> FavorTierChanged;
        /// <summary>A god's relic turned up on the pyre.</summary>
        public event Action<GodDef, ItemDef> RelicFound;
        /// <summary>The patron changed (null = none).</summary>
        public event Action<GodDef> PatronChanged;

        /// <summary>Null if this god can be your patron now, else why not.</summary>
        public string CanWorship(string godId)
        {
            var g = Content.God(godId);
            if (g == null) return "Unknown god";
            if (State.Patron == g.Id) return g.Name + " is already your patron";
            int lvl = State.Skill(Devotion.SkillId).Level;
            if (lvl < g.Level) return "Needs Devotion level " + g.Level;
            return null;
        }

        /// <summary>Make this god your patron: the pyres burn for them from the next burn on. Free; the god you leave
        /// keeps their favor (it fades as always).</summary>
        public bool Worship(string godId, out string reason)
        {
            reason = CanWorship(godId);
            if (reason != null) return false;
            State.Patron = godId;
            InvalidateStats();
            if (PatronChanged != null) PatronChanged(Content.God(godId));
            return true;
        }

        /// <summary>The offering a god's pyres burn now: the player's pick, else the best one the bank holds, else the
        /// worst (so the pyre shows what it needs). Null for an unknown god.</summary>
        public OfferingDef Offering(GodDef g)
        {
            if (g == null || g.Offerings.Count == 0) return null;
            string id;
            if (State.Offerings.TryGetValue(g.Id, out id))
            {
                var picked = g.Offering(id);
                if (picked != null) return picked;
            }
            for (int i = g.Offerings.Count - 1; i >= 0; i--)
                if (State.Bank.Count(g.Offerings[i].ItemId) > 0) return g.Offerings[i];
            return g.Offerings[0];
        }

        /// <summary>True when the player picked this god's offering (false: the best one held is used).</summary>
        public bool OfferingPicked(GodDef g) { return g != null && State.Offerings.ContainsKey(g.Id) && g.Offering(State.Offerings[g.Id]) != null; }

        /// <summary>Pick what a god's pyres burn; null itemId goes back to "the best one held". False if it isn't one of theirs.</summary>
        public bool SetOffering(string godId, string itemId)
        {
            var g = Content.God(godId);
            if (g == null) return false;
            if (itemId == null) { State.Offerings.Remove(godId); return true; }
            if (g.Offering(itemId) == null) return false;
            State.Offerings[godId] = itemId;
            return true;
        }

        /// <summary>The offering a pyre burns now (the patron's), or null with no patron.</summary>
        OfferingDef PyreOffering(NodeDef node)
        {
            return node.Pyre == null ? null : Offering(Devotion.Patron(Content, State));
        }

        /// <summary>Favor one burn of this pyre wins now (0 with no patron).</summary>
        public double FavorPerBurn(NodeDef node)
        {
            var o = PyreOffering(node);
            return o == null ? 0 : o.Favor * node.Pyre.Scale * (1 + LitIncense().Favor);
        }

        /// <summary>Add (or take) favor, kept in 0..max; tells the UI and resets cached speeds when the tier changes.</summary>
        void ChangeFavor(GodDef g, double delta)
        {
            double before = Devotion.Favor(State, g.Id);
            double after = Math.Max(0, Math.Min(Devotion.MaxFavor, before + delta));
            if (after <= 0) State.Favor.Remove(g.Id);
            else State.Favor[g.Id] = after;
            int t0 = Devotion.Tier(before), t1 = Devotion.Tier(after);
            if (t0 == t1) return;
            InvalidateStats();
            if (FavorTierChanged != null) FavorTierChanged(g, t1);
        }

        /// <summary>One burn of a pyre completed: the patron's favor (<paramref name="favor"/>, worked out before the
        /// offering burnt), and a roll for their relic over the real seconds it took.</summary>
        internal void PyreBurned(NodeDef node, ActionCompletedInfo info, double favor, double seconds)
        {
            var g = Devotion.Patron(Content, State);
            if (g == null || node.Pyre == null) return;
            var incense = LitIncense();
            ChangeFavor(g, favor);
            info.Favor = favor;
            State.Stats.Add(Stat.FavorGained, favor);
            if (incense.Share > 0) // Glowcap incense: a share for every other god you could worship
            {
                int lvl = State.Skill(Devotion.SkillId).Level;
                foreach (var o in Content.GodList)
                    if (o != g && lvl >= o.Level) { ChangeFavor(o, favor * incense.Share); State.Stats.Add(Stat.FavorGained, favor * incense.Share); }
            }
            RollRelic(g, seconds * (1 + incense.Relic));
            SpendIncense();
        }

        /// <summary>The god's relic, once per <see cref="Devotion.RelicAverageHours"/> of burning for them on average,
        /// while you don't hold it.</summary>
        public ItemDef RollRelic(GodDef g, double seconds)
        {
            if (g == null || g.RelicId == null || State.Bank.Count(g.RelicId) > 0) return null;
            if (Rng.NextDouble() >= RelicChance(seconds)) return null;
            var relic = Content.Item(g.RelicId);
            GainItem(relic.Id, 1);
            State.Stats.Add(Stat.RelicsFound, 1);
            InvalidateStats();
            if (RelicFound != null) RelicFound(g, relic);
            return relic;
        }

        /// <summary>Chance per burn of this many seconds to find the patron's relic.</summary>
        public static double RelicChance(double seconds) { return Math.Max(0, seconds) / (Devotion.RelicAverageHours * 3600.0); }

        /// <summary>Every god's favor fades for dt seconds (half as fast while you hold their relic).</summary>
        void TickFavor(double dt)
        {
            if (State.Favor.Count == 0) return;
            foreach (var g in Content.GodList)
            {
                double f = Devotion.Favor(State, g.Id);
                if (f <= 0) continue;
                ChangeFavor(g, -Devotion.Decay(Content, State, g) * dt / 3600.0);
            }
        }

        /// <summary>Dev tool: set a god's favor.</summary>
        public void DevSetFavor(string godId, double favor)
        {
            var g = Content.God(godId);
            if (g != null) ChangeFavor(g, favor - Devotion.Favor(State, godId));
        }
    }
}
