using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Ambient animations on a skill backdrop (SkillPanel's ".node-backdrop"): ore specks that twinkle now and then and
    /// an ore cart that rolls along the rails, books that flap across a library (Inscription), moving parts cut from the
    /// scene that loop in place (Smithing's river, lava falls, wheel and bucket lift; Husbandry's animals in their pens),
    /// embers rising off the lava, and walkers that go round a set path (Husbandry's barn cat and a swallow). Where they
    /// play comes from Art/BackdropFx/&lt;skill id&gt;.txt, made with the strips by Tools/ArtGen (art/backdrop_fx.py). A
    /// "daytint" line tints the loops and walkers with the time of day's light (<see cref="DayLight"/>). Display only:
    /// it reads no game state and runs on UI time. The loops' sheets are big: they load the first time it plays and are let
    /// go once it hasn't for a while (<see cref="LoopSheets"/>).
    /// </summary>
    public sealed class BackdropFx : ILoopPlayer
    {
        int SceneW = 432, SceneH = 150; // backdrop_kit W, H, or the spec's "scene" line (Smithing's is wider; the style loops' portrait ones tall)
        const int TwinklePx = 5, CartPx = 26; // frame sizes of the twinkle and minecart strips
        const float TwinkleFps = 12f, TwinkleWaitMin = 3f, TwinkleWaitMax = 12f;
        const float CartPxPerSec = 14f, CartWaitMin = 25f, CartWaitMax = 60f, CartFirstMin = 4f, CartFirstMax = 15f;
        const float LampReach = 60f; // scene px: how far a lamp's light warms the cart
        const int BookPx = 24; // frame size of the flybook_<n> strips
        const float BookPxPerSec = 20f, BookFps = 8f, BookBob = 3f, BookBobPeriod = 1.6f, BookWaitMin = 6f, BookWaitMax = 22f;
        static readonly Color CartDark = new Color(0.70f, 0.68f, 0.66f, 1f), CartLit = new Color(1f, 0.93f, 0.80f, 1f);

        sealed class Twinkle { public AnimSprite El; public int X, Y; public float Wait; public bool On; }
        /// <summary>A moving part of the scene: its strip loops with the frames' top-left at (X, Y).</summary>
        sealed class Loop
        {
            public AnimSprite El; public string Sheet; public int X, Y, W, H, N, Cols; public float Fps;
            /// <summary>A "slide" line's: how fast it slides past, of the boat's speed (0: stays put), which copy, and how far it's shown.</summary>
            public float Slide; public int Copy, Shown;
        }
        /// <summary>What slides past a boat repeats every this many scene px (sail_strip.py SPAN), so three copies cover the scene.</summary>
        public const int SlideSpan = 640;
        const int SlideCopies = 3;
        float sailed;
        /// <summary>A spark rising off the lava: drifts up and side to side, brightens, fades, then starts again.</summary>
        sealed class Ember { public VisualElement El; public float X, Y, Speed, Age, Life, Sway, Period; public int ShownX = int.MinValue, ShownY, ShownA = -1; }
        const float EmberSpeedMin = 5f, EmberSpeedMax = 11f, EmberSway = 2f; // scene px/s, px
        /// <summary>A flying book: flaps along its lane at height Y now and then, bobbing as it goes.</summary>
        sealed class Book { public AnimSprite El; public Clip Clip; public int Y; public float X, Wait, Time; public bool On; public int ShownX = int.MinValue, ShownY; }
        /// <summary>One leg of a walker's round, up to Until (0..1): from (X0, Y0) to (X1, Y1), a jump Arc px above the
        /// higher end when Arc &gt; 0, playing frames First..First+N-1 at Fps (0: the first only); N 0: hidden.</summary>
        sealed class Step { public float Until, X0, Y0, X1, Y1, Arc, Fps; public int First, N; }
        /// <summary>A sprite going round its Steps every Seconds, its feet at (AX, AY) in each Px-square frame.</summary>
        sealed class Walker
        {
            public AnimSprite El; public Clip Clip; public int Px, AX, AY; public float Seconds, Time;
            public readonly List<Step> Steps = new List<Step>();
            public int ShownX = int.MinValue, ShownY, ShownFrame = -1; public bool Shown = true;
        }

        readonly VisualElement host;
        readonly List<Twinkle> twinkles = new List<Twinkle>();
        readonly List<int> lamps = new List<int>();
        readonly List<Book> books = new List<Book>();
        readonly List<Loop> loops = new List<Loop>();
        readonly List<Ember> embers = new List<Ember>();
        readonly List<Walker> walkers = new List<Walker>();
        /// <summary>The daytint line's colours per look (DayLight.Night .. Dusk), or null; and the tint shown.</summary>
        Color[] dayTint;
        Color tintShown = new Color(-1, -1, -1, -1);
        int emberX0, emberX1, emberFrom, emberTo;
        /// <summary>The fadetop line: scene px the loops fade in over where the host crops the scene's top (0: a hard cut).</summary>
        int fadeTop;
        /// <summary>Set by <see cref="Place"/>: the scene drawn at this scale and left edge instead of USS cover.</summary>
        float placedScale = -1, placedX;
        readonly Clip twinkleClip, cartClip;
        readonly AnimSprite cart;
        readonly System.Random rand = new System.Random();
        int cartBottom, cartShown = int.MinValue, cartFrame = -1;
        float cartX, cartWait;
        bool cartOn;
        float scale = -1, offX, offY;
        float cartWarmShown = -1, cartTop;

        /// <summary>The scene x of its lamps (the spec's "lamp" lines).</summary>
        public IList<int> Lamps { get { return lamps; } }

        /// <summary>What's over the scene covers the sky (a "roof" line): a ceiling, a wood's leaves.</summary>
        public bool Roofed { get; private set; }

        /// <summary>Null when the skill's scene has no animations (or its strips are missing). <paramref name="tops"/>: also what
        /// goes on above its top edge (the "top" and "roof" lines, menu_scene.py), for a host that shows more than the scene.</summary>
        public static BackdropFx For(VisualElement backdrop, string skillId, bool tops = false)
        {
            var spec = Resources.Load<TextAsset>("Art/BackdropFx/" + skillId);
            if (spec == null) return null;
            var fx = new BackdropFx(backdrop, spec.text, tops);
            return fx.twinkles.Count > 0 || fx.cart != null || fx.books.Count > 0 || fx.loops.Count > 0 || fx.embers.Count > 0
                || fx.walkers.Count > 0 ? fx : null;
        }

        BackdropFx(VisualElement backdrop, string spec, bool tops)
        {
            host = backdrop;
            twinkleClip = Clip.Load("BackdropFx", "twinkle");
            cartClip = Clip.Load("BackdropFx", "minecart");
            foreach (var raw in spec.Split('\n'))
            {
                var p = raw.Trim().Split(' ');
                if (p.Length < 2 || p[0].StartsWith("#")) continue;
                if (p[0] == "twinkle" && p.Length >= 4 && twinkleClip != null)
                {
                    var t = new Twinkle { X = int.Parse(p[1]), Y = int.Parse(p[2]), Wait = Rand(0f, TwinkleWaitMax) };
                    t.El = new AnimSprite(TwinklePx, "backdrop-fx");
                    Color tint;
                    if (ColorUtility.TryParseHtmlString(p[3], out tint)) t.El.style.unityBackgroundImageTintColor = tint;
                    Ui.Show(t.El, false);
                    host.Add(t.El);
                    twinkles.Add(t);
                }
                else if (p[0] == "cart" && cartClip != null && cart == null)
                {
                    cartBottom = int.Parse(p[1]);
                    cart = new AnimSprite(CartPx, "backdrop-fx");
                    Ui.Show(cart, false);
                    host.Add(cart);
                    cartWait = Rand(CartFirstMin, CartFirstMax);
                }
                else if (p[0] == "lamp") lamps.Add(int.Parse(p[1]));
                else if (p[0] == "scene") { SceneW = int.Parse(p[1]); if (p.Length >= 3) SceneH = int.Parse(p[2]); }
                else if (p[0] == "fadetop") fadeTop = int.Parse(p[1]);
                else if (p[0] == "embers" && p.Length >= 7)
                {
                    emberX0 = int.Parse(p[2]); emberX1 = int.Parse(p[3]); emberFrom = int.Parse(p[4]); emberTo = int.Parse(p[5]);
                    int n = int.Parse(p[1]);
                    for (int i = 0; i < n; i++)
                    {
                        Color c;
                        if (!ColorUtility.TryParseHtmlString(p[6 + i % (p.Length - 6)], out c)) c = Color.white;
                        var e = new Ember { El = Ui.Div("backdrop-fx") };
                        e.El.pickingMode = PickingMode.Ignore;
                        e.El.style.backgroundColor = c;
                        host.Add(e.El);
                        SpawnEmber(e);
                        e.Age = Rand(0f, e.Life); // already on their way when the panel opens
                        embers.Add(e);
                    }
                }
                else if ((p[0] == "top" || p[0] == "roof") && !tops) continue;
                else if ((p[0] == "loop" || p[0] == "slide" || p[0] == "top" || p[0] == "roof") && p.Length >= 7)
                    for (int copy = 0; copy < (p[0] == "slide" ? SlideCopies : 1); copy++)
                {
                    if (p[0] == "roof") Roofed = true;
                    var l = new Loop { Copy = copy, Slide = p.Length >= 8 ? F(p[7]) : 0f, Sheet = p[1], X = int.Parse(p[2]), Y = int.Parse(p[3]), Fps = F(p[4]), N = int.Parse(p[5]), Cols = int.Parse(p[6]) };
                    l.El = new AnimSprite(0, "backdrop-fx"); // its frames and size come when it first plays (TakeSheets)
                    l.El.style.visibility = Visibility.Hidden; // until Layout sizes it
                    if (l.Slide > 0f) Motion.Dynamic(l.El);
                    host.Add(l.El);
                    loops.Add(l);
                }
                else if (p[0] == "walker" && p.Length >= 6)
                {
                    var clip = Clip.Load("BackdropFx", p[1]);
                    if (clip == null) continue;
                    var w = new Walker { Clip = clip, Px = int.Parse(p[2]), Seconds = F(p[3]), AX = int.Parse(p[4]), AY = int.Parse(p[5]) };
                    w.Time = Rand(0f, w.Seconds); // somewhere along its round when the panel opens
                    w.El = new AnimSprite(w.Px, "backdrop-fx");
                    w.El.style.visibility = Visibility.Hidden; // until Layout sizes it
                    host.Add(w.El);
                    walkers.Add(w);
                }
                else if (p[0] == "step" && p.Length >= 10 && walkers.Count > 0)
                {
                    walkers[walkers.Count - 1].Steps.Add(new Step
                    {
                        Until = F(p[1]), X0 = F(p[2]), Y0 = F(p[3]), X1 = F(p[4]), Y1 = F(p[5]), Arc = F(p[6]),
                        First = int.Parse(p[7]), N = int.Parse(p[8]), Fps = F(p[9]),
                    });
                }
                else if (p[0] == "daytint" && p.Length >= 5)
                {
                    dayTint = new Color[4];
                    for (int i = 0; i < 4; i++) if (!ColorUtility.TryParseHtmlString(p[1 + i], out dayTint[i])) dayTint[i] = Color.white;
                }
                else if (p[0] == "book" && p.Length >= 3)
                {
                    var clip = Clip.Load("BackdropFx", "flybook_" + p[2]);
                    if (clip == null) continue;
                    var b = new Book { Clip = clip, Y = int.Parse(p[1]), Wait = Rand(0f, BookWaitMax) };
                    b.El = new AnimSprite(BookPx, "backdrop-fx");
                    Ui.Show(b.El, false);
                    host.Add(b.El);
                    books.Add(b);
                }
            }
        }

        float Rand(float a, float b) { return a + (float)rand.NextDouble() * (b - a); }

        static float F(string v) { return float.Parse(v, System.Globalization.CultureInfo.InvariantCulture); }

        /// <summary>Called by SkillPanel.Refresh while the backdrop shows.</summary>
        public void Tick(float dt)
        {
            dt = Math.Min(dt, 0.25f); // back from another panel: carry on, don't jump
            if (Settings.ReduceMotion) dt = 0f; // everything stands where it is; the hour's light still changes
            if (loops.Count > 0 && LoopSheets.Playing(this)) TakeSheets();
            if (!Layout()) return;
            foreach (var t in twinkles)
            {
                if (t.On) { t.El.Tick(dt); continue; }
                t.Wait -= dt;
                if (t.Wait > 0) continue;
                t.On = true;
                Ui.Show(t.El, true);
                var tw = t;
                t.El.Play(twinkleClip, TwinkleFps, false, () =>
                {
                    tw.On = false;
                    tw.Wait = Rand(TwinkleWaitMin, TwinkleWaitMax);
                    Ui.Show(tw.El, false);
                });
            }
            if (cart != null) TickCart(dt);
            foreach (var b in books) TickBook(b, dt);
            foreach (var l in loops) { l.El.Tick(dt); if (l.Slide > 0f) SlideBy(l); }
            foreach (var e in embers) TickEmber(e, dt);
            foreach (var w in walkers) TickWalker(w, dt);
            if (dayTint != null) TintByHour();
        }

        void TakeSheets()
        {
            foreach (var l in loops)
            {
                var clip = LoopSheets.Take(l.Sheet, l.N, l.Cols);
                if (clip == null) continue;
                var r = clip.Frames[0].rect;
                l.W = (int)r.width;
                l.H = (int)r.height;
                l.El.Play(clip, l.Fps, true);
            }
            scale = -1; // size them (Layout)
        }

        /// <summary>From LoopSheets, once this hasn't played for a while (its scene is hidden).</summary>
        public void DropSheets()
        {
            foreach (var l in loops)
            {
                l.El.Drop();
                LoopSheets.Give(l.Sheet);
            }
        }

        /// <summary>Puts every loop at this many seconds into its round (LivingLooks: the looks it cross-fades between
        /// play on one clock, so their animals line up).</summary>
        public void SeekLoops(float seconds)
        {
            foreach (var l in loops) l.El.Seek(seconds);
        }

        /// <summary>How far the boat has sailed (scene px): what the "slide" lines name goes past by that.</summary>
        public void Sail(float px) { sailed = px; }

        /// <summary>By whole scene px, so its pixels stay on the scene's.</summary>
        void SlideBy(Loop l)
        {
            int past = (Mathf.FloorToInt(sailed * l.Slide) - l.X) % SlideSpan;
            if (past < 0) past += SlideSpan;
            if (past == l.Shown) return;
            l.Shown = past;
            Motion.Move(l.El, -past * scale, 0f);
        }

        /// <summary>The loops and walkers in the hour's light: the daytint colours blended at DayLight's key hours (day and
        /// night off: the day look), in 1/64 steps so they are restyled only when it changes.</summary>
        void TintByHour()
        {
            int a, b;
            float t;
            DayLight.LookNow(out a, out b, out t);
            var tint = Color.Lerp(dayTint[a], dayTint[b], t);
            tint = new Color(Mathf.Round(tint.r * 64f) / 64f, Mathf.Round(tint.g * 64f) / 64f, Mathf.Round(tint.b * 64f) / 64f, 1f);
            if (tint == tintShown) return;
            tintShown = tint;
            foreach (var l in loops) l.El.style.unityBackgroundImageTintColor = tint;
            foreach (var w in walkers) w.El.style.unityBackgroundImageTintColor = tint;
        }

        /// <summary>Moves a walker along its round: the leg it is on, where it is on it (straight, or an arc for a jump,
        /// eased so it leaps off and lands), and that leg's frame. Restyled only when its pixel or frame changes.</summary>
        void TickWalker(Walker w, float dt)
        {
            if (w.Steps.Count == 0) return;
            w.Time = (w.Time + dt) % w.Seconds;
            float u = w.Time / w.Seconds, start = 0f;
            Step s = w.Steps[w.Steps.Count - 1];
            foreach (var st in w.Steps)
            {
                if (u < st.Until) { s = st; break; }
                start = st.Until;
            }
            bool show = s.N > 0;
            if (show != w.Shown) { w.Shown = show; Ui.Show(w.El, show); }
            if (!show) return;
            float q = s.Until > start ? Mathf.Clamp01((u - start) / (s.Until - start)) : 1f, x, y;
            if (s.Arc > 0f)
            {
                float e = q * q * (3f - 2f * q) * 0.3f + q * 0.7f;
                float peak = Math.Min(s.Y0, s.Y1) - s.Arc;
                x = s.X0 + (s.X1 - s.X0) * e;
                y = (1 - q) * (1 - q) * s.Y0 + 2 * (1 - q) * q * peak + q * q * s.Y1;
            }
            else
            {
                x = s.X0 + (s.X1 - s.X0) * q;
                y = s.Y0;
            }
            int frame = s.First + (s.Fps > 0f ? (int)((u - start) * w.Seconds * s.Fps) % s.N : 0);
            if (frame != w.ShownFrame) { w.ShownFrame = frame; w.El.Show(w.Clip, frame); }
            int px = Mathf.RoundToInt(x), py = Mathf.RoundToInt(y);
            if (px == w.ShownX && py == w.ShownY) return;
            w.ShownX = px;
            w.ShownY = py;
            SceneKit.Move(w.El, offX + (px - w.AX) * scale, offY + (py - w.AY) * scale);
        }

        void SpawnEmber(Ember e)
        {
            e.X = Rand(emberX0, emberX1);
            e.Y = emberFrom - Rand(0f, 6f);
            e.Speed = Rand(EmberSpeedMin, EmberSpeedMax);
            e.Life = (e.Y - emberTo) / e.Speed * Rand(0.5f, 1f); // most fade before the top
            e.Age = 0f;
            e.Sway = Rand(0f, 6.28f);
            e.Period = Rand(1.5f, 3f);
        }

        void TickEmber(Ember e, float dt)
        {
            e.Age += dt;
            if (e.Age >= e.Life) SpawnEmber(e);
            float y = e.Y - e.Speed * e.Age;
            float x = e.X + Mathf.Sin(e.Sway + e.Age / e.Period * 2f * Mathf.PI) * EmberSway;
            // Brightens as it leaves the lava, fades as it cools (in 8 steps, written only when it changes).
            int a = Mathf.RoundToInt(Mathf.Sin(Mathf.PI * e.Age / e.Life) * 8f);
            if (a != e.ShownA) { e.ShownA = a; e.El.style.opacity = a / 8f; }
            int px = Mathf.FloorToInt(x), py = Mathf.FloorToInt(y);
            if (px == e.ShownX && py == e.ShownY) return;
            e.ShownX = px;
            e.ShownY = py;
            SceneKit.Move(e.El, offX + px * scale, offY + py * scale);
        }

        /// <summary>Tints the loops and walkers with a colour from outside (SkillPanel.LightWater gives the living light
        /// loops the hour's tint, as the still scene behind them gets). Change-only; a spec's daytint, if any, wins.</summary>
        public void Tint(Color tint)
        {
            if (dayTint != null || tint == tintShown) return;
            tintShown = tint;
            foreach (var l in loops) l.El.style.unityBackgroundImageTintColor = tint;
            foreach (var w in walkers) w.El.style.unityBackgroundImageTintColor = tint;
        }

        /// <summary>The backdrop draws its scene at <paramref name="scale"/> with its left edge at <paramref name="left"/>
        /// (element px), still bottom-aligned: SkillPanel.AlignLavaShaft. Until called, USS cover is assumed.</summary>
        public void Place(float scale, float left)
        {
            placedScale = scale;
            placedX = left;
        }

        void TickBook(Book b, float dt)
        {
            if (!b.On)
            {
                b.Wait -= dt;
                if (b.Wait > 0) return;
                b.On = true;
                b.X = -BookPx;
                b.Time = Rand(0f, BookBobPeriod);
                b.ShownX = int.MinValue;
                Ui.Show(b.El, true);
                b.El.Play(b.Clip, BookFps, true);
            }
            b.El.Tick(dt);
            b.X += BookPxPerSec * dt;
            b.Time += dt;
            int x = Mathf.FloorToInt(b.X);
            if (x > SceneW)
            {
                b.On = false;
                b.Wait = Rand(BookWaitMin, BookWaitMax);
                Ui.Show(b.El, false);
                return;
            }
            int y = b.Y + Mathf.RoundToInt(Mathf.Sin(b.Time / BookBobPeriod * 2f * Mathf.PI) * BookBob);
            if (x == b.ShownX && y == b.ShownY) return;
            b.ShownX = x;
            b.ShownY = y;
            SceneKit.Move(b.El, offX + x * scale, offY + (y - BookPx / 2) * scale);
        }

        void TickCart(float dt)
        {
            if (!cartOn)
            {
                cartWait -= dt;
                if (cartWait > 0) return;
                cartOn = true;
                cartX = -CartPx;
                cartShown = int.MinValue;
                Ui.Show(cart, true);
            }
            cartX += CartPxPerSec * dt;
            int x = Mathf.FloorToInt(cartX);
            if (x > SceneW)
            {
                cartOn = false;
                cartWait = Rand(CartWaitMin, CartWaitMax);
                Ui.Show(cart, false);
                return;
            }
            if (x == cartShown) return;
            cartShown = x;
            SceneKit.Move(cart, offX + x * scale, cartTop);
            int frame = ((x + 300) / 3) % 2; // the wheels turn every 3 px
            if (frame != cartFrame) { cartFrame = frame; cart.Show(cartClip, frame); }
            // Lantern light warms the cart as it passes under (the scene's lamps are baked into the backdrop).
            float warm = 0f, mid = x + CartPx / 2f;
            foreach (var lx in lamps) warm = Math.Max(warm, 1f - Math.Abs(mid - lx) / LampReach);
            warm = Mathf.Round(warm * 16f) / 16f;
            if (warm != cartWarmShown)
            {
                cartWarmShown = warm;
                cart.style.unityBackgroundImageTintColor = Color.Lerp(CartDark, CartLit, warm);
            }
        }

        /// <summary>Sizes and places the sprites over the scene as the backdrop draws it (USS: background-size cover,
        /// centred, bottom-aligned). False until the backdrop has a size.</summary>
        bool Layout()
        {
            float s, ox, oy;
            if (!SceneKit.Fit(host, SceneW, SceneH, out s, out ox, out oy)) return false;
            if (placedScale > 0) // drawn at a set scale and left edge (Place), still bottom-aligned
            {
                oy += SceneH * (s - placedScale);
                s = placedScale;
                ox = placedX;
            }
            if (s == scale && ox == offX && oy == offY) return true;
            scale = s; offX = ox; offY = oy;
            foreach (var t in twinkles)
            {
                t.El.style.width = TwinklePx * s;
                t.El.style.height = TwinklePx * s;
                t.El.style.left = ox + (t.X - TwinklePx / 2) * s;
                t.El.style.top = oy + (t.Y - TwinklePx / 2) * s;
            }
            if (cart != null)
            {
                cart.style.width = CartPx * s;
                cart.style.height = CartPx * s;
                cartTop = oy + (cartBottom - CartPx + 1) * s;
                cartShown = int.MinValue; // re-place it at the new scale
            }
            foreach (var b in books)
            {
                b.El.style.width = BookPx * s;
                b.El.style.height = BookPx * s;
                b.ShownX = int.MinValue;
            }
            foreach (var e in embers)
            {
                e.El.style.width = scale;
                e.El.style.height = scale;
                e.ShownX = int.MinValue; // re-place at the new scale
            }
            foreach (var wk in walkers)
            {
                wk.El.style.visibility = StyleKeyword.Null;
                wk.El.style.width = wk.Px * s;
                wk.El.style.height = wk.Px * s;
                wk.ShownX = int.MinValue; // re-place at the new scale
            }
            foreach (var l in loops)
            {
                l.El.style.visibility = StyleKeyword.Null;
                l.El.style.width = l.W * s;
                l.El.style.height = l.H * s;
                l.El.style.left = ox + (l.Slide > 0f ? l.Copy * SlideSpan : l.X) * s;
                l.El.style.top = oy + l.Y * s;
                l.Shown = int.MinValue;
                // A small cut gets a short fade: what is left of the art's own feathered edge does the rest.
                if (fadeTop > 0) l.El.FadeTop(-oy - l.Y * s, Mathf.Min(-oy, fadeTop * s));
            }
            return true;
        }
    }
}
