using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A living light backdrop that follows the time of day (Farming, Husbandry, Cooking, Crafting; Tools/ArtGen living_looks.py, living_farm.py, living_barn.py, living_pantry.py, living_crafting.py): the
    /// scene redrawn and lit at each look, a whole-scene loop per look (BackdropFx "&lt;skill&gt;_living_&lt;look&gt;"),
    /// and the two the hour falls between cross-faded (DayLight.Blend; day and night off: the day look). All play on
    /// one clock so their animals line up. A look's loop loads only when the hour first needs it. Extras over them
    /// ("&lt;skill&gt;_living_extra": Husbandry's swallow) play on top. SkillPanel.Living owns the host layer.
    /// Portrait has its own upright set ("&lt;skill&gt;_living_&lt;look&gt;_portrait", living_tall.py; no extras).
    /// The Daily tasks page plays its guild hall through it too (DailyPanel, living_daily.py), the Bank and the Shop their
    /// rooms (RoomBackdrop, living_rooms.py) and the Trading Post its market (PageScene, living_market.py) and its merchant
    /// (TradingPostPanel.Booth, living_booth.py, "_slim" on 4:3 screens).
    /// </summary>
    public sealed class LivingLooks
    {
        static readonly string[] Looks = { "night", "dawn", "day", "dusk" }; // DayLight.Night .. Dusk
        const float LoopSeconds = 4f; // 48 frames at 12 fps (living_looks.py)

        readonly VisualElement host;
        readonly string id, suffix;
        readonly bool tops;
        readonly VisualElement[] els = new VisualElement[4];
        readonly BackdropFx[] fx = new BackdropFx[4];
        readonly VisualElement extraEl;
        readonly BackdropFx extra;
        int lookA = -1, lookB = -1;
        float clock, shownT = -1f;

        /// <summary>Null when the skill has no looks (its day look's spec is missing). suffix "_portrait": the upright set.
        /// tops: with what rises past the scene's top edge, for a view that shows more than the scene (BackdropFx "top").</summary>
        public static LivingLooks For(VisualElement host, string skillId, string suffix = "", bool tops = false)
        {
            if (Resources.Load<TextAsset>("Art/BackdropFx/" + skillId + "_living_day" + suffix) == null) return null;
            return new LivingLooks(host, skillId, suffix, tops);
        }

        LivingLooks(VisualElement host, string skillId, string suffix, bool tops)
        {
            this.host = host;
            id = skillId;
            this.suffix = suffix;
            this.tops = tops;
            if (suffix.Length > 0) return; // the extras are drawn for the wide scene only
            var e = Ui.Div("living-look");
            e.pickingMode = PickingMode.Ignore;
            extra = BackdropFx.For(e, id + "_living_extra");
            if (extra != null) { extraEl = e; host.Add(e); }
        }

        /// <summary>A look's layer, made the first time the hour needs it.</summary>
        BackdropFx Look(int i)
        {
            if (fx[i] != null || els[i] != null) return fx[i];
            els[i] = Ui.Div("living-look");
            els[i].pickingMode = PickingMode.Ignore;
            host.Add(els[i]);
            fx[i] = BackdropFx.For(els[i], id + "_living_" + Looks[i] + suffix, tops);
            Ui.Show(els[i], false);
            return fx[i];
        }

        float strength = 1f;
        /// <summary>How much of the scene shows. Set it here, not as the host's opacity: UI Toolkit fades each layer on its
        /// own, so two looks at once would show stronger than one.</summary>
        public float Strength
        {
            get { return strength; }
            set
            {
                if (value == strength) return;
                strength = value;
                shownT = -1f; // Tick restyles the looks
                if (extraEl != null) extraEl.style.opacity = value;
            }
        }

        /// <summary>The opacities of the look the hour is in and the next one over it, t of the way from one to the other,
        /// so the two together always cover what is behind them by <paramref name="strength"/>.</summary>
        public static void Mix(float strength, float t, out float under, out float over)
        {
            over = strength * t;
            under = t >= 1f ? 0f : strength * (1f - t) / (1f - over);
        }

        /// <summary>The looks showing: a, and b fading in over it by t (b is a when only one shows).</summary>
        public void Shown(out int a, out int b, out float t) { a = lookA; b = lookB; t = Mathf.Max(0f, shownT); }

        /// <summary>The scene has a roof over it (BackdropFx.Roofed).</summary>
        public bool Roofed { get { return lookA >= 0 && fx[lookA] != null && fx[lookA].Roofed; } }

        /// <summary>How far a boat has sailed past it, scene px (BackdropFx.Sail).</summary>
        public float Sailed;

        public void Tick(float dt)
        {
            int a = DayLight.Day, b = DayLight.Day;
            float t = 0f;
            int mode = Settings.DayNight;
            if (mode != Settings.DayNightOff) DayLight.Blend((float)DayLight.HourNow(mode), out a, out b, out t);
            t = Mathf.Round(t * 32f) / 32f;
            if (t <= 0f) b = a;
            if (t >= 1f) { a = b; t = 0f; }
            if (a != lookA || b != lookB)
            {
                for (int i = 0; i < 4; i++) if (els[i] != null && i != a && i != b) Ui.Show(els[i], false);
                Look(a);
                if (b != a) Look(b);
                if (els[a] != null) { Ui.Show(els[a], true); els[a].BringToFront(); }
                if (b != a && els[b] != null) { Ui.Show(els[b], true); els[b].BringToFront(); }
                if (extraEl != null) extraEl.BringToFront();
                lookA = a; lookB = b;
                shownT = -1f;
            }
            if (t != shownT && b != a && els[b] != null)
            {
                shownT = t;
                float under, over;
                Mix(Strength, t, out under, out over);
                els[a].style.opacity = under;
                els[b].style.opacity = over; // the next look fades in over this one
            }
            else if (b == a && els[a] != null && shownT != 0f) { shownT = 0f; els[a].style.opacity = Strength; }
            clock = (clock + Mathf.Min(dt, 0.25f)) % LoopSeconds;
            Play(a, dt);
            if (b != a) Play(b, dt);
            if (extra != null) extra.Tick(dt);
        }

        void Play(int i, float dt)
        {
            if (fx[i] == null) return;
            fx[i].Sail(Sailed);
            fx[i].Tick(dt);       // its layout (scale) and anything else in the spec
            fx[i].SeekLoops(clock); // then the shared clock
        }
    }
}
