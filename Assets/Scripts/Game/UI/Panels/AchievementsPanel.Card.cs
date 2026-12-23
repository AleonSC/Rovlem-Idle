using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    public sealed partial class AchievementsPanel : Panel
    {
        // ---------------- The right column: the picked one's card, and Next up ----------------

        const int NextMost = 8, NextMostPortrait = 3;
        /// <summary>A Next up row's height (achievements.uss).</summary>
        const float NextRowHigh = 40f;

        VisualElement side, pickBody, nextCard, nextList;
        Label pickLevel;
        AchievementLadder pickLadder;
        long nextStamp;
        readonly List<Live> pickLive = new List<Live>(), nextLive = new List<Live>();
        readonly List<VisualElement> nextRows = new List<VisualElement>();

        void BuildSide()
        {
            side = Ui.Div("achievement-side");
            var pickCard = Banner.Card("achievement-pick");
            pickBody = Ui.Div("achievement-pick-body");
            pickCard.Add(pickBody);
            side.Add(pickCard);
            nextCard = Banner.Card("achievement-next", "dim");
            nextCard.Add(Banner.Section("Next up", "closest first", "achievement-next-title"));
            nextList = Ui.Div("achievement-next-list");
            nextList.RegisterCallback<GeometryChangedEvent>(e => FitNext());
            nextCard.Add(nextList);
            side.Add(nextCard);
            body.Add(side);
        }

        // ---- Picking ----

        /// <summary>The open tab's pick: the last one, or where its closest unfinished one is, or its first banner.</summary>
        string Picked()
        {
            string key;
            if (picks.TryGetValue(tab, out key)) return key;
            var next = AchievementBoard.NextUp(game.Content, game.State, a => values[a], int.MaxValue).Find(a => a.Category == tab);
            var page = pages[tab];
            key = next != null ? KeyOf(next) : page.Ladders.Count > 0 ? page.Ladders[0].Id : null;
            if (key != null) picks[tab] = key;
            return key;
        }

        void PickSpot(string key)
        {
            picks[tab] = key;
            if (portrait) { OpenPopup(key); return; }
            MarkPick();
            BuildPick();
        }

        void BuildPick()
        {
            if (portrait) return;
            pickBody.Clear();
            pickLive.Clear();
            FillPick(pickBody, Picked(), pickLive);
        }

        /// <summary>Portrait: the card as a popup, redone when something in it changes.</summary>
        void OpenPopup(string key)
        {
            var ladder = Ladder(key);
            var a = game.Content.Achievement(key);
            var shown = ladder != null ? Both(ladder) : new List<AchievementDef> { a };
            var content = Ui.Div("achievement-pick-body");
            Func<long> now = () =>
            {
                var s = new Stamp();
                foreach (var x in shown) s = s.Add(Has(x)).Add(x.Value(game.State));
                long stamp = 0;
                s.Changed(ref stamp);
                return stamp;
            };
            Action<VisualElement> fill = into =>
            {
                foreach (var x in shown) values[x] = x.Value(game.State);
                FillPick(into, key, new List<Live>());
            };
            fill(content);
            var layer = Popup.Open(Root, ladder != null ? ladder.Name : a.Name, content, "achievement-popup");
            Popup.Live(layer, content, now, fill);
        }

        AchievementLadder Ladder(string id) { return game.Content.AchievementLadders.Find(l => l.Id == id); }

        static List<AchievementDef> Both(AchievementLadder l)
        {
            var all = new List<AchievementDef>(l.Steps);
            all.AddRange(l.Counts);
            return all;
        }

        /// <summary>A banner's card: icon and level, "2 / 8 unlocked", then a line per step. A trophy's or feat's: its one line.</summary>
        void FillPick(VisualElement card, string key, List<Live> live)
        {
            pickLadder = Ladder(key);
            pickLevel = null;
            var single = pickLadder == null ? game.Content.Achievement(key) : null;
            if (pickLadder == null && single == null) return;
            var head = Ui.Div("achievement-pick-head");
            var frame = Banner.Frame(single != null ? Picture(single) : Art.Sprite(Art.Skill(pickLadder.IconId), 0, pickLadder.Name), "achievement-pick-frame");
            if (pickLadder != null && pickLadder.SkillId != null)
            {
                pickLevel = Banner.Tag("", "small", "achievement-pick-level");
                frame.Add(pickLevel);
                UpdateLevel();
            }
            head.Add(frame);
            var col = Ui.Div("achievement-pick-col");
            head.Add(col);
            card.Add(head);
            if (single != null)
            {
                col.Add(Ui.Text(single.Name, "achievement-pick-name"));
                col.Add(Ui.Text(single.MonsterId != null ? "Trophy" : "Feat", "achievement-pick-count"));
                card.Add(Banner.Section("To unlock", null, "achievement-pick-section"));
                card.Add(Line(single, single.Description, null, "achievement-gem", !Has(single), live));
                return;
            }
            var all = Both(pickLadder);
            col.Add(Ui.Text(pickLadder.Name, "achievement-pick-name"));
            col.Add(Ui.Text(all.FindAll(Has).Count + " / " + all.Count + " unlocked", "achievement-pick-count"));
            card.Add(Banner.Section(pickLadder.SkillId != null ? "Levels" : "Steps", null, "achievement-pick-section"));
            Lines(card, pickLadder.Steps, pickLadder.Next(game.State), "achievement-gem", live);
            if (pickLadder.Counts.Count == 0) return;
            card.Add(Banner.Section("Actions", null, "achievement-pick-section"));
            Lines(card, pickLadder.Counts, pickLadder.NextCount(game.State), "achievement-square", live);
        }

        void Lines(VisualElement card, List<AchievementDef> steps, int next, string mark, List<Live> live)
        {
            for (int i = 0; i < steps.Count; i++)
            {
                var a = steps[i];
                card.Add(Line(a, a.Step ?? a.Name, a.SkillId != null && a.Unit == "level" ? "level " + a.Mark : null, mark, i == next, live));
            }
        }

        /// <summary>One step: its mark, name, and the coins it pays or the date it was unlocked; a bar while it's being worked on.</summary>
        VisualElement Line(AchievementDef a, string name, string note, string mark, bool now, List<Live> live)
        {
            DateTime when;
            bool has = game.State.Achievements.TryGetValue(a.Id, out when);
            var line = Ui.Div("achievement-line", ClothClass(a.Ladder));
            line.EnableInClassList("done", has);
            line.EnableInClassList("now", now);
            line.Add(Mark(mark, has ? 0 : 1, now || has ? 1 : 2));
            var col = Ui.Div("achievement-line-col");
            var top = Ui.Div("achievement-line-top");
            top.Add(Ui.Text(name, "achievement-line-name"));
            if (note != null) top.Add(Ui.Text(note, "achievement-line-note"));
            var end = Ui.Div("achievement-line-end");
            if (has)
            {
                end.Add(Art.Sprite(Art.Load("Ui", "icon_success"), 0, "Unlocked", "achievement-check"));
                end.Add(Ui.Text(when.ToLocalTime().ToString("d MMM yyyy"), "achievement-line-date"));
            }
            else if (a.RewardCoins > 0)
            {
                end.Add(Art.Sprite(Art.Item(ItemIds.Coins), 0, "Coins", "achievement-line-coin"));
                end.Add(Ui.Text(Format.Compact(a.RewardCoins), "achievement-line-pay"));
            }
            top.Add(end);
            col.Add(top);
            if (now && AchievementBoard.Amount(a, 0).Length > 0)
            {
                var row = Ui.Div("achievement-line-progress");
                var bar = new Bar("achievement-bar");
                if (a.SkillId != null) bar.SetColor(Theme.Skill(a.SkillId));
                row.Add(bar);
                var text = Ui.Text("", "achievement-line-amount");
                row.Add(text);
                Follow(live, a, bar, text);
                col.Add(row);
            }
            line.Add(col);
            return line;
        }

        void UpdateLevel()
        {
            if (pickLevel != null) Ui.SetText(pickLevel, "LV " + game.State.Level(pickLadder.SkillId));
        }

        // ---- Next up ----

        void RefreshNext()
        {
            var next = AchievementBoard.NextUp(game.Content, game.State, a => values[a], portrait ? NextMostPortrait : NextMost);
            var sig = new Stamp().Add(next.Count);
            foreach (var a in next) sig = sig.Add(a);
            if (!sig.Changed(ref nextStamp)) { Update(nextLive); return; }
            nextList.Clear();
            nextLive.Clear();
            nextRows.Clear();
            foreach (var a in next)
            {
                var row = NextRow(a);
                nextRows.Add(row);
                nextList.Add(row);
            }
            Ui.Show(nextCard, next.Count > 0);
            FitNext();
        }

        /// <summary>Landscape: as many whole rows as fit under the picked card.</summary>
        void FitNext()
        {
            float h = nextList.layout.height;
            int fit = portrait || !(h > 0) ? nextRows.Count : (int)(h / NextRowHigh);
            for (int i = 0; i < nextRows.Count; i++) nextRows[i].EnableInClassList("cut", i >= fit);
        }

        /// <summary>One of the closest: its icon in a well edged in the skill's colour, what's left, a bar. A click opens it.</summary>
        VisualElement NextRow(AchievementDef a)
        {
            var row = Ui.Div("achievement-next-row", ClothClass(a.Ladder));
            var well = Banner.Well(Picture(a), "achievement-next-well");
            var bar = new Bar("achievement-bar");
            if (a.SkillId != null)
            {
                var c = Theme.Skill(a.SkillId);
                var s = well.style;
                s.borderTopColor = s.borderBottomColor = s.borderLeftColor = s.borderRightColor = c;
                bar.SetColor(c);
            }
            row.Add(well);
            var col = Ui.Div("achievement-next-col");
            var top = Ui.Div("achievement-next-top");
            top.Add(Ui.Text(a.Name, "achievement-next-name"));
            var left = Ui.Text("", "achievement-next-left");
            top.Add(left);
            col.Add(top);
            col.Add(bar);
            row.Add(col);
            Follow(nextLive, a, bar, left, true);
            HoverCard.Attach(row, HoverExtra.Achievement, a.Id);
            Ui.OnClick(row, e =>
            {
                Open(a.Category, KeyOf(a));
                if (portrait) OpenPopup(KeyOf(a));
            });
            return row;
        }
    }
}
