namespace Rovlem
{
    /// <summary>Global tuning numbers in one place. Move to a ScriptableObject once balancing starts.</summary>
    public static class GameRules
    {
        /// <summary>Most offline time that counts on load (hours).</summary>
        public const double OfflineCapHours = 24;
        /// <summary>Offline time shorter than this is simulated silently with no report.</summary>
        public const double OfflineReportMinSeconds = 60;
        /// <summary>How often the Unity layer autosaves the active profile.</summary>
        public const double AutosaveSeconds = 30;
        /// <summary>A frame longer than this (sleep, hitch, debugger) runs as offline time: capped and reported, no live popups.</summary>
        public const double MaxLiveTickSeconds = 5;
        public const int MaxProfiles = 5;

        // Active play: one click on the current node/monster advances its timer by this share.
        public const double ActiveClickFraction = 0.15;

        // Combat
        public const double PlayerAttackSeconds = 2.4;
        public const double MonsterRespawnSeconds = 2.0;
        /// <summary>Auto-eat food when HP falls below this share of max HP.</summary>
        public const double AutoEatThreshold = 0.4;
        /// <summary>Share of max HP regenerated per second while fighting.</summary>
        public const double HpRegenPerSecond = 0.005;
        /// <summary>Max HP per Hitpoints level (Hitpoints starts at 1).</summary>
        public const int HpPerHitpointsLevel = 100;
        /// <summary>Hitpoints used to start at this level (10 HP each); v4 saves are shifted down by it.</summary>
        public const int OldStartingHitpointsLevel = 10;

        // Pets
        /// <summary>Average hours of training a skill to find its pet (chance per action scales with action time).</summary>
        public const double PetAverageHours = 30;
        /// <summary>XP bonus in its skill while a pet is owned.</summary>
        // Thieving (TheftDef.Chance)
        public const double TheftBaseChance = 0.50;
        public const double TheftChancePerLevel = 0.01;
        public const double TheftChancePerMastery = 0.005;
        public const double TheftMaxChance = 1.0;
        /// <summary>Hit roll skew (TheftDef.HitSkew): mastery 1 uses u^(1/3) (avg ~75% up the range), mastery 99 u^3 (~25%).</summary>
        public const double TheftHitSkew = 3.0;

        public const double PetXpBonus = 0.03;
    }
}
