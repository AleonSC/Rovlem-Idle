using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    public sealed partial class AchievementsPanel : Panel
    {
        // ---------------- The wall: banners, trophies and feats of the open tab ----------------

        // A banner's measures, px from its top (the art's are in ArtGen achievement_hall.py, the rest in achievements.uss).
        /// <summary>The middle of the first step's mark, and from one mark to the next: less where two rows need the room.</summary>
        const int FirstRung = 103, GapMost = 31, GapLeast = 25;
        /// <summary>Where the cloth starts (behind the rod), how far a finished one hangs past its last mark, its point, half a mark.</summary>
        const int ClothTop = 6, ClothEnd = 16, TailHigh = 32, HalfRung = 9;
        /// <summary>The room a banner takes across, the gap under a row, the feats' title, a row of them; the wall's edges.</summary>
        const int BannerWide = 80, RowGap = 6, FeatsTitle = 24, FeatHigh = 49, FeatsARow = 4, EdgeSides = 20, EdgeTop = 8;

        Carousel scroll;
        VisualElement hung;
        int perRow = 12, rungGap = GapMost;
        readonly List<Live> wallLive = new List<Live>();
        /// <summary>What can be picked on the wall, by its key, to mark the picked one.</summary>
        readonly Dictionary<string, VisualElement> spots = new Dictionary<string, VisualElement>();

        void BuildWallView()
        {
            scroll = new Carousel("panel-scroll", "achievement-scroll");
            hung = Ui.Div("achievement-wall");
            scroll.Add(hung);
            scroll.RegisterCallback<GeometryChangedEvent>(e => FitWall(e.newRect.width, e.newRect.height));
            body.Add(scroll);
        }

        /// <summary>Banners in a row by the width, and their marks closer together when the Skills tab then just fits the
        /// height (Large text). The next check builds the wall again if that changed.</summary>
        void FitWall(float width, float height)
        {
            if (!(width > 0) || !(height > 0)) return;
            scroll.EnableInClassList("narrow", width < 700); // feats two a row
            var skills = pages[AchievementBoard.Categories[0]];
            int n = skills.Ladders.Count, most = 0;
            foreach (var l in skills.Ladders) most = Math.Max(most, l.Steps.Count);
            int per = AchievementBoard.PerRow(n, (int)((width - EdgeSides) / BannerWide)), rows = (n + per - 1) / per;
            float left = height - EdgeTop - FeatsTitle - FeatHigh * ((skills.Feats.Count + FeatsARow - 1) / FeatsARow) - rows * (BannerHigh(most, 0) + RowGap);
            int gap = Mathf.FloorToInt(left / (rows * Math.Max(1, most - 1)));
            gap = portrait || gap < GapLeast ? GapMost : Math.Min(GapMost, gap); // scrolls anyway: the full size
            if (per == perRow && gap == rungGap) return;
            perRow = per;
            rungGap = gap;
            check.Reset();
        }

        static int BannerHigh(int steps, int gap) { return FirstRung + (steps - 1) * gap + ClothEnd + TailHigh; }

        /// <summary>The middle of step <paramref name="i"/>'s mark.</summary>
        int Rung(int i) { return FirstRung + i * rungGap; }

        void BuildWall()
        {
            var page = pages[tab];
            hung.Clear();
            wallLive.Clear();
            spots.Clear();
            bool skills = page.Ladders.Count > 4;
            if (skills)
            {
                for (int i = 0; i < page.Ladders.Count; i += perRow)
                {
                    var row = Ui.Div("achievement-banners");
                    for (int k = i; k < Math.Min(i + perRow, page.Ladders.Count); k++) row.Add(MakeBanner(page.Ladders[k]));
                    hung.Add(row);
                }
            }
            else
            {
                // A few big banners, beside the trophies when the tab has them.
                var row = Ui.Div("achievement-big-row");
                row.EnableInClassList("alone", page.Trophies.Count == 0);
                foreach (var l in page.Ladders)
                {
                    var big = Ui.Div("achievement-big");
                    big.Add(MakeBanner(l));
                    row.Add(big);
                }
                if (page.Trophies.Count > 0)
                {
                    var grid = Ui.Div("achievement-trophies");
                    foreach (var a in page.Trophies) grid.Add(MakeTrophy(a));
                    row.Add(grid);
                }
                hung.Add(row);
            }
            if (page.Feats.Count > 0)
            {
                hung.Add(Banner.Section("Feats", null, "achievement-feats-title"));
                var feats = Ui.Div("achievement-feats");
                foreach (var a in page.Feats) feats.Add(MakeFeat(a));
                hung.Add(feats);
            }
            MarkPick();
        }

        /// <summary>Clicking <paramref name="e"/> picks <paramref name="key"/>.</summary>
        VisualElement Spot(VisualElement e, string key)
        {
            spots[key] = e;
            Ui.OnClick(e, _ => PickSpot(key));
            return e;
        }

        /// <summary>A banner: the icon, name and action squares, a mark per step, and the cloth hanging down to the step being worked
        /// on (<see cref="AchievementLadder.Next"/>). What isn't unrolled yet is a roll at the cloth's end, so it is always
        /// right behind that step's mark. All steps done: the whole cloth, with a gold-fringed point.</summary>
        VisualElement MakeBanner(AchievementLadder l)
        {
            int next = l.Next(game.State), last = l.Steps.Count - 1;
            bool done = next > last;
            var b = Ui.Div("achievement-banner", ClothClass(l));
            b.EnableInClassList("done", done);
            b.style.height = BannerHigh(l.Steps.Count, rungGap);

            b.Add(Ui.Div("achievement-frame")); // round the hovered and the picked one
            if (next < last)
            {
                var ghost = Ui.Div("achievement-ghost"); // the length still to come
                ghost.style.height = Rung(last) + ClothEnd - ClothTop;
                b.Add(ghost);
            }
            var cloth = Ui.Div("achievement-hang");
            cloth.style.height = (done ? Rung(last) + ClothEnd : Rung(next)) - ClothTop;
            cloth.Add(Ui.Div("achievement-cloth-shade"));
            cloth.Add(Dye(Ui.Div("achievement-cloth"), l.SkillId));
            cloth.Add(Ui.Div("achievement-cloth-trim"));
            cloth.Add(Dye(Ui.Div(done ? "achievement-tail" : "achievement-roll"), l.SkillId));
            cloth.Add(Ui.Div(done ? "achievement-tail-hem" : "achievement-roll-caps"));
            b.Add(cloth);
            b.Add(Ui.Div("achievement-rod"));

            b.Add(Art.Sprite(Art.Skill(l.IconId), 0, l.Name, "achievement-banner-icon"));
            b.Add(Ui.Text(l.Name, "achievement-banner-name"));
            if (l.Counts.Count > 0)
            {
                int count = l.NextCount(game.State);
                var row = Ui.Div("achievement-counts");
                for (int i = 0; i < l.Counts.Count; i++) row.Add(Mark("achievement-square", i, count));
                b.Add(row);
            }
            for (int i = 0; i <= last; i++)
            {
                var rung = Ui.Div("achievement-rung");
                rung.style.top = Rung(i) - HalfRung;
                rung.Add(Mark("achievement-gem", i, next));
                rung.Add(Mark(Ui.Text(l.Steps[i].Mark, "achievement-rung-text"), i, next));
                b.Add(rung);
            }
            Ui.NoPicking(b);
            b.pickingMode = PickingMode.Position;
            return Spot(b, l.Id);
        }

        /// <summary>A step's mark: gold once done, gold-edged while it's the one being worked on, else dim.</summary>
        static VisualElement Mark(string cls, int i, int next) { return Mark(Ui.Div(cls), i, next); }

        static VisualElement Mark(VisualElement e, int i, int next)
        {
            e.EnableInClassList("done", i < next);
            e.EnableInClassList("now", i == next);
            return e;
        }

        /// <summary>A monster on its shield: a shape until the first kill, dimmed until its achievement, then gold-edged.</summary>
        VisualElement MakeTrophy(AchievementDef a)
        {
            bool has = Has(a);
            var t = Ui.Div("achievement-trophy");
            t.EnableInClassList("done", has);
            t.EnableInClassList("started", !has && values[a] > 0);
            var shield = Ui.Div("achievement-shield");
            var beast = Picture(a, "achievement-beast");
            beast.EnableInClassList("locked-sprite", !has && !(values[a] > 0));
            shield.Add(beast);
            t.Add(shield);
            t.Add(Banner.Plank(game.Content.Monster(a.MonsterId).Name, true, "achievement-trophy-plank"));
            t.Add(Status(a, "achievement-trophy-status", null));
            HoverCard.Attach(t, HoverExtra.Achievement, a.Id);
            return Spot(t, a.Id);
        }

        VisualElement MakeFeat(AchievementDef a)
        {
            var f = Ui.Div("achievement-feat");
            f.EnableInClassList("done", Has(a));
            f.Add(Picture(a, "achievement-feat-icon"));
            var col = Ui.Div("achievement-feat-col");
            col.Add(Ui.Text(a.Name, "achievement-feat-name"));
            col.Add(Status(a, "achievement-feat-status", a.SkillId == SkillIds.Questing ? "Quest" : "Not yet"));
            f.Add(col);
            HoverCard.Attach(f, HoverExtra.Achievement, a.Id);
            return Spot(f, a.Id);
        }

        /// <summary>"[tick] Unlocked", or how far along it is ("88 / 100"; <paramref name="open"/> for a yes or no).</summary>
        VisualElement Status(AchievementDef a, string cls, string open)
        {
            var row = Ui.Div("achievement-status", cls);
            if (Has(a))
            {
                row.Add(Art.Sprite(Art.Load("Ui", "icon_success"), 0, "Unlocked", "achievement-check"));
                row.Add(Ui.Text("Unlocked", "achievement-status-text", "good"));
                return row;
            }
            string amount = AchievementBoard.Amount(a, values[a]);
            var text = Ui.Text(amount.Length > 0 ? amount : open, "achievement-status-text");
            if (amount.Length > 0) Follow(wallLive, a, null, text);
            row.Add(text);
            return row;
        }

        /// <summary>Keeps a bar and a text on an achievement's value; sets them now.</summary>
        void Follow(List<Live> list, AchievementDef a, Bar bar, Label text, bool left = false)
        {
            var l = new Live { Def = a, Bar = bar, Text = text, Left = left };
            list.Add(l);
            Update(l);
        }

        void MarkPick()
        {
            string pick = Picked();
            foreach (var s in spots) s.Value.EnableInClassList("selected", !portrait && s.Key == pick);
        }
    }
}
