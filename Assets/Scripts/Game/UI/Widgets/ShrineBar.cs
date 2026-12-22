using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Devotion's shrine at the top of its skill panel (Game.Devotion.cs): the patron card (portrait, blessing, favor bar
    /// with its tier marks, how fast favor fades, the relic) and a strip of every god (favor, tier, ACTIVE or the level
    /// they need). A god's tile opens <see cref="GodPopup"/>: worship them, see their blessing tiers and pick the
    /// offering the pyres burn.
    /// </summary>
    public sealed class ShrineBar
    {
        public readonly VisualElement Root;
        readonly Game game;
        readonly Toasts toasts;
        readonly List<GodTile> tiles = new List<GodTile>();
        readonly VisualElement patronCard, noPatron, patronArt, secondaryRow;
        readonly Label patronName, patronTitle, patronTier, blessingText, secondaryText, favorText, fadeText, relicText, summary;
        readonly Bar favorBar;
        GodPopup popup;
        long stamp;

        public ShrineBar(Game game, Toasts toasts)
        {
            this.game = game;
            this.toasts = toasts;
            Root = Ui.Div("node-group", "devotion-shrine");
            // The head, like the Pyres group's: chevron, framed Devotion icon, YOUR GODS, the patron in a count box,
            // a fading rule.
            var head = Banner.DimCard("row", "node-group-head");
            head.Add(Art.Sprite(Art.Load("Ui", "chevron_right"), 0, ">", "node-group-caret"));
            head.Add(Banner.Frame(Art.Sprite(Art.Skill(Devotion.SkillId), 0, "Devotion", "icon-small"), "node-group-frame"));
            head.Add(Ui.Text("YOUR GODS", "node-group-title"));
            var box = Ui.Div("row", "node-group-count");
            summary = Ui.Text("", "node-group-count-word");
            box.Add(summary);
            head.Add(box);
            head.Add(Ui.Div("node-group-rule"));
            Root.Add(head);

            var body = Ui.Div("node-group-grid", "devotion-body");
            // The patron: who you burn for now.
            patronCard = Banner.Card("row", "devotion-patron");
            patronArt = Ui.Div("devotion-patron-art");
            patronCard.Add(Banner.Portrait(patronArt, "PATRON", "devotion-portrait"));
            var col = Ui.Div("devotion-patron-col");
            var nameRow = Ui.Div("row", "devotion-name-row");
            patronName = Ui.Text("", "h2");
            nameRow.Add(patronName);
            patronTier = Banner.Tag("");
            nameRow.Add(patronTier);
            col.Add(nameRow);
            patronTitle = Ui.Text("", "devotion-title");
            col.Add(patronTitle);
            blessingText = Ui.Text("", "devotion-blessing");
            col.Add(blessingText);
            // A god's second blessing (Aurel's coins), on its own line under the first.
            secondaryRow = Ui.Div("row", "devotion-secondary-row");
            secondaryRow.Add(Banner.Tag("ALSO", "small", "dim"));
            secondaryText = Ui.Text("", "devotion-blessing", "devotion-secondary");
            secondaryRow.Add(secondaryText);
            col.Add(secondaryRow);
            favorBar = FavorBar(out favorText, "devotion-favor");
            col.Add(favorBar);
            var notes = Ui.Div("row", "devotion-notes");
            fadeText = Ui.Text("", "devotion-note");
            relicText = Ui.Text("", "devotion-note", "devotion-relic");
            notes.Add(fadeText);
            notes.Add(relicText);
            col.Add(notes);
            patronCard.Add(col);
            body.Add(patronCard);
            noPatron = Banner.DimCard("devotion-none");
            noPatron.Add(Ui.Text("No patron yet. Pick a god below and worship them: your pyres burn offerings to them for favor, and favor brings their blessing.", "devotion-none-text"));
            body.Add(noPatron);

            var godsTitle = Banner.Section("Gods", "one patron at a time", "devotion-gods-title");
            godsTitle.Insert(0, Ui.Div("banner-section-line", "line-start")); // a line each side: the title sits centred
            body.Add(godsTitle);
            var strip = new Carousel("devotion-gods");
            strip.SetHorizontal(true);
            foreach (var g in game.Content.GodList)
            {
                var t = new GodTile(this, g);
                tiles.Add(t);
                strip.Add(t.Root);
            }
            Ui.MarkEnds(strip);
            body.Add(strip);
            Root.Add(body);
            FoldMotion.Bind(Root, head, body, "fold." + Devotion.SkillId + "/shrine", true);
        }

        /// <summary>A favor bar with marks at each tier's threshold and the favor written over it.</summary>
        static Bar FavorBar(out Label text, params string[] classes)
        {
            var bar = new Bar(classes);
            bar.AddToClassList("devotion-favor-bar");
            foreach (var t in Devotion.TierFavor)
            {
                if (t >= Devotion.MaxFavor) continue;
                var mark = Ui.Div("devotion-tier-mark");
                mark.style.left = Length.Percent((float)(t / Devotion.MaxFavor * 100));
                mark.pickingMode = PickingMode.Ignore;
                bar.Add(mark);
            }
            text = Ui.Text("", "devotion-favor-text");
            text.pickingMode = PickingMode.Ignore;
            bar.Add(text);
            return bar;
        }

        static string Roman(int tier) { return tier == 1 ? "I" : tier == 2 ? "II" : tier == 3 ? "III" : "—"; }

        static string FavorLine(double favor)
        {
            return Format.Whole(favor) + " / " + Format.Whole(Devotion.MaxFavor) + " favor";
        }

        static VisualElement GodArt(GodDef g, params string[] classes) { return Art.Sprite(Art.Load("Gods", "god_" + g.Id), 0, g.Name, classes); }

        public void SetPortrait(bool portrait) { Root.EnableInClassList("portrait-layout", portrait); }

        public void Refresh()
        {
            var st = game.State;
            var patron = Devotion.Patron(game.Content, st);
            int lvl = st.Skill(Devotion.SkillId).Level;
            var s = new Stamp().Add(patron).Add(lvl).Add((long)game.StatVersion).Add(st.Bank.Version).Add(st.RiteGod);
            foreach (var g in game.Content.GodList) s = s.Add(Math.Floor(Devotion.Favor(st, g.Id)));
            if (s.Changed(ref stamp))
            {
                Ui.Show(patronCard, patron != null);
                Ui.Show(noPatron, patron == null);
                Ui.SetText(summary, patron == null ? "NO PATRON" : patron.Name.ToUpperInvariant() + " · TIER " + Roman(Devotion.BlessingTier(st, patron.Id)));
                if (patron != null) ShowPatron(patron);
                foreach (var t in tiles) t.Refresh(patron, lvl);
            }
            if (popup != null)
            {
                if (popup.Layer.parent == null) popup = null;
                else popup.Refresh();
            }
        }

        GodDef shownPatron;

        void ShowPatron(GodDef g)
        {
            var st = game.State;
            if (shownPatron != g)
            {
                shownPatron = g;
                patronArt.Clear();
                patronArt.Add(GodArt(g, "devotion-patron-sprite"));
            }
            double favor = Devotion.Favor(st, g.Id);
            int tier = Devotion.BlessingTier(st, g.Id); // Tier III during a Rite (the Altar)
            bool rite = Devotion.RiteOn(st, g.Id);
            bool relic = Devotion.HasRelic(game.Content, st, g);
            Ui.SetText(patronName, g.Name);
            Ui.SetText(patronTitle, g.Title + " · " + g.Domain);
            Ui.SetText(patronTier, tier == 0 ? "NO BLESSING" : "TIER " + Roman(tier) + (rite ? " · RITE" : ""));
            patronTier.EnableInClassList("off", tier == 0);
            Ui.SetText(blessingText, tier == 0
                ? "Reach " + Format.Whole(Devotion.TierFavor[0]) + " favor for " + Devotion.Describe(game.Content, g, Devotion.BlessingAt(g, 1, relic))
                : Devotion.Describe(game.Content, g, Devotion.Blessing(game.Content, st, g)));
            Ui.Show(secondaryRow, g.SecondaryKind != null);
            if (g.SecondaryKind != null)
                Ui.SetText(secondaryText, Devotion.DescribeSecondary(game.Content, g, Devotion.SecondaryAt(g, Math.Max(1, tier), relic)));
            secondaryText.EnableInClassList("off", tier == 0);
            favorBar.Set(favor / Devotion.MaxFavor);
            Ui.SetText(favorText, FavorLine(favor));
            Ui.SetText(fadeText, "Fades " + Format.Whole(Devotion.Decay(game.Content, st, g)) + " / hour");
            var relicItem = game.Content.Item(g.RelicId);
            Ui.SetText(relicText, relic ? relicItem.Name + ": +" + Format.Percent(Devotion.RelicBoost) + " blessing, half the fade" : "Relic not found yet");
            relicText.EnableInClassList("held", relic);
        }

        void Open(GodDef g, VisualElement from)
        {
            if (popup != null && popup.Layer.parent != null) Popup.Dismiss(popup.Layer);
            popup = new GodPopup(game, toasts, g, from);
        }

        /// <summary>One god in the strip: portrait well, name, favor bar, then ACTIVE / tier / the level they need.</summary>
        sealed class GodTile
        {
            public readonly VisualElement Root;
            readonly ShrineBar bar;
            readonly GodDef god;
            readonly Bar favor;
            readonly Label state;

            public GodTile(ShrineBar bar, GodDef god)
            {
                this.bar = bar;
                this.god = god;
                Root = Banner.Card("devotion-god");
                Root.Add(Banner.Diamond());
                Root.Add(Banner.Well(GodArt(god), "devotion-god-well"));
                Root.Add(Ui.Text(god.Name, "devotion-god-name"));
                Label _;
                favor = FavorBar(out _, "devotion-god-bar");
                _.RemoveFromHierarchy();
                Root.Add(favor);
                state = Ui.Text("", "devotion-god-state");
                Root.Add(state);
                Ui.OnClick(Root, e => bar.Open(god, Root));
                HoverCard.Hint(Root, god.Name + ", " + god.Title + " (" + god.Domain + ")");
            }

            public void Refresh(GodDef patron, int level)
            {
                var st = bar.game.State;
                bool active = patron == god;
                bool locked = level < god.Level;
                double f = Devotion.Favor(st, god.Id);
                int tier = Devotion.Tier(f);
                Root.EnableInClassList("picked", active);
                Root.EnableInClassList("locked", locked);
                favor.Set(f / Devotion.MaxFavor);
                Ui.SetText(state, locked ? "LV " + god.Level : active ? "ACTIVE" : tier > 0 ? "TIER " + Roman(tier) : Format.Whole(f) + " favor");
                state.EnableInClassList("level-badge", locked);
            }
        }

        /// <summary>
        /// A god's popup: portrait and name, favor bar, Worship (ribbon), the blessing at each tier, their offerings
        /// (worth in favor and how many you hold; a click picks the one your pyres burn) and their relic.
        /// </summary>
        sealed class GodPopup
        {
            public readonly VisualElement Layer;
            readonly Game game;
            readonly GodDef god;
            readonly Bar favor;
            readonly Label favorText, fadeText;
            readonly Button worship;
            readonly VisualElement worshipRibbon;
            readonly List<Label> tierRows = new List<Label>();
            readonly List<OfferingTile> offers = new List<OfferingTile>();
            readonly Label relicText;
            long stamp;

            public GodPopup(Game game, Toasts toasts, GodDef god, VisualElement from)
            {
                this.game = game;
                this.god = god;
                var body = Ui.Div("devotion-popup-body");
                var top = Ui.Div("row", "devotion-popup-top");
                top.Add(Banner.Portrait(GodArt(god, "devotion-patron-sprite"), god.Domain.ToUpperInvariant(), "devotion-portrait"));
                var col = Ui.Div("devotion-patron-col");
                col.Add(Banner.Plank(god.Name, false));
                col.Add(Ui.Text(god.Title, "devotion-title"));
                favor = FavorBar(out favorText, "devotion-favor");
                col.Add(favor);
                fadeText = Ui.Text("", "devotion-note");
                col.Add(fadeText);
                top.Add(col);
                body.Add(top);

                worship = Ui.Btn("Worship", () =>
                {
                    string reason;
                    if (!game.Worship(god.Id, out reason) && reason != null) toasts.Show(reason, "toast-danger");
                }, "btn-primary");
                worshipRibbon = Banner.Ribbon(worship, "devotion-worship");
                var ribbonRow = Ui.Div("row", "devotion-ribbon-row");
                ribbonRow.Add(worshipRibbon);
                body.Add(ribbonRow);

                body.Add(Banner.Section("Blessing", god.Blessing.ToString().ToLowerInvariant()
                    + (god.SecondaryKind != null ? " · " + god.SecondaryKind.Value.ToString().ToLowerInvariant() : "")));
                for (int t = 1; t <= Devotion.TierFavor.Length; t++)
                {
                    var row = Ui.Div("row", "devotion-tier-row");
                    row.Add(Banner.Tag("TIER " + Roman(t)));
                    row.Add(Ui.Text(Format.Whole(Devotion.TierFavor[t - 1]) + " favor", "devotion-tier-favor"));
                    var text = Ui.Text("", "devotion-tier-text");
                    row.Add(text);
                    tierRows.Add(text);
                    body.Add(row);
                }

                body.Add(Banner.Section("Offerings", "burned on each pyre"));
                var grid = Ui.Div("row", "devotion-offerings");
                foreach (var o in god.Offerings)
                {
                    var tile = new OfferingTile(game, god, o);
                    offers.Add(tile);
                    grid.Add(tile.Root);
                }
                body.Add(grid);

                body.Add(Banner.Section("Relic", "rare find while you burn for them"));
                var relic = game.Content.Item(god.RelicId);
                var relicRow = Banner.DimCard("row", "devotion-relic-box");
                relicRow.Add(Banner.Well(Art.Sprite(Art.Item(god.RelicId), 0, relic.Name), "devotion-relic-well"));
                var relicCol = Ui.Div("devotion-patron-col");
                relicCol.Add(Ui.Text(relic.Name, "h2"));
                relicText = Ui.Text("", "devotion-note");
                relicCol.Add(relicText);
                relicRow.Add(relicCol);
                body.Add(relicRow);

                Layer = Popup.Open(from, god.Name + ", " + god.Title, body, "devotion-popup");
                Refresh();
            }

            public void Refresh()
            {
                var st = game.State;
                double f = Devotion.Favor(st, god.Id);
                string picked;
                st.Offerings.TryGetValue(god.Id, out picked);
                if (!new Stamp().Add(Math.Floor(f)).Add(st.Patron).Add(picked).Add(st.Bank.Version)
                    .Add(st.Skill(Devotion.SkillId).Level).Changed(ref stamp)) return;
                bool relic = Devotion.HasRelic(game.Content, st, god);
                int tier = Devotion.Tier(f);
                favor.Set(f / Devotion.MaxFavor);
                Ui.SetText(favorText, FavorLine(f));
                Ui.SetText(fadeText, "Fades " + Format.Whole(Devotion.Decay(game.Content, st, god)) + " / hour, even while not your patron");
                string why = game.CanWorship(god.Id);
                bool isPatron = st.Patron == god.Id;
                Ui.SetText(worship, isPatron ? "Your patron" : "Worship");
                worship.SetEnabled(why == null);
                worship.EnableInClassList("btn-primary", why == null);
                worship.EnableInClassList("btn-secondary", why != null);
                worshipRibbon.EnableInClassList("off", why != null);
                HoverCard.Hint(worshipRibbon, isPatron ? null : why);
                for (int t = 1; t <= tierRows.Count; t++)
                {
                    var row = tierRows[t - 1];
                    string text = Devotion.Describe(game.Content, god, Devotion.BlessingAt(god, t, relic));
                    if (god.SecondaryKind != null) text += "  ·  " + Devotion.DescribeSecondary(game.Content, god, Devotion.SecondaryAt(god, t, relic));
                    Ui.SetText(row, text);
                    row.parent.EnableInClassList("reached", tier >= t);
                }
                var current = game.Offering(god);
                foreach (var o in offers) o.Refresh(current);
                Ui.SetText(relicText, relic ? "Found: +" + Format.Percent(Devotion.RelicBoost) + " to the blessing, favor fades half as fast"
                    : "Not found. +" + Format.Percent(Devotion.RelicBoost) + " to the blessing and half the fade once you have it");
            }
        }

        /// <summary>An offering: the item, the favor one burn gives (on a Kindling Pyre) and how many you hold. Picked
        /// (diamond) is the one your pyres burn.</summary>
        sealed class OfferingTile
        {
            public readonly VisualElement Root;
            readonly Game game;
            readonly OfferingDef offering;
            readonly Label count;

            public OfferingTile(Game game, GodDef god, OfferingDef o)
            {
                this.game = game;
                offering = o;
                var item = game.Content.Item(o.ItemId);
                Root = Banner.Card("devotion-offering");
                Root.Add(Banner.Diamond());
                Root.Add(Banner.Well(Art.Sprite(Art.Item(o.ItemId), 0, item.Name), "devotion-offering-well"));
                Root.Add(Ui.Text("+" + Format.Whole(o.Favor) + " favor", "devotion-offering-favor"));
                count = Ui.Text("", "devotion-offering-count");
                Root.Add(count);
                Ui.OnClick(Root, e => game.SetOffering(god.Id, o.ItemId));
                HoverCard.Hint(Root, item.Name + ": " + Format.Whole(o.Favor) + " favor per burn on a Kindling Pyre (more on better pyres)");
            }

            public void Refresh(OfferingDef current)
            {
                long held = game.State.Bank.Count(offering.ItemId);
                Root.EnableInClassList("picked", current == offering);
                Root.EnableInClassList("empty", held == 0);
                Ui.SetText(count, Format.Compact(held) + " held");
            }
        }
    }
}
