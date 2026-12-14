using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// Cartography point of interest: a site on one map tile. Charting the tile finds it; then the survey node of the
    /// tile's terrain explores it (<see cref="Cartography.PoiSurveys"/>: as many as a tile of its land, at <see cref="Level"/>) for a one-time
    /// reward. Rules in <see cref="Cartography"/>; the list is <see cref="GameContent.PoiList"/>.
    /// </summary>
    public sealed class PoiDef
    {
        public string Id;
        /// <summary>The site ("Old Barn").</summary>
        public string Name;
        /// <summary>What exploring it is ("Search the old barn").</summary>
        public string Verb;
        public string Description;
        public int Tile;
        /// <summary>Cartography level to explore it (at least its terrain node's).</summary>
        public int Level;
        /// <summary>Bonus Cartography XP when explored.</summary>
        public double Xp;
        /// <summary>The one-time reward, rolled when explored.</summary>
        public readonly List<Drop> Reward = new List<Drop>();
    }
}
