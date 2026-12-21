using System;

namespace Lemrov
{
    // Devotion's Altar (Devotion.cs: DedicationDef): dedicate a Husbandry animal to your patron for favor and a Rite.
    public sealed partial class Game
    {
        /// <summary>A Rite started, grew, or ran out (UI refresh).</summary>
        public event Action RiteChanged;

        /// <summary>Null if this animal can be dedicated now, else why not.</summary>
        public string CanDedicate(string itemId)
        {
            var it = Content.Item(itemId);
            if (it == null || it.Dedication == null) return "Only animals can be dedicated";
            if (State.Skill(Devotion.SkillId).Level < Devotion.AltarLevel) return "Needs Devotion level " + Devotion.AltarLevel;
            if (Devotion.Patron(Content, State) == null) return "Choose a patron god first";
            if (!State.Bank.Has(itemId, 1)) return "None in your bank";
            return null;
        }

        /// <summary>The Rite seconds a dedication of this animal would leave running for the patron (capped).</summary>
        public double RiteAfter(ItemDef animal)
        {
            var g = Devotion.Patron(Content, State);
            double now = g != null && Devotion.RiteOn(State, g.Id) ? State.RiteSeconds : 0;
            return Math.Min(Devotion.RiteMaxSeconds, now + animal.Dedication.RiteHours * 3600);
        }

        /// <summary>
        /// Dedicate an animal from the bank to the patron: its favor at once (past a full bar is lost), Devotion XP, and a
        /// Rite (blessing at Tier III) of its hours, added to a Rite already running for them (up to the cap). A Rite for
        /// another god is replaced.
        /// </summary>
        public bool Dedicate(string itemId, out string reason)
        {
            reason = CanDedicate(itemId);
            if (reason != null) return false;
            var it = Content.Item(itemId);
            var g = Devotion.Patron(Content, State);
            double rite = RiteAfter(it);
            State.Bank.TryRemove(itemId, 1);
            ChangeFavor(g, it.Dedication.Favor);
            State.Stats.Add(Stat.FavorGained, it.Dedication.Favor);
            State.Stats.Add(Stat.AnimalsDedicated, 1);
            AddXp(Devotion.SkillId, it.Dedication.Favor * Devotion.DedicationXpPerFavor, XpCharges.None);
            State.RiteGod = g.Id;
            State.RiteSeconds = rite;
            InvalidateStats();
            if (RiteChanged != null) RiteChanged();
            return true;
        }

        /// <summary>The Rite runs down for dt seconds (offline too); when it ends the blessing goes back to the favor's tier.</summary>
        void TickRite(double dt)
        {
            if (State.RiteGod == null) return;
            double used = Math.Min(dt, State.RiteSeconds);
            State.RiteSeconds -= used;
            State.Stats.Add(Stat.RiteSeconds, used);
            if (State.RiteSeconds > 1e-9) return;
            State.RiteSeconds = 0;
            State.RiteGod = null;
            InvalidateStats();
            if (RiteChanged != null) RiteChanged();
        }
    }
}
