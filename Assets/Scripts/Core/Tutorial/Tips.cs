using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>A one-time tip: shown once, the first time its system turns up (Settings → Help can turn tips off).</summary>
    public sealed class TipDef
    {
        public string Id;
        public string Title;
        /// <summary>Two or three plain sentences: what it is and why it matters. &lt;b&gt; marks the key words (TipPopup writes
        /// them in red ink).</summary>
        public string Body;
        /// <summary>The "Read more" wiki page (kind + id), or null for none.</summary>
        public WikiKind? WikiKind;
        public string WikiId;
    }

    /// <summary>The tips and when each is due. Checked by the Unity layer when nothing else is on screen; never during
    /// offline catch-up (whatever turned up offline is caught on the next check).</summary>
    public static class Tips
    {
        public const string Proficiency = "proficiency";
        public const string Pets = "pets";
        public const string WishOrbs = "wish_orbs";
        public const string Death = "death";
        public const string Quests = "quests";
        public const string ClickSpeed = "click_speed";

        /// <summary>Not a popup (so not in <see cref="All"/>): the glowing "click this tile" on Cartography's map, seen once
        /// a tile that can be worked is clicked (<see cref="Game.MapHintTile"/>).</summary>
        public const string MapTile = "map_tile";

        /// <summary>Proficiency level a node must reach before its tip shows (the first unlock).</summary>
        public const int ProficiencyAt = 5;

        public static readonly List<TipDef> All = new List<TipDef>
        {
            new TipDef { Id = ClickSpeed, Title = "Speed it up",
                Body = "Each click on the node or the action bar pushes your own swing <b>15% ahead</b> (workers keep their pace). Clicking is optional: it keeps going on its own." },
            new TipDef { Id = Proficiency, Title = "Proficiency",
                Body = "Every node you work <b>gets better on its own</b>, up to 99. The higher it is, the faster that node goes and the better your chance of extra output.",
                WikiKind = Lemrov.WikiKind.Topic, WikiId = Wiki.ProficiencyTopic },
            new TipDef { Id = Pets, Title = "Your first pet",
                Body = "Each skill has one pet, found by chance while you train it. A pet gives <b>+3% XP</b> in its skill for good. Pets now has its own page in the skill bar." },
            new TipDef { Id = WishOrbs, Title = "Wish orbs",
                Body = "Any action or attack may turn up one of <b>seven wish orbs</b>, about one every 40 hours. You can hold one of each. Collect them all." },
            new TipDef { Id = Death, Title = "You were knocked out",
                Body = "When your HP runs out the fight stops. <b>Bring food:</b> you eat it on your own when your HP gets low. Pick it with the <b>Food button</b> in the Combat panel.",
                WikiKind = Lemrov.WikiKind.Topic, WikiId = "combat" },
            new TipDef { Id = Quests, Title = "Quests",
                Body = "<b>Someone needs your help.</b> Quests tell a story in a few steps and pay Questing XP and rewards. Find them under Quests in the skill bar." },
        };

        public static TipDef Get(string id)
        {
            foreach (var t in All) if (t.Id == id) return t;
            return null;
        }

        /// <summary>Whether the tip's moment has come (seen or not).</summary>
        public static bool Triggered(GameContent c, GameState s, string id)
        {
            switch (id)
            {
                case Proficiency:
                    foreach (var sk in s.Skills.Values)
                        foreach (var kv in sk.ProficiencyXp)
                            if (ProficiencyCurve.LevelForXp(kv.Value) >= ProficiencyAt) return true;
                    return false;
                case ClickSpeed: return s.CurrentAction != null && s.CurrentAction.Kind == ActionSave.KindSkill;
                case Pets: return s.Pets.Count > 0;
                case WishOrbs: return s.Stats.Get(Stat.WishOrbsFound) > 0;
                case Death: return s.Stats.Get(Stat.Deaths) > 0;
                case Quests: return Lemrov.Quests.Open(c, s) > 0;
                default: return false;
            }
        }

        /// <summary>The first tip that is due and not yet seen, or null. None while the tutorial runs (Hale does the
        /// talking), except Death and ClickSpeed (shown once the first tree is being chopped).</summary>
        public static TipDef Due(GameContent c, GameState s)
        {
            foreach (var t in All)
            {
                if (s.Tutorial.TipsSeen.Contains(t.Id)) continue;
                if (Tutorial.Active(s) && t.Id != Death && t.Id != ClickSpeed) continue;
                if (Triggered(c, s, t.Id)) return t;
            }
            return null;
        }

        /// <summary>Mark a tip as shown. True the first time.</summary>
        public static bool MarkSeen(GameState s, string id) { return s.Tutorial.TipsSeen.Add(id); }
    }
}
