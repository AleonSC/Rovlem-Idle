using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Builds the UI Toolkit document at runtime (no scene or asset setup needed), switches between
    /// the profile screen and the game screen, and flips the layout to portrait on tall screens.
    /// Styles: Resources/UI/Styles/*.uss (<see cref="UiStyles"/>). Theme: Resources/UI/LemrovTheme.tss.
    /// </summary>
    public sealed class UiRoot : MonoBehaviour
    {
        static readonly List<KeyValuePair<float, Action>> timers = new List<KeyValuePair<float, Action>>();

        /// <summary>Run an action after a delay (unscaled time). Used for pulses, splats and toasts.</summary>
        public static void After(float seconds, Action action)
        {
            timers.Add(new KeyValuePair<float, Action>(Time.unscaledTime + seconds, action));
        }

        PanelSettings panelSettings;
        VisualElement app;
        ProfileScreen profileScreen;
        GameScreen gameScreen;
        Magnifier magnifier;
        Skin skin;
        CosmeticFx fx;
        CursorSkin cursor;
        Transitions transitions;
        Panel current;
        bool? portrait;
        bool narrow, shortScreen;
        int canvasSide;
        VisualElement docRoot;
        Rect safeArea;
        float safeWidth;
        static float insetL, insetR, insetT, insetB;
        static bool portraitNow;
        /// <summary>The layout is upright now (the ".portrait" USS).</summary>
        public static bool Portrait { get { return portraitNow; } }

        /// <summary>
        /// Makes a full-size backdrop layer (absolute, left/top/right/bottom 0) reach past the app's safe-area insets to
        /// the screen edges, so scenes and fades aren't cut off by a bar beside a camera hole or rounded corner.
        /// Only for decoration: nothing readable or clickable may sit in the insets. <paramref name="sidesOnly"/> leaves
        /// top and bottom to the USS (a layer placed by top/height, like the profile fade in portrait).
        /// <paramref name="landscapeBottom"/> bleeds the bottom only in landscape: for a layer filling a box that, in
        /// portrait, ends partway down the screen (the profile scene), where its bottom must stay on the box's edge.
        /// Never put a bled layer's height in the USS: inline top/bottom override it. Size its parent instead.
        /// </summary>
        public static void Bleed(VisualElement e, bool sidesOnly = false, bool landscapeBottom = false)
        {
            e.AddToClassList("bleed");
            e.EnableInClassList("bleed-sides", sidesOnly);
            e.EnableInClassList("bleed-landscape-bottom", landscapeBottom);
            e.RegisterCallback<AttachToPanelEvent>(_ => ApplyBleed(e));
            ApplyBleed(e);
        }

        static void ApplyBleed(VisualElement e)
        {
            e.style.left = -insetL;
            e.style.right = -insetR; // ignored where the USS gives a width
            if (e.ClassListContains("bleed-sides")) return;
            e.style.top = -insetT;
            e.style.bottom = portraitNow && e.ClassListContains("bleed-landscape-bottom") ? 0f : -insetB;
        }

        GameRunner Runner { get { return GameRunner.Instance; } }

        void Start()
        {
            panelSettings = ScriptableObject.CreateInstance<PanelSettings>();
            panelSettings.themeStyleSheet = Resources.Load<ThemeStyleSheet>("UI/LemrovTheme");
            panelSettings.scaleMode = PanelScaleMode.ScaleWithScreenSize;
            panelSettings.screenMatchMode = PanelScreenMatchMode.MatchWidthOrHeight;

            // UIDocument reads its PanelSettings on enable, so set it up on an inactive object first.
            var go = new GameObject("UI");
            go.SetActive(false);
            go.transform.SetParent(transform);
            var doc = go.AddComponent<UIDocument>();
            doc.panelSettings = panelSettings;
            go.SetActive(true);

            var root = doc.rootVisualElement;
            docRoot = root;
            root.AddToClassList("ui-root"); // shows behind the safe-area insets (camera cutout, rounded corners)
            UiStyles.AddTo(root);

            app = Ui.Div("app");
            root.Add(app);
            skin = new Skin(app);
            fx = new CosmeticFx(app);
            HoverCard.Install(app); // inside .app so the colour theme reaches it
            cursor = new CursorSkin(root, app);
            magnifier = new Magnifier(panelSettings, transform);
            Application.lowMemory += LowMemory;

            // F1 = dev tools. Keyboard events go to the focused element, or the panel root when nothing has focus.
            var keys = root.panel != null ? root.panel.visualTree : root;
            keys.RegisterCallback<KeyDownEvent>(e => { if (e.keyCode == KeyCode.F1) ToggleDev(); }, TrickleDown.TrickleDown);
            // Every press makes one sound (UiSound), and a mouse moving onto a button rings softly (one listener each
            // for the whole UI).
            root.RegisterCallback<ClickEvent>(e => UiSound.Press(e.target as VisualElement), TrickleDown.TrickleDown);
            root.RegisterCallback<PointerOverEvent>(e =>
            {
                if (e.pointerType != UnityEngine.UIElements.PointerType.mouse) return; // a tap already clicks
                var over = Clickables.Hoverable(e.target as VisualElement);
                if (over == hovered) return; // moving between a button's children
                hovered = over;
                if (over != null && over.enabledInHierarchy) UiSound.Hover();
            }, TrickleDown.TrickleDown);

            transitions = new Transitions(Runner);
            app.Add(transitions.Root);
            profileScreen = new ProfileScreen(Runner, transitions);
            gameScreen = new GameScreen(Runner);
            Runner.GameLoaded += g => ShowGame();
            Runner.GameUnloaded += ShowProfiles;
            if (Runner.Game != null) ShowGame(); else { ShowProfiles(); transitions.PlaySplash(); }
        }

        VisualElement hovered;

        void ShowProfiles()
        {
            HoverCard.Bind(null);
            gameScreen.Bind(null); // let go of the closed profile's Game
            Show(profileScreen);
        }

        void ShowGame()
        {
            gameScreen.Bind(Runner.Game);
            Show(gameScreen);
        }

        void Show(Panel panel)
        {
            if (current == panel) { panel.OnShow(); return; }
            if (current != null) current.Root.RemoveFromHierarchy();
            current = panel;
            app.Add(panel.Root);
            transitions.Behind = panel.Root;
            transitions.Root.BringToFront(); // transitions stay over every screen
            panel.OnShow();
            fx.Rescan(); // the new screen's cards and buttons get their cosmetic layers
        }

        /// <summary>The in-game Welcome back report (<see cref="OfflineModal"/>) is on screen.</summary>
        bool AwayReportUp { get { return current == gameScreen && Runner.PendingOfflineReport != null; } }

        int devToggledFrame = -1;

        void ToggleDev()
        {
            if (devToggledFrame == Time.frameCount) return; // UI event and Input both saw the same press
            devToggledFrame = Time.frameCount;
            if (current == gameScreen) gameScreen.ToggleDev();
        }

        void OnApplicationPause(bool paused)
        {
            if (!paused) return;
            if (magnifier != null) magnifier.Suspend();
            // A phone keeps the game as it was, so an open menu would still be there next time.
            if (gameScreen != null) gameScreen.CloseMenusNow();
        }

        /// <summary>The phone is running out of memory: let go of what isn't on screen before it closes the game.</summary>
        void LowMemory()
        {
            LoopSheets.ReleaseIdle();
            if (magnifier != null) magnifier.LowMemory();
        }

        /// <summary>After the frame's clicks: their sound.</summary>
        void LateUpdate() { UiSound.Flush(); }

        void Update()
        {
#if ENABLE_LEGACY_INPUT_MANAGER
            if (Input.GetKeyDown(KeyCode.F1)) ToggleDev();
            // Android back button arrives as Escape: close the top popup, then a top-bar window. Not while the Welcome
            // back report hides them.
            if (Input.GetKeyDown(KeyCode.Escape) && !AwayReportUp && !Popup.CloseTop(app) && current == gameScreen) gameScreen.CloseWindow();
#endif
            // Each step is guarded: one that throws every frame (a bad save tripping a panel) must not stop the rest,
            // above all the keep doors, which would otherwise stay shut over a running game.
            var game = current == gameScreen ? Runner.Game : null;
            RunTimers(); // guards each timer itself
            try { UpdateOrientation(); UpdateSafeArea(); } catch (Exception e) { Report(e); }
            app.EnableInClassList("away-open", AwayReportUp); // hides what would cover the report (modal.uss)
            try { skin.Apply(game); PlayerLook.Apply(game); PlayerLook.Pulse(Time.unscaledTime); } catch (Exception e) { Report(e); }
            try { fx.Tick(game); } catch (Exception e) { Report(e); }
            try { cursor.Tick(game); } catch (Exception e) { Report(e); }
            try { Carousel.TickAll(Time.unscaledDeltaTime); } catch (Exception e) { Report(e); } // every screen's lists, the profile picker's included
            try { if (current != null) current.Refresh(); } catch (Exception e) { Report(e); }
            try { transitions.Tick(); } catch (Exception e) { Report(e); }
            try { HoverCard.Tick(); } catch (Exception e) { Report(e); }
            try { LoopSheets.Tick(); } catch (Exception e) { Report(e); } // after the screens: what they show has played
            try { magnifier.Tick(); } catch (Exception e) { Report(e); } // after the orientation switch, which it follows
        }

        /// <summary>
        /// Logs an exception from the frame loop, each distinct one once (it would repeat every frame), and shows it
        /// as a toast so a tester on a phone or tablet (no console) can screenshot it.
        /// </summary>
        public static void Report(Exception e)
        {
            string key = e.GetType().Name + e.Message + e.StackTrace;
            if (!reported.Add(key)) return;
            Debug.LogException(e);
            if (ErrorShown != null) ErrorShown("UI error (please screenshot): " + e.GetType().Name + ": " + e.Message + "\n" + TopFrames(e.StackTrace, 3));
        }
        static readonly HashSet<string> reported = new HashSet<string>();

        /// <summary>Where <see cref="Report"/> shows errors (the game screen's toasts).</summary>
        public static event Action<string> ErrorShown;

        static string TopFrames(string trace, int n)
        {
            if (string.IsNullOrEmpty(trace)) return "";
            var lines = trace.Split('\n');
            var sb = new System.Text.StringBuilder();
            for (int i = 0; i < lines.Length && i < n; i++) sb.Append(lines[i].Trim()).Append('\n');
            return sb.ToString().TrimEnd();
        }

        void RunTimers()
        {
            float now = Time.unscaledTime;
            for (int i = timers.Count - 1; i >= 0; i--)
            {
                if (timers[i].Key > now) continue;
                var a = timers[i].Value;
                timers.RemoveAt(i);
                try { a(); } catch (Exception e) { Report(e); }
            }
        }

        void UpdateOrientation()
        {
            // Landscape: a logical canvas 900 px tall, portrait: 480 px wide, less or more with Settings.TextSize (UiScale).
            // Narrow (4:3, 16:10): the top bar is slimmed. Short (3:4 tablets upright): the screens are squeezed.
            var c = UiScale.For(Screen.width, Screen.height, Settings.TextSize);
            bool p = c.Portrait, n = c.Narrow;
            if (n != narrow) { narrow = n; app.EnableInClassList("narrow", n); }
            bool s = c.Short;
            if (s != shortScreen) { shortScreen = s; app.EnableInClassList("short-screen", s); }
            if (canvasSide != c.Side || portrait != p) // match: portrait goes by the width alone, landscape by the height
            {
                canvasSide = c.Side;
                panelSettings.referenceResolution = p ? new Vector2Int(c.Side, c.Side * 2) : new Vector2Int(1600, c.Side);
            }
            if (portrait == p) return;
            portrait = p;
            panelSettings.match = p ? 0f : 1f;
            app.EnableInClassList("portrait", p);
            portraitNow = p;
            app.Query(className: "bleed").ForEach(ApplyBleed);
            if (gameScreen != null) gameScreen.SetPortrait(p);
        }

        /// <summary>
        /// Keeps the app inside <see cref="Screen.safeArea"/> so a camera hole, notch or rounded corner never covers
        /// content. Insets are converted from screen pixels to panel units (the panel is scaled to the screen).
        /// </summary>
        void UpdateSafeArea()
        {
            Rect s = Screen.safeArea;
            float w = docRoot.layout.width;
            if (Screen.width <= 0 || Screen.height <= 0 || float.IsNaN(w) || w <= 0) return;
            if (s.x == safeArea.x && s.y == safeArea.y && s.width == safeArea.width && s.height == safeArea.height && w == safeWidth) return;
            safeArea = s;
            safeWidth = w;
            float k = w / Screen.width;
            // Screen.safeArea has its origin at the bottom-left.
            insetL = Mathf.Max(0f, s.x) * k;
            insetR = Mathf.Max(0f, Screen.width - s.xMax) * k;
            insetT = Mathf.Max(0f, Screen.height - s.yMax) * k;
            insetB = Mathf.Max(0f, s.y) * k;
            app.style.left = insetL;
            app.style.right = insetR;
            app.style.top = insetT;
            app.style.bottom = insetB;
            app.Query(className: "bleed").ForEach(ApplyBleed);
        }

        void OnDestroy() { timers.Clear(); Application.lowMemory -= LowMemory; }
    }
}
