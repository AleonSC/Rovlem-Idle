using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Pieces the scenes share (<see cref="WorkScene"/>, <see cref="FarmScene"/>, <see cref="CombatScene"/>): the
    /// tiled backdrop strip, the hired workers' looks and their tool-tier clips.
    /// </summary>
    public static class SceneKit
    {
        /// <summary>What a scene element last showed (kept in its userData, made once): change-only restyling without
        /// boxing a float or colour into userData every frame.</summary>
        sealed class Shown
        {
            public float Opacity = float.NaN; public Color Colour; public bool HasColour;
            public bool Pinned; public float X = float.NaN, Y = float.NaN, W = float.NaN, H = float.NaN;
        }

        static Shown Of(VisualElement e)
        {
            var s = e.userData as Shown;
            if (s == null) e.userData = s = new Shown();
            return s;
        }

        /// <summary>Opacity in 1/64 steps, restyled (and shown or hidden) only when it changes.</summary>
        public static void Opacity(VisualElement e, float a)
        {
            a = Mathf.Round(Mathf.Clamp01(a) * 64f) / 64f;
            var s = Of(e);
            if (s.Opacity == a) return;
            s.Opacity = a;
            e.style.opacity = a;
            Ui.Show(e, a > 0f);
        }

        /// <summary>The image tint, restyled only when it changes.</summary>
        public static void Tint(VisualElement e, Color c)
        {
            var s = Of(e);
            if (s.HasColour && s.Colour == c) return;
            s.HasColour = true;
            s.Colour = c;
            e.style.unityBackgroundImageTintColor = c;
        }

        /// <summary>How a backdrop draws a <paramref name="sceneW"/> x <paramref name="sceneH"/> scene in
        /// <paramref name="host"/> (USS background-size cover, centred, bottom-aligned): its scale and the scene's
        /// top-left in element px. False until the host has a size.</summary>
        public static bool Fit(VisualElement host, float sceneW, float sceneH, out float scale, out float offX, out float offY)
        {
            float w = host.resolvedStyle.width, h = host.resolvedStyle.height;
            scale = offX = offY = 0f;
            if (float.IsNaN(w) || float.IsNaN(h) || w <= 0 || h <= 0) return false;
            scale = Mathf.Max(w / sceneW, h / sceneH);
            offX = (w - sceneW * scale) / 2f;
            offY = h - sceneH * scale;
            return true;
        }

        /// <summary>Puts a sprite that moves every frame at (x, y) px from its parent's corner. It moves by
        /// <c>style.translate</c> (left/top pinned to 0 once), so no layout pass runs; restyled only when it changes.</summary>
        public static void Move(VisualElement e, float x, float y)
        {
            var s = Of(e);
            if (!s.Pinned)
            {
                s.Pinned = true;
                e.style.left = 0f;
                e.style.top = 0f;
                Motion.Dynamic(e);
            }
            if (s.X == x && s.Y == y) return;
            s.X = x;
            s.Y = y;
            Motion.Move(e, x, y);
        }

        /// <summary>Width and height in px, restyled only when they change.</summary>
        public static void Size(VisualElement e, float w, float h)
        {
            var s = Of(e);
            if (s.W == w && s.H == h) return;
            s.W = w;
            s.H = h;
            e.style.width = w;
            e.style.height = h;
        }

        /// <summary>The background colour, restyled only when it changes.</summary>
        public static void Fill(VisualElement e, Color c)
        {
            var s = Of(e);
            if (s.HasColour && s.Colour == c) return;
            s.HasColour = true;
            s.Colour = c;
            e.style.backgroundColor = c;
        }

        /// <summary>Frame names ("rays_00", "birds_1"...) made once per prefix and kept: animated scenes ask for one every
        /// frame, and building it each time ("rays_" + n.ToString("00")) made garbage. <paramref name="twoDigits"/>
        /// pads to two ("00".."99").</summary>
        public static string FrameName(string prefix, int n, bool twoDigits = false)
        {
            if (n < 0) n = 0;
            string[] names;
            var table = twoDigits ? paddedNames : frameNames; // one table per padding: the prefix alone is the key
            if (!table.TryGetValue(prefix, out names) || n >= names.Length)
            {
                var grown = new string[Math.Max(n + 1, names != null ? names.Length * 2 : 8)];
                for (int i = 0; i < grown.Length; i++) grown[i] = names != null && i < names.Length ? names[i] : prefix + (twoDigits ? i.ToString("00") : i.ToString());
                table[prefix] = names = grown;
            }
            return names[n];
        }

        static readonly Dictionary<string, string[]> frameNames = new Dictionary<string, string[]>();
        static readonly Dictionary<string, string[]> paddedNames = new Dictionary<string, string[]>();

        const int SheetCols = 20, HandFrames = 26, Goes = 5; // sail_poses.py COLS, HANDS, STAGES

        /// <summary>A sailor's big clip, several rows of square frames ("&lt;who&gt;_&lt;job&gt;_sailor"): their hands' frames, once or, where
        /// the work moves along, once per go.</summary>
        static Clip SheetClip(string name)
        {
            var tex = Art.Load("Anim", name);
            if (tex == null) return null;
            bool perGo = tex.height / (tex.width / SheetCols) > 2;
            return Clip.LoadGrid("Anim", name, HandFrames * (perGo ? Goes : 1), SheetCols);
        }

        /// <summary>Enough tiles for wide screens; overflow is clipped.</summary>
        const int Tiles = 6;

        /// <summary>Hired workers' looks, in hiring order (anim.py).</summary>
        public static readonly string[] HelperLooks = { "worker2", "worker3", "worker4", "worker5" };

        /// <summary>The tiled backdrop strip ("scene-bg"). Its tiles go in <paramref name="tiles"/>; with
        /// <paramref name="glows"/> each tile also gets a "scene-bg-glow" layer, collected there.</summary>
        public static VisualElement BgStrip(List<VisualElement> tiles, List<VisualElement> glows = null)
        {
            var strip = Ui.Div("scene-bg");
            for (int i = 0; i < Tiles; i++)
            {
                var t = Ui.Div("scene-bg-tile");
                if (glows != null)
                {
                    var g = Ui.Div("scene-bg-glow");
                    t.Add(g);
                    glows.Add(g);
                }
                tiles.Add(t);
                strip.Add(t);
            }
            return strip;
        }

        /// <summary>Show <paramref name="tex"/> on every tile (none when null).</summary>
        public static void SetTiles(List<VisualElement> tiles, Texture2D tex)
        {
            var bg = tex != null ? new StyleBackground(tex) : new StyleBackground(StyleKeyword.None);
            foreach (var t in tiles) t.style.backgroundImage = bg;
        }

        /// <summary>A worker's clip with the tool tier's metal ("worker2_chop_iron"), else plain, else the player's.</summary>
        public static Clip WorkerClip(string who, string clip, string material)
        {
            string name = who + "_" + clip;
            if (clip.EndsWith("_sailor", StringComparison.Ordinal)) return SheetClip(name) ?? SheetClip("player_" + clip);
            return (material != null ? Clip.Load(name + "_" + material) : null) ?? Clip.Load(name) ?? Clip.Load("player_" + clip);
        }
    }

    /// <summary>
    /// The pop-ups rising off a scene (loot, xp, "Caught!", damage splats) for one layer, reused instead of built and
    /// thrown away per action or hit. Each rises like <see cref="Ui.FloatUp"/>: added to the layer, its rise class
    /// (a USS transition) set a moment later, removed after its life, then back in the pool. A reused pop-up gets
    /// "pop-snap" (no transitions) until it rises, so dropping the old rise class never plays backwards.
    /// </summary>
    public sealed class PopLayer
    {
        sealed class Pop
        {
            public VisualElement Root, Spark, Icon;
            public Label Text, X2;
            public string IconId, Rise, RootClass, TextClass, Tone;
            public bool Sparkle;
            public Action RiseNow, Done;
        }

        readonly VisualElement layer;
        readonly Game game;
        readonly bool splats;
        readonly Stack<Pop> free = new Stack<Pop>();

        /// <param name="splats">Combat damage splats (a bare "splat" label) instead of scene pop-ups ("scene-popup").</param>
        public PopLayer(VisualElement layer, Game game, bool splats = false)
        {
            this.layer = layer;
            this.game = game;
            this.splats = splats;
        }

        /// <summary>Loot: the item's icon and "+12"; <paramref name="doubled"/> adds the gold "x2" and a sparkle.
        /// <paramref name="rootClass"/>: an extra class on the pop-up ("combat-loot"); <paramref name="top"/> &lt; 0 keeps the USS top.</summary>
        public void Loot(ItemStack gained, float left, float life, bool doubled = false, string rootClass = null, float top = -1)
        {
            var p = Take();
            SetIcon(p, gained.ItemId);
            Ui.SetText(p.Text, "+" + Format.Compact(gained.Count));
            Swap(p.Text, ref p.TextClass, "scene-popup-text");
            Swap(p.Text, ref p.Tone, null);
            Swap(p.Root, ref p.RootClass, rootClass);
            p.Root.EnableInClassList("scene-popup-doubled", doubled);
            Ui.Show(p.X2, doubled);
            Ui.Show(p.Spark, doubled);
            p.Sparkle = doubled;
            Launch(p, left, top, "scene-popup-rise", life);
        }

        /// <summary>Text only: <paramref name="textClass"/> and <paramref name="tone"/> on the label, <paramref name="rootClass"/> on the pop-up.</summary>
        public void Text(string text, string textClass, string tone, string rootClass, float left, float life)
        {
            var p = Take();
            if (p.Icon != null) Ui.Show(p.Icon, false);
            Ui.SetText(p.Text, text);
            Swap(p.Text, ref p.TextClass, textClass);
            Swap(p.Text, ref p.Tone, tone);
            Swap(p.Root, ref p.RootClass, rootClass);
            p.Root.EnableInClassList("scene-popup-doubled", false);
            Ui.Show(p.X2, false);
            Ui.Show(p.Spark, false);
            p.Sparkle = false;
            Launch(p, left, -1, "scene-popup-rise", life);
        }

        /// <summary>A damage splat ("12", "30!", "miss"), <paramref name="leftPercent"/> across the fighter.</summary>
        public void Splat(string text, string tone, bool crit, float leftPercent, float life)
        {
            var p = Take();
            Ui.SetText(p.Text, text);
            Swap(p.Text, ref p.Tone, tone);
            p.Text.EnableInClassList("splat-crit", crit);
            p.Root.style.left = Length.Percent(leftPercent);
            Begin(p, "splat-rise", life);
        }

        Pop Take()
        {
            Pop p;
            if (free.Count > 0)
            {
                p = free.Pop();
                p.Root.AddToClassList("pop-snap");
                p.Root.RemoveFromClassList(p.Rise);
                if (p.Spark != null) p.Spark.RemoveFromClassList("scene-popup-spark-go");
                return p;
            }
            p = new Pop();
            if (splats)
            {
                p.Text = Ui.Text("", "splat");
                p.Root = p.Text;
            }
            else
            {
                p.Root = Ui.Div("scene-popup");
                p.Spark = Ui.Div("scene-popup-spark");
                p.Root.Add(p.Spark);
                p.Text = Ui.Text("");
                p.Root.Add(p.Text);
                p.X2 = Banner.Tag("X2", "scene-popup-x2");
                p.Root.Add(p.X2);
            }
            Ui.NoPicking(p.Root); // a pop-up over the tree/monster must never take the tap meant for it
            var pop = p;
            p.RiseNow = () =>
            {
                pop.Root.RemoveFromClassList("pop-snap");
                pop.Root.AddToClassList(pop.Rise);
                if (pop.Sparkle) pop.Spark.AddToClassList("scene-popup-spark-go");
            };
            p.Done = () =>
            {
                pop.Root.RemoveFromHierarchy();
                free.Push(pop);
            };
            return p;
        }

        void Launch(Pop p, float left, float top, string rise, float life)
        {
            p.Root.style.left = left;
            p.Root.style.top = top >= 0 ? new StyleLength(top) : new StyleLength(StyleKeyword.Null);
            Begin(p, rise, life);
        }

        void Begin(Pop p, string rise, float life)
        {
            p.Rise = rise;
            layer.Add(p.Root);
            UiRoot.After(0.02f, p.RiseNow);
            UiRoot.After(life, p.Done);
        }

        /// <summary>The item's icon, rebuilt only when the item differs from this pop-up's last one.</summary>
        void SetIcon(Pop p, string itemId)
        {
            if (p.Icon != null && p.IconId == itemId) { Ui.Show(p.Icon, true); return; }
            var icon = ItemIcon.Plain(game.Content.Item(itemId), itemId, "icon-small");
            Ui.NoPicking(icon);
            if (p.Icon != null) p.Icon.RemoveFromHierarchy();
            p.Root.Insert(p.Root.IndexOf(p.Text), icon);
            p.Icon = icon;
            p.IconId = itemId;
        }

        static void Swap(VisualElement e, ref string current, string want)
        {
            if (current == want) return;
            if (current != null) e.RemoveFromClassList(current);
            if (want != null) e.AddToClassList(want);
            current = want;
        }
    }
}
