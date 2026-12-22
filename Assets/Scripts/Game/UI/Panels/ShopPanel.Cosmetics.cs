using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    // The Cosmetics tab: every cosmetic sold for coins (CosmeticDef.Cost), one foldable section per slot (Frames,
    // Backgrounds, Cursors, Outfits, Weapons) with "3 / 15 owned". A card is its name on a plank, the Appearance page's live
    // preview and one ribbon: Buy (which also puts it on), Equip once owned, or an EQUIPPED tag.
    // Free ones and the Reaper's Hall's aren't here: Appearance lists everything, and sends you here to buy.
    public sealed partial class ShopPanel : Panel
    {
        sealed class CosmeticOffer
        {
            public CosmeticDef Def;
            public VisualElement Root, Wrap;
            public Label Tag;
            public Button Button;
        }

        readonly List<CosmeticOffer> cosmeticOffers = new List<CosmeticOffer>();
        readonly Dictionary<CosmeticSlot, Section> cosmeticSections = new Dictionary<CosmeticSlot, Section>();
        long cosmeticStamp;
        /// <summary>The cosmetic whose section to scroll to once laid out (null = none).</summary>
        CosmeticDef cosmeticJump;

        void ApplyCosmeticJump()
        {
            Section sec;
            if (cosmeticJump == null) return;
            if (!cosmeticSections.TryGetValue(cosmeticJump.Slot, out sec) || cosmeticScroll.ScrollToChild(sec.Root)) cosmeticJump = null;
        }

        /// <summary>Built once into <paramref name="body"/>: what is for sale never changes.</summary>
        void BuildCosmetics(VisualElement body)
        {
            bool wasColumns = columns;
            columns = false;
            groupBody = body;
            currentGroup = null;
            foreach (CosmeticSlot slot in System.Enum.GetValues(typeof(CosmeticSlot)))
            {
                if (slot == CosmeticSlot.Cursor && Device.TouchOnly) continue; // no pointer on phones and tablets
                foreach (var c in game.Content.CosmeticsFor(slot))
                {
                    if (c.Cost <= 0) continue;
                    Section sec;
                    if (!cosmeticSections.TryGetValue(slot, out sec))
                    {
                        sec = MakeSection("cosmetics", slot.ToString(), Art.Skill("appearance"), AppearancePanel.SlotTitle(slot), SlotHint(slot), true);
                        sec.Body.AddToClassList("shop-supply-grid");
                        cosmeticSections[slot] = sec;
                    }
                    var o = MakeCosmetic(c);
                    cosmeticOffers.Add(o);
                    sec.Body.Add(o.Root);
                }
            }
            groupBody = null;
            columns = wasColumns;
        }

        static string SlotHint(CosmeticSlot slot)
        {
            switch (slot)
            {
                case CosmeticSlot.Frame: return "The edges of every card and panel";
                case CosmeticSlot.Background: return "The backdrop behind every page";
                case CosmeticSlot.Cursor: return "Your mouse pointer: point at one to try it";
                case CosmeticSlot.Outfit: return "What your character wears, in your own colours";
                case CosmeticSlot.Weapon: return "What your character holds. Only a look: combat shows the gear you wear";
                default: return "";
            }
        }

        CosmeticOffer MakeCosmetic(CosmeticDef c)
        {
            var o = new CosmeticOffer { Def = c, Root = Ui.Div("buy-card", "shop-cosmetic") };
            o.Root.Add(Banner.Plank(c.Name, true, "buy-card-plank"));
            var preview = HoverCard.Attach(AppearancePanel.Preview(c), HoverExtra.Cosmetic, c.Id);
            if (c.Slot == CosmeticSlot.Cursor)
            {
                preview.AddToClassList("cursor-try"); // hover to try the cursor (CursorSkin)
                preview.userData = c.Id;
            }
            o.Root.Add(preview);
            o.Root.Add(Ui.Div("buy-card-spacer"));
            o.Tag = Banner.Tag("EQUIPPED", "small", "shop-cosmetic-tag");
            o.Root.Add(o.Tag);
            o.Button = Ui.Btn("", () => ActCosmetic(c));
            o.Wrap = Banner.Ribbon(o.Button, "small", "buy-card-buy");
            o.Root.Add(o.Wrap);
            return o;
        }

        /// <summary>Buy / Equip / EQUIPPED and the owned counts, when coins, what is owned or what is worn changed.</summary>
        void RefreshCosmetics()
        {
            var stamp = new Stamp().Add(game.State.Coins).Add((long)game.State.Cosmetics.Owned.Count);
            foreach (var kv in cosmeticSections)
            {
                var worn = game.EquippedCosmetic(kv.Key); // null: what a mastery outfit brings
                stamp = stamp.Add(worn != null ? worn.Id : "");
            }
            if (!stamp.Changed(ref cosmeticStamp)) return;
            foreach (var kv in cosmeticSections)
            {
                int owned = 0, all = 0;
                foreach (var o in cosmeticOffers)
                {
                    if (o.Def.Slot != kv.Key) continue;
                    all++;
                    if (game.OwnsCosmetic(o.Def.Id)) owned++;
                }
                Ui.SetText(kv.Value.Progress, owned + " / " + all + " owned");
            }
            foreach (var o in cosmeticOffers)
            {
                bool owned = game.OwnsCosmetic(o.Def.Id);
                bool worn = game.EquippedCosmetic(o.Def.Slot) == o.Def;
                Ui.Show(o.Tag, worn);
                Ui.Show(o.Wrap, !worn);
                o.Root.EnableInClassList("equipped", worn);
                string why = owned ? null : game.CanBuyCosmetic(o.Def.Id);
                Ui.SetText(o.Button, owned ? "Equip" : "Buy - " + Format.Compact(o.Def.Cost) + "g");
                o.Button.SetEnabled(why == null);
                o.Button.EnableInClassList("btn-primary", why == null);
                o.Button.EnableInClassList("btn-secondary", why != null);
                o.Wrap.EnableInClassList("off", why != null); // brown rolls while it can't be bought
                HoverCard.Hint(o.Wrap, why); // on the wrapper: a disabled button gets no pointer events
            }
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
            RefreshCosmetics();
        }

        bool CosmeticHit(CosmeticDef c) { return Hit(c.Name, AppearancePanel.SlotTitle(c.Slot)); }

        void FilterCosmetics()
        {
            var shown = new HashSet<CosmeticSlot>();
            foreach (var o in cosmeticOffers)
            {
                bool hit = CosmeticHit(o.Def);
                Ui.Show(o.Root, hit);
                if (hit) shown.Add(o.Def.Slot);
            }
            foreach (var kv in cosmeticSections) Ui.Show(kv.Value.Root, shown.Contains(kv.Key));
        }
    }
}
