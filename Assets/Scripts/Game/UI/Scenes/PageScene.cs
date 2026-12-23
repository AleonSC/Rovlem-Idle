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
    /// pages. Cards given to <see cref="Frost"/> (the Hall's) show it blurred, like frosted glass, lined up with the scene. With the
    /// setting off the page is plain and nothing loads; each of wide and tall loads the first time it shows.
    /// </summary>
    public sealed class PageScene
    {
        /// <summary>How much of the scene shows, and of its blur in a card (as .node-blur's).</summary>
        const float Strength = 0.6f, CardStrength = 0.2f;

        /// <summary>One orientation's layer and loops.</summary>
        sealed class Side { public VisualElement El; public LivingLooks Looks; public BackdropFx Fx; public bool Tried; }
        /// <summary>A frosted card and its blur.</summary>
        sealed class Card { public VisualElement Host, Blur; public float L = float.NaN, T, W, H; }

        readonly VisualElement page, layer;
        readonly string id;
        readonly bool byHour;
        readonly Side wide = new Side(), tall = new Side();
        readonly List<Card> cards = new List<Card>();
        Side shown;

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

        /// <summary>A card that covers the scene: shows it blurred ("&lt;id&gt;_blur", "&lt;id&gt;_tall_blur"; a scene with a loop per time of
        /// day has none). The card must keep its children (don't Clear it).</summary>
        public void Frost(VisualElement card)
        {
            card.AddToClassList("page-frosted");
            var c = new Card { Host = card, Blur = Ui.Div("page-frost") };
            c.Blur.pickingMode = PickingMode.Ignore;
            c.Blur.style.opacity = CardStrength;
            card.Insert(0, c.Blur);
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
                if (side != null)
                    foreach (var c in cards) c.Blur.style.backgroundImage = new StyleBackground(Art.Load("LivingBackdrops", id + (side == tall ? "_tall" : "") + "_blur"));
            }
            if (side == null) return;
            try
            {
                if (side.Looks != null) side.Looks.Tick(Time.unscaledDeltaTime);
                else side.Fx.Tick(Time.unscaledDeltaTime);
            }
            catch (Exception e) { UiRoot.Report(e); }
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

        /// <summary>Puts each card's blur exactly over the scene's rectangle, in the card's own coordinates (so scrolling is
        /// followed); the card clips it. Styles are only written when they change (as SkillPanel.PlaceBlurs).</summary>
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
                c.Blur.style.left = l; c.Blur.style.top = t; c.Blur.style.width = w; c.Blur.style.height = h;
            }
        }
    }
}
