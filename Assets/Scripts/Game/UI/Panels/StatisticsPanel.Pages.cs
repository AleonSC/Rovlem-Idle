using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>What each chapter of the Statistics book writes on its pages. A new statistic is one <see cref="Row"/> on the
    /// page it belongs to.</summary>
    public sealed partial class StatisticsPanel
    {
        // Sizes in statistics.uss, needed here to know how much fits on a page. Slim and thin: narrower pages (a phone, a
        // 4:3 screen), with smaller monsters; low: a short page, with tighter rows.
        const float SlimWidth = 430, ThinWidth = 340, LowHeight = 640;
        const float HeadHeight = 24, NextHeadHeight = 38;
        const float SkillHeight = 53, LowSkillHeight = 46, ItemHeight = 42, PortraitItemHeight = 46;
        const float BarHeight = 35, LowBarHeight = 31, RecordsHeight = 115;
        const string TrainingYard = "training_yard";
        bool low;

        float MonsterHeight { get { return (roomW >= SlimWidth ? 128 : roomW >= ThinWidth ? 96 : 64) + 60; } }

        /// <summary>Lays a list out over pages: a section's title, then its rows; a page that is full goes on on the next one,
        /// under the title again.</summary>
        sealed class Flow
        {
            readonly float height;
            float used;
            string title;
            public readonly List<List<Action<VisualElement>>> Pages = new List<List<Action<VisualElement>>>();

            public Flow(float height) { this.height = height; NewPage(); }

            void NewPage() { Pages.Add(new List<Action<VisualElement>>()); used = 0; }

            void Put(float h, Action<VisualElement> write) { Pages[Pages.Count - 1].Add(write); used += h; }

            /// <summary>A section with rows <paramref name="row"/> high: never starts with no room for one of them.</summary>
            public void Section(string name, string note, float row)
            {
                title = name;
                if (used > 0 && used + NextHeadHeight + row > height) NewPage();
                Put(used > 0 ? NextHeadHeight : HeadHeight, p => p.Add(Book.Heading(name, note)));
            }

            public void Row(float h, Action<VisualElement> write)
            {
                if (used + h > height + 0.5f && Pages[Pages.Count - 1].Count > 1)
                {
                    NewPage();
                    string name = title;
                    Put(HeadHeight, p => p.Add(Book.Heading(name, "continued")));
                }
                Put(h, write);
            }
        }

        static List<Action<VisualElement>> One(Action<VisualElement> write) { return new List<Action<VisualElement>> { write }; }

        /// <summary>The open chapter's pages, each a list of what writes on it, for pages <paramref name="height"/> high.</summary>
        List<List<Action<VisualElement>>> Pages(float height)
        {
            var all = new List<List<Action<VisualElement>>>();
            switch (chapter)
            {
                case Chapter.Overview: all.Add(One(Profile)); all.Add(One(p => Records(p, height))); break;
                case Chapter.Graphs: all.Add(One(p => p.Add(graphs.XpPage))); all.Add(One(p => p.Add(graphs.CoinsPage))); break;
                case Chapter.Combat: all.Add(One(Fighting)); all.Add(One(Surviving)); break;
                case Chapter.Work: all.Add(One(Money)); all.Add(One(Trades)); break;
                case Chapter.Skills: return SkillPages(height);
                case Chapter.Monsters: return MonsterPages(height);
                default: return ItemPages(height);
            }
            return all;
        }

        // ---------------- Overview ----------------

        /// <summary>You at the work you did most, then the profile, completion, and time played and away.</summary>
        void Profile(VisualElement p)
        {
            var st = game.State;
            var c = game.Content;
            Texture2D scene = null;
            foreach (var sk in RecordBook.SkillsByTime(c, st))
                if (RecordBook.OwnSeconds(st, sk.Id) > 0 && (scene = Art.Load("Backdrops", sk.Id)) != null) break;
            VisualElement view;
            p.Add(Book.Picture(scene ?? Art.Load("Backdrops", "woodcutting"), out view, "stats-you"));
            view.Add(Art.Sprite(Art.Character("player"), 0, st.ProfileName, "book-picture-sprite"));
            p.Add(Ui.Text(st.ProfileName, "book-name"));
            p.Add(Ui.Text("Adventuring since " + st.CreatedUtc.ToLocalTime().ToString("d MMM yyyy"), "book-kind"));
            var chips = Ui.Div("book-chips");
            Chip(chips, null, () => st.TotalLevel(c), v => "Total level " + Format.Whole(v));
            Chip(chips, Art.Load("Ui", "icon_xp"), TotalXp, v => Format.Whole(v) + " xp");
            Chip(chips, Art.Skill("bank"), () => Sum("item.gained."), v => Format.Whole(v) + " items");
            p.Add(chips);

            Label title, done;
            p.Add(Book.Heading("Completion", "", out title, out done));
            var bar = new Bar("stats-completion").Ease();
            for (int i = 1; i < 4; i++) bar.Add(Ui.Div("stats-quarter", "q" + i));
            p.Add(bar);
            Live(done, () => Completion.Of(c, st).Overall.Fraction, f => { bar.Set(f); return Format.PercentDone(f); });
            var parts = Ui.Div("stats-parts");
            Part(parts, "Items", () => Completion.Of(c, st).Items);
            Part(parts, "Monsters", () => Completion.Of(c, st).Monsters);
            Part(parts, "Pets", () => Completion.Of(c, st).Pets);
            p.Add(parts);

            p.Add(Book.Heading("Time"));
            var facts = Facts(p);
            Fact(facts, "Played", () => Math.Floor(st.PlayTimeSeconds), Format.Duration);
            Fact(facts, "Away (offline)", () => Math.Floor(st.Stats.Get(Stat.OfflineSeconds)), Format.Duration);
        }

        /// <summary>Four records, then the skills by their share of your time: as many as fit, the others in one line.</summary>
        void Records(VisualElement p, float height)
        {
            var st = game.State;
            var s = st.Stats;
            var c = game.Content;
            p.Add(Book.Heading("Records"));
            var facts = Facts(p);
            Record(facts, "Clicks", Art.Load("Cursors", "cursor_gauntlet"), () => Sum("skill.clicks.") + s.Get(Stat.CombatClicks));
            Record(facts, "Wish orbs found", Art.Item("wish_orb_1"), () => s.Get(Stat.WishOrbsFound));
            Record(facts, "Pets found", Art.Skill("pets"), () => st.Pets.Count, "/ " + c.PetList.Count);
            Record(facts, "Achievements", Art.Skill("achievements"), () => st.Achievements.Count, "/ " + c.AchievementList.Count);

            var trained = RecordBook.SkillsByTime(c, st).FindAll(sk => RecordBook.OwnSeconds(st, sk.Id) > 0);
            Func<double> total = () => { double t = 0; foreach (var sk in c.SkillList) t += RecordBook.OwnSeconds(st, sk.Id); return t; };
            Label title, note;
            p.Add(Book.Heading("Where your time went", "", out title, out note));
            Live(note, () => Math.Floor(total()), v => v > 0 ? Format.Duration(v) + " trained" : "");
            if (trained.Count == 0)
            {
                p.Add(Ui.Text("Train a skill and its share of your time shows here.", "book-none"));
                return;
            }
            int fit = Mathf.Max(3, Mathf.FloorToInt((height - HeadHeight - RecordsHeight - NextHeadHeight) / (low ? LowBarHeight : BarHeight)));
            int shown = trained.Count <= fit ? trained.Count : fit - 1;
            Func<double> most = () => RecordBook.OwnSeconds(st, trained[0].Id);
            for (int i = 0; i < shown; i++)
            {
                var id = trained[i].Id;
                HoverCard.Attach(BarRow(p, Art.Skill(id), trained[i].Name, () => RecordBook.OwnSeconds(st, id), most, total, Format.Duration), WikiKind.Skill, id);
            }
            if (shown < trained.Count)
                BarRow(p, null, trained.Count - shown + " others", () =>
                {
                    double t = 0;
                    for (int i = shown; i < trained.Count; i++) t += RecordBook.OwnSeconds(st, trained[i].Id);
                    return t;
                }, null, total, Format.Duration);
        }

        // ---------------- Skills ----------------

        List<List<Action<VisualElement>>> SkillPages(float height)
        {
            var skills = RecordBook.SkillsByTime(game.Content, game.State);
            var flow = SkillFlow(skills, height, SkillHeight);
            tightSkills = false;
            // A little tighter if that keeps the wide book to one spread.
            if (!portrait && flow.Pages.Count > 2)
            {
                var tight = SkillFlow(skills, height, LowSkillHeight);
                if (tight.Pages.Count <= 2) { tightSkills = true; return tight.Pages; }
            }
            return flow.Pages;
        }

        bool tightSkills;

        Flow SkillFlow(List<SkillDef> skills, float height, float row)
        {
            var flow = new Flow(height);
            flow.Section("Skills", skills.Count + ", most trained first", row);
            foreach (var sk in skills) { var skill = sk; flow.Row(row, p => SkillRow(p, skill)); }
            return flow;
        }

        /// <summary>A skill: icon in its colour, name, actions and time, progress to the next level, and its level.</summary>
        void SkillRow(VisualElement p, SkillDef sk)
        {
            var st = game.State;
            var id = sk.Id;
            var color = Theme.Ink(sk);
            var row = Ui.Div("stats-skill");
            row.EnableInClassList("tight", tightSkills);
            var well = Ui.Div("stats-skill-well");
            well.style.borderTopColor = color;
            well.style.borderRightColor = color;
            well.style.borderBottomColor = color;
            well.style.borderLeftColor = color;
            well.Add(Art.Sprite(Art.Skill(id), Art.Px1, sk.Name));
            row.Add(well);
            var col = Ui.Div("stats-skill-col");
            var line = Ui.Div("stats-skill-line");
            line.Add(Ui.Text(sk.Name, "stats-skill-name"));
            var meta = Ui.Text("", "stats-skill-meta");
            line.Add(meta);
            col.Add(line);
            var bar = new Bar("stats-skill-bar").Ease();
            bar.SetColor(color);
            col.Add(bar);
            row.Add(col);
            var lvl = Ui.Div("stats-skill-level");
            lvl.Add(Ui.Text("LEVEL", "stats-skill-cap"));
            var num = Ui.Text("", "stats-skill-num");
            lvl.Add(num);
            row.Add(lvl);
            long stamp = 0;
            live.Add(() =>
            {
                var ss = st.Skill(id);
                double n = st.Stats.Get(Stat.SkillActions(id)), secs = Math.Floor(st.Stats.Get(Stat.SkillSeconds(id)));
                bar.Set(XpTable.ProgressToNext(ss.Xp));
                if (!new Stamp().Add((long)ss.Level).Add(n).Add(secs).Add(ss.Xp <= 0).Changed(ref stamp)) return;
                Ui.SetText(num, ss.Level.ToString());
                Ui.SetText(meta, n <= 0 && secs <= 0 ? "" : Format.Compact(n) + (n == 1 ? " action  ·  " : " actions  ·  ") + Format.Duration(secs));
                row.EnableInClassList("untrained", ss.Xp <= 0 && n <= 0);
            });
            HoverCard.Attach(row, WikiKind.Skill, id);
            p.Add(row);
        }

        // ---------------- Combat ----------------

        string FoeId()
        {
            var foe = RecordBook.MostFought(game.Content, game.State);
            return foe == null ? "" : foe.Id;
        }

        /// <summary>The room for the monster's picture beside you, px (statistics.uss .stats-fight's min-height, less the caption).</summary>
        const int FoeTall = 150;

        /// <summary>You and the monster you fought most, where it lives, then what you did to them all.</summary>
        void Fighting(VisualElement p)
        {
            var st = game.State;
            var s = st.Stats;
            var c = game.Content;
            var foe = RecordBook.MostFought(c, st);
            builtFoe = FoeId();
            var area = foe != null ? c.AreaOf(foe.Id) : null;
            var dungeon = foe != null ? c.DungeonOf(foe.Id) : null;
            VisualElement view;
            p.Add(Book.Picture(Art.Load("CombatBackdrops", area != null ? area.Id : dungeon != null ? dungeon.Id : TrainingYard), out view, "stats-fight"));
            var pair = Ui.Div("stats-fighters");
            pair.Add(Art.Sprite(Art.Character("player"), 0, st.ProfileName, "stats-fighter"));
            var stands = foe != null ? Beast.Standing(foe.Id, FoeTall, "stats-foe") : null;
            if (stands != null) pair.Add(stands);
            view.Add(pair);
            var caption = Ui.Div("stats-caption");
            caption.Add(Ui.Text(foe != null ? "Most fought: " + foe.Name : "No fights yet", "stats-caption-text"));
            if (foe != null)
            {
                var n = Ui.Text("", "stats-caption-text");
                caption.Add(n);
                var id = foe.Id;
                Live(n, () => s.Get(Stat.Kills(id)), v => Format.Whole(v) + (v == 1 ? " kill" : " kills"));
            }
            view.Add(caption);

            p.Add(Book.Heading("Fighting"));
            var facts = Facts(p);
            Fact(facts, "Time fighting", () => Math.Floor(s.Get(Stat.CombatSeconds)), Format.Duration);
            Fact(facts, "Killed", () => Sum("combat.kills."), Whole);
            Fact(facts, "Hit rate", () =>
            {
                double h = s.Get(Stat.Hits), total = h + s.Get(Stat.Misses);
                return total == 0 ? -1 : h / total;
            }, v => v < 0 ? "-" : Format.PercentDone(v));
            Row(p, "Damage dealt", Stat.DamageDealt);
            Row(p, "Critical hits", Stat.Crits);
            Row(p, "Abilities used", Stat.AbilitiesUsed);
            Row(p, "Enemies stunned", Stat.Stuns);
            Row(p, "Counter-attacks", Stat.Counters);
            Row(p, "Spells cast", Stat.SpellsCast);
            Row(p, "Arrows fired", Stat.ArrowsFired);
            Row(p, "Shots and casts that cost nothing", Stat.AmmoSaved);
            Row(p, "Double loot kills", Stat.DoubleLoot);
            Row(p, "Scouting reports used", Stat.ReportsUsed);
            Row(p, "Skill points spent", Stat.TalentRanks);
            Row(p, "Dungeon runs cleared", Stat.DungeonRunsTotal);
            Row(p, "Slayer tasks done", Stat.SlayerTasks);
        }

        void Surviving(VisualElement p)
        {
            var st = game.State;
            var s = st.Stats;
            p.Add(Book.Heading("Staying alive"));
            var facts = Facts(p);
            Fact(facts, "Damage taken", () => s.Get(Stat.DamageTaken), Whole, Art.Skill("hitpoints"));
            Fact(facts, "Deaths", () => s.Get(Stat.Deaths), Whole, Art.Skill("hall"));
            Row(p, "Hits your ward took", Stat.HitsWarded);
            Row(p, "HP healed by lifesteal", Stat.HpLeeched);
            Row(p, "Food eaten", Stat.FoodEaten);
            Row(p, "Bites saved by Light Eater", Stat.FoodSaved);
            Row(p, "Killing blows lived through", Stat.Undying);
            p.Add(Book.Heading("Supplies"));
            Row(p, "Totems used", Stat.TotemsUsed);
            Row(p, "Potions drunk", Stat.PotionsDrunk);
            Row(p, "Potion doses used", Stat.PotionDoses);
            p.Add(Book.Heading("How you fight", "time in each style"));
            Func<double> total = () => { double t = 0; foreach (var id in CombatStyle.Skills) t += s.Get(Stat.SkillSeconds(id)); return t; };
            Func<double> most = () => { double t = 0; foreach (var id in CombatStyle.Skills) t = Math.Max(t, s.Get(Stat.SkillSeconds(id))); return t; };
            foreach (var style in CombatStyle.Skills)
            {
                var id = style;
                HoverCard.Attach(BarRow(p, Art.Skill(id), game.Content.Skill(id).Name, () => s.Get(Stat.SkillSeconds(id)), most, total, Format.Duration), WikiKind.Skill, id);
            }
        }

        // ---------------- Monsters ----------------

        /// <summary>Three to a row, the Training Yard's dummies on their own; a shadow until the first kill.</summary>
        List<List<Action<VisualElement>>> MonsterPages(float height)
        {
            var c = game.Content;
            var flow = new Flow(height);
            MonsterRows(flow, "Monsters killed", Format.Whole(Sum("combat.kills.")) + " in all", c.MonsterList.FindAll(m => !InYard(m)));
            MonsterRows(flow, c.Area(TrainingYard).Name, "", c.MonsterList.FindAll(InYard));
            return flow.Pages;
        }

        bool InYard(MonsterDef m)
        {
            var a = game.Content.AreaOf(m.Id);
            return a != null && a.Id == TrainingYard;
        }

        void MonsterRows(Flow flow, string title, string note, List<MonsterDef> monsters)
        {
            if (monsters.Count == 0) return;
            float h = MonsterHeight;
            flow.Section(title, note, h);
            for (int i = 0; i < monsters.Count; i += 3)
            {
                int from = i;
                flow.Row(h, p =>
                {
                    var row = Ui.Div("stats-monsters");
                    for (int k = from; k < from + 3; k++) row.Add(k < monsters.Count ? MonsterTile(monsters[k]) : Ui.Div("stats-monster", "none"));
                    Ui.MarkEnds(row);
                    p.Add(row);
                });
            }
        }

        VisualElement MonsterTile(MonsterDef m)
        {
            var id = m.Id;
            var t = Ui.Div("stats-monster");
            t.Add(Art.Sprite(Art.Monster(id), 0, m.Name, "stats-monster-art"));
            t.Add(Ui.Text(m.Name, "stats-monster-name"));
            var n = Ui.Text("", "stats-monster-kills");
            t.Add(n);
            Live(n, () => game.State.Stats.Get(Stat.Kills(id)), v =>
            {
                t.EnableInClassList("unmet", v <= 0);
                return v <= 0 ? "not yet" : Format.Whole(v) + " killed";
            });
            HoverCard.Attach(t, WikiKind.Monster, id);
            return t;
        }

        // ---------------- Work ----------------

        /// <summary>Coins in and out, hired help, and the XP that came on top of the training.</summary>
        void Money(VisualElement p)
        {
            var st = game.State;
            var s = st.Stats;
            Func<double> paid = () => { double t = 0; foreach (var x in RecordBook.PaidFor(st)) t += x.Coins; return t; };
            p.Add(Book.Heading("Coins"));
            var facts = Facts(p);
            Record(facts, "From selling", Art.Item("coins"), () => s.Get(Stat.CoinsFromSales));
            Record(facts, "Paid out", Art.Skill("shop"), paid);
            p.Add(Book.Heading("Where they went"));
            Func<double> most = () => { double t = 0; foreach (var x in RecordBook.PaidFor(st)) t = Math.Max(t, x.Coins); return t; };
            foreach (var x in RecordBook.PaidFor(st))
            {
                var key = x.StatKey;
                Texture2D icon;
                string name = SpentOn(key, out icon);
                var row = BarRow(p, icon, name, () => RecordBook.PaidFor(st).Find(y => y.StatKey == key).Coins, most, paid, Format.Compact);
                row.AddToClassList("coins");
                if (key == null) HoverCard.Hint(row, "The shop, the Trading Post, rank fees and the Reaper's tolls");
            }
            p.Add(Book.Heading("Hired help"));
            Row(p, "Overtime booked", Stat.OvertimeShifts, Hours);
            Row(p, "Temp workers booked", Stat.TempWorkerHours, Hours);
            Row(p, "Foreman trips", Stat.ForemanTripsTotal);
            p.Add(Book.Heading("Bonus XP", "on top of what you trained"));
            Row(p, "Outfits", Stat.OutfitXp);
            Row(p, "Skill proficiency", Stat.ProficiencyXp);
            Row(p, "Jewellery", Stat.JewelleryXp);
            Row(p, "Potions", Stat.PotionXp);
        }

        static readonly Func<double, string> Hours = v => Format.Whole(v) + "h";

        static string SpentOn(string statKey, out Texture2D icon)
        {
            switch (statKey)
            {
                case Stat.OvertimeCoins: icon = Art.Load("Upgrades", "worker2"); return "Overtime";
                case Stat.TempWorkerCoins: icon = Art.Load("Upgrades", "worker3"); return "Temp workers";
                case Stat.PetTrainingCoins: icon = Art.Skill("pets"); return "Pet training";
                case Stat.QueueHourCoins: icon = Art.Skill("queue"); return "Queue hours";
                case Stat.DecorCoins: icon = Art.Skill("home"); return "Home decor";
                default: icon = Art.Skill("shop"); return "Shop and fees";
            }
        }

        /// <summary>What each trade counts besides its actions.</summary>
        void Trades(VisualElement p)
        {
            var box = Ui.Div("stats-trades");
            box.Add(Book.Heading("Trades"));
            Trade(box, "thieving");
            Row(box, "Times caught", Stat.SkillFails("thieving"));
            Row(box, "Stature lost", Stat.TheftDamage);
            Row(box, "Knocked out", Stat.KnockedOut);
            Row(box, "Tea drunk", Stat.TeaDrunk);
            Row(box, "Stature restored by tea", Stat.StatureRestored);
            Trade(box, "devotion");
            Row(box, "Incense sticks lit", Stat.IncenseLit);
            Row(box, "Actions with incense", Stat.IncenseActions);
            Row(box, "Animals dedicated", Stat.AnimalsDedicated);
            Row(box, "Time in Rites", Stat.RiteSeconds, v => Format.Duration(Math.Floor(v)));
            Trade(box, "farming");
            Row(box, "Compost made", Stat.CompostMade);
            Row(box, "Plantings composted", Stat.CompostUsed);
            Trade(box, "husbandry");
            Row(box, "Animals cared for", Stat.AnimalCare);
            Trade(box, "foraging");
            Row(box, "Junk found", () => Sum("skill.junk."), Whole);
            Trade(box, Bait.SkillId);
            Row(box, "Bait used", Stat.BaitUsed);
            Row(box, "Catches made quicker by bait", Stat.BaitedCatches);
            Trade(box, Omens.SkillId);
            Row(box, "Omens charged", Stat.OmensCharged);
            Row(box, "Omens come true", Stat.OmensTrue);
            Trade(box, "sailing");
            Row(box, "Sea charts used", Stat.SuppliesUsed);
            Ui.MarkEnds(box);
            p.Add(box);
        }

        void Trade(VisualElement p, string skillId)
        {
            var h = Ui.Div("stats-trade");
            var name = game.Content.Skill(skillId).Name;
            h.Add(Art.Sprite(Art.Skill(skillId), 0, name, "stats-trade-icon"));
            h.Add(Ui.Text(name, "stats-trade-name"));
            p.Add(h);
        }

        // ---------------- Items ----------------

        /// <summary>Every item obtained so far, and how many.</summary>
        List<List<Action<VisualElement>>> ItemPages(float height)
        {
            var st = game.State;
            var c = game.Content;
            var found = Completion.Of(c, st).Items;
            builtItems = found.Found;
            float h = portrait ? PortraitItemHeight : ItemHeight;
            var flow = new Flow(height);
            flow.Section("Items obtained", Format.Whole(found.Found) + " of " + Format.Whole(found.Total) + " found", h);
            bool any = false;
            foreach (var item in c.ItemList)
            {
                var id = item.Id;
                if (!Completion.HasItem(st, id)) continue;
                any = true;
                flow.Row(h, p =>
                {
                    var row = Ui.Div("stats-row", "stats-item");
                    row.Add(Art.Sprite(Art.Item(id), Art.Px1, id));
                    row.Add(WikiLinks.Item(c, id, "stats-row-name"));
                    row.Add(Book.Dots());
                    var v = Ui.Text("", "stats-row-value");
                    row.Add(v);
                    Live(v, () => st.Stats.Get(Stat.ItemGained(id)), Whole);
                    p.Add(row);
                });
            }
            if (!any) flow.Row(h, p => p.Add(Ui.Text("Nothing obtained yet.", "book-none")));
            return flow.Pages;
        }

        // ---------------- Parts ----------------

        double TotalXp()
        {
            double t = 0;
            foreach (var kv in game.State.Skills) t += kv.Value.Xp;
            return t;
        }

        double Sum(string prefix) { return game.State.Stats.SumPrefix(prefix); }

        void Live(Label l, Func<double> value, Func<double, string> text, VisualElement row = null)
        {
            texts.Add(new LiveText { Label = l, Value = value, Text = text, Row = row });
        }

        static VisualElement Facts(VisualElement p)
        {
            var facts = Ui.Div("book-facts");
            p.Add(facts);
            return facts;
        }

        void Fact(VisualElement facts, string label, Func<double> value, Func<double, string> text, Texture2D icon = null)
        {
            Label v, note;
            Book.Fact(facts, label, icon, out v, out note);
            Live(v, value, text);
        }

        /// <summary>A bigger fact with a picture beside it, two to a line; <paramref name="of"/>: "/ 24".</summary>
        void Record(VisualElement facts, string label, Texture2D icon, Func<double> value, string of = null)
        {
            var cell = Ui.Div("book-fact", "stats-record");
            cell.Add(Art.Sprite(icon, 0, label, "stats-record-icon"));
            var col = Ui.Div("stats-record-col");
            col.Add(Ui.Text(label.ToUpperInvariant(), "book-fact-label"));
            var line = Ui.Div("stats-record-line");
            var v = Ui.Text("", "book-fact-value");
            line.Add(v);
            if (of != null) line.Add(Ui.Text(of, "stats-record-of"));
            col.Add(line);
            cell.Add(col);
            facts.Add(cell);
            Live(v, value, Whole);
        }

        void Chip(VisualElement chips, Texture2D icon, Func<double> value, Func<double, string> text)
        {
            var chip = Ui.Div("book-chip");
            if (icon != null) chip.Add(Art.Sprite(icon, 0, "", "book-chip-icon"));
            var t = Ui.Text("", "book-chip-text");
            chip.Add(t);
            chips.Add(chip);
            Live(t, () => Math.Floor(value()), text);
        }

        void Part(VisualElement parts, string name, Func<CompletionPart> part)
        {
            var box = Ui.Div("stats-part");
            box.Add(Ui.Text(name, "stats-part-text"));
            var n = Ui.Text("", "stats-part-found");
            box.Add(n);
            var of = Ui.Text("", "stats-part-text");
            box.Add(of);
            parts.Add(box);
            Live(n, () => part().Found, Whole);
            Live(of, () => part().Total, v => "/ " + Format.Whole(v));
        }

        /// <summary>A "name ..... value" line reading one counter.</summary>
        void Row(VisualElement p, string label, string statKey, Func<double, string> text = null)
        {
            Row(p, label, () => game.State.Stats.Get(statKey), text ?? Whole);
        }

        void Row(VisualElement p, string label, Func<double> value, Func<double, string> text)
        {
            var row = Ui.Div("stats-row");
            row.Add(Ui.Text(label, "stats-row-name"));
            row.Add(Book.Dots());
            var v = Ui.Text("", "stats-row-value");
            row.Add(v);
            p.Add(row);
            Live(v, value, text, row);
        }

        /// <summary>A name, a bar as long as its share of <paramref name="most"/> (none without it), its value, and its share
        /// of <paramref name="total"/>.</summary>
        VisualElement BarRow(VisualElement p, Texture2D icon, string name, Func<double> value, Func<double> most, Func<double> total, Func<double, string> text)
        {
            var row = Ui.Div("stats-bar-row");
            row.Add(icon != null ? Art.Sprite(icon, 0, name, "stats-bar-icon") : Ui.Div("stats-bar-icon"));
            row.Add(Ui.Text(name, "stats-bar-name"));
            row.EnableInClassList("rest", icon == null);
            var track = Ui.Div("stats-bar-track");
            var fill = Ui.Div("stats-bar-fill");
            if (most != null) track.Add(fill);
            row.Add(track);
            var v = Ui.Text("", "stats-bar-value");
            row.Add(v);
            var share = Ui.Text("", "stats-bar-share");
            row.Add(share);
            p.Add(row);
            Live(v, () => Math.Floor(value()), text);
            long stamp = 0;
            live.Add(() =>
            {
                double n = value(), all = total(), top = most != null ? most() : 0;
                if (!new Stamp().Add(n).Add(all).Add(top).Changed(ref stamp)) return;
                if (most != null) fill.style.width = Length.Percent(top > 0 ? (float)(n / top * 100) : 0);
                Ui.SetText(share, all > 0 && n > 0 ? StatsGraphs.Share(n / all) : "");
            });
            return row;
        }
    }
}
