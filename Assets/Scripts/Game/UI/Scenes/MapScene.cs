using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Cartography's scene: the world map (Art/Ui/world_map, painted from Core's WorldMap by Tools/ArtGen) in place of
    /// the work scene. A tile overlay shows what's charted, what's in reach (gold edge) and what's still fog; the tile
    /// being surveyed glows and shows its survey pips, with the surveyor's pennant on it.
    ///
    /// Folded, the strip is the work scene's height (the map at 3x, more if needed to fill its width) and pans to the
    /// focus tile (the one being surveyed, or the one picked). "Expand map" opens the whole map with a side panel about
    /// the picked tile; only this skill's scene expands. Clicking a tile picks it; a tile in reach is also made its terrain's survey target and that survey
    /// starts (clicking the tile already being surveyed works faster, like clicking the node card).
    /// </summary>
    public sealed class MapScene : Panel
    {
        const int TilePx = 10; // world_map.png: 10 px a tile
        const int FoldedScale = 3;
        const string ExpandKey = "fold.cartography-map";

        readonly Game game;
        readonly SkillDef skill;
        readonly Toasts toasts;
        readonly VisualElement view, canvas, marker, info;
        readonly VisualElement[] tiles = new VisualElement[WorldMap.Tiles];
        readonly VisualElement[][] pips = new VisualElement[WorldMap.Tiles][];
        readonly string[] hints = new string[WorldMap.Tiles];
        readonly Label caption;
        readonly Button toggle;
        // Side panel (expanded)
        readonly Label infoStatus, infoCoord, infoTitle, infoText, infoWhy, infoNodeName, infoSurveys, infoTerrain, infoTotal;
        readonly VisualElement infoNode, infoNodeArt;
        readonly Label infoLevel;
        readonly Button infoAct;
        readonly Bar totalBar;

        /// <summary>True when the map art is there (the panel shows the work scene otherwise).</summary>
        public readonly bool Available;
        public static bool HasArt { get { return Art.Load("Ui", "world_map") != null; } }

        int picked = Cartography.NoTile, lastTarget = Cartography.NoTile;
        bool expanded, portrait;
        long mapStamp, infoStamp, panStamp;
        readonly Action<ActionCompletedInfo> onCompleted;

        public MapScene(Game game, SkillDef skill, Toasts toasts) : base("work-scene", "map-scene")
        {
            this.game = game;
            this.skill = skill;
            this.toasts = toasts;
            var map = Art.Load("Ui", "world_map");
            Available = map != null;
            if (!Available) return;

            view = Ui.Div("map-view");
            canvas = Ui.Div("map-canvas");
            canvas.style.backgroundImage = new StyleBackground(map);
            view.Add(canvas);
            for (int t = 0; t < WorldMap.Tiles; t++)
            {
                var el = Ui.Div("map-tile");
                el.style.left = Length.Percent(100f * WorldMap.Col(t) / WorldMap.Cols);
                el.style.top = Length.Percent(100f * WorldMap.Row(t) / WorldMap.Rows);
                el.style.width = Length.Percent(100f / WorldMap.Cols);
                el.style.height = Length.Percent(100f / WorldMap.Rows);
                int tile = t;
                el.RegisterCallback<ClickEvent>(e => { e.StopPropagation(); Pick(tile, true); });
                HoverCard.Hint(el, "");
                if (WorldMap.Chartable(t))
                {
                    var row = Ui.Div("map-pips");
                    pips[t] = new VisualElement[Cartography.SurveysPerTile];
                    for (int i = 0; i < Cartography.SurveysPerTile; i++) { pips[t][i] = Ui.Div("map-pip"); row.Add(pips[t][i]); }
                    el.Add(row);
                }
                tiles[t] = el;
                canvas.Add(el);
            }
            marker = Art.Sprite(Art.Load("Ui", "map_marker"), 0, "You", "map-marker");
            Ui.NoPicking(marker);
            canvas.Add(marker);
            Root.Add(view);

            // The side panel about the picked tile (shown when expanded).
            info = Ui.Div("map-info");
            var head = Ui.Div("row", "map-info-head");
            infoStatus = Ui.Text("", "map-info-status");
            infoCoord = Ui.Text("", "dim", "small");
            head.Add(infoStatus);
            head.Add(infoCoord);
            info.Add(head);
            infoTitle = Ui.Text("", "map-info-title");
            info.Add(infoTitle);
            infoText = Ui.Text("", "map-info-text");
            info.Add(infoText);
            infoWhy = Ui.Text("", "map-info-why");
            info.Add(infoWhy);
            infoNode = Ui.Div("row", "map-info-node");
            var art = Ui.Div("map-info-art");
            infoNodeArt = Art.Slot(0, "map-info-sprite");
            art.Add(infoNodeArt);
            infoLevel = Ui.LevelBadge(1);
            art.Add(infoLevel);
            infoNode.Add(art);
            var col = Ui.Div("map-info-col");
            infoNodeName = Ui.Text("", "map-info-node-name");
            infoSurveys = Ui.Text("", "dim", "small");
            col.Add(infoNodeName);
            col.Add(infoSurveys);
            infoNode.Add(col);
            info.Add(infoNode);
            infoAct = Ui.Btn("", Act, "btn-primary", "map-info-act");
            info.Add(infoAct);
            var foot = Ui.Div("map-info-foot");
            infoTerrain = Ui.Text("", "dim", "small");
            foot.Add(infoTerrain);
            var totalRow = Ui.Div("row", "map-info-total");
            totalRow.Add(Ui.Text("Land charted", "dim", "small"));
            infoTotal = Ui.Text("", "dim", "small");
            totalRow.Add(infoTotal);
            foot.Add(totalRow);
            totalBar = new Bar("bar-xp", "map-total-bar");
            totalBar.SetColor(Theme.Skill(skill.Id));
            foot.Add(totalBar);
            var legend = Ui.Div("row", "map-legend");
            foreach (var l in new[] { new[] { "charted", "Charted" }, new[] { "reach", "In reach" }, new[] { "fog", "Uncharted" } })
            {
                var item = Ui.Div("row", "map-legend-item");
                item.Add(Ui.Div("map-legend-swatch", "map-legend-" + l[0]));
                item.Add(Ui.Text(l[1], "small"));
                legend.Add(item);
            }
            foot.Add(legend);
            info.Add(foot);
            Root.Add(info);

            caption = Ui.Text("", "scene-caption");
            Ui.NoPicking(caption);
            Root.Add(caption);
            toggle = Ui.Btn("", () => SetExpanded(!expanded), "btn-primary", "btn-small", "map-toggle");
            Root.Add(toggle);
            SetExpanded(Settings.IsOpen(ExpandKey, false));

            view.RegisterCallback<GeometryChangedEvent>(e => { if (!expanded) Layout(); });
            Root.RegisterCallback<GeometryChangedEvent>(e => { if (expanded) Layout(); });
            onCompleted = info2 =>
            {
                if (game.IsSimulating || info2.SkillId != skill.Id || !info2.Charted || Root.panel == null) return;
                if (WorldMap.InRange(info2.SurveyedTile)) Ui.Pulse(tiles[info2.SurveyedTile], "map-tile-flash", 0.5f);
            };
            game.ActionCompleted += onCompleted;
        }

        public override void Unbind() { if (onCompleted != null) game.ActionCompleted -= onCompleted; }

        public override void SetPortrait(bool portrait)
        {
            this.portrait = portrait;
            Layout();
        }

        void SetExpanded(bool on)
        {
            expanded = on;
            Settings.SetOpen(ExpandKey, on);
            Root.EnableInClassList("expanded", on);
            Ui.SetText(toggle, on ? "Collapse map" : "Expand map");
            panStamp = 0;
            Layout();
        }

        // ---------------- What's where ----------------

        /// <summary>The survey node running now, or null.</summary>
        NodeDef Active()
        {
            var sa = game.CurrentAction as SkillAction;
            return sa != null && sa.Skill == skill && sa.Node.Survey != null ? sa.Node : null;
        }

        /// <summary>The tile being surveyed now (NoTile when idle or patrolling).</summary>
        int Target()
        {
            var n = Active();
            return n == null ? Cartography.NoTile : game.SurveyTarget(n);
        }

        /// <summary>The tile the view centres on and the side panel describes.</summary>
        int Focus()
        {
            if (picked != Cartography.NoTile) return picked;
            int t = Target();
            if (t != Cartography.NoTile) return t;
            var first = skill.Nodes.Count > 0 ? game.SurveyTarget(skill.Nodes[0]) : Cartography.NoTile;
            return first != Cartography.NoTile ? first : WorldMap.Tile(9, 11);
        }

        NodeDef NodeAt(int tile) { return Cartography.NodeFor(game.Content, WorldMap.At(tile)); }

        static string Coord(int t) { return WorldMap.Col(t) + "," + WorldMap.Row(t); }

        string PlaceName(int t)
        {
            char c = WorldMap.At(t);
            if (c == WorldMap.Town) return "Town";
            if (c == WorldMap.Sea) return "Open sea";
            if (c == WorldMap.Isles) return "The Near Isles";
            var n = NodeAt(t);
            return n != null ? n.Name : "Unknown land";
        }

        enum TileState { Plain, Charted, Reach, ReachLocked, Fog }

        TileState StateOf(int t)
        {
            if (!WorldMap.Chartable(t)) return TileState.Plain;
            var st = game.State;
            if (Cartography.Charted(st, t)) return TileState.Charted;
            if (!Cartography.InReach(game.Content, st, t)) return TileState.Fog;
            var n = NodeAt(t);
            return n != null && game.NodeLockReason(n) == null ? TileState.Reach : TileState.ReachLocked;
        }

        // ---------------- Clicks ----------------

        void Pick(int tile, bool act)
        {
            picked = tile;
            infoStamp = 0;
            panStamp = 0;
            if (!act) return;
            if (!WorldMap.Chartable(tile) || Cartography.Charted(game.State, tile)) return; // just look
            var n = NodeAt(tile);
            if (n == null) return;
            var why = game.NodeLockReason(n);
            if (why != null || !Cartography.InReach(game.Content, game.State, tile))
            {
                if (expanded) return; // the side panel says why
                toasts.Show(why ?? "Out of reach: chart the land next to it first", "toast-danger");
                return;
            }
            Survey(n, tile);
        }

        /// <summary>Survey this tile: retarget its terrain's node and start it, or work faster if it's already the target.</summary>
        void Survey(NodeDef n, int tile)
        {
            var active = Active();
            if (active == n && game.SurveyTarget(n) == tile) { game.ActiveClick(); return; }
            game.SetSurveyTarget(n.Id, tile);
            string reason;
            if (active != n && !game.StartSkill(skill.Id, n.Id, out reason)) toasts.Show(reason, "toast-danger");
            mapStamp = 0;
        }

        /// <summary>The side panel's button: survey the picked tile, or patrol its charted terrain.</summary>
        void Act()
        {
            int t = Focus();
            var n = WorldMap.Chartable(t) ? NodeAt(t) : null;
            if (n == null) return;
            if (!Cartography.Charted(game.State, t)) { Survey(n, t); return; }
            string reason;
            if (Active() != n && !game.StartSkill(skill.Id, n.Id, out reason)) toasts.Show(reason, "toast-danger");
        }

        // ---------------- Layout and refresh ----------------

        /// <summary>Sizes the map: folded at 3x panned to the focus tile; expanded as big as whole pixels allow.</summary>
        void Layout()
        {
            if (!Available) return;
            int mw = WorldMap.Cols * TilePx, mh = WorldMap.Rows * TilePx;
            float scale = FoldedScale;
            float vw = view.layout.width, vh = view.layout.height;
            if (expanded)
            {
                if (float.IsNaN(Root.layout.width) || Root.layout.width <= 0) return;
                // Landscape: the side panel takes 280 px (USS .map-info); portrait: the map fills the width.
                float room = portrait ? Root.layout.width : Root.layout.width - 280;
                scale = Mathf.Max(1, Mathf.Floor(Mathf.Min(room / mw, (portrait ? 9999 : 450) / (float)mh)));
                if (portrait) scale = Mathf.Max(1, room / mw); // a phone: fill the width, whole pixels or not
                view.style.width = mw * scale;
                view.style.height = mh * scale;
                vw = mw * scale;
                vh = mh * scale;
            }
            else
            {
                view.style.width = StyleKeyword.Null;
                view.style.height = StyleKeyword.Null;
                if (float.IsNaN(vw) || vw <= 0) return;
                scale = Mathf.Max(FoldedScale, Mathf.Ceil(vw / mw)); // the strip is always covered end to end
            }
            canvas.style.width = mw * scale;
            canvas.style.height = mh * scale;
            marker.style.width = 12 * scale;
            marker.style.height = 16 * scale;
            Pan(scale, vw, vh);
        }

        float lastScale = FoldedScale;

        void Pan(float scale, float vw, float vh)
        {
            lastScale = scale;
            if (expanded) { canvas.style.left = 0f; canvas.style.top = 0f; return; }
            int f = Focus();
            float tile = TilePx * scale;
            float mw = WorldMap.Cols * tile, mh = WorldMap.Rows * tile;
            float x = vw / 2 - (WorldMap.Col(f) + 0.5f) * tile;
            float y = vh / 2 - (WorldMap.Row(f) + 0.5f) * tile + tile * 0.4f; // a little low: the pennant stands above
            x = Mathf.Min(0, Mathf.Max(vw - mw, x));
            y = Mathf.Min(0, Mathf.Max(vh - mh, y));
            canvas.style.left = Mathf.Round(x);
            canvas.style.top = Mathf.Round(y);
        }

        public override void Refresh()
        {
            if (!Available) return;
            var st = game.State;
            int target = Target();
            // The pick follows the survey: once the picked tile is charted and the node moves on, show the new target.
            if (target != lastTarget)
            {
                if (picked == lastTarget) picked = Cartography.NoTile;
                lastTarget = target;
            }
            int surveyed = 0;
            foreach (var kv in st.MapSurveys) surveyed += kv.Value * (kv.Key + 1);
            int levelStamp = 0;
            foreach (var n in skill.Nodes) levelStamp = levelStamp * 3 + (game.NodeLockReason(n) == null ? 1 : 0);
            if (new Stamp().Add(st.MapCharted.Count).Add(surveyed).Add(target).Add(picked).Add((long)levelStamp).Changed(ref mapStamp))
                RedrawTiles(target);
            int focus = Focus();
            if (new Stamp().Add(focus).Add(expanded).Changed(ref panStamp))
            {
                float vw = view.layout.width, vh = view.layout.height;
                if (!float.IsNaN(vw) && vw > 0) Pan(lastScale, vw, vh);
            }
            RefreshCaption(target);
            if (expanded) RefreshInfo(focus, target);
        }

        void RedrawTiles(int target)
        {
            var st = game.State;
            int focus = Focus();
            for (int t = 0; t < WorldMap.Tiles; t++)
            {
                var el = tiles[t];
                var s = StateOf(t);
                el.EnableInClassList("charted", s == TileState.Charted);
                el.EnableInClassList("reach", s == TileState.Reach);
                el.EnableInClassList("reach-locked", s == TileState.ReachLocked);
                el.EnableInClassList("fog", s == TileState.Fog);
                el.EnableInClassList("target", t == target);
                el.EnableInClassList("picked", t == picked);
                int done = WorldMap.Chartable(t) ? Cartography.Surveys(st, t) : 0;
                el.EnableInClassList("surveyed", done > 0 || t == target);
                if (pips[t] != null) for (int i = 0; i < pips[t].Length; i++) pips[t][i].EnableInClassList("on", i < done);
                string hint = Hint(t, s);
                if (hint != hints[t]) { hints[t] = hint; HoverCard.Hint(el, hint); }
            }
            // The pennant stands on the tile being surveyed, else the picked one.
            int at = target != Cartography.NoTile ? target : focus;
            marker.style.left = Length.Percent(100f * (WorldMap.Col(at) + 0.5f) / WorldMap.Cols);
            marker.style.top = Length.Percent(100f * (WorldMap.Row(at) + 0.6f) / WorldMap.Rows);
            marker.EnableInClassList("idle", target == Cartography.NoTile);
        }

        string Hint(int t, TileState s)
        {
            string name = PlaceName(t) + " (" + Coord(t) + ")";
            var n = WorldMap.Chartable(t) ? NodeAt(t) : null;
            switch (s)
            {
                case TileState.Charted: return name + ": charted";
                case TileState.Reach: return name + ": in reach (Lv " + n.LevelRequired + "). Click to survey it";
                case TileState.ReachLocked: return name + ": " + (game.NodeLockReason(n) ?? "locked");
                case TileState.Fog: return name + ": uncharted. Chart the land next to it first";
                default: return name;
            }
        }

        long captionStamp;

        void RefreshCaption(int target)
        {
            var active = Active();
            int done = target == Cartography.NoTile ? 0 : Cartography.Surveys(game.State, target);
            if (!new Stamp().Add(active).Add(target).Add(done).Add(picked).Changed(ref captionStamp)) return;
            string text;
            if (active != null && target != Cartography.NoTile)
                text = "Surveying " + active.Name + " (" + Coord(target) + ") · " + done + " / " + Cartography.SurveysPerTile;
            else if (active != null)
                text = "Patrolling the " + active.Name + ": nothing left in reach to chart";
            else
                text = "Click a gold-edged tile to survey it";
            Ui.SetText(caption, text);
        }

        void RefreshInfo(int t, int target)
        {
            var st = game.State;
            var active = Active();
            var s = StateOf(t);
            int done = WorldMap.Chartable(t) ? Cartography.Surveys(st, t) : 0;
            if (!new Stamp().Add(t).Add((long)s).Add(done).Add(target).Add(active).Add(st.MapCharted.Count).Changed(ref infoStamp)) return;
            var n = WorldMap.Chartable(t) ? NodeAt(t) : null;
            string status = WorldMap.At(t) == WorldMap.Town ? "TOWN" : n == null ? "NO LAND TO CHART"
                : s == TileState.Charted ? "CHARTED" : s == TileState.Fog ? "UNCHARTED" : t == target ? "SURVEYING" : "IN REACH";
            Ui.SetText(infoStatus, status);
            infoStatus.EnableInClassList("good-text", s == TileState.Charted || WorldMap.At(t) == WorldMap.Town);
            infoStatus.EnableInClassList("gold-text", s == TileState.Reach || s == TileState.ReachLocked);
            Ui.SetText(infoCoord, "Tile " + Coord(t));
            Ui.SetText(infoTitle, PlaceName(t));
            Ui.SetText(infoText, n != null ? n.Description ?? ""
                : WorldMap.At(t) == WorldMap.Town ? "Home. Already on every map you'll ever draw."
                : WorldMap.At(t) == WorldMap.Isles ? "Little isles off the south coast. Only a boat goes there." : "Open water.");
            string why = null;
            if (n != null && s != TileState.Charted)
                why = s == TileState.Fog ? "Out of reach: chart the land next to it first." : game.NodeLockReason(n);
            Ui.SetText(infoWhy, why ?? "");
            Ui.Show(infoWhy, why != null);
            Ui.Show(infoNode, n != null);
            if (n != null)
            {
                Art.Set(infoNodeArt, Art.Node(n));
                Ui.SetText(infoLevel, "LV " + n.LevelRequired);
                Ui.SetText(infoNodeName, n.Name);
                Ui.SetText(infoSurveys, s == TileState.Charted ? "Charted" : "Surveys " + done + " / " + Cartography.SurveysPerTile);
                Ui.SetText(infoTerrain, n.Name + ": " + Cartography.ChartedCount(st, n.Survey.Terrain) + " / "
                    + WorldMap.TilesOf(n.Survey.Terrain).Count + " tiles charted");
            }
            Ui.Show(infoTerrain, n != null);
            bool canAct = n != null && game.NodeLockReason(n) == null && (s == TileState.Reach || s == TileState.Charted);
            string act = s == TileState.Charted ? (active == n ? "Patrolling" : "Patrol " + (n != null ? n.Name : ""))
                : t == target ? "Survey faster" : "Survey here";
            Ui.SetText(infoAct, act);
            infoAct.SetEnabled(canAct && !(s == TileState.Charted && active == n));
            Ui.Show(infoAct, n != null);
            int total = Cartography.ChartableTotal();
            Ui.SetText(infoTotal, Cartography.ChartedTotal(st) + " / " + total);
            totalBar.Set((double)Cartography.ChartedTotal(st) / total);
        }
    }
}
