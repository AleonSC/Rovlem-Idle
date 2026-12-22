using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>Gear sets per skill with loadouts (<see cref="GearSets"/>).</summary>
    public sealed partial class Game
    {
        /// <summary>Raised when a different set or loadout is put on: set key, and the ids of items it wanted that
        /// weren't in the bank (sold or used up; dropped from the loadout).</summary>
        public event Action<string, List<string>> GearSetWorn;

        /// <summary>The set last looked at (its skill's panel, <see cref="NoteGearSet"/>) or put gear into (worn or held in
        /// a loadout, not a pocket); saved. The top-bar Gear window opens on it away from a skill's panel. Null = none yet.</summary>
        public string LastGearSet { get { return State.GearSetLast; } }

        /// <summary>Remember a set as the last one used (its skill's panel was opened).</summary>
        public void NoteGearSet(string key) { if (key != null) State.GearSetLast = key; }

        /// <summary>The set you wear now (a combat style's or a skill's id).</summary>
        public string WornGearSet { get { return State.GearSetWorn; } }

        /// <summary>The gear set fights wear: the picked combat style's (<see cref="GearSets.CombatKey"/>).</summary>
        public string CombatSet { get { return GearSets.CombatKey(State); } }

        /// <summary>A set's saved loadouts (a new set starts empty). The worn loadout is what you wear; every other
        /// loadout holds its items itself, out of the bank.</summary>
        public GearSet GearSet(string key)
        {
            GearSet set;
            if (!State.GearSets.TryGetValue(key, out set))
            {
                set = new GearSet();
                State.GearSets[key] = set;
            }
            return set;
        }

        /// <summary>How many of an item loadouts you don't wear are holding (an outfit filling several slots is one).</summary>
        public long HeldCount(string itemId)
        {
            long n = 0;
            foreach (var kv in State.GearSets)
                for (int i = 0; i < kv.Value.Presets.Length; i++)
                    if (!IsWornLoadout(kv.Key, i) && kv.Value.Presets[i].ContainsValue(itemId)) n++;
            return n;
        }

        /// <summary>True if this loadout is the one being worn.</summary>
        public bool IsWornLoadout(string key, int preset)
        {
            return key == State.GearSetWorn && GearSet(key).Active == preset;
        }

        /// <summary>
        /// Put on a set's loadout: what you wear (pockets aside) stays held by the loadout you had on, and the new
        /// loadout's held items are worn. Nothing goes through the bank. A piece you can't wear (an item no longer in the
        /// game, or levels you lack) goes back to the bank and is dropped from the loadout. Returns those item ids.
        /// Starting an action calls this for its skill's set.
        /// </summary>
        public List<string> WearGearSet(string key, int preset)
        {
            var missing = new List<string>();
            if (key == null || preset < 0 || preset >= GearSets.PresetCount) return missing;
            if (State.GearSetWorn != null) SyncWornLoadout();
            var set = GearSet(key);
            if (IsWornLoadout(key, preset)) return missing;
            var before = GearSets.WornLoadout(State);
            bool had = State.GearSetWorn != null; // else nothing holds what you wear: it goes to the bank
            State.GearSetWorn = key;
            set.Active = preset;
            var want = new Dictionary<EquipSlot, string>(set.Presets[preset]);
            // The old loadout keeps what you wore (SyncWornLoadout made them equal): off without the bank.
            foreach (var slot in Gear.Slots) if (GearSets.InSet(slot)) { if (had) State.Equipment.Remove(slot); else TakeOff(slot); }
            foreach (var kv in want)
            {
                var it = Content.Item(kv.Value);
                if (it != null && it.Equip != null && Gear.CanWear(Content, State, kv.Value) == null && Outfits.WrongSet(Content, kv.Value, key) == null)
                    State.Equipment[kv.Key] = kv.Value;
                else if (!missing.Contains(kv.Value))
                {
                    missing.Add(kv.Value);
                    if (it != null) State.Bank.Add(kv.Value, 1);
                }
            }
            SyncWornLoadout();
            InvalidateStats();
            bool changed = before.Count != State.Equipment.Count - PocketsWorn();
            foreach (var kv in before) if (Gear.Worn(State, kv.Key) != kv.Value) changed = true;
            if (changed && EquipmentChanged != null) EquipmentChanged();
            if (GearSetWorn != null) GearSetWorn(key, missing);
            return missing;
        }

        int PocketsWorn()
        {
            int n = 0;
            foreach (var slot in Totems.PocketSlots) if (Gear.Worn(State, slot) != null) n++;
            return n;
        }

        /// <summary>Put on the set an action wears, in its active loadout (nothing if it's already on).</summary>
        void WearSetFor(string key)
        {
            if (key != null && key != State.GearSetWorn) WearGearSet(key, GearSet(key).Active);
        }

        /// <summary>The worn loadout = what you wear (called after every gear change).</summary>
        void SyncWornLoadout()
        {
            if (State.GearSetWorn == null) return;
            var set = GearSet(State.GearSetWorn);
            var p = set.Presets[set.Active];
            p.Clear();
            foreach (var kv in GearSets.WornLoadout(State)) p[kv.Key] = kv.Value;
        }

        /// <summary>Pick which loadout a set wears (the worn set changes gear now, another set next time it's put on).</summary>
        public List<string> SetActiveLoadout(string key, int preset)
        {
            if (preset < 0 || preset >= GearSets.PresetCount) return new List<string>();
            if (key == State.GearSetWorn) return WearGearSet(key, preset);
            GearSet(key).Active = preset;
            InvalidateStats(); // Farming's plots use their set's active loadout (Outfits.InUse)
            if (EquipmentChanged != null) EquipmentChanged();
            return new List<string>();
        }

        /// <summary>Null if the item can go in that slot of a loadout you aren't wearing: it's in the bank, it fits, and
        /// your levels allow it. Else why not.</summary>
        public string CanSetLoadoutItem(string key, string itemId, EquipSlot slot)
        {
            if (!GearSets.InSet(slot)) return "Pockets are shared by every loadout";
            string why = Outfits.WrongSet(Content, itemId, key) ?? Gear.CanWear(Content, State, itemId);
            if (why != null) return why;
            if (!Gear.Fits(Content.Item(itemId).Equip, slot)) return "Doesn't go in the " + Gear.SlotName(slot).ToLowerInvariant() + " slot";
            // A real count, not Has: with infinite dev resources an unowned item would come back on Remove (a dupe).
            return State.Bank.Count(itemId) > 0 ? null : "Not in your bank";
        }

        /// <summary>
        /// Put an item in a loadout's slot (null = empty it). On the worn loadout this is <see cref="Equip(string, EquipSlot, out string)"/>
        /// or <see cref="Unequip"/>; on another the loadout takes it out of the bank and holds it, and what it held there
        /// goes back to the bank.
        /// </summary>
        public bool SetLoadoutItem(string key, int preset, EquipSlot slot, string itemId, out string reason)
        {
            reason = null;
            if (preset < 0 || preset >= GearSets.PresetCount) { reason = "No such loadout"; return false; }
            if (IsWornLoadout(key, preset))
            {
                if (itemId != null) return Equip(itemId, slot, out reason);
                Unequip(slot);
                return true;
            }
            var p = GearSet(key).Presets[preset];
            if (itemId != null)
            {
                reason = CanSetLoadoutItem(key, itemId, slot);
                if (reason != null) return false;
            }
            // Clearing a slot an outfit fills clears all of its slots; so does putting something else in one.
            ReleaseHeld(p, slot);
            if (itemId != null)
            {
                State.Bank.Take(itemId, 1);
                foreach (var sl in Gear.SlotsOf(Content, itemId, slot))
                {
                    ReleaseHeld(p, sl);
                    p[sl] = itemId;
                }
            }
            InvalidateStats(); // Farming's plots use their set's active loadout (Outfits.InUse)
            if (EquipmentChanged != null) EquipmentChanged();
            if (itemId != null) State.GearSetLast = key;
            return true;
        }

        /// <summary>Null if <see cref="EquipTo"/> can put this item in that loadout, else why not.</summary>
        public string CanEquipTo(string key, int preset, string itemId)
        {
            var it = Content.Item(itemId);
            if (it == null || it.Equip == null) return "Can't be worn";
            if (preset < 0 || preset >= GearSets.PresetCount) return "No such loadout";
            if (!IsWornLoadout(key, preset))
            {
                if (!GearSets.InSet(it.Equip.Slot)) return "Pockets are shared by every loadout";
                string there;
                if (GearSet(key).Presets[preset].TryGetValue(it.Equip.Slot, out there) && there == itemId) return "Already in this loadout";
                return CanSetLoadoutItem(key, itemId, it.Equip.Slot);
            }
            return CanEquip(itemId, Gear.SlotFor(State, it.Equip));
        }

        /// <summary>The bank's Equip: put an item in a set's loadout, in the slot it goes in. On the worn loadout it's
        /// worn now (<see cref="Equip(string, EquipSlot, out string)"/>); on another it's taken out of the bank and held (<see cref="SetLoadoutItem"/>).</summary>
        public bool EquipTo(string key, int preset, string itemId, out string reason)
        {
            reason = CanEquipTo(key, preset, itemId);
            if (reason != null) return false;
            var e = Content.Item(itemId).Equip;
            if (IsWornLoadout(key, preset)) return Equip(itemId, Gear.SlotFor(State, e), out reason);
            return SetLoadoutItem(key, preset, e.Slot, itemId, out reason);
        }

        /// <summary>A held loadout's item in a slot goes back to the bank, leaving every slot it filled.</summary>
        void ReleaseHeld(Dictionary<EquipSlot, string> p, EquipSlot slot)
        {
            string old;
            if (!p.TryGetValue(slot, out old)) return;
            foreach (var sl in Gear.SlotsOf(Content, old, slot)) if (p.ContainsKey(sl) && p[sl] == old) p.Remove(sl);
            p.Remove(slot);
            if (Content.Item(old) != null) State.Bank.Add(old, 1);
        }

        /// <summary>One of an item held by a loadout you don't wear goes back to the bank: the picked combat set's active
        /// loadout first, else the first one holding it. False if none does.</summary>
        bool ReleaseFromLoadout(string itemId)
        {
            var fight = GearSet(CombatSet);
            if (!IsWornLoadout(CombatSet, fight.Active) && ReleaseItem(fight.Presets[fight.Active], itemId)) return true;
            foreach (var kv in State.GearSets)
                for (int i = 0; i < kv.Value.Presets.Length; i++)
                    if (!IsWornLoadout(kv.Key, i) && ReleaseItem(kv.Value.Presets[i], itemId)) return true;
            return false;
        }

        bool ReleaseItem(Dictionary<EquipSlot, string> p, string itemId)
        {
            foreach (var kv in p)
            {
                if (kv.Value != itemId) continue;
                ReleaseHeld(p, kv.Key); // changes p: stop looping
                InvalidateStats();
                if (EquipmentChanged != null) EquipmentChanged();
                return true;
            }
            return false;
        }

        /// <summary>
        /// Run <paramref name="body"/> as if a set's active loadout were worn (pockets as they are), then put back what
        /// you really wear: for showing a set you aren't wearing (combat odds while chopping, "Equip best" glows). The
        /// body must only read. Runs it plainly when the set is the worn one. <see cref="StatVersion"/> doesn't move
        /// (caches keyed on it are bypassed inside the body).
        /// </summary>
        public void PreviewGearSet(string key, Action body)
        {
            PreviewGearSet(key, RunAction, body);
        }

        static readonly Action<Action> RunAction = a => a();

        /// <summary><see cref="PreviewGearSet(string, Action)"/> passing <paramref name="arg"/> to the body, so a cached
        /// delegate (no closure) can run it every frame without allocating.</summary>
        public void PreviewGearSet<T>(string key, Action<T> body, T arg)
        {
            PreviewLoadout(key, key == null ? 0 : GearSet(key).Active, body, arg);
        }

        /// <summary><see cref="PreviewGearSet{T}"/> for one loadout of a set, not only its active one (the Combat panel's
        /// Gear popup shows the loadout tab you pick). Runs the body plainly for the loadout you wear.</summary>
        public void PreviewLoadout<T>(string key, int preset, Action<T> body, T arg)
        {
            if (key == null || IsWornLoadout(key, preset) || preset < 0 || preset >= GearSets.PresetCount) { body(arg); return; }
            // One scratch copy reused while previews don't nest (the usual case: once a frame).
            var saved = previewing == 0 ? previewSaved : new Dictionary<EquipSlot, string>();
            saved.Clear();
            foreach (var kv in State.Equipment) saved[kv.Key] = kv.Value;
            var set = GearSet(key);
            previewing++;
            try
            {
                foreach (var slot in Gear.Slots) if (GearSets.InSet(slot)) State.Equipment.Remove(slot);
                foreach (var kv in set.Presets[preset]) State.Equipment[kv.Key] = kv.Value;
                body(arg);
            }
            finally
            {
                State.Equipment.Clear();
                foreach (var kv in saved) State.Equipment[kv.Key] = kv.Value;
                saved.Clear();
                previewing--;
            }
        }

        /// <summary>Inside <see cref="PreviewGearSet(string, Action)"/>: gear isn't what you wear, so nothing may be cached.</summary>
        int previewing;
        readonly Dictionary<EquipSlot, string> previewSaved = new Dictionary<EquipSlot, string>();

        /// <summary><see cref="EquipBest()"/> for a set's active loadout: on one you don't wear it puts in the best item
        /// it holds or the bank has, per slot (pockets aside). Returns how many slots changed.</summary>
        public int EquipBest(string key)
        {
            if (key == null || key == State.GearSetWorn) return EquipBest();
            var picks = new Dictionary<EquipSlot, string>();
            PreviewGearSet(key, () =>
            {
                foreach (var slot in Gear.Slots)
                {
                    if (!GearSets.InSet(slot)) continue;
                    var best = BestFor(slot);
                    if (best != null && best.Id != Gear.Worn(State, slot)) picks[slot] = best.Id;
                }
            });
            int n = 0;
            string why;
            var set = GearSet(key);
            foreach (var kv in picks) if (SetLoadoutItem(key, set.Active, kv.Key, kv.Value, out why)) n++;
            return n;
        }

        /// <summary>Check the sets after loading: a save from before gear sets adopts what you wear as the set of
        /// what you're doing (combat when idle); the worn loadout is made to match what you wear. A skilling outfit
        /// (or skill gloves, or stealth gear) only stays in its own skill's set: one anywhere else goes back to the bank.</summary>
        void NormalizeGearSets()
        {
            SplitLegacyCombatSet();
            if (State.CombatStyle != null && !CombatStyle.IsStyle(State.CombatStyle)) State.CombatStyle = null;
            foreach (var kv in State.GearSets)
            {
                if (kv.Value.Active < 0 || kv.Value.Active >= GearSets.PresetCount) kv.Value.Active = 0;
                for (int i = 0; i < kv.Value.Presets.Length; i++)
                {
                    var p = kv.Value.Presets[i];
                    bool held = !IsWornLoadout(kv.Key, i); // the worn one is rebuilt from what you wear below
                    var wrong = new List<EquipSlot>();
                    foreach (var e in p) if (Outfits.WrongSet(Content, e.Value, kv.Key) != null) wrong.Add(e.Key);
                    foreach (var sl in wrong) { if (held) ReleaseHeld(p, sl); else p.Remove(sl); }
                }
            }
            if (State.GearSetWorn == null) State.GearSetWorn = GearSets.For(State, current) ?? GearSets.CombatKey(State);
            foreach (var sl in Gear.Slots)
                if (GearSets.InSet(sl) && Outfits.WrongSet(Content, Gear.Worn(State, sl), State.GearSetWorn) != null) TakeOff(sl);
            SyncWornLoadout();
        }

        /// <summary>
        /// Saves from before per-style loadouts had one Combat set of 3. Each of its loadouts moves to the set of the
        /// style its weapon is for (no weapon: Melee), in the same place when free, else the first free one. The
        /// loadout that was active picks the combat style; if it was worn, that style's set is the worn one. Items
        /// stay where they were (held or worn), so nothing goes through the bank.
        /// </summary>
        internal void SplitLegacyCombatSet()
        {
            GearSet legacy;
            if (!State.GearSets.TryGetValue(GearSets.LegacyCombat, out legacy)) return;
            State.GearSets.Remove(GearSets.LegacyCombat);
            bool worn = State.GearSetWorn == GearSets.LegacyCombat;
            string activeStyle = SkillIds.Melee;
            int activeIndex = 0;
            var used = new HashSet<string>();
            for (int i = 0; i < legacy.Presets.Length; i++)
            {
                var p = legacy.Presets[i];
                bool active = i == legacy.Active;
                if (p.Count == 0 && !active) continue;
                string style = StyleOfLoadout(p);
                var set = GearSet(style);
                int to = -1;
                if (!used.Contains(style + i) && set.Presets[i].Count == 0) to = i;
                for (int j = 0; to < 0 && j < set.Presets.Length; j++)
                    if (!used.Contains(style + j) && set.Presets[j].Count == 0) to = j;
                if (to < 0) { foreach (var kv in p) if (!active && Content.Item(kv.Value) != null) State.Bank.Add(kv.Value, 1); continue; }
                used.Add(style + to);
                foreach (var kv in p) set.Presets[to][kv.Key] = kv.Value;
                if (active) { activeStyle = style; activeIndex = to; }
            }
            State.CombatStyle = activeStyle;
            GearSet(activeStyle).Active = activeIndex;
            if (worn) State.GearSetWorn = activeStyle;
        }

        /// <summary>The style a loadout's weapon is for (Melee with none).</summary>
        string StyleOfLoadout(Dictionary<EquipSlot, string> p)
        {
            string id;
            var it = p.TryGetValue(EquipSlot.Weapon, out id) ? Content.Item(id) : null;
            return it != null && it.Equip != null && CombatStyle.IsStyle(it.Equip.SkillId) ? it.Equip.SkillId : SkillIds.Melee;
        }
    }
}