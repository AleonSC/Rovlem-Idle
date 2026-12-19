namespace Lemrov
{
    // Home decor (Decor.cs): buy a wallpaper or floor once with coins, then put it in any room for free.
    public sealed partial class Game
    {
        /// <summary>Null if you can buy this decor now, else why not.</summary>
        public string CanBuyDecor(string decorId)
        {
            var d = Decor.Get(decorId);
            if (d == null) return "No such decor";
            if (State.HomeDecor.Owned.Contains(d.Id)) return "Already yours";
            if (!State.Bank.Has(ItemIds.Coins, d.Cost)) return "Needs " + Util.Format.Whole(d.Cost) + " coins";
            return null;
        }

        /// <summary>Pay for a decor style (then it can go in any room).</summary>
        public bool BuyDecor(string decorId, out string why)
        {
            why = CanBuyDecor(decorId);
            if (why != null) return false;
            var d = Decor.Get(decorId);
            State.Bank.TryRemove(ItemIds.Coins, d.Cost);
            State.Stats.Add(Stat.CoinsSpent, d.Cost);
            State.Stats.Add(Stat.DecorCoins, d.Cost);
            State.HomeDecor.Owned.Add(d.Id);
            HomeChanged();
            return true;
        }

        /// <summary>Put an owned decor in a room (its kind: wall or floor). Null decor puts the room's own back.
        /// Returns why not, or null.</summary>
        public string SetRoomDecor(string roomId, DecorKind kind, string decorId)
        {
            if (Home.Room(roomId) == null) return "No such room.";
            var map = State.HomeDecor.Of(kind);
            if (decorId == null)
            {
                if (map.Remove(roomId)) HomeChanged();
                return null;
            }
            var d = Decor.Get(decorId);
            if (d == null || d.Kind != kind) return "That doesn't go there.";
            if (!State.HomeDecor.Owned.Contains(d.Id)) return "Buy it first.";
            string cur;
            if (map.TryGetValue(roomId, out cur) && cur == d.Id) return null;
            map[roomId] = d.Id;
            HomeChanged();
            return null;
        }
    }
}
