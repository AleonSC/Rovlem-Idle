using System;

namespace Lemrov
{
    /// <summary>
    /// A rare companion found while training its skill. Owning it gives a small XP bonus in that
    /// skill. No visuals yet beyond its icon (Resources/Art/Pets/&lt;id&gt;.png).
    /// </summary>
    public sealed class PetDef
    {
        public string Id { get; set; }
        public string Name { get; set; }
        /// <summary>The skill that can drop it, and that its bonus applies to.</summary>
        public string SkillId { get; set; }
        /// <summary>Extra XP share in its skill while owned (0.03 = +3%).</summary>
        public double XpBonus { get; set; }
        public string Flavour { get; set; }
        /// <summary>No skill drops it (the Reaper's Hall sells it); its bonus goes to every combat style.</summary>
        public bool AllCombat { get; set; }

        public PetDef() { XpBonus = GameRules.PetXpBonus; }
    }

    /// <summary>Saved when a pet is found: when, and how much training it took.</summary>
    public sealed class PetRecord
    {
        public DateTime FoundUtc;
        /// <summary>Seconds spent training the pet's skill when it dropped.</summary>
        public double SkillSeconds;
        /// <summary>Actions (or attacks) done in the pet's skill when it dropped.</summary>
        public long SkillActions;
        public bool FoundOffline;
    }

    public static class PetChance
    {
        /// <summary>Chance per action/attack: action time over the average hours to find a pet.</summary>
        public static double PerAction(double actionSeconds)
        {
            return Math.Max(0, actionSeconds) / (GameRules.PetAverageHours * 3600.0);
        }
    }
}
