using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    // The merchant at his counter, where the Shop's keeper stands (mockups/trading-post-clerk; art: Tools/ArtGen living_booth.py): top right
    // in a booth of his own under the same awning, the picked good on the counter beside him, the deal card as the counter's front.
    // Upright phones: he stands between the stall and the card, if the page is high enough. He is part of the stall, not a scene
    // behind it, so he moves without Living light too (Reduce motion holds him still).
    public sealed partial class TradingPostPanel
    {
        /// <summary>One shape of the booth ("" wide, "_slim", "_portrait"): a loop per time of day, loaded the first time it shows.</summary>
        sealed class BoothScene { public VisualElement Host; public string Suffix; public LivingLooks Looks; public bool Tried; }

        /// <summary>A phone's page needs to be this high for the merchant: with less, the stall and the card take it all.</summary>
        const float MannedHeight = 715f;
        static readonly string[] FrontLooks = { "night", "dawn", "day", "dusk" }; // DayLight's

        BoothScene wideBooth, slimBooth, tallBooth, shownBooth;
        VisualElement boothDye, stand, standShadow, standIcon, front, frontNext;
        int frontA = -1, frontB = -1;

        /// <summary>The booth and, under it, the counter's front with the deal card on it.</summary>
        VisualElement BuildBooth(VisualElement card)
        {
            var side = Ui.Div("trade-side");
            var booth = Ui.Div("trade-booth");
            wideBooth = MakeScene(booth, "", "wide");
            slimBooth = MakeScene(booth, "_slim", "narrow");
            tallBooth = MakeScene(booth, "_portrait", "tall");
            stand = Scenery(booth, "trade-stand");
            Scenery(stand, "trade-stand-glow");
            standShadow = Art.Slot(0, "trade-stand-icon", "shadow");
            standIcon = Art.Slot(0, "trade-stand-icon");
            standShadow.pickingMode = standIcon.pickingMode = PickingMode.Ignore;
            stand.Add(standShadow);
            stand.Add(standIcon);
            Scenery(booth, "trade-post", "left");
            Scenery(booth, "trade-post", "right");
            var awning = Scenery(booth, "trade-booth-awning");
            boothDye = Scenery(awning, "trade-awning-dye");
            Scenery(awning, "trade-awning-cloth");
            Scenery(booth, "trade-beam");
            side.Add(booth);

            var foot = Ui.Div("trade-side-foot");
            front = Scenery(foot, "trade-front");
            frontNext = Scenery(foot, "trade-front");
            Scenery(foot, "trade-front-lip");
            foot.Add(card);
            side.Add(foot);
            return side;
        }

        static BoothScene MakeScene(VisualElement booth, string suffix, string shape)
        {
            var s = new BoothScene { Host = Scenery(booth, "trade-booth-scene", shape), Suffix = suffix };
            Ui.Show(s.Host, false);
            return s;
        }

        /// <summary>Per frame: plays the booth in the page's shape, once the page has been laid out.</summary>
        void RefreshBooth()
        {
            if (!fitted || portrait && !manned) return;
            var s = portrait ? tallBooth : slim ? slimBooth : wideBooth;
            if (s != shownBooth)
            {
                if (shownBooth != null) Ui.Show(shownBooth.Host, false);
                Ui.Show(s.Host, true);
                shownBooth = s;
            }
            if (!s.Tried) { s.Tried = true; s.Looks = LivingLooks.For(s.Host, "trading_booth", s.Suffix); }
            if (s.Looks == null) return;
            try { s.Looks.Tick(Settings.ReduceMotion ? 0f : Time.unscaledDeltaTime); }
            catch (Exception e) { UiRoot.Report(e); }
        }

        /// <summary>The picked good, on the counter.</summary>
        void ShowStand(Texture2D tex)
        {
            Ui.Show(stand, tex != null);
            if (tex == null) return;
            Art.Set(standShadow, tex);
            Art.Set(standIcon, tex);
        }

        /// <summary>The counter's front in the hour's light: look a, and b fading in over it by t (<see cref="LightLanterns"/>).</summary>
        void LightFront(int a, int b, float t)
        {
            if (a != frontA) { frontA = a; front.style.backgroundImage = FrontArt(a); }
            if (b != frontB) { frontB = b; frontNext.style.backgroundImage = FrontArt(b); }
            frontNext.style.opacity = a == b ? 0f : t;
        }

        static StyleBackground FrontArt(int look) { return new StyleBackground(Art.Load("Ui", "stall_front_" + FrontLooks[look])); }
    }
}
