using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Small "+3 Oak Logs (120)" popups (gained, then how many are banked) in a corner for every item gained (<see cref="Game.ItemGained"/>). Corner set in Settings. A repeat of an
    /// item still on screen bumps its count and restarts its timer instead of adding a row. A panel with a spare
    /// column (<see cref="IGainLane"/>, e.g. the shop header in portrait) can host the rows instead: see <see cref="Dock"/>.
    /// </summary>
    public sealed class GainFeed : Panel
    {
        /// <summary>Most rows shown at once (the oldest goes first). Corners show 5; the Gains tray fewer.</summary>
        public int MaxShown
        {
            get { return maxShown; }
            set { maxShown = System.Math.Max(1, value); while (live.Count > maxShown) { live[0].El.RemoveFromHierarchy(); live.RemoveAt(0); } }
        }
        int maxShown = CornerRows;
        public const int CornerRows = 5;
        /// <summary>Rows on screen now (fading ones included).</summary>
        public int Shown { get { return live.Count; } }
        const float Lifetime = 2.5f;

        sealed class Row
        {
            public VisualElement El;
            public Label Count;
            public Label Owned;
            public string ItemId;
            public long Total;
            public int Version; // bumped on every merge so older fade-outs don't fire
        }

        readonly List<Row> live = new List<Row>();
        Game game;
        VisualElement dock;        // the lane the rows sit in, or null for the Settings corner
        VisualElement homeParent;  // where the feed lives when not docked
        VisualElement homeBefore;  // its previous sibling there, so it goes back at the same depth
        float lift;                // px the feed is raised to clear the toast stack (eased)

        public GainFeed() : base("gain-feed") { Root.pickingMode = PickingMode.Ignore; Refresh(); }

        public void Bind(Game g)
        {
            if (game != null) game.ItemGained -= OnGained;
            Clear();
            game = g;
            if (game != null) game.ItemGained += OnGained;
        }

        public override void Unbind() { Bind(null); }

        void Clear()
        {
            foreach (var r in live) r.El.RemoveFromHierarchy();
            live.Clear();
        }

        void OnGained(string itemId, long count)
        {
            if (game == null || game.IsSimulating || !Settings.LootPopups) return;
            var row = live.Find(r => r.ItemId == itemId);
            if (row == null)
            {
                row = Make(itemId);
                live.Add(row);
                Root.Add(row.El);
                while (live.Count > maxShown) { live[0].El.RemoveFromHierarchy(); live.RemoveAt(0); }
                var el = row.El;
                UiRoot.After(0.02f, () => el.AddToClassList("gain-in"));
            }
            else
            {
                row.El.AddToClassList("gain-in"); // back in if it had started fading
                row.El.RemoveFromClassList("gain-bump");
                var el = row.El;
                UiRoot.After(0.02f, () => el.AddToClassList("gain-bump"));
                UiRoot.After(0.15f, () => el.RemoveFromClassList("gain-bump"));
            }
            row.Total += count;
            Ui.SetText(row.Count, "+" + Format.Compact(row.Total));
            Ui.SetText(row.Owned, "(" + Format.Compact(game.State.Bank.Count(itemId)) + ")");
            int v = ++row.Version;
            var r0 = row;
            UiRoot.After(Lifetime, () => { if (r0.Version == v) r0.El.RemoveFromClassList("gain-in"); });
            UiRoot.After(Lifetime + 0.3f, () =>
            {
                if (r0.Version != v) return;
                r0.El.RemoveFromHierarchy();
                live.Remove(r0);
            });
        }

        Row Make(string itemId)
        {
            var item = game.Content.Item(itemId);
            var el = Ui.Div("gain-row");
            el.Add(ItemIcon.Plain(item, itemId, "icon-small"));
            var count = Ui.Text("", "gain-count");
            el.Add(count);
            el.Add(Ui.Text(item != null ? item.Name : itemId, "gain-name"));
            var owned = Ui.Text("", "gain-owned");
            el.Add(owned);
            Ui.NoPicking(el); // taps go through to the cards below
            return new Row { El = el, Count = count, Owned = owned, ItemId = itemId };
        }

        static readonly string[] CornerClasses = { "gain-bl", "gain-br", "gain-tl", "gain-tr", "gain-r" }; // as Settings.GainPopupCorners

        /// <summary>Follows the corner chosen in Settings (unless docked in a panel's lane).</summary>
        public override void Refresh()
        {
            int c = Settings.GainPopupCorner;
            for (int i = 0; i < CornerClasses.Length; i++) Root.EnableInClassList(CornerClasses[i], dock == null && i == c);
            Root.EnableInClassList("gain-docked", dock != null);
        }

        const float StackGap = 6f;   // px between the feed and the toast stack under it
        const float LiftSpeed = 14f; // easing rate: about 0.3s to settle

        /// <summary>Per frame: while the feed sits in a bottom corner over <paramref name="stack"/> (the toasts), raise it
        /// just above the stack, easing up as a toast comes in and back down as one leaves.</summary>
        public void Avoid(VisualElement stack, float dt)
        {
            float target = 0f;
            int c = Settings.GainPopupCorner;
            bool bottom = c == 0 || c == 1 || c == Settings.GainRightSide;
            if (dock == null && bottom && stack != null && stack.parent == Root.parent)
            {
                Rect f = Root.layout, s = stack.layout;
                bool sideBySide = f.xMax <= s.xMin || s.xMax <= f.xMin;
                if (!sideBySide && s.height > 0.5f) target = Mathf.Max(0f, f.yMax - s.yMin + StackGap);
            }
            float next = Mathf.Abs(target - lift) < 0.5f ? target : lift + (target - lift) * (1f - Mathf.Exp(-LiftSpeed * dt));
            if (next == lift) return;
            lift = next;
            if (lift > 0f) Root.style.translate = new Translate(0, -lift);
            else Root.style.translate = StyleKeyword.Null;
        }

        /// <summary>Show the rows inside <paramref name="lane"/> (a panel's spare column), or back in the Settings corner
        /// when null. Cheap when nothing changed, so it can be called every frame.</summary>
        public void Dock(VisualElement lane)
        {
            if (lane == dock) return;
            if (dock == null)
            {
                homeParent = Root.parent;
                int i = homeParent != null ? homeParent.IndexOf(Root) : -1;
                homeBefore = i > 0 ? homeParent[i - 1] : null;
            }
            dock = lane;
            if (lane != null) lane.Add(Root);
            else if (homeParent != null)
            {
                int i = homeBefore != null ? homeParent.IndexOf(homeBefore) : -1;
                homeParent.Insert(i + 1, Root);
            }
            Refresh();
        }
    }

    /// <summary>A panel with room for the item pop-ups (<see cref="GainFeed.Dock"/>).</summary>
    public interface IGainLane
    {
        /// <summary>The element to show them in right now, or null for the usual corner.</summary>
        VisualElement GainLane { get; }
    }
}
