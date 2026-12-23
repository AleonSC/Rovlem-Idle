using System.Collections.Generic;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Node scenes in "living light" (Settings.LivingBackdrops): Fishing's spot waters (Tools/ArtGen living_spots.py; brighter
    /// than their stills, SkillPanel.BrightPlaces), Woodcutting's trees (living_trees.py), Foraging's plants (living_forage.py) and Thieving's jobs (living_thieving.py, as bright as the trees'
    /// places; these have no stills, so with the setting off a job keeps the alley), Hunter's lands (hunt_backdrops.py), Divination's places (living_divining.py), and the quest steps with a place of their own in any skill (living_quests.py). While the setting is on, the scene of the node you work plays as a loop
    /// (Art/BackdropFx "&lt;skill&gt;_living_&lt;scene&gt;", the scene named as its still is: the node's own, else its
    /// group's, as Art/Underwater names a water) on the scene layer in place of its still, under the light from above
    /// and the fish, with its blur from Art/LivingBackdrops ("&lt;skill&gt;_&lt;scene&gt;_blur"). It cross-fades with the
    /// layer like the still does. A node without a loop keeps its still.
    /// </summary>
    public sealed partial class SkillPanel
    {
        sealed class SpotLoop
        {
            public VisualElement Host;
            public BackdropFx Fx;
            public UnityEngine.Texture2D Blur;
        }

        /// <summary>Per scene layer: the loops made so far by scene name (null: that scene has none).</summary>
        Dictionary<string, SpotLoop>[] spotLoops;
        readonly SpotLoop[] spotOn = new SpotLoop[2];

        /// <summary>From BuildLiving: a skill with node scenes and living art can have node loops.</summary>
        void BuildLivingSpots()
        {
            if (sceneLayers == null) return;
            spotLoops = new[] { new Dictionary<string, SpotLoop>(), new Dictionary<string, SpotLoop>() };
        }

        /// <summary>The spot loop for a node on scene layer i, made on first use, or null when it has none.</summary>
        SpotLoop SpotFor(int i, NodeDef n)
        {
            if (n == null) return null;
            var s = SpotNamed(i, n.Id);
            if (s == null && n.Group != null && skill.Id == "fishing") s = SpotNamed(i, n.Group.ToLowerInvariant()); // asked every frame: Mining's rocks have none
            if (s == null && (skill.Id == Bait.SkillId || skill.Id == Omens.SkillId)) s = SpotNamed(i, SceneFile(n)); // a land, or a wisp's place
            return s;
        }

        SpotLoop SpotNamed(int i, string scene)
        {
            SpotLoop s;
            if (spotLoops[i].TryGetValue(scene, out s)) return s;
            var host = Ui.Div("living-look");
            host.pickingMode = PickingMode.Ignore;
            var fx = BackdropFx.For(host, skill.Id + "_living_" + scene);
            if (fx != null)
            {
                sceneLayers[i].Insert(0, host); // under the light from above (and Fishing's fish)
                Ui.Show(host, false);
                s = new SpotLoop { Host = host, Fx = fx, Blur = Art.Load("LivingBackdrops", skill.Id + "_" + scene + "_blur") };
                if (s.Blur != null) s.Blur.filterMode = UnityEngine.FilterMode.Bilinear;
            }
            spotLoops[i][scene] = s;
            return s;
        }

        /// <summary>With the setting on, whether node n has a loop (made on the layer it would fade into).</summary>
        bool HasSpotLoop(NodeDef n)
        {
            return livingShown == 1 && spotLoops != null && SpotFor(1 - sceneOn, n) != null;
        }

        /// <summary>Scene layer i now shows node n's scene (null: the base scene): with the setting on, its loop plays
        /// there in place of the still (and its blur on the cards); otherwise the still, as FadeTo set it.</summary>
        void ShowSpotLoop(int i, NodeDef n)
        {
            if (spotLoops == null) return;
            var s = livingShown == 1 ? SpotFor(i, n) : null;
            foreach (var kv in spotLoops[i])
                if (kv.Value != null) Ui.Show(kv.Value.Host, kv.Value == s);
            spotOn[i] = s;
            if (s == null)
            {
                if (n != null && NodeScene(n) != null) // the setting went off: back to the still
                {
                    sceneLayers[i].style.backgroundImage = new StyleBackground(NodeScene(n));
                    var still = NodeBlur(n);
                    foreach (var b in blurs) Layer(b, i).style.backgroundImage = new StyleBackground(still != null ? still : blurTex);
                }
                return;
            }
            sceneLayers[i].style.backgroundImage = new StyleBackground(ClearTex);
            if (s.Blur != null) foreach (var b in blurs) Layer(b, i).style.backgroundImage = new StyleBackground(s.Blur);
        }

        /// <summary>Plays the spot loops on the layers that show (the outgoing one only while it fades).</summary>
        void TickSpotLoops(float dt)
        {
            if (spotLoops == null) return;
            if (spotOn[sceneOn] != null) spotOn[sceneOn].Fx.Tick(dt);
            if (sceneFade < 1f && spotOn[1 - sceneOn] != null) spotOn[1 - sceneOn].Fx.Tick(dt);
        }

        void TintSpotLoops(UnityEngine.Color tint)
        {
            for (int i = 0; i < 2; i++) if (spotOn[i] != null) spotOn[i].Fx.Tint(LayerTint(i, tint));
        }
    }
}
