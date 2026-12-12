using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Achievement unlocked: a framed plaque slides up from the bottom with a shine, an "UNLOCKED" stamp slams down
    /// (the plaque shakes) and the reward fades in; then the achievement's icon flies from the plaque into the
    /// sidebar's Achievements item, which flashes. Several unlocks play one after another.
    /// Motion is set per frame from <see cref="Tick"/>; the look is in Rovlem.uss ("Achievement unlocked").
    /// Never blocks input (picking ignored).
    /// </summary>
    public sealed class AchievementFx
    {
        // Timeline, seconds from the start of one unlock.
        const float SlideIn = 0.45f, ShineAt = 0.45f, ShineLength = 0.45f, StampAt = 0.9f, StampLength = 0.12f;
        const float ShakeLength = 0.2f, RewardAt = 1.15f, FlyAt = 3.0f, FlyLength = 0.7f, FlashLength = 0.6f;

        public readonly VisualElement Root;
        readonly VisualElement plaque, shine, icon, stamp, reward, flyer;
        readonly Label name, desc, rewardText;
        readonly Func<VisualElement> target;
        readonly Queue<AchievementDef> queue = new Queue<AchievementDef>();
        AchievementDef playing;
        float start;
        Vector2 flyFrom, flyTo;
        bool flying, flashed;

        /// <param name="target">The sidebar's Achievements item the icon flies to (null: it just fades).</param>
        public AchievementFx(Func<VisualElement> target)
        {
            this.target = target;
            Root = Ui.Div("ach-layer");
            Root.pickingMode = PickingMode.Ignore;

            plaque = Ui.Div("ach-plaque");
            shine = Ui.Div("ach-shine");
            plaque.Add(shine);
            icon = Ui.Div("ach-icon");
            plaque.Add(icon);
            var col = Ui.Div("ach-col");
            col.Add(Ui.Text("ACHIEVEMENT", "ach-label"));
            name = Ui.Text("", "ach-name");
            desc = Ui.Text("", "ach-desc");
            col.Add(name);
            col.Add(desc);
            reward = Ui.Div("ach-reward");
            reward.Add(Art.Sprite(Art.Item(ItemIds.Coins), 18, "Coins", "ach-coin"));
            rewardText = Ui.Text("", "ach-reward-text");
            reward.Add(rewardText);
            col.Add(reward);
            plaque.Add(col);
            var stampBox = Ui.Div("ach-stamp-box");
            stamp = Ui.Text("UNLOCKED", "ach-stamp");
            stampBox.Add(stamp);
            plaque.Add(stampBox);
            Root.Add(plaque);

            flyer = Ui.Div("ach-flyer");
            Root.Add(flyer);
            SetAll(e => e.pickingMode = PickingMode.Ignore, Root);
            Hide();
        }

        static void SetAll(Action<VisualElement> f, VisualElement e)
        {
            f(e);
            foreach (var c in e.Children()) SetAll(f, c);
        }

        /// <summary>Where the plaque sits while one plays (in <see cref="Root"/>'s parent's space), so the toasts can
        /// rise above it (<see cref="Toasts.Avoid"/>); null when nothing plays.</summary>
        public Rect? Covers
        {
            get
            {
                if (playing == null || Time.unscaledTime - start >= FlyAt + 0.4f) return null; // gone once it slides away
                Rect p = plaque.layout, r = Root.layout;
                return new Rect(p.x + r.x, p.y + r.y, p.width, p.height);
            }
        }

        public void Play(AchievementDef a)
        {
            queue.Enqueue(a);
            if (playing == null) Next();
        }

        /// <summary>Drop everything (profile closed).</summary>
        public void Clear()
        {
            queue.Clear();
            playing = null;
            Hide();
        }

        void Next()
        {
            playing = queue.Count > 0 ? queue.Dequeue() : null;
            if (playing == null) { Hide(); return; }
            Ui.SetText(name, playing.Name);
            Ui.SetText(desc, playing.Description);
            Ui.Show(reward, playing.RewardCoins > 0);
            Ui.SetText(rewardText, "+" + Format.Compact(playing.RewardCoins) + " coins");
            var tex = Art.Skill(playing.IconId);
            icon.Clear();
            icon.Add(Art.Sprite(tex, 0, playing.Name, "ach-icon-sprite"));
            flyer.Clear();
            flyer.Add(Art.Sprite(tex, 0, playing.Name, "ach-icon-sprite"));
            SetAll(e => e.pickingMode = PickingMode.Ignore, Root);
            start = Time.unscaledTime;
            flying = flashed = false;
            Ui.Show(plaque, true);
            Ui.Show(flyer, false);
            icon.style.opacity = 1;
            Tick();
        }

        void Hide()
        {
            Ui.Show(plaque, false);
            Ui.Show(flyer, false);
        }

        /// <summary>Every frame from GameScreen.</summary>
        public void Tick()
        {
            if (playing == null) return;
            float t = Time.unscaledTime - start;

            // Slide up, out again while the icon flies.
            float y = 160f * (1f - EaseOut(Clamp01(t / SlideIn)));
            float leave = Clamp01((t - FlyAt) / 0.4f);
            y += 160f * leave * leave;
            float shake = 0;
            float st = t - (StampAt + StampLength);
            if (st > 0 && st < ShakeLength) shake = Mathf.Sin(st * 90f) * 4f * (1f - st / ShakeLength);
            plaque.style.translate = new Translate(shake, y);
            plaque.style.opacity = 1f - leave;

            float sh = Clamp01((t - ShineAt) / ShineLength);
            shine.style.translate = new Translate(-90f + sh * (plaque.layout.width + 180f), 0);

            float sk = Clamp01((t - StampAt) / StampLength);
            stamp.style.opacity = sk;
            stamp.style.scale = new Scale(Vector2.one * (2.4f - 1.4f * sk));

            reward.style.opacity = Clamp01((t - RewardAt) / 0.25f);

            if (t >= FlyAt && !flying) StartFly();
            if (flying)
            {
                float k = Clamp01((t - FlyAt) / FlyLength);
                float e = EaseInOut(k);
                // Quadratic curve, bowed upwards.
                var mid = new Vector2((flyFrom.x + flyTo.x) * 0.5f, Mathf.Min(flyFrom.y, flyTo.y) - 120f);
                float u = 1 - e;
                float x = u * u * flyFrom.x + 2 * u * e * mid.x + e * e * flyTo.x;
                float yy = u * u * flyFrom.y + 2 * u * e * mid.y + e * e * flyTo.y;
                flyer.style.left = x;
                flyer.style.top = yy;
                flyer.style.scale = new Scale(Vector2.one * (1f - 0.6f * e));
                if (k >= 1f && !flashed)
                {
                    flashed = true;
                    Ui.Show(flyer, false);
                    var nav = target != null ? target() : null;
                    if (nav != null) Ui.Pulse(nav, "nav-achieved", FlashLength);
                }
            }
            if (t >= FlyAt + FlyLength + FlashLength) Next();
        }

        void StartFly()
        {
            flying = true;
            var origin = Root.worldBound;
            var from = icon.worldBound;
            flyFrom = new Vector2(from.x - origin.x, from.y - origin.y);
            var nav = target != null ? target() : null;
            if (nav != null && nav.panel != null)
            {
                var to = nav.worldBound;
                // Land with the flyer's centre on the item's icon (padding 10 + border 3 + half of 32), kept on screen
                // in case the item is scrolled out of view.
                flyTo = new Vector2(to.x - origin.x - 5f, Mathf.Clamp(to.y - origin.y + to.height * 0.5f - 34f, -20f, origin.height - 48f));
            }
            else flyTo = new Vector2(flyFrom.x, -80f); // no sidebar item to land in: fly off the top
            icon.style.opacity = 0;
            flyer.style.left = flyFrom.x;
            flyer.style.top = flyFrom.y;
            Ui.Show(flyer, true);
        }

        static float Clamp01(float v) { return v < 0 ? 0 : v > 1 ? 1 : v; }
        static float EaseOut(float k) { return 1 - (1 - k) * (1 - k) * (1 - k); }
        static float EaseInOut(float k) { return k * k * (3 - 2 * k); }
    }
}
