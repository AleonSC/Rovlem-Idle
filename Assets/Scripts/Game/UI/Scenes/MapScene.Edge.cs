using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The edge of the world on the map (WorldEdge; mockups/edge-of-world): the rim art (Art/Ui/world_rim: the ice wall
    /// round the map, the firmament past it) hangs off the canvas's edges, under the fog. A click past the map's edge
    /// (on one of four strips round the canvas) picks the wall or, through The Crack, the firmament, once the fog there has
    /// lifted: the drawer shows its node (never charted: "SURVEYS 0 / ?") and its big ribbon tries it. The pennant
    /// stands there while it's tried, and each try's remark (ActionCompletedInfo.Remark) shows in a speech bubble over it.
    /// </summary>
    public sealed partial class MapScene
    {
        const float BubbleSeconds = 6f;

        VisualElement rim, rimPicked, bubble;
        Label bubbleText;
        EdgeSite edgePick = EdgeSite.None;
        /// <summary>Where on the rim the pennant stands for each site (the last spot picked there).</summary>
        int wallCol = WorldMap.Cols / 2, wallRow = -1, skyCol = WorldMap.Cols + 1, skyRow = (WorldEdge.CrackFrom + WorldEdge.CrackTo) / 2;
        float bubbleUntil;
        static float lastShown = -10f;

        /// <summary>A map is on screen to show remarks in its bubble (GameScreen toasts them otherwise).</summary>
        public static bool ShowingRemarks { get { return Time.unscaledTime - lastShown < 0.5f; } }

        void BuildEdge()
        {
            var art = Art.Load("Ui", "world_rim");
            rim = Ui.Div("map-rim");
            if (art != null) rim.style.backgroundImage = new StyleBackground(art);
            Ui.NoPicking(rim);
            OverRim(rim);
            canvas.Insert(0, rim); // over the map's art, under the tiles' overlays, the pennant and the fog
            rimPicked = Ui.Div("map-tile", "picked", "map-rim-picked");
            Ui.NoPicking(rimPicked);
            rimPicked.style.width = Length.Percent(100f / WorldMap.Cols);
            rimPicked.style.height = Length.Percent(100f / WorldMap.Rows);
            canvas.Add(rimPicked);
            bubble = Banner.Card("map-bubble");
            Ui.NoPicking(bubble);
            Label who;
            bubble.Add(Banner.Kicker("YOU", out who, "map-bubble-who"));
            bubbleText = Ui.Text("", "map-bubble-text");
            bubble.Add(bubbleText);
            canvas.Add(bubble);
            Ui.Show(rimPicked, false);
            Ui.Show(bubble, false);
            // Clicks past the map's edge: a strip along each side, over the rim (north and south run the full width).
            int r = WorldEdge.Rim, cols = WorldMap.Cols, rows = WorldMap.Rows;
            RimStrip(-r, -r, cols + 2 * r, r);
            RimStrip(-r, rows, cols + 2 * r, r);
            RimStrip(-r, 0, r, rows);
            RimStrip(cols, 0, r, rows);
        }

        /// <summary>A clickable strip of rim, <paramref name="w"/> x <paramref name="h"/> tiles from (c0, r0).</summary>
        void RimStrip(int c0, int r0, int w, int h)
        {
            var strip = Ui.Div("map-rim-strip");
            strip.style.left = Length.Percent(100f * c0 / WorldMap.Cols);
            strip.style.top = Length.Percent(100f * r0 / WorldMap.Rows);
            strip.style.width = Length.Percent(100f * w / WorldMap.Cols);
            strip.style.height = Length.Percent(100f * h / WorldMap.Rows);
            Ui.OnClick(strip, e =>
            {
                e.StopPropagation();
                float sw = strip.layout.width, sh = strip.layout.height;
                if (dragged || queueMode || sw <= 0 || sh <= 0) return;
                PickEdge(c0 + Mathf.FloorToInt(e.localPosition.x / sw * w), r0 + Mathf.FloorToInt(e.localPosition.y / sh * h));
            });
            canvas.Insert(0, strip); // under the fog (which takes no clicks)
        }

        /// <summary>The edge node the player is working now, or null.</summary>
        NodeDef ActiveEdge()
        {
            var sa = game.CurrentAction as SkillAction;
            return sa != null && sa.Node.Edge != EdgeSite.None ? sa.Node : null;
        }

        NodeDef EdgeNode(EdgeSite site)
        {
            return site == EdgeSite.Wall ? game.Content.Node(Cartography.SkillId, WorldEdge.WallNodeId)
                : site == EdgeSite.Sky ? game.Content.Node(Cartography.SeaSkillId, WorldEdge.SkyNodeId) : null;
        }

        /// <summary>A click past the map's edge: picks the wall or the firmament there if the fog has lifted off it (a
        /// second click on the picked site tries it).</summary>
        void PickEdge(int col, int row)
        {
            var site = WorldEdge.SiteAt(col, row);
            if (site == EdgeSite.None || revealed == null || !revealed[WorldEdge.BorderTile(col, row)]) return;
            bool again = edgePick == site && (site == EdgeSite.Wall ? wallCol == col && wallRow == row : true);
            if (site == EdgeSite.Wall) { wallCol = col; wallRow = row; }
            else { skyCol = col; skyRow = row; }
            picked = Cartography.NoTile;
            edgePick = site;
            infoStamp = 0;
            mapStamp = 0;
            captionStamp = 0;
            if (again) EdgeAct();
        }

        /// <summary>From a wiki page (GameScreen.GoToNode): picks the first of the wall the fog has lifted off, without trying it.</summary>
        void ShowEdge(EdgeSite site)
        {
            edgePick = EdgeSite.None; // so it's a first click, which only picks
            for (int r = -1; r <= WorldMap.Rows; r++)
                for (int c = -1; c <= WorldMap.Cols; c++)
                {
                    if (WorldEdge.SiteAt(c, r) != site) continue;
                    PickEdge(c, r);
                    if (edgePick == EdgeSite.None) continue;
                    LookAt(c, r);
                    return;
                }
        }

        /// <summary>The ribbon: try the picked site, or work faster at it.</summary>
        void EdgeAct()
        {
            var n = EdgeNode(edgePick);
            if (n == null) return;
            if (ActiveEdge() == n) { game.ActiveClick(); return; }
            string reason;
            if (!game.StartSkill(n.SkillId, n.Id, out reason)) toasts.Show(reason, "toast-danger");
            mapStamp = 0;
        }

        /// <summary>Where the pennant stands on the rim: at the site being tried, else the picked one while no survey runs.
        /// False for neither.</summary>
        bool EdgeMarker(out int col, out int row)
        {
            var active = ActiveEdge();
            var site = active != null ? active.Edge : edgePick;
            col = site == EdgeSite.Wall ? wallCol : skyCol;
            row = site == EdgeSite.Wall ? wallRow : skyRow;
            return site != EdgeSite.None && (active != null || (picked == Cartography.NoTile && Active() == null));
        }

        /// <summary>The rim's part of a redraw: the picked site's outline, and the pennant if it stands on the rim.</summary>
        void RedrawEdge()
        {
            int col, row;
            Ui.Show(rimPicked, edgePick != EdgeSite.None);
            if (edgePick != EdgeSite.None)
            {
                rimPicked.style.left = Length.Percent(100f * (edgePick == EdgeSite.Wall ? wallCol : skyCol) / WorldMap.Cols);
                rimPicked.style.top = Length.Percent(100f * (edgePick == EdgeSite.Wall ? wallRow : skyRow) / WorldMap.Rows);
            }
            if (!EdgeMarker(out col, out row)) return;
            Ui.Show(marker, true); // it may have been hidden on a point of interest
            marker.style.left = Length.Percent(100f * (col + 0.5f) / WorldMap.Cols);
            marker.style.top = Length.Percent(100f * (row + 0.6f) / WorldMap.Rows);
            marker.EnableInClassList("idle", ActiveEdge() == null);
        }

        /// <summary>A try's remark in the bubble over the pennant (below it on the north rim, where above is off the map).</summary>
        void ShowRemark(ActionCompletedInfo info)
        {
            int col, row;
            if (info.Remark == null || !EdgeMarker(out col, out row)) return;
            Ui.SetText(bubbleText, "\"" + info.Remark + "\"");
            bubble.style.left = Length.Percent(100f * (col + 0.5f) / WorldMap.Cols);
            bool below = row < 3;
            bubble.style.top = Length.Percent(100f * (row + (below ? 1.2f : -0.3f)) / WorldMap.Rows);
            bubble.EnableInClassList("below", below);
            Ui.Show(bubble, true);
            bubbleUntil = Time.unscaledTime + BubbleSeconds;
        }

        /// <summary>Each refresh: the map is on screen (for <see cref="ShowingRemarks"/>), and the bubble fades in time.</summary>
        void RefreshEdge()
        {
            lastShown = Time.unscaledTime;
            if (bubbleUntil > 0 && Time.unscaledTime > bubbleUntil) { bubbleUntil = 0; Ui.Show(bubble, false); }
        }

        static string RimSide(int col, int row)
        {
            return row < 0 ? "North rim" : row >= WorldMap.Rows ? "South rim" : col < 0 ? "West rim" : "East rim";
        }

        string EdgeCaption()
        {
            var active = ActiveEdge();
            if (active != null) return active.Edge == EdgeSite.Wall ? "Surveying the Ice Wall · it will not chart" : "Sailing into the firmament · it will not move";
            if (edgePick == EdgeSite.Wall) return "The Ice Wall · " + RimSide(wallCol, wallRow).ToLowerInvariant();
            if (edgePick == EdgeSite.Sky) return "The Crack · east rim";
            return null;
        }

        /// <summary>The drawer for the picked edge site (the banner look of a tile's: tag, portrait, text, timer, the
        /// surveys that never move, what a try gives, the ribbon).</summary>
        void RefreshEdgeInfo()
        {
            var st = game.State;
            var n = EdgeNode(edgePick);
            if (n == null) return;
            var active = ActiveEdge();
            bool working = active == n;
            var sa = game.CurrentAction as SkillAction;
            infoTimer.Set(working && sa != null ? sa.Progress01 : 0);
            double tries = st.Stats.Get(Stat.NodeActions(n.Id));
            if (!new Stamp().Add((long)edgePick).Add(wallCol).Add(wallRow).Add(skyCol).Add(skyRow).Add(working).Add(tries).Add(st.Level(n.SkillId)).Add(game.StatVersion)
                .Add(st.MapCharted.Count).Add(st.SeaCharted.Count).Changed(ref infoStamp)) return;
            bool wall = edgePick == EdgeSite.Wall;
            string why = game.NodeLockReason(n);
            Ui.SetText(infoStatus, wall ? "THE EDGE" : "THE SKY");
            infoStatus.EnableInClassList("good", false);
            infoStatus.EnableInClassList("off", false);
            infoStatus.EnableInClassList("sea", false);
            infoStatus.EnableInClassList("ice", true);
            Ui.SetText(infoCoord, "TILE " + (wall ? wallCol + "," + wallRow : skyCol + "," + skyRow));
            Ui.Show(infoHero, true);
            Art.Set(infoNodeArt, Art.Node(n));
            Ui.SetText(infoLevel, wall ? "LV ?" : "LV " + n.LevelRequired); // the wall's height is anyone's guess
            Ui.SetText(infoTitle, n.Name);
            Ui.SetText(infoLand, wall ? RimSide(wallCol, wallRow).ToUpperInvariant() : "THE CRACK · EAST RIM · SAILING");
            Ui.Show(infoLand, true);
            Ui.SetText(infoText, WorldEdge.About(edgePick));
            Ui.SetText(infoWhy, why ?? "");
            Ui.Show(infoWhy, why != null);
            RefreshRewards(null, false);
            Ui.Show(infoTimer, true);
            infoTimer.SetStats(game.ActionSeconds(n), game.XpPerAction(n));
            Ui.Show(countBar, true);
            Ui.SetText(infoCount, (wall ? "SURVEYS" : "SOUNDINGS") + " 0 / ?");
            countBar.Set(0);
            var item = game.Content.Item(WorldEdge.FirstItem(edgePick));
            string first = item != null ? item.Name : WorldEdge.FirstItem(edgePick);
            string gives = tries <= 0
                ? "Never charts. First " + (wall ? "try" : "voyage") + ": the " + (wall ? "Edge of the World" : "Solid, Rude") + " achievement and a " + first
                    + ". Every " + (wall ? "try" : "voyage") + ": XP and a remark from you."
                : wall ? "Tried " + Format.Whole(tries) + (tries == 1 ? " time" : " times") + ". Surveys: still 0. The wall: unimpressed."
                : "Sailed into it " + Format.Whole(tries) + (tries == 1 ? " time" : " times") + ". The sky: still there.";
            Ui.SetText(infoGivesText, gives);
            Ui.Show(infoGives, true);

            bool canAct = why == null;
            int left = n.LevelRequired - st.Level(n.SkillId);
            string act = !canAct ? (left > 0 ? "Level " + n.LevelRequired : "Locked")
                : working ? (wall ? "Survey faster" : "Sail faster") : wall ? "Survey anyway" : "Sail into it";
            string hint = working ? "Click anywhere here to work faster"
                : !canAct && left > 0 ? (left == 1 ? "1 level to go" : left + " levels to go")
                : wall ? "It will not chart. You can try." : "Needs a ship (Sailing " + n.LevelRequired + ")";
            info.EnableInClassList("working", working);
            Ui.SetText(infoAct, act.ToUpperInvariant());
            infoAct.SetEnabled(canAct);
            infoAct.EnableInClassList("btn-primary", canAct);
            infoAct.EnableInClassList("btn-secondary", !canAct);
            infoRibbon.EnableInClassList("off", !canAct);
            infoRibbon.EnableInClassList("long", act.Length > 14);
            Ui.Show(infoRibbon, true);
            Ui.SetText(infoHint, hint);
            Ui.Show(infoHint, true);
        }
    }
}
