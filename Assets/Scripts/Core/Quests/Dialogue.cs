namespace Lemrov
{
    /// <summary>Live numbers in dialogue: "{combat}" becomes your combat level and "{maxhit}" your max hit with what you
    /// wear now, so a line like "I hit for {maxhit}" quotes the player's real stats.</summary>
    public static class Dialogue
    {
        public static string Fill(GameContent c, GameState s, string text)
        {
            if (string.IsNullOrEmpty(text) || text.IndexOf('{') < 0) return text;
            if (text.Contains("{combat}")) text = text.Replace("{combat}", CombatStyle.Level(s).ToString());
            if (text.Contains("{maxhit}")) text = text.Replace("{maxhit}", CombatFormulas.PlayerMaxHit(c, s).ToString());
            return text;
        }
    }
}
