using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The equipped Background cosmetic behind the content area: its scene (Art/Backgrounds/&lt;id&gt;, 640x420, drawn at
    /// "cover") and, for the ones that move, its loop over it (Art/BackdropFx/cosmetic_&lt;id&gt;, played by
    /// <see cref="BackdropFx"/>). Made by Tools/ArtGen backgrounds.py. Portrait shows the part of the scene USS picks
    /// (".portrait .bg_... .bg-scene"). While one is worn it takes the place of the pages' own backdrops
    /// (<see cref="PageBackdrops"/>). Purely visual: reads the equipped id, never Game rules.
    /// </summary>
    public sealed class BackgroundScene
    {
        /// <summary>A bought background is on (not Plain stone).</summary>
        public static bool Worn { get; private set; }

        readonly VisualElement content, box;
        BackdropFx fx;
        string shown;

        /// <summary>Static state survives play mode when domain reload is off: start each run clean.</summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetWorn() { Worn = false; }

        public BackgroundScene(VisualElement content)
        {
            this.content = content;
            box = Ui.Div("bg-scene-box");
            box.pickingMode = PickingMode.Ignore;
        }

        /// <summary>Every frame before the pages' Refresh (they ask <see cref="PageBackdrops"/>); null: no profile open.</summary>
        public void Tick(Game game)
        {
            var def = game != null ? game.EquippedCosmetic(CosmeticSlot.Background) : null;
            string id = def != null && !def.IsDefault ? def.Id : null;
            if (id != shown) Show(id);
            if (id == null) return;
            if (box.parent != content) content.Insert(0, box); // the content area is emptied when a profile opens
            if (fx != null) fx.Tick(Time.unscaledDeltaTime);
        }

        void Show(string id)
        {
            shown = id;
            Worn = id != null;
            content.EnableInClassList("has-scene", Worn);
            // A new layer each time: LoopSheets takes the old loop's sheet back once it hasn't played for a while.
            box.Clear();
            fx = null;
            if (id == null) { box.RemoveFromHierarchy(); return; }
            var scene = Ui.Div("bg-scene");
            scene.pickingMode = PickingMode.Ignore;
            var still = Art.Load("Backgrounds", id);
            if (still != null) scene.style.backgroundImage = new StyleBackground(still);
            box.Add(scene);
            fx = BackdropFx.For(scene, "cosmetic_" + id);
        }
    }

    /// <summary>Whether pages show the scene of their own behind them (skills, Combat, Daily tasks, Quests, the Bank, the Shop, the Trading Post, the
    /// Reaper's Hall): not while a
    /// Background cosmetic is worn, which shows on every page instead. The work scenes and fights at the top of a page
    /// aren't backdrops and always show.</summary>
    public static class PageBackdrops
    {
        public static bool On { get { return Settings.SkillBackdrops && !BackgroundScene.Worn; } }
    }
}
