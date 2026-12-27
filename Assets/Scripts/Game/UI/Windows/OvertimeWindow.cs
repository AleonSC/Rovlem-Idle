using System;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Overtime for one skill: the worker button in the work scene's bottom-left corner (hidden until a worker is
    /// hired, or a temp worker can be booked: then it opens <see cref="TempWorkerWindow"/>) and the popup it opens (<see cref="Open"/>): time left on an 8-segment bar, the crew's
    /// speed with and without it, Max (as many shifts as fit and you can pay) and +1H. Rules are in Game.Shop.cs
    /// (<see cref="Game.BuyOvertime(string, out string)"/>).
    /// </summary>
    public sealed class OvertimeWindow
    {
        public readonly VisualElement Root;
        readonly Game game;
        readonly SkillDef skill;
        readonly Toasts toasts;
        readonly UpgradeDef firstWorker;
        readonly Label left;
        readonly Button btn;
        long stamp;

        /// <summary>False when the skill has no workers to put on overtime (combat, Farming's plots): leave Root out.</summary>
        public readonly bool Available;

        public OvertimeWindow(Game game, SkillDef skill, Toasts toasts)
        {
            this.game = game;
            this.skill = skill;
            this.toasts = toasts;
            Root = Ui.Div("overtime-corner", "hidden");
            foreach (var u in game.Content.UpgradesForSkill(skill.Id))
                if (u.Kind == UpgradeKind.Worker) { firstWorker = u; break; }
            Available = firstWorker != null && !skill.HasPlots;
            if (!Available) return;
            btn = Ui.Btn("", () => Open(btn), "btn-ghost", "overtime-btn");
            btn.Add(Art.Sprite(Art.Upgrade(firstWorker), 0, "Overtime", "overtime-btn-icon"));
            btn.Add(Art.Sprite(Art.Load("Ui", "icon_time"), 0, "", "overtime-btn-pip"));
            // The scene behind takes clicks (work faster, take over from the foreman): this one is only the button's.
            btn.RegisterCallback<ClickEvent>(e => e.StopPropagation());
            Root.Add(btn);
            left = Banner.Tag("", "small", "overtime-left");
            Root.Add(left);
        }

        /// <summary>Shown with a hired worker or from GameRules.TempWorkerLevel (temp worker); gold with the time left beside it
        /// while overtime or a temp worker runs.</summary>
        public void Refresh()
        {
            if (!Available) return;
            int hired = game.Boosts(skill.Id).Hired;
            double secs = hired > 0 ? game.State.OvertimeLeft(skill.Id) : game.State.TempWorkerLeft(skill.Id);
            bool temp = hired == 0 && (secs > 0 || game.TempWorkerOpen(skill.Id));
            if (!new Stamp().Add(hired).Add(temp).Add((long)Math.Ceiling(secs / 60)).Changed(ref stamp)) return;
            Ui.Show(Root, hired > 0 || temp);
            HoverCard.Hint(btn, hired > 0 ? "Overtime: pay your hired workers to work +" + Format.Percent(GameRules.OvertimeWorkerBonus) + " faster"
                : "Temp worker: rent a worker by the hour for +1× " + skill.Name + " items");
            Root.EnableInClassList("active", secs > 0);
            Ui.Show(left, secs > 0);
            Ui.SetText(left, Format.Duration(secs));
        }

        /// <summary>With hired workers the button books overtime; before the first hire, a temp worker (TempWorkerWindow).</summary>
        void Open(VisualElement from)
        {
            if (game.Boosts(skill.Id).Hired == 0) { TempWorkerWindow.Open(game, skill, toasts, from, firstWorker, () => stamp = 0); return; }
            OpenOvertime(from);
        }

        /// <summary>Time left: a caps label and the big time, the bar with a tick each hour, then 0H / 8H MAX.</summary>
        internal static VisualElement TimeWell(out Label caps, out Label big, out Bar bar)
        {
            int hours = (int)(GameRules.OvertimeMaxSeconds / GameRules.OvertimeShiftSeconds);
            var well = Ui.Div("overtime-well");
            var top = Ui.Div("row", "overtime-well-top");
            caps = Ui.Text("", "overtime-caps");
            big = Ui.Text("", "overtime-big");
            top.Add(caps);
            top.Add(big);
            well.Add(top);
            bar = new Bar("overtime-bar");
            for (int h = 1; h < hours; h++)
            {
                var tick = Ui.Div("overtime-tick");
                tick.style.left = Length.Percent(100f * h / hours);
                bar.Add(tick);
            }
            well.Add(bar);
            var ends = Ui.Div("row", "overtime-ends");
            ends.Add(Ui.Text("0H", "overtime-end"));
            ends.Add(Ui.Text(hours + "H MAX", "overtime-end"));
            well.Add(ends);
            return well;
        }

        void OpenOvertime(VisualElement from)
        {
            var body = Ui.Div("overtime-popup-body");
            body.Add(Ui.Text("Pay your hired workers to work +" + Format.Percent(GameRules.OvertimeWorkerBonus) + " faster. Shifts only run down while you train "
                + skill.Name + ", offline too.", "overtime-intro"));
            Label caps, big;
            Bar bar;
            body.Add(TimeWell(out caps, out big, out bar));

            // Crew speed: you, the hired workers (now → with overtime), the crew.
            body.Add(Banner.Section("Crew speed", null, "overtime-section"));
            var workersName = Ui.Text("", "overtime-row-name");
            var workersVal = Ui.Text("", "overtime-row-val");
            var crewVal = Ui.Text("", "overtime-row-val", "overtime-crew");
            body.Add(SpeedRow(Ui.Text("You", "overtime-row-name"), Ui.Text("×1", "overtime-row-val")));
            body.Add(SpeedRow(workersName, workersVal));
            body.Add(Ui.Div("overtime-row-rule"));
            body.Add(SpeedRow(Ui.Text("Crew", "overtime-row-name", "overtime-crew-name"), crewVal));
            body.Add(Ui.Text("Workers add items, not XP." + (game.ForemanUpgrade(skill.Id) != null
                ? " Runs down at " + Format.Percent(GameRules.ForemanRate) + " while only your " + skill.ForemanWord + " uses it." : ""), "dim", "small", "overtime-note"));

            // Max (a helper) and +1H (the main action, on a ribbon).
            var buttons = Ui.Div("row", "overtime-buttons");
            var max = Ui.Btn("", () => Buy(game.OvertimeMaxShifts(skill.Id)), "btn-ghost", "overtime-max");
            var one = Ui.Btn("", () => Buy(1), "overtime-one");
            var wrap = Banner.Ribbon(one, "small", "overtime-ribbon");
            buttons.Add(max);
            buttons.Add(wrap);
            body.Add(buttons);

            var subtitle = Ui.Text("", "dim", "small");
            VisualElement layer = null;
            long shown = -1;
            Action refresh = () =>
            {
                var st = game.State;
                double secs = st.OvertimeLeft(skill.Id);
                var b = game.Boosts(skill.Id);
                if (!new Stamp().Add((long)Math.Ceiling(secs / 60)).Add(st.Coins).Add(b.Hired).Changed(ref shown)) return;
                bool on = secs > 0;
                layer.EnableInClassList("active", on);
                Ui.SetText(subtitle, skill.Name + " · " + b.Hired + (b.Hired == 1 ? " hired worker" : " hired workers"));
                Ui.SetText(caps, on ? "TIME LEFT" : "NOT BOOKED");
                Ui.SetText(big, on ? Format.Duration(secs) : "0h");
                bar.Set(secs / GameRules.OvertimeMaxSeconds);
                double worker = 1 + GameRules.OvertimeWorkerBonus;
                Ui.SetText(workersName, b.Hired + (b.Hired == 1 ? " hired worker" : " hired workers"));
                Ui.SetText(workersVal, on ? "×" + Num(b.Hired) + " → ×" + Num(b.Hired * worker) : "×" + Num(b.Hired));
                workersVal.EnableInClassList("good-text", on);
                Ui.SetText(crewVal, on ? "×" + Num(1 + b.Hired * worker) : "×" + Num(1 + b.Hired) + "  (×" + Num(1 + b.Hired * worker) + " on overtime)");

                long cost = game.OvertimeCost(skill.Id);
                int n = game.OvertimeMaxShifts(skill.Id);
                Ui.Show(max, n > 1);
                Ui.SetText(max, "Max +" + n + "h · " + Format.Compact(cost * n));
                bool can = game.CanBuyOvertimeNow(skill.Id);
                Ui.SetText(one, "+1h · " + Format.Compact(cost));
                one.SetEnabled(can);
                one.EnableInClassList("btn-primary", can);
                one.EnableInClassList("btn-secondary", !can);
                wrap.EnableInClassList("off", !can);
                HoverCard.Hint(wrap, can ? null : game.CanBuyOvertime(skill.Id)); // on the wrapper: a disabled button gets no pointer events
            };
            layer = Popup.Open(from, Art.Upgrade(firstWorker), "Overtime", subtitle, body, "overtime-popup");
            refresh();
            layer.schedule.Execute(refresh).Every(250);
        }

        internal static VisualElement SpeedRow(Label name, Label val)
        {
            var r = Ui.Div("row", "overtime-row");
            r.Add(name);
            r.Add(val);
            return r;
        }

        internal static string Num(double v) { return v.ToString("0.##"); }

        void Buy(int shifts)
        {
            string why;
            if (!game.BuyOvertime(skill.Id, shifts, out why)) { toasts.Show(why, "toast-danger"); return; }
            stamp = 0;
            toasts.Show("Overtime booked: " + Format.Duration(game.State.OvertimeLeft(skill.Id)) + "  " + skill.Name
                + " ×" + game.Boosts(skill.Id).SpeedMultiplier.ToString("0.##"), "toast-level", null, Art.Skill(skill.Id));
        }
    }
}
