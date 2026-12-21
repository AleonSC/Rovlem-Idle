using System;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Temp Worker popup, opened by the crew button in the work scene's corner (<see cref="OvertimeWindow"/>) while
    /// the skill has no hired worker: time left on the same 8-segment bar as overtime, the crew's speed with and without
    /// the temp worker, a line about hiring for good, Max and +1H. Rules are in Game.TempWorker.cs.
    /// </summary>
    public static class TempWorkerWindow
    {
        public static void Open(Game game, SkillDef skill, Toasts toasts, VisualElement from, UpgradeDef firstWorker, Action booked)
        {
            var body = Ui.Div("overtime-popup-body");
            body.Add(Ui.Text("Rent a temp worker to work beside you: +1× " + skill.Name + " items. Time only runs down while you train "
                + skill.Name + ", offline too.", "overtime-intro"));
            Label caps, big;
            Bar bar;
            body.Add(OvertimeWindow.TimeWell(out caps, out big, out bar));

            // Crew speed: you, the temp worker, the crew.
            body.Add(Banner.Section("Crew speed", null, "overtime-section"));
            var tempVal = Ui.Text("", "overtime-row-val");
            var crewVal = Ui.Text("", "overtime-row-val", "overtime-crew");
            body.Add(OvertimeWindow.SpeedRow(Ui.Text("You", "overtime-row-name"), Ui.Text("×1", "overtime-row-val")));
            body.Add(OvertimeWindow.SpeedRow(Ui.Text("Temp worker", "overtime-row-name"), tempVal));
            body.Add(Ui.Div("overtime-row-rule"));
            body.Add(OvertimeWindow.SpeedRow(Ui.Text("Crew", "overtime-row-name", "overtime-crew-name"), crewVal));
            var note = Ui.Text("", "dim", "small", "overtime-note");
            body.Add(note);

            // Hiring for good: locked until the top rank, then a pointer to the Shop's first worker.
            var hire = Ui.Div("row", "temp-hire");
            var hireIcon = Art.Sprite(Art.Load("Ui", "lock"), 0, "", "temp-hire-icon");
            var hireText = Ui.Text("", "temp-hire-text");
            hire.Add(hireIcon);
            hire.Add(hireText);
            body.Add(hire);

            var buttons = Ui.Div("row", "overtime-buttons");
            Button max = null, one = null;
            Action<int> buy = n =>
            {
                string why;
                if (!game.BuyTempWorker(skill.Id, n, out why)) { toasts.Show(why, "toast-danger"); return; }
                booked();
                toasts.Show("Temp worker booked: " + Format.Duration(game.State.TempWorkerLeft(skill.Id)) + "  " + skill.Name
                    + " ×" + game.Boosts(skill.Id).SpeedMultiplier.ToString("0.##"), "toast-level", null, Art.Skill(skill.Id));
            };
            max = Ui.Btn("", () => buy(game.TempWorkerMaxHours(skill.Id)), "btn-ghost", "overtime-max");
            one = Ui.Btn("", () => buy(1), "overtime-one");
            var wrap = Banner.Ribbon(one, "small", "overtime-ribbon");
            buttons.Add(max);
            buttons.Add(wrap);
            body.Add(buttons);

            var subtitle = Ui.Text(skill.Name + " · rented by the hour", "dim", "small");
            VisualElement layer = null;
            long shown = -1;
            Action refresh = () =>
            {
                var st = game.State;
                double secs = st.TempWorkerLeft(skill.Id);
                bool hireOpen = firstWorker != null && Ranks.HireOpen(game.Content, st, firstWorker);
                if (!new Stamp().Add((long)Math.Ceiling(secs / 60)).Add(st.Coins).Add(st.Level(skill.Id)).Add(hireOpen).Changed(ref shown)) return;
                bool on = secs > 0;
                layer.EnableInClassList("active", on);
                Ui.SetText(caps, on ? "TIME LEFT" : "NOT BOOKED");
                Ui.SetText(big, on ? Format.Duration(secs) : "0h");
                bar.Set(secs / GameRules.OvertimeMaxSeconds);
                Ui.SetText(tempVal, on ? "×1" : "-");
                tempVal.EnableInClassList("good-text", on);
                Ui.SetText(crewVal, on ? "×2" : "×1  (×2 with a temp worker)");

                long cost = game.TempWorkerCost(skill.Id);
                Ui.SetText(note, "Temp workers add items, not XP. " + Format.Compact(cost) + " an hour at " + skill.Name + " " + st.Level(skill.Id)
                    + " (" + GameRules.TempWorkerCostPerLevel + " per level).");
                var master = Ranks.Top(skill);
                hire.EnableInClassList("open", hireOpen);
                Ui.Show(hireIcon, !hireOpen);
                if (hireOpen)
                    Ui.SetText(hireText, (master != null ? "You're a " + master.Name + ": h" : "H") + "ire a worker for good in the Shop ("
                        + Format.Compact(firstWorker.CostAt(0)) + "). It replaces the temp worker, and any time left is refunded.");
                else
                    Ui.SetText(hireText, "Hire workers for good at the " + (master != null ? master.Name + " rank (" + skill.Name + " " + master.Level + ")" : "Master rank") + ".");

                int n = game.TempWorkerMaxHours(skill.Id);
                Ui.Show(max, n > 1);
                Ui.SetText(max, "Max +" + n + "h · " + Format.Compact(cost * n));
                bool can = game.CanBuyTempWorkerNow(skill.Id);
                Ui.SetText(one, "+1h · " + Format.Compact(cost));
                one.SetEnabled(can);
                one.EnableInClassList("btn-primary", can);
                one.EnableInClassList("btn-secondary", !can);
                wrap.EnableInClassList("off", !can);
                HoverCard.Hint(wrap, can ? null : game.CanBuyTempWorker(skill.Id)); // on the wrapper: a disabled button gets no pointer events
            };
            layer = Popup.Open(from, Art.Upgrade(firstWorker), "Temp Worker", subtitle, body, "overtime-popup");
            refresh();
            layer.schedule.Execute(refresh).Every(250);
        }
    }
}
