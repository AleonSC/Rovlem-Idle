using System;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Questing page's "living light" backdrop (Settings.LivingBackdrops; Tools/ArtGen living_questing.py): a guild
    /// hall as one 4 s loop (Art/BackdropFx "questing_living", tall "questing_living_portrait") behind the quest list and
    /// the picked quest, at 45% like the skills' redrawn rooms (.quest-backdrop). The page has no still scene, so with the setting off (the default)
    /// nothing shows and nothing loads (nor while a Background cosmetic is worn); it's built the first time the page shows with the setting on.
    /// </summary>
    public sealed partial class QuestsPanel
    {
        VisualElement questBody, livingWide, livingTall;
        BackdropFx livingFx, livingTallFx;
        bool livingBuilt;
        int livingShown = -1;

        void RefreshLiving()
        {
            bool on = Settings.LivingBackdrops && !BackgroundScene.Worn;
            if (on && !livingBuilt)
            {
                livingBuilt = true;
                livingWide = Layer(out livingFx, "questing_living");
                livingTall = Layer(out livingTallFx, "questing_living_portrait");
            }
            // 0 off, 1 wide, 2 tall
            int show = !on ? 0 : portrait && livingTallFx != null ? 2 : livingFx != null ? 1 : 0;
            if (show != livingShown)
            {
                livingShown = show;
                if (livingWide != null) Ui.Show(livingWide, show == 1);
                if (livingTall != null) Ui.Show(livingTall, show == 2);
            }
            if (show == 0) return;
            try
            {
                float dt = UnityEngine.Time.unscaledDeltaTime;
                if (show == 1) livingFx.Tick(dt);
                else livingTallFx.Tick(dt);
            }
            catch (Exception e) { UiRoot.Report(e); }
        }

        /// <summary>A backdrop layer at the back of the page's body, playing the loop; null (nothing added) without the art.</summary>
        VisualElement Layer(out BackdropFx fx, string key)
        {
            var layer = Ui.Div("quest-backdrop");
            layer.pickingMode = PickingMode.Ignore;
            fx = BackdropFx.For(layer, key);
            if (fx == null) return null;
            Ui.Show(layer, false);
            questBody.Insert(0, layer);
            return layer;
        }
    }
}
