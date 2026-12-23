using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Hunter (Bait.cs): the bait line on a beast's card, a check box (off until you tick it) with what the beast likes and
    /// how many your bank holds, red at none. The whole line is the button, so it's easy to hit on a phone. The slot on the
    /// scene (<see cref="BaitSlot"/>) is the same switch for the beast you're hunting. Look in skills.uss (.bait-row).
    /// </summary>
    public sealed class BaitLine
    {
        public readonly VisualElement Root;
        readonly Game game;
        readonly NodeDef node;
        readonly VisualElement tick;
        readonly Label count;
        long stamp;

        public BaitLine(Game game, NodeDef node)
        {
            this.game = game;
            this.node = node;
            var item = game.Content.Item(node.Bait);
            Root = Ui.Div("row", "bait-row");
            var check = Ui.Div("bait-check");
            tick = Art.Sprite(Art.Load("Ui", "icon_success"), 0, "", "bait-tick");
            check.Add(tick);
            Root.Add(check);
            Root.Add(Ui.Text("BAIT", "bait-kicker"));
            Root.Add(ItemIcon.Plain(item, node.Bait, "bait-icon"));
            Root.Add(Ui.Text(item.Name, "bait-name"));
            count = Ui.Text("", "bait-count");
            Root.Add(count);
            HoverCard.Hint(Root, item.Name + ": you catch " + Format.Percent(GameRules.BaitCut) + " quicker, "
                + GameRules.BaitCatches + " catches a bait\nHired trappers don't use it");
            Ui.OnClick(Root, e =>
            {
                e.StopPropagation(); // ticking shouldn't start or stop the hunt
                Flip(game, node);
            });
        }

        /// <summary>Ticks or unticks a beast's bait, with the switch's sound.</summary>
        internal static void Flip(Game game, NodeDef node)
        {
            bool on = !game.BaitOn(node);
            game.SetBait(node.Id, on);
            UiSound.OnPress(on ? UiSounds.On : UiSounds.Off);
        }

        public void Refresh()
        {
            bool on = game.BaitOn(node);
            long have = game.State.Bank.Count(node.Bait);
            if (!new Stamp().Add(on).Add(have).Changed(ref stamp)) return;
            Root.EnableInClassList("on", on);
            Root.EnableInClassList("none", have == 0);
            Ui.Show(tick, on);
            Ui.SetText(count, Format.Compact(have));
        }
    }
}
