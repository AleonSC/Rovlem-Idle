using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A page's room in living light (Settings.LivingBackdrops with <see cref="PageBackdrops"/>; Tools/ArtGen living_rooms.py): the
    /// Bank's vault and the Shop's general store, "&lt;id&gt;_living_&lt;look&gt;" and its upright "..._portrait" set,
    /// played by <see cref="LivingLooks"/> on a layer at the back of the page. While it shows, the page's root has the
    /// class "&lt;id&gt;-living" (looks in Styles/rooms.uss) and a strip left free at its foot, where the scene has its
    /// gold or its counter. Each set is made the first time it shows, so with the setting off (the default) none of its
    /// textures load and the page is plain.
    /// </summary>
    public sealed class RoomBackdrop
    {
        /// <summary>The layer ends this far above the page's bottom (rooms.uss .room-layer).</summary>
        const float LayerBottom = 14f;
        /// <summary>The most of the page's height the free strip takes (short phones).</summary>
        const float FootMost = 0.17f;

        /// <summary>One set of loops: the wide scene, or portrait's.</summary>
        sealed class Side
        {
            public VisualElement Host;
            public string Suffix;
            /// <summary>The scene's size, and its strip to leave free at the foot, scene px (living_rooms.py).</summary>
            public float W, H, Foot;
            public LivingLooks Looks;
            public bool Tried;
        }

        readonly VisualElement root, layer;
        readonly string id;
        readonly Side wide, tall;
        bool on;
        float foot = -1f;

        /// <summary><paramref name="footWide"/>, <paramref name="footTall"/>: the strip kept free, scene px.</summary>
        public RoomBackdrop(VisualElement root, string id, float footWide, float footTall)
        {
            this.root = root;
            this.id = id;
            layer = Ui.Div("room-layer");
            layer.pickingMode = PickingMode.Ignore;
            wide = MakeSide("", 540f, 290f, footWide);
            tall = MakeSide("_portrait", 160f, 264f, footTall);
            Ui.Show(layer, false);
            root.Insert(0, layer); // at the back
        }

        Side MakeSide(string suffix, float w, float h, float foot)
        {
            var s = new Side { Host = Ui.Div("living-look"), Suffix = suffix, W = w, H = h, Foot = foot };
            s.Host.pickingMode = PickingMode.Ignore;
            layer.Add(s.Host);
            return s;
        }

        /// <summary>Per frame while the page shows: shows and plays the room while its settings are on.</summary>
        public void Tick(bool portrait)
        {
            bool want = Settings.LivingBackdrops && PageBackdrops.On;
            var side = portrait ? tall : wide;
            if (want && !side.Tried) { side.Tried = true; side.Looks = LivingLooks.For(side.Host, id, side.Suffix); }
            want = want && side.Looks != null;
            if (want != on)
            {
                on = want;
                Ui.Show(layer, on);
                root.EnableInClassList(id + "-living", on);
                if (!on) { foot = -1f; root.style.paddingBottom = StyleKeyword.Null; }
            }
            if (!on) return;
            Ui.Show(wide.Host, !portrait);
            Ui.Show(tall.Host, portrait);
            try { side.Looks.Tick(Time.unscaledDeltaTime); }
            catch (Exception e) { UiRoot.Report(e); }
            KeepFoot(side);
        }

        /// <summary>Pads the page's foot by the scene's free strip as it is drawn now; restyled only on a change.</summary>
        void KeepFoot(Side side)
        {
            float s, ox, oy;
            if (!SceneKit.Fit(side.Host, side.W, side.H, out s, out ox, out oy)) return;
            float f = Mathf.Round(LayerBottom + Mathf.Min(side.Foot * s, side.Host.resolvedStyle.height * FootMost));
            if (f == foot) return;
            foot = f;
            root.style.paddingBottom = f;
        }
    }
}
