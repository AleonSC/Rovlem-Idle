using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The tile queue on the map (rules: Game.MapQueue.cs). A plate next to Auto explore: QUEUE (on: clicking a tile adds
    /// it to the end of the line, or takes a queued one out, in place of picking it), the count, START and CLEAR. Queued
    /// tiles wear their place in the line; the drawer has an add / remove button for the picked tile.
    /// </summary>
    public sealed partial class MapScene
    {
        bool queueMode;
        Button queueEdit, queueStart, queueClear, drawerQueue;
        Label queueCount;
        readonly Label[] queueNums = new Label[WorldMap.Tiles];
        long queueStamp;

        VisualElement BuildQueue()
        {
            var plate = Ui.Div("row", "map-queue");
            queueEdit = Ui.Btn("QUEUE", () => SetQueueMode(!queueMode), "seg-btn", "map-queue-edit");
            HoverCard.Hint(queueEdit, "On: click tiles to line them up, in order (click a queued one to take it out). The survey works through them, whatever the land; then Auto explore takes over.");
            plate.Add(queueEdit);
            queueCount = Ui.Text("", "map-queue-count");
            plate.Add(queueCount);
            queueStart = Ui.Btn("Start", StartQueue, "btn-small", "btn-primary", "map-queue-btn");
            plate.Add(queueStart);
            queueClear = Ui.Btn("Clear", () => { game.ClearMapQueue(); queueStamp = 0; mapStamp = 0; }, "btn-small", "btn-ghost", "map-queue-btn");
            plate.Add(queueClear);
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
            Ui.SetText(queueCount, place == 0 ? "empty" : place == 1 ? "1 tile" : place + " tiles");
            queueStart.SetEnabled(place > 0);
            queueStart.EnableInClassList("btn-primary", place > 0);
            queueStart.EnableInClassList("btn-secondary", place == 0);
            queueClear.SetEnabled(place > 0);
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
