using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
{
    /// <summary>Combat food, worn equipment, skill trees and XP totems.</summary>
    public sealed partial class Game
    {
        // ---------------- Combat settings ----------------

        /// <summary>Items that can be combat food right now: they heal and are in the bank.</summary>
        public List<ItemDef> FoodChoices()
        {
            var list = new List<ItemDef>();
            foreach (var it in Content.ItemList)
                if (it.Heal > 0 && State.Bank.Has(it.Id)) list.Add(it);
            return list;
        }

        /// <summary>Choose the food auto-eaten in combat (null = none). False if it can't be eaten.</summary>
        public bool SetFood(string itemId)
        {
            if (itemId != null)
            {
                var it = Content.Item(itemId);
                if (it == null || it.Heal <= 0) return false;
            }
            State.FoodItemId = itemId;
            return true;
        }

        /// <summary>Eat one of the chosen food now. Null if eaten, else why not (no food, full HP, none left).</summary>
        public string EatFood() { return PlayerHealth.EatOne(this); }

        /// <summary>Step through none → each owned food → none.</summary>
        public void CycleFood()
        {
            var foods = FoodChoices();
            int i = foods.FindIndex(f => f.Id == State.FoodItemId);
            SetFood(i + 1 < foods.Count ? foods[i + 1].Id : null);
        }

        /// <summary>Teas that can be drunk while thieving right now: they restore Stature and are in the bank.</summary>
        public List<ItemDef> TeaChoices()
        {
            var list = new List<ItemDef>();
            foreach (var it in Content.ItemList)
                if (it.Stature > 0 && State.Bank.Has(it.Id)) list.Add(it);
            return list;
        }

        /// <summary>The tea button's hint shows: you've been caught (stunned) thieving and haven't clicked it since.</summary>
        public bool TeaHintDue { get { return !State.TeaHintDone && State.Stats.Get(Stat.TheftDamage) > 0; } }

        /// <summary>The tea button was clicked: its hint never shows again.</summary>
        public void SeeTeaHint() { State.TeaHintDone = true; }

        /// <summary>Choose the tea auto-drunk while thieving (null = none). False if it isn't a tea.</summary>
        public bool SetTea(string itemId)
        {
            if (itemId != null)
            {
                var it = Content.Item(itemId);
                if (it == null || it.Stature <= 0) return false;
            }
            State.TeaItemId = itemId;
            return true;
        }

        /// <summary>Pick the spell the Sorcery style casts (null = none). Null if done, else why not.</summary>
        public string SetSpell(string spellId)
        {
            if (spellId != null)
            {
                var sp = Content.Spell(spellId);
                if (sp == null) return "Unknown spell";
                if (State.Level(SkillIds.Magic) < sp.Level) return sp.Name + " needs Sorcery level " + sp.Level;
            }
            State.SpellId = spellId;
            InvalidateStats();
            return null;
        }

        /// <summary>Pick the arrow bows fire while you hold it (null = always the best one). Null if done, else why not.</summary>
        public string SetArrow(string itemId)
        {
            if (itemId != null)
            {
                var it = Content.Item(itemId);
                if (it == null || it.Arrow == null) return "Unknown arrow";
                if (State.Level(SkillIds.Ranged) < it.Arrow.Level) return it.Name + " needs Archery level " + it.Arrow.Level;
            }
            State.ArrowId = itemId;
            InvalidateStats();
            return null;
        }

        /// <summary>Pick a stance for a style (null = plain attacks). Null if done, else why not.</summary>
        public string SetStance(string style, string stanceId)
        {
            if (!CombatStyle.IsStyle(style)) return "Unknown style";
            if (stanceId == null) { State.Stances.Remove(style); InvalidateStats(); return null; }
            var def = Stances.Get(stanceId);
            if (def == null || def.Style != style) return "Unknown stance";
            State.Stances[style] = stanceId;
            InvalidateStats();
            return null;
        }

        /// <summary>Raised when the combat style picked on the Combat panel changes.</summary>
        public event Action CombatStyleChanged;

        /// <summary>
        /// Fight with a style: its gear set becomes the combat set (<see cref="GearSets.CombatKey"/>), put on now if you
        /// wear a combat set. A loadout with no weapon of the style gets your best one from the bank. Archery and Sorcery
        /// need one (Melee can fight bare-handed). Null if done, else why not.
        /// </summary>
        public string UseStyle(string style)
        {
            if (!CombatStyle.IsStyle(style)) return "Unknown style";
            var set = GearSet(style);
            string weapon;
            var held = Content.Item(set.Presets[set.Active].TryGetValue(EquipSlot.Weapon, out weapon) ? weapon : null);
            if (State.GearSetWorn == style) held = Content.Item(Gear.Worn(State, EquipSlot.Weapon));
            if (held == null)
            {
                ItemDef best = null;
                foreach (var st in State.Bank.Items)
                {
                    var it = Content.Item(st.ItemId);
                    if (it == null || it.Equip == null || it.Equip.SkillId != style || !Gear.Fits(it.Equip, EquipSlot.Weapon)) continue;
                    if (Gear.CanWear(Content, State, it.Id) != null) continue;
                    if (best == null || Gear.Score(it.Equip, style) > Gear.Score(best.Equip, style)) best = it;
                }
                if (best == null && style != SkillIds.Melee)
                    return style == SkillIds.Ranged ? "No bow you can use in your bank: carve one in Crafting, then string it in Fletching"
                        : "No staff you can use in your bank: carve one in Crafting, then inscribe it in Inscription";
                string why;
                if (best != null && !SetLoadoutItem(style, set.Active, EquipSlot.Weapon, best.Id, out why)) return why;
            }
            bool changed = GearSets.CombatKey(State) != style;
            State.CombatStyle = style;
            if (State.GearSetWorn != style && GearSets.IsCombat(State.GearSetWorn)) WearGearSet(style, set.Active);
            InvalidateStats();
            if (changed && CombatStyleChanged != null) CombatStyleChanged();
            return null;
        }

        /// <summary>
        /// Null if your style can attack now, else why not (<see cref="Ammo"/>): Archery needs arrows, Sorcery a spell and
        /// its glyphs. With a staff and no spell picked, it first picks the best spell the bank has glyphs for.
        /// </summary>
        public string AmmoProblem()
        {
            string style = CombatStyle.Of(Content, State);
            if (style == SkillIds.Magic && Spells.Picked(Content, State) == null)
            {
                var best = Spells.BestCastable(Content, State);
                if (best != null) { State.SpellId = best.Id; InvalidateStats(); }
            }
            return Ammo.Problem(Content, State, style);
        }

        // ---------------- Equipment ----------------

        /// <summary>Raised when gear is put on or taken off, or a saved loadout (<see cref="GearSets"/>) changes.</summary>
        public event Action EquipmentChanged;

        /// <summary>Null if this item can be put on now (in the bank and your levels allow it), else why not. Totems
        /// go in a pocket (<see cref="Totems"/>).</summary>
        public string CanEquip(string itemId)
        {
            var it = Content.Item(itemId);
            string why = it != null && it.Totem != null ? null : Gear.CanWear(Content, State, itemId);
            if (why != null) return why;
            // A real count, not Has: with infinite dev resources an unowned item would come back on Unequip (a dupe).
            if (State.Bank.Count(itemId) < 1) return "Not in your bank";
            return null;
        }

        /// <summary>Null if this item can go in that slot now, else why not.</summary>
        public string CanEquip(string itemId, EquipSlot slot)
        {
            string why = CanEquip(itemId);
            if (why != null) return why;
            why = Outfits.WrongSet(Content, itemId, State.GearSetWorn);
            if (why != null) return why;
            var it = Content.Item(itemId);
            bool fits = it.Totem != null ? Totems.IsPocket(slot) : Gear.Fits(it.Equip, slot);
            return fits ? null : "Doesn't go in the " + Gear.SlotName(slot).ToLowerInvariant() + " slot";
        }

        /// <summary>Wear an item from the bank; whatever was in its slot goes back to the bank. Pocket items take the
        /// first empty pocket (<see cref="Gear.SlotFor"/>); a totem the pocket already holding it (<see cref="Totems.SlotFor"/>).</summary>
        public bool Equip(string itemId, out string reason)
        {
            reason = CanEquip(itemId);
            if (reason != null) return false;
            var it = Content.Item(itemId);
            // A skilling outfit, skill gloves or stealth gear go in their own skill's set: held there if you wear another set.
            string own = Outfits.SkillOf(it);
            if (own != null && own != State.GearSetWorn)
                return SetLoadoutItem(own, GearSet(own).Active, it.Equip.Slot, itemId, out reason);
            // Another style's weapon while you wear a combat set: that style's set goes on first (a bow makes you an archer).
            if (it.Equip != null && GearSets.IsCombat(State.GearSetWorn) && Outfits.WrongSet(Content, itemId, State.GearSetWorn) != null
                && GearSets.IsCombat(it.Equip.SkillId))
            {
                State.CombatStyle = it.Equip.SkillId;
                WearGearSet(it.Equip.SkillId, GearSet(it.Equip.SkillId).Active);
                if (CombatStyleChanged != null) CombatStyleChanged();
            }
            return Equip(itemId, it.Totem != null ? Totems.SlotFor(State, itemId) : Gear.SlotFor(State, it.Equip), out reason);
        }

        /// <summary>
        /// Wear an item in a chosen slot it fits (<see cref="Gear.Fits"/>), e.g. the second pocket. A totem's whole stack
        /// goes in the pocket: onto the same totem it adds to the stack, else what was there goes back to the bank
        /// (<see cref="Unequip"/>). The bank keeps the emptied slot as a placeholder while placeholders are on.
        /// </summary>
        public bool Equip(string itemId, EquipSlot slot, out string reason)
        {
            reason = CanEquip(itemId, slot);
            if (reason != null) return false;
            var totem = Content.Item(itemId).Totem;
            if (totem != null)
            {
                long n = State.Bank.Take(itemId, State.Bank.Count(itemId)); // a move, so real even with infinite resources
                var cur = Totems.Def(Content, State, slot) != null && Gear.Worn(State, slot) == itemId ? Totems.Stack(State, slot) : null;
                if (cur != null) cur.Count += n;
                else
                {
                    TakeOff(slot);
                    State.Equipment[slot] = itemId;
                    State.TotemStacks[slot] = new TotemStack { Count = n, Charges = totem.Charges };
                }
                if (TotemsChanged != null) TotemsChanged();
            }
            else
            {
                // A multi-slot piece (skilling outfit) empties and fills every slot it covers.
                var slots = Gear.SlotsOf(Content, itemId, slot);
                State.Bank.Take(itemId, 1);
                foreach (var sl in slots) TakeOff(sl);
                foreach (var sl in slots) State.Equipment[sl] = itemId;
                SyncWornLoadout();
            }
            InvalidateStats();
            if (totem == null && State.GearSetWorn != null) State.GearSetLast = State.GearSetWorn;
            if (EquipmentChanged != null) EquipmentChanged();
            return true;
        }

        public bool Equip(string itemId) { string why; return Equip(itemId, out why); }

        /// <summary>Null if <see cref="PocketTotem"/> would do something for this totem and pocket, else why not.</summary>
        public string CanPocketTotem(string itemId, EquipSlot slot)
        {
            var it = Content.Item(itemId);
            if (it == null || it.Totem == null) return "Not a totem";
            if (!Totems.IsPocket(slot)) return "Doesn't go in the " + Gear.SlotName(slot).ToLowerInvariant() + " slot";
            var held = Totems.PocketOf(State, itemId);
            if (held != null && held.Value != slot) return null; // a move between pockets
            if (held == slot && State.Bank.Count(itemId) < 1) return "Already in " + Totems.PocketName(slot).ToLowerInvariant();
            return CanEquip(itemId, slot);
        }

        /// <summary>
        /// The bank's pocket slots for a totem. Into the pocket holding it: the bank's copies join the stack. From the
        /// other pocket: the stack moves over (started totem and all), what was in the clicked pocket takes its place, and
        /// the bank's copies join it. Otherwise it's <see cref="Equip(string, EquipSlot, out string)"/>: the whole stack
        /// goes in and what was there goes back to the bank.
        /// </summary>
        public bool PocketTotem(string itemId, EquipSlot slot, out string reason)
        {
            reason = CanPocketTotem(itemId, slot);
            if (reason != null) return false;
            var held = Totems.PocketOf(State, itemId);
            if (held == null || held.Value == slot) return Equip(itemId, slot, out reason);
            var from = held.Value;
            string other;
            TotemStack mine, theirs;
            State.Equipment.TryGetValue(slot, out other);
            State.TotemStacks.TryGetValue(from, out mine);
            State.TotemStacks.TryGetValue(slot, out theirs);
            State.Equipment[slot] = itemId;
            State.TotemStacks[slot] = mine;
            State.Equipment.Remove(from);
            State.TotemStacks.Remove(from);
            if (other != null) State.Equipment[from] = other;
            if (theirs != null) State.TotemStacks[from] = theirs;
            mine.Count += State.Bank.Take(itemId, State.Bank.Count(itemId));
            InvalidateStats();
            if (TotemsChanged != null) TotemsChanged();
            if (EquipmentChanged != null) EquipmentChanged();
            return true;
        }

        /// <summary>Take off what's in a slot and put it back in the bank (a totem stack minus a started one,
        /// <see cref="Totems.Refund"/>). False if the slot was empty.</summary>
        public bool Unequip(EquipSlot slot)
        {
            if (Gear.Worn(State, slot) == null) return false;
            bool totem = State.TotemStacks.ContainsKey(slot);
            TakeOff(slot);
            SyncWornLoadout();
            InvalidateStats();
            if (totem && TotemsChanged != null) TotemsChanged();
            if (EquipmentChanged != null) EquipmentChanged();
            return true;
        }

        /// <summary>Empty a slot into the bank (no events). Returns how many items went back. A skilling outfit leaves
        /// every slot it fills and goes back whole.</summary>
        long TakeOff(EquipSlot slot)
        {
            string old = Gear.Worn(State, slot);
            if (old == null) return 0;
            long back = State.TotemStacks.ContainsKey(slot) ? Totems.Refund(Content, State, slot) : 1;
            foreach (var sl in Gear.SlotsOf(Content, old, slot)) if (Gear.Worn(State, sl) == old) State.Equipment.Remove(sl);
            State.Equipment.Remove(slot);
            State.TotemStacks.Remove(slot);
            if (back > 0) State.Bank.Add(old, back);
            return back;
        }

        /// <summary>The best item for a slot among what you wear and what's in the bank (by <see cref="Gear.Score"/>), or null.
        /// A worn weapon is only replaced by one of its own style, so "Equip best" never switches how you fight, and
        /// armour is scored for that style (<see cref="Gear.Score(EquipStats, string)"/>). Empty hands only take a weapon
        /// whose ammo the bank holds, so it never leaves you unable to fight. A cape, boots or gloves with an effect only make
        /// way for more of the same effect.</summary>
        public ItemDef BestFor(EquipSlot slot)
        {
            var worn = Content.Item(Gear.Worn(State, slot));
            if (worn != null && (worn.Totem != null || worn.Jewel != null || worn.Stealth > 0 || Outfits.SkillOf(worn) != null)) return null; // a pocketed totem, skilling jewellery, an outfit, skill gloves or stealth gear stay until you take them out
            ItemDef best = worn != null && worn.Equip != null && Gear.CanWear(Content, State, worn.Id) == null ? worn : null;
            string style = slot == EquipSlot.Weapon && worn != null && worn.Equip != null ? worn.Equip.SkillId : null;
            string fight = CombatStyle.Of(Content, State);
            var effect = best != null ? best.Equip.Effect : GearEffect.None; // you picked what it does: only more of the same replaces it
            foreach (var st in State.Bank.Items)
            {
                var it = Content.Item(st.ItemId);
                if (it == null || it.Equip == null || it.Jewel != null || it.Stealth > 0 || Outfits.SkillOf(it) != null || !Gear.Fits(it.Equip, slot) || Gear.CanWear(Content, State, it.Id) != null) continue;
                if (style != null && it.Equip.SkillId != style) continue;
                if (Outfits.WrongSet(Content, it.Id, State.GearSetWorn) != null) continue; // a combat set takes its own style's weapons

                if (slot == EquipSlot.Weapon && style == null && !it.Equip.NoAmmo && !HasAmmoFor(it.Equip.SkillId)) continue;
                if (effect != GearEffect.None && it.Equip.Effect != effect) continue;
                if (best == null || Gear.Beats(it.Equip, best.Equip, fight)) best = it;
            }
            return best;
        }

        /// <summary>True if the bank holds what this style attacks with: arrows for Archery, glyphs for a castable
        /// spell for Sorcery. Melee (or a non-combat tool) needs nothing.</summary>
        bool HasAmmoFor(string style)
        {
            if (style == SkillIds.Ranged) return Arrows.Best(Content, State) != null;
            if (style == SkillIds.Magic)
            {
                var sp = Spells.Picked(Content, State);
                return sp != null ? State.Bank.HasAll(sp.Glyphs) : Spells.BestCastable(Content, State) != null;
            }
            return true;
        }

        /// <summary>Wear the best item you can for every slot. Returns how many slots changed.</summary>
        public int EquipBest()
        {
            int changed = 0;
            foreach (var slot in Gear.Slots)
            {
                var best = BestFor(slot);
                string why;
                if (best != null && best.Id != Gear.Worn(State, slot) && Equip(best.Id, slot, out why)) changed++;
            }
            return changed;
        }

        // ---------------- Skill trees ----------------

        /// <summary>Raised when a talent rank is bought or a tree is reset.</summary>
        public event Action TalentsChanged;

        /// <summary>Null if a rank of this talent can be bought now, else why not.</summary>
        public string CanLearnTalent(string talentId) { return Talents.CanLearn(Content, State, talentId); }

        /// <summary>Spend one of the style's skill points on a rank.</summary>
        public bool LearnTalent(string talentId, out string reason)
        {
            reason = CanLearnTalent(talentId);
            if (reason != null) return false;
            State.Talents[talentId] = Talents.Rank(State, talentId) + 1;
            InvalidateStats();
            State.Stats.Add(Stat.TalentRanks, 1);
            if (TalentsChanged != null) TalentsChanged();
            return true;
        }

        public bool LearnTalent(string talentId) { string why; return LearnTalent(talentId, out why); }

        /// <summary>Take every point back out of one style's tree (free). Returns the points refunded.</summary>
        public int ResetTalents(string skillId)
        {
            int refunded = 0;
            foreach (var t in Content.TalentsFor(skillId))
            {
                refunded += Talents.Rank(State, t.Id);
                State.Talents.Remove(t.Id);
            }
            if (refunded > 0) InvalidateStats();
            if (refunded > 0 && TalentsChanged != null) TalentsChanged();
            return refunded;
        }

        // ---------------- Totems (worn in the gear pockets) ----------------

        /// <summary>Raised when a totem stack is pocketed or taken out, or a pocketed totem runs out (UI refresh).</summary>
        public event Action TotemsChanged;

        /// <summary>One successful action of yours (skilling; a hired worker's uses none) or kill (combat): the active totem
        /// of that kind loses a charge. When it runs out the next one in its stack starts; an emptied pocket frees up and
        /// the other pocket's totem of that kind takes over.</summary>
        internal void SpendTotem(TotemKind kind)
        {
            var slot = Totems.ActiveSlot(Content, State, kind);
            if (slot == null) return;
            var t = Totems.Stack(State, slot.Value);
            var def = Totems.Def(Content, State, slot.Value);
            if (t.Charges >= def.Charges) State.Stats.Add(Stat.TotemsUsed, 1); // a fresh one starts
            if (--t.Charges > 0) return;
            if (--t.Count > 0) t.Charges = def.Charges;
            else
            {
                State.Equipment.Remove(slot.Value);
                State.TotemStacks.Remove(slot.Value);
                InvalidateStats();
                if (EquipmentChanged != null) EquipmentChanged();
            }
            if (TotemsChanged != null) TotemsChanged();
        }
    }
}
