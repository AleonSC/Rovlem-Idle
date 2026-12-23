using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Daily tasks page (sidebar → Activity): the adventurers' guild's notice board. The title hangs on it with the time until
    /// new tasks, today's three tasks are parchments pinned to it (well icon, bar, progress; the pay until a task is ready,
    /// then the Claim ribbon, then a DONE stamp), and the bonus is a plank with a wax seal per task claimed.
    /// Rules are in <see cref="Dailies"/>. The board is drawn on its own (Tools/ArtGen notices.py "board_*";
    /// <see cref="PlaceBoard"/>; mockups/daily-board), or, with Settings.LivingBackdrops on, in the guild hall in living light
    /// (living_daily.py, "daily_living_&lt;look&gt;", upright in portrait; <see cref="PlaceNotes"/>). Look: Styles/cosmetics.uss.
    /// </summary>
    public sealed class DailyPanel : Panel
    {
        readonly Game game;
        readonly Toasts toasts;
        readonly Label resetText, bonusText, bonusPay;
        readonly VisualElement head, list, body, seals, bonusRibbon;
        readonly Carousel scroll;
        /// <summary>The board on its own, behind the head and the list, and the row of old notices at its foot (upright pages).</summary>
        readonly VisualElement board, scraps;
        readonly List<Row> rows = new List<Row>();
        int builtDay = -2;
        long stamp;
        float nextCheck;
        /// <summary>The guild hall's layer, and its loops (wide, tall), each made the first time it shows.</summary>
        readonly VisualElement hall, hallWide, hallTall;
        LivingLooks wideLooks, tallLooks;
        bool portrait, wideTried, tallTried;
        /// <summary>living: the guild hall is showing, so the notices hang on its board. columns: the papers are side by side.</summary>
        bool living, columns;
        /// <summary>The free cork in the scenes (Tools/ArtGen living_daily.py WIDE and TALL), scene px: the wide one from
        /// under its painted notices, the tall one's top is the page's.</summary>
        static readonly Rect CorkWide = new Rect(74, 53, 333, 153), CorkTall = new Rect(12, 0, 120, 156);
        /// <summary>UI px three notices side by side need, their bonus plank included (cosmetics.uss .daily-columns), and
        /// the widest a stacked one gets.</summary>
        const float ColumnsWidth = 930f, ColumnsHeight = 400f, StripMax = 560f;
        /// <summary>Where the title plank hangs in the wide scene, scene px: just under the board's top frame.</summary>
        const float HeadWide = 17f;
        float bodyWidth = -1f, bodyTop = -1f, headTop;
        /// <summary>The paper's tint at each look (DayLight.Night .. Dusk): only a little, so it stays easy to read.</summary>
        static readonly Color[] PaperTint = { new Color(0.92f, 0.9f, 0.89f), new Color(0.98f, 0.95f, 0.93f), Color.white, new Color(1f, 0.94f, 0.88f) };
        Color paper = Color.white;
        /// <summary>From the edge of the board on its own to what hangs on it, px: x above, y at each side, z below. With the papers
        /// side by side, stacked, and upright.</summary>
        static readonly Vector3 AroundColumns = new Vector3(27f, 63f, 45f), AroundStrips = new Vector3(24f, 42f, 40f), AroundTall = new Vector3(14f, 30f, 34f);
        /// <summary>The height the row of old notices adds to an upright board, and the width it needs (cosmetics.uss .daily-scraps).</summary>
        const float ScrapsHeight = 121f, ScrapsWidth = 450f;
        Rect boardAt;
        float boardBelow = -1f;

        sealed class Row
        {
            public VisualElement Root;
            public Bar Bar;
            public Label Progress, Reward, Missing;
            public Button Ribbon;
            public VisualElement RibbonBox, Pay, Stamp;
        }

        public DailyPanel(Game game, Toasts toasts) : base("panel", "daily-panel")
        {
            this.game = game;
            this.toasts = toasts;
            hall = Ui.Div("daily-hall");
            hall.pickingMode = PickingMode.Ignore;
            hallWide = Ui.Div("living-look");
            hallWide.pickingMode = PickingMode.Ignore;
            hallTall = Ui.Div("living-look");
            hallTall.pickingMode = PickingMode.Ignore;
            hall.Add(hallWide);
            hall.Add(hallTall);
            Ui.Show(hall, false);
            Root.Add(hall); // first, so everything else is over it
            board = Ui.Div("daily-board");
            board.pickingMode = PickingMode.Ignore;
            board.Add(Ui.Div("daily-board-shadow"));
            board.Add(Ui.Div("daily-board-cork"));
            board.Add(Ui.Div("daily-board-frame"));
            for (int i = 0; i < 6; i++) board.Add(Ui.Div("daily-scrap", "scrap-" + i, "corner"));
            scraps = Ui.Div("daily-scraps");
            foreach (int i in new[] { 0, 1, 3, 4, 2 }) scraps.Add(Ui.Div("daily-scrap", "scrap-" + i));
            Ui.Show(scraps, false);
            board.Add(scraps);
            foreach (var e in board.Children()) e.pickingMode = PickingMode.Ignore;
            foreach (var e in scraps.Children()) e.pickingMode = PickingMode.Ignore;
            Root.Add(board);
            VisualElement titleRow, col;
            head = Banner.Head(Art.Sprite(Art.Skill("daily"), 0, "Daily tasks"), "Daily tasks", out titleRow, out col);
            Root.Add(head);
            resetText = Ui.Text("", "dim", "small", "daily-reset");
            col.Add(resetText);
            scroll = new Carousel("panel-scroll");
            body = Ui.Div("daily-body");
            scroll.Add(body);
            Root.Add(scroll);

            list = Ui.Div("daily-list");
            body.Add(list);

            var bonus = Ui.Div("row", "daily-bonus");
            seals = Ui.Div("daily-seals");
            bonus.Add(seals);
            bonusText = Ui.Text("", "daily-bonus-text");
            bonus.Add(bonusText);
            bonusPay = Ui.Text("", "daily-bonus-pay");
            bonus.Add(bonusPay);
            bonusRibbon = Banner.Ribbon(Ui.Btn("CLAIM", ClaimBonus, "btn-primary"), "small", "daily-ribbon");
            bonus.Add(bonusRibbon);
            body.Add(bonus);

            // Within the layout pass, so the board never shows a frame late.
            EventCallback<GeometryChangedEvent> place = e => PlaceBoard();
            Root.RegisterCallback(place);
            head.RegisterCallback(place);
            body.RegisterCallback(place);
        }

        public override void OnShow() { builtDay = -2; stamp = 0; nextCheck = 0; Refresh(); }

        public override void SetPortrait(bool p) { portrait = p; }

        /// <summary>Per frame: shows and plays the guild hall while its setting is on. Only the shown one of wide and tall
        /// is built and animates, so with the setting off (the default) none of its textures load. Else the board on its own.</summary>
        void RefreshHall()
        {
            bool on = Settings.LivingBackdrops && PageBackdrops.On;
            if (on && !portrait && !wideTried) { wideTried = true; wideLooks = LivingLooks.For(hallWide, "daily"); }
            if (on && portrait && !tallTried) { tallTried = true; tallLooks = LivingLooks.For(hallTall, "daily", "_portrait"); }
            var looks = portrait ? tallLooks : wideLooks;
            on = on && looks != null;
            Ui.Show(hall, on);
            if (on != living)
            {
                living = on;
                Root.EnableInClassList("daily-living", on);
                Ui.Show(board, !on);
                Unplace();
            }
            if (!on) { TintPaper(); PlaceBoard(); return; }
            Ui.Show(hallWide, !portrait);
            Ui.Show(hallTall, portrait);
            try { looks.Tick(Time.unscaledDeltaTime); }
            catch (Exception e) { UiRoot.Report(e); }
            PlaceNotes();
            TintPaper();
        }

        /// <summary>Keeps the title and the notices inside the board as the scene draws it (USS cover, bottom-aligned): side by side
        /// when the cork has room, else stacked, centred between the page's head and the board's foot. Checked per frame,
        /// restyled only on a change.</summary>
        void PlaceNotes()
        {
            float s, ox, oy;
            var cork = portrait ? CorkTall : CorkWide;
            if (!SceneKit.Fit(portrait ? hallTall : hallWide, portrait ? 144 : 480, portrait ? 256 : 270, out s, out ox, out oy)) return;
            float foot = oy + cork.yMax * s, room = cork.width * s;
            bool side = !portrait && room >= ColumnsWidth && cork.height * s >= ColumnsHeight;
            SetColumns(side);
            SetBodyWidth(Mathf.Round(side ? ColumnsWidth : Mathf.Min(room - 16f, StripMax)));

            float height = body.layout.height;
            if (float.IsNaN(height) || height <= 0) return; // not laid out yet
            float listTop = scroll.worldBound.yMin - hall.worldBound.yMin - headTop; // as if the head weren't moved
            // The title comes down off the board's frame onto the cork, as far as the notices leave room for.
            float drop = 0f;
            if (!portrait)
            {
                float headAt = head.worldBound.yMin - hall.worldBound.yMin - headTop;
                drop = Mathf.Round(Mathf.Max(0f, Mathf.Min(oy + HeadWide * s - headAt, foot - height - listTop)));
            }
            if (Mathf.Abs(drop - headTop) >= 1.5f || (drop == 0f && headTop != 0f)) { headTop = drop; head.style.marginTop = drop; }
            listTop += headTop;
            float from = portrait ? listTop : Mathf.Max(listTop, oy + cork.yMin * s);
            float top = Mathf.Round(from - listTop + Mathf.Max(0f, (foot - from - height) / 2f));
            if (Mathf.Abs(top - bodyTop) < 1.5f) return;
            bodyTop = top;
            body.style.marginTop = top;
        }

        /// <summary>Draws the board round the head and the notices, in the middle of the page (upright: from its top): the papers side by
        /// side when the page has room, else stacked. On a page too short for it the board fills the page and the list scrolls inside
        /// its frame. An upright page with room to spare gets the row of old notices under the bonus. Restyled only on a change.</summary>
        void PlaceBoard()
        {
            if (living) return;
            float w = Root.layout.width, h = Root.layout.height;
            if (float.IsNaN(w) || float.IsNaN(h) || w <= 0 || h <= 0) return;
            bool side = !portrait && w >= ColumnsWidth + 2f * AroundColumns.y;
            var around = portrait ? AroundTall : side ? AroundColumns : AroundStrips;
            SetColumns(side);
            float width = Mathf.Floor(portrait ? w : Mathf.Min(w, (side ? ColumnsWidth : StripMax) + 2f * around.y));
            SetBodyWidth(width - 2f * around.y);
            if (around.z != boardBelow) { boardBelow = around.z; scroll.style.marginBottom = around.z; }

            float list = body.layout.height;
            if (float.IsNaN(list) || list <= 0) return; // not laid out yet
            float height = around.x + head.layout.height + (scroll.layout.yMin - head.layout.yMax) + list + around.z;
            bool row = portrait && w >= ScrapsWidth && h >= height + ScrapsHeight;
            Ui.Show(scraps, row);
            if (row) height += ScrapsHeight;
            float top = portrait ? 0f : Mathf.Floor(Mathf.Max(0f, (h - height) / 2f));
            if (Mathf.Abs(top + around.x - headTop) >= 1f) { headTop = top + around.x; head.style.marginTop = headTop; }
            var at = new Rect(Mathf.Floor((w - width) / 2f), top, width, Mathf.Ceil(Mathf.Min(height, h)));
            if (at == boardAt) return;
            boardAt = at;
            board.style.left = at.x;
            board.style.top = at.y;
            board.style.width = at.width;
            board.style.height = at.height;
        }

        void SetColumns(bool side)
        {
            if (side == columns) return;
            columns = side;
            Root.EnableInClassList("daily-columns", side);
        }

        void SetBodyWidth(float width)
        {
            if (width == bodyWidth) return;
            bodyWidth = width;
            body.style.width = width;
        }

        /// <summary>Forgets where things hung, for the change between the guild hall's board and the one on its own.</summary>
        void Unplace()
        {
            SetColumns(false);
            bodyWidth = bodyTop = boardBelow = -1f;
            headTop = 0f;
            boardAt = new Rect();
            head.style.marginTop = StyleKeyword.Null;
            body.style.width = StyleKeyword.Null;
            body.style.marginTop = StyleKeyword.Null;
            scroll.style.marginBottom = StyleKeyword.Null;
        }

        /// <summary>In the guild hall the papers take a little of the hour's light, like the scene.</summary>
        void TintPaper()
        {
            var c = Color.white;
            if (living)
            {
                int a, b;
                float t;
                DayLight.LookNow(out a, out b, out t);
                c = Color.Lerp(PaperTint[a], PaperTint[b], Mathf.Round(t * 16f) / 16f);
            }
            if (c == paper) return;
            paper = c;
            foreach (var r in rows) r.Root.style.unityBackgroundImageTintColor = c;
        }

        public override void Refresh()
        {
            RefreshHall();
            var st = game.State;
            var d = st.Daily;
            if (d.Day != builtDay) Build();
            // Progress, missing materials and the countdown are checked twice a second (or right after a claim).
            if (Time.unscaledTime < nextCheck) return;
            nextCheck = Time.unscaledTime + 0.5f;

            var s = new Stamp().Add(d.BonusClaimed).Add(st.Stats.Get(Stat.CoinsFromDailies)).Add(st.TotalLevel(game.Content));
            foreach (var t in d.Tasks) s = s.Add(t.Done(st)).Add(t.Claimed).Add((long)(Dailies.MissingMaterials(game, t) ?? "").GetHashCode());
            if (s.Changed(ref stamp)) Fill();
            Ui.SetText(resetText, "New tasks in " + Format.Duration(Dailies.UntilReset(game.Now()).TotalSeconds));
        }

        void Build()
        {
            builtDay = game.State.Daily.Day;
            list.Clear();
            rows.Clear();
            seals.Clear();
            var c = game.Content;
            for (int i = 0; i < game.State.Daily.Tasks.Count; i++)
            {
                var t = game.State.Daily.Tasks[i];
                int index = i;
                var r = new Row { Root = Banner.Card("daily-task", "dim") };
                r.Root.style.unityBackgroundImageTintColor = paper;
                r.Root.EnableInClassList("daily-task-mid", i == 1); // hangs a little lower, side by side
                r.Root.Add(Art.Sprite(Art.Load("Ui", "note_pin_" + i % 3), 0, "", "daily-pin"));
                var tex = t.Kind == DailyKind.Kill ? Art.Monster(t.TargetId)
                    : t.Kind == DailyKind.Sell ? Art.Item(ItemIds.Coins)
                    : t.Kind == DailyKind.Train ? Art.Skill(t.SkillId) : Art.Item(t.TargetId);
                var icon = Banner.Well(Art.Sprite(tex, 0, t.Kind == DailyKind.Sell ? "Coins" : t.TargetId ?? t.SkillId), "daily-well");
                if (t.Kind == DailyKind.Kill) HoverCard.Attach(icon, WikiKind.Monster, t.TargetId);
                else if (t.Kind == DailyKind.Gather || t.Kind == DailyKind.Make) HoverCard.Attach(icon, WikiKind.Item, t.TargetId);
                r.Root.Add(icon);
                var col = Ui.Div("header-col", "daily-task-col");
                col.Add(Ui.Text(t.Describe(c), "daily-task-name"));
                r.Bar = new Bar("daily-bar");
                col.Add(r.Bar);
                var meta = Ui.Div("row", "daily-meta");
                r.Progress = Ui.Text("", "daily-progress");
                r.Reward = Ui.Text("", "daily-reward");
                meta.Add(r.Progress);
                meta.Add(r.Reward);
                col.Add(meta);
                r.Missing = Ui.Text("", "danger-text", "small", "daily-missing");
                col.Add(r.Missing);
                r.Root.Add(col);
                // The pay until it is ready, then the gold ribbon, then the DONE stamp.
                r.Ribbon = Ui.Btn("CLAIM", () => Claim(index), "btn-primary");
                r.RibbonBox = Banner.Ribbon(r.Ribbon, "small", "daily-ribbon");
                r.Root.Add(r.RibbonBox);
                r.Pay = Ui.Div("daily-pay");
                r.Pay.Add(Art.Sprite(Art.Item(ItemIds.Coins), 0, "Coins", "daily-pay-icon"));
                r.Pay.Add(Ui.Text("+" + Format.Compact(t.RewardCoins), "daily-pay-text"));
                r.Root.Add(r.Pay);
                r.Stamp = Ui.Text("DONE", "daily-stamp");
                r.Stamp.pickingMode = PickingMode.Ignore;
                r.Root.Add(r.Stamp);
                seals.Add(Ui.Div("daily-seal"));
                rows.Add(r);
                list.Add(r.Root);
            }
            if (rows.Count == 0) list.Add(Ui.Text("Your first tasks arrive in a moment.", "dim", "empty-text"));
            stamp = 0;
            nextCheck = 0;
        }

        void Fill()
        {
            var st = game.State;
            var d = st.Daily;
            for (int i = 0; i < rows.Count && i < d.Tasks.Count; i++)
            {
                var t = d.Tasks[i];
                var r = rows[i];
                bool done = t.Complete(st);
                r.Bar.Set(t.Progress(st));
                Ui.SetText(r.Progress, t.ProgressText(st));
                Ui.SetText(r.Reward, "  ·  " + (t.Claimed ? "claimed " : "+") + Format.Compact(t.RewardCoins) + " coins");
                bool ready = done && !t.Claimed;
                Ui.Show(r.RibbonBox, ready);
                Ui.Show(r.Pay, !done);
                Ui.Show(r.Reward, done);
                Ui.Show(r.Stamp, t.Claimed);
                seals[i].EnableInClassList("on", t.Claimed);
                string missing = Dailies.MissingMaterials(game, t);
                Ui.SetText(r.Missing, missing == null ? "" : "Out of " + missing + ": gather more to keep going");
                Ui.Show(r.Missing, missing != null);
                r.Root.EnableInClassList("ready", ready);
                r.Root.EnableInClassList("claimed", t.Claimed);
            }

            bool can = Dailies.CanClaimBonus(st);
            Ui.SetText(bonusText, d.BonusClaimed ? "Bonus claimed. See you tomorrow!" : can ? "All " + d.Tasks.Count + " done" : "Finish all " + d.Tasks.Count + " for a bonus");
            Ui.SetText(bonusPay, "+" + Format.Compact(Dailies.BonusFor(game)) + " coins");
            Ui.Show(bonusPay, !d.BonusClaimed);
            Ui.Show(bonusRibbon, can);
        }

        void Claim(int index)
        {
            long coins = Dailies.Claim(game, index);
            if (coins > 0) AudioManager.Sfx("claim");
            if (coins > 0) toasts.Show("Daily task: +" + Format.Compact(coins) + " coins", "toast-level", null, Art.Skill("daily"));
            stamp = 0;
            nextCheck = 0;
        }

        void ClaimBonus()
        {
            long coins = Dailies.ClaimBonus(game);
            if (coins > 0) AudioManager.Sfx("claim");
            if (coins > 0) toasts.Show("All daily tasks done: +" + Format.Compact(coins) + " coins", "toast-level", null, Art.Skill("daily"), 5f);
            stamp = 0;
            nextCheck = 0;
        }
    }
}
