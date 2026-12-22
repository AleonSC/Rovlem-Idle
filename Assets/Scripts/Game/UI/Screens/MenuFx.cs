using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The title screen's quiet motion (<see cref="ProfileScreen"/> owns the elements, this moves them every frame):
    /// <list type="bullet">
    /// <item>Intro: the wordmark's glyphs drop in one by one, then the slots rise in turn. Waits for the launch splash.</item>
    /// <item>Wordmark glint: a pale wave runs along the glyphs every <see cref="GlintEvery"/> seconds.</item>
    /// <item>Backdrop drift: a still scene or the wall pans a few px back and forth. A living place (<see cref="Living"/>) moves by
    /// itself and stays on its pixel grid.</item>
    /// <item>Motes (Settings.SceneParticles): specks of light, fireflies or sparks (<see cref="MoteLook"/>) float up through the scene.</item>
    /// <item>Light rays from the top right breathe in and out (a living place has its own, from the sun).</item>
    /// <item>Continue shine: a streak crosses the ribbon now and then. Portrait bob: the hero sprite bobs one art pixel.</item>
    /// <item>Switch (another adventurer picked): the old adventurer steps out to the right, then the old scene fades out over the new one, which settles from a slight
    /// zoom; a gold frame grows from the picked row to the new card (with a flash), the other rows slide to their places
    /// and the card fades in over it; the adventurer drops in, lands with a squash and a puff of gold
    /// dust; the level tag pops; Continue shines once.</item>
    /// <item>Empty slots: the "+" diamond pulses (a class flip; the fade is a USS transition).</item>
    /// <item>Leave: on Continue / Begin the column slides away and the scene pushes in on the adventurer while the keep
    /// doors close (<see cref="Transitions"/>).</item>
    /// </list>
    /// Purely visual. The look (sizes, colours, where the layers sit, portrait) is in profile.uss and portrait.uss.
    /// </summary>
    public sealed class MenuFx
    {
        const int Glyphs = Wordmark.Glyphs;
        const float GlintEvery = 7f, GlintStep = 0.08f, GlintLength = 0.56f, GlintMax = 0.55f;
        const float DriftPixels = 28f, DriftSeconds = 40f, DriftScale = 1.04f;
        const int MoteCount = 24;
        const float MoteSway = 40f;
        const float RaySeconds = 8f;
        const float ShineEvery = 5f, ShineLength = 1.5f;
        const float PulseSeconds = 1.6f;
        const float PushScale = 0.08f, PushSeconds = 0.8f, ColumnOut = 0.35f, ColumnSlide = 24f;
        const float IntroLength = 1.6f;
        // Switch timings (seconds from the click), as in the approved "Step in" mockup.
        const float SwitchLength = 1.4f, OldFade = 0.5f, SettleZoom = 0.04f, SettleSeconds = 1.4f;
        const float GrowSeconds = 0.35f, CardIn = 0.2f, CardInSeconds = 0.2f, GhostOut = 0.1f, FlashMax = 0.22f;
        const float StepOut = 0.2f, StepOutDistance = 70f, DropDelay = StepOut, DropSeconds = 0.6f, DropHeight = 56f, DropLand = 0.55f;
        const float TagDelay = 0.35f, TagSeconds = 0.3f, SwitchShine = 0.5f, SwitchShineLength = 0.7f;
        const float DustDelay = DropDelay + DropSeconds * DropLand, DustSeconds = 0.5f, DustRise = 34f;
        static readonly float[] DustStart = { -35f, 0f, 35f }, DustSpread = { -40f, 4f, 44f };

        readonly VisualElement column, stage;
        readonly VisualElement[] backdrops;
        readonly VisualElement[] glyphs, glints;
        readonly VisualElement slots, motesLayer, rays;
        readonly List<VisualElement> motes = new List<VisualElement>();
        readonly Func<bool> splashCovering;

        // Rebuilt with the slots (ProfileScreen.Rebuild): the hero sprite, the Continue streak and the empty diamonds.
        VisualElement heroSprite, shine, shineButton;
        readonly List<VisualElement> diamonds = new List<VisualElement>();

        // The switch: the hero card, its level tag and its flash; the old scene layer; the landing dust.
        VisualElement card, flash, oldScene;
        // The grow: a gold frame (ghost) from the picked row's old place to the card's, and the other slots sliding from
        // where they were (FLIP: measured when the rebuilt list is laid out, before it is drawn).
        VisualElement ghost;
        Rect growFrom;
        bool measured;
        Dictionary<string, Rect> before;
        string pickedName;
        readonly List<VisualElement> shifted = new List<VisualElement>();
        readonly List<float> shiftFrom = new List<float>();
        readonly EventCallback<GeometryChangedEvent> measure;
        Label levelTag;
        readonly VisualElement[] dust = new VisualElement[3];
        float switchT = -1; // -1 = not switching
        Func<VisualElement> swapHero; // puts the new adventurer on the stage once the old one has stepped out; returns the old scene's layer

        float time;
        float introT = -1;   // -1 = done
        bool introWaiting;   // shown under the splash: hold the first frame until it starts to fade
        float leaveT = -1;   // -1 = not leaving
        bool pulseOn;
        string moteLook;

        /// <summary>The scene is a living place: no drift, no rays of ours, bigger motes.</summary>
        public bool Living;

        /// <summary>What floats about ("menu-motes" classes, <see cref="MenuScene.Motes"/>).</summary>
        public string MoteLook
        {
            set
            {
                if (value == moteLook) return;
                if (moteLook != null) motesLayer.RemoveFromClassList(moteLook);
                motesLayer.AddToClassList(moteLook = value);
            }
        }

        /// <param name="splashCovering">True while the launch splash still hides the screen.</param>
        public MenuFx(VisualElement column, VisualElement stage, VisualElement[] backdrops,
            Wordmark brand, VisualElement slots, Func<bool> splashCovering)
        {
            this.column = column;
            this.stage = stage;
            this.backdrops = backdrops;
            this.slots = slots;
            this.splashCovering = splashCovering;
            measure = e => Measure();
            foreach (var b in backdrops) Motion.Dynamic(b);
            Motion.Dynamic(stage);
            Motion.Dynamic(column);

            glyphs = brand.Letters;
            glints = brand.Glints;

            // Light rays: a tilted layer of soft bars from the top right, under the column and the adventurer.
            rays = Ui.Div("menu-rays");
            rays.pickingMode = PickingMode.Ignore;
            for (int i = 0; i < 4; i++) rays.Add(Ui.Div("menu-ray", "menu-ray-" + i));

            for (int i = 0; i < dust.Length; i++)
            {
                dust[i] = Motion.Dynamic(Ui.Div("hero-dust"));
                dust[i].pickingMode = PickingMode.Ignore;
                stage.Add(dust[i]);
            }

            motesLayer = Ui.Div("menu-motes");
            motesLayer.pickingMode = PickingMode.Ignore;
            for (int i = 0; i < MoteCount; i++)
            {
                var m = Motion.Dynamic(Ui.Div("menu-mote", "mote-" + (i % 3)));
                motesLayer.Add(m);
                motes.Add(m);
            }
        }

        /// <summary>The ray layer: ProfileScreen puts it over the backdrop, under the adventurer.</summary>
        public VisualElement Rays { get { return rays; } }

        /// <summary>The mote layer: over the backdrop, under the scrim, the adventurer and the column.</summary>
        public VisualElement Motes { get { return motesLayer; } }

        /// <summary>Screen shown: play the intro (after the splash, if it's up) and undo a leave.</summary>
        public void Show()
        {
            leaveT = -1;
            column.style.opacity = 1f;
            column.style.translate = StyleKeyword.Null;
            introT = 0;
            introWaiting = true;
            ApplyIntro(0);
        }

        /// <summary>The previous scene is still fading out.</summary>
        public bool OldFading { get { return oldScene != null; } }

        /// <summary>The slots were rebuilt: pick up the new hero card's parts.</summary>
        public void Bind(VisualElement heroSprite, Button continueButton, VisualElement heroCard, Label tag)
        {
            EndSwitch(false); // a rebuild puts its own adventurer on the stage, or a new switch follows
            card = heroCard != null ? Motion.Dynamic(heroCard) : null;
            levelTag = tag != null ? Motion.Dynamic(tag) : null;
            this.heroSprite = heroSprite != null ? Motion.Dynamic(heroSprite) : null;
            shineButton = continueButton;
            shine = null;
            if (continueButton != null)
            {
                shine = Motion.Dynamic(Ui.Div("ribbon-shine"));
                shine.pickingMode = PickingMode.Ignore;
                continueButton.Add(shine);
            }
            diamonds.Clear();
            if (introT >= 0) ApplyIntro(introT); // rows built mid-intro start where the others are
        }

        /// <summary>
        /// Another adventurer was picked (after the slots were rebuilt for them): play the switch. <paramref name="swap"/>
        /// puts the new adventurer and scene up and returns the previous scene's layer (on top, to fade out) or null; it runs
        /// once the old one has stepped out (at once during the intro or a leave, which skip the switch).
        /// <paramref name="slotsBefore"/>: each slot's place (by element name) before the rebuild; <paramref name="picked"/>: the
        /// name of the row that was clicked.
        /// </summary>
        public void Switch(Func<VisualElement> swap, Dictionary<string, Rect> slotsBefore, string picked)
        {
            swapHero = swap;
            if (introT >= 0 || leaveT >= 0) { RunSwap(); DropOld(); return; }
            switchT = 0;
            before = slotsBefore;
            pickedName = picked;
            measured = false;
            if (card != null)
            {
                card.style.opacity = 0f; // hidden until the frame has grown
                card.RegisterCallback(measure);
            }
            SwitchTick(0);
        }

        /// <summary>The rebuilt list was laid out: start the frame at the picked row and every slot where it was.</summary>
        void Measure()
        {
            if (card != null) card.UnregisterCallback(measure);
            if (switchT < 0 || before == null || measured) return;
            measured = true;
            foreach (var c in slots.Children())
            {
                Rect r;
                if (c == card || string.IsNullOrEmpty(c.name) || !before.TryGetValue(c.name, out r) || r.y == c.layout.y) continue;
                shifted.Add(Motion.Dynamic(c));
                shiftFrom.Add(r.y - c.layout.y);
            }
            if (before.TryGetValue(pickedName, out growFrom))
            {
                ghost = Motion.Dynamic(Banner.Card("slot", "slot-hero", "slot-ghost"));
                ghost.pickingMode = PickingMode.Ignore;
                flash = Ui.Div("slot-flash");
                flash.pickingMode = PickingMode.Ignore;
                ghost.Add(flash);
                slots.Insert(0, ghost); // absolute, under the slots
            }
            before = null;
            SwitchTick(0); // place everything before this frame is drawn
        }

        /// <summary>An empty slot's "+" diamond, to pulse.</summary>
        public void AddDiamond(VisualElement d) { diamonds.Add(d); d.EnableInClassList("pulse", pulseOn); }

        /// <summary>Continue / Begin: slide the column away and push in on the scene.</summary>
        public void Leave() { EndSwitch(true); if (leaveT < 0) leaveT = 0; }

        /// <summary>The load failed and the doors opened on this screen again: put it back.</summary>
        public void Return()
        {
            leaveT = -1;
            column.style.opacity = 1f;
            column.style.translate = StyleKeyword.Null;
        }

        public void Tick(float dt)
        {
            time += dt;
            Intro(dt);
            Glint();
            Drift();
            TickMotes();
            float breathe = 0.5f - 0.5f * Mathf.Cos(time * 2f * Mathf.PI / RaySeconds);
            rays.style.opacity = 0.35f + 0.45f * breathe;
            SwitchTick(dt);
            Shine();
            if (heroSprite != null)
            {
                float px = Mathf.Max(1f, Mathf.Round(heroSprite.resolvedStyle.width / 32f)); // one art pixel
                heroSprite.style.translate = new Translate(0, ((int)(time / 1f)) % 2 == 1 ? -px : 0);
            }
            bool on = ((int)(time / PulseSeconds)) % 2 == 0;
            if (on != pulseOn)
            {
                pulseOn = on;
                foreach (var d in diamonds) d.EnableInClassList("pulse", on);
            }
            LeaveTick(dt);
        }

        void Intro(float dt)
        {
            if (introT < 0) return;
            if (introWaiting)
            {
                if (splashCovering()) return;
                introWaiting = false;
            }
            introT += dt;
            ApplyIntro(introT);
            if (introT < IntroLength) return;
            introT = -1;
            foreach (var g in glyphs) { g.style.opacity = 1f; g.style.translate = StyleKeyword.Null; }
            foreach (var s in slots.Children()) { s.style.opacity = 1f; s.style.translate = StyleKeyword.Null; }
        }

        void ApplyIntro(float t)
        {
            for (int i = 0; i < Glyphs; i++)
            {
                float k = Mathf.Clamp01((t - 0.1f - 0.06f * i) / 0.45f);
                glyphs[i].style.opacity = Mathf.Clamp01(k * 1.6f);
                glyphs[i].style.translate = new Translate(0, (1 - Motion.BackOut(k)) * -28f);
            }
            int n = 0;
            foreach (var s in slots.Children())
            {
                float k = Mathf.Clamp01((t - 0.45f - 0.1f * n++) / 0.4f);
                s.style.opacity = k;
                s.style.translate = new Translate(0, (1 - Motion.EaseOut(k)) * 14f);
            }
        }

        void Glint()
        {
            // The first wave waits for the intro; after that every GlintEvery seconds.
            float c = introT >= 0 ? -1 : (time % GlintEvery);
            for (int i = 0; i < Glyphs; i++)
            {
                float u = c < 0 ? -1 : (c - GlintStep * i) / GlintLength;
                glints[i].style.opacity = u > 0 && u < 1 ? GlintMax * Mathf.Sin(u * Mathf.PI) : 0f;
            }
        }

        float Push { get { return leaveT < 0 ? 0 : Motion.EaseOut(Mathf.Clamp01(leaveT / PushSeconds)) * PushScale; } }

        void Drift()
        {
            float wave = Settings.ReduceMotion ? 0f : -Mathf.Cos(time * Mathf.PI / DriftSeconds);
            float s = (Living ? 1f : DriftScale) + Push + Settle;
            foreach (var b in backdrops)
            {
                // Never past the overscan the scale gives (a narrow portrait screen has only a few px each side).
                float w = b.resolvedStyle.width;
                float room = float.IsNaN(w) || Living ? 0 : Mathf.Max(0, w * (DriftScale - 1) * 0.5f - 1);
                b.style.translate = new Translate(wave * Mathf.Min(DriftPixels, room), 0);
                b.style.scale = new Scale(new Vector2(s, s));
            }
        }

        void TickMotes()
        {
            bool show = Settings.SceneParticles;
            Ui.Show(motesLayer, show);
            if (!show) return;
            float w = motesLayer.resolvedStyle.width, h = motesLayer.resolvedStyle.height;
            if (float.IsNaN(w) || float.IsNaN(h) || w <= 0 || h <= 0) return;
            float px = Mathf.Max(1f, motes[0].resolvedStyle.width); // they step by their own size, like everything on the scene's grid
            for (int i = 0; i < motes.Count; i++)
            {
                float a = Spread(i, 0.618f), b = Spread(i, 0.377f), seconds = 7f + 5f * Spread(i, 0.73f), p = (time / seconds + b) % 1f;
                motes[i].style.opacity = Mathf.Max(0f, Mathf.Sin(p * Mathf.PI) * (0.55f + 0.45f * Mathf.Sin(time * 2f + i * 2f)));
                float x = a * w + MoteSway * Mathf.Sin(time * 0.6f + i), y = h * (1f - p);
                Motion.Move(motes[i], Mathf.Round(x / px) * px, Mathf.Round(y / px) * px);
            }
        }

        /// <summary>0..1, evenly spread over the motes (steps of an irrational share).</summary>
        static float Spread(int i, float step) { return (i * step + 0.13f) % 1f; }

        void Shine()
        {
            if (shine == null || shineButton == null) return;
            float w = shineButton.resolvedStyle.width;
            if (float.IsNaN(w) || w <= 0) return;
            float c = time % ShineEvery, start = ShineEvery - ShineLength;
            float k = c < start ? 0 : Motion.EaseInOut((c - start) / ShineLength);
            float u = switchT < 0 ? -1 : (switchT - SwitchShine) / SwitchShineLength;
            if (u >= 0 && u < 1) k = Motion.EaseInOut(u); // one sweep as the new card arrives
            Motion.Move(shine, -60f + (w + 100f) * k, 0);
        }

        /// <summary>The new scene's settle: a slight zoom easing back to the drift's scale.</summary>
        float Settle { get { return switchT < 0 ? 0 : SettleZoom * (1 - Motion.EaseOut(Mathf.Clamp01(switchT / SettleSeconds))); } }

        void SwitchTick(float dt)
        {
            if (switchT < 0) return;
            switchT += dt;
            float t = switchT;
            if (t >= StepOut) RunSwap();
            if (t >= SwitchLength) { EndSwitch(true); return; }
            if (oldScene != null)
            {
                float gone = Mathf.Clamp01((t - StepOut) / (OldFade - StepOut));
                oldScene.style.opacity = 1 - gone;
                if (gone >= 1f) oldScene = null;
            }

            Grow(t);

            if (levelTag != null)
            {
                float u = Mathf.Clamp01((t - TagDelay) / TagSeconds);
                float s = u < 0.7f ? Mathf.Lerp(0.6f, 1.15f, u / 0.7f) : Mathf.Lerp(1.15f, 1f, (u - 0.7f) / 0.3f);
                levelTag.style.scale = new Scale(new Vector2(s, s));
                levelTag.style.opacity = t < TagDelay ? 0f : 1f;
            }

            float d = (t - DustDelay) / DustSeconds;
            for (int i = 0; i < dust.Length; i++)
            {
                bool on = d >= 0 && d < 1;
                dust[i].style.opacity = on ? 0.9f * (1 - d) : 0f;
                if (!on) continue;
                float e = Motion.EaseOut(d), s = 1 - 0.7f * d;
                Motion.Move(dust[i], DustStart[i] + DustSpread[i] * e, -DustRise * e);
                dust[i].style.scale = new Scale(new Vector2(s, s));
            }
        }

        void RunSwap()
        {
            var swap = swapHero;
            swapHero = null;
            if (swap != null) oldScene = swap();
        }

        void DropOld()
        {
            if (oldScene != null) oldScene.style.opacity = 0f;
            oldScene = null;
        }

        void Grow(float t)
        {
            if (!measured) return;
            float g = Motion.EaseOut(Mathf.Clamp01(t / GrowSeconds));
            if (ghost != null && card != null)
            {
                var to = card.layout;
                ghost.style.left = Mathf.Lerp(growFrom.x, to.x, g);
                ghost.style.top = Mathf.Lerp(growFrom.y, to.y, g);
                ghost.style.width = Mathf.Lerp(growFrom.width, to.width, g);
                ghost.style.height = Mathf.Lerp(growFrom.height, to.height, g);
                ghost.style.opacity = 1 - Mathf.Clamp01((t - GrowSeconds) / GhostOut);
            }
            if (flash != null) flash.style.opacity = FlashMax * (1 - g);
            for (int i = 0; i < shifted.Count; i++) shifted[i].style.translate = new Translate(0, shiftFrom[i] * (1 - g));
            if (card != null) card.style.opacity = Motion.EaseOut(Mathf.Clamp01((t - CardIn) / CardInSeconds));
        }

        /// <summary>Stops the switch and hands every part back to its stylesheet; <paramref name="swap"/>: put the new
        /// adventurer up if the old one is still stepping out.</summary>
        void EndSwitch(bool swap)
        {
            if (swap) RunSwap(); else swapHero = null;
            switchT = -1;
            DropOld();
            if (card != null) { card.UnregisterCallback(measure); card.style.opacity = 1f; }
            if (ghost != null) { ghost.RemoveFromHierarchy(); ghost = null; }
            foreach (var s in shifted) s.style.translate = StyleKeyword.Null;
            shifted.Clear();
            shiftFrom.Clear();
            before = null;
            measured = false;
            if (levelTag != null) { levelTag.style.scale = StyleKeyword.Null; levelTag.style.opacity = 1f; }
            flash = null; // it was on the ghost
            foreach (var p in dust) if (p != null) p.style.opacity = 0f;
        }

        /// <summary>
        /// The adventurer's stage: the push-in on Continue, and on a switch the old one stepping out to the right, then the drop (falling in
        /// from above and landing with a squash and stretch about the feet; transform-origin is in profile.uss).
        /// </summary>
        void StageTick()
        {
            float push = Push, sx = 1 + push, sy = 1 + push, x = 0, y = 0, alpha = 1;
            float u = switchT < 0 ? 1 : (switchT - DropDelay) / DropSeconds;
            if (u < 0)
            {
                float f = Mathf.Clamp01(switchT / StepOut);
                x = StepOutDistance * f * f; // eases in: a step, then gone
                alpha = 1 - f;
            }
            else if (u < DropLand)
            {
                float f = u / DropLand;
                y = -DropHeight * (1 - f * f);
                alpha = Mathf.Clamp01(f * 2);
                sy *= 1.06f - 0.06f * f;
            }
            else if (u < 1)
            {
                float f = (u - DropLand) / (1 - DropLand), w = Mathf.Sin(f * 2 * Mathf.PI) * (1 - f);
                sx *= 1 + 0.09f * w;
                sy *= 1 - 0.12f * w;
            }
            bool moved = sx != 1 || sy != 1;
            stage.style.scale = moved ? new Scale(new Vector2(sx, sy)) : (StyleScale)StyleKeyword.Null;
            stage.style.translate = x != 0 || y != 0 ? new Translate(x, y) : (StyleTranslate)StyleKeyword.Null;
            stage.style.opacity = alpha;
        }

        void LeaveTick(float dt)
        {
            StageTick();
            if (leaveT < 0) return;
            leaveT += dt;
            float k = Motion.EaseOut(Mathf.Clamp01(leaveT / ColumnOut));
            column.style.opacity = 1 - k;
            column.style.translate = new Translate(-ColumnSlide * k, 0);
        }
    }
}
