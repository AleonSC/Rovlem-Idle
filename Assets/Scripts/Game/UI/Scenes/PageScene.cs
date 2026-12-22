using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A page's "living light" backdrop (Settings.LivingBackdrops with <see cref="PageBackdrops"/>): the Reaper's Hall (Tools/ArtGen
    /// living_hall.py, one loop) and the Trading Post (living_market.py, a loop per time of day through
    /// <see cref="LivingLooks"/>), upright in portrait. It shows at 60%, not a skill's 20%: the cards cover most of these
    /// pages. The page's cards (<see cref="Frost"/>) show it blurred, like frosted glass, lined up with the scene. With the
    /// setting off the page is plain and nothing loads; each of wide and tall loads the first time it shows.
    /// </summary>
    public sealed class PageScene
    {
        /// <summary>How much of the scene shows, and of its blur in a card (as .node-blur's).</summary>
        const float Strength = 0.6f, CardStrength = 0.2f;
        static readonly string[] LookNames = { "night", "dawn", "day", "dusk" }; // DayLight.Night .. Dusk

        /// <summary>One orientation's layer and loops.</summary>
        sealed class Side { public VisualElement El; public LivingLooks Looks; public BackdropFx Fx; public bool Tried; }
        /// <summary>A card's blurs: the look the hour is in, and the next one fading in over it.</summary>
        sealed class Card { public VisualElement Host, Under, Over; public float L = float.NaN, T, W, H; }

        readonly VisualElement page, layer;
        readonly string id;
        readonly bool byHour;
        readonly Side wide = new Side(), tall = new Side();
        readonly List<Card> cards = new List<Card>();
        Side shown;
        int blurA = -1, blurB = -1;
        float blurT = -1f;

        /// <summary>Adds the (hidden) scene at the back of <paramref name="page"/>. byHour: it has a loop per time of day.</summary>
        public PageScene(VisualElement page, string id, bool byHour)
        {
            this.page = page;
            this.id = id;
            this.byHour = byHour;
            layer = Ui.Div("page-scene");
            layer.pickingMode = PickingMode.Ignore;
            Ui.Show(layer, false);
            page.Insert(0, layer);
        }

        /// <summary>A card that covers the scene: shows it blurred. The card must keep its children (don't Clear it).</summary>
        public void Frost(VisualElement card)
        {
            card.AddToClassList("page-frosted");
            var c = new Card { Host = card, Under = Ui.Div("page-frost"), Over = Ui.Div("page-frost") };
            c.Under.pickingMode = c.Over.pickingMode = PickingMode.Ignore;
            card.Insert(0, c.Under);
            card.Insert(1, c.Over);
            cards.Add(c);
        }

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
                blurA = -1;
            }
            if (side == null) return;
            try
            {
                if (side.Looks != null) side.Looks.Tick(Time.unscaledDeltaTime);
                else side.Fx.Tick(Time.unscaledDeltaTime);
            }
            catch (Exception e) { UiRoot.Report(e); }
            LightCards(side);
            PlaceCards();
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
                side.Looks.Strength = Strength;
            }
            else
            {
                side.Fx = BackdropFx.For(el, id + "_living" + suffix);
                if (side.Fx == null) return;
                el.style.opacity = Strength;
            }
            side.El = el;
            layer.Add(el);
        }

        /// <summary>The cards' blurs follow the scene's looks.</summary>
        void LightCards(Side side)
        {
            int a = 0, b = 0;
            float t = 0f;
            if (side.Looks != null) side.Looks.Shown(out a, out b, out t);
            if (a != blurA || b != blurB)
            {
                blurA = a; blurB = b;
                blurT = -1f;
                var under = Blur(side, a);
                var over = b != a ? Blur(side, b) : null;
                foreach (var c in cards)
                {
                    c.Under.style.backgroundImage = new StyleBackground(under);
                    if (over != null) c.Over.style.backgroundImage = new StyleBackground(over);
                }
            }
            if (t == blurT) return;
            blurT = t;
            float u, o;
            LivingLooks.Mix(CardStrength, t, out u, out o);
            foreach (var c in cards)
            {
                c.Under.style.opacity = u;
                c.Over.style.opacity = o;
            }
        }

        Texture2D Blur(Side side, int look)
        {
            return Art.Load("LivingBackdrops", id + (byHour ? "_" + LookNames[look] : "") + (side == tall ? "_tall" : "") + "_blur");
        }

        /// <summary>Puts each card's blurs exactly over the scene's rectangle, in the card's own coordinates (so scrolling is
        /// followed); the card clips them. Styles are only written when they change (as SkillPanel.PlaceBlurs).</summary>
        void PlaceCards()
        {
            var bb = layer.worldBound;
            if (float.IsNaN(bb.width) || bb.width <= 0) return;
            var min = new Vector2(bb.xMin, bb.yMin);
            var max = new Vector2(bb.xMax, bb.yMax);
            foreach (var c in cards)
            {
                Vector2 a = c.Host.WorldToLocal(min), z = c.Host.WorldToLocal(max);
                float l = a.x - c.Host.resolvedStyle.borderLeftWidth, t = a.y - c.Host.resolvedStyle.borderTopWidth;
                float w = z.x - a.x, h = z.y - a.y;
                if (float.IsNaN(l) || float.IsNaN(t)) continue;
                if (Math.Abs(l - c.L) < 0.25f && Math.Abs(t - c.T) < 0.25f && Math.Abs(w - c.W) < 0.25f && Math.Abs(h - c.H) < 0.25f) continue;
                c.L = l; c.T = t; c.W = w; c.H = h;
                Place(c.Under, l, t, w, h);
                Place(c.Over, l, t, w, h);
            }
        }

        static void Place(VisualElement e, float l, float t, float w, float h)
        {
            e.style.left = l; e.style.top = t; e.style.width = w; e.style.height = h;
        }
    }
}
