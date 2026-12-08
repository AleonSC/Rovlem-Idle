namespace Rovlem
{
    /// <summary>
    /// Which music "slot" should play right now. A slot is a key such as "menu", "gameplay", "combat" or
    /// "skill_woodcutting"; the Unity layer maps each key to a clip (MusicLibrary asset, or a file named after the
    /// key in Resources/Audio/Music). <see cref="For"/> lists keys most specific first; the first one that has a
    /// clip plays, so a skill without its own track falls back to the gameplay track.
    /// </summary>
    public static class MusicTracks
    {
        public const string Menu = "menu";
        public const string Gameplay = "gameplay";
        public const string Combat = "combat";
        const string SkillPrefix = "skill_";

        public static string Skill(string skillId) { return SkillPrefix + skillId; }

        /// <summary>Slot keys to try, most specific first. <paramref name="game"/> null = no profile open (menu).</summary>
        public static string[] For(Game game)
        {
            if (game == null) return new[] { Menu, Gameplay };
            if (game.CurrentAction is CombatAction) return new[] { Combat, Gameplay };
            var skill = game.CurrentAction as SkillAction;
            if (skill != null) return new[] { Skill(skill.Skill.Id), Gameplay };
            return new[] { Gameplay };
        }
    }
}
