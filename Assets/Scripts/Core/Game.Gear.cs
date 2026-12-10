using System;
using System.Collections.Generic;
using Rovlem.Util;

namespace Rovlem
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

        /// <summary>Choose the food auto-eaten in combat and thieving (null = none). False if it can't be eaten.</summary>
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

        /// <summary>Step through none → each owned food → none.</summary>
        public void CycleFood()
        {
            var foods = FoodChoices();
            int i = foods.FindIndex(f => f.Id == State.FoodItemId);
            SetFood(i + 1 < foods.Count ? foods[i + 1].Id : null);
        }

        /// <summary>Pick the spell the Magic style casts (null = none). Null if done, else why not.</summary>
        public string SetSpell(string spellId)
        {
            if (spellId != null)
            {
                var sp = Content.Spell(spellId);
                if (sp == null) return "Unknown spell";
                if (State.Level(SkillIds.Magic) < sp.Level) return sp.Name + " needs Magic level " + sp.Level;
            }
            State.SpellId = spellId;
            return null;
        }

        // ---------------- Equipment ----------------

        /// <summary>Raised when gear is put on or taken off.</summary>
        public event Action EquipmentChanged;

        /// <summary>Null if this item can be put on now (in the bank and your levels allow it), else why not.</summary>
        public string CanEquip(string itemId)
        {
            string why = Gear.CanWear(Content, State, itemId);
            if (why != null) return why;
            // A real count, not Has: with infinite dev resources an unowned item would come back on Unequip (a dupe).
            if (State.Bank.Count(itemId) < 1) return "Not in your bank";
            return null;
        }

        /// <summary>Wear an item from the bank; whatever was in its slot goes back to the bank. Pocket items take the
        /// first empty pocket (<see cref="Gear.SlotFor"/>).</summary>
        public bool Equip(string itemId, out string reason)
        {
            reason = CanEquip(itemId);
            if (reason != null) return false;
            return Equip(itemId, Gear.SlotFor(State, Content.Item(itemId).Equip), out reason);
        }

        /// <summary>Wear an item in a chosen slot it fits (<see cref="Gear.Fits"/>), e.g. the second pocket.</summary>
        public bool Equip(string itemId, EquipSlot slot, out string reason)
        {
            reason = CanEquip(itemId);
            if (reason == null && !Gear.Fits(Content.Item(itemId).Equip, slot)) reason = "Doesn't go in the " + Gear.SlotName(slot).ToLowerInvariant() + " slot";
            if (reason != null) return false;
            State.Bank.Take(itemId, 1); // a move, so real even with infinite resources
            string old = Gear.Worn(State, slot);
            if (old != null) State.Bank.Add(old, 1);
            State.Equipment[slot] = itemId;
            if (EquipmentChanged != null) EquipmentChanged();
            return true;
        }

        public bool Equip(string itemId) { string why; return Equip(itemId, out why); }

        /// <summary>Take off what's in a slot and put it back in the bank. False if the slot was empty.</summary>
        public bool Unequip(EquipSlot slot)
        {
            string old = Gear.Worn(State, slot);
            if (old == null) return false;
            State.Equipment.Remove(slot);
            State.Bank.Add(old, 1);
            if (EquipmentChanged != null) EquipmentChanged();
            return true;
        }

        /// <summary>The best item for a slot among what you wear and what's in the bank (by <see cref="Gear.Score"/>), or null.
        /// A worn weapon is only replaced by one of its own style, so "Equip best" never switches how you fight, and
        /// armour is scored for that style (<see cref="Gear.Score(EquipStats, string)"/>).</summary>
        public ItemDef BestFor(EquipSlot slot)
        {
            var worn = Content.Item(Gear.Worn(State, slot));
            ItemDef best = worn != null && worn.Equip != null && Gear.CanWear(Content, State, worn.Id) == null ? worn : null;
            string style = slot == EquipSlot.Weapon && worn != null && worn.Equip != null ? worn.Equip.SkillId : null;
            string fight = CombatStyle.Of(Content, State);
            foreach (var st in State.Bank.Items)
            {
                var it = Content.Item(st.ItemId);
                if (it == null || it.Equip == null || !Gear.Fits(it.Equip, slot) || Gear.CanWear(Content, State, it.Id) != null) continue;
                if (style != null && it.Equip.SkillId != style) continue;
                if (best == null || Gear.Score(it.Equip, fight) > Gear.Score(best.Equip, fight)) best = it;
            }
            return best;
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
            if (refunded > 0 && TalentsChanged != null) TalentsChanged();
            return refunded;
        }

        // ---------------- Totems (pockets) ----------------

        /// <summary>Raised when a pocket is filled or emptied, or a pocketed totem starts or runs out (UI refresh).</summary>
        public event Action TotemsChanged;

        /// <summary>Null if this item's stack can go in that pocket now, else why not.</summary>
        public string CanPocketTotem(string itemId, int pocket)
        {
            var it = Content.Item(itemId);
            if (it == null || it.Totem == null) return "Not a totem";
            if (pocket < 0 || pocket >= State.Pockets.Length) return "No such pocket";
            // A real count, not Has: with infinite dev resources an unowned stack would come back when taken out (a dupe).
            if (State.Bank.Count(itemId) < 1) return "Not in your bank";
            return null;
        }

        /// <summary>
        /// Move a totem's whole stack from the bank into a pocket. If the pocket holds the same totem the stack adds to
        /// it; anything else in it goes back to the bank first (<see cref="EmptyPocket"/>). The bank keeps the slot as a
        /// placeholder while placeholders are on.
        /// </summary>
        public bool PocketTotem(string itemId, int pocket, out string reason)
        {
            reason = CanPocketTotem(itemId, pocket);
            if (reason != null) return false;
            long n = State.Bank.Take(itemId, State.Bank.Count(itemId)); // a move, so real even with infinite resources
            var cur = State.Pockets[pocket];
            if (cur != null && cur.ItemId == itemId && cur.Count > 0) cur.Count += n;
            else
            {
                ReturnPocket(pocket);
                State.Pockets[pocket] = new Pocket { ItemId = itemId, Count = n, Charges = Content.Item(itemId).Totem.Charges };
            }
            if (TotemsChanged != null) TotemsChanged();
            return true;
        }

        public bool PocketTotem(string itemId, int pocket) { string why; return PocketTotem(itemId, pocket, out why); }

        /// <summary>Put a pocket's totems back in the bank (a started one is used up, <see cref="Totems.Refund"/>).
        /// Returns how many went back (0 if the pocket was empty).</summary>
        public long EmptyPocket(int pocket)
        {
            if (pocket < 0 || pocket >= State.Pockets.Length || State.Pockets[pocket] == null) return 0;
            long back = ReturnPocket(pocket);
            if (TotemsChanged != null) TotemsChanged();
            return back;
        }

        long ReturnPocket(int pocket)
        {
            var p = State.Pockets[pocket];
            State.Pockets[pocket] = null;
            long back = Totems.Refund(Content, p);
            if (back > 0) State.Bank.Add(p.ItemId, back);
            return back;
        }

        /// <summary>One successful action (skilling) or kill (combat): the active totem of that kind loses a charge. When
        /// it runs out the next one in its pocket starts; an empty pocket frees up and the next pocket of that kind takes over.</summary>
        internal void SpendTotem(TotemKind kind)
        {
            int i = Totems.ActiveIndex(Content, State, kind);
            if (i < 0) return;
            var p = State.Pockets[i];
            var def = Totems.Def(Content, p);
            if (p.Charges >= def.Charges) State.Stats.Add(Stat.TotemsUsed, 1); // a fresh one starts
            if (--p.Charges > 0) return;
            if (--p.Count > 0) p.Charges = def.Charges;
            else State.Pockets[i] = null;
            if (TotemsChanged != null) TotemsChanged();
        }
    }
}
