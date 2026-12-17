using System;
using System.Collections.Generic;

namespace Lemrov
{
    // The house (Home.cs): place, move and take down furniture; hang ribbons on Displays. Placing is free: a piece
    // comes out of the bank and goes back when taken down.
    public sealed partial class Game
    {
        /// <summary>Moves on whenever the house changes (for the Home panel).</summary>
        public int HomeVersion { get; private set; }

        void HomeChanged()
        {
            HomeVersion++;
            InvalidateStats(); // ribbons change damage
        }

        /// <summary>Puts one piece from the bank into a room at a column. Returns why not, or null when placed.</summary>
        public string PlaceFurniture(string roomId, string itemId, int col)
        {
            if (State.Bank.Count(itemId) <= 0) return "You have none in the bank.";
            var why = Home.PlaceProblem(Content, State, roomId, itemId, col);
            if (why != null) return why;
            State.Bank.Take(itemId, 1);
            var f = Home.Def(Content, itemId);
            State.Home.Room(roomId).Add(new PlacedPiece { ItemId = itemId, Col = col, Ribbons = f.Pegs > 0 ? new string[f.Pegs] : null });
            State.Stats.Add(Stat.FurniturePlaced, 1);
            HomeChanged();
            return null;
        }

        /// <summary>Moves a placed piece to another column of its room. Returns why not, or null.</summary>
        public string MoveFurniture(string roomId, int index, int col)
        {
            var list = PiecesIn(roomId);
            if (list == null || index < 0 || index >= list.Count) return "Nothing there.";
            var p = list[index];
            var why = Home.PlaceProblem(Content, State, roomId, p.ItemId, col, index);
            if (why != null) return why;
            p.Col = col;
            HomeChanged();
            return null;
        }

        /// <summary>Takes a piece down: it and its ribbons go back to the bank. Returns why not, or null.</summary>
        public string PickUpFurniture(string roomId, int index)
        {
            var list = PiecesIn(roomId);
            if (list == null || index < 0 || index >= list.Count) return "Nothing there.";
            var p = list[index];
            var why = Home.PickUpProblem(Content, State, p);
            if (why != null) return why;
            list.RemoveAt(index);
            if (list.Count == 0) State.Home.Rooms.Remove(roomId);
            State.Bank.Add(p.ItemId, 1);
            if (p.Ribbons != null) foreach (var r in p.Ribbons) if (r != null) State.Bank.Add(r, 1);
            HomeChanged();
            return null;
        }

        /// <summary>Takes every piece out of a room (doors whose room isn't empty stay). Returns how many came down.</summary>
        public int ClearRoom(string roomId)
        {
            var list = PiecesIn(roomId);
            if (list == null) return 0;
            int n = 0;
            for (int i = list.Count - 1; i >= 0; i--)
                if (PickUpFurniture(roomId, i) == null) { n++; list = PiecesIn(roomId); if (list == null) break; }
            return n;
        }

        /// <summary>Hangs a ribbon from the bank on a Display's peg (a ribbon already there goes back to the bank).
        /// Returns why not, or null.</summary>
        public string HangRibbon(string roomId, int index, int peg, string ribbonId)
        {
            var list = PiecesIn(roomId);
            if (list == null || index < 0 || index >= list.Count) return "Nothing there.";
            var p = list[index];
            if (p.Ribbons == null || peg < 0 || peg >= p.Ribbons.Length) return "That isn't a peg.";
            var it = Content.Item(ribbonId);
            if (it == null || it.RibbonOf == null) return "That isn't a ribbon.";
            if (State.Bank.Count(ribbonId) <= 0) return "You have none in the bank.";
            State.Bank.Take(ribbonId, 1);
            if (p.Ribbons[peg] != null) State.Bank.Add(p.Ribbons[peg], 1);
            p.Ribbons[peg] = ribbonId;
            HomeChanged();
            return null;
        }

        /// <summary>Takes the ribbon off a peg back to the bank.</summary>
        public bool TakeDownRibbon(string roomId, int index, int peg)
        {
            var list = PiecesIn(roomId);
            if (list == null || index < 0 || index >= list.Count) return false;
            var p = list[index];
            if (p.Ribbons == null || peg < 0 || peg >= p.Ribbons.Length || p.Ribbons[peg] == null) return false;
            State.Bank.Add(p.Ribbons[peg], 1);
            p.Ribbons[peg] = null;
            HomeChanged();
            return true;
        }

        /// <summary>The pieces in a room, or null when it's empty.</summary>
        public List<PlacedPiece> PiecesIn(string roomId)
        {
            List<PlacedPiece> list;
            return State.Home.Rooms.TryGetValue(roomId, out list) ? list : null;
        }
    }
}
