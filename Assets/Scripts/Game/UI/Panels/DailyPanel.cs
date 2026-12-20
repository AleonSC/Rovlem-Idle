using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Daily tasks page (sidebar → Activity): a banner head, then the login streak (seven ◆, gold for the days done) and its
    /// reward bonus, today's three tasks as dim banner cards (well icon, bar, progress and reward; Claim is a ribbon once
    /// ready, a dim button until then, "Done" once claimed), the bonus for finishing all three and the time until new tasks.
    /// Rules are in <see cref="Dailies"/>.
    /// </summary>
    public sealed class DailyPanel : Panel
    {
        readonly Game game;
        readonly Toasts toasts;
        readonly Label streakText, streakSub, resetText, bonusText, subtitle;
        const int StreakDiamonds = 7;
        readonly VisualElement[] diamonds = new VisualElement[StreakDiamonds];
        readonly VisualElement list;
        readonly Button bonusBtn;
        readonly List<Row> rows = new List<Row>();
        int builtDay = -2;
        long stamp;
        float nextCheck;

        sealed class Row
        {
            public VisualElement Root;
            public Bar Bar;
            public Label Progress, Reward, Missing;
            public Button Claim, Ribbon;
            public VisualElement RibbonBox;
        }

        public DailyPanel(Game game, Toasts toasts) : base("panel", "daily-panel")
        {
            this.game = game;
            this.toasts = toasts;
            VisualElement titleRow, col;
            Root.Add(Banner.Head(Art.Sprite(Art.Skill("daily"), 0, "Daily tasks"), "Daily tasks", out titleRow, out col));
            subtitle = Ui.Text("", "dim", "small");
            col.Add(subtitle);
            var scroll = new Carousel("panel-scroll");
            var body = Ui.Div("daily-body");
            scroll.Add(body);
            Root.Add(scroll);

            var streak = Ui.Div("row", "daily-streak");
            var dias = Ui.Div("row", "daily-diamonds");
            for (int i = 0; i < StreakDiamonds; i++) { diamonds[i] = Ui.Div("daily-diamond"); dias.Add(diamonds[i]); }
            streak.Add(dias);
            streakText = Ui.Text("", "daily-streak-text");
            streakSub = Ui.Text("", "dim", "small", "daily-streak-sub");
            streak.Add(streakText);
            streak.Add(streakSub);
            body.Add(streak);

            list = Ui.Div("daily-list");
            body.Add(list);

            var bonus = Ui.Div("row", "daily-bonus");
            bonus.Add(Art.Sprite(Art.Item(ItemIds.Coins), 0, "Coins", "daily-bonus-icon"));
            bonusText = Ui.Text("", "daily-bonus-text");
            bonus.Add(bonusText);
            bonusBtn = Ui.Btn("Claim bonus", ClaimBonus, "btn-small", "daily-claim");
            bonus.Add(bonusBtn);
            body.Add(bonus);

            resetText = Ui.Text("", "dim", "daily-reset");
            body.Add(resetText);
        }

        public override void OnShow() { builtDay = -2; stamp = 0; nextCheck = 0; Refresh(); }

        public override void Refresh()
        {
            var st = game.State;
            var d = st.Daily;
            if (d.Day != builtDay) Build();
            // Progress, missing materials and the countdown are checked twice a second (or right after a claim).
            if (Time.unscaledTime < nextCheck) return;
            nextCheck = Time.unscaledTime + 0.5f;

            var s = new Stamp().Add(d.Streak).Add(d.BestStreak).Add(d.BonusClaimed).Add(st.Stats.Get(Stat.CoinsFromDailies)).Add(st.TotalLevel(game.Content));
            foreach (var t in d.Tasks) s = s.Add(t.Done(st)).Add(t.Claimed).Add((long)(Dailies.MissingMaterials(game, t) ?? "").GetHashCode());
            if (s.Changed(ref stamp)) Fill();
            Ui.SetText(resetText, "New tasks in " + Format.Duration(Dailies.UntilReset(game.Now()).TotalSeconds) + "  ·  progress counts offline, with workers and the queue");
        }

        void Build()
        {
            builtDay = game.State.Daily.Day;
            list.Clear();
            rows.Clear();
            var c = game.Content;
            for (int i = 0; i < game.State.Daily.Tasks.Count; i++)
            {
                var t = game.State.Daily.Tasks[i];
                int index = i;
                var r = new Row { Root = Banner.Card("daily-task", "dim") };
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
                // Ready: the gold ribbon. Not yet: a dim disabled button. Claimed: the same button saying "Done".
                r.Ribbon = Ui.Btn("CLAIM", () => Claim(index), "btn-primary");
                r.RibbonBox = Banner.Ribbon(r.Ribbon, "daily-ribbon");
                r.Root.Add(r.RibbonBox);
                r.Claim = Ui.Btn("Claim", null, "btn-secondary", "btn-small", "daily-claim");
                r.Claim.SetEnabled(false);
                r.Root.Add(r.Claim);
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
            int streak = d.Streak;
            double mult = Dailies.StreakMultiplier(streak);
            Ui.SetText(streakText, streak <= 1 ? "Day 1 streak" : "Day " + streak + " streak!");
            Ui.SetText(streakSub, (mult > 1 ? "+" + Math.Round((mult - 1) * 100) + "% task rewards" : "Play tomorrow for +10% task rewards") +
                "  ·  best " + d.BestStreak + " days  ·  max bonus at " + (Dailies.StreakBonusMaxDays + 1) + " days");
            int lit = Math.Min(StreakDiamonds, Math.Max(1, streak));
            for (int i = 0; i < StreakDiamonds; i++) diamonds[i].EnableInClassList("on", i < lit);

            for (int i = 0; i < rows.Count && i < d.Tasks.Count; i++)
            {
                var t = d.Tasks[i];
                var r = rows[i];
                bool done = t.Complete(st);
                r.Bar.Set(t.Progress(st));
                Ui.SetText(r.Progress, t.ProgressText(st));
                Ui.SetText(r.Reward, "  ·  " + (t.Claimed ? "claimed " : "+") + Format.Compact(Dailies.RewardFor(game, t)) + " coins");
                bool ready = done && !t.Claimed;
                Ui.Show(r.RibbonBox, ready);
                Ui.Show(r.Claim, !ready);
                Ui.SetText(r.Claim, t.Claimed ? "Done" : "Claim");
                r.Claim.EnableInClassList("done", t.Claimed);
                string missing = Dailies.MissingMaterials(game, t);
                Ui.SetText(r.Missing, missing == null ? "" : "Out of " + missing + ": gather more to keep going");
                Ui.Show(r.Missing, missing != null);
                r.Root.EnableInClassList("ready", done && !t.Claimed);
                r.Root.EnableInClassList("claimed", t.Claimed);
            }

            bool can = Dailies.CanClaimBonus(st);
            Ui.SetText(bonusText, d.BonusClaimed ? "Bonus claimed. See you tomorrow!" : "Finish all " + d.Tasks.Count + " for a bonus of " + Format.Compact(Dailies.BonusFor(game)) + " coins");
            bonusBtn.SetEnabled(can);
            bonusBtn.EnableInClassList("btn-primary", can);
            bonusBtn.EnableInClassList("btn-secondary", !can);
            Ui.Show(bonusBtn, !d.BonusClaimed);
            Ui.SetText(subtitle, Dailies.Claimable(st) > 0 ? Dailies.Claimable(st) + " ready to claim" : "Three new tasks every day");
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
