using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// One skill's saved gear (<see cref="GearSets"/>): <see cref="GearSets.PresetCount"/> loadouts and the one in use.
    /// A loadout is item ids by slot; the pockets aren't in it (totems are shared by every set).
    /// </summary>
    public sealed class GearSet
    {
        /// <summary>The loadout worn when this set is put on (0-based).</summary>
        public int Active;
        public readonly Dictionary<EquipSlot, string>[] Presets = new Dictionary<EquipSlot, string>[GearSets.PresetCount];

        public GearSet()
        {
            for (int i = 0; i < Presets.Length; i++) Presets[i] = new Dictionary<EquipSlot, string>();
        }
    }

    /// <summary>
    /// Gear sets: each skill, and each combat style (Melee, Archery, Sorcery: the style's skill id is its key), keeps its
    /// own gear in up to 3 loadouts. Starting an action puts
    /// on its skill's set (<see cref="Game.WearGearSet"/>): what you wear goes back to the bank and the set's active
    /// loadout comes out of it. The worn set's active loadout always matches what you wear. Rules in Game.GearSets.cs.
    /// </summary>
    public static class GearSets
    {
        public const int PresetCount = 3;
        /// <summary>The key of the one combat set saves before per-style loadouts had (split on load by
        /// <see cref="Game.SplitLegacyCombatSet"/>).</summary>
        public const string LegacyCombat = "combat";

        /// <summary>True for a combat style's set (its key is the style's skill id).</summary>
        public static bool IsCombat(string key) { return CombatStyle.IsStyle(key); }

        /// <summary>The combat set a fight wears: the style picked on the Combat panel (<see cref="GameState.CombatStyle"/>).</summary>
        public static string CombatKey(GameState s) { return CombatStyle.IsStyle(s.CombatStyle) ? s.CombatStyle : SkillIds.Melee; }

        /// <summary>True if the slot belongs to a loadout. The pockets (totems) stay put whatever set you wear.</summary>
        public static bool InSet(EquipSlot slot) { return !Totems.IsPocket(slot); }

        /// <summary>The set an action wears: its skill's, or the picked style's for a fight (<see cref="CombatKey"/>). Null for none.</summary>
        public static string For(GameState s, GameAction action)
        {
            var sa = action as SkillAction;
            if (sa != null) return sa.Skill.Id;
            return action is CombatAction ? CombatKey(s) : null;
        }

        /// <summary>Every set the player can have: Melee, Archery and Sorcery, then each skill with nodes, in skill order.</summary>
        public static List<string> Keys(GameContent c)
        {
            var list = new List<string>(CombatStyle.Skills);
            foreach (var s in c.SkillList)
                if (s.Kind == SkillKind.Gathering || s.Kind == SkillKind.Processing) list.Add(s.Id);
            return list;
        }

        public static string Name(GameContent c, string key)
        {
            var s = c.Skill(key);
            return s != null ? s.Name : key;
        }

        public static string PresetName(int index) { return "Loadout " + (index + 1); }

        /// <summary>What a set has in a slot, worn or not: what you wear while it's on, else its active loadout (put on when
        /// you start its skill). Pockets are shared, so always what's in them. Null when empty.</summary>
        public static string Holds(GameState s, string key, EquipSlot slot)
        {
            if (!InSet(slot) || s.GearSetWorn == key) return Gear.Worn(s, slot);
            GearSet set;
            string id;
            return key != null && s.GearSets.TryGetValue(key, out set) && set.Presets[set.Active].TryGetValue(slot, out id) ? id : null;
        }

        /// <summary>The worn gear's loadout slots (no pockets), as a new dictionary.</summary>
        public static Dictionary<EquipSlot, string> WornLoadout(GameState s)
        {
            var d = new Dictionary<EquipSlot, string>();
            foreach (var kv in s.Equipment) if (InSet(kv.Key)) d[kv.Key] = kv.Value;
            return d;
        }
    }
}
