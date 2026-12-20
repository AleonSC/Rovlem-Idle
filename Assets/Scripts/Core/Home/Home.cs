using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>Where a piece of furniture goes in a room. Floor and Wall are the two rows of the grid; a Rug lies on the
    /// floor under the rest; a Door fills both rows and opens a room (<see cref="FurnitureDef.Opens"/>).</summary>
    public enum FurnitureKind { Floor, Wall, Rug, Door }

    /// <summary>A piece of furniture (<see cref="ItemDef.Furniture"/>): built by Construction, placed at home.</summary>
    public sealed class FurnitureDef
    {
        public FurnitureKind Kind;
        /// <summary>Grid cells it takes, side to side (1..<see cref="Home.Columns"/>).</summary>
        public int Width = 1;
        /// <summary>A Display (the ribbon boards): pegs that each hold one ribbon. 0 = looks only.</summary>
        public int Pegs;
        /// <summary>A door: the room it opens (<see cref="RoomDef.Id"/>).</summary>
        public string Opens;
    }

    /// <summary>A room of the house. The Hall is always open; every other room opens once its door is placed in an
    /// open room.</summary>
    public sealed class RoomDef
    {
        public string Id, Name;
        /// <summary>The door item that opens it; null = always open (the Hall).</summary>
        public string Door;
    }

    /// <summary>One piece in a room: its item, the leftmost grid column it takes, and (Displays) the ribbon on each peg.</summary>
    public sealed class PlacedPiece
    {
        public string ItemId;
        public int Col;
        /// <summary>One entry per peg: a ribbon item id or null. Null for pieces with no pegs.</summary>
        public string[] Ribbons;
    }

    /// <summary>Your house: the pieces in each room (room id → pieces). Saved as "home".</summary>
    public sealed class HomeState
    {
        public readonly Dictionary<string, List<PlacedPiece>> Rooms = new Dictionary<string, List<PlacedPiece>>();

        public List<PlacedPiece> Room(string roomId)
        {
            List<PlacedPiece> list;
            if (!Rooms.TryGetValue(roomId, out list)) Rooms[roomId] = list = new List<PlacedPiece>();
            return list;
        }

        public int PieceCount
        {
            get { int n = 0; foreach (var kv in Rooms) n += kv.Value.Count; return n; }
        }
    }

    /// <summary>
    /// The house (Construction's furniture, placed from Home in the sidebar): rooms of <see cref="Columns"/> grid columns
    /// with a wall row and a floor row. Most pieces are for looks; Displays hold ribbons, each a monster's rare drop
    /// that gives <see cref="GameRules.RibbonDamage"/> more damage against that monster while it hangs at home. Rules
    /// that change the state are in <c>Game.Home.cs</c>.
    /// </summary>
    public static class Home
    {
        public const int Columns = 17;
        public const string Hall = "hall", Workshop = "workshop", Cellar = "cellar", Upstairs = "upstairs";
        public const string RibbonPrefix = "ribbon_";

        /// <summary>The rooms in order. A door must stand in a room before its own (Hall → Workshop → Cellar → Upstairs).</summary>
        public static readonly RoomDef[] Rooms =
        {
            new RoomDef { Id = Hall, Name = "Hall" },
            new RoomDef { Id = Workshop, Name = "Workshop", Door = "oak_door" },
            new RoomDef { Id = Cellar, Name = "Cellar", Door = "trapdoor" },
            new RoomDef { Id = Upstairs, Name = "Upstairs", Door = "staircase" },
        };

        public static RoomDef Room(string id)
        {
            foreach (var r in Rooms) if (r.Id == id) return r;
            return null;
        }

        public static string RibbonId(string monsterId) { return RibbonPrefix + monsterId; }

        public static FurnitureDef Def(GameContent c, string itemId)
        {
            var it = itemId != null ? c.Item(itemId) : null;
            return it != null ? it.Furniture : null;
        }

        /// <summary>The rooms open now: the Hall, and each room whose door stands in an open room.</summary>
        public static HashSet<string> OpenRooms(GameContent c, GameState s)
        {
            var open = new HashSet<string> { Hall };
            bool more = true;
            while (more)
            {
                more = false;
                foreach (var r in Rooms)
                {
                    if (!open.Contains(r.Id)) continue;
                    List<PlacedPiece> list;
                    if (!s.Home.Rooms.TryGetValue(r.Id, out list)) continue;
                    foreach (var p in list)
                    {
                        var f = Def(c, p.ItemId);
                        if (f != null && f.Opens != null && open.Add(f.Opens)) more = true;
                    }
                }
            }
            return open;
        }

        public static bool IsOpen(GameContent c, GameState s, string roomId) { return OpenRooms(c, s).Contains(roomId); }

        /// <summary>The grid rows a kind takes: 1 = wall, 2 = floor, 4 = rug (a door takes wall and floor).</summary>
        public static int Rows(FurnitureKind k)
        {
            switch (k)
            {
                case FurnitureKind.Wall: return 1;
                case FurnitureKind.Floor: return 2;
                case FurnitureKind.Rug: return 4;
                default: return 3;
            }
        }

        /// <summary>Why this piece can't go at that column of the room (skipping the piece at <paramref name="ignore"/>,
        /// the one being moved), or null if it fits.</summary>
        public static string PlaceProblem(GameContent c, GameState s, string roomId, string itemId, int col, int ignore = -1)
        {
            var f = Def(c, itemId);
            if (f == null) return "That isn't furniture.";
            if (Room(roomId) == null || !IsOpen(c, s, roomId)) return "That room isn't open yet.";
            if (col < 0 || col + f.Width > Columns) return "It doesn't fit there.";
            if (f.Opens != null)
            {
                if (f.Opens == roomId) return "A door can't lead to its own room.";
                if (ignore < 0 && IsOpen(c, s, f.Opens)) return "That room already has its door.";
                if (Array.IndexOf(Rooms, Room(f.Opens)) <= Array.IndexOf(Rooms, Room(roomId))) return "This door goes in an earlier room.";
            }
            int rows = Rows(f.Kind);
            List<PlacedPiece> list;
            if (s.Home.Rooms.TryGetValue(roomId, out list))
                for (int i = 0; i < list.Count; i++)
                {
                    if (i == ignore) continue;
                    var o = Def(c, list[i].ItemId);
                    if (o == null || (Rows(o.Kind) & rows) == 0) continue;
                    if (col < list[i].Col + o.Width && list[i].Col < col + f.Width) return "Something is in the way.";
                }
            return null;
        }

        /// <summary>Why the piece can't be taken down, or null: a door stays while the room behind it holds anything.</summary>
        public static string PickUpProblem(GameContent c, GameState s, PlacedPiece p)
        {
            var f = Def(c, p.ItemId);
            if (f == null || f.Opens == null) return null;
            List<PlacedPiece> behind;
            if (s.Home.Rooms.TryGetValue(f.Opens, out behind) && behind.Count > 0)
                return "Empty the " + Room(f.Opens).Name + " first.";
            return null;
        }

        /// <summary>How many of an item stand in the house: placed pieces and hung ribbons (<see cref="Game.OwnedCount"/>).</summary>
        public static long PlacedCount(GameState s, string itemId)
        {
            long n = 0;
            foreach (var kv in s.Home.Rooms)
                foreach (var p in kv.Value)
                {
                    if (p.ItemId == itemId) n++;
                    if (p.Ribbons != null) foreach (var r in p.Ribbons) if (r == itemId) n++;
                }
            return n;
        }

        /// <summary>True when this ribbon hangs on a Display somewhere in the house.</summary>
        public static bool IsHung(GameState s, string ribbonId)
        {
            foreach (var kv in s.Home.Rooms)
                foreach (var p in kv.Value)
                    if (p.Ribbons != null) foreach (var r in p.Ribbons) if (r == ribbonId) return true;
            return false;
        }

        /// <summary>Extra damage against this monster (0.05 = +5%) from its ribbon hung at home; the Construction
        /// gloves' Proud perk raises it.</summary>
        public static double RibbonBonus(GameContent c, GameState s, MonsterDef m)
        {
            if (m == null || s.Home.Rooms.Count == 0 || !IsHung(s, RibbonId(m.Id))) return 0;
            return GameRules.RibbonDamage * (1 + Gloves.Value(c, s, SkillId, GlovePerk.Proud));
        }

        public const string SkillId = "construction";

        /// <summary>Every ribbon hung now, in room and peg order.</summary>
        public static List<string> HungRibbons(GameState s)
        {
            var list = new List<string>();
            foreach (var r in Rooms)
            {
                List<PlacedPiece> pieces;
                if (!s.Home.Rooms.TryGetValue(r.Id, out pieces)) continue;
                foreach (var p in pieces)
                    if (p.Ribbons != null) foreach (var id in p.Ribbons) if (id != null) list.Add(id);
            }
            return list;
        }

        /// <summary>
        /// After loading: drops rooms and pieces that are no longer furniture (a known item goes back to the bank), gives
        /// each Display the right number of pegs (extra ribbons go back to the bank), and drops ribbons that aren't
        /// ribbons. Overlaps and closed rooms are left alone: they can only come from content changes, and taking
        /// pieces down still works.
        /// </summary>
        public static void Normalize(GameContent c, GameState s)
        {
            var rooms = new List<string>(s.Home.Rooms.Keys);
            foreach (var roomId in rooms)
            {
                var list = s.Home.Rooms[roomId];
                bool known = Room(roomId) != null;
                for (int i = list.Count - 1; i >= 0; i--)
                {
                    var p = list[i];
                    var f = Def(c, p.ItemId);
                    if (!known || f == null || p.Col < 0 || p.Col + f.Width > Columns)
                    {
                        if (c.Item(p.ItemId) != null) s.Bank.Add(p.ItemId, 1);
                        ReturnRibbons(c, s, p, 0);
                        list.RemoveAt(i);
                        continue;
                    }
                    if (f.Pegs == 0) { ReturnRibbons(c, s, p, 0); p.Ribbons = null; continue; }
                    var pegs = new string[f.Pegs];
                    if (p.Ribbons != null)
                        for (int k = 0; k < p.Ribbons.Length; k++)
                        {
                            var r = p.Ribbons[k];
                            if (r == null) continue;
                            var it = c.Item(r);
                            if (it == null || it.RibbonOf == null) continue;
                            if (k < pegs.Length) pegs[k] = r; else s.Bank.Add(r, 1);
                        }
                    p.Ribbons = pegs;
                }
                if (!known || list.Count == 0) s.Home.Rooms.Remove(roomId);
            }
        }

        static void ReturnRibbons(GameContent c, GameState s, PlacedPiece p, int from)
        {
            if (p.Ribbons == null) return;
            for (int k = from; k < p.Ribbons.Length; k++)
                if (p.Ribbons[k] != null && c.Item(p.Ribbons[k]) != null) s.Bank.Add(p.Ribbons[k], 1);
        }
    }
}
