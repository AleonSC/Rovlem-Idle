using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// Mastery outfits: a look per skill, free at level 99 in it (<see cref="CharacterLooks.Outfits"/> with a SkillId).
    /// Look only. Unlocked follows from the level, so nothing is stored but which unlocks were announced
    /// (<see cref="GameState.MasterySeen"/>): the pop-up also works after offline progress and for skills already at 99.
    /// </summary>
    public static class MasteryOutfits
    {
        public const int Level = XpTable.MaxLevel;

        /// <summary>The skill's mastery outfit, or null.</summary>
        public static Outfit For(string skillId)
        {
            foreach (var o in CharacterLooks.Outfits) if (o.SkillId != null && o.SkillId == skillId) return o;
            return null;
        }

        /// <summary>All of them, in the skills' order.</summary>
        public static List<Outfit> All(GameContent c)
        {
            var list = new List<Outfit>();
            foreach (var sk in c.SkillList) { var o = For(sk.Id); if (o != null) list.Add(o); }
            return list;
        }

        /// <summary>Whether an outfit can't be worn yet: a mastery one below 99, or Gravecloth until it is bought.</summary>
        public static bool Locked(GameState s, Outfit o)
        {
            return (o.IsMastery && s.Level(o.SkillId) < Level) || ReaperHall.OutfitLocked(s, o.Id);
        }

        /// <summary>How many are unlocked.</summary>
        public static int Unlocked(GameState s)
        {
            int n = 0;
            foreach (var o in CharacterLooks.Outfits) if (o.IsMastery && !Locked(s, o)) n++;
            return n;
        }

        /// <summary>Unlocked but not announced yet.</summary>
        public static List<Outfit> Unseen(GameState s)
        {
            var list = new List<Outfit>();
            foreach (var o in CharacterLooks.Outfits)
                if (o.IsMastery && !s.MasterySeen.Contains(o.SkillId) && !Locked(s, o)) list.Add(o);
            return list;
        }

        /// <summary>The pop-up has told the player about every outfit unlocked so far.</summary>
        public static void MarkSeen(GameState s) { foreach (var o in Unseen(s)) s.MasterySeen.Add(o.SkillId); }
    }
}
