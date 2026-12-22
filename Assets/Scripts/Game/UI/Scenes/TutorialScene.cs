using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The picture in First Day's dialogs (TutorialWindow, TutorialOffer; mockups/first-day-living): the step's place at its
    /// own hour, whatever the clock says (TutorialStep.Scene; Tools/ArtGen art/first_day.py, "firstday_&lt;scene&gt;" played by
    /// <see cref="BackdropFx"/> over its still), Foreman Hale at the left in one of his poses and you at the right in your
    /// own look. Whoever speaks is lit, the other dimmed; Hale's mouth and hand move while his line writes itself out, both
    /// breathe and he blinks. At a hand-in what you made flies over to him. The scene draws at 3x its pixels; a narrow
    /// window shows its middle. Display only: it reads no game state and runs on UI time while it is on screen.
    /// </summary>
    public sealed class TutorialScene
    {
        /// <summary>Hale's poses (Art/FirstDay/hale_&lt;pose&gt;).</summary>
        public const string Ledger = "ledger", Point = "point", Take = "take", Wave = "wave";
        /// <summary>His strips' frames (first_day.py build).</summary>
        const int Rest = 0, Breath = 1, Talk = 2, Blink = 3;
        const int FigurePx = 144, ItemPx = 48;
        const float BreathSeconds = 0.9f, TalkFps = 6f, BlinkEvery = 3.7f, BlinkSeconds = 0.13f;
        const float FlySeconds = 0.75f, FlyGap = 0.16f, FlyLift = 46f;
        static readonly Color Lit = Color.white, Hushed = new Color(0.8f, 0.8f, 0.8f, 1f);

        sealed class Flyer { public VisualElement El; public float At; }

        public readonly VisualElement Root;
        readonly VisualElement land;
        readonly AnimSprite hale, you;
        readonly BackdropFx fx;
        readonly List<Flyer> flyers = new List<Flyer>();
        Clip pose;
        bool haleTalks;
        Func<bool> talking;
        float time;

        public TutorialScene(string scene, string place)
        {
            Root = Ui.Div("fd-scene");
            Root.pickingMode = PickingMode.Ignore;
            land = Ui.Div("fd-scene-land");
            land.pickingMode = PickingMode.Ignore;
            Art.Set(land, Still(scene)); // until the loop has its first frame
            Root.Add(land);
            fx = BackdropFx.For(land, "firstday_" + scene);
            hale = new AnimSprite(FigurePx, "fd-figure", "hale");
            you = new AnimSprite(FigurePx, "fd-figure", "you");
            Root.Add(hale);
            Root.Add(you);
            var edge = Ui.Div("fd-scene-edge");
            edge.pickingMode = PickingMode.Ignore;
            Root.Add(edge);
            Root.Add(Banner.Tag(place.ToUpperInvariant(), "fd-place", "dim"));
            Ui.NoPicking(Root);
            Speak(false, Ledger, null);
            Root.schedule.Execute(() => Tick(Time.unscaledDeltaTime)).Every(0);
        }

        /// <summary>The scene as one picture (the sidebar's card).</summary>
        public static Texture2D Still(string scene) { return Art.Load("FirstDay", scene); }

        /// <summary>Hale's strip in a pose, or null without the art.</summary>
        public static Clip Pose(string name) { return Clip.Load("FirstDay", "hale_" + name); }

        /// <summary>His frame at this time when he isn't talking: slow breaths and a blink now and then.</summary>
        public static int IdleFrame(float time)
        {
            if (time % BlinkEvery > BlinkEvery - BlinkSeconds) return Blink;
            return (int)(time / BreathSeconds) % 2 == 0 ? Rest : Breath;
        }

        /// <summary>Whose line it is, how Hale stands for it, and whether it is still being written.</summary>
        public void Speak(bool player, string halePose, Func<bool> writing)
        {
            haleTalks = !player;
            talking = writing;
            pose = Pose(halePose) ?? pose;
            SceneKit.Tint(hale, player ? Hushed : Lit);
            SceneKit.Tint(you, player ? Lit : Hushed);
            Figures();
        }

        /// <summary>Hands <paramref name="count"/> of an item over: they fly one after the other from you to Hale.</summary>
        public void HandOver(Texture2D item, int count)
        {
            if (item == null) return;
            for (int i = 0; i < count; i++)
            {
                var el = Art.Sprite(item, ItemPx, "", "fd-flyer");
                el.pickingMode = PickingMode.Ignore;
                SceneKit.Opacity(el, 0f);
                Root.Add(el);
                flyers.Add(new Flyer { El = el, At = -i * FlyGap });
            }
        }

        void Tick(float dt)
        {
            dt = Mathf.Min(dt, 0.1f);
            time += dt;
            if (fx != null) fx.Tick(dt);
            Figures();
            if (flyers.Count > 0) Fly(dt);
        }

        void Figures()
        {
            bool now = talking != null && talking();
            if (pose != null) hale.Show(pose, haleTalks && now ? ((int)(time * TalkFps) % 2 == 0 ? Talk : Rest) : IdleFrame(time));
            var mine = Clip.Load("player_creep_strip_idle"); // empty-handed, in your own look
            if (mine == null) return;
            float beat = !haleTalks && now ? 1f / TalkFps : BreathSeconds;
            you.Show(mine, (int)(time / beat + 0.5f) % mine.Count);
        }

        void Fly(float dt)
        {
            float w = Root.resolvedStyle.width;
            if (float.IsNaN(w) || w <= 0f) return;
            // Hand to hand: both hold them out about 2/3 down their frame, near its inner side.
            var from = new Vector2(you.layout.x + FigurePx * 0.38f - ItemPx / 2f, you.layout.y + FigurePx * 0.60f - ItemPx / 2f);
            var to = new Vector2(hale.layout.x + FigurePx * 0.58f - ItemPx / 2f, hale.layout.y + FigurePx * 0.64f - ItemPx / 2f);
            for (int i = flyers.Count - 1; i >= 0; i--)
            {
                var f = flyers[i];
                f.At += dt;
                float u = Mathf.Clamp01(f.At / FlySeconds);
                var p = Motion.Arc(from, to, FlyLift, Motion.EaseInOut(u));
                SceneKit.Move(f.El, p.x, p.y);
                SceneKit.Opacity(f.El, f.At <= 0f ? 0f : u > 0.9f ? (1f - u) * 10f : 1f);
                if (u < 1f) continue;
                f.El.RemoveFromHierarchy();
                flyers.RemoveAt(i);
                AudioManager.Sfx("coin", 0.25f);
            }
        }
    }
}
