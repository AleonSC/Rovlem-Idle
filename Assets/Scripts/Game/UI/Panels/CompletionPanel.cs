using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>Items obtained, pets found and monsters killed: overall and per-section %, tile grids, detail card.</summary>
    public sealed class CompletionPanel : Panel
    {
        readonly Game game;
        readonly Label sub;
        readonly Bar bar;
        readonly VisualElement body;
        readonly VisualElement detail, detailBody;
        float sheetCover = -1;
        long builtStamp;
        string selected;
        /// <summary>Tiles by their key ("item:copper_ore"), to mark the picked one.</summary>
        readonly Dictionary<string, VisualElement> tiles = new Dictionary<string, VisualElement>();
        Throttle check;

        public CompletionPanel(Game game) : base("panel", "completion-panel")
        {
            this.game = game;
            Root.Add(LogUi.Header("completion", "Completion log", "tone-good", out sub, out bar));
            var split = Ui.Div("bank-split");
            var scroll = new Carousel("panel-scroll");
            body = Ui.Div("log-body");
            scroll.Add(body);
            split.Add(scroll);
            // Landscape: a column right of the grid. Portrait: the bank's item sheet over the bottom of the grid (USS),
            // with a close button, hidden while nothing is selected; its contents scroll when taller than it.
            detail = Banner.Card("item-detail", "log-detail");
            var sheetBar = Ui.Div("bank-sheet-bar");
            sheetBar.Add(Ui.Div("bank-sheet-handle"));
            sheetBar.Add(Ui.CloseBtn(() => Select(null), "Close", "bank-sheet-close"));
            detail.Add(sheetBar);
            var detailScroll = new Carousel("item-detail-scroll") { FitContent = true };
            detailBody = Ui.Div("item-detail-body");
            detailScroll.Add(detailBody);
            detail.Add(detailScroll);
            split.Add(detail);
            Root.Add(split);
        }

        /// <summary>Portrait: pads the tiles so the last rows scroll clear of the item sheet.</summary>
        void PadForSheet()
        {
            float cover = 0;
            if (detail.resolvedStyle.position == Position.Absolute && detail.resolvedStyle.display == DisplayStyle.Flex)
            {
                cover = detail.layout.height;
                if (float.IsNaN(cover)) cover = 0;
            }
            if (Math.Abs(cover - sheetCover) <= 0.5f) return;
            sheetCover = cover;
            if (cover > 0) body.style.paddingBottom = cover + 20;
            else body.style.paddingBottom = new StyleLength(StyleKeyword.Null);
        }

        // The tiles are kept between openings (rebuilt when what's logged changes); the picked entry's card is redone,
        // since its counts may have moved.
        public override void OnShow()
        {
            check.Reset();
            if (builtStamp != 0) BuildDetail();
        }

        public override void Refresh()
        {
            PadForSheet();
            // Counting walks every item, pet and monster: twice a second is plenty.
            if (!check.Due(0.5f)) return;
            var c = Completion.Of(game.Content, game.State);
            var all = c.Overall;
            Ui.SetText(sub, Format.PercentDone(all.Fraction) + " complete  ·  " + all.Found + " / " + all.Total);
            bar.Set(all.Fraction);
            if (!new Stamp().Add(all.Found).Add(all.Total).Changed(ref builtStamp)) return;
            Build(c);
        }

        void Build(Completion c)
        {
            body.Clear();
            tiles.Clear();
            var st = game.State;
            var content = game.Content;

            var items = Section("Items", c.Items, "Obtain each item at least once.");
            var choiceItems = Completion.ChoiceRewardItems(content);
            foreach (var it in content.ItemList)
            {
                var id = it.Id;
                if (choiceItems.Contains(id) && Completion.Missed(content, st, id)) continue; // the other quest answer was picked: not in the log
                items.Add(Keep("item:" + id, LogUi.Tile(Art.Item(id), it.Name, Completion.HasItem(st, id), () => Select("item:" + id))));
            }
            var pets = Section("Pets", c.Pets, "Found while training each skill.");
            foreach (var p in content.PetList)
            {
                var id = p.Id;
                var pt = LogUi.Tile(Art.Load("Pets", id), p.Name, Completion.HasPet(st, id), () => Select("pet:" + id));
                if (Completion.HasPet(st, id)) HoverCard.Attach(pt, WikiKind.Pet, id); // no spoilers for unfound ones
                pets.Add(Keep("pet:" + id, pt));
            }
            var monsters = Section("Monsters", c.Monsters, "Defeat each monster once.");
            foreach (var m in content.MonsterList)
            {
                var id = m.Id;
                var mt = LogUi.Tile(Art.Monster(id), m.Name, Completion.HasKilled(st, id), () => Select("monster:" + id));
                if (Completion.HasKilled(st, id)) HoverCard.Attach(mt, WikiKind.Monster, id);
                monsters.Add(Keep("monster:" + id, mt));
            }
            BuildDetail();
        }

        VisualElement Section(string title, CompletionPart part, string hint)
        {
            // Banner card per section: dim until it's complete, then gold with a COMPLETE tag.
            bool complete = part.Found == part.Total;
            var card = complete ? Banner.Card("log-section") : Banner.Card("dim", "log-section");
            var row = Ui.Div("row", "log-section-head");
            row.Add(Ui.Text(title, "h2", "log-section-name"));
            if (complete) row.Add(Banner.Tag("COMPLETE", "small", "log-section-done"));
            row.Add(Banner.Tag(part.Found + " / " + part.Total + "  ·  " + Format.PercentDone(part.Fraction), "small", "soft"));
            card.Add(row);
            var b = new Bar("log-bar", complete ? "tone-gold" : "tone-good");
            b.Set(part.Fraction);
            card.Add(b);
            card.Add(Ui.Text(hint, "dim", "small", "log-hint"));
            var grid = Ui.Div("log-grid");
            card.Add(grid);
            body.Add(card);
            return grid;
        }

        VisualElement Keep(string key, VisualElement tile)
        {
            tiles[key] = tile;
            tile.EnableInClassList("picked", key == selected);
            return tile;
        }

        void Select(string key)
        {
            selected = key;
            foreach (var kv in tiles) kv.Value.EnableInClassList("picked", kv.Key == key);
            BuildDetail();
        }

        void BuildDetail()
        {
            detailBody.Clear();
            var st = game.State;
            detail.EnableInClassList("empty", selected == null); // portrait: no sheet until a tile is picked
            if (selected == null) { detailBody.Add(Ui.Text("Select an entry", "dim")); return; }
            string kind = selected.Substring(0, selected.IndexOf(':'));
            string id = selected.Substring(kind.Length + 1);

            // The same simple card as on hover, plus a "Completion log" row (pets: their "Found" row). Undiscovered items and pets keep
            // their secret: "???" for the name, and for items only where to get them.
            WikiKind wk = kind == "item" ? WikiKind.Item : kind == "pet" ? WikiKind.Pet : WikiKind.Monster;
            bool has = kind == "item" ? Completion.HasItem(st, id) : kind == "pet" ? Completion.HasPet(st, id) : Completion.HasKilled(st, id);
            var tip = HoverCard.Tip(wk, id);
            if (tip == null) return;
            bool secret = !has && wk != WikiKind.Monster;
            var page = new WikiPage
            {
                Entry = new WikiEntry { Kind = tip.Entry.Kind, Id = id, Name = secret ? "???" : tip.Entry.Name },
                Subtitle = tip.Subtitle, Summary = tip.Summary,
                Notice = secret ? null : tip.Notice, Progress = tip.Progress,
            };
            if (!secret) page.Chips.AddRange(tip.Chips);
            foreach (var sec in tip.Sections)
            {
                if (secret && wk == WikiKind.Item && sec.Title != "Where to get it") continue;
                page.Sections.Add(sec);
            }
            var log = new WikiSection("Overview");
            if (wk == WikiKind.Item && has) log.Add("Obtained in total", Format.Whole(st.Stats.Get(Stat.ItemGained(id))));
            if (wk == WikiKind.Monster) log.Add("Killed", Format.Whole(st.Stats.Get(Stat.Kills(id))));
            if (wk != WikiKind.Pet) // a pet's card already has its "Found" row
                log.Add("Completion log", has ? "Logged" : "Not yet", null, has ? Wiki.ToneGood : Wiki.ToneBad);
            // After the card's own top rows (Overview / Stats), before its lists.
            int at = page.Sections.Count > 0 && (page.Sections[0].Title == "Overview" || page.Sections[0].Title == "Stats") ? 1 : 0;
            page.Sections.Insert(at, log);

            var tex = wk == WikiKind.Item ? Art.Item(id) : wk == WikiKind.Pet ? Art.Load("Pets", id) : Art.Monster(id);
            var sprite = Art.Sprite(tex, Art.Px2, page.Entry.Name, "log-sprite");
            sprite.EnableInClassList("locked-sprite", !has);
            HoverCard.Fill(detailBody, page, sprite, wk == WikiKind.Monster);
            if (has || wk == WikiKind.Monster)
                detailBody.Add(WikiLinks.Make(Ui.Btn("Open in wiki", null, "btn-ghost", "btn-small"), wk, id, null, false));
        }
    }
}
