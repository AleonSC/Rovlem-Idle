using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    // The Skills tab's pages (mockups/shop-phone). Ready to buy: every upgrade and rank flagged NEW, whichever its skill, the skill you're
    // training first and then the cheapest first. All skills: a named wooden drawer per skill with how many of those it holds.
    // Inside a drawer: what the skill has open, then what is still locked. A search shows what matches from every skill.
    // Landscape puts the goods on the cabinet's shelves as every tab does. Upright, a thing is a line (picture, what it does, a
    // price tag that buys it), a tap on the line opens its card as a popup, and the cabinet takes the whole page.
    public sealed partial class ShopPanel : Panel
    {
        enum SkillPage { Ready, All, One }

        SkillPage skillPage = SkillPage.Ready;
        /// <summary>The skill being trained when the shop was opened, if it has goods here: its things come first.</summary>
        string trained;
        VisualElement skillPages, skillHead, skillIcon, drawers;
        Label skillName, skillSpeed, skillNote, readyCount;
        /// <summary>Each skill's drawer and its count.</summary>
        readonly Dictionary<string, KeyValuePair<VisualElement, Label>> drawerOf = new Dictionary<string, KeyValuePair<VisualElement, Label>>();

        bool Searching { get { return query.Length > 0; } }

        /// <summary>The Skills tab upright: lines instead of shelves, and no card under the cabinet.</summary>
        bool Listing { get { return portrait && view == ShopView.Upgrades; } }

        /// <summary>The drawers are on show instead of goods.</summary>
        bool Drawers { get { return view == ShopView.Upgrades && skillPage == SkillPage.All && !Searching; } }

        /// <summary>Goods of many skills side by side: more to a shelf, their full names on two lines (as Supplies).</summary>
        bool Crowded { get { return view == ShopView.Supplies || view == ShopView.Upgrades && (skillPage != SkillPage.One || Searching); } }

        void BuildSkills()
        {
            var strip = strips[(int)ShopView.Upgrades] = Ui.Div("shop-strip", "shop-skill-strip");
            skillPages = Ui.Div("page-toggle");
            readyCount = Ui.Pip(PageTab("Ready to buy", SkillPage.Ready), "page-half-tag");
            readyCount.AddToClassList("gold-tag");
            readyCount.AddToClassList("small");
            PageTab("All skills", SkillPage.All);
            strip.Add(skillPages);
            skillHead = Ui.Div("shop-skill-head");
            skillHead.Add(Ui.IconTextBtn("chevron_left", "All skills", () => OpenPage(SkillPage.All), "btn-ghost", "btn-small", "back-btn"));
            skillIcon = Ui.Div("shop-skill-icon");
            skillHead.Add(skillIcon);
            skillName = Ui.Text("", "shop-skill-name");
            skillHead.Add(skillName);
            skillSpeed = Ui.Text("", "shop-skill-speed");
            skillHead.Add(skillSpeed);
            strip.Add(skillHead);

            var foot = bases[(int)ShopView.Upgrades] = Ui.Div("shop-base-skills");
            skillFacts = Ui.Div("shop-base-facts");
            foot.Add(skillFacts);
            skillNote = Ui.Text("", "shop-base-note");
            foot.Add(skillNote);

            drawers = Ui.Div("shop-drawers");
            shelfScroll.Add(drawers);
            BuildDrawers("GATHERING", SkillKind.Gathering);
            BuildDrawers("MAKING", SkillKind.Processing);
            BuildDrawers("COMBAT", SkillKind.Combat);
        }

        Button PageTab(string label, SkillPage page)
        {
            var b = Ui.Btn("", () => OpenPage(page), "page-half");
            b.userData = page;
            b.Add(Ui.Text(label, "page-half-label"));
            skillPages.Add(b);
            return b;
        }

        void BuildDrawers(string title, SkillKind kind)
        {
            var row = Ui.Div("shop-drawer-row");
            foreach (var s in game.Content.SkillList)
            {
                var sid = s.Id;
                if (s.Kind != kind || game.Content.UpgradesForSkill(sid).Count == 0 && ShopGear(game.Content, sid).Count == 0) continue;
                shopSkills.Add(sid);
                var d = Ui.Div("shop-drawer");
                d.Add(Art.Sprite(Art.Skill(sid), 0, s.Name, "shop-drawer-icon"));
                d.Add(Ui.Text(s.Name, "shop-drawer-name"));
                var count = Ui.Pip(d, "shop-drawer-count");
                count.AddToClassList("gold-tag");
                count.AddToClassList("small");
                Ui.OnClick(d, e => OpenPage(SkillPage.One, sid));
                drawerOf[sid] = new KeyValuePair<VisualElement, Label>(d, count);
                row.Add(d);
            }
            if (row.childCount == 0) return;
            drawers.Add(LineLabel(title, null));
            drawers.Add(row);
        }

        // ---------------- Which page ----------------

        /// <summary>Opens a page of the Skills tab (<paramref name="skill"/>: inside its drawer). Leaves a search.</summary>
        void OpenPage(SkillPage page, string skill = null)
        {
            skillPage = page;
            if (skill != null) skillId = skill;
            lockedOpen = false;
            if (Searching) ClearSearch();
            if (view != ShopView.Upgrades) return;
            LayPage();
            Restock(true);
        }

        /// <summary>Shows what the tab, its page, the search and the way up of the screen call for.</summary>
        void LayPage()
        {
            bool one = skillPage == SkillPage.One && !Searching;
            Ui.Show(skillPages, !one);
            Ui.Show(skillHead, one);
            foreach (var b in skillPages.Children()) b.EnableInClassList("selected", !Searching && Equals(b.userData, skillPage));
            Ui.Show(skillFacts, one);
            Ui.Show(skillNote, !one);
            Ui.SetText(skillNote, Searching ? "From every skill" : skillPage == SkillPage.All ? "A number is how many new things you can buy now"
                : "What you can buy now: your current skill first, then cheapest");
            if (one)
            {
                var skill = game.Content.Skill(skillId);
                Art.Set(skillIcon, Art.Skill(skillId));
                Ui.SetText(skillName, skill.Name);
            }
            Ui.Show(shelfRows, view != ShopView.Sell && !Drawers);
            Ui.Show(drawers, Drawers);
            Ui.Show(counterSide, !Listing);
            cabinet.EnableInClassList("stocking", Crowded);
            cabinet.EnableInClassList("listing", Listing);
            if (!Listing) { CloseDetail(); if (pickBody.parent != pickCard) pickCard.Insert(pickBodyAt, pickBody); }
            newCheck.Reset(); // the note is about the page on show
            FitShelves();
        }

        /// <summary>What the page's goods are made from.</summary>
        Stamp PageSig(Stamp sig)
        {
            sig = sig.Add((long)skillPage).Add(portrait);
            if (Searching)
            {
                sig = sig.Add(bought);
                foreach (var sid in shopSkills) sig = sig.Add(game.State.Level(sid));
                return sig;
            }
            if (skillPage == SkillPage.One) return SkillSig(sig, skillId);
            sig = sig.Add(news.Which);
            return news.Total > 0 ? sig : SkillSig(sig, skillId);
        }

        /// <summary>Moves on with each purchase here.</summary>
        long bought;

        List<Bay> PageBays()
        {
            var bays = new List<Bay>();
            if (Searching)
            {
                var all = new Bay(null);
                foreach (var sid in shopSkills)
                {
                    if (!SkillHit(sid)) continue;
                    var found = SkillGoods(sid);
                    foreach (var g in found) g.Name = g.Title;
                    if (Listing) { var b = new Bay(game.Content.Skill(sid).Name.ToUpperInvariant()); b.Goods.AddRange(found); bays.Add(b); }
                    else all.Goods.AddRange(found);
                }
                if (!Listing) bays.Add(all);
                return bays;
            }
            if (skillPage == SkillPage.One)
            {
                var skill = game.Content.Skill(skillId);
                ShowSkillFacts(skill);
                Ui.SetText(skillSpeed, "Speed " + FactValue(UpgradeKind.Efficiency, game.Boosts(skillId)));
                return DrawerBays(skillId);
            }
            if (Drawers && Listing) return bays;
            var mine = new Bay(trained != null ? game.Content.Skill(trained).Name.ToUpperInvariant() : null) { Note = "you're training this" };
            var rest = new Bay("") { Note = "cheapest first" };
            foreach (var sid in shopSkills)
            {
                if (news.For(sid) == 0) continue;
                foreach (var g in SkillGoods(sid))
                {
                    if (g.New == null || !g.New()) continue;
                    g.Name = g.Title;
                    (sid == trained ? mine : rest).Goods.Add(g);
                }
            }
            Ui.StableSort(rest.Goods, (a, b) => a.Cost.CompareTo(b.Cost));
            if (Listing)
            {
                rest.Title = mine.Goods.Count > 0 ? "EVERYTHING ELSE" : "NEW FOR YOU";
                bays.Add(mine);
                bays.Add(rest);
                return bays;
            }
            // With nothing new, the counter by the drawers holds what comes next in the last skill.
            if (Drawers && mine.Goods.Count + rest.Goods.Count == 0) return DrawerBays(skillId);
            var shelf = new Bay(null);
            shelf.Goods.AddRange(mine.Goods);
            shelf.Goods.AddRange(rest.Goods);
            bays.Add(shelf);
            return bays;
        }

        /// <summary>Inside a drawer: what is open (what you own already last), then what is locked.</summary>
        List<Bay> DrawerBays(string id)
        {
            Bay open = new Bay("UNLOCKED"), own = new Bay(null), shut = new Bay("LOCKED") { Shut = true };
            foreach (var g in SkillGoods(id)) (g.Lock != null ? shut : g.Owned ? own : open).Goods.Add(g);
            open.Goods.AddRange(own.Goods);
            return new List<Bay> { open, shut };
        }

        /// <summary>The drawers' counts, and the toggle's. With the NEW counts, a few times a second.</summary>
        void RefreshDrawers()
        {
            Ui.SetPip(readyCount, news.Total);
            foreach (var kv in drawerOf)
            {
                int n = news.For(kv.Key);
                Ui.SetPip(kv.Value.Value, n);
                kv.Value.Key.EnableInClassList("lit", n > 0);
            }
        }

        // ---------------- Upright: goods as lines ----------------

        /// <summary>The locked things' lines are unfolded.</summary>
        bool lockedOpen;
        /// <summary>When other lines took these places: the second half of a double-tap mustn't buy one of them.</summary>
        float linesMoved = -1f;
        string lineOrder = "";
        /// <summary>"Uses 50 Iron Bars": green once there's enough.</summary>
        readonly List<MatLabel> lineMats = new List<MatLabel>();

        void StockLines(List<Bay> bays)
        {
            string order = "";
            foreach (var b in bays)
            {
                if (b.Shut) shelfRows.Add(LockedFold(b));
                else if (skillPage != SkillPage.One || Searching) shelfRows.Add(LineLabel(b.Title, b.Note));
                if (b.Shut && !lockedOpen) continue;
                foreach (var g in b.Goods)
                {
                    shelfRows.Add(MakeLine(g));
                    goods.Add(g);
                    order += g.Key + " ";
                }
            }
            if (order != lineOrder) linesMoved = Time.unscaledTime;
            lineOrder = order;
        }

        /// <summary>"◆ THIEVING  you're training this" over lines or drawers.</summary>
        static VisualElement LineLabel(string title, string note)
        {
            var label = Ui.Div("shop-line-label");
            label.Add(Ui.Div("shop-bay-gem"));
            label.Add(Ui.Text(title, "shop-bay-title"));
            if (note != null) label.Add(Ui.Text(note, "shop-line-note"));
            return label;
        }

        /// <summary>A thing on a shelf of its own: its picture, its name, what it does and uses, and a price tag that buys it.</summary>
        VisualElement MakeLine(Good g)
        {
            bool off = g.Lock != null;
            var root = g.Root = Ui.Div("shop-line");
            root.EnableInClassList("off", off);
            root.EnableInClassList("own", g.Owned);
            root.Add(Deco("shop-board-shade"));
            root.Add(Deco("shop-board"));
            var art = Ui.Div("shop-line-art");
            Picture(art, g);
            root.Add(art);
            var words = Ui.Div("shop-line-words");
            words.Add(Ui.Text(g.Title, "shop-line-name"));
            words.Add(Ui.Text(off ? g.Lock : g.Gives ?? g.Text, "shop-line-does"));
            if (!off && g.Uses != null)
                foreach (var m in g.Uses)
                {
                    var uses = Ui.Div("shop-line-uses");
                    uses.Add(Ui.Text("Uses", "shop-line-does"));
                    var what = Ui.Text(Format.Whole(m.Count) + " " + Format.Plural(game.Content.ItemName(m.ItemId), m.Count), "shop-line-does", "shop-line-mat");
                    lineMats.Add(new MatLabel { Label = what, ItemId = m.ItemId, Need = m.Count });
                    uses.Add(what);
                    words.Add(uses);
                }
            root.Add(words);
            bool done = g.Done != null;
            var tag = off ? PriceTag("LOCKED", g.Level > 0 ? "lock" : null, g.Level > 0 ? "Level " + g.Level : Format.Compact(g.Cost))
                : done ? PriceTag(g.Status, "icon_success", "") : PriceTag("BUY", null, g.Lots != null ? Format.Compact(g.Lots.ShopPrice) : g.Cost > 0 ? Format.Compact(g.Cost) : "Free");
            if (!off && !done) Ui.OnClick(tag, e => { e.StopPropagation(); BuyLine(g); });
            root.Add(tag);
            Ui.OnClick(root, e => OpenDetail(g));
            return root;
        }

        void BuyLine(Good g)
        {
            if (Ui.TooSoon(linesMoved)) return;
            if (g.Lots != null) BuySupply(g.Lots, 1);
            else g.Buy();
        }

        /// <summary>"5 still locked · Next: Workers at level 60": a tap shows or hides them.</summary>
        VisualElement LockedFold(Bay shut)
        {
            var box = Ui.Div("shop-locked");
            box.EnableInClassList("open", lockedOpen);
            box.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "shop-locked-icon"));
            var words = Ui.Div("shop-locked-words");
            words.Add(Ui.Text(shut.Goods.Count + " still locked", "shop-line-name"));
            Good next = null;
            foreach (var g in shut.Goods) if (g.Level > 0 && (next == null || g.Level < next.Level)) next = g;
            words.Add(Ui.Text(next != null ? "Next: " + next.Name + " at level " + next.Level : shut.Goods[0].Name + ": " + shut.Goods[0].Lock, "shop-line-does"));
            box.Add(words);
            box.Add(Art.Sprite(Art.Load("Ui", lockedOpen ? "chevron_up" : "chevron_down"), 0, lockedOpen ? "Hide" : "Show", "shop-locked-chevron"));
            Ui.OnClick(box, e => { lockedOpen = !lockedOpen; Restock(); });
            return box;
        }

        void RefreshLineMats()
        {
            foreach (var m in lineMats)
            {
                bool enough = game.State.Bank.Count(m.ItemId) >= m.Need;
                m.Label.EnableInClassList("good-text", enough);
                m.Label.EnableInClassList("danger-text", !enough);
            }
        }

        // ---------------- Upright: a thing's card as a popup ----------------

        /// <summary>The popup that holds the card, until it closes.</summary>
        VisualElement detail;
        int pickBodyAt;

        bool DetailOpen { get { return detail != null && detail.parent != null && !detail.ClassListContains("ui-closing"); } }

        void OpenDetail(Good g)
        {
            picks[PickKey()] = g.Key;
            ShowPick(g);
            detail = Popup.Open(Root, g.Kicker, pickBody, "shop-detail");
        }

        void CloseDetail()
        {
            if (DetailOpen) Popup.Dismiss(detail);
            detail = null;
        }
    }
}
