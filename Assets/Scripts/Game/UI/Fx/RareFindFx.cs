using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A rare find stops the screen (pets and wish orbs, found live): the screen dims, light rays spin up behind the
    /// icon, the icon drops in with a bounce and bobs with sparkles circling it, the heading spaces in, the name types
    /// itself out, then "Tap to continue". A tap (or <see cref="HoldSeconds"/>) sends the icon home through
    /// <see cref="LootFlight"/> (Pets or Bank) and the veil fades. Several finds play one after another.
    /// Motion is set per frame from <see cref="Tick"/>; the look is in Lemrov.uss ("Rare find"). Never during offline
    /// catch-up: the callers ignore events while <see cref="Game.IsSimulating"/>.
    /// </summary>
    public sealed class RareFindFx
    {
        const float Dim = 0.25f, RaysAt = 0.15f, DropAt = 0.3f, DropLength = 0.5f, HeadAt = 0.7f, TypeAt = 0.9f, TypeLength = 0.55f;
        const float SubAt = 1.5f, TapAt = 2.0f, HoldSeconds = 6f, LeaveLength = 0.3f;
        const int Rays = 12, Sparks = 10;

        public struct Find
        {
            public Texture2D Icon;
            public string Heading, Name, Sub, Tone; // Tone: "rare-pet" or "rare-orb"
            public bool Pet;
        }

        public readonly VisualElement Root;
        readonly VisualElement veil, rays, halo, icon, sparkLayer;
        readonly Label heading, name, sub, tap;
        readonly List<VisualElement> sparks = new List<VisualElement>();
        readonly Queue<Find> queue = new Queue<Find>();
        Find playing;
        float t = -1, leaveAt = -1;

        public bool Busy { get { return t >= 0; } }

        public RareFindFx()
        {
            Root = Ui.Div("rare-layer");
            Root.pickingMode = PickingMode.Ignore;
            veil = Ui.Div("rare-veil");
            veil.RegisterCallback<ClickEvent>(e => Continue());
            Root.Add(veil);

            var centre = Ui.Div("rare-centre");
            rays = Ui.Div("rare-rays");
            for (int i = 0; i < Rays; i++)
            {
                var r = Ui.Div("rare-ray");
                r.style.rotate = new Rotate(Angle.Degrees(i * 360f / Rays));
                rays.Add(r);
            }
            centre.Add(rays);
            halo = Ui.Div("rare-halo");
            halo.Add(Ui.Div("rare-halo-inner"));
            centre.Add(halo);
            sparkLayer = Ui.Div("rare-sparks");
            for (int i = 0; i < Sparks; i++)
            {
                var s = Ui.Div("rare-spark");
                if (i % 3 == 0) s.AddToClassList("rare-spark-pale");
                sparks.Add(s);
                sparkLayer.Add(s);
            }
            centre.Add(sparkLayer);
            icon = Ui.Div("rare-icon");
            centre.Add(icon);
            veil.Add(centre);

            var text = Ui.Div("rare-text");
            heading = Ui.Text("", "rare-heading");
            name = Ui.Text("", "rare-name");
            sub = Ui.Text("", "rare-sub");
            tap = Ui.Text("Tap to continue", "rare-tap");
            text.Add(heading);
            text.Add(name);
            text.Add(sub);
            text.Add(tap);
            veil.Add(text);
            Ui.NoPicking(centre);
            Ui.NoPicking(text);
            Ui.Show(Root, false);
        }

        public void Play(Find f)
        {
            queue.Enqueue(f);
            if (!Busy) Next();
        }

        /// <summary>Drop everything (profile change).</summary>
        public void Clear()
        {
            queue.Clear();
            t = -1;
            Ui.Show(Root, false);
        }

        void Next()
        {
            if (queue.Count == 0) { Clear(); return; }
            playing = queue.Dequeue();
            t = 0;
            leaveAt = -1;
            Root.RemoveFromClassList("rare-pet");
            Root.RemoveFromClassList("rare-orb");
            Root.AddToClassList(playing.Tone);
            icon.Clear();
            icon.Add(Art.Sprite(playing.Icon, 0, playing.Name, "rare-icon-sprite"));
            Ui.SetText(heading, playing.Heading);
            Ui.SetText(name, "");
            Ui.SetText(sub, playing.Sub);
            Ui.Show(Root, true);
            Tick();
        }

        void Continue()
        {
            if (t < DropAt + 0.3f || leaveAt >= 0) return; // not before it has landed
            leaveAt = t;
            LootFlight.Fly(playing.Icon, icon, playing.Pet);
            icon.style.opacity = 0;
        }

        /// <summary>Per frame (GameScreen.Refresh).</summary>
        public void Tick()
        {
            if (t < 0) return;
            t += Time.unscaledDeltaTime;
            if (leaveAt < 0 && t >= HoldSeconds) Continue();
            float gone = leaveAt >= 0 ? Clamp01((t - leaveAt) / LeaveLength) : 0f;
            veil.pickingMode = leaveAt < 0 ? PickingMode.Position : PickingMode.Ignore;

            veil.style.opacity = EaseOut(Clamp01(t / Dim)) * (1f - gone);
            float rk = Clamp01((t - RaysAt) / 0.6f);
            float glow = Clamp01((t - RaysAt) / 0.4f) * (1f - gone);
            rays.style.opacity = glow;
            rays.style.scale = new Scale(Vector2.one * (0.3f + 0.7f * EaseOut(rk)));
            rays.style.rotate = new Rotate(Angle.Degrees(t * 35f));
            halo.style.opacity = glow;
            halo.style.scale = new Scale(Vector2.one * (0.95f + 0.05f * Mathf.Sin(t * 4f)));

            float drop = BackOut(Clamp01((t - DropAt) / DropLength));
            float bob = leaveAt < 0 ? Mathf.Sin(t / 0.38f) * 5f * Clamp01((t - 0.9f) / 0.4f) : 0f;
            if (leaveAt < 0) icon.style.opacity = Clamp01((t - DropAt) / 0.12f);
            icon.style.translate = new Translate(0, -(1f - drop) * 160f + bob);
            icon.style.scale = new Scale(Vector2.one * (0.4f + 0.6f * drop));

            float sparkIn = Clamp01((t - 0.5f) / 0.3f) * (1f - gone);
            for (int i = 0; i < sparks.Count; i++)
            {
                float a = i / (float)sparks.Count * Mathf.PI * 2f + t / 1.4f;
                float r = 110f + 14f * Mathf.Sin(t / 0.3f + i);
                float tw = 0.5f + 0.5f * Mathf.Sin(t / 0.16f + i * 1.7f);
                var s = sparks[i];
                s.style.translate = new Translate(Mathf.Cos(a) * r, Mathf.Sin(a) * r);
                s.style.scale = new Scale(Vector2.one * (0.6f + tw));
                s.style.opacity = sparkIn * (0.4f + 0.6f * tw);
            }

            heading.style.opacity = Clamp01((t - HeadAt) / 0.2f) * (1f - gone);
            heading.style.letterSpacing = 12f - 8f * EaseOut(Clamp01((t - HeadAt) / 0.4f));
            int typed = Mathf.FloorToInt(playing.Name.Length * Clamp01((t - TypeAt) / TypeLength));
            Ui.SetText(name, playing.Name.Substring(0, typed));
            name.style.opacity = 1f - gone;
            sub.style.opacity = Clamp01((t - SubAt) / 0.3f) * (1f - gone);
            tap.style.opacity = leaveAt >= 0 ? 0f : Clamp01((t - TapAt) / 0.3f) * (0.55f + 0.45f * Mathf.Sin(t / 0.25f));

            if (leaveAt >= 0 && gone >= 1f) Next();
        }

        static float Clamp01(float v) { return v < 0 ? 0 : v > 1 ? 1 : v; }
        static float EaseOut(float k) { return 1 - (1 - k) * (1 - k) * (1 - k); }
        static float BackOut(float k)
        {
            if (k <= 0) return 0;
            const float c = 2.2f;
            float x = k - 1;
            return 1 + (c + 1) * x * x * x + c * x * x;
        }
    }
}
