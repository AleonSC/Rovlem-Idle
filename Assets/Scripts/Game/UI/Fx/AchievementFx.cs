using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Achievement unlocked: a glowing banner card (Banner kit: framed icon, "ACHIEVEMENT" kicker, name, description,
    /// a coin reward tag) slides up from the bottom with a shine, a gold double-edged "UNLOCKED" stamp slams down
    /// (the plaque shakes) and the reward fades in; then the achievement's icon flies from the plaque into the
    /// sidebar's Achievements item, which flashes. Several unlocks play one after another.
    /// Motion is set per frame from <see cref="Tick"/>; the look is in game-screen.uss ("Achievement unlocked").
    /// Never blocks input (picking ignored).
    /// </summary>
    public sealed class AchievementFx
    {
        // Timeline, seconds from the start of one unlock.
        const float SlideIn = 0.45f, ShineAt = 0.45f, ShineLength = 0.45f, StampAt = 0.9f, StampLength = 0.12f;
        const float ShakeLength = 0.2f, RewardAt = 1.15f, FlyAt = 3.0f, FlyLength = 0.7f, FlashLength = 0.6f;

        public readonly VisualElement Root;
        readonly VisualElement plaque, shine, icon, stamp, reward, flyer;
        /// <summary>The banner card inside <see cref="plaque"/> (which moves and holds the glow behind the card).</summary>
        readonly VisualElement card;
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
            plaque.Add(Ui.Div("ach-glow"));
            card = Banner.Card("ach-card");
            plaque.Add(card);
            shine = Ui.Div("ach-shine");
            card.Add(shine);
            icon = Ui.Div("banner-frame", "ach-icon");
            card.Add(icon);
            var col = Ui.Div("ach-col");
            col.Add(Ui.Text("ACHIEVEMENT", "ach-label"));
            name = Ui.Text("", "ach-name");
            desc = Ui.Text("", "ach-desc");
            col.Add(name);
            col.Add(desc);
            var rewardRow = Ui.Div("ach-reward-row");
            reward = Banner.IconTag(Art.Item(ItemIds.Coins), "Coins", out rewardText, "dim", "ach-reward");
            rewardRow.Add(reward);
            col.Add(rewardRow);
            card.Add(col);
            // The stamp: gold, double-edged (a thick outer edge and a thin inner line), tilted.
            var stampBox = Ui.Div("ach-stamp-box");
            stamp = Ui.Div("ach-stamp");
            stamp.Add(Ui.Div("ach-stamp-inner"));
            stamp.Add(Ui.Text("UNLOCKED", "ach-stamp-text"));
            stampBox.Add(stamp);
            card.Add(stampBox);
            Root.Add(plaque);

            flyer = Motion.Dynamic(Ui.Div("ach-flyer"));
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
            icon.Add(Art.Sprite(tex, 0, playing.Name, "banner-frame-sprite", "ach-icon-sprite"));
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
            float y = 160f * (1f - Motion.EaseOut(Mathf.Clamp01(t / SlideIn)));
            float leave = Mathf.Clamp01((t - FlyAt) / 0.4f);
            y += 160f * leave * leave;
            float shake = 0;
            float st = t - (StampAt + StampLength);
            if (st > 0 && st < ShakeLength) shake = Mathf.Sin(st * 90f) * 4f * (1f - st / ShakeLength);
            plaque.style.translate = new Translate(shake, y);
            plaque.style.opacity = 1f - leave;

            float sh = Mathf.Clamp01((t - ShineAt) / ShineLength);
            shine.style.translate = new Translate(-90f + sh * (card.layout.width + 180f), 0);

            float sk = Mathf.Clamp01((t - StampAt) / StampLength);
            stamp.style.opacity = sk;
            stamp.style.scale = new Scale(Vector2.one * (2.4f - 1.4f * sk));

            reward.style.opacity = Mathf.Clamp01((t - RewardAt) / 0.25f);

            if (t >= FlyAt && !flying) StartFly();
            if (flying)
            {
                float k = Mathf.Clamp01((t - FlyAt) / FlyLength);
                float e = Motion.EaseInOut(k);
                var at = Motion.Arc(flyFrom, flyTo, 120f, e); // bowed upwards
                Motion.Move(flyer, at.x, at.y);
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
            Motion.Move(flyer, flyFrom.x, flyFrom.y);
            Ui.Show(flyer, true);
        }
    }
}
