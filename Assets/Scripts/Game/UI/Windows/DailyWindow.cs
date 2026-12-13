using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Daily tasks window (top-bar calendar): the login streak and its reward bonus, the time until new tasks,
    /// today's three tasks with progress and a Claim button each, and the bonus for finishing all three.
    /// Rules are in <see cref="Dailies"/>.
    /// </summary>
    public sealed class DailyWindow : Window
    {
        readonly Game game;
        readonly Toasts toasts;
        readonly Label streakText, streakSub, resetText, bonusText;
        readonly VisualElement flames, list;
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
            public Button Claim;
        }

        public DailyWindow(Game game, Toasts toasts) : base("daily", "Daily tasks", "daily-window")
        {
            this.game = game;
            this.toasts = toasts;

            var streak = Ui.Div("row", "daily-streak");
            flames = Ui.Div("row", "daily-flames");
            streak.Add(flames);
            var sc = Ui.Div("header-col");
            streakText = Ui.Text("", "daily-streak-text");
            streakSub = Ui.Text("", "dim", "small");
            sc.Add(streakText);
            sc.Add(streakSub);
            streak.Add(sc);
            Body.Add(streak);

            list = Ui.Div("daily-list");
            Body.Add(list);

            var bonus = Ui.Div("row", "daily-bonus");
            bonus.Add(Art.Sprite(Art.Item(ItemIds.Coins), Art.Px1, "Coins", "daily-bonus-icon"));
            bonusText = Ui.Text("", "daily-bonus-text");
            bonus.Add(bonusText);
            bonusBtn = Ui.Btn("Claim bonus", ClaimBonus, "btn-small", "daily-claim");
            bonus.Add(bonusBtn);
            Body.Add(bonus);

            resetText = Ui.Text("", "dim", "small", "daily-reset");
            Body.Add(resetText);
        }

        public override void OnShow() { builtDay = -2; stamp = 0; nextCheck = 0; Refresh(); }

        public override void Refresh()
        {
            if (!IsOpen) return;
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
                var r = new Row { Root = Ui.Div("card", "daily-task") };
                var icon = t.Kind == DailyKind.Kill ? Art.Badge(Art.Monster(t.TargetId), t.TargetId, "tone-danger")
                    : t.Kind == DailyKind.Sell ? Art.Badge(Art.Item(ItemIds.Coins), "Coins", "tone-gold")
                    : Art.Badge(t.Kind == DailyKind.Train ? Art.Skill(t.SkillId) : Art.Item(t.TargetId), t.SkillId, Theme.Skill(t.SkillId));
                if (t.Kind == DailyKind.Kill) HoverCard.Attach(icon, WikiKind.Monster, t.TargetId);
                else if (t.Kind == DailyKind.Gather || t.Kind == DailyKind.Make) HoverCard.Attach(icon, WikiKind.Item, t.TargetId);
                r.Root.Add(icon);
                var col = Ui.Div("header-col", "daily-task-col");
                col.Add(Ui.Text(t.Describe(c), "daily-task-name"));
                r.Bar = new Bar("daily-bar", "tone-gold");
                col.Add(r.Bar);
                var meta = Ui.Div("row", "daily-meta");
                r.Progress = Ui.Text("", "dim", "small");
                r.Reward = Ui.Text("", "gold-text", "small", "daily-reward");
                meta.Add(r.Progress);
                meta.Add(r.Reward);
                col.Add(meta);
                r.Missing = Ui.Text("", "danger-text", "small", "daily-missing");
                col.Add(r.Missing);
                r.Root.Add(col);
                r.Claim = Ui.Btn("Claim", () => Claim(index), "btn-small", "daily-claim");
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
            flames.Clear();
            for (int i = 0; i < Math.Min(7, Math.Max(1, streak)); i++) flames.Add(Ui.Div("daily-flame"));

            for (int i = 0; i < rows.Count && i < d.Tasks.Count; i++)
            {
                var t = d.Tasks[i];
                var r = rows[i];
                bool done = t.Complete(st);
                r.Bar.Set(t.Progress(st));
                Ui.SetText(r.Progress, t.ProgressText(st));
                Ui.SetText(r.Reward, (t.Claimed ? "claimed " : "+") + Format.Compact(Dailies.RewardFor(game, t)) + " coins");
                Ui.SetText(r.Claim, t.Claimed ? "Done" : "Claim");
                r.Claim.SetEnabled(done && !t.Claimed);
                r.Claim.EnableInClassList("btn-primary", done && !t.Claimed);
                r.Claim.EnableInClassList("btn-secondary", !(done && !t.Claimed));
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
            Ui.SetText(Subtitle, Dailies.Claimable(st) > 0 ? Dailies.Claimable(st) + " ready to claim" : "Three new tasks every day");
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
