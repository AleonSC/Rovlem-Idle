using System;
using System.Collections.Generic;

namespace Rovlem
{
    /// <summary>Gear sets per skill with loadouts (<see cref="GearSets"/>).</summary>
    public sealed partial class Game
    {
        /// <summary>Raised when a different set or loadout is put on: set key, and the ids of items it wanted that
        /// weren't in the bank (sold or used up; dropped from the loadout).</summary>
        public event Action<string, List<string>> GearSetWorn;

        /// <summary>The set you wear now (<see cref="GearSets.Combat"/> or a skill id).</summary>
        public string WornGearSet { get { return State.GearSetWorn; } }

        /// <summary>A set's saved loadouts. A new skill set starts empty; a new Combat set (old saves) copies what you
        /// wear into loadout 1, so a fight never starts empty-handed.</summary>
        public GearSet GearSet(string key)
        {
            GearSet set;
            if (!State.GearSets.TryGetValue(key, out set))
            {
                set = new GearSet();
                if (key == GearSets.Combat)
                    foreach (var kv in GearSets.WornLoadout(State))
                        if (Outfits.WrongSet(Content, kv.Value, key) == null) set.Presets[0][kv.Key] = kv.Value;
                State.GearSets[key] = set;
            }
            return set;
        }

        /// <summary>True if this loadout is the one being worn.</summary>
        public bool IsWornLoadout(string key, int preset)
        {
            return key == State.GearSetWorn && GearSet(key).Active == preset;
        }

        /// <summary>
        /// Put on a set's loadout: what you wear (pockets aside) goes back to the bank, then each piece of the loadout
        /// comes out of it. A piece no longer in the bank (or you can't wear) is dropped from the loadout. Returns those
        /// item ids. Starting an action calls this for its skill's set.
        /// </summary>
        public List<string> WearGearSet(string key, int preset)
        {
            var missing = new List<string>();
            if (key == null || preset < 0 || preset >= GearSets.PresetCount) return missing;
            if (State.GearSetWorn != null) SyncWornLoadout();
            var set = GearSet(key);
            if (IsWornLoadout(key, preset)) return missing;
            var before = GearSets.WornLoadout(State);
            State.GearSetWorn = key;
            set.Active = preset;
            var want = new Dictionary<EquipSlot, string>(set.Presets[preset]);
            foreach (var slot in Gear.Slots) if (GearSets.InSet(slot)) TakeOff(slot);
            foreach (var slot in Gear.Slots)
            {
                string id;
                if (!want.TryGetValue(slot, out id) || Gear.Worn(State, slot) == id) continue; // an outfit's other slots
                if (CanEquip(id, slot) != null) { if (!missing.Contains(id)) missing.Add(id); continue; }
                State.Bank.Take(id, 1);
                foreach (var sl in Gear.SlotsOf(Content, id, slot)) { TakeOff(sl); State.Equipment[sl] = id; }
            }
            SyncWornLoadout();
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
            if (EquipmentChanged != null) EquipmentChanged();
            return new List<string>();
        }

        /// <summary>Null if the item can be saved in that slot of a loadout you aren't wearing: you own one (in the bank
        /// or worn), it fits, and your levels allow it. Else why not.</summary>
        public string CanSetLoadoutItem(string key, string itemId, EquipSlot slot)
        {
            if (!GearSets.InSet(slot)) return "Pockets are shared by every loadout";
            string why = Outfits.WrongSet(Content, itemId, key) ?? Gear.CanWear(Content, State, itemId);
            if (why != null) return why;
            if (!Gear.Fits(Content.Item(itemId).Equip, slot)) return "Doesn't go in the " + Gear.SlotName(slot).ToLowerInvariant() + " slot";
            bool worn = false;
            foreach (var kv in State.Equipment) if (kv.Value == itemId) worn = true;
            return worn || State.Bank.Count(itemId) > 0 ? null : "You don't have one";
        }

        /// <summary>
        /// Save an item in a loadout's slot (null = empty it). On the worn loadout this is <see cref="Equip(string, EquipSlot, out string)"/>
        /// or <see cref="Unequip"/>; on another it only notes the item, which comes out of the bank when that loadout is put on.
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
            string old;
            if (p.TryGetValue(slot, out old)) foreach (var sl in Gear.SlotsOf(Content, old, slot)) if (p.ContainsKey(sl) && p[sl] == old) p.Remove(sl);
            if (itemId != null)
                foreach (var sl in Gear.SlotsOf(Content, itemId, slot))
                {
                    string there;
                    if (p.TryGetValue(sl, out there)) foreach (var s2 in Gear.SlotsOf(Content, there, sl)) if (p.ContainsKey(s2) && p[s2] == there) p.Remove(s2);
                    p[sl] = itemId;
                }
            if (EquipmentChanged != null) EquipmentChanged();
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
        /// worn now (<see cref="Equip(string, EquipSlot, out string)"/>); on another it's saved there (<see cref="SetLoadoutItem"/>).</summary>
        public bool EquipTo(string key, int preset, string itemId, out string reason)
        {
            reason = CanEquipTo(key, preset, itemId);
            if (reason != null) return false;
            var e = Content.Item(itemId).Equip;
            if (IsWornLoadout(key, preset)) return Equip(itemId, Gear.SlotFor(State, e), out reason);
            return SetLoadoutItem(key, preset, e.Slot, itemId, out reason);
        }

        /// <summary>
        /// Run <paramref name="body"/> as if a set's active loadout were worn (pockets as they are), then put back what
        /// you really wear: for showing a set you aren't wearing (combat odds while chopping, "Equip best" glows). The
        /// body must only read. Runs it plainly when the set is the worn one.
        /// </summary>
        public void PreviewGearSet(string key, Action body)
        {
            if (key == null || key == State.GearSetWorn) { body(); return; }
            var saved = new Dictionary<EquipSlot, string>(State.Equipment);
            var set = GearSet(key);
            foreach (var slot in Gear.Slots) if (GearSets.InSet(slot)) State.Equipment.Remove(slot);
            foreach (var kv in set.Presets[set.Active]) State.Equipment[kv.Key] = kv.Value;
            try { body(); }
            finally
            {
                State.Equipment.Clear();
                foreach (var kv in saved) State.Equipment[kv.Key] = kv.Value;
            }
        }

        /// <summary><see cref="EquipBest()"/> for a set's active loadout: on one you don't wear it saves the best item
        /// you own per slot (pockets aside). Returns how many slots changed.</summary>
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
        /// (or skill gloves) only stays in its own skill's set: one anywhere else is dropped (back to the bank if worn).</summary>
        void NormalizeGearSets()
        {
            foreach (var kv in State.GearSets)
            {
                if (kv.Value.Active < 0 || kv.Value.Active >= GearSets.PresetCount) kv.Value.Active = 0;
                foreach (var p in kv.Value.Presets)
                {
                    var wrong = new List<EquipSlot>();
                    foreach (var e in p) if (Outfits.WrongSet(Content, e.Value, kv.Key) != null) wrong.Add(e.Key);
                    foreach (var sl in wrong) p.Remove(sl);
                }
            }
            if (State.GearSetWorn == null) State.GearSetWorn = GearSets.For(current) ?? GearSets.Combat;
            if (Outfits.WrongSet(Content, Gear.Worn(State, EquipSlot.Body), State.GearSetWorn) != null) TakeOff(EquipSlot.Body);
            if (Outfits.WrongSet(Content, Gear.Worn(State, EquipSlot.Gloves), State.GearSetWorn) != null) TakeOff(EquipSlot.Gloves);
            SyncWornLoadout();
        }
    }
}
