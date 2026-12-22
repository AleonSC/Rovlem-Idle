using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    public sealed partial class ShopPanel : Panel
    {
        // ---------------- Landscape: tiles on shelves, the picked one's card (mockups/shop-skills-fit, option B) ----------------
        // One shelf per group (Upgrades, Crew, Gear) with a small tile for each thing sold; a line of tiers (tools,
        // workers, the spyglass) is one tile. The picked tile's card at the right shows it in full and buys it, like the
        // Sell tab. Everything fits without scrolling at the normal text size; the shelves scroll when it doesn't.

        /// <summary>One tile, and what its card shows. Built again with the tab (<see cref="RefreshUpgrades"/>); only what can be
        /// bought changes in place.</summary>
        sealed class Line
        {
            /// <summary>What a pick is remembered by: "tools", "workers", "held", or the upgrade's or item's id.</summary>
            public string Key;
            /// <summary>The tile's short name and status, then the card's kicker, name and effect.</summary>
            public string Name, Status, Kicker, Title, Text;
            public Texture2D Picture;
            public WikiKind Wiki;
            public string WikiId;
            /// <summary>Why it can't be had yet (null = open), the level it needs when that is why, and "OWNED", "MAXED",
            /// ... once there is nothing left to buy.</summary>
            public string Lock, Done;
            public int Level;
            /// <summary>The upgrade it buys (a tier line's next one): NEW tags. Null for items.</summary>
            public UpgradeDef Upgrade;
            public long Cost;
            public Func<bool> Can;
            public Func<string> Why;
            public Action Buy;
            /// <summary>Fills the card between the effect and Buy (tiers, levels, bars, a note), or null.</summary>
            public Action<VisualElement> Middle;
            /// <summary>Hover text on the effect, or null.</summary>
            public string Note;
            /// <summary>Training gear: the card holds a <see cref="BuyCard"/> (amounts) in place of the Buy ribbon.</summary>
            public ItemDef Lots;
            public VisualElement Root;
        }

        sealed class ShelfNew { public Label New; public List<Line> Lines; }

        readonly List<Line> lines = new List<Line>();
        readonly List<ShelfNew> shelves = new List<ShelfNew>();
        /// <summary>The pick per skill, until the shop is opened again.</summary>
        readonly Dictionary<string, string> picks = new Dictionary<string, string>();
        /// <summary>The shelves' list, with the card beside it (portrait: the folding groups, no card).</summary>
        Carousel upgradeScroll;
        VisualElement pickRow, pickCard, pickBody, pickWrap;
        Button pickBuy;
        Line picked;

        /// <summary>Tiles in a row: six unless the screen is narrower (<see cref="FitShelves"/>).</summary>
        int perRow = 6;
        /// <summary>The narrowest a tile gets with its gap, and what a shelf's edges take from the list's width.</summary>
        const float TileLeast = 112f, ShelfEdges = 38f;
        /// <summary>Below this height the tiles and the card use smaller art (exchange.uss .tight): Large text.</summary>
        const float TightHeight = 430f;

        void BuildPickRow(VisualElement view)
        {
            pickRow = Ui.Div("shop-pick-row");
            upgradeScroll = new Carousel("panel-scroll", "shop-main");
            upgradeScroll.Add(upgradeBody);
            upgradeScroll.RegisterCallback<GeometryChangedEvent>(e => FitShelves(e.newRect.width, e.newRect.height));
            pickRow.Add(upgradeScroll);
            pickCard = Banner.Card("shop-card");
            pickBody = Ui.Div("shop-card-body");
            pickCard.Add(pickBody);
            pickRow.Add(pickCard);
            view.Add(pickRow);
        }

        void FitShelves(float width, float height)
        {
            if (portrait || !(width > 0) || !(height > 0)) return;
            pickRow.EnableInClassList("tight", height < TightHeight);
            int n = Mathf.Clamp((int)((width - ShelfEdges) / TileLeast), 3, 6);
            if (n == perRow) return;
            perRow = n;
            upgradeStamp = 0; // laid out again next frame
        }

        /// <summary>The landscape Skills tab: Upgrades (tools, the encyclopedia, signal flags, thrift, surplus; Training for
        /// combat), Crew (workers, foreman, drills) and Gear (a held tool such as the spyglass, outfit, gloves, training gear).</summary>
        void BuildShelves(SkillDef skill)
        {
            outfit = gloves = heldOffer = null; // portrait's cards
            gearSupplies.Clear();
            lines.Clear();
            var ups = new List<Line>();
            var crew = new List<Line>();
            var gear = new List<Line>();
            if (skill.Kind != SkillKind.Combat)
            {
                TierLine(ups, "tools", "Tools", "owned", UpgradeKind.Tool);
                TierLine(crew, "workers", "Workers", "hired", UpgradeKind.Worker);
            }
            foreach (var kind in new[] { UpgradeKind.Efficiency, UpgradeKind.Explore, UpgradeKind.Thrift, UpgradeKind.Surplus }) UpgradeLines(ups, skill, kind, "UPGRADE");
            foreach (var kind in new[] { UpgradeKind.Foreman, UpgradeKind.Drill }) UpgradeLines(crew, skill, kind, "CREW");
            HeldLine(gear, skill);
            OutfitLine(gear, skill);
            GlovesLine(gear, skill);
            TrainingLines(gear);
            AddShelf("Upgrades", ups);
            AddShelf("Crew", crew);
            AddShelf("Gear", gear);
            Ui.MarkEnds(upgradeBody);

            // The same pick as before, or the first thing that can be bought (a search can hide the pick; it comes back).
            Line on = null;
            string key;
            if (picks.TryGetValue(skillId, out key)) on = lines.Find(l => l.Key == key);
            if (on == null) on = lines.Find(l => l.Can()) ?? (lines.Count > 0 ? lines[0] : null);
            if (on != null && query.Length == 0) picks[skillId] = on.Key;
            ShowPick(on);
        }

        /// <summary>A shelf: a head (gold diamond, GOLD CAPS, "N NEW"), then its tiles in rows of <see cref="perRow"/>. None
        /// when the group has nothing (or nothing the search matches).</summary>
        void AddShelf(string title, List<Line> list)
        {
            if (list.Count == 0) return;
            var box = Banner.Card("shop-col", "dim");
            box.EnableInClassList("rows", list.Count > perRow);
            var head = Ui.Div("shop-col-head");
            head.Add(Ui.Div("shop-col-diamond"));
            head.Add(Ui.Text(title.ToUpperInvariant(), "shop-col-title"));
            var shelf = new ShelfNew { New = Banner.Tag("", "small", "shop-col-new"), Lines = list };
            Ui.Show(shelf.New, false);
            head.Add(shelf.New);
            box.Add(head);
            for (int i = 0; i < list.Count; i += perRow)
            {
                var row = Ui.Div("shop-line-row");
                for (int k = i; k < i + perRow && k < list.Count; k++) row.Add(LineTile(list[k]));
                // A second row's tiles stay as wide as the first's: empty ones fill it up.
                if (list.Count > perRow) while (row.childCount < perRow) row.Add(Ui.Div("shop-line", "empty"));
                box.Add(row);
            }
            box.Add(Shelf());
            upgradeBody.Add(box);
            shelves.Add(shelf);
            lines.AddRange(list);
        }

        VisualElement LineTile(Line l)
        {
            var t = l.Root = Ui.Div("shop-line");
            t.EnableInClassList("locked", l.Lock != null);
            t.EnableInClassList("owned", l.Done != null);
            t.Add(HoverCard.Attach(Art.Sprite(l.Picture, 0, l.Title, "shop-line-icon"), l.Wiki, l.WikiId));
            t.Add(Ui.Text(l.Name, "shop-line-name"));
            t.Add(Ui.Text(l.Status, "shop-line-status"));
            var isNew = Banner.Tag("NEW", "small", "shop-tile-new"); // shown by USS while the tile is .new
            isNew.pickingMode = PickingMode.Ignore;
            t.Add(isNew);
            Ui.OnClick(t, e => { picks[skillId] = l.Key; ShowPick(l); });
            return t;
        }

        /// <summary>Tiles that can be bought now, the NEW ones and each shelf's count of them (a few times a second).</summary>
        void MarkLines()
        {
            foreach (var l in lines)
            {
                bool can = l.Can();
                l.Root.EnableInClassList("can-buy", can);
                l.Root.EnableInClassList("new", can && l.Upgrade != null && game.IsNewInShop(l.Upgrade.Id));
            }
            foreach (var s in shelves)
            {
                int n = 0;
                foreach (var l in s.Lines) if (l.Root.ClassListContains("new")) n++;
                Ui.SetPip(s.New, n, " NEW");
            }
        }

        // ---------------- The card ----------------

        /// <summary>Fills the card for a tile (null: none, no card): portrait, kicker, name, effect, its middle, then Buy, or
        /// why it's locked, or a tag when there is nothing left to buy.</summary>
        void ShowPick(Line l)
        {
            picked = l;
            foreach (var x in lines) x.Root.EnableInClassList("selected", x == l);
            pickBody.Clear();
            matLabels.Clear();
            gearSupplies.Clear();
            pickBuy = null;
            pickWrap = null;
            Ui.Show(pickCard, l != null);
            if (l == null) return;

            pickBody.EnableInClassList("locked", l.Lock != null); // a red level badge
            var frame = Banner.Frame(HoverCard.Attach(Art.Sprite(l.Picture, 0, l.Title), l.Wiki, l.WikiId), "shop-card-portrait");
            if (l.Level > 0) frame.Add(Ui.LevelBadge(l.Level));
            pickBody.Add(frame);
            Label kick;
            pickBody.Add(Banner.Kicker(l.Kicker, out kick, "shop-card-kicker"));
            pickBody.Add(HoverCard.Attach(Ui.Text(l.Title, "shop-card-name"), l.Wiki, l.WikiId));
            pickBody.Add(HoverCard.Hint(Ui.Text(l.Text, "shop-card-text"), l.Note));
            if (l.Middle != null)
            {
                pickBody.Add(Banner.Rule("shop-card-rule"));
                l.Middle(pickBody);
            }
            pickBody.Add(Ui.Div("shop-card-spacer")); // pushes Buy to the card's bottom
            if (l.Lots != null)
            {
                var sup = MakeSupply(l.Lots, true);
                pickBody.Add(sup.Card.Root);
                gearSupplies.Add(sup);
            }
            else if (l.Done != null) pickBody.Add(Banner.Tag(l.Done, "shop-card-done"));
            else if (l.Lock != null) pickBody.Add(Ui.Text(l.Lock, "shop-card-lock"));
            else
            {
                pickBuy = Ui.Btn("BUY " + Format.Compact(l.Cost) + "g", () => { picks[skillId] = l.Key; l.Buy(); });
                pickWrap = Banner.Ribbon(pickBuy, "shop-card-buy");
                pickBody.Add(pickWrap);
            }
            RefreshMats();
            RefreshPick();
        }

        /// <summary>The card's Buy: ready, or grey with the reason on hover.</summary>
        void RefreshPick()
        {
            if (pickBuy != null) SetBuy(pickBuy, pickWrap, picked.Can() ? null : picked.Why());
        }

        // ---------------- What the tiles sell ----------------

        /// <summary>One tile for a line of tiers: the next one to buy (the last, once all are owned), every tier in the card.</summary>
        void TierLine(List<Line> to, string key, string title, string verb, UpgradeKind kind)
        {
            var list = new List<UpgradeDef>();
            foreach (var u in game.Content.UpgradesForSkill(skillId)) if (u.Kind == kind) list.Add(u);
            if (!list.Exists(u => HitFor(skillId, u.Name))) return; // none, or none the search matches
            var next = list.Find(u => game.State.UpgradeLevel(u.Id) < u.MaxLevel);
            int owned = list.FindAll(u => game.State.UpgradeLevel(u.Id) >= u.MaxLevel).Count;
            var l = UpgradeLine(next ?? list[list.Count - 1]);
            l.Key = key;
            l.Name = title;
            l.Kicker = next != null ? "NEXT" : title.ToUpperInvariant();
            if (next == null) l.Done = "ALL " + verb.ToUpperInvariant();
            if (l.Lock == null) l.Status = owned + " / " + list.Count + " " + verb;
            l.Middle = body =>
            {
                var strip = Ui.Div("shop-tier-strip");
                for (int i = 0; i < list.Count; i++)
                    strip.Add(TierPip(Art.Upgrade(list[i]), list[i].Name, WikiKind.Upgrade, list[i].Id, TierLabel(list[i], i),
                        game.State.UpgradeLevel(list[i].Id) >= list[i].MaxLevel, list[i] == next));
                body.Add(strip);
                if (next == null || next.Materials.Count == 0) return;
                body.Add(Banner.Rule("shop-card-rule"));
                body.Add(MatRows(next.Materials));
            };
            to.Add(l);
        }

        /// <summary>A tile for each upgrade of the kind.</summary>
        void UpgradeLines(List<Line> to, SkillDef skill, UpgradeKind kind, string kicker)
        {
            foreach (var u in game.Content.UpgradesForSkill(skillId))
            {
                if (u.Kind != kind || !HitFor(skillId, u.Name)) continue;
                int lvl = game.State.UpgradeLevel(u.Id);
                var l = UpgradeLine(u);
                if (l.Name.StartsWith(skill.Name + " ", StringComparison.Ordinal)) l.Name = l.Name.Substring(skill.Name.Length + 1); // the skill is the page's
                l.Kicker = u.Repeatable && l.Done == null ? "NEXT LEVEL" : kicker;
                if (l.Lock == null && u.Repeatable && !u.Endless) l.Status = lvl + " / " + u.MaxLevel;
                else if (l.Lock == null && lvl > 0) l.Status = u.Endless ? lvl + " bought" : "Owned";
                if (u.Repeatable)
                {
                    var def = u;
                    l.Middle = body =>
                    {
                        body.Add(LevelTrack(lvl, def));
                        if (def.Kind == UpgradeKind.Efficiency) body.Add(SpeedNow(skill)); // where the skill's speed comes from, on hover
                    };
                }
                to.Add(l);
            }
        }

        Line UpgradeLine(UpgradeDef u)
        {
            int lvl = game.State.UpgradeLevel(u.Id);
            bool maxed = lvl >= u.MaxLevel;
            var l = new Line
            {
                Key = u.Id, Name = u.Name, Title = u.Name, Text = u.Description, Picture = Art.Upgrade(u), Wiki = WikiKind.Upgrade, WikiId = u.Id,
                Upgrade = u, Cost = u.CostAt(lvl), Lock = maxed ? null : game.UpgradeLockReason(u.Id), Done = !maxed ? null : u.Repeatable ? "MAXED" : "OWNED",
                Can = () => game.CanBuyNow(u.Id), Why = () => game.CanBuy(u.Id), Buy = () => Buy(u),
            };
            if (l.Lock != null && game.State.Level(u.SkillId) < u.LevelRequired) l.Level = u.LevelRequired;
            l.Status = LineStatus(l);
            return l;
        }

        /// <summary>The tile's second line when it has no count of its own: what it needs, or its price.</summary>
        static string LineStatus(Line l)
        {
            return l.Level > 0 ? "Level " + l.Level : l.Lock != null ? "Locked" : Format.Compact(l.Cost) + "g";
        }

        /// <summary>A held tool's tiers (Cartography's spyglass) as one tile, as <see cref="TierLine"/>.</summary>
        void HeldLine(List<Line> to, SkillDef skill)
        {
            var list = HeldTools.For(game.Content, skillId);
            if (!list.Exists(it => HitFor(skillId, it.Name))) return; // none, or none the search matches
            heldNext = list.Find(it => game.OwnedCount(it.Id) == 0);
            var next = heldNext;
            var cur = next ?? list[list.Count - 1];
            string worn = game.GearSetItem(skillId, HeldTools.Slot);
            var l = new Line
            {
                Key = "held", Name = HeldToolKind(cur), Title = cur.Name, Text = HeldTools.Describe(game.Content, cur.HeldTool), Picture = Art.Item(cur.Id),
                Wiki = WikiKind.Item, WikiId = cur.Id, Cost = cur.HeldTool.Cost, Buy = BuyHeldTool,
                Can = () => next != null && game.CanBuyHeldToolNow(next.Id), Why = () => game.CanBuyHeldTool(cur.Id),
            };
            l.Note = HeldToolNote(skill);
            l.Kicker = next != null ? "NEXT" : l.Name.ToUpperInvariant();
            if (next == null) l.Done = "ALL BOUGHT";
            else if (game.State.Level(skillId) < cur.Equip.Level)
            {
                l.Level = cur.Equip.Level;
                l.Lock = "Requires " + skill.Name + " level " + l.Level;
            }
            l.Status = l.Lock != null ? LineStatus(l) : list.FindAll(it => game.OwnedCount(it.Id) > 0).Count + " / " + list.Count + " bought";
            l.Middle = body =>
            {
                var strip = Ui.Div("shop-tier-strip");
                foreach (var it in list)
                {
                    var pip = TierPip(Art.Item(it.Id), it.Name, WikiKind.Item, it.Id, MetalName(it.HeldTool.Material), game.OwnedCount(it.Id) > 0, it == next);
                    if (it.Id == worn) pip.Add(Banner.Tag("WORN", "small", "shop-tier-worn"));
                    strip.Add(pip);
                }
                body.Add(strip);
                if (next == null) return;
                body.Add(Banner.Rule("shop-card-rule"));
                body.Add(MatRows(new[] { new ItemStack("bar_" + next.HeldTool.Material, next.HeldTool.Bars) }));
            };
            to.Add(l);
        }

        void OutfitLine(List<Line> to, SkillDef skill)
        {
            var it = outfitItem = Outfits.For(game.Content, skillId);
            if (it == null || !HitFor(skillId, it.Name)) return;
            to.Add(WornLine(it, it.Outfit.Cost, OutfitEffect(skill, it), OutfitNote(skill), game.OutfitsOwned(it.Id), EquipSlot.Body,
                () => game.CanBuyOutfitNow(it.Id), () => game.CanBuyOutfit(it.Id), BuyOutfit));
        }

        void GlovesLine(List<Line> to, SkillDef skill)
        {
            var it = glovesItem = Gloves.For(game.Content, skillId);
            if (it == null || !HitFor(skillId, it.Name)) return;
            var l = WornLine(it, it.Glove.Cost, GlovesEffect(it), GlovesNote(skill), game.GlovesOwned(it.Id), EquipSlot.Gloves,
                () => game.CanBuyGlovesNow(it.Id), () => game.CanBuyGloves(it.Id), BuyGloves);
            if (l.Done == null && game.State.Level(skillId) < Gloves.Level)
            {
                l.Level = Gloves.Level;
                l.Lock = "Requires " + skill.Name + " level " + Gloves.Level;
                l.Status = LineStatus(l);
            }
            to.Add(l);
        }

        /// <summary>An outfit or a pair of gloves: one to buy, then OWNED (and where to put it on) or WEARING.</summary>
        Line WornLine(ItemDef it, long cost, string effect, string note, long owned, EquipSlot slot, Func<bool> can, Func<string> why, Action buy)
        {
            bool worn = Gear.Worn(game.State, slot) == it.Id;
            var l = new Line
            {
                Key = it.Id, Name = it.Name, Title = it.Name, Text = effect, Kicker = "GEAR", Picture = Art.Item(it.Id), Wiki = WikiKind.Item, WikiId = it.Id,
                Cost = cost, Can = can, Why = why, Buy = buy, Done = worn ? "WEARING" : owned > 0 ? "OWNED" : null,
            };
            l.Status = worn ? "Wearing" : owned > 0 ? "Owned" : LineStatus(l);
            string says = owned > 0 && !worn ? "In your bank: equip " + (slot == EquipSlot.Gloves ? "them" : "it") + " from the bank or the Gear window." : note;
            l.Middle = body => body.Add(Ui.Text(says, "shop-card-note"));
            return l;
        }

        /// <summary>The combat training sets: a tile per piece, bought by the amount.</summary>
        void TrainingLines(List<Line> to)
        {
            foreach (var x in ShopGear(game.Content, skillId))
            {
                var it = x;
                if (!HitFor(skillId, it.Name)) continue;
                to.Add(new Line
                {
                    Key = it.Id, Name = it.Name, Title = it.Name, Text = Gear.Describe(game.Content, it.Equip), Kicker = "TRAINING GEAR", Lots = it,
                    Status = Format.Compact(it.ShopPrice) + "g", Picture = Art.Item(it.Id), Wiki = WikiKind.Item, WikiId = it.Id,
                    Can = () => game.State.Coins >= it.ShopPrice,
                });
            }
        }

        /// <summary>What the landscape tiles say about worn gear, for the rebuild signature: owned and worn outfit and gloves.</summary>
        Stamp GearSig(Stamp sig)
        {
            var o = Outfits.For(game.Content, skillId);
            if (o != null) sig = sig.Add(game.OutfitsOwned(o.Id)).Add(Gear.Worn(game.State, EquipSlot.Body) == o.Id);
            var g = Gloves.For(game.Content, skillId);
            if (g != null) sig = sig.Add(game.GlovesOwned(g.Id)).Add(Gear.Worn(game.State, EquipSlot.Gloves) == g.Id);
            return sig;
        }

        // ---------------- Parts ----------------

        /// <summary>One tier in a strip: its art in a well (a check once owned, a gold edge on the next) over a short label.</summary>
        static VisualElement TierPip(Texture2D art, string name, WikiKind kind, string id, string label, bool owned, bool next)
        {
            var pip = Ui.Div("shop-tier-pip");
            pip.EnableInClassList("owned", owned);
            pip.EnableInClassList("next", next);
            pip.EnableInClassList("locked", !owned && !next);
            var well = Ui.Div("shop-well", "shop-tier-well");
            well.Add(HoverCard.Attach(Art.Sprite(art, 0, name, "shop-tier-icon"), kind, id));
            if (owned) well.Add(Art.Sprite(Art.Load("Ui", "icon_success"), 0, "Owned", "shop-tier-check"));
            pip.Add(well);
            pip.Add(Ui.Text(label, "shop-tier-label"));
            return pip;
        }

        /// <summary>Under a tier: the tool's metal ("Bronze"), or how many work the skill once hired ("3×").</summary>
        static string TierLabel(UpgradeDef u, int i)
        {
            if (u.Kind == UpgradeKind.Worker) return (i + 2) + "×";
            return string.IsNullOrEmpty(u.Material) ? "Lv " + u.LevelRequired : MetalName(u.Material);
        }

        static string MetalName(string id) { return char.ToUpperInvariant(id[0]) + id.Substring(1); }

        /// <summary>A repeatable upgrade's levels: a gold bar and "4 / 20" (an endless one: "Level 4 · no cap", no bar).</summary>
        static VisualElement LevelTrack(int level, UpgradeDef u)
        {
            var row = Ui.Div("shop-level-track");
            if (!u.Endless)
            {
                var bar = new Bar("shop-level-bar");
                bar.Set((double)level / u.MaxLevel);
                row.Add(bar);
            }
            row.Add(Ui.Text(u.Endless ? "Level " + level + "  ·  no cap" : level + " / " + u.MaxLevel, "shop-level-text"));
            return row;
        }

        /// <summary>"Cooking speed ×2.31", with where it comes from on hover.</summary>
        VisualElement SpeedNow(SkillDef skill)
        {
            var b = game.Boosts(skill.Id);
            var line = Ui.Div("row", "shop-card-speed");
            line.Add(Ui.Text(skill.Name + " speed", "shop-speed-title"));
            line.Add(Ui.Text("×" + b.SpeedMultiplier.ToString("0.##"), "shop-speed-value"));
            return HoverCard.Hint(line, SpeedBreakdown(skill, b));
        }
    }
}
