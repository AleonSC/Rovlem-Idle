using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    // The Cosmetics tab: every cosmetic sold for coins (CosmeticDef.Cost), one kind at a time: a chip each for Frames,
    // Backgrounds, Cursors, Outfits and Weapons with "3 / 12" owned. On the shelves the Appearance page's live previews (frames and
    // backgrounds as paintings); the card shows it large, with Buy (which also puts it on), EQUIP once owned, or EQUIPPED.
    // Free ones and the Reaper's Hall's aren't here: Appearance lists everything, and sends you here to buy.
    public sealed partial class ShopPanel : Panel
    {
        readonly List<CosmeticSlot> slots = new List<CosmeticSlot>();
        readonly Dictionary<CosmeticSlot, Label> slotCounts = new Dictionary<CosmeticSlot, Label>();
        VisualElement slotChips;
        Label slotNote;
        CosmeticSlot slot;

        void BuildCosmetics()
        {
            slotChips = Ui.Div();
            foreach (CosmeticSlot x in System.Enum.GetValues(typeof(CosmeticSlot)))
            {
                var s = x;
                if (s == CosmeticSlot.Cursor && Device.TouchOnly) continue; // no pointer on phones and tablets
                if (OnSale(s).Count == 0) continue;
                slots.Add(s);
                var chip = Chip(SlotIcon(s), AppearancePanel.SlotTitle(s), false, s, () => SelectSlot(s));
                var count = slotCounts[s] = Ui.Text("", "shop-chip-count");
                chip.Add(count);
                slotChips.Add(chip);
            }
            Strip(ShopView.Cosmetics, slotChips);
            var line = bases[(int)ShopView.Cosmetics] = Ui.Div("shop-base-line");
            slotNote = Ui.Text("", "shop-base-note");
            line.Add(slotNote);
            if (slots.Count > 0) SelectSlot(slots[0]);
        }

        List<CosmeticDef> OnSale(CosmeticSlot s)
        {
            var list = new List<CosmeticDef>();
            foreach (var c in game.Content.CosmeticsFor(s)) if (c.Cost > 0) list.Add(c);
            return list;
        }

        static UnityEngine.Texture2D SlotIcon(CosmeticSlot s)
        {
            switch (s)
            {
                case CosmeticSlot.Frame: return Art.Load("Ui", "shop_frame");
                case CosmeticSlot.Background: return Art.Item("hill_painting");
                case CosmeticSlot.Cursor: return Art.Load("Cursors", "cursor_gauntlet");
                case CosmeticSlot.Weapon: return Art.Item("training_sword");
                default: return Art.Skill("appearance");
            }
        }

        static string SlotHint(CosmeticSlot s)
        {
            switch (s)
            {
                case CosmeticSlot.Frame: return "The edges of every card and panel";
                case CosmeticSlot.Background: return "The backdrop behind every page";
                case CosmeticSlot.Cursor: return "Your mouse pointer: point at one to try it";
                case CosmeticSlot.Outfit: return "What your character wears, in your own colours";
                case CosmeticSlot.Weapon: return "What your character holds. Only a look: combat shows the gear you wear";
                default: return "";
            }
        }

        void SelectSlot(CosmeticSlot s)
        {
            slot = s;
            Ui.MarkSelected(slotChips, s);
            Ui.SetText(slotNote, SlotHint(s));
            if (view == ShopView.Cosmetics) Restock(true);
        }

        /// <summary>What is owned, and what is worn in the slot (null: what a mastery outfit brings).</summary>
        Stamp CosmeticSig(Stamp sig)
        {
            var worn = game.EquippedCosmetic(slot);
            return sig.Add((long)slot).Add((long)game.State.Cosmetics.Owned.Count).Add(worn != null ? worn.Id : "");
        }

        List<Bay> CosmeticBays()
        {
            foreach (var s in slots)
            {
                var all = OnSale(s);
                Ui.SetText(slotCounts[s], all.FindAll(c => game.OwnsCosmetic(c.Id)).Count + " / " + all.Count);
            }
            var bay = new Bay(null);
            foreach (var c in OnSale(slot)) if (CosmeticHit(c)) bay.Goods.Add(CosmeticGood(c));
            return new List<Bay> { bay };
        }

        Good CosmeticGood(CosmeticDef c)
        {
            bool owned = game.OwnsCosmetic(c.Id), worn = game.EquippedCosmetic(c.Slot) == c;
            return new Good
            {
                Key = c.Id, Name = c.Name, Status = worn ? "Equipped" : owned ? "Owned" : Format.Compact(c.Cost), Title = c.Name, Text = c.Description,
                Kicker = AppearancePanel.SlotTitle(c.Slot).TrimEnd('s').ToUpperInvariant(), Cosmetic = c, Owned = owned, Done = worn ? "EQUIPPED" : null,
                Cost = c.Cost, BuyText = owned ? "EQUIP" : null, Buy = () => ActCosmetic(c),
                Can = () => owned || game.CanBuyCosmetic(c.Id) == null, Why = () => game.CanBuyCosmetic(c.Id),
            };
        }

        /// <summary>The Appearance page's live preview; pointing at a cursor's tries it (CursorSkin).</summary>
        static VisualElement CosmeticPreview(CosmeticDef c)
        {
            var preview = HoverCard.Attach(AppearancePanel.Preview(c), HoverExtra.Cosmetic, c.Id);
            if (c.Slot == CosmeticSlot.Cursor)
            {
                preview.AddToClassList("cursor-try");
                preview.userData = c.Id;
            }
            return preview;
        }

        void ActCosmetic(CosmeticDef c)
        {
            if (!game.OwnsCosmetic(c.Id))
            {
                string why;
                if (!game.BuyCosmetic(c.Id, out why)) { toasts.Show(why, "toast-danger"); return; }
                toasts.Show("Unlocked " + c.Name, "toast-level", null, Art.Skill("appearance"));
            }
            game.EquipCosmetic(c.Id);
        }

        bool CosmeticHit(CosmeticDef c) { return Hit(c.Name, AppearancePanel.SlotTitle(c.Slot)); }
    }
}
