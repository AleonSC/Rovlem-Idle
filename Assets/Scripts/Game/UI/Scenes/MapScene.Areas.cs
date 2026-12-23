using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Combat's areas on the map, for looks: their landmarks are painted into Art/Ui/world_map (ArtGen's worldareas.py), so
    /// they come out of the fog with the land. Once an area is open in Combat its name stands by its landmark, and a trail
    /// of dots leads there from the area before (gold on land, white over water; the dots are Art/Ui/world_trail).
    /// Nothing here opens an area or starts a fight, and none of it takes clicks.
    /// </summary>
    public sealed partial class MapScene
    {
        const float ArtTilePx = 32f; // world_trail's units: world_map's own pixels a tile
        const float MinNameTile = 11f; // px a tile under which the names would pile up: hidden
        const float NameGap = 0.75f; // tiles from an area's tile to its name

        struct Dot { public float X, Y; public bool Sea; }

        VisualElement trail;
        readonly VisualElement areaNames;
        readonly Dictionary<string, List<Dot>> legs = new Dictionary<string, List<Dot>>();
        readonly Dictionary<string, Label> nameOf = new Dictionary<string, Label>();
        long areaStamp;

        void BuildAreas()
        {
            var spec = Resources.Load<TextAsset>("Art/Ui/world_trail");
            if (spec != null) ReadTrail(spec.text);
            trail = Ui.Div("map-trail");
            Ui.NoPicking(trail);
            trail.generateVisualContent += DrawTrail;
            sites.Insert(0, trail); // on the ground: under the points of interest and the tiles' tints
            foreach (var a in game.Content.AreaList)
            {
                var name = Ui.Text(a.Name, "map-area-name");
                Ui.NoPicking(name);
                bool above = NameAbove(a.Id);
                name.EnableInClassList("above", above);
                name.style.left = Length.Percent(100f * (WorldMap.Col(a.MapTile) + 0.5f) / WorldMap.Cols);
                name.style.top = Length.Percent(100f * (WorldMap.Row(a.MapTile) + 0.5f + (above ? -NameGap * 1.4f : NameGap)) / WorldMap.Rows);
                Ui.Show(name, false);
                areaNames.Add(name);
                nameOf[a.Id] = name;
            }
        }

        /// <summary>Names stand under their landmark, but for these: over it, clear of the next one's.</summary>
        static bool NameAbove(string area) { return area == "town_outskirts" || area == "old_barrow" || area == "astral_rift"; }

        /// <summary>world_trail: a line an area, its id and then "x y sea" for each dot on the way there.</summary>
        void ReadTrail(string text)
        {
            foreach (var raw in text.Split('\n'))
            {
                var p = raw.Trim().Split(' ');
                if (p.Length < 4 || p[0] == "#") continue;
                var leg = new List<Dot>();
                for (int i = 1; i + 2 < p.Length; i += 3)
                    leg.Add(new Dot { X = int.Parse(p[i]) / ArtTilePx, Y = int.Parse(p[i + 1]) / ArtTilePx, Sea = p[i + 2] == "1" });
                legs[p[0]] = leg;
            }
        }

        /// <summary>Shows what Combat has opened: cheap to call, works only when an area opens or the fog lifts.</summary>
        void RefreshAreas()
        {
            var st = game.State;
            if (!new Stamp().Add(st.Areas.Count).Add(st.MapCharted.Count).Add(st.SeaCharted.Count).Changed(ref areaStamp)) return;
            foreach (var a in game.Content.AreaList)
                Ui.Show(nameOf[a.Id], Areas.IsOpen(st, a) && revealed != null && revealed[a.MapTile]);
            trail.MarkDirtyRepaint();
        }

        /// <summary>The area on this tile, if it's open in Combat and its name says more than the land's (else null).</summary>
        string AreaName(int t)
        {
            foreach (var a in game.Content.AreaList)
                if (a.MapTile == t) return Areas.IsOpen(game.State, a) && a.Name != PlaceName(t) ? a.Name : null;
            return null;
        }

        /// <summary>The open areas' dots, a dark edge under each. Colours from USS (.map-trail): color on land, the left
        /// border's over water, the right border's for the edge.</summary>
        void DrawTrail(MeshGenerationContext ctx)
        {
            var r = trail.contentRect;
            if (r.width < 10 || r.height < 10) return;
            float tile = r.width / WorldMap.Cols, half = Mathf.Clamp(tile * 0.065f, 1f, 4f), edge = Mathf.Max(0.75f, half * 0.55f);
            var p = ctx.painter2D;
            var look = trail.resolvedStyle;
            Dots(p, tile, half + edge, look.borderRightColor, d => true);
            Dots(p, tile, half, look.color, d => !d.Sea);
            Dots(p, tile, half, look.borderLeftColor, d => d.Sea);
        }

        void Dots(Painter2D p, float tile, float half, Color colour, System.Predicate<Dot> which)
        {
            p.fillColor = colour;
            p.BeginPath();
            foreach (var a in game.Content.AreaList)
            {
                List<Dot> leg;
                if (!Areas.IsOpen(game.State, a) || !legs.TryGetValue(a.Id, out leg)) continue;
                foreach (var d in leg)
                {
                    if (!which(d)) continue;
                    float x = d.X * tile, y = d.Y * tile;
                    p.MoveTo(new Vector2(x - half, y - half));
                    p.LineTo(new Vector2(x + half, y - half));
                    p.LineTo(new Vector2(x + half, y + half));
                    p.LineTo(new Vector2(x - half, y + half));
                    p.ClosePath();
                }
            }
            p.Fill();
        }
    }
}
