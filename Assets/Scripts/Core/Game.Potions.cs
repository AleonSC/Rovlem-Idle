using System;

namespace Lemrov
{
    // The potion belt (Potions.cs) and the shop's supplies (Herblore's vials).
    public sealed partial class Game
    {
        /// <summary>Raised when a belt slot changes: a potion picked, cleared, opened or run out (UI refresh).</summary>
        public event Action PotionsChanged;

        void RaisePotions() { if (PotionsChanged != null) PotionsChanged(); }

        /// <summary>Null if this potion can go on the belt now, else why not.</summary>
        public string CanUsePotion(string itemId)
        {
            var it = Content.Item(itemId);
            if (it == null || it.Potion == null) return "Not a potion";
            var p = Potions.Slot(State, it.Potion.Kind);
            bool open = p != null && p.ItemId == itemId && p.Doses > 0;
            if (!open && !State.Bank.Has(itemId, 1)) return "None in your bank";
            return null;
        }

        /// <summary>Puts a potion in its slot: one is drunk from the bank now (unless that potion is already open). An
        /// untouched potion it replaces goes back to the bank; a started one is used up.</summary>
        public bool UsePotion(string itemId, out string reason)
        {
            reason = CanUsePotion(itemId);
            if (reason != null) return false;
            var it = Content.Item(itemId);
            var kind = it.Potion.Kind;
            var p = Potions.Slot(State, kind);
            if (p != null && p.ItemId == itemId && p.Doses > 0) return true;
            if (p == null) State.Potions[kind] = p = new PotionSlot();
            RefundOpen(p);
            p.ItemId = itemId;
            p.Doses = 0;
            Drink(p);
            InvalidateStats();
            RaisePotions();
            return true;
        }

        /// <summary>Empties a belt slot (an untouched potion goes back to the bank). Its Auto-drink choice stays.</summary>
        public void ClearPotion(PotionKind kind)
        {
            var p = Potions.Slot(State, kind);
            if (p == null || p.ItemId == null) return;
            RefundOpen(p);
            p.ItemId = null;
            InvalidateStats();
            RaisePotions();
        }

        /// <summary>Auto-drink: when the open potion runs out, drink the next one from the bank. Works on an empty slot
        /// too: the choice holds for the next potion put there.</summary>
        public void SetPotionAuto(PotionKind kind, bool on)
        {
            var p = Potions.Slot(State, kind);
            if (p == null) State.Potions[kind] = p = new PotionSlot();
            if (p.Auto == on) return;
            p.Auto = on;
            RaisePotions();
        }

        void RefundOpen(PotionSlot p)
        {
            var it = Content.Item(p.ItemId);
            if (it != null && it.Potion != null && p.Doses >= it.Potion.Doses) State.Bank.Add(p.ItemId, 1);
            p.Doses = 0;
        }

        /// <summary>Opens the slot's next potion from the bank (false if there is none).</summary>
        bool Drink(PotionSlot p)
        {
            var it = Content.Item(p.ItemId);
            if (it == null || it.Potion == null || !State.Bank.TryRemove(p.ItemId, 1)) return false;
            p.Doses = it.Potion.Doses;
            State.Stats.Add(Stat.PotionsDrunk, 1);
            return true;
        }

        /// <summary>One attack (combat) or action of yours (skilling): the open potion loses a dose. When it runs out the
        /// next one is drunk if Auto-drink is on. share (0-1] is how much of a skilling action was yours (as totems).</summary>
        internal void SpendPotion(PotionKind kind, double share = 1)
        {
            var p = Potions.Slot(State, kind);
            if (p == null || p.Doses <= 0) return;
            if (share < 1 && Rng.NextDouble() >= share) return;
            State.Stats.Add(Stat.PotionDoses, 1);
            if (--p.Doses > 0) return;
            if (!p.Auto || !Drink(p)) InvalidateStats(); // the bonus ends
            RaisePotions();
        }

        /// <summary>An empty slot with Auto-drink on and its potion back in the bank (brewed or bought since) opens it
        /// again. Called before each attack or action.</summary>
        internal void RefillPotion(PotionKind kind)
        {
            var p = Potions.Slot(State, kind);
            if (p == null || p.Doses > 0 || !p.Auto) return;
            if (!Drink(p)) return;
            InvalidateStats();
            RaisePotions();
        }

        // ---------------- Supplies (ItemDef.ShopPrice): bought by the lot in a skill's shop page ----------------

        /// <summary>Null if this many can be bought now, else why not.</summary>
        public string CanBuySupply(string itemId, int count)
        {
            var it = Content.Item(itemId);
            if (it == null || it.ShopPrice <= 0 || count <= 0) return "Not for sale";
            long cost = (long)it.ShopPrice * count;
            if (!State.Bank.Has(ItemIds.Coins, cost)) return "Need " + Util.Format.Compact(cost - State.Coins) + " more coins";
            return null;
        }

        /// <summary>Buys supplies into the bank (they count as obtained).</summary>
        public bool BuySupply(string itemId, int count, out string reason)
        {
            reason = CanBuySupply(itemId, count);
            if (reason != null) return false;
            long cost = (long)Content.Item(itemId).ShopPrice * count;
            State.Bank.TryRemove(ItemIds.Coins, cost);
            State.Stats.Add(Stat.CoinsSpent, cost);
            GainItem(itemId, count);
            return true;
        }
    }
}
