using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    public sealed partial class ShopPanel : Panel
    {
        // ---------------- Overtime, outfit, gloves ----------------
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

        Offer overtime, outfit, gloves;
        /// <summary>What each offer card shows was last built from (whole seconds left, coins, owned, worn, level).</summary>
        long overtimeStamp, outfitStamp, glovesStamp;

        /// <summary>Adds an offer card and its explanation to a section's body.</summary>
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
            bool can = why == null;
            o.Buy.SetEnabled(can);
            o.Buy.EnableInClassList("btn-primary", can);
            o.Buy.EnableInClassList("btn-secondary", !can);
            o.Wrap.EnableInClassList("off", !can); // grey tails while it can't be bought
            HoverCard.Hint(o.Wrap, why); // on the wrapper: a disabled button gets no pointer events
        }

        // Overtime: pay the hired workers for an hour at a time; they work faster until it runs out.
        Bar overtimeBar;

        void BuildOvertime()
        {
            overtime = null;
            overtimeSection = null;
            overtimeStamp = 0;
            UpgradeDef firstWorker = null;
            foreach (var u in game.Content.UpgradesForSkill(skillId))
                if (u.Kind == UpgradeKind.Worker) { firstWorker = u; break; }
            if (firstWorker == null) return;

            var skill = game.Content.Skill(skillId);
            overtimeSection = MakeSection("Overtime", Art.Upgrade(firstWorker), "Overtime", "Pay your workers to go faster", false);
            overtime = MakeOffer(overtimeSection, OfferArt(Art.Upgrade(firstWorker), "Overtime", WikiKind.Upgrade, null),
                "Overtime", "Workers +" + Format.Percent(GameRules.OvertimeWorkerBonus) + " faster",
                "Hired workers work +" + Format.Percent(GameRules.OvertimeWorkerBonus) + " faster. Only runs down while you train "
                + skill.Name + (game.ForemanUpgrade(skillId) != null ? " (at " + Format.Percent(GameRules.ForemanRate) + " while only your " + skill.ForemanWord + " works)" : "")
                + ", offline too. Book up to " + (int)(GameRules.OvertimeMaxSeconds / 3600) + "h.",
                BuyOvertime);
            overtimeBar = new Bar("overtime-bar");
            overtime.Root.Insert(overtime.Root.IndexOf(overtime.State) + 1, overtimeBar);
        }

        void RefreshOvertime()
        {
            if (overtime == null) return;
            double left = game.State.OvertimeLeft(skillId);
            overtimeBar.Set(left / GameRules.OvertimeMaxSeconds);
            if (!new Stamp().Add((long)Math.Ceiling(left)).Add(game.State.Coins).Add((long)game.StatVersion).Changed(ref overtimeStamp)) return;
            var b = game.Boosts(skillId);
            overtimeSection.Root.EnableInClassList("active", b.Overtime);
            overtime.Root.EnableInClassList("active", b.Overtime);
            Ui.SetText(overtimeSection.Progress, left > 0 ? Format.Duration(left) + " left" : "Not booked");
            Ui.SetText(overtime.State, b.Hired == 0 ? "Hire a worker to offer overtime"
                : left <= 0 ? "Not booked"
                : Format.Duration(left) + " left  ·  " + b.Hired + (b.Hired == 1 ? " worker" : " workers"));
            long cost = game.OvertimeCost(skillId);
            bool can = game.CanBuyOvertimeNow(skillId);
            SetOffer(overtime, cost <= 0 ? "+1H" : "+1H · " + Format.Compact(cost) + "g", null, can ? null : game.CanBuyOvertime(skillId));
            overtime.Root.EnableInClassList("can-buy", can);
        }

        // Skilling outfit: one item that fills head, body and legs and adds XP in this skill (Outfits.cs). Bought into
        // the bank only: the player equips it (into this skill's gear set) from the bank or the Gear window.

        void BuildOutfit()
        {
            outfit = null;
            outfitSection = null;
            outfitStamp = 0;
            outfitItem = Outfits.For(game.Content, skillId);
            if (outfitItem == null) return;
            var it = outfitItem;
            var skill = game.Content.Skill(skillId);
            string effect = "+" + Format.Percent(it.Outfit.XpBonus) + " " + skill.Name + " XP while worn";
            outfitSection = MakeSection("Outfit", Art.Item(it.Id), it.Name, effect, false);
            HoverCard.Attach(outfitSection.Title, WikiKind.Item, it.Id);
            outfit = MakeOffer(outfitSection, OfferArt(Art.Item(it.Id), it.Name, WikiKind.Item, it.Id), it.Name, effect,
                "One item that fills your head, body and legs; taking any of them off sends the whole outfit back to the bank. "
                + "Wear it in your " + skill.Name + " gear set and it goes on whenever you train it.",
                BuyOutfit);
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
            if (glovesItem == null) return;
            var it = glovesItem;
            var skill = game.Content.Skill(skillId);
            bool locked = game.State.Level(skillId) < Gloves.Level;
            string effect = Gloves.Describe(it.Glove) + " while worn";
            glovesSection = MakeSection("Gloves", Art.Item(it.Id), it.Name, effect, false);
            glovesSection.Root.AddToClassList("gloves-card");
            glovesSection.Root.EnableInClassList("locked", locked);
            HoverCard.Attach(glovesSection.Title, WikiKind.Item, it.Id);
            var art = OfferArt(Art.Item(it.Id), it.Name, WikiKind.Item, it.Id);
            if (locked) art.Add(Ui.LevelBadge(Gloves.Level));
            gloves = MakeOffer(glovesSection, art, it.Name, effect,
                "Wear them in your " + skill.Name + " gear set and they go on whenever you train it.", BuyGloves);
            gloves.Root.EnableInClassList("locked", locked);
        }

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

        void BuyOvertime()
        {
            string why;
            if (!game.BuyOvertime(skillId, out why)) { toasts.Show(why, "toast-danger"); return; }
            toasts.Show("Overtime booked: " + Format.Duration(game.State.OvertimeLeft(skillId)) + "  " + game.Content.Skill(skillId).Name
                + " ×" + game.Boosts(skillId).SpeedMultiplier.ToString("0.##"), "toast-level", null, Art.Skill(skillId));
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
    
        // Supplies (ItemDef.ShopPrice with ShopSkill = this skill, e.g. Herblore's vials): one card each, bought by the
        // lot (Buy ×10 on the ribbon, ×100 beside it), straight into the bank. Husbandry animals go one at a time
        // (Buy ×1, ×10 beside it).
        sealed class Supply { public ItemDef Item; public Offer Offer; public Button Hundred; public int Lot, BigLot; }
        readonly List<Supply> supplies = new List<Supply>();
        long suppliesStamp;

        void BuildSupplies()
        {
            supplies.Clear();
            suppliesStamp = 0;
            Section sec = null;
            var animals = new HashSet<string>();
            var skill = game.Content.Skill(skillId);
            if (skill != null) foreach (var n in skill.Nodes) if (n.Animal && n.Stock != null) animals.Add(n.Stock);
            foreach (var it in game.Content.ItemList)
            {
                if (it.ShopPrice <= 0 || it.ShopSkill != skillId) continue;
                var item = it;
                if (sec == null) sec = MakeSection("Supplies", Art.Item(it.Id), "Supplies", "Bought here, used up as you work", true);
                bool animal = animals.Contains(it.Id);
                var sup = new Supply { Item = item, Lot = animal ? 1 : 10, BigLot = animal ? 10 : 100 };
                sup.Offer = MakeOffer(sec, OfferArt(Art.Item(it.Id), it.Name, WikiKind.Item, it.Id), it.Name, Format.Whole(it.ShopPrice) + "g each",
                    "Goes straight to your bank. Buy as many as you like.", () => BuySupply(item, sup.Lot));
                sup.Hundred = Ui.Btn("×" + sup.BigLot, () => BuySupply(item, sup.BigLot), "btn-ghost", "btn-small", "shop-supply-more");
                sup.Offer.Root.Add(sup.Hundred);
                supplies.Add(sup);
            }
        }

        void RefreshSupplies()
        {
            if (supplies.Count == 0) return;
            var s = new Stamp().Add(game.State.Coins);
            foreach (var sup in supplies) s = s.Add(game.State.Bank.Count(sup.Item.Id));
            if (!s.Changed(ref suppliesStamp)) return;
            foreach (var sup in supplies)
            {
                Ui.SetText(sup.Offer.State, "In your bank: " + Format.Whole(game.State.Bank.Count(sup.Item.Id)));
                string why = game.CanBuySupply(sup.Item.Id, sup.Lot);
                SetOffer(sup.Offer, "BUY ×" + sup.Lot + " · " + Format.Compact((long)sup.Item.ShopPrice * sup.Lot) + "g", null, why);
                sup.Offer.Root.EnableInClassList("can-buy", why == null);
                string why100 = game.CanBuySupply(sup.Item.Id, sup.BigLot);
                sup.Hundred.SetEnabled(why100 == null);
                HoverCard.Hint(sup.Hundred, why100 ?? "Buy " + sup.BigLot + " for " + Format.Compact((long)sup.Item.ShopPrice * sup.BigLot) + "g");
            }
        }

        void BuySupply(ItemDef item, int count)
        {
            string why;
            if (!game.BuySupply(item.Id, count, out why)) { toasts.Show(why, "toast-danger"); return; }
            toasts.Show("Bought " + count + " × " + item.Name, "toast-info", null, Art.Item(item.Id));
            suppliesStamp = 0;
            coinsStamp = 0;
        }
    }
}
