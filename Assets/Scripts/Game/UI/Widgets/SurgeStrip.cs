using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Divination (Omens.cs, Game.Omens.cs): a tile per energy under the scene with what you hold and when it surges, and the
    /// "Follow the surge" check box. Clicking an open tile takes you to that energy's wisps. Look in divination.uss.
    /// </summary>
    public sealed class SurgeStrip
    {
        public readonly VisualElement Root;
        readonly Game game;
        readonly Tile[] tiles = new Tile[Surge.Order.Length];
        readonly VisualElement follow, tick;
        int followShown = -1;

        sealed class Tile { public string Energy; public VisualElement Root, Gem; public Label Held, State; public long Stamp; }

        /// <param name="open">Shows an energy's wisps in the list.</param>
        public SurgeStrip(Game game, System.Action<string> open)
        {
            this.game = game;
            Root = Banner.DimCard("surge-card");
            var row = Ui.Div("surge-tiles");
            for (int i = 0; i < tiles.Length; i++)
            {
                string e = Surge.Order[i];
                var t = tiles[i] = new Tile { Energy = e, Root = Ui.Div("surge-tile") };
                t.Root.Add(ItemIcon.Plain(game.Content.Item(e), e, "surge-icon"));
                var words = Ui.Div("surge-words");
                var line = Ui.Div("row", "surge-line");
                line.Add(Ui.Text(Name(game.Content, e), "surge-name"));
                line.Add(t.Held = Ui.Text("", "surge-held"));
                words.Add(line);
                words.Add(t.State = Ui.Text("", "surge-state"));
                t.Root.Add(words);
                t.Root.Add(t.Gem = Banner.Gem("surge-gem"));
                Ui.OnClick(t.Root, ev => open(e));
                HoverCard.Attach(t.Root, WikiKind.Item, e);
                row.Add(t.Root);
            }
            Root.Add(row);

            follow = Ui.Div("row", "bait-row", "follow-row");
            var check = Ui.Div("bait-check");
            check.Add(tick = Art.Sprite(Art.Load("Ui", "icon_success"), 0, "", "bait-tick"));
            follow.Add(check);
            var say = Ui.Div("follow-words");
            say.Add(Ui.Text("Follow the surge", "bait-name"));
            say.Add(Ui.Text("moves you to your best wisp of it", "follow-sub"));
            follow.Add(say);
            HoverCard.Hint(follow, "When the surge moves on, so do you, away too.\nReading an omen, or working your queue, you stay.");
            Ui.OnClick(follow, ev =>
            {
                bool on = !game.State.FollowSurge;
                game.SetFollowSurge(on);
                UiSound.OnPress(on ? UiSounds.On : UiSounds.Off);
            });
            Root.Add(follow);
        }

        /// <summary>"Vital Energy" without the "Energy".</summary>
        public static string Name(GameContent c, string energy) { return c.ItemName(energy).Replace(" Energy", ""); }

        public void Refresh()
        {
            var c = game.Content;
            var st = game.State;
            foreach (var t in tiles)
            {
                double wait = game.SurgeIn(t.Energy);
                bool on = wait <= 0, locked = double.IsInfinity(wait), next = !on && !locked && Surge.Next(c, st, st.SurgeEnergy) == t.Energy;
                double left = on ? st.SurgeLeft : next ? wait : 0;
                long held = st.Bank.Count(t.Energy);
                if (!new Stamp().Add(held).Add(on ? 1 : locked ? 2 : next ? 3 : 4).Add((long)left).Add((long)(game.SurgePower * 100)).Changed(ref t.Stamp)) continue;
                t.Root.EnableInClassList("on", on);
                t.Root.EnableInClassList("locked", locked);
                Ui.Show(t.Gem, on);
                Ui.SetText(t.Held, held < 1000000 ? Format.Whole(held) : Format.Compact(held));
                Ui.SetText(t.State, on ? "+" + Format.Percent(game.SurgePower) + " FOR " + Format.Duration(left)
                    : locked ? "FROM LEVEL " + Surge.LevelOf(c, t.Energy) : next ? "NEXT, IN " + Format.Duration(left) : "CALM");
            }
            int f = st.FollowSurge ? 1 : 0;
            if (f == followShown) return;
            followShown = f;
            follow.EnableInClassList("on", f == 1);
            Ui.Show(tick, f == 1);
        }
    }
}
