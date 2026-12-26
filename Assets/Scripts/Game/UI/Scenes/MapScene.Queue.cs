using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Auto explore and the tile queue (rules: Game.MapQueue.cs) on one small plate, top left of the map: AUTO (lit while
    /// on) and QUEUE (on: clicking a tile adds it to the end of the line, or takes a queued one out, in place of picking
    /// it). With tiles queued it says how many, and START and CLEAR show beside it. Queued tiles wear their place in the
    /// line; the drawer has an add / remove button for the picked tile.
    /// </summary>
    public sealed partial class MapScene
    {
        bool queueMode;
        Button autoBtn, queueEdit, drawerQueue;
        VisualElement queueTools;
        readonly Label[] queueNums = new Label[WorldMap.Tiles];
        long queueStamp;

        VisualElement BuildControls()
        {
            var plate = Ui.Div("row", "map-controls");
            autoBtn = Ui.Btn("AUTO", () => { game.SetAutoExplore(!game.State.MapAutoExplore); autoStamp = 0; }, "seg-btn", "map-tool");
            HoverCard.Hint(autoBtn, "Auto explore. On: after charting a tile (and once the queue is done), go on to the next tile of the same land. Off: stop there.");
            plate.Add(autoBtn);
            plate.Add(Ui.Div("map-tool-rule"));
            queueEdit = Ui.Btn("QUEUE", () => SetQueueMode(!queueMode), "seg-btn", "map-tool");
            HoverCard.Hint(queueEdit, "On: click tiles to line them up, in order (click a queued one to take it out). The survey works through them, whatever the land; then Auto explore takes over.");
            plate.Add(queueEdit);
            queueTools = Ui.Div("row"); // only with tiles in the queue
            queueTools.Add(Ui.Btn("Start", StartQueue, "btn-small", "btn-primary", "map-queue-btn"));
            queueTools.Add(Ui.Btn("Clear", () => { game.ClearMapQueue(); queueStamp = 0; mapStamp = 0; }, "btn-small", "btn-ghost", "map-queue-btn"));
            plate.Add(queueTools);
            return plate;
        }

        /// <summary>The number badge on a queued tile (made for every tile with land).</summary>
        void AddQueueNum(int t, VisualElement tile)
        {
            var num = Ui.Text("", "map-queue-num");
            Ui.NoPicking(num);
            Ui.Show(num, false);
            queueNums[t] = num;
            tile.Add(num);
        }

        void SetQueueMode(bool on)
        {
            queueMode = on;
            queueEdit.EnableInClassList("selected", on);
            Root.EnableInClassList("queue-mode", on);
            captionStamp = 0;
        }

        void StartQueue()
        {
            string reason;
            if (!game.StartMapQueue(out reason)) toasts.Show(reason, "toast-danger");
            else SetQueueMode(false);
            mapStamp = 0;
        }

        /// <summary>Queue mode's click: add the tile to the end of the line, or take it out if it's in.</summary>
        void ToggleQueued(int tile)
        {
            if (game.State.MapQueue.Contains(tile)) game.UnqueueTile(tile);
            else
            {
                string reason;
                if (!game.QueueTile(tile, out reason)) toasts.Show(reason, "toast-danger");
            }
            queueStamp = 0;
        }

        /// <summary>The drawer's small button: add the picked tile to the queue, or take it out.</summary>
        Button BuildDrawerQueue()
        {
            drawerQueue = Ui.Btn("", () => { if (picked != Cartography.NoTile) ToggleQueued(picked); }, "btn-small", "map-info-queue");
            return drawerQueue;
        }

        void RefreshQueue()
        {
            var q = game.State.MapQueue;
            var stamp = new Stamp().Add(q.Count).Add(picked).Add(game.State.MapCharted.Count).Add(game.State.PoisExplored.Count);
            foreach (int t in q) stamp.Add(t);
            if (!stamp.Changed(ref queueStamp)) return;
            // Numbers in line order, done tiles skipped (Core drops them as the survey moves on).
            var shown = new HashSet<int>();
            int place = 0;
            foreach (int t in q)
            {
                if (!WorldMap.InRange(t) || queueNums[t] == null || !Open(t)) continue;
                place++;
                shown.Add(t);
                Ui.SetText(queueNums[t], place.ToString());
                Ui.Show(queueNums[t], true);
            }
            for (int t = 0; t < WorldMap.Tiles; t++)
                if (queueNums[t] != null && !shown.Contains(t)) Ui.Show(queueNums[t], false);
            Ui.SetText(queueEdit, place == 0 ? "QUEUE" : "QUEUE " + place);
            Ui.Show(queueTools, place > 0);
            if (drawerQueue != null && picked != Cartography.NoTile)
            {
                bool queued = shown.Contains(picked);
                bool can = queued || (WorldMap.Chartable(picked) && NodeAt(picked) != null && Open(picked));
                Ui.SetText(drawerQueue, queued ? "Remove from queue" : "Add to queue");
                Ui.Show(drawerQueue, can);
            }
        }

        bool Open(int t) { return game.MapQueueOpen(t); }
    }
}
