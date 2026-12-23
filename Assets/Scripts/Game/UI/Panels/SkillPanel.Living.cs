using System;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// "Living light" backdrops (Settings.LivingBackdrops; Tools/ArtGen living_backdrops.py): a skill's own scene drawn
    /// as one whole-scene loop (Art/BackdropFx "&lt;skill&gt;_living", tall "&lt;skill&gt;_living_portrait", or per look and
    /// "..._&lt;look&gt;_portrait" for the looks skills; card blurs
    /// in Art/LivingBackdrops). Woodcutting, Foraging, Fishing, Mining and Fletching have one (and each fishing spot's water and each tree's forest, SkillPanel.LivingSpots); Farming and Husbandry have one per
    /// time of day instead (living_looks.py), cross-faded by the hour (LivingLooks). The loop plays on its own layer over the
    /// scene layers (Fishing's under them, under the fish); while it is on, the base scene layer is clear (so no pixel is drawn twice under the backdrop's opacity),
    /// a node's own scene still cross-fades in while you work it and the loop fades out with the same timing. The
    /// setting swaps live, change-only, and the still art stays as it is.
    /// </summary>
    public sealed partial class SkillPanel
    {
        VisualElement livingLayer, livingTallHost;
        /// <summary>The boxes the loops play in. A box carries its loop's strength and what it stands in is at full opacity
        /// (or the fade to a node's scene): UI Toolkit fades each child by its parent's opacity on its own, so two loops in a
        /// parent at 45% would show at 70%.</summary>
        VisualElement livingEl, livingTallEl;
        BackdropFx livingFx, livingTallFx;
        /// <summary>Herblore's brewing loop ("&lt;skill&gt;_living_brew", tall "..._portrait"): over the idle loop, faded in
        /// while one of the skill's recipes is worked (brewVis), as a node's scene fades in, the idle one fading out under it
        /// so the two never show stronger than one (FadeBrew).</summary>
        VisualElement brewEl, brewTallEl;
        BackdropFx brewFx, brewTallFx;
        float brewVis, brewOpacity = -1f;
        LivingLooks livingLooks, livingTallLooks;
        /// <summary>How strong the living loop shows. Woodcutting's forest is as bright as its trees' own places, so starting
        /// a tree changes the place and not the brightness, and Fishing's open water (as its spots' waters), Foraging's tent, Hunter's woods, Mining's cavern, Construction's house,
        /// Crafting's and Fletching's workshops, Farming's farm, Husbandry's barn, Cooking's pantry, Inscription's library, Herblore's cellar
        /// (brewing or not), Smithing's lava works, Arcana's sanctum, Divination's rift, Thieving's alley and Devotion's temple as bright as they are (the owner's picks); their cards' blurs stay as over the still scene.</summary>
        float LivingStrength { get { return LivingBright ? PlaceOpacity : BackdropOpacity; } }
        bool LivingBright { get { return skill.Id == "woodcutting" || skill.Id == "fishing" || skill.Id == "foraging" || skill.Id == Bait.SkillId || skill.Id == "mining" || skill.Id == "crafting" || skill.Id == "farming" || skill.Id == "herblore"
            || skill.Id == "husbandry" || skill.Id == "cooking" || skill.Id == "inscription" || skill.Id == "smithing" || skill.Id == "fletching" || skill.Id == "thieving" || skill.Id == Home.SkillId || skill.Id == Wells.SkillId || skill.Id == Omens.SkillId || skill.Id == Devotion.SkillId; } }
        /// <summary>Husbandry: the cat on its round over the living barn (null otherwise).</summary>
        BarnCat barnCat;
        UnityEngine.Texture2D stillTex, stillBlurTex, stillTallTex, stillTallBlurTex, livingBlurTex, livingTallBlurTex;
        int livingShown = -1;
        /// <summary>The node area is built and the loop isn't yet: it's built (and its big textures loaded) only the first
        /// time the page shows with the setting on, so with it off (the default) none of it loads.</summary>
        bool livingCanBuild;
        UnityEngine.Texture2D livingTallArt;
        float livingVis = 1f, livingOpacity = -1f;
        static UnityEngine.Texture2D clearTex;

        /// <summary>Foraging's living tent is showing: it has a light of its own (a sunset, living_tent.py), so it takes half
        /// the hour's tint, as a tree's own place does; so do Hunter's woods and Divination's rift. Or Fishing's living open water: the light from above on it is as
        /// strong as on a spot's water.</summary>
        bool BasePlace { get { return (skill.Id == "foraging" || skill.Id == "fishing" || skill.Id == Bait.SkillId || skill.Id == Omens.SkillId) && livingShown == 1; } }

        /// <summary>A skill without node scenes is showing its living loop: its still backdrop (and the still's own fx,
        /// which then don't tick) is hidden.</summary>
        bool LivingHidesStill { get { return HasLiving && sceneLayers == null && livingShown == 1; } }

        bool HasLiving { get { return livingFx != null || livingLooks != null; } }

        /// <summary>A 1x1 clear texture: the base scene layer while the living loop shows over it.</summary>
        static UnityEngine.Texture2D ClearTex
        {
            get
            {
                if (clearTex == null)
                {
                    clearTex = new UnityEngine.Texture2D(1, 1, UnityEngine.TextureFormat.RGBA32, false);
                    clearTex.SetPixels32(new[] { new UnityEngine.Color32(0, 0, 0, 0) });
                    clearTex.Apply(false);
                }
                return clearTex;
            }
        }

        /// <summary>From RefreshLiving the first time the setting is on (the scene layers, the tall scene and the blurs
        /// exist by then): adds the loop's layers when the skill has living art (nothing otherwise).</summary>
        void BuildLiving(UnityEngine.Texture2D tallTex)
        {
            if (backdrop == null) return;
            var layer = Ui.Div("node-backdrop", "living-backdrop");
            layer.pickingMode = PickingMode.Ignore;
            livingVariant = LivingVariantNow();
            livingEl = LoopBox(layer, LivingKey, LivingStrength, out livingFx);
            if (livingFx == null) livingLooks = LivingLooks.For(layer, skill.Id); // Farming, Husbandry, Cooking: one per look
            if (!HasLiving) return;
            if (livingLooks != null) livingLooks.Strength = LivingStrength;
            livingLayer = layer;
            if (livingFx != null) brewEl = LoopBox(layer, skill.Id + "_living_brew", 0f, out brewFx);
            BuildLivingSpots(); // Fishing's spots and Woodcutting's trees as loops too (SkillPanel.LivingSpots)
            // Over both scene layers, under the list; Fishing's goes under them, so the spot's fish swim over it.
            // A skill without node scenes (Fletching, Arcana, Farming, Husbandry, Cooking, Crafting): just over the still backdrop, which hides while the loop shows.
            int at = sceneLayers == null ? nodeArea.IndexOf(backdrop) + 1
                : swimmers != null ? nodeArea.IndexOf(sceneLayers[0]) : nodeArea.IndexOf(sceneLayers[1]) + 1;
            nodeArea.Insert(at, livingLayer);
            if (skill.Id == "husbandry")
            {
                barnCat = new BarnCat();
                nodeArea.Insert(at + 1, barnCat.Layer);
            }
            stillTex = backdropTex;
            stillBlurTex = blurTex;
            livingBlurTex = Art.Load("LivingBackdrops", LivingBlurKey + "_blur");
            if (livingBlurTex != null) livingBlurTex.filterMode = UnityEngine.FilterMode.Bilinear;
            if (tallBackdrop != null)
            {
                var host = Ui.Div("living-tall-host");
                host.pickingMode = PickingMode.Ignore;
                livingTallEl = LoopBox(host, LivingKey + "_portrait", LivingStrength, out livingTallFx);
                if (livingTallFx == null && livingLooks != null) livingTallLooks = LivingLooks.For(host, skill.Id, "_portrait"); // upright, per look
                if (livingTallLooks != null) livingTallLooks.Strength = LivingStrength;
                if (livingTallFx != null || livingTallLooks != null)
                {
                    livingTallHost = host;
                    if (livingTallFx != null) brewTallEl = LoopBox(host, skill.Id + "_living_brew_portrait", 0f, out brewTallFx);
                    tallBackdrop.Add(host);
                    stillTallTex = tallTex;
                    stillTallBlurTex = tallBlurTex;
                    livingTallBlurTex = Art.Load("LivingBackdrops", LivingBlurKey + "_tall_blur");
                    if (livingTallBlurTex != null) livingTallBlurTex.filterMode = UnityEngine.FilterMode.Bilinear;
                }
            }
        }

        /// <summary>Adds a loop in a box of its own, showing at this strength (0: hidden until it fades in); null when it has no art.</summary>
        static VisualElement LoopBox(VisualElement host, string key, float strength, out BackdropFx fx)
        {
            var box = Ui.Div("living-look");
            box.pickingMode = PickingMode.Ignore;
            fx = BackdropFx.For(box, key);
            if (fx == null) return null;
            host.Add(box);
            SetLoop(box, strength);
            return box;
        }

        /// <summary>How strong a loop's box shows; at 0 it is hidden, so it doesn't draw.</summary>
        static void SetLoop(VisualElement box, float strength)
        {
            box.style.opacity = strength;
            Ui.Show(box, strength > 0f);
        }

        /// <summary>Per frame, before the node scene's fade: swaps between the still and the living scene when the
        /// setting changes, fades the loop out while a node's own scene shows (and back), and plays it.</summary>
        void RefreshLiving()
        {
            if (livingVariant != null && HasLiving && LivingVariantNow() != livingVariant) TearDownLiving(); // Construction built a stage further, Devotion has another patron
            if (sailing != null) { RefreshSailingTall(); return; } // wide: SailingBackdrop plays its own loops
            if (livingCanBuild && Settings.LivingBackdrops)
            {
                livingCanBuild = false;
                BuildLiving(livingTallArt);
                livingTallArt = null;
            }
            if (!HasLiving) return;
            int on = Settings.LivingBackdrops ? 1 : 0;
            if (on != livingShown)
            {
                livingShown = on;
                if (craftCat != null) craftCat.Bright = on == 1 && LivingBright;
                backdropTex = on == 1 ? ClearTex : stillTex;
                blurTex = on == 1 && livingBlurTex != null ? livingBlurTex : stillBlurTex;
                if (on == 0 && sceneNode != null && NodeScene(sceneNode) == null) // a job with only a loop (Thieving): back to the skill's scene
                {
                    sceneNode = null;
                    FadeTo(backdropTex, blurTex);
                }
                if (sceneLayers == null) // no node scenes: the still and its own fx (the farm, the barn's) hide (Mining's cart: StillFxOn)
                {
                    // Off: clear the inline value (not Visible), so the portrait rule that hides the wide still behind
                    // the tall one (skills.uss, .has-tall-backdrop) still applies.
                    if (on == 1) backdrop.style.visibility = Visibility.Hidden;
                    else backdrop.style.visibility = StyleKeyword.Null;
                    foreach (var b in blurs) b.El.style.backgroundImage = new StyleBackground(blurTex);
                }
                else
                {
                    scenePlace[sceneOn] = sceneNode != null ? BrightPlaces : BasePlace;
                    if (sceneFade >= 1f) SetSceneOpacity(sceneOn, 1f); // back to 20% for a still that shows so (mid-fade, StepFade does it)
                    if (sceneNode == null) // the base scene is the one showing (or fading in): swap it in place
                    {
                        sceneLayers[sceneOn].style.backgroundImage = new StyleBackground(backdropTex);
                        foreach (var b in blurs) Layer(b, sceneOn).style.backgroundImage = new StyleBackground(blurTex);
                    }
                }
                if (livingTallHost != null)
                {
                    tallBackdrop.style.backgroundImage = new StyleBackground(on == 1 ? ClearTex : stillTallTex);
                    tallBackdrop.style.opacity = on == 0 ? BackdropOpacity : 1f; // the loops carry their strength themselves
                    tallBlurTex = on == 1 && livingTallBlurTex != null ? livingTallBlurTex : stillTallBlurTex;
                    foreach (var b in blurs) if (b.Tall != null) b.Tall.style.backgroundImage = new StyleBackground(tallBlurTex);
                }
                if (farm != null) { blurTintCount = -1; TintBlurs(blurTint); } // the upright glass too, or its own colours again
                ShowSpotLoop(sceneOn, sceneNode);
                ShowSpotLoop(1 - sceneOn, null);
                livingVis = sceneNode == null ? 1f : 0f;
                livingOpacity = -1f;
            }
            bool shown = on == 1 && backdropShown == 1;
            Ui.Show(livingLayer, shown);
            if (barnCat != null) Ui.Show(barnCat.Layer, shown);
            if (livingTallHost != null) Ui.Show(livingTallHost, shown);
            if (!shown) return;
            float dt = UnityEngine.Time.unscaledDeltaTime;
            float target = sceneNode == null ? 1f : 0f;
            float step = opening > 0 ? 1f : Math.Min(dt, 0.1f) / SceneFadeSeconds;
            livingVis = livingVis < target ? Math.Min(target, livingVis + step) : Math.Max(target, livingVis - step);
            float k = livingVis * livingVis * (3f - 2f * livingVis); // smoothstep, as the scene layers' fade
            if (k != livingOpacity) { livingOpacity = k; livingLayer.style.opacity = k; } // times the loop's own strength
            if (farm != null) TintBlurs(HourTint()); // the glass is the farm by day
            if (brewFx != null || brewTallFx != null) FadeBrew(step);
            try
            {
                // Only the shown one of wide and tall animates (the spot loops are wide only).
                // Once brewing is fully in, the idle loop under it is hidden.
                if (k > 0f && livingFx != null && (brewFx == null || brewVis < 1f) && WideShown) livingFx.Tick(dt);
                if (livingLooks != null && WideShown) livingLooks.Tick(dt);
                if (barnCat != null && WideShown) barnCat.Tick(dt);
                if (livingTallFx != null && (brewTallFx == null || brewVis < 1f) && TallShown) livingTallFx.Tick(dt);
                if (livingTallLooks != null && TallShown) livingTallLooks.Tick(dt);
                if (brewFx != null && brewVis > 0f && WideShown) brewFx.Tick(dt);
                if (brewTallFx != null && brewVis > 0f && TallShown) brewTallFx.Tick(dt);
                if (WideShown) TickSpotLoops(dt);
            }
            catch (Exception e) { UiRoot.Report(e); }
        }

        VisualElement sailTallHost, sailTallOld;
        LivingLooks sailTallLooks, sailTallOldLooks;
        /// <summary>The scene the portrait shows (SailingBackdrop.SceneOf), and how far it has faded in over the last one.</summary>
        string sailTallScene;
        float sailTallFade = 1f;
        int sailTallShown = -1;

        /// <summary>Sailing in portrait: the harbour or the voyage's own sea with its vessel, a loop per look
        /// ("sailing_&lt;scene&gt;_living_&lt;look&gt;_portrait", living_sailing.py) over the tall still, swapped with the setting;
        /// a voyage's scene fades in over the last (the wide scenes are SailingBackdrop's). The looks carry the backdrop's
        /// strength (LivingLooks.Strength), so neither the hour's fade nor the voyage's shows stronger halfway.</summary>
        void RefreshSailingTall()
        {
            if (livingCanBuild && Settings.LivingBackdrops && tallBackdrop != null)
            {
                livingCanBuild = false;
                stillTallTex = livingTallArt;
                stillTallBlurTex = tallBlurTex;
                livingTallArt = null;
            }
            if (stillTallTex == null) return;
            int on = Settings.LivingBackdrops ? 1 : 0;
            bool shown = on == 1 && backdropShown == 1;
            if (shown && TallShown) ShowSailingTall();
            if (sailTallLooks == null) return;
            if (on != sailTallShown)
            {
                sailTallShown = on;
                tallBackdrop.style.backgroundImage = new StyleBackground(on == 1 ? ClearTex : stillTallTex);
                tallBackdrop.style.opacity = on == 1 ? 1f : BackdropOpacity;
                BlurSailingTall();
            }
            Ui.Show(sailTallHost, shown);
            if (sailTallOld != null) Ui.Show(sailTallOld, shown);
            if (!shown || !TallShown) return;
            float dt = UnityEngine.Time.unscaledDeltaTime;
            if (sailTallFade < 1f)
            {
                sailTallFade = Math.Min(1f, sailTallFade + Math.Min(dt, 0.1f) / SceneFadeSeconds);
                float under, over;
                LivingLooks.Mix(BackdropOpacity, sailTallFade * sailTallFade * (3f - 2f * sailTallFade), out under, out over);
                sailTallLooks.Strength = over;
                if (sailTallOldLooks != null) sailTallOldLooks.Strength = under;
                if (sailTallFade >= 1f && sailTallOld != null)
                {
                    sailTallOld.RemoveFromHierarchy();
                    sailTallOld = null;
                    sailTallOldLooks = null;
                }
            }
            try
            {
                if (sailTallOldLooks != null) sailTallOldLooks.Tick(dt); // takes its strength (and keeps moving) as it fades
                sailTallLooks.Tick(dt);
            }
            catch (Exception e) { UiRoot.Report(e); }
        }

        /// <summary>Builds the scene of what you're doing now, over the one shown, when it changes. Changed again mid-fade:
        /// once that fade is done, so the scene half in doesn't jump.</summary>
        void ShowSailingTall()
        {
            var doing = game.CurrentAction as SkillAction;
            var n = doing != null && doing.Skill == skill && doing.Node.Group != ContentDb.DockChores ? doing.Node : null;
            string scene = SailingBackdrop.SceneOf(n);
            if (scene == sailTallScene || sailTallFade < 1f) return;
            sailTallScene = scene;
            var host = Ui.Div("living-tall-host");
            host.pickingMode = PickingMode.Ignore;
            var looks = LivingLooks.For(host, skill.Id + "_" + scene, "_portrait");
            if (looks == null) return; // no art: keep what shows
            if (sailTallOld != null) sailTallOld.RemoveFromHierarchy();
            sailTallOld = sailTallHost;
            sailTallOldLooks = sailTallLooks;
            sailTallHost = host;
            sailTallLooks = looks;
            sailTallFade = sailTallOld == null ? 1f : 0f;
            looks.Strength = BackdropOpacity * sailTallFade;
            tallBackdrop.Add(host);
            livingTallBlurTex = Art.Load("LivingBackdrops", skill.Id + "_" + scene + "_tall_blur");
            if (livingTallBlurTex != null) livingTallBlurTex.filterMode = UnityEngine.FilterMode.Bilinear;
            BlurSailingTall();
        }

        void BlurSailingTall()
        {
            tallBlurTex = Settings.LivingBackdrops && livingTallBlurTex != null ? livingTallBlurTex : stillTallBlurTex;
            foreach (var b in blurs) if (b.Tall != null) b.Tall.style.backgroundImage = new StyleBackground(tallBlurTex);
        }

        /// <summary>Herblore: the brewing loop fades in over the idle one while a recipe of this skill is worked, and
        /// out after, the two together as strong as one (change-only opacity; hidden at 0, so it doesn't draw or tick).</summary>
        void FadeBrew(float step)
        {
            var doing = game.CurrentAction as SkillAction;
            float target = doing != null && doing.Skill == skill ? 1f : 0f;
            brewVis = brewVis < target ? Math.Min(target, brewVis + step) : Math.Max(target, brewVis - step);
            float k = brewVis * brewVis * (3f - 2f * brewVis);
            if (k == brewOpacity) return;
            brewOpacity = k;
            if (brewEl != null) MixLoops(livingEl, brewEl, LivingStrength, k);
            if (brewTallEl != null) MixLoops(livingTallEl, brewTallEl, LivingStrength, k);
        }

        static void MixLoops(VisualElement idle, VisualElement brew, float strength, float k)
        {
            float under, over;
            LivingLooks.Mix(strength, k, out under, out over);
            SetLoop(idle, under);
            SetLoop(brew, over);
        }

        /// <summary>Which of the skill's loops shows (null: it has one): Construction's stage (Home.BuildStage, "s&lt;k&gt;"), Devotion's
        /// patron (a god id, "none" without one: living_devotion.py).</summary>
        string livingVariant;

        string LivingVariantNow()
        {
            if (skill.Id == Home.SkillId) return "s" + Home.BuildStage(game.State.Level(skill.Id));
            if (skill.Id == Devotion.SkillId)
            {
                string id = BackdropId(); // "devotion" or "devotion_<god>"
                return id.Length > skill.Id.Length + 1 ? id.Substring(skill.Id.Length + 1) : "none";
            }
            return null;
        }

        string LivingKey { get { return skill.Id + "_living" + (livingVariant != null ? "_" + livingVariant : ""); } }
        string LivingBlurKey { get { return skill.Id + (livingVariant != null ? "_" + livingVariant : ""); } }

        /// <summary>Takes the living layers away and puts the still scene back as it was, so RefreshLiving builds them
        /// again (Construction's next stage).</summary>
        void TearDownLiving()
        {
            if (livingLayer != null) livingLayer.RemoveFromHierarchy();
            if (livingTallHost != null)
            {
                livingTallHost.RemoveFromHierarchy();
                tallBackdrop.style.backgroundImage = new StyleBackground(stillTallTex);
                tallBackdrop.style.opacity = BackdropOpacity;
                tallBlurTex = stillTallBlurTex;
                foreach (var b in blurs) if (b.Tall != null) b.Tall.style.backgroundImage = new StyleBackground(tallBlurTex);
            }
            backdropTex = stillTex;
            blurTex = stillBlurTex;
            if (sceneLayers == null)
            {
                backdrop.style.visibility = StyleKeyword.Null;
                foreach (var b in blurs) b.El.style.backgroundImage = new StyleBackground(blurTex);
            }
            livingLayer = livingTallHost = null;
            livingEl = livingTallEl = brewEl = brewTallEl = null;
            livingFx = livingTallFx = brewFx = brewTallFx = null;
            brewOpacity = -1f;
            livingLooks = livingTallLooks = null;
            livingTallArt = stillTallTex;
            livingShown = -1;
            livingOpacity = -1f;
            livingCanBuild = true;
        }

        /// <summary>The time of day's tint, as the still farm's (FarmBackdrop.Tint), which rests while the loop shows.</summary>
        static UnityEngine.Color HourTint()
        {
            int a, b;
            float t;
            DayLight.LookNow(out a, out b, out t);
            return UnityEngine.Color.Lerp(DayLight.Tint[a], DayLight.Tint[b], t);
        }

        /// <summary>The hour's light on the loops, as on the scene layers (LightWater).</summary>
        void TintLiving(UnityEngine.Color tint)
        {
            var own = BasePlace ? UnityEngine.Color.Lerp(UnityEngine.Color.white, tint, PlaceTintShare) : tint;
            if (livingFx != null) livingFx.Tint(own);
            if (livingTallFx != null) livingTallFx.Tint(own);
            if (brewFx != null) brewFx.Tint(tint);
            if (brewTallFx != null) brewTallFx.Tint(tint);
            TintSpotLoops(tint);
        }
    }
}
