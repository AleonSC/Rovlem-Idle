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
    /// The map is the whole panel (Cartography lists no node cards: SkillPanel "map-first"): scaled to fit the card,
    /// whole pixels when it can. Clicking a tile picks it and a drawer about it slides in on the right (MapScene.Info.cs;
    /// the map moves left to make room, or up in portrait); a tile in reach is also made its terrain's survey target, and
    /// a second click surveys it (clicking the tile already being surveyed works faster). The drawer's close box unpicks.
    ///
    /// Points of interest (PoiDef) are places of their own on the map (Art/Sites/&lt;id&gt;), shown once their tile is
    /// charted, with a gold sign in the tile's corner until they're explored; clicking an open one sends its terrain's
    /// node to explore it. Combat's areas are painted on the map; their trail and names show as they open (MapScene.Areas.cs).
    /// </summary>
    public sealed partial class MapScene : Panel
    {
        const int TilePx = 10; // map units a tile (the camera's; the rim, sky and pennant art are 1:1, world_map.png has 32 px a tile)
        const int DrawerWidth = 354, CardPad = 5; // USS: .map-drawer width, the card's inner line
        const float PortraitDrawer = 0.55f; // USS: .portrait .map-drawer height
        const float GuideRoom = 110; // px over a tile the guide's label needs, clear of the row at the top

        readonly Game game;
        readonly SkillDef skill;
        readonly Toasts toasts;
        readonly VisualElement view, canvas, marker;
        readonly VisualElement[] tiles = new VisualElement[WorldMap.Tiles];
        readonly VisualElement[] bars = new VisualElement[WorldMap.Tiles];
        readonly VisualElement[] poiSigns = new VisualElement[WorldMap.Tiles];
        readonly VisualElement sites; // the points of interest's own art, under every tile's overlay
        readonly Dictionary<string, VisualElement> siteArt = new Dictionary<string, VisualElement>();
        readonly Texture2D poiArt;
        readonly string[] hints = new string[WorldMap.Tiles];
        readonly Label caption;
        readonly VisualElement captionPlate;
        readonly VisualElement legend;

        /// <summary>True when the map art is there (the panel shows the work scene otherwise).</summary>
        public readonly bool Available;
        public static bool HasArt { get { return Art.Load("Ui", "world_map") != null; } }

        int picked = Cartography.NoTile, lastTarget = Cartography.NoTile;
        bool portrait, drawerOpen;
        long mapStamp, infoStamp, autoStamp;
        readonly Action<ActionCompletedInfo> onCompleted;

        public MapScene(Game game, SkillDef skill, Toasts toasts) : base("work-scene", "map-scene")
        {
            this.game = game;
            this.skill = skill;
            this.toasts = toasts;
            var map = Art.Load("Ui", "world_map");
            Available = map != null;
            if (!Available) return;
            Banner.Card(Root); // gold edge and inner line (the map sits 5 px in, USS)
            poiArt = Art.Load("Ui", "map_poi");

            view = Ui.Div("map-view");
            canvas = Ui.Div("map-canvas");
            canvas.style.backgroundImage = new StyleBackground(map);
            view.Add(canvas);
            marker = Art.Sprite(Art.Load("Ui", "map_marker"), 0, "You", "map-marker");
            Ui.NoPicking(marker);
            areaNames = Ui.Div("map-areas"); // over the tiles, under the pennant and the fog
            Ui.NoPicking(areaNames);
            canvas.Add(areaNames);
            canvas.Add(marker);
            Root.Add(view);
            BuildView(); // zoom, fog and minimap (MapScene.View.cs); tile overlays come as the fog lifts (MakeTile)
            BuildEdge(); // the rim past the map: the ice wall and the firmament (MapScene.Edge.cs)
            sites = Ui.Div("map-sites");
            Ui.NoPicking(sites);
            canvas.Insert(0, sites);
            BuildAreas(); // combat's areas: the trail and the names (MapScene.Areas.cs)
            foreach (var p in game.Content.PoiList) AddSite(p);
            view.Add(guide.Root); // "click this tile", until the player does (RefreshGuide)

            // Across the top: Auto explore and the tile queue (MapScene.Queue.cs), what's going on, the zoom buttons.
            var top = Ui.Div("map-top");
            top.pickingMode = PickingMode.Ignore; // the map between them still drags
            top.Add(BuildControls());
            var mid = Ui.Div("map-top-mid");
            captionPlate = Ui.Div("row", "map-caption");
            captionPlate.Add(Banner.Gem("map-caption-gem"));
            caption = Ui.Text("", "map-caption-text");
            captionPlate.Add(caption);
            captionPlate.Add(Banner.Gem("map-caption-gem"));
            mid.Add(captionPlate);
            Ui.NoPicking(mid);
            top.Add(mid);
            top.Add(zoom);
            Root.Add(top);
            // The legend: bottom right, while the drawer is shut.
            legend = BuildLegend();
            Root.Add(legend);
            // The drawer about the picked tile (MapScene.Info.cs), and the progress chips the skill panel puts in its header.
            info = BuildInfo();
            Root.Add(info);
            Progress = BuildProgress();
            SetDrawer(false);

            Root.RegisterCallback<GeometryChangedEvent>(e => Layout());
            onCompleted = info2 =>
            {
                if (game.IsSimulating || (info2.SkillId != skill.Id && info2.SkillId != Cartography.SeaSkillId) || Root.panel == null) return;
                if (info2.PoiExplored && info2.Poi != null)
                    toasts.Show("Explored the " + info2.Poi.Name + "! " + RewardText(info2.Poi), "toast-accent");
                if ((info2.Charted || info2.PoiExplored) && WorldMap.InRange(info2.SurveyedTile) && tiles[info2.SurveyedTile] != null)
                    Ui.Pulse(tiles[info2.SurveyedTile], "map-tile-flash", 0.5f);
                if (info2.Remark != null) ShowRemark(info2); // the ice wall or the firmament: what you said
            };
            game.ActionCompleted += onCompleted;
        }

        /// <summary>A point of interest's own art, two tiles each way with its tile in the middle; hidden until found.</summary>
        void AddSite(PoiDef p)
        {
            var tex = Art.Load("Sites", p.Id);
            if (tex == null) return;
            var el = Ui.Div("map-site");
            Ui.NoPicking(el);
            el.style.backgroundImage = new StyleBackground(tex);
            el.style.left = Length.Percent(100f * (WorldMap.Col(p.Tile) - 0.5f) / WorldMap.Cols);
            el.style.top = Length.Percent(100f * (WorldMap.Row(p.Tile) - 0.5f) / WorldMap.Rows);
            el.style.width = Length.Percent(200f / WorldMap.Cols);
            el.style.height = Length.Percent(200f / WorldMap.Rows);
            Ui.Show(el, false);
            sites.Add(el);
            siteArt[p.Id] = el;
        }

        /// <summary>A tile's overlay (charted / in reach / fog tint, survey bar, queue number, point of interest sign),
        /// made once the tile is out of the fog. Under the pennant and the fog.</summary>
        void MakeTile(int t)
        {
            var el = Ui.Div("map-tile");
            el.style.left = Length.Percent(100f * WorldMap.Col(t) / WorldMap.Cols);
            el.style.top = Length.Percent(100f * WorldMap.Row(t) / WorldMap.Rows);
            el.style.width = Length.Percent(100f / WorldMap.Cols);
            el.style.height = Length.Percent(100f / WorldMap.Rows);
            int tile = t;
            Ui.OnClick(el, e =>
            {
                e.StopPropagation();
                if (dragged) return; // the end of a drag, not a click
                if (queueMode) ToggleQueued(tile); else Pick(tile, true);
            });
            HoverCard.Hint(el, "");
            if (Mappable(t))
            {
                var bar = Ui.Div("map-bar");
                bars[t] = Ui.Div("map-bar-fill");
                bar.Add(bars[t]);
                el.Add(bar);
                if (WorldMap.Chartable(t)) AddQueueNum(t, el);
            }
            if (game.Content.PoiAt(t) != null && poiArt != null)
            {
                poiSigns[t] = Ui.Div("map-poi");
                poiSigns[t].style.backgroundImage = new StyleBackground(poiArt);
                Ui.NoPicking(poiSigns[t]);
                el.Insert(0, poiSigns[t]);
            }
            tiles[t] = el;
            canvas.Insert(1, el); // over the sites
        }

        /// <summary>Land Cartography charts, or sea Sailing charts.</summary>
        static bool Mappable(int t) { return WorldMap.Chartable(t) || WorldMap.IsSea(t); }

        public override void Unbind() { if (onCompleted != null) game.ActionCompleted -= onCompleted; }

        public override void SetPortrait(bool portrait)
        {
            this.portrait = portrait;
            Layout();
        }

        /// <summary>Opens or shuts the drawer (open while a tile is picked); the map refits to the room left.</summary>
        void SetDrawer(bool open)
        {
            drawerOpen = open;
            Root.EnableInClassList("drawer-open", open);
            Ui.Show(info, open);
            Ui.Show(legend, !open);
            Layout();
        }

        /// <summary>The drawer's close box: nothing picked.</summary>
        void Unpick()
        {
            picked = Cartography.NoTile;
            edgePick = EdgeSite.None;
            mapStamp = 0;
            infoStamp = 0;
        }

        // ---------------- What's where ----------------

        /// <summary>The survey node running now, or null.</summary>
        NodeDef Active()
        {
            var sa = game.CurrentAction as SkillAction;
            return sa != null && sa.Node.Survey != null ? sa.Node : null; // Cartography's surveys, or Sailing charting the sea
        }

        /// <summary>The tile being surveyed now (NoTile when idle or patrolling).</summary>
        int Target()
        {
            var n = Active();
            return n == null ? Cartography.NoTile : game.SurveyTarget(n);
        }

        /// <summary>Where the pennant stands when nothing is being surveyed: the picked tile, else the first land's
        /// next tile, else by the town.</summary>
        int Rest()
        {
            if (picked != Cartography.NoTile) return picked;
            var first = skill.Nodes.Count > 0 ? game.SurveyTarget(skill.Nodes[0]) : Cartography.NoTile;
            return first != Cartography.NoTile ? first : WorldMap.Home(9, 11);
        }

        NodeDef NodeAt(int tile) { return Cartography.NodeFor(game.Content, WorldMap.At(tile)); }

        static string Coord(int t) { return WorldMap.Col(t) + "," + WorldMap.Row(t); }

        string PlaceName(int t)
        {
            char c = WorldMap.At(t);
            if (c == WorldMap.Town) return "Town";
            if (c == WorldMap.Sea) return WorldMap.DeepSea(t) ? "Deep sea" : "Open sea";
            if (c == WorldMap.Isles) return "The Near Isles";
            var n = NodeAt(t);
            return n != null ? n.Name : "Unknown land";
        }

        enum TileState { Plain, Charted, Reach, ReachLocked, Fog }

        TileState StateOf(int t)
        {
            if (!Mappable(t)) return TileState.Plain;
            var st = game.State;
            if (Cartography.Charted(st, t)) return TileState.Charted;
            var n = NodeAt(t);
            if (Cartography.InReach(game.Content, st, t))
                return n != null && !game.NodeLocked(n) ? TileState.Reach : TileState.ReachLocked;
            // At the edge of what's known but asking more of the tile (a level past Homeland, a ship for the deep sea).
            bool edge = Cartography.NextToCharted(st, t) && Cartography.TileLock(game.Content, st, t) != null;
            if (WorldMap.IsSea(t))
                return edge && n != null && !game.NodeLocked(n) ? TileState.ReachLocked : TileState.Plain; // before your skiff, just water
            return edge ? TileState.ReachLocked : TileState.Fog;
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

        /// <summary>A click on a tile: the first picks it (the drawer shows it, and a tile in reach becomes its node's
        /// target); a second click on the picked tile surveys it.</summary>
        void Pick(int tile, bool act)
        {
            bool again = picked == tile;
            picked = tile;
            edgePick = EdgeSite.None;
            infoStamp = 0;
            mapStamp = 0;
            if (!act || !Mappable(tile)) return;
            var n = NodeAt(tile);
            if (n == null) return;
            if (Cartography.Charted(game.State, tile))
            {
                var poi = FoundPoi(tile);
                if (poi == null || Cartography.PoiExplored(game.State, poi)) return; // just look
                var locked = Cartography.PoiLock(game.Content, game.State, poi) ?? game.NodeLockReason(n);
                if (locked == null) Aim(n, tile, again);
                return; // else the drawer says why
            }
            var why = game.NodeLockReason(n);
            if (why != null || !Cartography.InReach(game.Content, game.State, tile)) return; // the drawer says why
            Aim(n, tile, again);
        }

        /// <summary>From a wiki page (GameScreen.GoToNode): picks the tile this survey works next and brings it to the middle, without
        /// starting anything. Nothing left on that land: the map as it was.</summary>
        public void ShowNode(NodeDef node)
        {
            if (!Available) return;
            if (node.Edge != EdgeSite.None) { ShowEdge(node.Edge); return; }
            int tile = game.SurveyTarget(node);
            if (tile == Cartography.NoTile) return;
            Pick(tile, false);
            LookAt(WorldMap.Col(tile), WorldMap.Row(tile));
        }

        /// <summary>Brings a place on the map to the middle, once the drawer opening beside it has been laid out.</summary>
        void LookAt(int col, int row)
        {
            UiRoot.After(0.1f, () => { if (viewSet) CentreOn((col + 0.5f) * TilePx, (row + 0.5f) * TilePx); });
        }

        /// <summary>Point the node at the tile; on a second click, survey it too.</summary>
        void Aim(NodeDef n, int tile, bool again)
        {
            game.MapTileClicked();
            if (again) { Survey(n, tile); return; }
            game.SetSurveyTarget(n.Id, tile);
        }

        /// <summary>Survey this tile: retarget its terrain's node and start it, or work faster if it's already the target.</summary>
        void Survey(NodeDef n, int tile)
        {
            var active = Active();
            if (active == n && game.SurveyTarget(n) == tile) { game.ActiveClick(); return; }
            game.SetSurveyTarget(n.Id, tile);
            string reason;
            if (active != n && !game.StartSkill(n.SkillId, n.Id, out reason)) toasts.Show(reason, "toast-danger");
            mapStamp = 0;
        }

        /// <summary>The drawer's button: survey the picked tile, or patrol its charted terrain.</summary>
        void Act()
        {
            if (edgePick != EdgeSite.None) { EdgeAct(); return; }
            int t = picked;
            if (t == Cartography.NoTile) return;
            var n = Mappable(t) ? NodeAt(t) : null;
            if (n == null) return;
            if (!Cartography.Charted(game.State, t) || Cartography.PoiOpen(game.Content, game.State, FoundPoi(t))) { Survey(n, t); return; }
            string reason;
            if (Active() != n && !game.StartSkill(n.SkillId, n.Id, out reason)) toasts.Show(reason, "toast-danger");
        }

        // ---------------- Layout and refresh ----------------

        /// <summary>The view fills the card (less the drawer's room while it's open); the camera (MapScene.View.cs) keeps
        /// its place, and the first layout fits Homeland.</summary>
        void Layout()
        {
            if (!Available) return;
            float w = Root.layout.width, h = Root.layout.height;
            if (float.IsNaN(w) || w <= 0 || float.IsNaN(h) || h <= 0) return;
            w -= 2 * CardPad;
            h -= 2 * CardPad;
            float oldW = ViewW, oldH = ViewH;
            if (drawerOpen)
            {
                if (portrait) h *= 1 - PortraitDrawer;
                else w -= DrawerWidth;
            }
            view.style.left = CardPad;
            view.style.top = CardPad;
            view.style.width = Mathf.Round(w);
            view.style.height = Mathf.Round(h);
            Ui.Show(mini, !drawerOpen);
            view.schedule.Execute(() =>
            {
                if (!viewSet) { FitHome(); return; }
                // Keep what was in the middle in the middle as the view changes size.
                if (!float.IsNaN(oldW) && oldW > 0) { panX += (ViewW - oldW) / 2; panY += (ViewH - oldH) / 2; }
                ApplyView();
            });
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
                if (picked == lastTarget && picked != Cartography.NoTile && target != Cartography.NoTile) picked = target;
                lastTarget = target;
            }
            bool shown = picked != Cartography.NoTile || edgePick != EdgeSite.None;
            if (shown != drawerOpen) SetDrawer(shown);
            RefreshEdge();
            int surveyed = 0;
            foreach (var kv in st.MapSurveys) surveyed += kv.Value * (kv.Key + 1);
            foreach (var kv in st.PoiProgress) surveyed += kv.Value * 7;
            surveyed += st.PoisExplored.Count * 1000;
            // Which nodes are open moves only with levels and quests (Game.StatVersion).
            if (game.StatVersion != openVersion || !openKnown)
            {
                openKnown = true;
                openVersion = game.StatVersion;
                openNodes = 0;
                foreach (var n in skill.Nodes) openNodes = openNodes * 3 + (game.NodeLocked(n) ? 0 : 1);
            }
            RefreshFog();
            RefreshAreas();
            if (new Stamp().Add(st.Areas.Count).Add(st.MapCharted.Count).Add(st.SeaCharted.Count).Add(surveyed).Add(target).Add(picked).Add((long)openNodes)
                .Add(st.Level(skill.Id)).Add(st.Level(Cartography.SeaSkillId)).Add((long)edgePick).Add(wallCol).Add(wallRow).Add(skyCol).Add(skyRow).Add(ActiveEdge()).Add(Active()).Changed(ref mapStamp))
                RedrawTiles(target);
            RefreshCaption(target);
            RefreshProgress();
            RefreshQueue();
            RefreshGuide();
            if (new Stamp().Add(st.MapAutoExplore).Changed(ref autoStamp)) autoBtn.EnableInClassList("selected", st.MapAutoExplore);
            if (drawerOpen && edgePick != EdgeSite.None) RefreshEdgeInfo();
            else if (drawerOpen)
            {
                RefreshInfo(picked, target);
                RefreshTimer(picked, target);
            }
        }

        void RedrawTiles(int target)
        {
            var st = game.State;
            for (int t = 0; t < WorldMap.Tiles; t++)
            {
                var el = tiles[t];
                if (el == null) continue; // still in the fog
                var s = StateOf(t);
                bool sea = WorldMap.IsSea(t);
                el.EnableInClassList("sea", sea);
                el.EnableInClassList("charted", s == TileState.Charted);
                el.EnableInClassList("reach", s == TileState.Reach);
                el.EnableInClassList("reach-locked", s == TileState.ReachLocked);
                el.EnableInClassList("fog", s == TileState.Fog);
                el.EnableInClassList("target", t == target);
                el.EnableInClassList("picked", t == picked);
                int done = Mappable(t) ? Cartography.Surveys(st, t) : 0;
                var poi = s == TileState.Charted ? FoundPoi(t) : null;
                bool explored = Cartography.PoiExplored(st, poi);
                if (poi != null && !explored) done = Cartography.PoiProgress(st, poi);
                if (poiSigns[t] != null)
                {
                    Ui.Show(poiSigns[t], poi != null && !explored);
                    poiSigns[t].EnableInClassList("locked", poi != null && !explored && Cartography.PoiLock(game.Content, st, poi) != null);
                }
                el.EnableInClassList("poi-open", poi != null && Cartography.PoiOpen(game.Content, st, poi));
                el.EnableInClassList("surveyed", done > 0 || t == target);
                if (bars[t] != null)
                    bars[t].style.width = Length.Percent(Mathf.Min(100f, 100f * done / Cartography.SurveysNeeded(game.Content, game.State, t)));
                string hint = Hint(t, s);
                if (hint != hints[t]) { hints[t] = hint; HoverCard.Hint(el, hint); }
            }
            foreach (var p in game.Content.PoiList)
            {
                VisualElement site;
                if (siteArt.TryGetValue(p.Id, out site)) Ui.Show(site, Cartography.PoiFound(st, p));
            }
            // The pennant stands on the tile being surveyed, else the picked one. On a found point of interest it keeps
            // to the tile's left edge while exploring and stays away when idle, so the place itself shows.
            int at = target != Cartography.NoTile ? target : Rest();
            bool place = FoundPoi(at) != null;
            Ui.Show(marker, target != Cartography.NoTile || !place);
            marker.style.left = Length.Percent(100f * (WorldMap.Col(at) + (place ? 0.1f : 0.5f)) / WorldMap.Cols);
            marker.style.top = Length.Percent(100f * (WorldMap.Row(at) + 0.6f) / WorldMap.Rows);
            marker.EnableInClassList("idle", target == Cartography.NoTile);
            guideTile = game.MapHintTile();
            RedrawEdge(); // the pennant goes to the rim while the wall or the sky is picked or tried
        }

        string Hint(int t, TileState s)
        {
            string area = AreaName(t);
            string name = (area != null ? area + ", " : "") + PlaceName(t) + " (" + Coord(t) + ")";
            var n = Mappable(t) ? NodeAt(t) : null;
            var poi = s == TileState.Charted ? FoundPoi(t) : null;
            int lvl = n != null ? Cartography.TileLevel(game.Content, t) : 0;
            if (poi != null)
            {
                if (Cartography.PoiExplored(game.State, poi)) return poi.Name + " (" + Coord(t) + "): explored";
                string locked = Cartography.PoiLock(game.Content, game.State, poi);
                return poi.Name + " (" + Coord(t) + "): " + (locked ?? poi.Verb + ". Click to explore it");
            }
            switch (s)
            {
                case TileState.Charted: return name + ": charted";
                case TileState.Reach: return name + ": in reach (Lv " + lvl + "). Click to " + (WorldMap.IsSea(t) ? "chart it (Sailing)" : "survey it");
                case TileState.ReachLocked: return name + ": " + (game.NodeLockReason(n) ?? Cartography.TileLock(game.Content, game.State, t) ?? "locked");
                case TileState.Fog: return name + ": uncharted. Chart the land next to it first";
                default: return name;
            }
        }

        readonly TutorialGuide guide = new TutorialGuide();
        int guideTile = Cartography.NoTile; // found with each redraw of the tiles
        VisualElement guided;

        /// <summary>Until the player first clicks a tile they can work: a glow round one, "click this tile" beside it.</summary>
        void RefreshGuide()
        {
            var el = guideTile != Cartography.NoTile && !queueMode ? tiles[guideTile] : null;
            // Dragged out of the view: nothing to point at.
            var at = el != null ? view.WorldToLocal(el.worldBound.center) : Vector2.zero;
            if (el != null && !view.contentRect.Contains(at)) el = null;
            if (el != guided)
            {
                if (guided != null) guided.RemoveFromClassList("guided");
                if (el != null) el.AddToClassList("guided");
                guided = el;
            }
            guide.Point(el, "CLICK THIS TILE", at.y < GuideRoom ? TutorialGuide.Side.Below : TutorialGuide.Side.Above);
            guide.Update();
        }

        long captionStamp;

        /// <summary>The plate at the top: what's being surveyed, the picked tile, or how the queue works. Hidden with
        /// nothing to say.</summary>
        void RefreshCaption(int target)
        {
            var active = Active();
            int done = target == Cartography.NoTile ? 0 : Cartography.Surveys(game.State, target);
            var exploring = target != Cartography.NoTile && Cartography.Charted(game.State, target) ? game.Content.PoiAt(target) : null;
            if (exploring != null) done = Cartography.PoiProgress(game.State, exploring);
            string edge = EdgeCaption();
            if (!new Stamp().Add(active).Add(target).Add(done).Add(picked).Add(queueMode).Add((long)(edge != null ? edge.GetHashCode() : 0)).Changed(ref captionStamp)) return;
            string text;
            if (queueMode)
                text = "Click tiles to add or remove them";
            else if (edge != null)
                text = edge;
            else if (active != null && exploring != null)
                text = exploring.Verb + " (" + Coord(target) + ") · " + done + " / " + Cartography.PoiSurveysNeeded(game.Content, game.State, exploring);
            else if (active != null && target != Cartography.NoTile && WorldMap.IsSea(target))
                text = "Charting the waters (" + Coord(target) + ") · " + done + " / " + Cartography.SurveysNeeded(game.Content, game.State, target);
            else if (active != null && target != Cartography.NoTile)
                text = "Surveying " + active.Name + " (" + Coord(target) + ") · " + done + " / " + Cartography.SurveysNeeded(game.Content, game.State, target);
            else if (active != null)
                text = "Patrolling the " + active.Name + ": nothing left in reach to chart";
            else
                text = picked != Cartography.NoTile ? PlaceName(picked) + " · tile " + Coord(picked) : "";
            Ui.SetText(caption, text);
            Ui.Show(captionPlate, text != "");
        }
    }
}
