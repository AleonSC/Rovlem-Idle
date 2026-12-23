using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Hunter: on the scene while you hunt, the beast's name and, top right, its bait as a <see cref="SlotButton"/>: the
    /// same switch as the bait line on its card (<see cref="BaitLine"/>). Grey while off; on, it shows how many your bank
    /// holds and a bar of the catches left on the one in the trap.
    /// </summary>
    public sealed class BaitSlot
    {
        readonly Game game;
        readonly VisualElement scene, caption;
        readonly Label name;
        SlotButton slot;
        NodeDef shown;
        long stamp;

        /// <summary>Adds itself to <paramref name="scene"/>, the skill's scene card.</summary>
        public BaitSlot(Game game, VisualElement scene)
        {
            this.game = game;
            this.scene = scene;
            scene.AddToClassList("bait-scene"); // makes room beside the slot (skills.uss)
            caption = Ui.Div("row", "scene-caption", "bait-caption");
            caption.pickingMode = PickingMode.Ignore;
            caption.Add(Banner.Gem("bait-caption-gem"));
            name = Ui.Text("", "bait-caption-text");
            caption.Add(name);
            scene.Add(caption);
            Ui.Show(caption, false);
        }

        public void Refresh()
        {
            var doing = game.CurrentAction as SkillAction;
            var node = doing != null && doing.Node.Bait != null ? doing.Node : null;
            if (node != shown)
            {
                shown = node;
                Ui.Show(caption, node != null);
                if (slot != null) slot.Root.RemoveFromHierarchy();
                slot = null;
                if (node != null)
                {
                    Ui.SetText(name, node.Name.ToUpperInvariant());
                    slot = new SlotButton(Art.Item(node.Bait), "Bait", () => BaitLine.Flip(game, node), "bait-btn");
                    scene.Add(slot.Root);
                    stamp = 0;
                }
            }
            if (node == null) return;
            bool on = game.BaitOn(node);
            long have = game.State.Bank.Count(node.Bait);
            int left = game.BaitLeft(node);
            if (!new Stamp().Add(on).Add(have).Add((long)left).Changed(ref stamp)) return;
            slot.SetOn(on && (left > 0 || have > 0));
            slot.SetBar(on ? left / (double)GameRules.BaitCatches : -1);
            slot.SetCount(on ? Format.Compact(have) : null);
            string bait = game.Content.ItemName(node.Bait);
            HoverCard.Hint(slot.Root, "Bait: " + bait + (on ? "" : " (off)") + "\n"
                + (on ? left + " of " + GameRules.BaitCatches + " catches left on this one, " + Format.Whole(have) + " in the bank"
                    : Format.Whole(have) + " in the bank") + "\n"
                + (on ? "Click to stop using it" : "Click to catch " + Format.Percent(GameRules.BaitCut) + " quicker"));
        }
    }
}
