using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    // The Supplies tab (ItemDef.ShopPrice, Core Supplies.cs: food, vials, compost, training ammo, animals): all of them on the
    // shelves at once, food and craft goods first, then the animals; a chip per skill shows only its own. Bought by the
    // amount, straight into the bank: ×10 picked at first, animals one at a time. Shop items you wear (the combat training
    // sets) aren't supplies: they stand with their skill's gear on the Skills tab, and use the same card.
    public sealed partial class ShopPanel : Panel
    {
        readonly List<ItemDef> supplyItems = new List<ItemDef>();
        VisualElement supplyChips, supplyAll;
        /// <summary>The skill whose supplies show (null: all).</summary>
        string supplyFilter;

        /// <summary>The tab's icon: the first supply's sprite (the shop's when there are none).</summary>
        Texture2D SupplyIcon()
        {
            foreach (var it in game.Content.ItemList) if (Supplies.Is(it)) return Art.Item(it.Id);
            return Art.Skill("shop");
        }

        void BuildSupplies()
        {
            supplyChips = Ui.Div();
            supplyAll = Chip(null, "All", false, "", () => FilterSupplies(null));
            supplyChips.Add(supplyAll);
            foreach (var skill in game.Content.SkillList)
            {
                bool any = false;
                foreach (var it in game.Content.ItemList) if (Supplies.Is(it) && it.ShopSkill == skill.Id) { supplyItems.Add(it); any = true; }
                var sid = skill.Id;
                if (any) supplyChips.Add(Chip(Art.Skill(sid), sid == SkillIds.Hitpoints ? "Food" : skill.Name, false, sid, () => FilterSupplies(sid)));
            }
            Strip(ShopView.Supplies, supplyChips);
            FilterSupplies(null);
            var line = bases[(int)ShopView.Supplies] = Ui.Div("shop-base-line");
            line.Add(Ui.Text("Bought here, sent to your bank", "shop-base-note"));
        }

        void FilterSupplies(string skill)
        {
            supplyFilter = skill;
            Ui.MarkSelected(supplyChips, skill ?? "");
            if (view == ShopView.Supplies) Restock(true);
        }

        /// <summary>The Husbandry level and rank open its animals.</summary>
        Stamp SupplySig(Stamp sig)
        {
            sig = sig.Add(supplyFilter ?? "");
            foreach (var it in supplyItems)
            {
                var pet = Supplies.Animal(game.Content, it);
                if (pet != null) sig = sig.Add(Ranks.NodeOpen(game.Content, game.State, pet));
            }
            return sig;
        }

        List<Bay> SupplyBays()
        {
            var food = new Bay("FOOD");
            var craft = new Bay("CRAFT AND TRAINING");
            var animals = new Bay("ANIMALS");
            foreach (var it in supplyItems)
            {
                if (supplyFilter != null && it.ShopSkill != supplyFilter || !SupplyHit(it)) continue;
                var pet = Supplies.Animal(game.Content, it);
                (pet != null ? animals : it.Heal > 0 ? food : craft).Goods.Add(SupplyGood(it, pet));
            }
            return new List<Bay> { food, craft, animals };
        }

        Good SupplyGood(ItemDef it, NodeDef pet)
        {
            var g = new Good
            {
                Key = it.Id, Name = it.Name, Status = Format.Compact(it.ShopPrice), Title = it.Name, Text = Supplies.Describe(game.Content, it), Story = it.Description,
                Kicker = it.Heal > 0 ? "FOOD" : game.Content.Skill(it.ShopSkill).Name.ToUpperInvariant(), Picture = Art.Item(it.Id), Wiki = WikiKind.Item, WikiId = it.Id,
                Can = () => game.State.Coins >= it.ShopPrice, Lots = it, Single = pet != null, Middle = LotFacts(it),
            };
            // An animal can be bought ahead of time, but not put in a pen.
            g.Early = pet != null ? game.NodeLockReason(pet) : null;
            if (g.Early != null) g.Status = game.State.Level(pet.SkillId) < pet.LevelRequired ? "Level " + pet.LevelRequired : "Locked";
            return g;
        }

        // ---------------- The card's amounts ----------------

        /// <summary>"EACH 150 | YOU HAVE 2" on the card of something sold by the amount.</summary>
        Action<VisualElement> LotFacts(ItemDef it)
        {
            return card =>
            {
                var facts = Facts();
                Ui.SetText(Fact(facts, "EACH", Art.Item(ItemIds.Coins)), Format.Whole(it.ShopPrice));
                lotsHave = Fact(facts, "YOU HAVE", Art.Skill("bank"));
                card.Add(facts);
            };
        }

        /// <summary>The amounts (×1 to ×500, Custom) and Buy, on the card of something sold by the amount.</summary>
        void MakeLots(Good g)
        {
            lots = BuyCard.Bare(g.Single ? 0 : 1, n => BuySupply(g.Lots, (int)Math.Min(n, int.MaxValue)), RefreshLots, "shop-card-lots");
            pickBody.Add(lots.Root);
            RefreshLots();
        }

        void RefreshLots()
        {
            if (lots == null || picked == null || picked.Lots == null) return;
            var it = picked.Lots;
            long n = lots.Amount, bank = game.State.Bank.Count(it.Id), cost = it.ShopPrice * n;
            Ui.SetText(lotsHave, Format.Whole(bank));
            lots.Set(it.ShopPrice, bank, n > 0 ? game.CanBuySupply(it.Id, (int)Math.Min(n, int.MaxValue)) : null,
                n > 0 ? "BUY " + Format.Whole(n) + " - " + (cost < 100000 ? Format.Whole(cost) : Format.Compact(cost)) + "g" : "BUY");
        }

        void BuySupply(ItemDef item, int count)
        {
            string why;
            if (!game.BuySupply(item.Id, count, out why)) { toasts.Show(why, "toast-danger"); return; }
            toasts.Show("Bought " + count + " × " + item.Name, "toast-info", null, Art.Item(item.Id));
            coinCheck.Reset();
        }
    }
}
