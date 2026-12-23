using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A page's room in living light (Settings.LivingBackdrops with <see cref="PageBackdrops"/>; Tools/ArtGen living_rooms.py): the
    /// Bank's vault and the Shop's general store, "&lt;id&gt;_living_&lt;look&gt;" and its upright "..._portrait" set,
    /// played by <see cref="LivingLooks"/> on a layer at the back of the page. While it shows, the page's root has the
    /// class "&lt;id&gt;-living" (looks in Styles/rooms.uss and shop.uss). Each set is made the first time it shows, so with
    /// the setting off (the default) none of its textures load and the page is plain.
    /// The vault leaves a strip free at the page's foot, where its gold lies. The store hangs from the page's top right
    /// corner instead, so its counter is always under the shop's card; <see cref="At"/> says where a spot of it lands.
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
        Side wide, tall;
        bool on, upright;
        float foot = -1f;
        /// <summary>The wide scene hangs from the page's top right corner, up to this much of its right end cut off (scene
        /// px). Negative: it covers the page, centred and standing on its foot.</summary>
        float cutRight = -1f;
        float hungW = -1f, hungH = -1f;

        /// <summary>The Bank's.</summary>
        public static RoomBackdrop Vault(VisualElement root)
        {
            var r = new RoomBackdrop(root, "bank");
            r.wide = r.MakeSide("", 540f, 290f, 48f);
            r.tall = r.MakeSide("_portrait", 160f, 264f, 36f);
            return r;
        }

        /// <summary>The Shop's.</summary>
        public static RoomBackdrop Store(VisualElement root)
        {
            var r = new RoomBackdrop(root, "shop");
            r.wide = r.MakeSide("", 540f, 290f, 0f);
            r.tall = r.MakeSide("_portrait", 160f, 287f, 0f);
            r.cutRight = 30f;
            return r;
        }

        RoomBackdrop(VisualElement root, string id)
        {
            this.root = root;
            this.id = id;
            layer = Ui.Div("room-layer");
            layer.pickingMode = PickingMode.Ignore;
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

        /// <summary>The room is on show.</summary>
        public bool On { get { return on; } }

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
            upright = portrait;
            Ui.Show(wide.Host, !portrait);
            Ui.Show(tall.Host, portrait);
            if (cutRight >= 0 && !portrait) Hang();
            try { side.Looks.Tick(Time.unscaledDeltaTime); }
            catch (Exception e) { UiRoot.Report(e); }
            if (side.Foot > 0) KeepFoot(side);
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

        /// <summary>Sizes the wide scene's box to the scene itself: it fills the layer from the top right corner, so what
        /// doesn't fit is cut off at the left and the bottom.</summary>
        void Hang()
        {
            float w = layer.resolvedStyle.width, h = layer.resolvedStyle.height;
            if (float.IsNaN(w) || float.IsNaN(h) || w <= 0 || h <= 0 || (w == hungW && h == hungH)) return;
            hungW = w;
            hungH = h;
            float s = Mathf.Max(w / wide.W, h / wide.H), cut = Mathf.Min(cutRight, wide.W - w / s);
            var st = wide.Host.style;
            st.left = w - (wide.W - cut) * s;
            st.top = 0f;
            st.right = StyleKeyword.Auto;
            st.bottom = StyleKeyword.Auto;
            st.width = wide.W * s;
            st.height = wide.H * s;
        }

        /// <summary>Where scene px (<paramref name="x"/>, <paramref name="y"/>) shows on the page, and the scene's scale. False while the
        /// room is off or not laid out yet.</summary>
        public bool At(float x, float y, out Vector2 at, out float scale)
        {
            at = Vector2.zero;
            scale = 0f;
            var side = upright ? tall : wide;
            float ox, oy;
            if (!on || !SceneKit.Fit(side.Host, side.W, side.H, out scale, out ox, out oy)) return false;
            at = new Vector2(layer.layout.x + side.Host.layout.x + ox + x * scale, layer.layout.y + side.Host.layout.y + oy + y * scale);
            return !float.IsNaN(at.x) && !float.IsNaN(at.y);
        }
    }
}
