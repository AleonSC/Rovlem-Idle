using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    public sealed partial class ShopPanel : Panel
    {
        // ---------------- Held tools (Cartography's spyglass) ----------------
        // One box in the Gear column, laid out like the Tools tier box: a head ("Spyglass", "2 / 5 bought"), the tier to
        // buy next as an offer card with its bars, then a strip of every tier (check = bought, WORN tag = in the gear
        // set's weapon slot, gold = next). The box rebuilds with the upgrades (RefreshUpgrades' signature holds what
        // you own and wear); coins and bars only refresh the Buy state.

        Offer heldOffer;
        ItemDef heldNext;
        Label heldBars;
        long heldStamp;

        /// <summary>Folded into RefreshUpgrades' rebuild signature: which tiers you own, and which one the set holds.</summary>
        Stamp HeldToolSig(Stamp sig)
        {
            foreach (var it in HeldTools.For(game.Content, skillId)) sig = sig.Add(game.OwnedCount(it.Id));
            return sig.Add(game.GearSetItem(skillId, HeldTools.Slot) ?? "");
        }

        void BuildHeldTool()
        {
            heldOffer = null;
            heldNext = null;
            heldStamp = 0;
            var list = HeldTools.For(game.Content, skillId);
            if (!list.Exists(it => HitFor(skillId, it.Name))) return; // none, or none the search matches
            var skill = game.Content.Skill(skillId);
            string worn = game.GearSetItem(skillId, HeldTools.Slot);
            int owned = 0;
            foreach (var it in list)
            {
                if (game.OwnedCount(it.Id) > 0) owned++;
                else if (heldNext == null) heldNext = it;
            }
            bool all = heldNext == null;
            var cur = all ? list[list.Count - 1] : heldNext;
            string kind = cur.Name.Substring(cur.Name.IndexOf(' ') + 1); // "Spyglass"
            bool locked = game.State.Level(skillId) < cur.Equip.Level;
            var sec = MakeSection("HeldTool", Art.Item(cur.Id), kind, "Worn in the weapon slot of your " + skill.Name + " gear set", true);
            HoverCard.Attach(sec.Title, WikiKind.Item, cur.Id);
            Ui.SetText(sec.Progress, owned + " / " + list.Count + " bought");
            var art = OfferArt(Art.Item(cur.Id), cur.Name, WikiKind.Item, cur.Id);
            if (!all) art.Add(Ui.LevelBadge(cur.Equip.Level));
            heldOffer = MakeOffer(sec, art, cur.Name, HeldTools.Describe(game.Content, cur.HeldTool), null, BuyHeldTool);
            var root = heldOffer.Root;
            root.AddToClassList("shop-tier-box");
            root.EnableInClassList("locked", locked && !all);
            root.EnableInClassList("owned", all);
            var head = Ui.Div("shop-tier-head");
            head.Add(Ui.Text(kind, "shop-tier-title"));
            head.Add(Ui.Text(owned + " / " + list.Count + " bought", "shop-tier-count"));
            root.Insert(0, head);
            var name = FindByClass(root, "shop-tile-name");
            if (name != null) name.parent.Insert(name.parent.IndexOf(name), Ui.Text(all ? "ALL BOUGHT" : "NEXT", "shop-tier-kicker"));
            if (name != null) HoverCard.Hint(name, "Only the spyglass you wear counts, so each tier holds its whole bonus. Buying one that beats "
                + "what your " + skill.Name + " gear set holds puts it straight in.");
            heldBars = null;
            if (!all)
            {
                // The bars it costs, at the left of the bottom row (where an upgrade's materials go).
                var mats = Ui.Div("upgrade-mats", "shop-tile-mats");
                var row = Ui.Div("row", "upgrade-mat", "shop-tile-mat-row");
                string bar = "bar_" + cur.HeldTool.Material;
                row.Add(HoverCard.Attach(Art.Sprite(Art.Item(bar), 0, game.Content.ItemName(bar), "shop-mat-icon"), WikiKind.Item, bar));
                heldBars = Ui.Text("", "shop-tile-mat");
                row.Add(heldBars);
                row.Add(Ui.Text(Format.Plural(game.Content.ItemName(bar), cur.HeldTool.Bars), "shop-tile-mat-name"));
                mats.Add(row);
                root.Insert(root.IndexOf(heldOffer.Status), mats);
            }

            var strip = Ui.Div("shop-tier-strip");
            for (int i = 0; i < list.Count; i++)
            {
                var it = list[i];
                if (i > 0) strip.Add(Ui.Div("shop-tier-line"));
                bool has = game.OwnedCount(it.Id) > 0;
                bool on = it.Id == worn;
                var pip = Ui.Div("shop-tier-pip");
                pip.EnableInClassList("owned", has);
                pip.EnableInClassList("next", !all && it == heldNext);
                pip.EnableInClassList("locked", !has && it != heldNext);
                var well = Ui.Div("shop-well", "shop-tier-well");
                well.Add(HoverCard.Attach(Art.Sprite(Art.Item(it.Id), 0, it.Name, "shop-tier-icon"), WikiKind.Item, it.Id));
                if (has) well.Add(Art.Sprite(Art.Load("Ui", "icon_success"), 0, "Bought", "shop-tier-check"));
                pip.Add(well);
                var m = it.HeldTool.Material;
                pip.Add(Ui.Text(char.ToUpperInvariant(m[0]) + m.Substring(1), "shop-tier-label"));
                if (on) pip.Add(Banner.Tag("WORN", "small", "shop-tier-worn"));
                strip.Add(pip);
            }
            root.Add(strip);
        }

        /// <summary>The first element under <paramref name="root"/> (two levels down) with the class, or null.</summary>
        static VisualElement FindByClass(VisualElement root, string cls)
        {
            foreach (var a in root.Children())
            {
                if (a.ClassListContains(cls)) return a;
                foreach (var b in a.Children()) if (b.ClassListContains(cls)) return b;
            }
            return null;
        }

        void RefreshHeldTool()
        {
            if (heldOffer == null) return;
            if (heldNext == null) { SetOffer(heldOffer, "", "ALL BOUGHT", null); return; }
            var t = heldNext.HeldTool;
            string bar = "bar_" + t.Material;
            long have = game.State.Bank.Count(bar);
            if (!new Stamp().Add(game.State.Coins).Add(System.Math.Min(have, t.Bars)).Add(game.State.Level(skillId)).Changed(ref heldStamp)) return;
            if (heldBars != null)
            {
                Ui.SetText(heldBars, Format.Compact(System.Math.Min(have, t.Bars)) + " / " + Format.Whole(t.Bars));
                heldBars.EnableInClassList("good-text", have >= t.Bars);
                heldBars.EnableInClassList("danger-text", have < t.Bars);
            }
            bool locked = game.State.Level(skillId) < heldNext.Equip.Level;
            bool can = game.CanBuyHeldToolNow(heldNext.Id);
            SetOffer(heldOffer, "BUY " + Format.Compact(t.Cost) + "g", locked ? "Needs " + game.Content.Skill(skillId).Name + " " + heldNext.Equip.Level : null,
                can ? null : game.CanBuyHeldTool(heldNext.Id));
            heldOffer.Status.EnableInClassList("locked-status", locked);
            heldOffer.Root.EnableInClassList("can-buy", can);
        }

        void BuyHeldTool()
        {
            if (heldNext == null) return;
            var it = heldNext;
            string why;
            if (!game.BuyHeldTool(it.Id, out why)) { toasts.Show(why, "toast-danger"); return; }
            var skill = game.Content.Skill(it.HeldTool.SkillId);
            bool on = game.GearSetItem(skill.Id, HeldTools.Slot) == it.Id;
            toasts.Show(it.Name + " bought" + (on ? ": it's in your " + skill.Name + " gear set" : ": it's in your bank"), "toast-level", null, Art.Item(it.Id));
            coinsStamp = 0;
            upgradeStamp = 0;
        }
    }
}
