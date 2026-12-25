using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    // The shop's search box (top right of the header; upright, a magnifier there opens it under the header): one box for all tabs. The shelves hold
    // only what matches by name (a skill's or a cosmetic kind's name shows all of its goods), the tabs with no match dim,
    // and when this tab has none a note says which tabs do. Cleared each time the shop opens.
    public sealed partial class ShopPanel : Panel
    {
        VisualElement searchBox, searchRight, searchUnder;
        /// <summary>Upright: the magnifier in the header that shows and hides the box.</summary>
        Button searchToggle;
        bool searchOpen;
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
            searchToggle = Ui.IconBtn(Art.Skill("magnifier"), ToggleSearch, "Search the shop", "shop-search-toggle");
            right.Add(searchToggle);
            PlaceSearch();
        }

        void PlaceSearch()
        {
            (portrait ? searchUnder : searchRight).Add(searchBox);
            Ui.Show(searchToggle, portrait);
            Ui.Show(searchBox, !portrait || searchOpen);
            searchToggle.EnableInClassList("selected", searchOpen);
        }

        /// <summary>Opens the box ready to type in, or closes and empties it.</summary>
        void ToggleSearch()
        {
            searchOpen = !searchOpen;
            PlaceSearch();
            if (searchOpen) search.Focus();
            else ClearSearch();
        }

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
            FilterChips();
            LayPage();
            shelfScroll.ScrollToStart();
            Restock();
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

        /// <summary>Whether a supply matches (its name or its skill's).</summary>
        bool SupplyHit(ItemDef it) { return HitFor(it.ShopSkill, it.Name); }

        /// <summary>Hides the chips with no match, and picks the first with one when the picked one has none. A search starts from
        /// all supplies, whichever chip was picked; on the Skills tab it looks through every skill (<see cref="PageBays"/>).</summary>
        void FilterChips()
        {
            var s = FirstHit<CosmeticSlot>(slotChips, slot, x => OnSale(x).Exists(CosmeticHit));
            if (s != slot) SelectSlot(s);
            FirstHit<string>(supplyChips, "", x => x.Length == 0 || supplyItems.Exists(it => it.ShopSkill == x && SupplyHit(it)));
            if (query.Length > 0 && supplyFilter != null) FilterSupplies(null);
        }

        /// <summary>Shows only the chips whose value matches. Returns the picked value if it does, else the first that does (the
        /// picked one again when none do).</summary>
        static T FirstHit<T>(VisualElement chips, T on, Func<T, bool> hit)
        {
            bool found = false, keep = false;
            T first = on;
            foreach (var c in chips.Children())
            {
                var value = (T)c.userData;
                bool shown = hit(value);
                Ui.Show(c, shown);
                if (!shown) continue;
                if (!found) { found = true; first = value; }
                if (Equals(value, on)) keep = true;
            }
            return keep ? on : first;
        }

        /// <summary>Whether the Skills tab sells anything for the skill that matches.</summary>
        bool SkillHit(string sid)
        {
            var c = game.Content;
            if (Hit(c.Skill(sid).Name)) return true;
            var rank = Ranks.Next(c, game.State, sid);
            if (rank != null && Hit(rank.Title, rank.Name)) return true;
            foreach (var u in c.UpgradesForSkill(sid)) if (Hit(u.Name)) return true;
            foreach (var it in HeldTools.For(c, sid)) if (Hit(it.Name)) return true;
            var worn = Outfits.For(c, sid);
            if (worn != null && Hit(worn.Name)) return true;
            worn = Gloves.For(c, sid);
            if (worn != null && Hit(worn.Name)) return true;
            foreach (var it in ShopGear(c, sid)) if (Hit(it.Name)) return true;
            return false;
        }

        bool TabHit(ShopView v)
        {
            switch (v)
            {
                case ShopView.Supplies:
                    return supplyItems.Exists(SupplyHit);
                case ShopView.Upgrades:
                    return shopSkills.Exists(SkillHit);
                case ShopView.Cosmetics:
                    return slots.Exists(s => OnSale(s).Exists(CosmeticHit));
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
            bool none = !on && view == ShopView.Upgrades && skillPage == SkillPage.Ready && news.Total == 0;
            Ui.Show(searchNote, !here || none);
            if (none) Ui.SetText(searchNote, "Nothing new to buy right now. All skills has everything the shop sells.");
            if (here) return;
            Ui.SetText(searchNote, "Nothing in " + TabName(view) + " matches \"" + query + "\"."
                + (found.Count > 0 ? " Found in " + string.Join(", ", found.ToArray()) + "." : ""));
        }
    }
}
