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
        /// <summary>Missing pets' "Trained ..." lines, updated in place once a second.</summary>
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
                Ui.SetText(kv.Key, "Trained " + Format.Duration(st.Stats.Get(Stat.SkillSeconds(kv.Value))) + " · average find " + GameRules.PetAverageHours + "h");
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
                var sprite = HoverCard.Attach(Art.Sprite(Art.Load("Pets", pet.Id), Art.Px3, pet.Name, "pet-sprite"), WikiKind.Pet, pet.Id);
                sprite.EnableInClassList("locked-sprite", !has);
                art.Add(sprite);
                card.Add(art);

                var body = Ui.Div("node-body");
                body.Add(Ui.Text(has ? pet.Name : "???", "node-title"));
                var skillRow = Ui.Div("row");
                skillRow.Add(Art.Sprite(Art.Skill(skill.Id), Art.Px1, skill.Name, "inline-icon"));
                skillRow.Add(Ui.Text(skill.Name + " pet", "dim", "small"));
                body.Add(skillRow);
                body.Add(Ui.Text("+" + Math.Round(pet.XpBonus * 100) + "% " + skill.Name + " XP", has ? "good-text" : "dim"));
                if (has)
                {
                    body.Add(Ui.Text("\"" + pet.Flavour + "\"", "flavour"));
                    body.Add(Ui.Text("Found " + Format.Ago(rec.FoundUtc, now) + (rec.FoundOffline ? " (while away)" : "")
                        + " after " + Format.Duration(rec.SkillSeconds) + " of " + skill.Name
                        + " (" + Format.Compact(rec.SkillActions) + " actions)", "dim", "small"));
                }
                else
                {
                    var trained = Ui.Text("", "dim", "small");
                    trainedLines.Add(new KeyValuePair<Label, string>(trained, skill.Id));
                    body.Add(trained);
                }
                card.Add(body);
                grid.Add(card);
            }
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
        readonly VisualElement detail;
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
            detail = Ui.Div("card", "item-detail");
            split.Add(detail);
            Root.Add(split);
        }

        public override void OnShow() { builtFound = -1; nextCheck = 0; }

        public override void Refresh()
        {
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
            foreach (var it in content.ItemList)
            {
                var id = it.Id;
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
            detail.Clear();
            var st = game.State;
            var content = game.Content;
            if (selected == null) { detail.Add(Ui.Text("Select an entry", "dim")); return; }
            string kind = selected.Substring(0, selected.IndexOf(':'));
            string id = selected.Substring(kind.Length + 1);

            if (kind == "item")
            {
                var it = content.Item(id);
                bool has = Completion.HasItem(st, id);
                DetailTop(Art.Item(id), has ? it.Name : "???", it.Category.ToString(), has);
                if (has) detail.Add(WikiLinks.Make(Ui.Btn("Open in wiki", null, "btn-ghost", "btn-small"), WikiKind.Item, id, null, false));
                if (has)
                {
                    detail.Add(Ui.Text("Obtained: " + Format.Whole(st.Stats.Get(Stat.ItemGained(id))), "detail-line"));
                    double sold = st.Stats.Get(Stat.ItemSold(id));
                    if (sold > 0) detail.Add(Ui.Text("Sold: " + Format.Whole(sold), "detail-line"));
                }
                detail.Add(Ui.Text("Found by", "modal-section"));
                foreach (var src in Completion.Sources(content, id)) detail.Add(Ui.Text(src, "dim"));
            }
            else if (kind == "pet")
            {
                var p = content.Pet(id);
                bool has = Completion.HasPet(st, id);
                var skill = content.Skill(p.SkillId);
                DetailTop(Art.Load("Pets", id), has ? p.Name : "???", skill.Name + " pet", has);
                detail.Add(Ui.Text("Found while training " + skill.Name + ".", "detail-line"));
                detail.Add(Ui.Text("+" + Math.Round(p.XpBonus * 100) + "% " + skill.Name + " XP", has ? "good-text" : "dim"));
            }
            else
            {
                var m = content.Monster(id);
                bool has = Completion.HasKilled(st, id);
                DetailTop(Art.Monster(id), m.Name, m.Hitpoints + " HP", has);
                detail.Add(Ui.Text("Killed: " + Format.Whole(st.Stats.Get(Stat.Kills(id))), "detail-line"));
            }
        }

        void DetailTop(Texture2D tex, string name, string sub, bool found)
        {
            var top = Ui.Div("row");
            var sprite = Art.Sprite(tex, Art.Px2, name, "log-sprite");
            sprite.EnableInClassList("locked-sprite", !found);
            top.Add(sprite);
            var col = Ui.Div("header-col");
            col.Add(Ui.Text(name, "h2"));
            col.Add(Ui.Text(found ? sub + "  ·  logged" : sub + "  ·  not yet", found ? "good-text" : "dim"));
            top.Add(col);
            detail.Add(top);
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
            Row(gen, "Time away (counted)", () => Format.Duration(s.Get(Stat.OfflineSeconds)) + " in " + Format.Whole(s.Get(Stat.OfflineSessions)) + " visits");
            Row(gen, "Profile created", () => st.CreatedUtc.ToLocalTime().ToString("d MMM yyyy"));
            Row(gen, "Total level", () => st.TotalLevel(c).ToString());
            Row(gen, "Total XP", () => Format.Whole(TotalXp()));
            Row(gen, "Items obtained", () => Format.Whole(Sum("item.gained.")));
            Row(gen, "Coins from selling", () => Format.Whole(s.Get(Stat.CoinsFromSales)));
            Row(gen, "Clicks (active play)", () => Format.Whole(Sum("skill.clicks.") + s.Get(Stat.CombatClicks)));
            Row(gen, "Pets found", () => st.Pets.Count + " / " + c.PetList.Count);
            Row(gen, "Completion", () => LogUi.Pct(Completion.Of(c, st).Overall.Fraction));

            // ---- Skills table ----
            var sk = Card("Skills");
            var head = Ui.Div("stat-table-row", "stat-table-head");
            foreach (var h in new[] { "Skill", "Level", "Actions", "Time", "XP", "Doubles", "Kept", "Clicks" })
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
                Cell(row, () => Format.Compact(st.Skill(id).Xp));
                Cell(row, () => Format.Compact(s.Get(Stat.SkillDoubles(id))));
                Cell(row, () => Format.Compact(s.Get(Stat.SkillPreserved(id))));
                Cell(row, () => Format.Compact(s.Get(Stat.SkillClicks(id))));
                sk.Add(row);
            }

            // ---- Combat ----
            var cb = Card("Combat");
            Row(cb, "Time fighting", () => Format.Duration(s.Get(Stat.CombatSeconds)));
            Row(cb, "Monsters killed", () => Format.Whole(Sum("combat.kills.")));
            foreach (var m in c.MonsterList)
            {
                var id = m.Id;
                Row(cb, "   " + m.Name, () => Format.Whole(s.Get(Stat.Kills(id))));
            }
            Row(cb, "Hit rate", () =>
            {
                double h = s.Get(Stat.Hits), total = h + s.Get(Stat.Misses);
                return total == 0 ? "-" : LogUi.Pct(h / total) + "  (" + Format.Whole(total) + " swings)";
            });
            Row(cb, "Damage dealt", () => Format.Whole(s.Get(Stat.DamageDealt)));
            Row(cb, "Spells cast", () => Format.Whole(s.Get(Stat.SpellsCast)));
            Row(cb, "Damage taken", () => Format.Whole(s.Get(Stat.DamageTaken)));
            Row(cb, "Food eaten", () => Format.Whole(s.Get(Stat.FoodEaten)) + "  (" + Format.Whole(s.Get(Stat.HpHealed)) + " HP healed)");
            Row(cb, "Deaths", () => Format.Whole(s.Get(Stat.Deaths)));
            Row(cb, "Totems used", () => Format.Whole(s.Get(Stat.TotemsUsed)) + "  (" + Format.Compact(s.Get(Stat.TotemXp)) + " bonus XP, all skills)");

            // ---- Items ----
            var it = Card("Items");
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
                rows.Add(new KeyValuePair<Label, Func<string>>(v, () =>
                {
                    double sold = s.Get(Stat.ItemSold(id));
                    return Format.Whole(s.Get(Stat.ItemGained(id))) + " obtained" + (sold > 0 ? "  ·  " + Format.Whole(sold) + " sold" : "");
                }));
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

        double Sum(string prefix)
        {
            double t = 0;
            foreach (var kv in game.State.Stats.All) if (kv.Key.StartsWith(prefix, StringComparison.Ordinal)) t += kv.Value;
            return t;
        }

        VisualElement Card(string title)
        {
            var card = Ui.Div("card", "log-section");
            card.Add(Ui.Text(title, "h2", "log-section-title"));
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
