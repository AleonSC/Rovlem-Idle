using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The scene behind the Combat page's list, as a skill page has (".node-backdrop" in skills.uss): the area picked on
    /// the route or the dungeon picked, cross-fading to the next one picked. The Slayer page has one too (the place its task is in). Settings.LivingBackdrops on: the area as a loop (Art/BackdropFx
    /// "combat_living_&lt;area&gt;", upright "..._portrait"; Tools/ArtGen art/living_combat.py); off: its still
    /// (Art/CombatBackdrops "&lt;area&gt;", "&lt;area&gt;_tall"). Settings.SkillBackdrops off or a Background cosmetic worn (PageBackdrops): no scene. Only what shows
    /// is loaded: the picked area, wide or tall. Display only.
    /// </summary>
    public sealed class CombatBackdrop
    {
        const float FadeSeconds = 0.9f;

        sealed class Layer
        {
            public VisualElement Wide, Tall;
            public BackdropFx Fx;
            public float Shown = -1f;
        }

        readonly VisualElement host;
        readonly float strength;
        readonly Layer[] layers = new Layer[2];
        int front;
        float fade = 1f, outFrom; // outFrom: how far the scene fading out had come in when it was left
        string area;
        bool portrait, living, on;
        bool built;

        /// <summary>Adds its layers to <paramref name="host"/>: call before the list is added, so they sit under it.
        /// <paramref name="strength"/>: how much of the scene shows (0.2 as SkillPanel's scenes).</summary>
        public CombatBackdrop(VisualElement host, float strength = 0.2f)
        {
            this.host = host;
            this.strength = strength;
            for (int i = 0; i < 2; i++)
            {
                var l = new Layer { Wide = Ui.Div("node-backdrop"), Tall = Ui.Div("node-backdrop-tall") };
                l.Wide.pickingMode = PickingMode.Ignore;
                l.Tall.pickingMode = PickingMode.Ignore;
                host.Add(l.Wide);
                host.Add(l.Tall);
                layers[i] = l;
            }
            host.AddToClassList("has-tall-backdrop");
        }

        public void SetPortrait(bool now) { portrait = now; built = false; }

        /// <summary>Per frame: shows <paramref name="picked"/>'s scene (null: none), fading over from the last one.</summary>
        public void Refresh(string picked, float dt)
        {
            bool show = PageBackdrops.On && picked != null;
            if (show != on)
            {
                on = show;
                host.EnableInClassList("themed", on);
                foreach (var l in layers) Ui.Show(l.Wide, on); // the tall ones go with "themed" (skills.uss)
                built = false;
            }
            if (!on) return;
            if (!built || living != Settings.LivingBackdrops) // first look, turned upright, or the setting changed: no fade
            {
                built = true;
                living = Settings.LivingBackdrops;
                area = picked;
                fade = 1f;
                Fill(layers[front], area);
                Fill(layers[1 - front], null);
            }
            else if (picked != area)
            {
                area = picked;
                outFrom = Smooth(fade);
                front = 1 - front;
                fade = 0f;
                Fill(layers[front], area);
            }
            if (fade < 1f)
            {
                fade = Math.Min(1f, fade + Math.Min(dt, 0.1f) / FadeSeconds);
                if (fade >= 1f) Fill(layers[1 - front], null);
            }
            float k = Smooth(fade);
            SetOpacity(layers[front], strength * k);
            SetOpacity(layers[1 - front], strength * outFrom * (1f - k));
            foreach (var l in layers) if (l.Fx != null) l.Fx.Tick(dt);
        }

        /// <summary>Puts an area's loop or still on a layer, on the element that shows (wide or tall); null empties it.</summary>
        void Fill(Layer l, string id)
        {
            l.Fx = null;
            l.Wide.Clear();
            l.Tall.Clear();
            l.Wide.style.backgroundImage = new StyleBackground(StyleKeyword.None);
            l.Tall.style.backgroundImage = new StyleBackground(StyleKeyword.None);
            if (id == null) return;
            var el = portrait ? l.Tall : l.Wide;
            if (living) l.Fx = BackdropFx.For(el, "combat_living_" + id + (portrait ? "_portrait" : ""));
            if (l.Fx != null) return;
            var still = Art.Load("CombatBackdrops", id + (portrait ? "_tall" : ""));
            if (still != null) el.style.backgroundImage = new StyleBackground(still);
        }

        static float Smooth(float t) { return t * t * (3f - 2f * t); }

        static void SetOpacity(Layer l, float a)
        {
            if (a == l.Shown) return;
            l.Shown = a;
            l.Wide.style.opacity = a;
            l.Tall.style.opacity = a;
        }
    }
}
