using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>Fishing: tap the water behind the node cards for bubbles (Scenes/TapBubbles.cs).</summary>
    public sealed partial class SkillPanel
    {
        TapBubbles bubbles;

        /// <summary>From BuildNodeArea, before the node list goes in: the bubble layer, over the scene and under the cards.</summary>
        void BuildBubbles()
        {
            if (swimmers == null) return; // Fishing's water only
            var layer = Ui.Div("tap-bubbles");
            layer.pickingMode = PickingMode.Ignore;
            nodeArea.Add(layer);
            bubbles = new TapBubbles(nodeArea, layer, IsWater);
        }

        /// <summary>A tap on this element lands on the water: the scene shows and nothing between it and the node area is
        /// a card, a group header or something to click.</summary>
        bool IsWater(VisualElement el)
        {
            if (backdropShown != 1) return false;
            for (; el != null && el != nodeArea; el = el.parent)
                if (el is Button || el.ClassListContains("node-card") || el.ClassListContains("node-group-head")
                    || el.ClassListContains("clickable") || el.ClassListContains("card"))
                    return false;
            return el == nodeArea;
        }
    }
}
