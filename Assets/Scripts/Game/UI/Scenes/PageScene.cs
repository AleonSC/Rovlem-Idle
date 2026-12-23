using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A page's "living light" backdrop (Settings.LivingBackdrops with <see cref="PageBackdrops"/>): the Reaper's shop (Tools/ArtGen
    /// living_crypt.py, one loop) and the Trading Post (living_market.py, a loop per time of day through
    /// <see cref="LivingLooks"/>), upright in portrait. The Trading Post's fills the page's back at 60%, not a skill's 20%: the
    /// page covers most of it. The Hall's is a room the page is furnished for: at full strength over the whole page, put
    /// where the page says (<see cref="Hang"/>), so its counter meets the card. With the setting off the page is plain and
    /// nothing loads; each of wide and tall loads the first time it shows.
    /// </summary>
    public sealed class PageScene
    {
        /// <summary>How much of the scene shows behind a page that covers it.</summary>
        const float Strength = 0.6f;

        /// <summary>One orientation's layer and loops.</summary>
        sealed class Side { public VisualElement El; public LivingLooks Looks; public BackdropFx Fx; public bool Tried; }

        readonly VisualElement page, layer;
        readonly string id;
        readonly bool byHour, room;
        readonly Side wide = new Side(), tall = new Side();
        Side shown, hung;
        Rect hungAt;

        /// <summary>Adds the (hidden) scene at the back of <paramref name="page"/>. byHour: it has a loop per time of day. room: it
        /// is the page's room, at full strength, placed by <see cref="Hang"/>.</summary>
        public PageScene(VisualElement page, string id, bool byHour, bool room = false)
        {
            this.page = page;
            this.id = id;
            this.byHour = byHour;
            this.room = room;
            layer = Ui.Div("page-scene");
            layer.EnableInClassList("room", room);
            layer.pickingMode = PickingMode.Ignore;
            Ui.Show(layer, false);
            page.Insert(0, layer);
        }

        /// <summary>The scene shows now (the setting is on and its art is there).</summary>
        public bool Lit { get { return shown != null; } }

        /// <summary>Per frame, from the page's Refresh. open: the page has its cards (not the "find it first" line).</summary>
        public void Tick(bool open, bool portrait)
        {
            Side side = null;
            if (open && Settings.LivingBackdrops && PageBackdrops.On)
            {
                side = portrait ? tall : wide;
                if (!side.Tried) Load(side, portrait ? "_portrait" : "");
                if (side.El == null) side = null; // no art
            }
            if (side != shown)
            {
                shown = side;
                Ui.Show(layer, side != null);
                if (wide.El != null) Ui.Show(wide.El, side == wide);
                if (tall.El != null) Ui.Show(tall.El, side == tall);
                page.EnableInClassList("page-living", side != null);
            }
            if (side == null) return;
            try
            {
                if (side.Looks != null) side.Looks.Tick(Time.unscaledDeltaTime);
                else side.Fx.Tick(Time.unscaledDeltaTime);
            }
            catch (Exception e) { UiRoot.Report(e); }
        }

        /// <summary>Per frame, for a room: where the whole scene goes, from the corner of the content area (the layer covers the page's
        /// margins too, .page-scene.room). Styles are only written when it moves.</summary>
        public void Hang(Rect to)
        {
            if (!room || shown == null || (hung == shown && to == hungAt)) return;
            hung = shown;
            hungAt = to;
            var st = shown.El.style;
            st.right = StyleKeyword.Auto;
            st.bottom = StyleKeyword.Auto;
            st.left = to.x;
            st.top = to.y;
            st.width = to.width;
            st.height = to.height;
        }

        void Load(Side side, string suffix)
        {
            side.Tried = true;
            var el = Ui.Div("living-look");
            el.pickingMode = PickingMode.Ignore;
            if (byHour)
            {
                side.Looks = LivingLooks.For(el, id, suffix);
                if (side.Looks == null) return;
                side.Looks.Strength = room ? 1f : Strength;
            }
            else
            {
                side.Fx = BackdropFx.For(el, id + "_living" + suffix);
                if (side.Fx == null) return;
                el.style.opacity = room ? 1f : Strength;
            }
            side.El = el;
            layer.Add(el);
        }
    }
}
