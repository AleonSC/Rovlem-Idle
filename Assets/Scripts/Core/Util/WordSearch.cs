using System;

namespace Lemrov.Util
{
    /// <summary>Plain word matching for small search boxes (the settings page). The wiki has its own, with scores and typos.</summary>
    public static class WordSearch
    {
        /// <summary>Whether every word of <paramref name="query"/> starts a word in <paramref name="text"/>, in any order and
        /// any case ("vol mus" finds "Volume Music"; "all" doesn't find "Small"). An empty query matches everything.</summary>
        public static bool Matches(string text, string query)
        {
            foreach (var word in (query ?? "").Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries))
                if (!StartsAWord(text ?? "", word)) return false;
            return true;
        }

        static bool StartsAWord(string text, string word)
        {
            for (int i = text.IndexOf(word, StringComparison.OrdinalIgnoreCase); i >= 0; i = text.IndexOf(word, i + 1, StringComparison.OrdinalIgnoreCase))
            {
                if (i == 0 || !char.IsLetterOrDigit(text[i - 1])) return true;
                if (i + 1 >= text.Length) return false;
            }
            return false;
        }
    }
}
