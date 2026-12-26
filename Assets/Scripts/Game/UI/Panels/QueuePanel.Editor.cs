using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A waiting step's editor, open under its row: GOAL (Time only / Level / Count / Until found), what to count or find
    /// (icon tiles: actions, items gained, items used up, any item from the picker; drops with their chance, any gear),
    /// the amount, the TIME CAP (with Fit goal / For 90% and Max), and a ◆ note with the estimate.
    /// </summary>
    public sealed partial class QueuePanel
    {
        /// <summary>How many of a step's own outputs or drops the editor offers as tiles (the rest: Any item…).</summary>
        const int MaxPicks = 8;

        VisualElement popup;

        VisualElement Editor(int i, QueueEntry e)
        {
            var ed = Ui.Div("queue-ed");
            ed.Add(Line("GOAL", GoalSeg(i, e)));
            switch (e.Limit)
            {
                case QueueLimit.Actions: case QueueLimit.Gained: case QueueLimit.Used:
                    ed.Add(Line("COUNT WHAT", CountPicks(i, e)));
                    ed.Add(Line("AMOUNT", AmountRow(i, e)));
                    break;
                case QueueLimit.Level:
                    var lv = Stepper(i, "Level " + e.Amount, "Lower level", "Higher level", d => game.StepQueuedAmount(i, d));
                    lv.Add(Ui.Text("now level " + game.State.Level(e.SkillId), "queue-ed-note"));
                    ed.Add(Line("LEVEL", lv));
                    break;
                case QueueLimit.Found:
                    ed.Add(Line("FIND", FindPicks(i, e)));
                    ed.Add(Line("HOW MANY", FindAmountRow(i, e)));
                    break;
            }
            ed.Add(Line("TIME CAP", CapRow(i, e)));
            var foot = Ui.Div("queue-ed-foot");
            foot.Add(Banner.Gem("queue-ed-gem"));
            bool late;
            var note = Ui.Text(FootNote(e, out late), "queue-ed-foot-text");
            note.EnableInClassList("warn", late);
            foot.Add(note);
            ed.Add(foot);
            return ed;
        }

        static VisualElement Line(string label, VisualElement content)
        {
            var line = Ui.Div("queue-ed-line");
            line.Add(Ui.Text(label, "queue-ed-label"));
            content.AddToClassList("queue-ed-content");
            line.Add(content);
            return line;
        }

        /// <summary>Time only · Level (skills) · Count · Until found, as a <c>.seg</c>.</summary>
        VisualElement GoalSeg(int i, QueueEntry e)
        {
            var seg = Banner.Seg("queue-goal-seg");
            seg.Add(SegBtn("Time only", e.Limit == QueueLimit.UntilStops, () => game.SetQueuedGoal(i, QueueLimit.UntilStops)));
            if (!e.IsCombat) seg.Add(SegBtn("Level", e.Limit == QueueLimit.Level, () => game.SetQueuedGoal(i, QueueLimit.Level)));
            bool counting = e.Limit == QueueLimit.Actions || e.Limit == QueueLimit.Gained || e.Limit == QueueLimit.Used;
            seg.Add(SegBtn("Count", counting, () => { if (!counting) game.SetQueuedGoal(i, QueueLimit.Actions); }));
            if (!e.IsPenRound) seg.Add(SegBtn("Until found", e.Limit == QueueLimit.Found, () => { if (e.Limit != QueueLimit.Found) game.SetQueuedGoal(i, QueueLimit.Found); }));
            return seg;
        }

        static Button SegBtn(string text, bool selected, Action onClick)
        {
            var b = new Button(onClick) { text = text }; // a seg button, not a .btn (as the potion belt's Auto/Off)
            b.AddToClassList("seg-btn");
            b.EnableInClassList("selected", selected);
            return b;
        }

        /// <summary>Count what: each action (kill, dungeon run), each output gained, each input used up, or Any item… (gained).</summary>
        VisualElement CountPicks(int i, QueueEntry e)
        {
            var picks = Ui.Div("queue-picks");
            picks.Add(Pick(Art.Skill(e.DungeonId != null ? "dungeon" : e.IsCombat ? "combat" : e.SkillId), e.DungeonId != null ? "Runs" : e.IsCombat ? "Kills" : "Actions", "each one",
                e.Limit == QueueLimit.Actions, () => game.SetQueuedGoal(i, QueueLimit.Actions)));
            bool shown = e.Limit != QueueLimit.Gained;
            foreach (var id in DropIds(e))
            {
                string item = id;
                bool sel = e.Limit == QueueLimit.Gained && e.ItemId == id;
                shown |= sel;
                picks.Add(Pick(Art.Item(id), ItemName(id), "gained", sel, () => game.SetQueuedGoal(i, QueueLimit.Gained, item)));
            }
            foreach (var s in game.QueueInputs(e))
            {
                string item = s.ItemId;
                picks.Add(Pick(Art.Item(item), ItemName(item), "used up", e.Limit == QueueLimit.Used && e.ItemId == item, () => game.SetQueuedGoal(i, QueueLimit.Used, item)));
            }
            if (!shown) picks.Add(Pick(Art.Item(e.ItemId), ItemName(e.ItemId), "gained", true, null));
            Button any = null;
            any = PickBtn(Art.Skill("bank"), "Any item…", "gained", false, () => OpenItemPicker(i, QueueLimit.Gained, any));
            HoverCard.Hint(any, "Count any item you collect while this step runs: pick it from everything you have found");
            picks.Add(any);
            return picks;
        }

        /// <summary>Find what: each drop or output with its chance, Any gear (if any drops), Any item….</summary>
        VisualElement FindPicks(int i, QueueEntry e)
        {
            var picks = Ui.Div("queue-picks");
            var drops = game.QueueDrops(e) ?? new List<Drop>();
            bool shown = false, gear = false;
            var seen = new HashSet<string>();
            int n = 0;
            // Rarest first: those are the finds worth waiting for.
            var sorted = new List<Drop>(drops);
            Ui.StableSort(sorted, (a, b) => a.Chance.CompareTo(b.Chance));
            foreach (var d in sorted)
            {
                var it = game.Content.Item(d.ItemId);
                if (it != null && it.Equip != null) gear = true;
                if (!seen.Add(d.ItemId) || n++ >= MaxPicks) continue;
                string item = d.ItemId;
                bool sel = e.ItemId == item;
                shown |= sel;
                string sub = it != null && it.Stealth > 0 ? "STEALTH +" + it.Stealth : ChanceText(Math.Min(1, d.Chance));
                var p = Pick(Art.Item(item), ItemName(item), sub, sel, () => game.SetQueuedGoal(i, QueueLimit.Found, item));
                p.EnableInClassList("rare", d.Chance < 0.05);
                picks.Add(p);
            }
            if (gear)
            {
                var probe = e.Copy();
                probe.ItemId = QueueEntry.AnyGear;
                bool sel = e.ItemId == QueueEntry.AnyGear;
                shown |= sel;
                picks.Add(Pick(Art.Load("Ui", "slot_body"), "Any gear", ChanceText(game.QueueFindChance(probe)), sel, () => game.SetQueuedGoal(i, QueueLimit.Found, QueueEntry.AnyGear)));
            }
            if (!shown && e.ItemId != null) picks.Add(Pick(ItemTex(e.ItemId), ItemName(e.ItemId), "", true, null));
            Button any = null;
            any = PickBtn(Art.Skill("bank"), "Any item…", "", false, () => OpenItemPicker(i, QueueLimit.Found, any));
            picks.Add(any);
            return picks;
        }

        /// <summary>The step's own outputs or drops (distinct, most common first), at most <see cref="MaxPicks"/>.</summary>
        List<string> DropIds(QueueEntry e)
        {
            var ids = new List<string>();
            var drops = game.QueueDrops(e);
            if (drops == null) return ids;
            var sorted = new List<Drop>(drops);
            Ui.StableSort(sorted, (a, b) => b.Chance.CompareTo(a.Chance));
            foreach (var d in sorted) if (!ids.Contains(d.ItemId) && ids.Count < MaxPicks) ids.Add(d.ItemId);
            return ids;
        }

        string ItemName(string itemId)
        {
            if (itemId == QueueEntry.AnyGear) return "Any gear";
            var it = itemId != null ? game.Content.Item(itemId) : null;
            return it != null ? it.Name : itemId ?? "?";
        }

        VisualElement Pick(Texture2D tex, string name, string sub, bool selected, Action onClick) { return PickBtn(tex, name, sub, selected, onClick); }

        /// <summary>An icon tile: art, name, a small gold line under it; selected = gold edge and a ◆ at the corner.</summary>
        Button PickBtn(Texture2D tex, string name, string sub, bool selected, Action onClick)
        {
            var b = new Button(onClick ?? (() => { })); // a tile, not a .btn: no button skin
            b.AddToClassList("queue-pick");
            b.EnableInClassList("selected", selected);
            if (selected) b.Add(Ui.Div("queue-pick-check"));
            b.Add(Art.Sprite(tex, 0, name, "queue-pick-icon"));
            b.Add(Ui.Text(name, "queue-pick-name"));
            if (!string.IsNullOrEmpty(sub)) b.Add(Ui.Text(sub, "queue-pick-sub"));
            return b;
        }

        /// <summary>[−][value][+] small square stepper.</summary>
        VisualElement Stepper(int i, string value, string lessHint, string moreHint, Action<int> step)
        {
            var row = Ui.Div("queue-ed-row");
            var s = Ui.Div("queue-stepper");
            s.Add(Ui.IconBtn("icon_minus", () => step(-1), lessHint, "queue-pm", "first"));
            s.Add(Ui.Text(value, "queue-step-value"));
            s.Add(Ui.IconBtn("icon_plus", () => step(+1), moreHint, "queue-pm"));
            row.Add(s);
            return row;
        }

        /// <summary>Amount stepper, quick amounts (50, 100, 500, 1000) and "All mats · N" for processing.</summary>
        VisualElement AmountRow(int i, QueueEntry e)
        {
            var row = Stepper(i, Format.Whole(e.Amount), "Fewer", "More", d => game.StepQueuedAmount(i, d));
            var quick = Ui.Div("queue-quick");
            foreach (int n in new[] { 50, 100, 500, 1000 })
            {
                int amount = n;
                var b = Ui.Btn(Format.Whole(n), () => game.SetQueuedAmount(i, amount), "btn-ghost", "btn-small");
                b.EnableInClassList("selected", e.Amount == n);
                quick.Add(b);
            }
            long all = game.QueueAllMaterials(e);
            if (all > 0) quick.Add(HoverCard.Hint(Ui.Btn("All mats · " + Format.Whole(all), () => game.SetQueuedAmount(i, (int)Math.Min(QueueEntry.MaxAmount, all)), "btn-ghost", "btn-small"),
                "As many as the materials in your bank allow now"));
            row.Add(quick);
            return row;
        }

        /// <summary>How many to find, and Any / Only if new to me (a one-of-a-kind piece: one, new).</summary>
        VisualElement FindAmountRow(int i, QueueEntry e)
        {
            var it = e.ItemId != null ? game.Content.Item(e.ItemId) : null;
            if (it != null && it.Unique)
            {
                var row = Ui.Div("queue-ed-row");
                bool own = game.OwnedCount(e.ItemId) > 0;
                row.Add(Ui.Text(own ? "One of a kind, and you have it: this step will be skipped." : "One of a kind: the step stops at the first one. You don't have it yet.", "queue-ed-note", own ? "danger-text" : "dim"));
                return row;
            }
            var r = e.OnlyNew ? Ui.Div("queue-ed-row") : Stepper(i, Format.Whole(e.Amount), "Fewer", "More", d => game.StepQueuedAmount(i, d));
            var seg = Banner.Seg("queue-new-seg");
            seg.Add(SegBtn("Any", !e.OnlyNew, () => game.SetQueuedOnlyNew(i, false)));
            seg.Add(SegBtn("Only if new to me", e.OnlyNew, () => game.SetQueuedOnlyNew(i, true)));
            HoverCard.Hint(seg, "Only if new to me: only a piece you don't own yet counts, and the step is skipped if you already have it");
            r.Add(seg);
            return r;
        }

        /// <summary>Time cap stepper, then Fit goal (estimate + 10%) or For 90% (a find), and Max (all the free time).</summary>
        VisualElement CapRow(int i, QueueEntry e)
        {
            var row = Stepper(i, Format.Minutes(e.Minutes), "Less time", "More time", d => game.StepQueuedMinutes(i, d));
            var quick = Ui.Div("queue-quick");
            double fit = e.Limit == QueueLimit.Found ? game.QueueFindSeconds(e, 0.9) : game.QueueStopSeconds(e) * 1.1;
            if (e.Limit != QueueLimit.UntilStops && fit >= 0 && !double.IsInfinity(fit))
            {
                int m = Math.Max(15, (int)Math.Ceiling(Math.Min(fit / 60.0, game.QueueCapMinutes) / 15.0 - 1e-9) * 15);
                string label = (e.Limit == QueueLimit.Found ? "For 90% · " : "Fit goal · ") + Format.Minutes(m);
                quick.Add(HoverCard.Hint(Ui.Btn(label, () => game.FitQueuedTime(i), "btn-ghost", "btn-small"),
                    e.Limit == QueueLimit.Found ? "Time for a 90% chance to find it (within the free time)" : "The estimate plus 10% (within the free time)"));
            }
            quick.Add(HoverCard.Hint(Ui.Btn("Max", () => game.StepQueuedMinutes(i, 0), "btn-ghost", "btn-small"), "Use all the free time"));
            row.Add(quick);
            row.Add(Ui.Text(e.Limit == QueueLimit.UntilStops ? "the step runs this long" : "the step never runs past this, goal or not", "queue-ed-note"));
            return row;
        }

        /// <summary>The estimate in a sentence; late when the goal likely won't fit the cap.</summary>
        string FootNote(QueueEntry e, out bool late)
        {
            late = false;
            double sec = game.QueueStopSeconds(e), cap = e.Minutes * 60.0;
            switch (e.Limit)
            {
                case QueueLimit.UntilStops:
                    return "Runs for its full time, unless it stops on its own (out of materials, knocked out).";
                case QueueLimit.Found:
                {
                    double p = game.QueueFindChance(e), odds = game.QueueFindOdds(e, cap);
                    if (p <= 0 || odds < 0) return "Not a drop here, or no estimate: the step runs until it is found or its cap ends.";
                    late = odds < 0.5;
                    string per = p >= 0.01 ? Format.Percent(p) + (e.DungeonId != null ? " a run" : e.IsCombat ? " a kill" : " an attempt") : "1 in " + Format.Whole(Math.Round(1 / p)) + (e.DungeonId != null ? " runs" : e.IsCombat ? " kills" : " attempts");
                    return "About " + per + " (≈ " + Format.Duration(sec) + " on average); within " + Format.Minutes(e.Minutes) + ": " + Format.Percent(odds) + " chance.";
                }
            }
            if (sec < 0) return "No estimate yet: the step runs until its goal or its cap.";
            late = sec > cap;
            string text = Capital(e.GoalText(game.Content)) + " needs about " + Format.Duration(sec) + (late ? ", longer than the cap." : ".");
            if (e.Limit == QueueLimit.Used && e.ItemId != null)
                text += " You have " + Format.Whole(game.State.Bank.Count(e.ItemId)) + " " + ItemName(e.ItemId) + ".";
            return text;
        }

        static string Capital(string s) { return string.IsNullOrEmpty(s) ? s : char.ToUpperInvariant(s[0]) + s.Substring(1); }

        // ---------------- Any item… ----------------

        /// <summary>Item categories as filter chips; null = everything you have found before.</summary>
        static readonly ItemCategory?[] PickerFilters = { null, ItemCategory.Resource, ItemCategory.Bar, ItemCategory.Food, ItemCategory.Equipment, ItemCategory.Currency, ItemCategory.Misc };

        /// <summary>Pick any item you have found before (filtered by category) for a Count (gained) or Until found goal.</summary>
        void OpenItemPicker(int i, QueueLimit limit, VisualElement from)
        {
            if (i < 0 || i >= game.State.Queue.Count) return;
            var step = game.State.Queue[i]; // not its place: steps move up when the running one ends
            var body = Ui.Div("queue-picker");
            body.Add(Ui.Text(limit == QueueLimit.Found ? "Stop once you find this item." : "Count this item: the step stops once you collect the amount.", "dim", "small", "queue-picker-hint"));
            var chips = Ui.Div("chip-row", "queue-picker-chips");
            var tiles = Ui.Div("food-tiles", "queue-picker-tiles");
            var chipList = new List<VisualElement>();
            foreach (var f in PickerFilters)
            {
                var filter = f;
                var chip = Ui.Div("chip");
                chip.Add(Ui.Text(filter == null ? "All found" : Pretty(filter.Value), "chip-text"));
                chip.EnableInClassList("selected", filter == null);
                Ui.OnClick(chip, ev =>
                {
                    foreach (var c in chipList) c.EnableInClassList("selected", c == chip);
                    FillPicker(tiles, step, limit, filter);
                });
                chipList.Add(chip);
                chips.Add(chip);
            }
            body.Add(chips);
            body.Add(tiles);
            FillPicker(tiles, step, limit, null);
            popup = Popup.Open(from, "Pick an item", body, "food-popup", "queue-picker-popup");
        }

        static string Pretty(ItemCategory c)
        {
            switch (c)
            {
                case ItemCategory.Resource: return "Resources";
                case ItemCategory.Bar: return "Bars";
                case ItemCategory.Equipment: return "Gear";
                case ItemCategory.Currency: return "Coins";
                default: return c.ToString();
            }
        }

        /// <summary>Items you have found before (or hold), in content order.</summary>
        void FillPicker(VisualElement tiles, QueueEntry step, QueueLimit limit, ItemCategory? filter)
        {
            tiles.Clear();
            var st = game.State;
            int n = 0;
            foreach (var it in game.Content.ItemList)
            {
                if (filter != null && it.Category != filter.Value) continue;
                if (st.Stats.Get(Stat.ItemGained(it.Id)) <= 0 && st.Bank.Count(it.Id) <= 0) continue;
                var item = it;
                var t = Ui.Div("food-tile");
                t.Add(ItemIcon.Plain(it, it.Id, "icon-large"));
                HoverCard.Hint(t, it.Name);
                Ui.OnClick(t, ev =>
                {
                    game.SetQueuedGoal(game.State.Queue.IndexOf(step), limit, item.Id); // -1 (it has started): does nothing
                    if (popup != null) { Popup.Dismiss(popup); popup = null; }
                });
                tiles.Add(t);
                n++;
            }
            if (n == 0) tiles.Add(Ui.Text("Nothing found here yet.", "dim", "small"));
        }
    }
}
