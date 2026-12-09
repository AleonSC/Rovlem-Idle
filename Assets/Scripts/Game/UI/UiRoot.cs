using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Builds the UI Toolkit document at runtime (no scene or asset setup needed), switches between
    /// the profile screen and the game screen, and flips the layout to portrait on tall screens.
    /// Styles: Resources/UI/Rovlem.uss. Theme: Resources/UI/RovlemTheme.tss.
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
        Skin skin;
        CosmeticFx fx;
        CursorSkin cursor;
        Transitions transitions;
        Panel current;
        bool? portrait;
        bool narrow, shortScreen;
        VisualElement root;
        Rect safeArea;
        Vector2 safeSize;

        GameRunner Runner { get { return GameRunner.Instance; } }

        void Start()
        {
            panelSettings = ScriptableObject.CreateInstance<PanelSettings>();
            panelSettings.themeStyleSheet = Resources.Load<ThemeStyleSheet>("UI/RovlemTheme");
            panelSettings.scaleMode = PanelScaleMode.ScaleWithScreenSize;
            panelSettings.screenMatchMode = PanelScreenMatchMode.MatchWidthOrHeight;

            // UIDocument reads its PanelSettings on enable, so set it up on an inactive object first.
            var go = new GameObject("UI");
            go.SetActive(false);
            go.transform.SetParent(transform);
            var doc = go.AddComponent<UIDocument>();
            doc.panelSettings = panelSettings;
            go.SetActive(true);

            root = doc.rootVisualElement;
            var sheet = Resources.Load<StyleSheet>("UI/Rovlem");
            if (sheet != null) root.styleSheets.Add(sheet);
            else Debug.LogError("[UI] Resources/UI/Rovlem.uss not found");

            app = Ui.Div("app");
            root.Add(app);
            skin = new Skin(app);
            fx = new CosmeticFx(app);
            HoverCard.Install(app); // inside .app so the colour theme reaches it
            cursor = new CursorSkin(root, app);

            // F1 = dev tools. Keyboard events go to the focused element, or the panel root when nothing has focus.
            var keys = root.panel != null ? root.panel.visualTree : root;
            keys.RegisterCallback<KeyDownEvent>(e => { if (e.keyCode == KeyCode.F1) ToggleDev(); }, TrickleDown.TrickleDown);
            // Every button clicks (one listener for the whole UI).
            root.RegisterCallback<ClickEvent>(e =>
            {
                for (var ve = e.target as VisualElement; ve != null; ve = ve.parent)
                    if (ve is Button || ve.ClassListContains("chip") || ve.ClassListContains("switch") || ve.ClassListContains("volume-seg"))
                    {
                        if (AudioManager.Instance != null) AudioManager.Instance.Play("click", 0.5f, 0.05f);
                        return;
                    }
            }, TrickleDown.TrickleDown);

            transitions = new Transitions(Runner);
            app.Add(transitions.Root);
            profileScreen = new ProfileScreen(Runner, transitions);
            gameScreen = new GameScreen(Runner);
            Runner.GameLoaded += g => ShowGame();
            Runner.GameUnloaded += ShowProfiles;
            if (Runner.Game != null) ShowGame(); else { ShowProfiles(); transitions.PlaySplash(); }
        }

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
            transitions.Root.BringToFront(); // transitions stay over every screen
            panel.OnShow();
        }

        int devToggledFrame = -1;

        void ToggleDev()
        {
            if (devToggledFrame == Time.frameCount) return; // UI event and Input both saw the same press
            devToggledFrame = Time.frameCount;
            if (current == gameScreen) gameScreen.ToggleDev();
        }

        void Update()
        {
#if ENABLE_LEGACY_INPUT_MANAGER
            if (Input.GetKeyDown(KeyCode.F1)) ToggleDev();
#endif
            RunTimers();
            UpdateOrientation();
            UpdateSafeArea();
            skin.Apply(current == gameScreen ? Runner.Game : null);
            fx.Tick(current == gameScreen ? Runner.Game : null);
            cursor.Tick(current == gameScreen ? Runner.Game : null);
            Carousel.TickAll(Time.unscaledDeltaTime); // every screen's lists, the profile picker's included
            if (current != null) current.Refresh();
            transitions.Tick();
            HoverCard.Tick();
        }

        void RunTimers()
        {
            float now = Time.unscaledTime;
            for (int i = timers.Count - 1; i >= 0; i--)
            {
                if (timers[i].Key > now) continue;
                var a = timers[i].Value;
                timers.RemoveAt(i);
                a();
            }
        }

        void UpdateOrientation()
        {
            bool p = Screen.height > Screen.width;
            // Landscape canvas is 900 px tall, so its width is 900 x aspect: under 1500 (4:3, 16:10) the top bar is slimmed.
            bool n = !p && Screen.height > 0 && Screen.width * 900f / Screen.height < 1500f;
            if (n != narrow) { narrow = n; app.EnableInClassList("narrow", n); }
            // Portrait canvas is 480 px wide, so its height is 480 / aspect: under 760 (3:4 tablets) the screens are squeezed.
            bool s = p && Screen.width > 0 && Screen.height * 480f / Screen.width < 760f;
            if (s != shortScreen) { shortScreen = s; app.EnableInClassList("short-screen", s); }
            if (portrait == p) return;
            portrait = p;
            // Landscape: 900 px tall logical canvas. Portrait phone: 480 px wide logical canvas.
            panelSettings.referenceResolution = p ? new Vector2Int(480, 960) : new Vector2Int(1600, 900);
            panelSettings.match = p ? 0f : 1f;
            app.EnableInClassList("portrait", p);
            if (gameScreen != null) gameScreen.SetPortrait(p);
        }

        /// <summary>
        /// Keeps the UI clear of camera cutouts, rounded corners and system bars (phones with a punch-hole camera):
        /// insets .app by the gap between the screen and Screen.safeArea, converted to panel units.
        /// </summary>
        void UpdateSafeArea()
        {
            var area = Screen.safeArea;
            var size = new Vector2(root.layout.width, root.layout.height);
            if (area.Equals(safeArea) && size.x == safeSize.x && size.y == safeSize.y) return;
            if (Screen.width <= 0 || Screen.height <= 0 || float.IsNaN(size.x) || size.x <= 0) return;
            safeArea = area;
            safeSize = size;
            float sx = size.x / Screen.width, sy = size.y / Screen.height;
            // safeArea's origin is the bottom-left corner.
            app.style.left = Mathf.Max(0f, area.x) * sx;
            app.style.right = Mathf.Max(0f, Screen.width - area.xMax) * sx;
            app.style.top = Mathf.Max(0f, Screen.height - area.yMax) * sy;
            app.style.bottom = Mathf.Max(0f, area.y) * sy;
        }

        void OnDestroy() { timers.Clear(); }
    }
}
