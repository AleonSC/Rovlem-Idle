using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    // The per-skill cards under the upgrades: overtime, outfit and gloves.
    public sealed partial class ShopPanel : Panel, IGainLane
    {
        void BuildOvertime()
        {
            overtimeCard = null;
            overtimeSection = null;
            UpgradeDef firstWorker = null;
            foreach (var u in game.Content.UpgradesForSkill(skillId))
                if (u.Kind == UpgradeKind.Worker) { firstWorker = u; break; }
            if (firstWorker == null) return;

            var skill = game.Content.Skill(skillId);
            overtimeSection = MakeSection("Overtime", Art.Upgrade(firstWorker), "Overtime", "Pay your workers to go faster", false);
            overtimeSection.Root.AddToClassList("overtime-card");
            overtimeCard = Ui.Div("overtime-row");
            var col = Ui.Div("overtime-col");
            col.Add(Ui.Text("Hired workers work +" + Format.Percent(GameRules.OvertimeWorkerBonus) + " faster. Only runs down while you train "
                + skill.Name + (game.ForemanUpgrade(skillId) != null ? " (at " + Format.Percent(GameRules.ForemanRate) + " while only your " + skill.ForemanWord + " works)" : "")
                + ", offline too. Book up to " + (int)(GameRules.OvertimeMaxSeconds / 3600) + "h.", "dim", "small"));
            overtimeLeft = Ui.Text("", "small", "overtime-left");
            col.Add(overtimeLeft);
            overtimeBar = new Bar("overtime-bar");
            col.Add(overtimeBar);
            overtimeCard.Add(col);
            overtimeBuy = Ui.Btn("", BuyOvertime, "shop-detail-buy");
            overtimeWrap = Ui.Div("buy-wrap");
            overtimeWrap.Add(overtimeBuy);
            overtimeCard.Add(overtimeWrap);
            overtimeSection.Body.Add(overtimeCard);
        }

        // ---------------- Skilling outfit ----------------
        // One item that fills head, body and legs and adds XP in this skill (Outfits.cs). Bought into the bank only:
        // the player equips it (into this skill's gear set) from the bank or the Gear window.

        void BuildOutfit()
        {
            outfitCard = null;
            outfitSection = null;
            outfitItem = Outfits.For(game.Content, skillId);
            if (outfitItem == null) return;
            var it = outfitItem;
            var skill = game.Content.Skill(skillId);
            outfitSection = MakeSection("Outfit", Art.Item(it.Id), it.Name, "+" + Format.Percent(it.Outfit.XpBonus) + " " + skill.Name + " XP while worn", false);
            outfitSection.Root.AddToClassList("overtime-card");
            HoverCard.Attach(outfitSection.Title, WikiKind.Item, it.Id);
            outfitCard = Ui.Div("overtime-row");
            var col = Ui.Div("overtime-col");
            col.Add(Ui.Text("+" + Format.Percent(it.Outfit.XpBonus) + " " + skill.Name + " XP while worn. One item that fills your head, body and legs; "
                + "taking any of them off sends the whole outfit back to the bank. Wear it in your " + skill.Name + " gear set and it goes on whenever you train it.", "dim", "small"));
            outfitOwned = Ui.Text("", "small", "overtime-left");
            col.Add(outfitOwned);
            outfitCard.Add(col);
            outfitBuy = Ui.Btn("", BuyOutfit, "shop-detail-buy");
            outfitWrap = Ui.Div("buy-wrap");
            outfitWrap.Add(outfitBuy);
            outfitCard.Add(outfitWrap);
            outfitSection.Body.Add(outfitCard);
        }

        void RefreshOutfit()
        {
            if (outfitCard == null) return;
            var it = outfitItem;
            bool worn = Gear.Worn(game.State, EquipSlot.Body) == it.Id;
            long owned = game.OutfitsOwned(it.Id);
            outfitSection.Root.EnableInClassList("active", worn);
            Ui.SetText(outfitSection.Progress, worn ? "Wearing" : owned > 0 ? "Owned" : Format.Compact(it.Outfit.Cost) + "g");
            Ui.SetText(outfitOwned, worn ? "Wearing it" : owned > 0 ? "In your bank: equip it from the bank or the Gear window" : "Not owned");
            Ui.SetText(outfitBuy, "Buy  " + Format.Compact(it.Outfit.Cost) + "g");
            string why = game.CanBuyOutfit(it.Id);
            bool can = why == null && owned == 0;
            outfitBuy.SetEnabled(why == null);
            outfitBuy.EnableInClassList("btn-primary", can);
            outfitBuy.EnableInClassList("btn-secondary", !can);
            HoverCard.Hint(outfitWrap, why);
        }

        void BuyOutfit()
        {
            string why;
            if (!game.BuyOutfit(outfitItem.Id, out why)) { toasts.Show(why, "toast-danger"); return; }
            toasts.Show(outfitItem.Name + " bought: it's in your bank. Equip it in your " + game.Content.Skill(outfitItem.Outfit.SkillId).Name + " gear set", "toast-level", null, Art.Item(outfitItem.Id));
            coinsStamp = 0;
        }

        // ---------------- Skill gloves ----------------
        // Sold at level 99 in the skill: a pair for the gloves slot of this skill's gear set with a perk of its own.

        void BuildGloves()
        {
            glovesCard = null;
            glovesSection = null;
            glovesItem = Gloves.For(game.Content, skillId);
            if (glovesItem == null) return;
            var it = glovesItem;
            var skill = game.Content.Skill(skillId);
            bool locked = game.State.Level(skillId) < Gloves.Level;
            glovesSection = MakeSection("Gloves", Art.Item(it.Id), it.Name, Gloves.Describe(it.Glove) + " while worn", false);
            glovesSection.Root.AddToClassList("overtime-card");
            glovesSection.Root.AddToClassList("gloves-card");
            glovesSection.Root.EnableInClassList("locked", locked);
            HoverCard.Attach(glovesSection.Title, WikiKind.Item, it.Id);
            glovesCard = Ui.Div("overtime-row");
            var art = Ui.Div("gloves-art");
            var icon = ItemIcon.Make(it, it.Id, "icon-large");
            icon.AddToClassList("outfit-icon");
            art.Add(icon);
            art.Add(Ui.LevelBadge(Gloves.Level));
            glovesCard.Add(art);
            var col = Ui.Div("overtime-col");
            col.Add(Ui.Text(Gloves.Describe(it.Glove) + " while worn. Wear them in your " + skill.Name + " gear set and they go on whenever you train it.", "dim", "small"));
            glovesOwned = Ui.Text("", "small", "overtime-left");
            col.Add(glovesOwned);
            glovesCard.Add(col);
            glovesBuy = Ui.Btn("", BuyGloves, "shop-detail-buy");
            glovesWrap = Ui.Div("buy-wrap");
            glovesWrap.Add(glovesBuy);
            glovesCard.Add(glovesWrap);
            glovesSection.Body.Add(glovesCard);
        }

        void RefreshGloves()
        {
            if (glovesCard == null) return;
            var it = glovesItem;
            bool worn = Gear.Worn(game.State, EquipSlot.Gloves) == it.Id;
            long owned = game.GlovesOwned(it.Id);
            bool locked = game.State.Level(skillId) < Gloves.Level;
            glovesSection.Root.EnableInClassList("active", worn);
            Ui.SetText(glovesSection.Progress, worn ? "Wearing" : owned > 0 ? "Owned" : locked ? "Lv " + Gloves.Level : Format.Compact(it.Glove.Cost) + "g");
            Ui.SetText(glovesOwned, worn ? "Wearing them" : owned > 0 ? "In your bank: equip them from the bank or the Gear window"
                : locked ? "Unlocks at level " + Gloves.Level + " " + game.Content.Skill(skillId).Name : "Not owned");
            Ui.SetText(glovesBuy, "Buy  " + Format.Compact(it.Glove.Cost) + "g");
            string why = game.CanBuyGloves(it.Id);
            bool can = why == null && owned == 0;
            glovesBuy.SetEnabled(why == null);
            glovesBuy.EnableInClassList("btn-primary", can);
            glovesBuy.EnableInClassList("btn-secondary", !can);
            HoverCard.Hint(glovesWrap, why);
        }

        void BuyGloves()
        {
            string why;
            if (!game.BuyGloves(glovesItem.Id, out why)) { toasts.Show(why, "toast-danger"); return; }
            toasts.Show(glovesItem.Name + " bought: they're in your bank. Equip them in your " + game.Content.Skill(glovesItem.Glove.SkillId).Name + " gear set", "toast-level", null, Art.Item(glovesItem.Id));
            coinsStamp = 0;
        }

        float nextCoinRefresh;

        void RefreshOvertime()
        {
            if (overtimeCard == null) return;
            double left = game.State.OvertimeLeft(skillId);
            var b = game.Boosts(skillId);
            overtimeSection.Root.EnableInClassList("active", b.Overtime);
            Ui.SetText(overtimeSection.Progress, left > 0 ? Format.Duration(left) + " left" : "Not booked");
            Ui.SetText(overtimeLeft, b.Hired == 0 ? "Hire a worker to offer overtime"
                : left <= 0 ? "Not booked"
                : Format.Duration(left) + " left  ·  " + b.Hired + (b.Hired == 1 ? " worker" : " workers") + " on overtime");
            overtimeBar.Set(left / GameRules.OvertimeMaxSeconds);
            long cost = game.OvertimeCost(skillId);
            Ui.SetText(overtimeBuy, cost <= 0 ? "+1h" : "+1h  " + Format.Compact(cost) + "g");
            string why = game.CanBuyOvertime(skillId);
            bool can = why == null;
            overtimeBuy.SetEnabled(can);
            overtimeBuy.EnableInClassList("btn-primary", can);
            overtimeBuy.EnableInClassList("btn-secondary", !can);
            HoverCard.Hint(overtimeWrap, why);
        }

        void BuyOvertime()
        {
            string why;
            if (!game.BuyOvertime(skillId, out why)) { toasts.Show(why, "toast-danger"); return; }
            toasts.Show("Overtime booked: " + Format.Duration(game.State.OvertimeLeft(skillId)) + "  " + game.Content.Skill(skillId).Name
                + " ×" + game.Boosts(skillId).SpeedMultiplier.ToString("0.##"), "toast-level", null, Art.Skill(skillId));
        }
    }
}
