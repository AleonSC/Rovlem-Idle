using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>Style proficiency and ability rotations (<see cref="Abilities"/>).</summary>
    public sealed partial class Game
    {
        /// <summary>Raised when an ability is switched on or off, or the rotation's order changes.</summary>
        public event Action AbilitiesChanged;

        /// <summary>Raised when a style's proficiency reaches a new level: style, level, and the abilities it unlocked.</summary>
        public event Action<string, int, List<AbilityDef>> StyleProficiencyLevelUp;

        /// <summary>Switch an ability on (it goes to the end of the rotation) or off. False with a reason if it can't.</summary>
        public bool SetAbilityOn(string abilityId, bool on, out string reason)
        {
            var a = Content.Ability(abilityId);
            reason = a == null ? "Unknown ability" : null;
            if (reason != null) return false;
            var ids = Abilities.RotationIds(State, a.Style);
            if (!on)
            {
                if (ids.Remove(a.Id)) RaiseAbilitiesChanged();
                return true;
            }
            reason = Abilities.CanSwitchOn(Content, State, a);
            if (reason != null) return false;
            if (!ids.Contains(a.Id)) { DropStale(a.Style); ids.Add(a.Id); RaiseAbilitiesChanged(); }
            return true;
        }

        /// <summary>Move a switched-on ability to a place in its rotation (0 = first).</summary>
        public bool MoveAbility(string abilityId, int index)
        {
            var a = Content.Ability(abilityId);
            if (a == null) return false;
            DropStale(a.Style);
            var ids = Abilities.RotationIds(State, a.Style);
            int from = ids.IndexOf(a.Id);
            if (from < 0) return false;
            index = Math.Max(0, Math.Min(ids.Count - 1, index));
            if (index == from) return false;
            ids.RemoveAt(from);
            ids.Insert(index, a.Id);
            RaiseAbilitiesChanged();
            return true;
        }

        /// <summary>
        /// Put an unlocked ability in rotation slot <paramref name="slot"/> (0 = first), as a drag and drop does. One
        /// already in the rotation swaps places with the slot's ability (or goes last if the slot is empty); one not in it
        /// takes the slot (its ability is switched off), or goes last when the slot is empty. False with a reason if the
        /// slot isn't open yet or the ability is locked.
        /// </summary>
        public bool PlaceAbility(string abilityId, int slot, out string reason)
        {
            var a = Content.Ability(abilityId);
            reason = a == null ? "Unknown ability" : !Abilities.Unlocked(State, a) ? Abilities.CanSwitchOn(Content, State, a) : null;
            if (reason != null) return false;
            int open = Abilities.Slots(State, a.Style);
            if (slot < 0 || slot >= open)
            {
                int i = Math.Max(0, Math.Min(Abilities.SlotLevels.Length - 1, slot));
                reason = "That slot opens at " + Content.Skill(a.Style).Name + " proficiency " + Abilities.SlotLevels[i];
                return false;
            }
            // Work on the rotation as it fights (stale ids and any past the open slots are dropped).
            var rot = new List<string>();
            foreach (var x in Abilities.Rotation(Content, State, a.Style)) rot.Add(x.Id);
            int from = rot.IndexOf(a.Id);
            if (from == slot) return true;
            if (from >= 0)
            {
                if (slot < rot.Count) { rot[from] = rot[slot]; rot[slot] = a.Id; }
                else { rot.RemoveAt(from); rot.Add(a.Id); }
            }
            else if (slot < rot.Count) rot[slot] = a.Id;
            else rot.Add(a.Id);
            var ids = Abilities.RotationIds(State, a.Style);
            ids.Clear();
            ids.AddRange(rot);
            RaiseAbilitiesChanged();
            return true;
        }

        /// <summary>A saved rotation can hold ids no longer in the game: they're dropped before it is edited.</summary>
        void DropStale(string style)
        {
            var ids = Abilities.RotationIds(State, style);
            ids.RemoveAll(id => { var a = Content.Ability(id); return a == null || a.Style != style; });
        }

        void RaiseAbilitiesChanged()
        {
            InvalidateStats();
            if (AbilitiesChanged != null) AbilitiesChanged();
        }

        /// <summary>Style proficiency from a landed hit. Abilities it unlocks are announced (the event); the player
        /// switches them on in the style's page, so a fight never changes by itself.</summary>
        internal void AddStyleProficiency(string style, double xp)
        {
            if (xp <= 0 || Content.AbilitiesFor(style).Count == 0) return;
            int before = Abilities.Level(State, style);
            double now;
            State.StyleProficiency.TryGetValue(style, out now);
            State.StyleProficiency[style] = now + xp;
            int after = Abilities.Level(State, style);
            if (after == before) return;
            var unlocked = new List<AbilityDef>();
            foreach (var a in Content.AbilitiesFor(style))
                if (a.Proficiency > before && a.Proficiency <= after)
                    unlocked.Add(a);
            if (StyleProficiencyLevelUp != null) StyleProficiencyLevelUp(style, after, unlocked);
        }
    }
}
