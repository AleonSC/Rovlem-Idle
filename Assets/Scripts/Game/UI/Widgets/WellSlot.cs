using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// An Arcana well's store on the skill it serves (Wells.cs): a <see cref="SlotButton"/> on the scene (top left, so the
    /// compost bin and tea keep the right) with the spell's sprite, a bar for how full the store is and the amount. Grey
    /// while empty. Its popup says what the store does, how full it is and how long it lasts. Shown once Arcana reaches
    /// the well's level, or while the store holds any.
    /// </summary>
    public sealed class WellSlot
    {
        public readonly Button Root;
        readonly Game game;
        readonly NodeDef node;
        readonly SlotButton slot;
        VisualElement layer;
        Label info;
        Bar fill;
        long stamp;

        WellSlot(Game game, NodeDef node, int index)
        {
            this.game = game;
            this.node = node;
            slot = new SlotButton(Art.Node(node), node.Well.StoreName, Open, "well-btn");
            Root = slot.Root;
            Root.style.left = 10 + index * 44;
        }

        /// <summary>One slot per well serving this skill (none for most skills).</summary>
        public static List<WellSlot> For(Game game, SkillDef skill)
        {
            var list = new List<WellSlot>();
            foreach (var n in Wells.All(game.Content))
                if (n.Well.SkillId == skill.Id) list.Add(new WellSlot(game, n, list.Count));
            return list;
        }

        void Open()
        {
            if (layer != null && layer.parent != null) Popup.Dismiss(layer);
            var body = Ui.Div("well-popup-body");
            body.Add(Ui.Text(Wells.Describe(node.Well) + " while it holds any.", "node-potion", "potion-skilling"));
            fill = new Bar("well-bar");
            info = Ui.Text("", "well-info");
            body.Add(fill);
            body.Add(info);
            body.Add(Ui.Text("Fill it with " + node.Name + " in Arcana (+" + Format.Whole(node.Well.PerCast) + " " + node.Well.Store
                + " a cast); " + Wells.DrainText(node.Well) + ".", "well-hint"));
            layer = Popup.Open(Root, Art.Node(node), node.Well.StoreName, null, body, "well-popup");
            stamp = 0;
            Refresh();
        }

        public void Refresh()
        {
            var w = node.Well;
            double held = game.WellHeld(w);
            bool open = game.State.Skill(Wells.SkillId).Level >= node.LevelRequired;
            Ui.Show(Root, open || held > 0);
            slot.SetOn(held > 0);
            slot.SetBar(held / w.Cap);
            var left = game.WellSecondsLeft(w);
            if (!new Stamp().Add((long)held).Add(left.HasValue ? (long)(left.Value / 60) : -1).Changed(ref stamp)) return;
            slot.SetCount(held > 0 ? Format.Compact((long)held) : null);
            string amount = Format.Whole((long)held) + " / " + Format.Whole((long)w.Cap) + " " + w.Store;
            string lasts = held <= 0 ? "Empty" : left.HasValue ? (left.Value > 0 ? "Runs dry in " + Format.Duration(left.Value) : "Nothing is drinking it")
                : Format.Whole((long)held) + " actions left";
            HoverCard.Hint(Root, w.StoreName + ": " + amount + "\n" + Wells.Describe(w) + "\n" + lasts + "\nClick to open");
            if (layer == null || layer.parent == null) return;
            fill.Set(held / w.Cap);
            Ui.SetText(info, amount + "  ·  " + lasts);
        }
    }
}
