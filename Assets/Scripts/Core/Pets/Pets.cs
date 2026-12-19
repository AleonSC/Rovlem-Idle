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
        /// <summary>Training levels bought with coins (0..<see cref="PetTraining.MaxLevel"/>).</summary>
        public int Training;
    }

    /// <summary>Pet training: coins raise an owned pet's XP bonus (<see cref="GameRules.PetTrainingCosts"/>).</summary>
    public static class PetTraining
    {
        public static int MaxLevel { get { return GameRules.PetTrainingCosts.Length; } }

        /// <summary>Coins for the next level after <paramref name="level"/>; 0 when maxed.</summary>
        public static long NextCost(int level)
        {
            return level >= 0 && level < MaxLevel ? GameRules.PetTrainingCosts[level] : 0;
        }

        /// <summary>The pet's XP bonus at this training level.</summary>
        public static double Bonus(PetDef pet, int level)
        {
            return pet.XpBonus + Math.Max(0, Math.Min(level, MaxLevel)) * GameRules.PetTrainingXp;
        }

        /// <summary>The pet's XP bonus as owned (its record's training), or its base bonus when not found.</summary>
        public static double Bonus(PetDef pet, PetRecord rec)
        {
            return Bonus(pet, rec != null ? rec.Training : 0);
        }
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
