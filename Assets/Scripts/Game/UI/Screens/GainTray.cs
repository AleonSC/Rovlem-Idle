using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Landscape home of the item pop-ups (<see cref="GainFeed"/> docks into <see cref="Body"/>): a "Gains" strip at the
    /// bottom of the sidebar (at the right end of a bottom skill bar), so the pop-ups never cover the panel. Minimize shows only the newest row and the sidebar
    /// menu grows into the space. Unlock takes it out of the sidebar (the menu goes back to full height) into a box the
    /// player drags anywhere by its title; lock puts it back. All three are device settings. Hidden in portrait, where
    /// the pop-ups use the corner from Settings.
    /// </summary>
    public sealed class GainTray
    {
        public const int Rows = 3; // rows shown when not minimized

        public readonly VisualElement Root;
        /// <summary>Where the feed's rows go.</summary>
        public readonly VisualElement Body;
        readonly VisualElement dock, floatHost, floatBefore, empty, minIcon, lockIcon, grip;
        readonly Button minBtn, lockBtn;
        int dragId = -1;
        int applied = -1; // docked/min last shown, so icons and hints only change when they do
        Vector2 dragStart, dragFrom;
        float placedX = float.NaN, placedY = float.NaN;

        /// <param name="dock">Where it docks (its place in the skill bar).</param>
        /// <param name="floatHost">Where it floats when unlocked, just under <paramref name="floatBefore"/>.</param>
        public GainTray(VisualElement dock, VisualElement floatHost, VisualElement floatBefore)
        {
            this.dock = dock;
            this.floatHost = floatHost;
            this.floatBefore = floatBefore;
            Root = Banner.DimCard(Ui.Div("gain-tray")); // a dim banner card, docked or floating
            var head = Ui.Div("gain-tray-head");
            grip = Ui.Div("gain-tray-grip");
            grip.Add(Ui.Text("GAINS", "gain-tray-title"));
            head.Add(grip);
            minBtn = Ui.Btn("", () => Settings.GainTrayMin = !Settings.GainTrayMin, "gain-tray-btn", "gain-tray-min-btn");
            minIcon = Ui.Div("gain-tray-chevron");
            minBtn.Add(minIcon);
            head.Add(minBtn);
            lockBtn = Ui.Btn("", ToggleDock, "gain-tray-btn");
            lockIcon = Ui.Div("gain-tray-lock");
            lockBtn.Add(lockIcon);
            head.Add(lockBtn);
            Root.Add(head);
            Body = Ui.Div("gain-tray-body");
            Body.pickingMode = PickingMode.Ignore;
            empty = Ui.Text("Items you gain show here", "gain-tray-empty");
            empty.pickingMode = PickingMode.Ignore;
            Body.Add(empty);
            Root.Add(Body);
            WireDrag();
            Apply();
        }

        /// <summary>Per frame: docked or floating, minimized or not, and the floating position.</summary>
        public void Refresh(bool portrait, int shown)
        {
            Apply();
            Ui.Show(Root, !portrait);
            Ui.Show(empty, shown == 0);
            if (!Settings.GainTrayDocked && dragId < 0) Place(Settings.GainTrayX, Settings.GainTrayY);
        }

        /// <summary>Rows that fit while docked in a bottom skill bar, whose height is fixed (there's nothing to minimize then); 0 at the sides.</summary>
        public int BarRows;

        /// <summary>Rows the feed should keep for the tray as it is now.</summary>
        public int RowsNow { get { return BarRows > 0 && Settings.GainTrayDocked ? BarRows : Settings.GainTrayMin ? 1 : Rows; } }

        void Apply()
        {
            bool docked = Settings.GainTrayDocked, min = Settings.GainTrayMin;
            var want = docked ? dock : floatHost;
            if (Root.parent != want)
            {
                if (docked) { dock.Add(Root); Root.style.left = StyleKeyword.Null; Root.style.top = StyleKeyword.Null; }
                else floatHost.Insert(floatHost.IndexOf(floatBefore), Root);
                placedX = placedY = float.NaN;
            }
            int state = (docked ? 1 : 0) | (min ? 2 : 0);
            if (state == applied) return;
            applied = state;
            Root.EnableInClassList("gain-tray-floating", !docked);
            Root.EnableInClassList("gain-tray-min", min);
            Art.Set(minIcon, Art.Load("Ui", min ? "chevron_up" : "chevron_down"));
            Art.Set(lockIcon, Art.Load("Ui", docked ? "lock" : "unlock"));
            HoverCard.Hint(minBtn, min ? "Show more pop-ups" : "Show only the newest pop-up");
            HoverCard.Hint(lockBtn, docked ? "Unlock: drag it anywhere" : "Lock back into the skill bar");
        }

        /// <summary>Unlocking keeps the tray where it is on screen; then it's dragged by its title.</summary>
        void ToggleDock()
        {
            if (Settings.GainTrayDocked)
            {
                Rect host = floatHost.worldBound, me = Root.worldBound;
                float freeW = host.width - me.width, freeH = host.height - me.height;
                if (freeW > 0) Settings.GainTrayX = (me.x - host.x) / freeW;
                if (freeH > 0) Settings.GainTrayY = (me.y - host.y) / freeH;
                Settings.GainTrayDocked = false;
            }
            else Settings.GainTrayDocked = true;
            Apply();
        }

        /// <summary>Sets left/top from 0..1 of the free room, so it stays on screen when the window resizes.</summary>
        void Place(float fx, float fy)
        {
            Rect host = floatHost.layout, me = Root.layout;
            if (float.IsNaN(host.width) || float.IsNaN(me.width)) return;
            float x = Mathf.Round(fx * Mathf.Max(0f, host.width - me.width));
            float y = Mathf.Round(fy * Mathf.Max(0f, host.height - me.height));
            if (x == placedX && y == placedY) return;
            placedX = x; placedY = y;
            Root.style.left = x;
            Root.style.top = y;
        }

        void WireDrag()
        {
            grip.RegisterCallback<PointerDownEvent>(e =>
            {
                if (Settings.GainTrayDocked || dragId >= 0) return;
                dragId = e.pointerId;
                dragStart = e.position;
                dragFrom = new Vector2(Root.layout.x, Root.layout.y);
                grip.CapturePointer(dragId);
                Root.AddToClassList("gain-tray-drag");
                e.StopPropagation();
            });
            grip.RegisterCallback<PointerMoveEvent>(e =>
            {
                if (e.pointerId != dragId) return;
                Rect host = floatHost.layout, me = Root.layout;
                float x = Mathf.Clamp(dragFrom.x + e.position.x - dragStart.x, 0f, Mathf.Max(0f, host.width - me.width));
                float y = Mathf.Clamp(dragFrom.y + e.position.y - dragStart.y, 0f, Mathf.Max(0f, host.height - me.height));
                placedX = x; placedY = y;
                Root.style.left = x;
                Root.style.top = y;
            });
            grip.RegisterCallback<PointerUpEvent>(e =>
            {
                if (e.pointerId != dragId) return;
                int pid = dragId;
                EndDrag();
                grip.ReleasePointer(pid);
            });
            grip.RegisterCallback<PointerCaptureOutEvent>(e => { if (dragId >= 0) EndDrag(); });
        }

        /// <summary>Saves where it was dropped.</summary>
        void EndDrag()
        {
            dragId = -1;
            Root.RemoveFromClassList("gain-tray-drag");
            Rect host = floatHost.layout, me = Root.layout;
            float freeW = host.width - me.width, freeH = host.height - me.height;
            if (freeW > 0) Settings.GainTrayX = placedX / freeW;
            if (freeH > 0) Settings.GainTrayY = placedY / freeH;
        }
    }
}
