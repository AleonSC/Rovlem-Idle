using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Devotion's Altar (Game.Altar.cs), under the censer: the Rite banner while one runs (its god, the blessing at
    /// Tier III, time left as a bar), then a folding group of every Husbandry animal (held, favor, Rite time, Dedicate).
    /// Dedicate opens <see cref="DedicatePopup"/> with what it would do.
    /// </summary>
    public sealed class AltarBar
    {
        public readonly VisualElement Root;
        readonly Game game;
        readonly Toasts toasts;
        readonly VisualElement riteCard, grid, locked, group;
        readonly Label riteGod, riteBlessing, riteLeft, summary;
        readonly Bar riteBar;
        readonly List<AnimalCard> cards = new List<AnimalCard>();
        DedicatePopup popup;
        long stamp;

        public AltarBar(Game game, Toasts toasts)
        {
            this.game = game;
            this.toasts = toasts;
            Root = Ui.Div("altar");

            riteCard = Banner.Card("row", "altar-rite");
            riteCard.Add(Banner.Frame(Art.Sprite(Art.Item("altar"), 0, "Altar"), "altar-rite-frame"));
            var head = Ui.Div("altar-rite-head");
            head.Add(Banner.Tag("RITE", "small"));
            riteGod = Ui.Text("", "altar-rite-god");
            head.Add(riteGod);
            riteCard.Add(head);
            var col = Ui.Div("censer-col");
            riteBlessing = Ui.Text("", "altar-rite-blessing");
            col.Add(riteBlessing);
            riteBar = new Bar("altar-rite-bar");
            col.Add(riteBar);
            riteLeft = Ui.Text("", "censer-burns");
            col.Add(riteLeft);
            riteCard.Add(col);
            Root.Add(riteCard);

            group = Ui.Div("node-group", "altar-group");
            var gh = Banner.DimCard("row", "node-group-head");
            // The head, like the Pyres group's: chevron, framed altar, ◆ ALTAR ◆, "FROM LEVEL 20" in a count box, a fading rule.
            gh.Add(Art.Sprite(Art.Load("Ui", "chevron_right"), 0, ">", "node-group-caret"));
            gh.Add(Banner.Frame(Art.Sprite(Art.Item("altar"), 0, "Altar", "icon-small"), "node-group-frame"));
            gh.Add(Banner.Gem("node-group-gem"));
            gh.Add(Ui.Text("ALTAR", "node-group-title"));
            gh.Add(Banner.Gem("node-group-gem"));
            var box = Ui.Div("row", "node-group-count");
            summary = Ui.Text("", "node-group-count-word");
            box.Add(summary);
            gh.Add(box);
            gh.Add(Ui.Div("node-group-rule"));
            HoverCard.Hint(gh, "Dedicate an animal from your bank: favor and a Rite");
            group.Add(gh);
            var body = Ui.Div("node-group-grid", "altar-body");
            locked = Ui.Text("Opens at Devotion level " + Devotion.AltarLevel + ".", "devotion-note", "altar-locked");
            body.Add(locked);
            grid = Ui.Div("row", "altar-grid");
            foreach (var it in game.Content.ItemList)
            {
                if (it.Dedication == null) continue;
                var card = new AnimalCard(this, it);
                cards.Add(card);
                grid.Add(card.Root);
            }
            body.Add(grid);
            group.Add(body);
            FoldMotion.Bind(group, gh, body, "fold." + Devotion.SkillId + "/altar", true);
            Root.Add(group);
        }

        static readonly string[] Roman = { "—", "I", "II", "III" };

        static string Time(double seconds) { return Format.Duration(seconds); }

        public void Refresh()
        {
            var st = game.State;
            var patron = Devotion.Patron(game.Content, st);
            int lvl = st.Skill(Devotion.SkillId).Level;
            if (new Stamp().Add(st.RiteGod).Add(Math.Floor(st.RiteSeconds / 60)).Add(patron).Add(lvl).Add(st.Bank.Version).Changed(ref stamp))
            {
                var rg = st.RiteGod != null && st.RiteSeconds > 0 ? game.Content.God(st.RiteGod) : null;
                Ui.Show(riteCard, rg != null);
                if (rg != null)
                {
                    bool counts = patron == rg;
                    Ui.SetText(riteGod, "for " + rg.Name);
                    Ui.SetText(riteBlessing, counts
                        ? "Blessing at Tier III: " + Devotion.Describe(game.Content, rg, Devotion.BlessingAt(rg, 3, Devotion.HasRelic(game.Content, st, rg)))
                        : rg.Name + " isn't your patron: the Rite only counts while they are");
                    riteBlessing.EnableInClassList("off", !counts);
                    riteBar.Set(st.RiteSeconds / Devotion.RiteMaxSeconds);
                    Ui.SetText(riteLeft, Time(st.RiteSeconds) + " left (of " + Time(Devotion.RiteMaxSeconds) + " at most)  ·  runs offline too");
                }
                bool open = lvl >= Devotion.AltarLevel;
                Ui.Show(locked, !open);
                Ui.Show(grid, open);
                Ui.SetText(summary, !open ? "FROM LEVEL " + Devotion.AltarLevel : "DEDICATE AN ANIMAL");
                group.EnableInClassList("locked", !open);
                foreach (var c in cards) c.Refresh();
            }
            if (popup != null)
            {
                if (popup.Layer.parent == null) popup = null;
                else popup.Refresh();
            }
        }

        void Open(ItemDef animal, VisualElement from)
        {
            if (popup != null && popup.Layer.parent != null) Popup.Dismiss(popup.Layer);
            popup = new DedicatePopup(this, animal, from);
        }

        /// <summary>One animal: sprite with how many you hold, name, favor, Rite time, Dedicate.</summary>
        sealed class AnimalCard
        {
            public readonly VisualElement Root;
            readonly AltarBar bar;
            readonly ItemDef animal;
            readonly Label held;
            readonly Button dedicate;
            readonly bool rare; // a bred-only variant: shown once you hold one

            public AnimalCard(AltarBar bar, ItemDef animal)
            {
                this.bar = bar;
                this.animal = animal;
                var node = bar.game.Content.Skill("husbandry") != null ? bar.game.Content.Skill("husbandry").Node(animal.Id) : null;
                rare = node != null && node.RareOf != null;
                Root = Banner.Card("altar-card");
                var well = Banner.Well(Art.Sprite(Art.Item(animal.Id), 0, animal.Name), "altar-card-well");
                held = Ui.Text("", "altar-card-held");
                held.pickingMode = PickingMode.Ignore;
                well.Add(held);
                Root.Add(well);
                Root.Add(Ui.Text(animal.Name, "altar-card-name"));
                Root.Add(Ui.Text("+" + Format.Whole(animal.Dedication.Favor) + " favor", "altar-card-favor"));
                Root.Add(Ui.Text(Time(animal.Dedication.RiteHours * 3600) + " Rite", "altar-card-rite"));
                dedicate = Ui.Btn("Dedicate", () => bar.Open(animal, Root), "btn-small");
                Root.Add(dedicate);
            }

            public void Refresh()
            {
                var g = bar.game;
                long n = g.State.Bank.Count(animal.Id);
                string why = g.CanDedicate(animal.Id);
                Ui.SetText(held, "×" + Format.Compact(n));
                Root.EnableInClassList("empty", n == 0);
                Ui.Show(Root, !rare || n > 0);
                Ui.SetText(dedicate, n == 0 ? "Buy in Shop" : "Dedicate");
                dedicate.SetEnabled(why == null);
                HoverCard.Hint(dedicate, why);
            }
        }

        /// <summary>What a dedication would do: favor before and after (and what's lost past a full bar), the tier it
        /// reaches, the Rite time after (and what the cap loses), then the Dedicate button (it uses the animal up).</summary>
        sealed class DedicatePopup
        {
            public readonly VisualElement Layer;
            readonly AltarBar bar;
            readonly ItemDef animal;
            readonly Label favorLine, favorLost, riteLine, held;
            readonly Bar favor;
            readonly Button go;
            long stamp;

            public DedicatePopup(AltarBar bar, ItemDef animal, VisualElement from)
            {
                this.bar = bar;
                this.animal = animal;
                var g = bar.game;
                var patron = Devotion.Patron(g.Content, g.State);
                var body = Ui.Div("devotion-popup-body");
                var top = Ui.Div("row", "devotion-popup-top");
                Label tag;
                top.Add(Banner.Portrait(Art.Sprite(Art.Item(animal.Id), 0, animal.Name, "devotion-patron-sprite"), "", out tag, "devotion-portrait"));
                held = tag;
                var col = Ui.Div("devotion-patron-col");
                col.Add(Banner.Plank(animal.Name, false));
                col.Add(Ui.Text("It goes to " + (patron != null ? patron.Name : "your patron") + "'s temple grounds for good.", "devotion-note"));
                top.Add(col);
                body.Add(top);

                body.Add(Banner.Section("Favor", "+" + Format.Whole(animal.Dedication.Favor)));
                favor = new Bar("devotion-favor", "devotion-favor-bar");
                body.Add(favor);
                favorLine = Ui.Text("", "altar-popup-line");
                body.Add(favorLine);
                favorLost = Ui.Text("", "devotion-note");
                body.Add(favorLost);
                body.Add(Banner.Section("Rite", "+" + Time(animal.Dedication.RiteHours * 3600) + " of the blessing at Tier III"));
                riteLine = Ui.Text("", "altar-popup-line");
                body.Add(riteLine);

                go = Ui.Btn("Dedicate " + animal.Name, () =>
                {
                    string why;
                    if (!g.Dedicate(animal.Id, out why) && why != null) bar.toasts.Show(why, "toast-danger");
                    else Popup.Dismiss(Layer);
                }, "btn-danger");
                var row = Ui.Div("row", "devotion-ribbon-row");
                row.Add(go);
                body.Add(row);
                body.Add(Ui.Text("+" + Format.Whole(animal.Dedication.Favor * Devotion.DedicationXpPerFavor) + " Devotion XP", "devotion-note", "altar-popup-xp"));
                Layer = Popup.Open(from, "Dedicate to " + (patron != null ? patron.Name : "your patron"), body, "devotion-popup");
                Refresh();
            }

            public void Refresh()
            {
                var g = bar.game;
                var st = g.State;
                var patron = Devotion.Patron(g.Content, st);
                if (!new Stamp().Add(patron).Add(st.Bank.Version).Add(st.RiteGod).Add(Math.Floor(st.RiteSeconds / 60))
                    .Add(patron != null ? Math.Floor(Devotion.Favor(st, patron.Id)) : 0).Changed(ref stamp)) return;
                Ui.SetText(held, "×" + Format.Compact(st.Bank.Count(animal.Id)) + " HELD");
                string why = g.CanDedicate(animal.Id);
                go.SetEnabled(why == null);
                HoverCard.Hint(go, why);
                if (patron == null) { Ui.SetText(favorLine, "Choose a patron god first."); return; }
                double before = Devotion.Favor(st, patron.Id), after = Math.Min(Devotion.MaxFavor, before + animal.Dedication.Favor);
                favor.Set(after / Devotion.MaxFavor);
                int t0 = Devotion.Tier(before), t1 = Devotion.Tier(after);
                Ui.SetText(favorLine, Format.Whole(before) + " → " + Format.Whole(after) + " favor" + (t1 > t0 ? "  ·  Tier " + Roman[t0] + " → Tier " + Roman[t1] : ""));
                double lost = before + animal.Dedication.Favor - after;
                Ui.SetText(favorLost, lost > 0.5 ? Format.Whole(lost) + " favor past the full bar is lost." : "");
                double now = Devotion.RiteOn(st, patron.Id) ? st.RiteSeconds : 0;
                double rite = g.RiteAfter(animal);
                double capped = now + animal.Dedication.RiteHours * 3600 - rite;
                string other = st.RiteGod != null && st.RiteGod != patron.Id && st.RiteSeconds > 0
                    ? "  ·  replaces " + g.Content.God(st.RiteGod).Name + "'s Rite (" + Time(st.RiteSeconds) + " left)" : "";
                Ui.SetText(riteLine, Time(now) + " → " + Time(rite) + (capped > 30 ? " (capped; " + Time(capped) + " lost)" : "") + other);
            }
        }
    }
}
