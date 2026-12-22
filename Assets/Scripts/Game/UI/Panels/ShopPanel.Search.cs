using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    // The shop's search box (top right of the header; under it in portrait): one box for all four tabs. It narrows the
    // tab on show to what matches by name (a skill's or a cosmetic kind's name shows all of its goods), dims the tabs
    // with no match, and when this tab has none says which tabs do. Cleared each time the shop opens.
    public sealed partial class ShopPanel : Panel
    {
        VisualElement searchBox, searchRight, searchUnder;
        TextField search;
        Label searchNote;
        /// <summary>What the box holds, trimmed and without '&lt;' '&gt;' (it is shown in the note). "" = no search.</summary>
        string query = "";

        /// <summary><paramref name="right"/>: the header's right slot (landscape); <paramref name="under"/>: the column
        /// under the header row (portrait, where the row is full).</summary>
        void BuildSearch(VisualElement right, VisualElement under)
        {
            searchRight = right;
            searchUnder = under;
            searchBox = Ui.Div("bank-search", "shop-search");
            search = new TextField { value = "" };
            search.AddToClassList("bank-search-input");
            search.textEdition.placeholder = "Search the shop…";
            search.textEdition.hidePlaceholderOnFocus = true;
            searchBox.Add(search);
            var glass = Art.Sprite(Art.Skill("magnifier"), 0, "Search", "bank-search-icon");
            glass.pickingMode = PickingMode.Ignore;
            searchBox.Add(glass);
            searchNote = Ui.Text("", "dim", "shop-search-note");
            Ui.Show(searchNote, false);
            PlaceSearch();
        }

        void PlaceSearch() { (portrait ? searchUnder : searchRight).Add(searchBox); }

        void ClearSearch()
        {
            search.value = "";
            PollSearch();
        }

        /// <summary>Reads the box each frame; a change filters every tab.</summary>
        void PollSearch()
        {
            string q = Format.PlayerText(search.value ?? "").Trim();
            if (q == query) return;
            query = q;
            sellDirty = true;
            bool on = q.Length > 0;
            // Folded sections open while searching, so a match is never hidden in one (USS).
            suppliesView.EnableInClassList("searching", on);
            upgradesView.EnableInClassList("searching", on);
            cosmeticsView.EnableInClassList("searching", on);
            FilterSupplies();
            FilterCosmetics();
            FilterSkills();
            newCheck.Reset(); // the tabs and the note this frame
        }

        /// <summary>Whether any of the names holds the search text (always, without a search).</summary>
        bool Hit(string a, string b = null)
        {
            return query.Length == 0 || a.IndexOf(query, StringComparison.OrdinalIgnoreCase) >= 0
                || (b != null && b.IndexOf(query, StringComparison.OrdinalIgnoreCase) >= 0);
        }

        /// <summary><see cref="Hit"/> for something the Skills tab sells for a skill.</summary>
        bool HitFor(string sid, string name) { return Hit(name, game.Content.Skill(sid).Name); }

        /// <summary>Whether a supply's card matches (its name or its skill's).</summary>
        bool SupplyHit(ItemDef it) { return HitFor(it.ShopSkill, it.Name); }

        void FilterSupplies()
        {
            var shown = new HashSet<string>();
            foreach (var sup in supplies)
            {
                bool hit = SupplyHit(sup.Item);
                Ui.Show(sup.Card.Root, hit);
                if (hit) shown.Add(sup.Item.ShopSkill);
            }
            foreach (var kv in supplySections) Ui.Show(kv.Value.Root, shown.Contains(kv.Key));
        }

        /// <summary>Hides the chips of skills with no match, and picks the first match when the picked skill has none.
        /// The boxes themselves are filtered as they're built (<see cref="BuildUpgrades"/>).</summary>
        void FilterSkills()
        {
            string first = null;
            bool pickedHit = false;
            foreach (var c in skillChips.Children())
            {
                var sid = (string)c.userData;
                bool hit = SkillHit(sid);
                Ui.Show(c, hit);
                if (!hit) continue;
                if (first == null) first = sid;
                if (sid == skillId) pickedHit = true;
            }
            if (!pickedHit && first != null) SelectSkill(first);
        }

        /// <summary>Whether the Skills tab sells anything for the skill that matches.</summary>
        bool SkillHit(string sid)
        {
            var c = game.Content;
            if (Hit(c.Skill(sid).Name)) return true;
            foreach (var u in c.UpgradesForSkill(sid)) if (Hit(u.Name)) return true;
            foreach (var it in HeldTools.For(c, sid)) if (Hit(it.Name)) return true;
            var worn = Outfits.For(c, sid);
            if (worn != null && Hit(worn.Name)) return true;
            worn = Gloves.For(c, sid);
            if (worn != null && Hit(worn.Name)) return true;
            foreach (var it in c.ItemList)
                if (it.ShopPrice > 0 && it.Equip != null && it.ShopSkill == sid && Hit(it.Name)) return true;
            return false;
        }

        bool TabHit(ShopView v)
        {
            switch (v)
            {
                case ShopView.Supplies:
                    foreach (var sup in supplies) if (SupplyHit(sup.Item)) return true;
                    return false;
                case ShopView.Upgrades:
                    foreach (var sid in shopSkills) if (SkillHit(sid)) return true;
                    return false;
                case ShopView.Cosmetics:
                    foreach (var o in cosmeticOffers) if (CosmeticHit(o.Def)) return true;
                    return false;
                default:
                    foreach (var stack in game.State.Bank.Items)
                    {
                        var item = game.Content.Item(stack.ItemId);
                        if (Sellable(item, stack.Count) && Hit(item.Name)) return true;
                    }
                    return false;
            }
        }

        /// <summary>Dims the tabs with no match and writes the note when the tab on show has none.</summary>
        void RefreshSearchNote()
        {
            bool on = query.Length > 0;
            var found = new List<string>();
            bool here = true;
            foreach (var t in tabButtons)
            {
                bool hit = !on || TabHit(t.Key);
                t.Value.EnableInClassList("no-match", !hit);
                if (t.Key == view) here = hit;
                else if (on && hit) found.Add(TabName(t.Key));
            }
            Ui.Show(searchNote, !here);
            if (here) return;
            Ui.SetText(searchNote, "Nothing in " + TabName(view) + " matches \"" + query + "\"."
                + (found.Count > 0 ? " Found in " + string.Join(", ", found.ToArray()) + "." : ""));
        }

        static string TabName(ShopView v)
        {
            return v == ShopView.Upgrades ? "Skills" : v == ShopView.Sell ? "Sell items" : v.ToString();
        }
    }
}
