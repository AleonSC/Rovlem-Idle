using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Devotion's strip (<see cref="WorkScene"/>, <see cref="MenuScene"/>; Tools/ArtGen art/rite_poses.py): what lives round one
    /// worker's pyre or incense bench. The fire (or the sticks' smoke) grows over a rite's five goes; the offering goes from the
    /// belt onto it and flares in the god's colour; the fifth brings their sign up out of it, and it burns down. The fire keeps
    /// its own light whatever the hour, and lights the place around it after dark. Display only.
    /// </summary>
    public sealed class RiteFx
    {
        // Must match rite_poses.py: HANDS, LOOP, LAST, FPS, FIRE_AT, FW, CW, PX, HELD, FLY, FIRE_X and light().
        internal const int Hands = 26;
        const int Goes = WorkScene.FellEvery, Loop = 12, Last = 24, FireAt = 44, FireW = 56, High = 48;
        const int OfferAt = -12, OfferW = 112, Held = 15, HeldFrames = 9, FlyFrames = 4;
        const int LightW = 155, LightH = 124, FireX = 70, FireUp = 14;
        const float Fps = 12f;
        /// <summary>How long a finished rite stands before the next one starts.</summary>
        const float Linger = 1.75f;
        static readonly Color FireLight = Rgb(255, 138, 50);
        /// <summary>The gods' colours (rite_poses.py FLASH): the light as their offering burns.</summary>
        static readonly Dictionary<string, Color> Flash = new Dictionary<string, Color>
        {
            { "solenne", Rgb(255, 214, 96) }, { "aurel", Rgb(255, 236, 150) }, { "meridane", Rgb(84, 214, 226) }, { "varkhul", Rgb(255, 92, 40) },
            { "pellwick", Rgb(150, 240, 110) }, { "korrath", Rgb(255, 70, 58) }, { "morvaine", Rgb(186, 150, 255) },
        };

        static Color Rgb(int r, int g, int b) { return new Color(r / 255f, g / 255f, b / 255f, 1f); }

        /// <summary>A rite's node (NodeDef.SceneVerb): a pyre or an incense.</summary>
        internal static bool Is(NodeDef n) { return n != null && (n.SceneVerb == "pyre" || n.SceneVerb == "incense"); }

        /// <summary>The pyre or bench: a row of the hands' frames per go done, none to all five.</summary>
        internal static Clip JobClip(NodeDef n) { return Clip.LoadGrid("Anim", n.Id + "_job", Hands * (Goes + 1), Hands); }

        /// <summary>Goes done on the rite shown: all five for a moment after the last, then none.</summary>
        static int Stage(int goes, float sinceImpact)
        {
            int done = goes % Goes;
            return done == 0 && goes > 0 && sinceImpact < Linger ? Goes : done;
        }

        /// <summary>The pyre's or bench's frame with the hands at theirs.</summary>
        internal static int JobFrame(int goes, float sinceImpact, int hand) { return Stage(goes, sinceImpact) * Hands + hand; }

        readonly VisualElement light;
        readonly AnimSprite fire, answer, gift;
        Clip fireClip, answerClip, giftClip;
        bool pyre;
        string giftId;
        Color flash;
        float clock;

        /// <summary>Its layers in a worker's root: the light behind everything there now, the rest in front. cls: how they are placed (USS).</summary>
        public RiteFx(VisualElement root, string cls)
        {
            light = Ui.Div(cls, "rite-light");
            light.pickingMode = PickingMode.Ignore;
            light.style.backgroundImage = new StyleBackground(Art.Load("Anim", "rite_light"));
            root.Insert(0, light);
            root.Add(fire = new AnimSprite(High, cls));
            root.Add(answer = new AnimSprite(High, cls));
            root.Add(gift = new AnimSprite(High, cls));
            Hide();
        }

        public void Hide()
        {
            fireClip = answerClip = giftClip = null;
            giftId = null;
            SceneKit.Opacity(light, 0f); // (it remembers what it last set, so it must hear of this too)
            Ui.Show(fire, false);
            Ui.Show(answer, false);
            Ui.Show(gift, false);
        }

        /// <summary>The node worked, for this god (null: no patron yet).</summary>
        public void Show(NodeDef node, string god)
        {
            Hide();
            pyre = node.Pyre != null;
            fireClip = Clip.LoadGrid("Anim", node.Id + "_fire", Loop * Goes + Last, Loop);
            if (pyre && god != null) answerClip = Clip.LoadGrid("Anim", "answer_" + god, Loop * (Goes - 1) + Last, Loop);
            if (god == null || !Flash.TryGetValue(god, out flash)) flash = FireLight;
            Ui.Show(fire, fireClip != null);
        }

        /// <summary>Sizes and places the layers: this many px to a unit, the worker's frame starting at <paramref name="at"/> units.</summary>
        public void Place(float scale, int at = 0)
        {
            Put(light, LightW, LightH, at + FireX - LightW / 2, FireUp - LightH / 2, scale);
            Put(fire, FireW, High, at + FireAt, 0, scale);
            Put(answer, FireW, High, at + FireAt, 0, scale);
            Put(gift, OfferW, High, at + OfferAt, 0, scale);
        }

        static void Put(VisualElement e, int w, int h, int left, int bottom, float scale)
        {
            e.style.width = w * scale;
            e.style.height = h * scale;
            e.style.left = left * scale;
            e.style.bottom = bottom * scale;
        }

        /// <param name="hand">The worker's frame (0 at rest).</param>
        /// <param name="offering">The item the pyre burns next, or null.</param>
        /// <param name="tint">The hour's light, on the offering.</param>
        /// <param name="dark">How far a fire lights its surroundings now (<see cref="FarmStripSky.FireGlow"/>).</param>
        public void Tick(float dt, int goes, float sinceImpact, int hand, string offering, Color tint, float dark)
        {
            if (fireClip == null) return;
            clock = (clock + dt) % (Loop / Fps);
            int stage = Stage(goes, sinceImpact), k = (int)(Math.Min(sinceImpact, 60f) * Fps);
            fire.Show(fireClip, stage == Goes ? Loop * Goes + Math.Min(k, Last - 1) : stage * Loop + (int)(clock * Fps) % Loop);

            bool answering = answerClip != null && stage > 0 && k < (stage == Goes ? Last : Loop);
            Ui.Show(answer, answering);
            if (answering) answer.Show(answerClip, (stage - 1) * Loop + k);

            bool flying = pyre && goes > 0 && k < FlyFrames, held = pyre && !flying && hand >= Held && hand < Held + HeldFrames;
            if (!flying && offering != giftId) // (what's in the air is what was thrown)
            {
                giftId = offering;
                giftClip = offering != null ? Clip.LoadGrid("Anim", "offer_" + offering, HeldFrames + FlyFrames, HeldFrames + FlyFrames) : null;
            }
            Ui.Show(gift, giftClip != null && (flying || held));
            if (giftClip != null && (flying || held))
            {
                gift.Show(giftClip, flying ? HeldFrames + k : hand - Held);
                SceneKit.Tint(gift, tint);
            }

            float flare = pyre && goes > 0 ? Mathf.Clamp01(1f - Mathf.Abs(sinceImpact - 0.5f) * 2f) : 0f;
            float strong = pyre ? 0.35f + stage * 0.13f + flare * 0.3f : 0.12f + stage * 0.05f;
            strong *= 1f + 0.06f * Mathf.Sin(clock * Fps / Loop * 6f * Mathf.PI); // it flickers
            SceneKit.Opacity(light, strong * dark * 0.5f);
            SceneKit.Tint(light, Color.Lerp(FireLight, flash, Mathf.Round(flare * 8f) / 8f));
        }
    }
}
