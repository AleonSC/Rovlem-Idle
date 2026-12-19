using System;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    // Home decor (Decor.cs): the room's wallpaper and floor layers, and the Decor card shown in Edit mode (buy a style
    // with coins, then use it in the room shown; "Room's own" puts the room's own wall or floor back).
    public sealed partial class HomePanel
    {
        /// <summary>Rows of the room art the wall decor covers (wall + skirting); the floor decor covers the rest.</summary>
        const float DecorWallRows = 39f;

        VisualElement wallLayer, floorLayer, decorCard, decorBody;

        /// <summary>The two decor layers, added under the pieces (call before adding them).</summary>
        void AddDecorLayers()
        {
            wallLayer = Layer(Ui.Div("home-decor-layer"));
            floorLayer = Layer(Ui.Div("home-decor-layer"));
            wallLayer.pickingMode = PickingMode.Ignore;
            floorLayer.pickingMode = PickingMode.Ignore;
            room.Add(wallLayer);
            room.Add(floorLayer);
        }

        /// <summary>The Decor card (after the furniture tray).</summary>
        VisualElement BuildDecorCard()
        {
            decorCard = Banner.DimCard("home-decor-card");
            decorCard.Add(Banner.Section("Decor", "bought once, used in any room"));
            decorBody = Ui.Div("home-decor-body");
            decorCard.Add(decorBody);
            return decorCard;
        }

        /// <summary>Sizes the decor layers to the room (pixels, like the other layers).</summary>
        void LayoutDecor(float w, float h)
        {
            float wallH = h * DecorWallRows / RoomH;
            wallLayer.style.width = w;
            wallLayer.style.height = wallH;
            floorLayer.style.width = w;
            floorLayer.style.top = wallH;
            floorLayer.style.height = h - wallH;
        }

        /// <summary>Shows the room's decor (none: the room's own art shows through).</summary>
        void SetDecorLayers()
        {
            SetLayer(wallLayer, Decor.InRoom(game.State, roomId, DecorKind.Wall));
            SetLayer(floorLayer, Decor.InRoom(game.State, roomId, DecorKind.Floor));
        }

        static void SetLayer(VisualElement layer, DecorDef d)
        {
            Art.Set(layer, d != null ? Art.Load("Home", "decor_" + d.Id) : null);
            Ui.Show(layer, d != null);
        }

        void BuildDecor()
        {
            SetDecorLayers();
            Ui.Show(decorCard, editing);
            if (!editing) return;
            decorBody.Clear();
            DecorRow("Walls", DecorKind.Wall);
            DecorRow("Floors", DecorKind.Floor);
        }

        void DecorRow(string title, DecorKind kind)
        {
            decorBody.Add(Ui.Text(title, "section-title"));
            var row = Ui.Div("row", "home-decor-row");
            var current = Decor.InRoom(game.State, roomId, kind);
            // The room's own art.
            var own = Tile(row, Art.Load("Home", "room_" + roomId), kind, "Room's own", current == null);
            var useOwn = Ui.Btn(current == null ? "In use" : "Use", () => Use(kind, null), "btn-small");
            useOwn.SetEnabled(current != null);
            own.Add(useOwn);
            foreach (var d in Decor.All)
            {
                if (d.Kind != kind) continue;
                var id = d.Id;
                bool owned = game.State.HomeDecor.Owned.Contains(id), inUse = current == d;
                var tile = Tile(row, Art.Load("Home", "decor_" + id), kind, d.Name, inUse);
                Button b;
                if (!owned)
                {
                    string why = game.CanBuyDecor(id);
                    bool can = why == null;
                    b = Ui.Btn("Buy · " + Format.Whole(d.Cost), () =>
                    {
                        string w;
                        if (game.BuyDecor(id, out w)) Use(kind, id);
                        else toasts.Show(w, "toast-danger");
                    }, "btn-small", can ? "btn-primary" : "btn-secondary");
                    b.SetEnabled(can);
                    HoverCard.Hint(b, can ? Format.Whole(d.Cost) + " coins, then it's yours for every room" : why);
                }
                else
                {
                    b = Ui.Btn(inUse ? "In use" : "Use", () => Use(kind, id), "btn-small");
                    b.SetEnabled(!inUse);
                }
                tile.Add(b);
            }
            decorBody.Add(row);
        }

        /// <summary>A decor tile: a swatch of the art (the wall or floor part of a room backdrop for the room's own),
        /// its name, and a button the caller adds.</summary>
        static VisualElement Tile(VisualElement into, Texture2D tex, DecorKind kind, string name, bool selected)
        {
            var tile = Banner.DimCard("home-decor-tile");
            tile.EnableInClassList("selected", selected);
            var swatch = Ui.Div("home-decor-swatch", kind == DecorKind.Wall ? "wall" : "floor");
            Art.Set(swatch, tex);
            tile.Add(swatch);
            tile.Add(Ui.Text(name, "small", "home-decor-name"));
            into.Add(tile);
            return tile;
        }

        void Use(DecorKind kind, string decorId)
        {
            var why = game.SetRoomDecor(roomId, kind, decorId);
            if (why != null) toasts.Show(why, "toast-danger");
            dirty = true;
        }
    }
}
