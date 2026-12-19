using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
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

        /// <summary>A "can't do that" toast still up, by its text: the same refusal again shakes it instead of stacking a copy.</summary>
        readonly Dictionary<string, VisualElement> refusals = new Dictionary<string, VisualElement>();
        /// <summary>When each toast is due to leave (pushed back while its refusal is repeated).</summary>
        readonly Dictionary<VisualElement, float> leaveAt = new Dictionary<VisualElement, float>();
        readonly Dictionary<VisualElement, float> shakeUntil = new Dictionary<VisualElement, float>();
        const float ShakeLength = 0.3f, ShakeStep = 0.035f, ShakePx = 6f;

        public void Show(string text, string cls, Color? accent = null, Texture2D icon = null, float lifetime = Lifetime)
        {
            VisualElement same;
            if (cls == "toast-danger" && refusals.TryGetValue(text, out same) && same.parent != null && !same.ClassListContains("toast-out"))
            {
                leaveAt[same] = Time.unscaledTime + lifetime;
                Shake(same);
                return;
            }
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
            if (cls == "toast-danger") refusals[text] = t;

            UiRoot.After(0.02f, () => t.AddToClassList("toast-in"));
            leaveAt[t] = Time.unscaledTime + lifetime;
            UiRoot.After(lifetime, () => Expire(t, text));
        }

        /// <summary>
        /// A refusal over the thing that was clicked (a node card), not in the corner stack: the toast floats just above
        /// <paramref name="anchor"/> (below it if there's no room), in the screen layer next to the stack, and rises in.
        /// The same refusal again shakes it, as in the stack. Placed once, when its size is known.
        /// </summary>
        public void ShowAbove(VisualElement anchor, string text, Texture2D icon = null, float lifetime = 2.5f)
        {
            var layer = Root.parent;
            if (anchor == null || anchor.panel == null || layer == null) { Show(text, "toast-danger", null, icon, lifetime); return; }
            VisualElement same;
            if (refusals.TryGetValue(text, out same) && same.parent != null && !same.ClassListContains("toast-out"))
            {
                leaveAt[same] = Time.unscaledTime + lifetime;
                Shake(same);
                return;
            }
            var t = Ui.Div("toast", "toast-danger", "toast-anchored");
            t.Add(Ui.Div("toast-accent"));
            if (icon != null) t.Add(Art.Sprite(icon, Art.Px2, "", "toast-icon"));
            t.Add(Ui.Text(text, "toast-text"));
            Wire(t);
            layer.Insert(layer.IndexOf(Root) + 1, t);
            refusals[text] = t;
            EventCallback<GeometryChangedEvent> place = null;
            place = e =>
            {
                float w = t.layout.width, h = t.layout.height, lw = layer.layout.width;
                if (float.IsNaN(w) || w <= 0 || h <= 0) return;
                t.UnregisterCallback(place);
                Rect wb = anchor.worldBound;
                var p0 = layer.WorldToLocal(wb.position);
                var r = new Rect(p0.x, p0.y, wb.width, wb.height);
                float x = Mathf.Clamp(r.center.x - w / 2, 8f, Mathf.Max(8f, lw - w - 8f));
                float y = r.yMin - h - 6f;
                if (y < AboveMinY) y = r.yMax + 6f;
                t.style.left = x;
                t.style.top = y;
                UiRoot.After(0.02f, () => t.AddToClassList("toast-in"));
            };
            t.RegisterCallback(place);
            leaveAt[t] = Time.unscaledTime + lifetime;
            UiRoot.After(lifetime, () => Expire(t, text));
        }

        /// <summary>A toast over a node never goes higher than this (layer px): the top bar stays clear.</summary>
        const float AboveMinY = 70f;

        /// <summary>Leaves when its (possibly pushed back) time is up.</summary>
        void Expire(VisualElement t, string text)
        {
            float at;
            if (leaveAt.TryGetValue(t, out at) && at > Time.unscaledTime + 0.01f) { UiRoot.After(at - Time.unscaledTime, () => Expire(t, text)); return; }
            leaveAt.Remove(t);
            VisualElement r;
            if (refusals.TryGetValue(text, out r) && r == t) refusals.Remove(text);
            Leave(t);
        }

        /// <summary>Side-to-side wobble (".toast-shake" turns easing off), kept going while it is asked again.</summary>
        void Shake(VisualElement t)
        {
            bool running = shakeUntil.ContainsKey(t);
            shakeUntil[t] = Time.unscaledTime + ShakeLength;
            if (running) return;
            t.AddToClassList("toast-shake");
            int step = 0;
            Action tick = null;
            tick = () =>
            {
                float until;
                bool going = shakeUntil.TryGetValue(t, out until) && Time.unscaledTime < until && t.parent != null
                    && !t.ClassListContains("toast-out") && !t.ClassListContains("toast-drag");
                if (!going)
                {
                    shakeUntil.Remove(t);
                    t.RemoveFromClassList("toast-shake");
                    if (!t.ClassListContains("toast-drag") && !t.ClassListContains("toast-out")) t.style.translate = StyleKeyword.Null;
                    return;
                }
                float k = (until - Time.unscaledTime) / ShakeLength; // dies down unless clicked again
                t.style.translate = new Translate((step++ % 2 == 0 ? 1f : -1f) * ShakePx * (0.4f + 0.6f * k), 0);
                UiRoot.After(ShakeStep, tick);
            };
            tick();
        }

        float lift;
        const float LiftGap = 10f, LiftSpeed = 14f;

        /// <summary>
        /// Every frame: while the achievement plaque (<paramref name="cover"/>, in the same parent's space) is up under
        /// the stack, the stack rises above it instead of the two overlapping. A margin, not a translate, so the item
        /// pop-ups riding on the stack (<see cref="GainFeed.Avoid"/>) rise with it.
        /// </summary>
        public void Avoid(Rect? cover, float dt)
        {
            float target = 0f;
            if (cover.HasValue && Root.layout.height > 0.5f)
            {
                Rect c = cover.Value, s = Root.layout;
                bool sideBySide = c.xMax <= s.xMin || s.xMax <= c.xMin;
                if (!sideBySide) target = Mathf.Max(0f, s.yMax + lift - c.yMin + LiftGap);
            }
            float next = Mathf.Abs(target - lift) < 0.5f ? target : lift + (target - lift) * (1f - Mathf.Exp(-LiftSpeed * dt));
            if (next == lift) return;
            lift = next;
            if (lift > 0f) Root.style.marginBottom = lift;
            else Root.style.marginBottom = StyleKeyword.Null;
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

    /// <summary>"Welcome back" summary of offline progress (<see cref="AwayReport"/>); shows whenever the runner has a
    /// pending report. After a profile load the keep doors show it instead.</summary>
    public sealed class OfflineModal : Panel
    {
        readonly GameRunner runner;
        readonly AwayReport report;
        OfflineReport shownReport;
        bool closing;

        /// <summary>Seconds the close takes ("away-layer-out" in modal.uss) before the report is cleared.</summary>
        const float CloseSeconds = 0.22f;

        public OfflineModal(GameRunner runner) : base("modal-layer")
        {
            this.runner = runner;
            report = new AwayReport(runner, Close, true, "card", "away-modal");
            Root.Add(report.Root);
            Ui.Show(Root, false);
        }

        public override void Refresh()
        {
            var r = runner.PendingOfflineReport;
            Ui.Show(Root, r != null);
            if (r == null) return;
            if (r != shownReport)
            {
                shownReport = r;
                report.Build(runner.Game.State.ProfileName, false, r);
                // The scrim fades in and the card rises into place ("away-layer" in modal.uss), then the header
                // comes in piece by piece and the report reveals after it.
                closing = false;
                Root.pickingMode = PickingMode.Position;
                Root.AddToClassList("away-layer");
                Root.RemoveFromClassList("away-layer-out");
                Root.RemoveFromClassList("away-layer-in");
                var layer = Root;
                UiRoot.After(0.02f, () => layer.AddToClassList("away-layer-in"));
                report.Intro();
                report.Play(0.25f + AwayReport.IntroSeconds);
            }
            report.Tick(Time.unscaledDeltaTime);
        }

        /// <summary>Collect (or a wiki link out): the card lifts and shrinks as the scrim fades, then the report clears.</summary>
        void Close()
        {
            if (closing) return;
            closing = true;
            var r = shownReport;
            Root.pickingMode = PickingMode.Ignore;
            Root.AddToClassList("away-layer-out");
            Root.RemoveFromClassList("away-layer-in");
            AudioManager.Sfx("claim", 0.5f);
            UiRoot.After(CloseSeconds, () =>
            {
                closing = false;
                if (runner.PendingOfflineReport == r) runner.PendingOfflineReport = null;
            });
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
