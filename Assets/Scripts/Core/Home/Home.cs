using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>Where a piece of furniture goes in a room: Wall pieces hang on the wall rows, Floor pieces stand on the
    /// floor rows (in front of or behind each other), a Rug lies on the floor under the rest, and a Door stands at the
    /// foot of the wall (the trapdoor lies on the floor) and opens a room (<see cref="FurnitureDef.Opens"/>).</summary>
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
        /// <summary>A door that lies on the floor (the trapdoor) instead of standing against the wall.</summary>
        public bool Lies;
    }

    /// <summary>A room of the house. The Hall is always open; every other room opens once its door is placed in an
    /// open room.</summary>
    public sealed class RoomDef
    {
        public string Id, Name;
        /// <summary>The door item that opens it; null = always open (the Hall).</summary>
        public string Door;
    }

    /// <summary>One piece in a room: its item, where it is, and (Displays) the ribbon on each peg.</summary>
    public sealed class PlacedPiece
    {
        public string ItemId;
        /// <summary>The leftmost grid column it takes.</summary>
        public int Col;
        /// <summary>Its row: the top one of a wall piece or a rug, the one a floor piece or a door stands on. -1 (saves
        /// from before rooms had depth): <see cref="Home.Normalize"/> gives it its kind's usual row.</summary>
        public int Row = -1;
        /// <summary>Drawn facing the other way.</summary>
        public bool Flip;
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

    /// <summary>The grid cells a piece takes in its room (row 0 is the top of the wall).</summary>
    public struct HomeCells
    {
        public int Col, Row, Width, Height;

        public bool Overlaps(HomeCells o)
        {
            return Col < o.Col + o.Width && o.Col < Col + Width && Row < o.Row + o.Height && o.Row < Row + Height;
        }
    }

    /// <summary>
    /// The house (Construction's furniture, placed from Home in the sidebar): rooms of <see cref="Columns"/> grid columns
    /// by <see cref="WallRows"/> rows of wall over <see cref="FloorRows"/> rows of floor. Most pieces are for looks; Displays hold ribbons, each a monster's rare drop
    /// that gives <see cref="GameRules.RibbonDamage"/> more damage against that monster while it hangs at home. Rules
    /// that change the state are in <c>Game.Home.cs</c>.
    /// </summary>
    public static class Home
    {
        public const int Columns = 17, WallRows = 6, FloorRows = 7, Rows = WallRows + FloorRows;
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

        /// <summary>The rows this piece may be put on (<see cref="PlacedPiece.Row"/>), first to last.</summary>
        public static void RowRange(FurnitureDef f, out int first, out int last)
        {
            switch (f.Kind)
            {
                case FurnitureKind.Wall: first = 0; last = WallRows - WallHeight(f); break;
                case FurnitureKind.Rug: first = WallRows; last = Rows - 2; break;
                case FurnitureKind.Floor: first = WallRows; last = Rows - 1; break;
                default:
                    if (f.Lies) { first = WallRows + 1; last = Rows - 1; }
                    else first = last = WallRows - 1; // stands at the foot of the wall
                    break;
            }
        }

        /// <summary>Wall rows a wall piece covers: its sprite is as tall as it is wide, at least two.</summary>
        static int WallHeight(FurnitureDef f) { return Math.Max(2, f.Width); }

        /// <summary>The row a kind goes on when none is given (old saves): pictures high on the wall, furniture against it.</summary>
        public static int UsualRow(FurnitureDef f)
        {
            int first, last;
            RowRange(f, out first, out last);
            return f.Kind == FurnitureKind.Wall || f.Kind == FurnitureKind.Rug ? Math.Min(first + 1, last) : first;
        }

        /// <summary>The cells it takes at a column and row. A floor piece takes one row, however tall it is: another can
        /// stand in front of it or behind.</summary>
        public static HomeCells Cells(FurnitureDef f, int col, int row)
        {
            int height = f.Kind == FurnitureKind.Wall ? WallHeight(f) : f.Kind == FurnitureKind.Floor ? 1 : 2;
            bool down = f.Kind == FurnitureKind.Wall || f.Kind == FurnitureKind.Rug; // Row is its top row, not its foot
            return new HomeCells { Col = col, Row = down ? row : row - height + 1, Width = f.Width, Height = height };
        }

        /// <summary>Rugs only get in the way of rugs; everything else goes by its cells.</summary>
        static bool Clash(FurnitureDef a, FurnitureDef b) { return (a.Kind == FurnitureKind.Rug) == (b.Kind == FurnitureKind.Rug); }

        /// <summary>Why this piece can't go at that column and row of the room (skipping the piece at <paramref name="ignore"/>,
        /// the one being moved), or null if it fits.</summary>
        public static string PlaceProblem(GameContent c, GameState s, string roomId, string itemId, int col, int row, int ignore = -1)
        {
            var why = RoomProblem(c, s, roomId, itemId, ignore >= 0);
            if (why != null) return why;
            var f = Def(c, itemId);
            int first, last;
            RowRange(f, out first, out last);
            if (col < 0 || col + f.Width > Columns || row < first || row > last) return "It doesn't fit there.";
            var cells = Cells(f, col, row);
            List<PlacedPiece> list;
            if (s.Home.Rooms.TryGetValue(roomId, out list))
                for (int i = 0; i < list.Count; i++)
                {
                    if (i == ignore) continue;
                    var o = Def(c, list[i].ItemId);
                    if (o != null && Clash(f, o) && cells.Overlaps(Cells(o, list[i].Col, list[i].Row))) return "Something is in the way.";
                }
            return null;
        }

        /// <summary>Why this piece can't go anywhere in the room, or null: a closed room, or a door that belongs elsewhere.</summary>
        public static string RoomProblem(GameContent c, GameState s, string roomId, string itemId, bool moving = false)
        {
            var f = Def(c, itemId);
            if (f == null) return "That isn't furniture.";
            if (Room(roomId) == null || !IsOpen(c, s, roomId)) return "That room isn't open yet.";
            if (f.Opens == null) return null;
            if (f.Opens == roomId) return "A door can't lead to its own room.";
            if (!moving && IsOpen(c, s, f.Opens)) return "That room already has its door.";
            if (Array.IndexOf(Rooms, Room(f.Opens)) <= Array.IndexOf(Rooms, Room(roomId))) return "This door goes in an earlier room.";
            return null;
        }

        /// <summary>A free spot for the piece, near the middle of the room (<see cref="UsualRow"/> first, then the rows
        /// after it, then those before). False when there is none.</summary>
        public static bool FreeSpot(GameContent c, GameState s, string roomId, string itemId, out int col, out int row)
        {
            col = row = 0;
            if (RoomProblem(c, s, roomId, itemId) != null) return false;
            var f = Def(c, itemId);
            int first, last, usual = UsualRow(f), middle = (Columns - f.Width) / 2;
            RowRange(f, out first, out last);
            for (int r = 0; r <= last - first; r++)
            {
                row = usual + r <= last ? usual + r : last - r;
                for (int k = 0; k <= 2 * Columns; k++)
                {
                    col = middle + (k % 2 == 0 ? k / 2 : -(k + 1) / 2);
                    if (PlaceProblem(c, s, roomId, itemId, col, row) == null) return true;
                }
            }
            return false;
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

        /// <summary>Construction levels the house reaches its next stage at in the skill's scenes, a ruin to a manor (looks only; ArtGen
        /// living_construction.py STAGES: keep the same).</summary>
        public static readonly int[] BuildStages = { 1, 10, 20, 35, 50, 65, 80, 99 };

        /// <summary>The stage (from 0) at this Construction level.</summary>
        public static int BuildStage(int level)
        {
            int k = 0;
            for (int i = 0; i < BuildStages.Length; i++) if (level >= BuildStages[i]) k = i;
            return k;
        }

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
        /// ribbons. Pieces from before rooms had depth get their kind's usual row. Overlaps and closed rooms are left alone: they can only come from content changes, and taking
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
                    int first, last;
                    RowRange(f, out first, out last);
                    if (p.Row < first || p.Row > last) p.Row = UsualRow(f);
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
