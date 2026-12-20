using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The tea you drink while thieving: a <see cref="SlotButton"/> top right of a theft skill's scene (like the censer and
    /// the compost bin). Full colour with the tea's stack count while you drink one, a bar along its bottom for your
    /// Stature, grey when not; "ready" (gold pulse and "!") while you drink none but your bank holds tea. It opens the Tea
    /// window: the tea card (<see cref="FoodBox"/> in its window mode: the slot, Stature bar and the picker).
    /// Once you've been caught (<see cref="Game.TeaHintDue"/>) it is highlighted with an arrow until you click it.
    /// </summary>
    public sealed class TeaBar
    {
        public readonly Button Root;
        readonly Game game;
        readonly SlotButton slot;
        readonly FoodBox box;
        VisualElement layer;
        long stamp, bankStamp;
        bool any; // your bank holds a tea
        bool shownHint;

        static UnityEngine.Texture2D Icon { get { return Art.Load("Ui", "icon_tea"); } }

        public TeaBar(Game game)
        {
            this.game = game;
            slot = new SlotButton(Icon, "Tea", Open, "tea-btn");
            Root = slot.Root;
            box = new FoodBox(game, true, false, true);
        }

        void Open()
        {
            if (game.TeaHintDue) { game.SeeTeaHint(); slot.SetHint(false); }
            if (layer != null && layer.parent != null) Popup.Dismiss(layer);
            box.Root.RemoveFromHierarchy();
            layer = Popup.Open(Root, Icon, "Tea", Ui.Text("Getting caught costs Stature; at 0 you're knocked out. Tea is drunk below "
                + (int)(GameRules.TeaThreshold * 100) + "% Stature. Brew it in Cooking."), box.Root, "tea-popup");
            box.Refresh();
        }

        public void Refresh()
        {
            var st = game.State;
            bool hint = game.TeaHintDue;
            if (hint != shownHint) { shownHint = hint; slot.SetHint(hint); }
            slot.Tick(game);
            if (layer != null && layer.parent != null) box.Refresh();
            var chosen = game.Content.Item(st.TeaItemId);
            long have = chosen != null ? st.Bank.Count(chosen.Id) : 0;
            double max = PlayerStature.Max(st);
            double fill = max > 0 ? PlayerStature.Current(st) / max : 0;
            slot.SetBar(fill);
            if (new Stamp().Add(st.Bank.Version).Changed(ref bankStamp)) any = game.TeaChoices().Count > 0;
            if (!new Stamp().Add(st.TeaItemId).Add(have).Add(any).Add(PlayerStature.Shown(st)).Add(max).Changed(ref stamp)) return;
            slot.SetOn(have > 0);
            slot.SetReady(have == 0 && any);
            slot.SetCount(have > 0 ? Format.Compact(have) : null);
            string stature = "Stature " + Format.Whole(PlayerStature.Shown(st)) + " / " + Format.Whole(max);
            HoverCard.Hint(Root, chosen == null
                ? "Tea: not drinking\n" + stature + (any ? "\nYou have tea. Click to choose it." : "\nClick to open")
                : "Tea: " + chosen.Name + "  ·  " + Format.Whole(have) + " left" + (have == 0 ? " (none left)" : "") + "\n" + stature + "\nClick to open");
        }
    }
}
