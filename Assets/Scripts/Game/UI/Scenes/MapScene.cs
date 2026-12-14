using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Cartography's scene: the world map (Art/Ui/world_map, painted from Core's WorldMap by Tools/ArtGen) in place of
    /// the work scene. A tile overlay shows what's charted, what's in reach (gold edge) and what's still fog; the tile
    /// being surveyed glows and shows its survey progress bar, with the surveyor's pennant on it.
    ///
    /// Folded, the strip is the work scene's height (the map at 3x, more if needed to fill its width) and pans to the
    /// focus tile (the one being surveyed, or the one picked). "Expand map" opens the whole map with a side panel about
    /// the picked tile; only this skill's scene expands. Clicking a tile picks it; a tile in reach is also made its terrain's survey target and that survey
    /// starts (clicking the tile already being surveyed works faster, like clicking the node card).
    ///
    /// Points of interest (PoiDef) show a gold sign on their tile once it's charted (a faded one when explored);
    /// clicking an open one sends its terrain's node to explore it.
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
        readonly VisualElement[] bars = new VisualElement[WorldMap.Tiles];
        readonly VisualElement[] poiSigns = new VisualElement[WorldMap.Tiles];
        readonly Texture2D poiArt, poiDoneArt;
        readonly string[] hints = new string[WorldMap.Tiles];
        readonly Label caption;
        readonly Button toggle, autoBtn;
        // Side panel (expanded)
        readonly Label infoStatus, infoCoord, infoTitle, infoText, infoWhy, infoNodeName, infoSurveys, infoTerrain, infoTotal, infoReward, infoPois;
        readonly VisualElement infoNode, infoNodeArt;
        readonly Label infoLevel;
        readonly Button infoAct;
        readonly Bar totalBar;

        /// <summary>True when the map art is there (the panel shows the work scene otherwise).</summary>
        public readonly bool Available;
        public static bool HasArt { get { return Art.Load("Ui", "world_map") != null; } }

        int picked = Cartography.NoTile, lastTarget = Cartography.NoTile;
        bool expanded, portrait;
        long mapStamp, infoStamp, panStamp, autoStamp;
        readonly Action<ActionCompletedInfo> onCompleted;

        public MapScene(Game game, SkillDef skill, Toasts toasts) : base("work-scene", "map-scene")
        {
            this.game = game;
            this.skill = skill;
            this.toasts = toasts;
            var map = Art.Load("Ui", "world_map");
            Available = map != null;
            if (!Available) return;
            poiArt = Art.Load("Ui", "map_poi");
            poiDoneArt = Art.Load("Ui", "map_poi_done");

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
                Ui.OnClick(el, e => { e.StopPropagation(); Pick(tile, true); });
                HoverCard.Hint(el, "");
                if (WorldMap.Chartable(t))
                {
                    var bar = Ui.Div("map-bar");
                    bars[t] = Ui.Div("map-bar-fill");
                    bar.Add(bars[t]);
                    el.Add(bar);
                }
                if (game.Content.PoiAt(t) != null && poiArt != null)
                {
                    poiSigns[t] = Ui.Div("map-poi");
                    Ui.NoPicking(poiSigns[t]);
                    el.Insert(0, poiSigns[t]);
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
            infoReward = Ui.Text("", "map-info-reward", "small");
            info.Add(infoReward);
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
            infoPois = Ui.Text("", "dim", "small", "map-info-pois");
            foot.Add(infoPois);
            var legend = Ui.Div("row", "map-legend");
            foreach (var l in new[] { new[] { "charted", "Charted" }, new[] { "reach", "In reach" }, new[] { "fog", "Uncharted" }, new[] { "poi", "Point of interest" } })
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
            autoBtn = Ui.Btn("", () => { game.SetAutoExplore(!game.State.MapAutoExplore); autoStamp = 0; }, "btn-small", "map-auto");
            HoverCard.Hint(autoBtn, "On: after charting a tile, go on to the next tile of the same land. Off: stop there.");
            var buttons = Ui.Div("row", "map-buttons");
            buttons.Add(autoBtn);
            buttons.Add(toggle);
            Root.Add(buttons);
            SetExpanded(Settings.IsOpen(ExpandKey, false));

            Root.RegisterCallback<AttachToPanelEvent>(e => MarkParent());
            view.RegisterCallback<GeometryChangedEvent>(e => { if (!expanded) Layout(); });
            Root.RegisterCallback<GeometryChangedEvent>(e => { if (expanded) Layout(); });
            onCompleted = info2 =>
            {
                if (game.IsSimulating || info2.SkillId != skill.Id || Root.panel == null) return;
                if (info2.PoiExplored && info2.Poi != null)
                    toasts.Show("Explored the " + info2.Poi.Name + "! " + RewardText(info2.Poi), "toast-accent");
                if ((info2.Charted || info2.PoiExplored) && WorldMap.InRange(info2.SurveyedTile))
                    Ui.Pulse(tiles[info2.SurveyedTile], "map-tile-flash", 0.5f);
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
            MarkParent();
            Ui.SetText(toggle, on ? "Collapse map" : "Expand map");
            panStamp = 0;
            Layout();
        }

        /// <summary>Tells the skill panel the map is open (USS: in portrait the node list makes way for it).</summary>
        void MarkParent()
        {
            if (Root.parent != null) Root.parent.EnableInClassList("map-expanded", expanded);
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
            return n != null && !game.NodeLocked(n) ? TileState.Reach : TileState.ReachLocked;
        }

        /// <summary>The point of interest on this tile, if the player has found it (its tile is charted).</summary>
        PoiDef FoundPoi(int t)
        {
            var p = game.Content.PoiAt(t);
            return Cartography.PoiFound(game.State, p) ? p : null;
        }

        string RewardText(PoiDef p)
        {
            var parts = new List<string>();
            foreach (var d in p.Reward)
            {
                var item = game.Content.Item(d.ItemId);
                parts.Add(Format.Whole(d.Min) + " " + (item != null ? item.Name : d.ItemId));
            }
            parts.Add(Format.Whole(p.Xp) + " XP");
            return string.Join(", ", parts.ToArray());
        }

        // ---------------- Clicks ----------------

        /// <summary>A click on a tile: the first picks it (its node card shows below the map, and a tile in reach becomes
        /// its node's target); a second click on the picked tile surveys it.</summary>
        void Pick(int tile, bool act)
        {
            bool again = picked == tile;
            picked = tile;
            infoStamp = 0;
            mapStamp = 0;
            if (!act || !WorldMap.Chartable(tile)) return;
            var n = NodeAt(tile);
            if (n == null) return;
            if (Cartography.Charted(game.State, tile))
            {
                var poi = FoundPoi(tile);
                if (poi == null || Cartography.PoiExplored(game.State, poi)) return; // just look
                var locked = Cartography.PoiLock(game.Content, game.State, poi) ?? game.NodeLockReason(n);
                if (locked == null) Aim(n, tile, again);
                else if (!expanded) toasts.Show(locked, "toast-danger");
                return;
            }
            var why = game.NodeLockReason(n);
            if (why != null || !Cartography.InReach(game.Content, game.State, tile))
            {
                if (expanded) return; // the side panel says why
                toasts.Show(why ?? "Out of reach: chart the land next to it first", "toast-danger");
                return;
            }
            Aim(n, tile, again);
        }

        /// <summary>Point the node at the tile; on a second click, survey it too.</summary>
        void Aim(NodeDef n, int tile, bool again)
        {
            if (again) { Survey(n, tile); return; }
            game.SetSurveyTarget(n.Id, tile);
        }

        /// <summary>The node of the picked tile (else the one the view centres on): the only card shown under the map.
        /// Null for sea and town, which show none.</summary>
        public NodeDef FocusNode()
        {
            int t = Focus();
            return WorldMap.Chartable(t) ? NodeAt(t) : null;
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
            if (!Cartography.Charted(game.State, t) || Cartography.PoiOpen(game.Content, game.State, FoundPoi(t))) { Survey(n, t); return; }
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
                if (portrait)
                {
                    // A phone: fill the width, whole pixels or not, but leave the side panel (below) half the room.
                    scale = Mathf.Max(1, room / mw);
                    float tall = Root.parent != null ? Root.parent.layout.height : float.NaN;
                    if (!float.IsNaN(tall) && tall > 0) scale = Mathf.Max(1, Mathf.Min(scale, tall * 0.5f / mh));
                }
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
        int panTile = WorldMap.Tile(9, 11);

        void Pan(float scale, float vw, float vh)
        {
            lastScale = scale;
            if (expanded) { canvas.style.left = 0f; canvas.style.top = 0f; return; }
            int f = panTile;
            float tile = TilePx * scale;
            float mw = WorldMap.Cols * tile, mh = WorldMap.Rows * tile;
            float x = vw / 2 - (WorldMap.Col(f) + 0.5f) * tile;
            float y = vh / 2 - (WorldMap.Row(f) + 0.5f) * tile + tile * 0.4f; // a little low: the pennant stands above
            x = Mathf.Min(0, Mathf.Max(vw - mw, x));
            y = Mathf.Min(0, Mathf.Max(vh - mh, y));
            canvas.style.left = Mathf.Round(x);
            canvas.style.top = Mathf.Round(y);
        }

        int openNodes, openVersion;
        bool openKnown;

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
            foreach (var kv in st.PoiProgress) surveyed += kv.Value * 7;
            surveyed += st.PoisExplored.Count * 1000;
            // Which nodes are open moves only with levels, ranks and quests (Game.StatVersion).
            if (game.StatVersion != openVersion || !openKnown)
            {
                openKnown = true;
                openVersion = game.StatVersion;
                openNodes = 0;
                foreach (var n in skill.Nodes) openNodes = openNodes * 3 + (game.NodeLocked(n) ? 0 : 1);
            }
            if (new Stamp().Add(st.MapCharted.Count).Add(surveyed).Add(target).Add(picked).Add((long)openNodes).Changed(ref mapStamp))
                RedrawTiles(target);
            int focus = Focus();
            if (target != Cartography.NoTile || picked == Cartography.NoTile) panTile = focus;
            if (new Stamp().Add(panTile).Add(expanded).Changed(ref panStamp))
            {
                float vw = view.layout.width, vh = view.layout.height;
                if (!float.IsNaN(vw) && vw > 0) Pan(lastScale, vw, vh);
            }
            RefreshCaption(target);
            if (new Stamp().Add(st.MapAutoExplore).Changed(ref autoStamp))
            {
                Ui.SetText(autoBtn, st.MapAutoExplore ? "Auto explore: On" : "Auto explore: Off");
                autoBtn.EnableInClassList("btn-primary", st.MapAutoExplore);
            }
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
                var poi = s == TileState.Charted ? FoundPoi(t) : null;
                bool explored = Cartography.PoiExplored(st, poi);
                if (poi != null && !explored) done = Cartography.PoiProgress(st, poi);
                if (poiSigns[t] != null)
                {
                    Ui.Show(poiSigns[t], poi != null);
                    if (poi != null) poiSigns[t].style.backgroundImage = new StyleBackground(explored ? poiDoneArt : poiArt);
                    poiSigns[t].EnableInClassList("locked", poi != null && !explored && Cartography.PoiLock(game.Content, st, poi) != null);
                }
                el.EnableInClassList("poi-open", poi != null && Cartography.PoiOpen(game.Content, st, poi));
                el.EnableInClassList("surveyed", done > 0 || t == target);
                if (bars[t] != null)
                    bars[t].style.width = Length.Percent(100f * done / Cartography.SurveysToChart(game.Content, t));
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
            var poi = s == TileState.Charted ? FoundPoi(t) : null;
            if (poi != null)
            {
                if (Cartography.PoiExplored(game.State, poi)) return poi.Name + " (" + Coord(t) + "): explored";
                string locked = Cartography.PoiLock(game.Content, game.State, poi);
                return poi.Name + " (" + Coord(t) + "): " + (locked ?? poi.Verb + ". Click to explore it");
            }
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
            var exploring = target != Cartography.NoTile && Cartography.Charted(game.State, target) ? game.Content.PoiAt(target) : null;
            if (exploring != null) done = Cartography.PoiProgress(game.State, exploring);
            if (!new Stamp().Add(active).Add(target).Add(done).Add(picked).Changed(ref captionStamp)) return;
            string text;
            if (active != null && exploring != null)
                text = exploring.Verb + " (" + Coord(target) + ") · " + done + " / " + Cartography.PoiSurveys(game.Content, exploring);
            else if (active != null && target != Cartography.NoTile)
                text = "Surveying " + active.Name + " (" + Coord(target) + ") · " + done + " / " + Cartography.SurveysToChart(game.Content, target);
            else if (active != null)
                text = "Patrolling the " + active.Name + ": nothing left in reach to chart";
            else
                text = "Click a gold-edged tile, then click it again to survey it";
            Ui.SetText(caption, text);
        }

        void RefreshInfo(int t, int target)
        {
            var st = game.State;
            var active = Active();
            var s = StateOf(t);
            var poi = s == TileState.Charted ? FoundPoi(t) : null;
            bool explored = Cartography.PoiExplored(st, poi);
            string poiLock = Cartography.PoiLock(game.Content, st, poi);
            int done = poi != null ? Cartography.PoiProgress(st, poi) : WorldMap.Chartable(t) ? Cartography.Surveys(st, t) : 0;
            if (!new Stamp().Add(t).Add((long)s).Add(done).Add(target).Add(active).Add(st.MapCharted.Count).Add(st.PoisExplored.Count)
                .Add(st.Level(skill.Id)).Add(game.StatVersion).Changed(ref infoStamp)) return;
            var n = WorldMap.Chartable(t) ? NodeAt(t) : null;
            string status = WorldMap.At(t) == WorldMap.Town ? "TOWN" : n == null ? "NO LAND TO CHART"
                : poi != null ? (explored ? "EXPLORED" : t == target ? "EXPLORING" : "POINT OF INTEREST")
                : s == TileState.Charted ? "CHARTED" : s == TileState.Fog ? "UNCHARTED" : t == target ? "SURVEYING" : "IN REACH";
            Ui.SetText(infoStatus, status);
            infoStatus.EnableInClassList("good-text", (s == TileState.Charted && (poi == null || explored)) || WorldMap.At(t) == WorldMap.Town);
            infoStatus.EnableInClassList("gold-text", s == TileState.Reach || s == TileState.ReachLocked || (poi != null && !explored));
            Ui.SetText(infoCoord, "Tile " + Coord(t));
            Ui.SetText(infoTitle, poi != null ? poi.Name : PlaceName(t));
            Ui.SetText(infoText, poi != null ? poi.Description : n != null ? n.Description ?? ""
                : WorldMap.At(t) == WorldMap.Town ? "Home. Already on every map you'll ever draw."
                : WorldMap.At(t) == WorldMap.Isles ? "Little isles off the south coast. Only a boat goes there." : "Open water.");
            string why = null;
            if (poi != null) why = poiLock;
            else if (n != null && s != TileState.Charted)
                why = s == TileState.Fog ? "Out of reach: chart the land next to it first." : game.NodeLockReason(n);
            Ui.SetText(infoWhy, why ?? "");
            Ui.Show(infoWhy, why != null);
            Ui.SetText(infoReward, poi != null ? (explored ? "Found: " : "Reward: ") + RewardText(poi) : "");
            Ui.Show(infoReward, poi != null);
            Ui.Show(infoNode, n != null);
            if (n != null)
            {
                Art.Set(infoNodeArt, Art.Node(n));
                Ui.SetText(infoLevel, "LV " + (poi != null ? poi.Level : n.LevelRequired));
                Ui.SetText(infoNodeName, poi != null ? poi.Verb : n.Name);
                Ui.SetText(infoSurveys, poi != null ? (explored ? "Explored" : "Explore " + done + " / " + Cartography.PoiSurveys(game.Content, poi))
                    : s == TileState.Charted ? "Charted" : "Surveys " + done + " / " + Cartography.SurveysToChart(game.Content, t));
                Ui.SetText(infoTerrain, n.Name + ": " + Cartography.ChartedCount(st, n.Survey.Terrain) + " / "
                    + WorldMap.TilesOf(n.Survey.Terrain).Count + " tiles charted");
            }
            Ui.Show(infoTerrain, n != null);
            bool canAct;
            string act;
            if (poi != null && !explored)
            {
                canAct = poiLock == null && !game.NodeLocked(n);
                act = t == target ? "Explore faster" : "Explore";
            }
            else
            {
                bool patrolling = s == TileState.Charted && active == n && target == Cartography.NoTile;
                canAct = n != null && !game.NodeLocked(n) && (s == TileState.Reach || s == TileState.Charted) && !patrolling;
                act = s == TileState.Charted ? (patrolling ? "Patrolling" : "Patrol " + (n != null ? n.Name : ""))
                    : t == target ? "Survey faster" : "Survey here";
            }
            Ui.SetText(infoAct, act);
            infoAct.SetEnabled(canAct);
            Ui.Show(infoAct, n != null);
            int total = Cartography.ChartableTotal();
            Ui.SetText(infoTotal, Cartography.ChartedTotal(st) + " / " + total);
            totalBar.Set((double)Cartography.ChartedTotal(st) / total);
            int found = 0;
            foreach (var p in game.Content.PoiList) if (Cartography.PoiFound(st, p)) found++;
            Ui.SetText(infoPois, "Points of interest: " + st.PoisExplored.Count + " explored, " + found + " / " + game.Content.PoiList.Count + " found");
        }
    }
}
