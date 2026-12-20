using System.Collections.Generic;

namespace Lemrov
{
    public sealed partial class Game
    {
        // ---------------- Cartography's tile queue (GameState.MapQueue) ----------------
        // A line of tiles the player sets on the map, worked in order whatever their land: when one is charted (or its
        // point of interest explored), the survey moves on to the next, switching survey node if the land changes. Once
        // the queue is empty, auto explore does what it always does (on: the nearest tile; off: stop).

        /// <summary>Tiles a queue holds at most.</summary>
        public const int MapQueueMax = 40;

        /// <summary>A queued tile still needs work: uncharted, or its point of interest found and not yet explored.</summary>
        public bool MapQueueOpen(int tile)
        {
            if (!WorldMap.InRange(tile) || !WorldMap.Chartable(tile)) return false;
            if (!Cartography.Charted(State, tile)) return true;
            var poi = Content.PoiAt(tile);
            return Cartography.PoiFound(State, poi) && !Cartography.PoiExplored(State, poi);
        }

        /// <summary>Add a tile to the end of the queue. False (with why) if it has no land to chart, is done already,
        /// is queued already or the queue is full.</summary>
        public bool QueueTile(int tile, out string reason)
        {
            reason = null;
            if (!WorldMap.InRange(tile) || !WorldMap.Chartable(tile) || Cartography.NodeFor(Content, WorldMap.At(tile)) == null)
                reason = "No land to chart there";
            else if (!MapQueueOpen(tile)) reason = "Already charted";
            else if (State.MapQueue.Contains(tile)) reason = "Already in the queue";
            else if (State.MapQueue.Count >= MapQueueMax) reason = "The queue is full (" + MapQueueMax + " tiles)";
            if (reason != null) return false;
            State.MapQueue.Add(tile);
            return true;
        }

        public void UnqueueTile(int tile) { State.MapQueue.Remove(tile); }

        public void ClearMapQueue() { State.MapQueue.Clear(); }

        /// <summary>Drops the tiles that are done (charted, or their point explored) from the queue.</summary>
        public void PruneMapQueue() { State.MapQueue.RemoveAll(t => !MapQueueOpen(t)); }

        /// <summary>The first queued tile still to do (NoTile for none).</summary>
        public int MapQueueHead()
        {
            PruneMapQueue();
            return State.MapQueue.Count > 0 ? State.MapQueue[0] : Cartography.NoTile;
        }

        /// <summary>Why the queue's head can't be worked now (out of reach, locked), or null.</summary>
        public string MapQueueBlock()
        {
            int head = MapQueueHead();
            if (head == Cartography.NoTile) return "The queue is empty";
            var node = Cartography.NodeFor(Content, WorldMap.At(head));
            string tile = node.Name + " (" + WorldMap.Col(head) + "," + WorldMap.Row(head) + ")";
            if (Cartography.Charted(State, head))
            {
                var locked = Cartography.PoiLock(Content, State, Content.PoiAt(head));
                if (locked != null) return "Next in the queue, " + tile + ": " + locked;
            }
            else if (!Cartography.InReach(Content, State, head)) return "Next in the queue, " + tile + ", is out of reach: chart the land next to it first";
            var why = CanStartSkill(Cartography.SkillId, node.Id);
            return why == null ? null : "Next in the queue, " + tile + ": " + why;
        }

        /// <summary>Start (or go on with) the queue: survey its first tile, by its land's node.</summary>
        public bool StartMapQueue(out string reason)
        {
            reason = MapQueueBlock();
            if (reason != null) return false;
            int head = MapQueueHead();
            var node = Cartography.NodeFor(Content, WorldMap.At(head));
            SetSurveyTarget(node.Id, head);
            var sa = current as SkillAction;
            if (sa != null && sa.Node == node) return true;
            return StartSkill(Cartography.SkillId, node.Id, out reason);
        }

        /// <summary>
        /// After a survey charts a tile or explores a point (SkillAction): with tiles queued, go on to the first one
        /// (switching node when its land differs, unless the action queue is running, which keeps its own node); with an
        /// empty queue, auto explore decides (off: stop). A queued tile that can't be worked stops the survey, saying why.
        /// </summary>
        internal void MapMoveOn(NodeDef node, bool charted)
        {
            if (node.Survey != null && node.Survey.Terrain == Cartography.SeaTerrain || MapQueueHead() == Cartography.NoTile)
            {
                // The queue is land for Cartography; Sailing's sea charting only goes on by auto explore.
                if (!State.MapAutoExplore) StopAction(charted ? "Tile charted" : "Explored");
                return;
            }
            string why = MapQueueBlock();
            if (why != null) { StopAction(why); return; }
            int head = MapQueueHead();
            var next = Cartography.NodeFor(Content, WorldMap.At(head));
            SetSurveyTarget(next.Id, head);
            if (next == node) return;
            if (State.QueueActive != null) { StopAction("Next in the queue is other land: the action queue keeps to its node"); return; }
            SetAction(new SkillAction(this, Content.Skill(Cartography.SkillId), next, 0));
        }
    }
}
