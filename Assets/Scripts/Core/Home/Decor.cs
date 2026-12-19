using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>What a decor style covers: a room's wall or its floor.</summary>
    public enum DecorKind { Wall, Floor }

    /// <summary>A wallpaper or floor bought with coins (once; then used in any room). Looks only. Art:
    /// Art/Home/decor_&lt;id&gt;.png (272x39 for a wall with its skirting, 272x9 for a floor), drawn over the room's own.</summary>
    public sealed class DecorDef
    {
        public string Id, Name;
        public DecorKind Kind;
        public long Cost;
    }

    /// <summary>Decor bought and what each room shows (room id → decor id; none = the room's own wall or floor).
    /// Saved as "homeDecor".</summary>
    public sealed class DecorState
    {
        public readonly HashSet<string> Owned = new HashSet<string>();
        public readonly Dictionary<string, string> Walls = new Dictionary<string, string>();
        public readonly Dictionary<string, string> Floors = new Dictionary<string, string>();

        public Dictionary<string, string> Of(DecorKind k) { return k == DecorKind.Wall ? Walls : Floors; }
    }

    /// <summary>The decor for sale (the Home panel's Decor card, in Edit mode). Rules that change state: Game.HomeDecor.cs.</summary>
    public static class Decor
    {
        public static readonly DecorDef[] All =
        {
            new DecorDef { Id = "wall_whitewash", Name = "Whitewash", Kind = DecorKind.Wall, Cost = 5000 },
            new DecorDef { Id = "wall_green_stripes", Name = "Green Stripes", Kind = DecorKind.Wall, Cost = 15000 },
            new DecorDef { Id = "wall_red_damask", Name = "Red Damask", Kind = DecorKind.Wall, Cost = 40000 },
            new DecorDef { Id = "wall_oak_panels", Name = "Oak Panelling", Kind = DecorKind.Wall, Cost = 80000 },
            new DecorDef { Id = "wall_marble", Name = "Marble", Kind = DecorKind.Wall, Cost = 200000 },
            new DecorDef { Id = "wall_gilded", Name = "Gilded", Kind = DecorKind.Wall, Cost = 500000 },
            new DecorDef { Id = "floor_flagstone", Name = "Flagstones", Kind = DecorKind.Floor, Cost = 5000 },
            new DecorDef { Id = "floor_checker", Name = "Checker Tiles", Kind = DecorKind.Floor, Cost = 20000 },
            new DecorDef { Id = "floor_parquet", Name = "Parquet", Kind = DecorKind.Floor, Cost = 60000 },
            new DecorDef { Id = "floor_marble", Name = "Marble", Kind = DecorKind.Floor, Cost = 150000 },
            new DecorDef { Id = "floor_royal_carpet", Name = "Royal Carpet", Kind = DecorKind.Floor, Cost = 300000 },
        };

        public static DecorDef Get(string id)
        {
            if (id == null) return null;
            foreach (var d in All) if (d.Id == id) return d;
            return null;
        }

        /// <summary>The decor a room shows for this kind, or null for the room's own.</summary>
        public static DecorDef InRoom(GameState s, string roomId, DecorKind k)
        {
            string id;
            return s.HomeDecor.Of(k).TryGetValue(roomId, out id) ? Get(id) : null;
        }
    }
}
