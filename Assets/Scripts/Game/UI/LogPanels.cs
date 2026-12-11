using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>Shared bits for the Pets / Completion / Statistics screens.</summary>
    static class LogUi
    {
        /// <param name="tone">USS tone class for the badge edge and bar ("tone-good").</param>
        public static VisualElement Header(string iconId, string title, string tone, out Label sub, out Bar bar)
        {
            VisualElement col;
            var header = Ui.Header(Art.Badge(Art.Skill(iconId), title, tone), title, out col);
            bar = new Bar("bar-xp", tone);
            col.Add(bar);
            sub = Ui.Text("", "dim", "small");
            col.Add(sub);
            return header;
        }

        public static string Pct(double f) { return Math.Floor(f * 100) + "%"; }

        /// <summary>Square tile with a 64px sprite; "locked" shows a dark silhouette and a "?".</summary>
        public static VisualElement Tile(Texture2D tex, string name, bool found, Action onClick)
        {
            var t = Ui.Div("log-tile");
            t.EnableInClassList("found", found);
            var sprite = Art.Sprite(tex, Art.Px2, name, "log-sprite");
            sprite.EnableInClassList("locked-sprite", !found);
            t.Add(sprite);
            if (!found) t.Add(Ui.Text("?", "log-unknown"));
            t.RegisterCallback<ClickEvent>(e => onClick());
            return t;
        }
    }

    // =====================================================================================

    /// <summary>Every pet: found ones with when/how, missing ones as silhouettes with training time so far.</summary>
    public sealed class PetsPanel : Panel
    {
        readonly Game game;
        readonly Label sub;
        readonly Bar bar;
        readonly VisualElement grid;
        int builtFor = -1;
        float nextTick;
        /// <summary>Missing pets' "Trained" values, updated in place once a second.</summary>
        readonly List<KeyValuePair<Label, string>> trainedLines = new List<KeyValuePair<Label, string>>();

        public PetsPanel(Game game) : base("panel", "pets-panel")
        {
            this.game = game;
            Root.Add(LogUi.Header("pets", "Pets", "tone-pet", out sub, out bar));
            Root.Add(Ui.Text("Each skill has a pet, found very rarely while training it (about one per "
                + GameRules.PetAverageHours + "h). A pet gives +" + Math.Round(GameRules.PetXpBonus * 100) + "% XP in its skill.", "hint"));
            var scroll = new Carousel("panel-scroll");
            grid = Ui.Div("card-grid");
            scroll.Add(grid);
            Root.Add(scroll);
        }

        public override void OnShow() { builtFor = -1; }

        public override void Refresh()
        {
            var st = game.State;
            int found = st.Pets.Count;
            if (found != builtFor)
            {
                builtFor = found;
                Ui.SetText(sub, found + " / " + game.Content.PetList.Count + " found");
                bar.Set(game.Content.PetList.Count == 0 ? 0 : (double)found / game.Content.PetList.Count);
                Build();
                nextTick = 0;
            }
            // Training time on missing pets ticks up: update those lines once a second.
            if (UnityEngine.Time.unscaledTime < nextTick) return;
            nextTick = UnityEngine.Time.unscaledTime + 1f;
            foreach (var kv in trainedLines)
                Ui.SetText(kv.Key, Format.Duration(st.Stats.Get(Stat.SkillSeconds(kv.Value))));
        }

        void Build()
        {
            grid.Clear();
            trainedLines.Clear();
            var st = game.State;
            var now = DateTime.UtcNow;
            foreach (var pet in game.Content.PetList)
            {
                PetRecord rec;
                bool has = st.Pets.TryGetValue(pet.Id, out rec);
                var skill = game.Content.Skill(pet.SkillId);
                var card = Ui.Div("card", "pet-card");
                card.EnableInClassList("found", has);

                var art = Ui.Div("pet-art");
                // Hover card only once found: it shows the pet's name.
                var sprite = Art.Sprite(Art.Load("Pets", pet.Id), Art.Px3, has ? pet.Name : "???", "pet-sprite");
                if (has) HoverCard.Attach(sprite, WikiKind.Pet, pet.Id);
                sprite.EnableInClassList("locked-sprite", !has);
                art.Add(sprite);
                card.Add(art);

                // Simple card: name, skill, then label / value rows like the hover cards.
                var body = Ui.Div("node-body");
                body.Add(Ui.Text(has ? pet.Name : "???", "node-title"));
                body.Add(Ui.Text(skill.Name, "dim", "small"));
                var bonus = Line(body, "Bonus", "+" + Math.Round(pet.XpBonus * 100) + "% XP");
                if (has) bonus.AddToClassList("good-text");
                if (has) Line(body, "Found", Format.Ago(rec.FoundUtc, now)).AddToClassList("good-text");
                else
                {
                    Line(body, "Found", "Not yet").AddToClassList("danger-text");
                    trainedLines.Add(new KeyValuePair<Label, string>(Line(body, "Trained", ""), skill.Id));
                }
                card.Add(body);
                grid.Add(card);
            }
        }

        /// <summary>A "label  value" row (hover-card style); returns the value label.</summary>
        static Label Line(VisualElement into, string label, string value)
        {
            var row = Ui.Div("tooltip-line");
            row.Add(Ui.Text(label, "tooltip-label"));
            var v = Ui.Text(value, "tooltip-value");
            row.Add(v);
            into.Add(row);
            return v;
        }
    }

    // =====================================================================================

    /// <summary>Items obtained, pets found and monsters killed: overall and per-section %, tile grids, detail card.</summary>
    public sealed class CompletionPanel : Panel
    {
        readonly Game game;
        readonly Label sub;
        readonly Bar bar;
        readonly VisualElement body;
        readonly VisualElement detail, detailBody;
        float sheetCover = -1;
        int builtFound = -1;
        string selected;
        float nextCheck;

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
            detail = Ui.Div("card", "item-detail");
            var sheetBar = Ui.Div("bank-sheet-bar");
            sheetBar.Add(Ui.Div("bank-sheet-handle"));
            sheetBar.Add(Ui.Btn("✕", () => Select(null), "btn-ghost", "btn-small", "bank-sheet-close"));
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

        public override void OnShow() { builtFound = -1; nextCheck = 0; }

        public override void Refresh()
        {
            PadForSheet();
            // Counting walks every item, pet and monster: twice a second is plenty.
            if (UnityEngine.Time.unscaledTime < nextCheck) return;
            nextCheck = UnityEngine.Time.unscaledTime + 0.5f;
            var c = Completion.Of(game.Content, game.State);
            var all = c.Overall;
            Ui.SetText(sub, LogUi.Pct(all.Fraction) + " complete  ·  " + all.Found + " / " + all.Total);
            bar.Set(all.Fraction);
            if (all.Found == builtFound) return;
            builtFound = all.Found;
            Build(c);
        }

        void Build(Completion c)
        {
            body.Clear();
            var st = game.State;
            var content = game.Content;

            var items = Section("Items", c.Items, "Obtain each item at least once.");
            var choiceItems = Completion.ChoiceRewardItems(content);
            foreach (var it in content.ItemList)
            {
                var id = it.Id;
                if (choiceItems.Contains(id) && Completion.Missed(content, st, id)) continue; // the other quest answer was picked: not in the log
                items.Add(LogUi.Tile(Art.Item(id), it.Name, Completion.HasItem(st, id), () => Select("item:" + id)));
            }
            var pets = Section("Pets", c.Pets, "Found while training each skill.");
            foreach (var p in content.PetList)
            {
                var id = p.Id;
                var pt = LogUi.Tile(Art.Load("Pets", id), p.Name, Completion.HasPet(st, id), () => Select("pet:" + id));
                if (Completion.HasPet(st, id)) HoverCard.Attach(pt, WikiKind.Pet, id); // no spoilers for unfound ones
                pets.Add(pt);
            }
            var monsters = Section("Monsters", c.Monsters, "Defeat each monster once.");
            foreach (var m in content.MonsterList)
            {
                var id = m.Id;
                var mt = LogUi.Tile(Art.Monster(id), m.Name, Completion.HasKilled(st, id), () => Select("monster:" + id));
                if (Completion.HasKilled(st, id)) HoverCard.Attach(mt, WikiKind.Monster, id);
                monsters.Add(mt);
            }
            BuildDetail();
        }

        VisualElement Section(string title, CompletionPart part, string hint)
        {
            var card = Ui.Div("card", "log-section");
            var row = Ui.Div("row", "log-section-head");
            row.Add(Ui.Text(title, "h2"));
            row.Add(Ui.Text(part.Found + " / " + part.Total + "  ·  " + LogUi.Pct(part.Fraction), part.Found == part.Total ? "gold-text" : "dim"));
            card.Add(row);
            var b = new Bar("bar-thin", part.Found == part.Total ? "tone-gold" : "tone-good");
            b.Set(part.Fraction);
            card.Add(b);
            card.Add(Ui.Text(hint, "dim", "small", "log-hint"));
            var grid = Ui.Div("log-grid");
            card.Add(grid);
            body.Add(card);
            return grid;
        }

        void Select(string key)
        {
            selected = key;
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

    // =====================================================================================

    /// <summary>Lifetime statistics: general, per skill, combat and per item. Values refresh twice a second.</summary>
    public sealed class StatisticsPanel : Panel
    {
        readonly Game game;
        readonly VisualElement body;
        readonly List<KeyValuePair<Label, Func<string>>> rows = new List<KeyValuePair<Label, Func<string>>>();
        float nextRefresh;
        int builtItems = -1;

        public StatisticsPanel(Game game) : base("panel", "stats-panel")
        {
            this.game = game;
            Label sub;
            Bar bar;
            Root.Add(LogUi.Header("statistics", "Statistics", "tone-steel", out sub, out bar));
            Ui.Show(bar, false);
            Ui.SetText(sub, "Lifetime totals for " + game.State.ProfileName);
            var scroll = new Carousel("panel-scroll");
            body = Ui.Div("log-body");
            scroll.Add(body);
            Root.Add(scroll);
        }

        public override void OnShow() { builtItems = -1; nextRefresh = 0; }

        public override void Refresh()
        {
            if (UnityEngine.Time.unscaledTime < nextRefresh) return;
            nextRefresh = UnityEngine.Time.unscaledTime + 0.5f;
            int items = Completion.Of(game.Content, game.State).Items.Found;
            if (items != builtItems) { builtItems = items; Build(); }
            foreach (var r in rows) Ui.SetText(r.Key, r.Value());
        }

        void Build()
        {
            body.Clear();
            rows.Clear();
            var st = game.State;
            var s = st.Stats;
            var c = game.Content;

            // ---- General ----
            var gen = Card("General");
            Row(gen, "Time played", () => Format.Duration(st.PlayTimeSeconds));
            Row(gen, "Time away", () => Format.Duration(s.Get(Stat.OfflineSeconds)));
            Row(gen, "Profile created", () => st.CreatedUtc.ToLocalTime().ToString("d MMM yyyy"));
            Row(gen, "Total level", () => st.TotalLevel(c).ToString());
            Row(gen, "Total XP", () => Format.Whole(TotalXp()));
            Row(gen, "Items obtained", () => Format.Whole(Sum("item.gained.")));
            Row(gen, "Coins from selling", () => Format.Whole(s.Get(Stat.CoinsFromSales)));
            Row(gen, "Overtime booked", () => Format.Whole(s.Get(Stat.OvertimeShifts)) + "h");
            Row(gen, "Coins paid for overtime", () => Format.Whole(s.Get(Stat.OvertimeCoins)));
            Row(gen, "Foreman trips", () => Format.Whole(s.Get(Stat.ForemanTripsTotal)));
            Row(gen, "Clicks", () => Format.Whole(Sum("skill.clicks.") + s.Get(Stat.CombatClicks)));
            Row(gen, "Foraging junk", () => Format.Whole(Sum("skill.junk.")));
            Row(gen, "Pets found", () => st.Pets.Count + " / " + c.PetList.Count);
            Row(gen, "Wish orbs found", () => Format.Whole(s.Get(Stat.WishOrbsFound)));
            Row(gen, "Completion", () => LogUi.Pct(Completion.Of(c, st).Overall.Fraction));

            // ---- Skills table ----
            var sk = Card("Skills");
            var head = Ui.Div("stat-table-row", "stat-table-head");
            foreach (var h in new[] { "Skill", "Level", "Actions", "Time" })
                head.Add(Ui.Text(h, "stat-cell", h == "Skill" ? "stat-cell-name" : "stat-cell-num"));
            sk.Add(head);
            foreach (var skill in c.SkillList)
            {
                var id = skill.Id;
                var row = Ui.Div("stat-table-row");
                var name = Ui.Div("stat-cell", "stat-cell-name", "row");
                name.Add(Art.Sprite(Art.Skill(id), Art.Px1, skill.Name, "inline-icon"));
                name.Add(Ui.Text(skill.Name));
                row.Add(name);
                Cell(row, () => st.Level(id).ToString());
                Cell(row, () => Format.Compact(s.Get(Stat.SkillActions(id))));
                Cell(row, () => Format.Duration(s.Get(Stat.SkillSeconds(id))));
                sk.Add(row);
            }

            // ---- Combat ----
            var cb = Card("Combat");
            Row(cb, "Time fighting", () => Format.Duration(s.Get(Stat.CombatSeconds)));
            Row(cb, "Monsters killed", () => Format.Whole(Sum("combat.kills.")));
            foreach (var m in c.MonsterList)
            {
                var id = m.Id;
                Row(cb, m.Name, () => Format.Whole(s.Get(Stat.Kills(id))));
            }
            Row(cb, "Hit rate", () =>
            {
                double h = s.Get(Stat.Hits), total = h + s.Get(Stat.Misses);
                return total == 0 ? "-" : LogUi.Pct(h / total);
            });
            Row(cb, "Damage dealt", () => Format.Whole(s.Get(Stat.DamageDealt)));
            Row(cb, "Spells cast", () => Format.Whole(s.Get(Stat.SpellsCast)));
            Row(cb, "Arrows fired", () => Format.Whole(s.Get(Stat.ArrowsFired)));
            Row(cb, "Critical hits", () => Format.Whole(s.Get(Stat.Crits)));
            Row(cb, "Counter-attacks", () => Format.Whole(s.Get(Stat.Counters)));
            Row(cb, "Damage taken", () => Format.Whole(s.Get(Stat.DamageTaken)));
            Row(cb, "HP healed by lifesteal", () => Format.Whole(s.Get(Stat.HpLeeched)));
            Row(cb, "Double loot kills", () => Format.Whole(s.Get(Stat.DoubleLoot)));
            Row(cb, "Skill points spent", () => Format.Whole(s.Get(Stat.TalentRanks)));
            Row(cb, "Food eaten", () => Format.Whole(s.Get(Stat.FoodEaten)));
            Row(cb, "Deaths", () => Format.Whole(s.Get(Stat.Deaths)));
            Row(cb, "Totems used", () => Format.Whole(s.Get(Stat.TotemsUsed)));
            Row(cb, "XP from outfits", () => Format.Whole(s.Get(Stat.OutfitXp)));

            // ---- Thieving: Stature ----
            var tb = Card("Thieving");
            Row(tb, "Times caught", () => Format.Whole(s.Get(Stat.SkillFails("thieving"))));
            Row(tb, "Stature lost", () => Format.Whole(s.Get(Stat.TheftDamage)));
            Row(tb, "Knocked out", () => Format.Whole(s.Get(Stat.KnockedOut)));
            Row(tb, "Tea drunk", () => Format.Whole(s.Get(Stat.TeaDrunk)));
            Row(tb, "Stature restored by tea", () => Format.Whole(s.Get(Stat.StatureRestored)));

            // ---- Items ----
            var it = Card("Items obtained");
            bool any = false;
            foreach (var item in c.ItemList)
            {
                var id = item.Id;
                if (!Completion.HasItem(st, id)) continue;
                any = true;
                var row = Ui.Div("stat-row");
                var name = Ui.Div("row", "stat-name");
                name.Add(Art.Sprite(Art.Item(id), Art.Px1, item.Name, "inline-icon"));
                name.Add(WikiLinks.Item(c, id));
                row.Add(name);
                var v = Ui.Text("", "stat-value");
                row.Add(v);
                rows.Add(new KeyValuePair<Label, Func<string>>(v, () => Format.Whole(s.Get(Stat.ItemGained(id)))));
                it.Add(row);
            }
            if (!any) it.Add(Ui.Text("Nothing obtained yet.", "dim"));

            foreach (var r in rows) Ui.SetText(r.Key, r.Value());
        }

        double TotalXp()
        {
            double t = 0;
            foreach (var kv in game.State.Skills) t += kv.Value.Xp;
            return t;
        }

        double Sum(string prefix) { return game.State.Stats.SumPrefix(prefix); }

        VisualElement Card(string title)
        {
            var card = Ui.Div("card", "log-section");
            card.Add(Ui.Text(title.ToUpperInvariant(), "tooltip-section", "log-section-title")); // same headings as the cards
            body.Add(card);
            return card;
        }

        void Row(VisualElement card, string label, Func<string> value)
        {
            var row = Ui.Div("stat-row");
            row.Add(Ui.Text(label, "stat-name"));
            var v = Ui.Text("", "stat-value");
            row.Add(v);
            rows.Add(new KeyValuePair<Label, Func<string>>(v, value));
            card.Add(row);
        }

        void Cell(VisualElement row, Func<string> value)
        {
            var l = Ui.Text("", "stat-cell", "stat-cell-num");
            row.Add(l);
            rows.Add(new KeyValuePair<Label, Func<string>>(l, value));
        }
    }
}
