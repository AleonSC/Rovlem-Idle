using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    public sealed partial class ShopPanel : Panel
    {
        // ---------------- Outfit, gloves ----------------
        // Each is one card laid out like an upgrade card (art, name, effect, state, then its own Buy button or status),
        // with the longer explanation beside it.

        /// <summary>A one-off offer card in the tiles' kit: well art, name, effect, a state line, then a small Buy
        /// ribbon (or a status tag in its place).</summary>
        sealed class Offer
        {
            /// <summary>Wrap: the ribbon around Buy (takes the hint while the button is disabled).</summary>
            public VisualElement Root, Wrap;
            public Label State, Status;
            public Button Buy;
        }

        Offer outfit, gloves;
        /// <summary>What each offer card shows was last built from (whole seconds left, coins, owned, worn, level).</summary>
        long outfitStamp, glovesStamp;

        /// <summary>Adds an offer card and its explanation to a section's body (no note: the bare card, for grids).</summary>
        Offer MakeOffer(Section sec, VisualElement art, string name, string effect, string note, Action onBuy)
        {
            var o = new Offer();
            var row = Ui.Div("shop-offer-row");
            o.Root = Ui.Div("shop-tile", "shop-offer");
            o.Root.Add(art);
            o.Root.Add(Ui.Text(name, "shop-tile-name"));
            o.Root.Add(Ui.Text(effect, "shop-tile-desc"));
            o.State = Ui.Text("", "shop-offer-state");
            o.Root.Add(o.State);
            o.Root.Add(Ui.Div("shop-tile-spacer"));
            o.Status = Banner.Tag("", "small", "shop-tile-status");
            o.Root.Add(o.Status);
            o.Buy = Ui.Btn("", onBuy);
            o.Wrap = Banner.Ribbon(o.Buy, "small", "shop-tile-buy-wrap");
            o.Root.Add(o.Wrap);
            if (note == null) { sec.Body.Add(o.Root); return o; }
            row.Add(o.Root);
            row.Add(Ui.Text(note, "dim", "small", "shop-offer-note"));
            sec.Body.Add(row);
            return o;
        }

        /// <summary>Card art: the sprite (wiki hover when id is given) in the card's well, as the upgrade tiles.</summary>
        static VisualElement OfferArt(Texture2D icon, string name, WikiKind kind, string id)
        {
            var art = Ui.Div("shop-well", "shop-tile-art");
            var sprite = Art.Sprite(icon, 0, name, "shop-tile-icon");
            art.Add(id == null ? sprite : HoverCard.Attach(sprite, kind, id));
            return art;
        }

        /// <summary>Shows Buy (enabled with its hint while it can't be bought) or the status text in its place.</summary>
        static void SetOffer(Offer o, string buyText, string status, string why)
        {
            Ui.Show(o.Status, status != null);
            Ui.Show(o.Wrap, status == null);
            if (status != null) { Ui.SetText(o.Status, status); return; }
            Ui.SetText(o.Buy, buyText);
            SetBuy(o.Buy, o.Wrap, why);
        }

        // Skilling outfit: one item that fills head, body and legs and adds XP in this skill (Outfits.cs). Bought into
        // the bank only: the player equips it (into this skill's gear set) from the bank or the Gear window.

        void BuildOutfit()
        {
            outfit = null;
            outfitSection = null;
            outfitStamp = 0;
            outfitItem = Outfits.For(game.Content, skillId);
            if (outfitItem == null || !HitFor(skillId, outfitItem.Name)) return;
            var it = outfitItem;
            var skill = game.Content.Skill(skillId);
            string effect = OutfitEffect(skill, it);
            outfitSection = MakeSection("Outfit", Art.Item(it.Id), it.Name, effect, true);
            HoverCard.Attach(outfitSection.Title, WikiKind.Item, it.Id);
            outfit = MakeOffer(outfitSection, OfferArt(Art.Item(it.Id), it.Name, WikiKind.Item, it.Id), it.Name, effect, OutfitNote(skill), BuyOutfit);
        }

        static string OutfitEffect(SkillDef skill, ItemDef it) { return "+" + Format.Percent(it.Outfit.XpBonus) + " " + skill.Name + " XP while worn"; }

        static string OutfitNote(SkillDef skill)
        {
            return "One item that fills your head, body and legs; taking any of them off sends the whole outfit back to the bank. "
                + "Wear it in your " + skill.Name + " gear set and it goes on whenever you train it.";
        }

        void RefreshOutfit()
        {
            if (outfit == null) return;
            var it = outfitItem;
            bool worn = Gear.Worn(game.State, EquipSlot.Body) == it.Id;
            long owned = game.OutfitsOwned(it.Id);
            if (!new Stamp().Add(worn).Add(owned).Add(game.State.Coins).Add((long)game.StatVersion).Changed(ref outfitStamp)) return;
            outfitSection.Root.EnableInClassList("active", worn);
            outfit.Root.EnableInClassList("owned", owned > 0);
            Ui.SetText(outfitSection.Progress, worn ? "Wearing" : owned > 0 ? "Owned" : Format.Compact(it.Outfit.Cost) + "g");
            Ui.SetText(outfit.State, worn ? "" : owned > 0 ? "In your bank: equip it from the bank or the Gear window" : "");
            Ui.Show(outfit.State, !worn && owned > 0);
            bool can = game.CanBuyOutfitNow(it.Id);
            SetOffer(outfit, "BUY " + Format.Compact(it.Outfit.Cost) + "g", worn ? "WEARING" : owned > 0 ? "OWNED" : null, can ? null : game.CanBuyOutfit(it.Id));
            outfit.Root.EnableInClassList("can-buy", can && owned == 0);
        }

        // Skill gloves: sold at level 99 in the skill, a pair for the gloves slot of this skill's gear set with a perk of its own.

        void BuildGloves()
        {
            gloves = null;
            glovesSection = null;
            glovesStamp = 0;
            glovesItem = Gloves.For(game.Content, skillId);
            if (glovesItem == null || !HitFor(skillId, glovesItem.Name)) return;
            var it = glovesItem;
            var skill = game.Content.Skill(skillId);
            bool locked = game.State.Level(skillId) < Gloves.Level;
            string effect = GlovesEffect(it);
            glovesSection = MakeSection("Gloves", Art.Item(it.Id), it.Name, effect, true);
            glovesSection.Root.AddToClassList("gloves-card");
            glovesSection.Root.EnableInClassList("locked", locked);
            HoverCard.Attach(glovesSection.Title, WikiKind.Item, it.Id);
            var art = OfferArt(Art.Item(it.Id), it.Name, WikiKind.Item, it.Id);
            if (locked) art.Add(Ui.LevelBadge(Gloves.Level));
            gloves = MakeOffer(glovesSection, art, it.Name, effect, GlovesNote(skill), BuyGloves);
            gloves.Root.EnableInClassList("locked", locked);
        }

        static string GlovesEffect(ItemDef it) { return Gloves.Describe(it.Glove) + " while worn"; }

        static string GlovesNote(SkillDef skill) { return "Wear them in your " + skill.Name + " gear set and they go on whenever you train it."; }

        void RefreshGloves()
        {
            if (gloves == null) return;
            var it = glovesItem;
            bool worn = Gear.Worn(game.State, EquipSlot.Gloves) == it.Id;
            long owned = game.GlovesOwned(it.Id);
            bool locked = game.State.Level(skillId) < Gloves.Level;
            if (!new Stamp().Add(worn).Add(owned).Add(locked).Add(game.State.Coins).Add((long)game.StatVersion).Changed(ref glovesStamp)) return;
            glovesSection.Root.EnableInClassList("active", worn);
            gloves.Root.EnableInClassList("owned", owned > 0);
            Ui.SetText(glovesSection.Progress, worn ? "Wearing" : owned > 0 ? "Owned" : locked ? "Lv " + Gloves.Level : Format.Compact(it.Glove.Cost) + "g");
            Ui.SetText(gloves.State, owned > 0 && !worn ? "In your bank: equip them from the bank or the Gear window" : "");
            Ui.Show(gloves.State, owned > 0 && !worn);
            bool can = game.CanBuyGlovesNow(it.Id);
            string status = worn ? "WEARING" : owned > 0 ? "OWNED"
                : locked ? "Unlocks at level " + Gloves.Level + " " + game.Content.Skill(skillId).Name : null;
            SetOffer(gloves, "BUY " + Format.Compact(it.Glove.Cost) + "g", status, can ? null : game.CanBuyGloves(it.Id));
            gloves.Status.EnableInClassList("locked-status", locked && owned == 0); // the dim lock reason, not a tag
            gloves.Root.EnableInClassList("can-buy", can && owned == 0);
        }

        void BuyOutfit()
        {
            string why;
            if (!game.BuyOutfit(outfitItem.Id, out why)) { toasts.Show(why, "toast-danger"); return; }
            toasts.Show(outfitItem.Name + " bought: it's in your bank. Equip it in your " + game.Content.Skill(outfitItem.Outfit.SkillId).Name + " gear set", "toast-level", null, Art.Item(outfitItem.Id));
            coinsStamp = 0;
        }

        void BuyGloves()
        {
            string why;
            if (!game.BuyGloves(glovesItem.Id, out why)) { toasts.Show(why, "toast-danger"); return; }
            toasts.Show(glovesItem.Name + " bought: they're in your bank. Equip them in your " + game.Content.Skill(glovesItem.Glove.SkillId).Name + " gear set", "toast-level", null, Art.Item(glovesItem.Id));
            coinsStamp = 0;
        }
    
        // Supplies (ItemDef.ShopPrice, e.g. Herblore's vials): the Supplies tab, one section per skill (ShopSkill) in
        // skill order, one card each, bought by the lot (Buy ×10 on the ribbon, ×100 beside it), straight into the
        // bank. Husbandry animals go one at a time (Buy ×1, ×10 beside it). Shop items you wear (Equip, e.g. the combat
        // training sets) aren't supplies: they sit with their skill's gear on the Skills tab (BuildShopGear, TrainingLines).
        sealed class Supply { public ItemDef Item; public BuyCard Card; }
        readonly List<Supply> supplies = new List<Supply>();
        /// <summary>The picked skill's shop gear on the Skills tab (rebuilt with it).</summary>
        readonly List<Supply> gearSupplies = new List<Supply>();
        long gearStamp;
        /// <summary>Each skill's Supplies section, so the tab can open on the skill being trained.</summary>
        readonly Dictionary<string, Section> supplySections = new Dictionary<string, Section>();
        /// <summary>The skill whose Supplies section to scroll to once laid out (null = none).</summary>
        string supplyJump;
        long suppliesStamp;

        /// <summary>The Supplies tab's icon: the first supply's sprite (the shop's when there are none).</summary>
        Texture2D SupplyIcon()
        {
            foreach (var it in game.Content.ItemList) if (it.ShopPrice > 0 && it.Equip == null) return Art.Item(it.Id);
            return Art.Skill("shop");
        }

        /// <summary>Built once into <see cref="supplyBody"/> as stacked section cards (the portrait layout in both
        /// orientations), folded until opened. Kept under a key of its own: "Supplies" holds choices from when they started open.</summary>
        void BuildSupplies()
        {
            supplies.Clear();
            suppliesStamp = 0;
            groupBody = supplyBody;
            foreach (var skill in game.Content.SkillList)
            {
                Section sec = null;
                var animals = new HashSet<string>();
                foreach (var n in skill.Nodes) if (n.Animal && n.Stock != null) animals.Add(n.Stock);
                foreach (var it in game.Content.ItemList)
                {
                    if (it.ShopPrice <= 0 || it.ShopSkill != skill.Id || it.Equip != null) continue;
                    if (sec == null)
                    {
                        sec = MakeSection(skill.Id, "SuppliesOpened", Art.Skill(skill.Id), skill.Name, "Bought here, sent to your bank, used up as you work", false);
                        sec.Body.AddToClassList("shop-supply-grid");
                        supplySections[skill.Id] = sec;
                    }
                    supplies.Add(SupplyOffer(sec, it, animals.Contains(it.Id))); // animals come one at a time
                }
            }
            if (supplies.Count == 0) supplyBody.Add(Ui.Text("Nothing for sale yet.", "dim"));
            groupBody = null;
        }

        /// <summary>A supply's card in <paramref name="sec"/> (<see cref="MakeSupply"/>).</summary>
        Supply SupplyOffer(Section sec, ItemDef item, bool single)
        {
            var sup = MakeSupply(item, single);
            sec.Body.Add(sup.Card.Root);
            return sup;
        }

        /// <summary>A <see cref="BuyCard"/> for an item: ×1 starts picked when <paramref name="single"/>, else ×10.</summary>
        Supply MakeSupply(ItemDef item, bool single)
        {
            var sup = new Supply { Item = item };
            sup.Card = new BuyCard(item.Id, item.Name, single ? 0 : 1, n => BuySupply(item, (int)Math.Min(n, int.MaxValue)),
                () => RefreshSupply(sup), "shop-supply-card");
            RefreshSupply(sup);
            return sup;
        }

        /// <summary>The gear the shop sells for a skill (ItemDef.ShopPrice with Equip: the combat training sets); a skill with
        /// some gets a Skills tab chip.</summary>
        static List<ItemDef> ShopGear(GameContent c, string skillId)
        {
            var list = new List<ItemDef>();
            foreach (var it in c.ItemList) if (it.ShopPrice > 0 && it.Equip != null && it.ShopSkill == skillId) list.Add(it);
            return list;
        }

        /// <summary>Portrait: the picked skill's shop gear, one section, a card per piece, ×1 picked at first.</summary>
        void BuildShopGear()
        {
            gearSupplies.Clear();
            gearStamp = 0;
            Section sec = null;
            foreach (var it in ShopGear(game.Content, skillId))
            {
                if (!HitFor(skillId, it.Name)) continue;
                if (sec == null)
                {
                    sec = MakeSection("TrainingGear", Art.Item(it.Id), "Training gear", "Starter gear, weaker than tier 1", true);
                    sec.Body.AddToClassList("shop-supply-grid");
                }
                gearSupplies.Add(SupplyOffer(sec, it, true));
            }
        }

        /// <summary>Scroll the Supplies tab to <see cref="supplyJump"/>'s section, retried each frame until laid out.</summary>
        void ApplySupplyJump()
        {
            Section sec;
            if (supplyJump == null || view != ShopView.Supplies) return;
            if (!supplySections.TryGetValue(supplyJump, out sec)) { supplyJump = null; return; }
            if (sec.Root.ClassListContains("open") && !(sec.Body.layout.height > 0)) return; // just opened: not laid out yet
            if (supplyScroll.ScrollToChild(sec.Root)) supplyJump = null;
        }

        void RefreshSupplies() { RefreshSupplyOffers(supplies, ref suppliesStamp); }

        /// <summary>Bank counts and Buy states of supply cards, when coins or the counts changed.</summary>
        void RefreshSupplyOffers(List<Supply> list, ref long stamp)
        {
            if (list.Count == 0) return;
            var s = new Stamp().Add(game.State.Coins);
            foreach (var sup in list) s = s.Add(game.State.Bank.Count(sup.Item.Id));
            if (!s.Changed(ref stamp)) return;
            foreach (var sup in list) RefreshSupply(sup);
        }

        void RefreshSupply(Supply sup)
        {
            long n = sup.Card.Amount;
            string why = n > 0 ? game.CanBuySupply(sup.Item.Id, (int)Math.Min(n, int.MaxValue)) : null;
            sup.Card.Set(sup.Item.ShopPrice, game.State.Bank.Count(sup.Item.Id), why);
        }

        void BuySupply(ItemDef item, int count)
        {
            string why;
            if (!game.BuySupply(item.Id, count, out why)) { toasts.Show(why, "toast-danger"); return; }
            toasts.Show("Bought " + count + " × " + item.Name, "toast-info", null, Art.Item(item.Id));
            suppliesStamp = 0;
            gearStamp = 0;
            coinsStamp = 0;
        }
    }
}
