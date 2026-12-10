using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>Short notices stacked bottom-right (level ups, stop reasons, sales). They fade out on their own.</summary>
    public sealed class Toasts : Panel
    {
        const int MaxShown = 5;
        const float Lifetime = 3.5f;
        readonly Queue<VisualElement> live = new Queue<VisualElement>();

        const float TapSlop = 10f;        // px: a touch that moves less than this is a tap
        const float SwipeDistance = 60f;  // px: drag at least this far sideways to swipe a toast away

        public Toasts() : base("toasts") { Root.pickingMode = PickingMode.Ignore; Refresh(); }

        bool seeThrough;

        /// <summary>
        /// Click/tap a toast or swipe it sideways to dismiss it. With "See-through pop-ups" on, toasts are faded and
        /// click-through instead (pickingMode toggled in Refresh), so they never block the UI under them.
        /// </summary>
        void Wire(VisualElement t)
        {
            Ui.NoPicking(t);
            t.pickingMode = seeThrough ? PickingMode.Ignore : PickingMode.Position;
            int id = -1;
            float startX = 0, dx = 0;
            t.RegisterCallback<PointerDownEvent>(e =>
            {
                id = e.pointerId; startX = e.position.x; dx = 0;
                t.CapturePointer(id);
                t.AddToClassList("toast-drag");
            });
            t.RegisterCallback<PointerMoveEvent>(e =>
            {
                if (e.pointerId != id) return;
                dx = e.position.x - startX;
                t.style.translate = new Translate(dx, 0);
            });
            t.RegisterCallback<PointerUpEvent>(e =>
            {
                if (e.pointerId != id) return;
                int pid = id; id = -1;
                t.ReleasePointer(pid);
                t.RemoveFromClassList("toast-drag");
                float d = Mathf.Abs(dx);
                if (d < TapSlop || d > SwipeDistance) Dismiss(t, dx);
                else t.style.translate = StyleKeyword.Null; // not far enough: snap back
            });
            t.RegisterCallback<PointerCaptureOutEvent>(e =>
            {
                if (id < 0) return;
                id = -1;
                t.RemoveFromClassList("toast-drag");
                t.style.translate = StyleKeyword.Null;
            });
        }

        /// <summary>Fades the toast out (flying off in the swipe direction, if any) and removes it.</summary>
        static void Dismiss(VisualElement t, float dx)
        {
            if (Mathf.Abs(dx) >= TapSlop) t.style.translate = new Translate((dx < 0 ? -400f : 400f), 0);
            Leave(t);
        }

        /// <summary>
        /// Fades the toast out while its slot shrinks to nothing (".toast-gone"), so the toasts above it and the item
        /// pop-ups riding on the stack (<see cref="GainFeed.Avoid"/>) ease down instead of jumping. Height only
        /// transitions between lengths, so it is pinned to its current size first, then released to the class's 0.
        /// </summary>
        static void Leave(VisualElement t)
        {
            if (t.parent == null || t.ClassListContains("toast-out")) return;
            t.pickingMode = PickingMode.Ignore;
            t.AddToClassList("toast-out");
            t.RemoveFromClassList("toast-in");
            t.style.height = t.layout.height;
            UiRoot.After(0.02f, () => { t.style.height = StyleKeyword.Null; t.AddToClassList("toast-gone"); });
            UiRoot.After(0.4f, () => t.RemoveFromHierarchy());
        }

        public void Show(string text, string cls, Color? accent = null, Texture2D icon = null, float lifetime = Lifetime)
        {
            var t = Ui.Div("toast", cls);
            var bar = Ui.Div("toast-accent");
            if (accent.HasValue) bar.style.backgroundColor = accent.Value;
            t.Add(bar);
            if (icon != null) t.Add(Art.Sprite(icon, Art.Px2, "", "toast-icon"));
            t.Add(Ui.Text(text, "toast-text"));
            Wire(t);
            Root.Add(t);
            live.Enqueue(t);
            while (live.Count > MaxShown) live.Dequeue().RemoveFromHierarchy();

            UiRoot.After(0.02f, () => t.AddToClassList("toast-in"));
            UiRoot.After(lifetime, () => Leave(t));
        }

        /// <summary>
        /// Level-up toast: the skill icon pops in with a glint, the level number flips from the old to the new one and
        /// a small bar fills to the progress into the new level. Motion is USS transitions (".lvl-*").
        /// </summary>
        public void ShowLevelUp(string skillName, Texture2D icon, Color accent, int level, float progress)
        {
            var t = Ui.Div("toast", "toast-levelup");
            var tile = Ui.Div("lvl-icon");
            tile.style.borderBottomColor = accent;
            tile.Add(Art.Sprite(icon, 40, skillName, "lvl-icon-sprite"));
            var glint = Ui.Div("lvl-glint");
            tile.Add(glint);
            t.Add(tile);

            var col = Ui.Div("lvl-col");
            col.Add(Ui.Text(skillName.ToUpperInvariant() + " LEVEL UP", "lvl-label"));
            var line = Ui.Div("lvl-line");
            line.Add(Ui.Text("Level", "lvl-word"));
            var window = Ui.Div("lvl-window");
            var flip = Ui.Div("lvl-flip");
            flip.Add(Ui.Text((level - 1).ToString(), "lvl-num"));
            flip.Add(Ui.Text(level.ToString(), "lvl-num", "lvl-num-new"));
            window.Add(flip);
            line.Add(window);
            col.Add(line);
            var track = Ui.Div("lvl-track");
            var fill = Ui.Div("lvl-fill");
            track.Add(fill);
            col.Add(track);
            t.Add(col);

            Wire(t);
            Root.Add(t);
            live.Enqueue(t);
            while (live.Count > MaxShown) live.Dequeue().RemoveFromHierarchy();

            UiRoot.After(0.02f, () => t.AddToClassList("toast-in"));
            UiRoot.After(0.15f, () => tile.AddToClassList("lvl-icon-pop"));
            UiRoot.After(0.3f, () => glint.AddToClassList("lvl-glint-on"));
            UiRoot.After(0.45f, () => glint.RemoveFromClassList("lvl-glint-on"));
            UiRoot.After(0.4f, () => flip.AddToClassList("lvl-flipped"));
            UiRoot.After(0.6f, () => fill.style.width = Length.Percent(Mathf.Clamp01(progress) * 100f));
            UiRoot.After(Lifetime, () => Leave(t));
        }

        /// <summary>Add a step to the queue and say so.</summary>
        public void Enqueue(Game game, QueueEntry entry)
        {
            string why;
            if (!game.Enqueue(entry, out why)) { Show(why, "toast-danger", null, null, 2.5f); return; }
            Show("Queued " + entry.What(game.Content) + " (" + entry.LimitText() + ")", "toast-info", null, null, 2f);
        }

        /// <summary>Sell and say so (nothing shown if nothing sold).</summary>
        public long Sell(Game game, string itemId, long count)
        {
            count = Math.Min(count, game.State.Bank.Count(itemId));
            long coins = game.SellItem(itemId, count);
            if (coins > 0)
                Show("Sold " + Format.Compact(count) + " " + game.Content.ItemName(itemId) + " for " + Format.Compact(coins) + "g",
                    "toast-info", null, Art.Item(ItemIds.Coins));
            return coins;
        }

        /// <summary>Search items from the bank (bird nests) and say what came out (nothing shown if none searched).</summary>
        public long Search(Game game, string itemId, long count)
        {
            var gained = new List<ItemStack>();
            long n = game.SearchItem(itemId, count, gained);
            if (n <= 0) return 0;
            var what = new List<string>();
            foreach (var g in gained) what.Add(Format.Compact(g.Count) + " " + game.Content.ItemName(g.ItemId));
            Show("Searched " + Format.Compact(n) + " " + game.Content.ItemName(itemId) + ": " + (what.Count > 0 ? string.Join(", ", what.ToArray()) : "nothing"),
                "toast-info", null, Art.Item(itemId));
            return n;
        }

        public override void Refresh()
        {
            bool st = Settings.SeeThroughPopups;
            if (st == seeThrough) return;
            seeThrough = st;
            Root.EnableInClassList("toasts-see-through", st);
            foreach (var t in live)
                if (t.parent != null && !t.ClassListContains("toast-out"))
                    t.pickingMode = st ? PickingMode.Ignore : PickingMode.Position;
        }
    }

    /// <summary>"Welcome back" summary of offline progress; shows whenever the runner has a pending report.</summary>
    public sealed class OfflineModal : Panel
    {
        readonly GameRunner runner;
        readonly VisualElement body;
        readonly Carousel scroll;
        OfflineReport shownReport;

        public OfflineModal(GameRunner runner) : base("modal-layer")
        {
            this.runner = runner;
            var dialog = Ui.Div("card", "modal");
            dialog.Add(Ui.Text("Welcome back", "h1"));
            // A long report scrolls (Carousel sized to its content) once the dialog hits its max-height; Collect stays visible.
            scroll = new Carousel("modal-scroll") { FitContent = true };
            body = scroll.Content;
            body.AddToClassList("modal-body");
            dialog.Add(scroll);
            dialog.Add(Ui.Btn("Collect", () => runner.PendingOfflineReport = null, "btn-primary", "modal-ok"));
            Root.Add(dialog);
            Ui.Show(Root, false);
        }

        public override void Refresh()
        {
            var r = runner.PendingOfflineReport;
            Ui.Show(Root, r != null);
            if (r == null || r == shownReport) return;
            shownReport = r;
            Build(r, runner.Game.Content);
            scroll.ScrollToStart();
        }

        void Build(OfflineReport r, GameContent c)
        {
            body.Clear();
            string away = "You were away for " + Format.Duration(r.SecondsAway);
            if (r.Capped) away += " (only " + GameRules.OfflineCapHours + "h counts)";
            body.Add(Ui.Text(away, "dim"));
            if (r.ActionDescription != null) body.Add(Ui.Text(r.ActionDescription, "activity"));
            if (r.StopReason != null) body.Add(Ui.Text("Stopped after " + Format.Duration(r.StoppedAfterSeconds) + ": " + r.StopReason, "danger-text"));
            if (r.ReaperAwaits || r.ReaperMarks > 0)
            {
                var row = Ui.Div("report-row", "report-reaper");
                row.Add(Art.Sprite(Art.Character("reaper"), Art.Px1, "The Reaper"));
                var col = Ui.Div("reaper-report-col");
                col.Add(Ui.Text(r.ReaperAwaits ? ReaperUi.AwaitsLine : ReaperUi.EmptyPocketsLine, "reaper-report-line"));
                col.Add(Ui.Text(r.ReaperAwaits ? "Give him one piece of the gear you fell in to fight again." : ReaperUi.MarkText(), "dim", "small"));
                row.Add(col);
                body.Add(row);
            }

            if (r.Xp.Count > 0)
            {
                body.Add(Ui.Text("Experience", "modal-section"));
                foreach (var kv in r.Xp)
                {
                    var row = Ui.Div("report-row");
                    var dot = Ui.Div("dot");
                    dot.style.backgroundColor = Theme.Skill(kv.Key);
                    row.Add(dot);
                    row.Add(Ui.Text(c.Skill(kv.Key).Name, "report-name"));
                    row.Add(Ui.Text("+" + Format.Compact(kv.Value) + " xp", "good-text"));
                    int[] lv;
                    if (r.Levels.TryGetValue(kv.Key, out lv)) row.Add(Ui.Text("Lv " + lv[0] + " → " + lv[1], "gold-text"));
                    body.Add(row);
                }
            }
            if (r.Pets.Count > 0)
            {
                body.Add(Ui.Text("New pets!", "modal-section"));
                foreach (var p in r.Pets)
                {
                    var row = Ui.Div("report-row", "report-pet");
                    row.Add(HoverCard.Attach(Art.Sprite(Art.Load("Pets", p.Id), Art.Px2, p.Name), WikiKind.Pet, p.Id));
                    row.Add(Ui.Text(p.Name + " joined you", "gold-text"));
                    body.Add(row);
                }
            }
            if (r.Achievements.Count > 0)
            {
                body.Add(Ui.Text("Achievements", "modal-section"));
                foreach (var a in r.Achievements)
                {
                    var row = Ui.Div("report-row");
                    row.Add(Art.Sprite(Art.Skill("achievements"), Art.Px1, a.Name));
                    row.Add(Ui.Text(a.Name + (a.RewardCoins > 0 ? "  +" + Format.Compact(a.RewardCoins) + "g" : ""), "gold-text"));
                    body.Add(row);
                }
            }
            if (r.DailyTasks.Count > 0)
            {
                body.Add(Ui.Text("Daily tasks done", "modal-section"));
                foreach (var t in r.DailyTasks) body.Add(Ui.Text(t.Describe(c), "report-line", "good-text"));
            }
            if (r.Kills > 0) body.Add(Ui.Text("Monsters defeated: " + r.Kills, "report-line"));
            if (r.ForemanTrips.Count > 0)
            {
                var titles = new List<string>();
                foreach (var k in r.ForemanTrips.Keys)
                    if (!titles.Contains(c.Skill(k).ForemanTitle)) titles.Add(c.Skill(k).ForemanTitle);
                body.Add(Ui.Text(string.Join(" & ", titles.ToArray()) + " (items only, no xp)", "modal-section"));
                foreach (var kv in r.ForemanTrips)
                {
                    var skill = c.Skill(kv.Key);
                    var row = Ui.Div("report-row", "report-foreman");
                    var dot = Ui.Div("dot");
                    dot.style.backgroundColor = Theme.Skill(kv.Key);
                    row.Add(dot);
                    row.Add(Ui.Text(skill.Name + " " + skill.ForemanWord, "report-name"));
                    row.Add(Ui.Text(Format.Whole(kv.Value) + (kv.Value == 1 ? " trip" : " trips") + ForemanWhere(c, r, kv.Key), "dim"));
                    body.Add(row);
                    string got = ForemanGot(c, r, kv.Key);
                    if (got != null) body.Add(Ui.Text(got, "report-foreman-items", "good-text"));
                }
            }
            if (r.Items.Count > 0)
            {
                body.Add(Ui.Text("Items", "modal-section"));
                var grid = Ui.Div("report-items");
                foreach (var kv in r.Items)
                {
                    var item = c.Item(kv.Key);
                    var chip = Ui.Div("report-item", kv.Value < 0 ? "used" : "gained");
                    chip.Add(ItemIcon.Make(item, kv.Key, "icon-small"));
                    chip.Add(Ui.Text((kv.Value > 0 ? "+" : "") + Format.Compact(kv.Value), "report-count"));
                    chip.Add(item != null
                        ? WikiLinks.Make(Ui.Text(item.Name, "dim", "small"), WikiKind.Item, item.Id, () => runner.PendingOfflineReport = null)
                        : Ui.Text(kv.Key, "dim", "small"));
                    grid.Add(chip);
                }
                body.Add(grid);
            }
        }
        /// <summary>" at Oak Tree" (or " at Oak Tree, Willow Tree" if the foreman was moved), "" if unknown.</summary>
        static string ForemanWhere(GameContent c, OfflineReport r, string skillId)
        {
            Dictionary<string, long> nodes;
            if (!r.ForemanNodes.TryGetValue(skillId, out nodes) || nodes.Count == 0) return "";
            var names = new List<string>();
            foreach (var n in nodes.Keys)
            {
                var node = c.Node(skillId, n);
                names.Add(node != null ? node.Name : n);
            }
            return " at " + string.Join(", ", names.ToArray());
        }

        /// <summary>"Brought back +612 Logs, +3 Bird Nest", or null if nothing.</summary>
        static string ForemanGot(GameContent c, OfflineReport r, string skillId)
        {
            Dictionary<string, long> items;
            if (!r.ForemanItems.TryGetValue(skillId, out items) || items.Count == 0) return null;
            var parts = new List<string>();
            foreach (var kv in items)
            {
                var item = c.Item(kv.Key);
                parts.Add("+" + Format.Compact(kv.Value) + " " + (item != null ? item.Name : kv.Key));
            }
            return "Brought back " + string.Join(", ", parts.ToArray());
        }
    }

    /// <summary>Item sprite (64 px for "icon-large", 32 px for "icon-small"); initials tile if the art is missing.
    /// Hovering it shows the item's <see cref="HoverCard"/>.</summary>
    public static class ItemIcon
    {
        public static VisualElement Make(ItemDef item, string fallbackId, string sizeClass)
        {
            return HoverCard.Attach(Plain(item, fallbackId, sizeClass), WikiKind.Item, item != null ? item.Id : fallbackId);
        }

        /// <summary>The sprite alone, without a hover card (used inside the card itself).</summary>
        public static VisualElement Plain(ItemDef item, string fallbackId, string sizeClass)
        {
            string id = item != null ? item.Id : fallbackId;
            var tex = Art.Item(id);
            int px = sizeClass == "icon-small" ? Art.Px1 : Art.Px2;
            var icon = Art.Sprite(tex, px, item != null ? item.Name : fallbackId, "item-icon", sizeClass);
            if (tex == null && item != null) icon.AddToClassList(Theme.Category(item.Category));
            else if (tex == null) icon.AddToClassList("unknown-item");
            return icon;
        }
    }
}
