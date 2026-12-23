using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The keep's hall, behind an adventurer on the title screen who has no place of their own to show: resting, or in a fight. Castle
    /// stone, two leaded windows and the light that falls through them, at the hour's look (ArtGen menu_hall.py). Each window's
    /// light is the same wall drawn lit, so fading it (<see cref="Breathe"/>) lights the stones themselves; a thin part of the right
    /// one passes in front of the adventurer (<see cref="Haze"/>). One hall px is a quarter of an adventurer's. Fills its host with
    /// the adventurer's column where <see cref="At"/> says; or, for a slot (<see cref="PlaceStrip"/>), a piece of it at 2 px a
    /// pixel. Display only, on UI time.
    /// </summary>
    public sealed class KeepHall
    {
        // Hall px, in step with menu_hall.py SIZES and WINDOWS (wide, upright): the adventurer's column, the floor's first row, how
        // far either side of the adventurer the windows are, and their width, height and top row.
        static readonly string[] Names = { "hall", "halltall" };
        static readonly int[] W = { 768, 192 }, H = { 216, 233 }, Column = { 458, 96 }, Floor = { 177, 189 },
            Side = { 82, 74 }, GlassW = { 27, 21 }, GlassH = { 74, 62 }, GlassTop = { 20, 62 }, Edge = { 211, 227 };
        /// <summary>Rows of floor below the standing sprite: its soles are then on the flagstones.</summary>
        static readonly int[] Under = { 22, 27 };
        static readonly string[] Looks = { "night", "dawn", "day", "dusk" }; // DayLight.Night .. Dusk
        static readonly float[] Lean = { 0.50f, 0.80f, 0.58f, 0.80f }; // menu_hall.py LOOKS
        const float Patch = 1.5f; // ...and PATCH: the light on the floor is this much wider than its window
        /// <summary>A standing adventurer's size: 32 art px of 4 hall px.</summary>
        const int HeroPx = 32 * 4;
        // Each ray's strength, and how long it takes to brighten and fade.
        const float Bright = 0.8f, Swing = 0.2f, Seconds = 7f, SecondsMore = 1.7f, ApartBy = 2.1f;

        /// <summary>A slot's piece: px to a hall px, how strong the light is, the card's top row (both windows show, the portrait
        /// between them), and the corners of the rows' pieces: wall with some light on it, a different one for each neighbour.</summary>
        const float SlotScale = 2f, SlotLight = 0.8f;
        const int CardTop = 14;
        static readonly int[,] Pieces = { { 236, 104 }, { 342, 118 }, { 288, 128 } };

        readonly VisualElement host;
        readonly VisualElement[] walls = new VisualElement[2], rays = new VisualElement[4], hazes = new VisualElement[2];
        readonly int[] shown = { -1, -1 }; // the look each half of a cross-fade shows
        readonly int piece; // -1: the whole hall
        int size = -1, look;
        float left, top;

        /// <summary>The light in front of the adventurer (the whole hall only): lies over the host, as large as it.</summary>
        public readonly VisualElement Haze;

        /// <summary>Where the adventurer stands, px from the host's left.</summary>
        public float At;
        /// <summary>A slot only: it's the selected adventurer's card, not a row.</summary>
        public bool Card;
        /// <summary>px to a hall px, as last drawn (0 before the first <see cref="Tick"/>).</summary>
        public float Scale { get; private set; }
        /// <summary>The standing sprite's size, and how high above the host's bottom it stands (px).</summary>
        public float HeroSize { get { return HeroPx * Scale; } }
        public float HeroUp { get { return size < 0 ? 0f : Under[size] * Scale; } }
        /// <summary>It's the moon that shines in.</summary>
        public bool Moonlit { get { return look == DayLight.Night; } }

        /// <summary>Null when its art is missing. <paramref name="slot"/>: which slot it's a piece for, or -1 for the whole hall.</summary>
        public static KeepHall For(VisualElement host, int slot = -1)
        {
            return Art.Load("MenuScene", "hall_day") != null ? new KeepHall(host, slot) : null;
        }

        KeepHall(VisualElement host, int slot)
        {
            this.host = host;
            piece = slot < 0 ? -1 : slot % Pieces.GetLength(0);
            for (int i = 0; i < walls.Length; i++) walls[i] = Add(host);
            for (int i = 0; i < rays.Length; i++) rays[i] = Add(host);
            if (piece >= 0) return;
            Haze = Ui.Div("living-look");
            Haze.pickingMode = PickingMode.Ignore;
            for (int i = 0; i < hazes.Length; i++) hazes[i] = Add(Haze);
        }

        static VisualElement Add(VisualElement to)
        {
            var e = Ui.Div("backdrop-fx");
            e.pickingMode = PickingMode.Ignore;
            to.Add(e);
            return e;
        }

        /// <summary>How strong window <paramref name="n"/>'s light is now: each brightens and fades on its own clock, the same one in every
        /// hall on the screen.</summary>
        static float Breathe(int n)
        {
            if (Settings.ReduceMotion) return Bright + Swing / 2f;
            return Bright + Swing * Mathf.Sin(Time.unscaledTime * 2f * Mathf.PI / (Seconds + n * SecondsMore) + n * ApartBy);
        }

        public void Tick()
        {
            float w = host.resolvedStyle.width, h = host.resolvedStyle.height;
            if (float.IsNaN(w) || float.IsNaN(h) || w <= 0 || h <= 0) return;
            Fit(w, h);
            int a, b;
            float t;
            DayLight.LookNow(out a, out b, out t);
            t = a == b ? 0f : Mathf.Round(t * 32f) / 32f;
            look = t < 0.5f ? a : b;
            float light = piece >= 0 ? SlotLight : 1f;
            for (int i = 0; i < 2; i++) // the hour's look, and the next one fading in over it
            {
                float part = i == 0 ? 1f - t : t;
                if (part > 0f) Show(i, i == 0 ? a : b);
                Place(walls[i], i == 0 ? 1f : t);
                for (int n = 0; n < 2; n++) Place(rays[i * 2 + n], part * light * Breathe(n));
                if (piece < 0) Place(hazes[i], part * Breathe(1));
            }
        }

        /// <summary>Covers the host from the bottom up, the adventurer's column in its place; a slot shows its own piece.</summary>
        void Fit(float w, float h)
        {
            int was = size;
            if (piece >= 0)
            {
                size = 0;
                Scale = SlotScale;
                left = Card ? Mathf.Round(w / 2f) - Column[0] * Scale : -Pieces[piece, 0] * Scale;
                top = -(Card ? CardTop : Pieces[piece, 1]) * Scale;
            }
            else
            {
                size = w < h ? 1 : 0;
                Scale = Mathf.Max(h / H[size], Mathf.Max(At / Column[size], (w - At) / (W[size] - Column[size])));
                left = At - Column[size] * Scale;
                top = h - H[size] * Scale;
            }
            if (size != was) shown[0] = shown[1] = -1;
        }

        void Show(int i, int which)
        {
            if (shown[i] == which) return;
            shown[i] = which;
            string name = Names[size] + "_" + Looks[which];
            Paint(walls[i], name);
            for (int n = 0; n < 2; n++) Paint(rays[i * 2 + n], name + "_" + n);
            if (piece < 0) Paint(hazes[i], name + "_haze");
        }

        static void Paint(VisualElement e, string id) { e.style.backgroundImage = new StyleBackground(Art.Load("MenuScene", id)); }

        void Place(VisualElement e, float opacity)
        {
            SceneKit.Opacity(e, opacity);
            if (opacity <= 0f) return;
            SceneKit.Size(e, W[size] * Scale, H[size] * Scale);
            SceneKit.Move(e, left, top);
        }

        /// <summary>Where a speck of dust is (px in the host) that hangs in window <paramref name="n"/>'s light: on the line from a spot on
        /// its glass (<paramref name="across"/> and <paramref name="up"/>, 0..1) to where the light through it lands
        /// (menu_hall.py beam), <paramref name="along"/> (0..1) of the way. False before the first <see cref="Tick"/>.</summary>
        public bool Dust(int n, float across, float up, float along, out float x, out float y)
        {
            x = y = 0f;
            if (size < 0) return false;
            if (size == 1) n = 1; // upright, the left window's light falls out of the picture
            float mid = Column[size] + (n == 0 ? -Side[size] : Side[size]), off = (across - 0.5f) * GlassW[size];
            float slant = Lean[look] * GlassH[size] * 0.62f, back = Floor[size] + 4f;
            float lands = mid - Lean[look] * (Floor[size] - GlassTop[size] - GlassH[size]) - 8f + off * Patch - up * slant;
            x = left + Mathf.Lerp(mid + off, lands, along) * Scale;
            y = top + Mathf.Lerp(GlassTop[size] + (1f - up) * GlassH[size], back + up * (Edge[size] - back), along) * Scale;
            return true;
        }
    }
}
