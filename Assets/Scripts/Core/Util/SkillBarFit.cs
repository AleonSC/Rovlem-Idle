using System;

namespace Lemrov.Util
{
    /// <summary>
    /// How the bottom skill bar (Settings → General → Skill bar) lays out the picked section's entries: one line of cards
    /// while the fullest section fits, two lines of slim rows once it doesn't, sideways scrolling only past that. It goes
    /// by how many entries there are, so a new skill needs no layout work, and by the fullest section, so the bar keeps
    /// its height whichever section is picked. Pure math, so it is tested; GameScreen.Bar applies it.
    /// </summary>
    public static class SkillBarFit
    {
        /// <summary>Right of every entry, the last one too (so no width is left over that would scroll).</summary>
        public const int Gap = 4;
        /// <summary>The narrowest card on one line, the narrowest row on two (its level is beside the name), and the widest of either.</summary>
        public const int MinCard = 124, MinRow = 136, Max = 190;

        public struct Fit
        {
            /// <summary>1 or 2.</summary>
            public int Lines;
            /// <summary>Entries on a line.</summary>
            public int Columns;
            /// <summary>An entry's width, without its gap.</summary>
            public int Width;
            /// <summary>The whole section's width: more than the view when it scrolls.</summary>
            public int Total { get { return Columns * (Width + Gap); } }
        }

        /// <param name="view">Width there is for the entries.</param>
        /// <param name="fullest">Entries in the section with the most.</param>
        /// <param name="count">Entries in the picked section.</param>
        public static Fit For(double view, int fullest, int count)
        {
            count = Math.Max(1, count);
            fullest = Math.Max(fullest, count);
            var f = new Fit { Lines = fullest * (MinCard + Gap) <= view ? 1 : 2 };
            f.Columns = f.Lines == 1 ? count : (fullest + 1) / 2;
            int room = (int)Math.Floor(view / f.Columns) - Gap;
            f.Width = Math.Max(f.Lines == 1 ? MinCard : MinRow, Math.Min(Max, room));
            return f;
        }
    }
}
