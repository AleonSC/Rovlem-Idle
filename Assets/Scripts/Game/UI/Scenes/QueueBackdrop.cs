using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The scene behind the Queue page: the running step's own place, cross-fading as you walk into the next one
    /// (<see cref="QueueStrip.Shown"/>). A tree, plant, beast's land, fishing water, theft or quest step has its own, a voyage its
    /// sea, a fight its area or dungeon; any other step shows its skill's. The same art as those pages, at their strength:
    /// living light (Settings.LivingBackdrops) or the stills; none with Settings.SkillBackdrops off or a Background cosmetic worn
    /// (<see cref="PageBackdrops"/>), or while nothing runs. Display only.
    /// </summary>
    public sealed class QueueBackdrop
    {
        const float FadeSeconds = 1.1f, Bright = 0.45f, Still = 0.2f; // as SkillPanel's places and its plain stills

        sealed class Layer
        {
            public VisualElement Wide, Tall, El; // El: the one that shows
            public BackdropFx Fx;
            public LivingLooks Looks;
            public SailingBackdrop Sea;
            public NodeDef Voyage;
            public bool OwnLight; // a place of its own: takes half the hour's tint (SkillPanel.PlaceTint)
            public bool Tinted;
            public float Strength, Shown = -1f;
        }

        readonly Game game;
        readonly VisualElement host;
        readonly Layer[] layers = new Layer[2];
        int front;
        float fade = 1f, outFrom;
        string shown, keyedAs;
        QueueEntry keyed;
        Throttle check;
        bool portrait, living, on, built;

        /// <summary>Adds its (hidden) layer at the back of <paramref name="page"/>.</summary>
        public QueueBackdrop(Game game, VisualElement page)
        {
            this.game = game;
            host = Ui.Div("queue-backdrop", "has-tall-backdrop", "themed");
            host.pickingMode = PickingMode.Ignore;
            Ui.Show(host, false);
            page.Insert(0, host);
        }

        public void SetPortrait(bool now) { portrait = now; built = false; }

        /// <summary>Per frame: shows the step's scene (null: none), fading over from the last one.</summary>
        public void Refresh(QueueEntry step, float dt)
        {
            bool show = PageBackdrops.On && step != null;
            if (show != on)
            {
                on = show;
                Ui.Show(host, on);
                built = false;
                if (!on) { Remove(0); Remove(1); }
            }
            if (!on) return;
            if (step != keyed || living != Settings.LivingBackdrops || check.Due(1f)) { keyed = step; keyedAs = KeyOf(step); } // now and then: the patron, the house
            string key = keyedAs;
            if (!built || living != Settings.LivingBackdrops) // first look, turned upright, or the setting changed: no fade
            {
                built = true;
                living = Settings.LivingBackdrops;
                shown = key;
                fade = 1f;
                Remove(1 - front);
                Fill(front, step);
            }
            else if (key != shown)
            {
                shown = key;
                outFrom = Smooth(fade);
                front = 1 - front;
                fade = 0f;
                Fill(front, step);
            }
            if (fade < 1f)
            {
                fade = Math.Min(1f, fade + Math.Min(dt, 0.1f) / FadeSeconds);
                if (fade >= 1f) Remove(1 - front);
            }
            float k = Smooth(fade);
            Fade(layers[front], k);
            Fade(layers[1 - front], outFrom * (1f - k));
            try { foreach (var l in layers) Play(l, dt); }
            catch (Exception e) { UiRoot.Report(e); }
        }

        /// <summary>What decides the scene: a change of it fades to the new one.</summary>
        string KeyOf(QueueEntry e)
        {
            if (e.IsCombat) return "combat:" + (e.DungeonId ?? AreaId(e));
            var n = NodeOf(e);
            if (e.SkillId == "sailing") return "sailing:" + (Voyage(n) != null ? SailingBackdrop.SceneOf(n) : "");
            string own = OwnScene(n);
            return own != null ? e.SkillId + ":" + own : LivingKey(e.SkillId);
        }

        string AreaId(QueueEntry e) { var a = game.Content.AreaOf(e.MonsterId); return a != null ? a.Id : null; }

        NodeDef NodeOf(QueueEntry e) { var s = game.Content.Skill(e.SkillId); return s != null ? s.Node(e.NodeId) : null; }

        static NodeDef Voyage(NodeDef n) { return n != null && n.Group != ContentDb.DockChores ? n : null; }

        /// <summary>The node's own scene's name, as its art is named, or null: it shows the skill's.</summary>
        string OwnScene(NodeDef n)
        {
            if (n == null) return null;
            if (Settings.LivingBackdrops)
            {
                if (HasLoop(n.SkillId + "_living_" + n.Id)) return n.Id;
                if (n.SkillId == "fishing" && n.Group != null && HasLoop("fishing_living_" + n.Group.ToLowerInvariant())) return n.Group.ToLowerInvariant();
                if (n.SkillId == Bait.SkillId && n.QuestId == null && HasLoop("hunter_living_" + n.Group.ToLowerInvariant())) return n.Group.ToLowerInvariant();
            }
            if (SkillPanel.NodeScene(n) == null) return null;
            bool shared = n.QuestId == null && n.Group != null && (n.SkillId == Bait.SkillId || n.SkillId == "fishing" && Art.Load("Underwater", n.Id) == null);
            return shared ? n.Group.ToLowerInvariant() : n.Id; // a land's beasts, a water's spots
        }

        static readonly System.Collections.Generic.Dictionary<string, bool> loops = new System.Collections.Generic.Dictionary<string, bool>();

        /// <summary>Whether there is such a loop (remembered: asked every frame).</summary>
        static bool HasLoop(string id)
        {
            bool has;
            if (!loops.TryGetValue(id, out has)) loops[id] = has = Resources.Load<TextAsset>("Art/BackdropFx/" + id) != null;
            return has;
        }

        /// <summary>The skill's loop: Construction's by the house's stage, Devotion's by your patron (as SkillPanel.LivingKey).</summary>
        string LivingKey(string skillId)
        {
            if (skillId == Home.SkillId) return skillId + "_living_s" + Home.BuildStage(game.State.Level(skillId));
            if (skillId == Devotion.SkillId) return skillId + "_living_" + (game.State.Patron ?? "none");
            return skillId + "_living";
        }

        // ---------------- The layers ----------------

        void Remove(int i)
        {
            var l = layers[i];
            layers[i] = null;
            if (l == null) return;
            l.Wide.RemoveFromHierarchy();
            l.Tall.RemoveFromHierarchy();
        }

        void Fill(int i, QueueEntry e)
        {
            Remove(i);
            var l = new Layer { Wide = Ui.Div("node-backdrop"), Tall = Ui.Div("node-backdrop-tall") };
            l.Wide.pickingMode = l.Tall.pickingMode = PickingMode.Ignore;
            layers[i] = l;
            host.Add(l.Wide); // over the one fading out
            host.Add(l.Tall);
            l.El = portrait ? l.Tall : l.Wide;
            if (e.IsCombat) Combat(l, e.DungeonId ?? AreaId(e));
            else Skill(l, e);
            l.El.style.opacity = 0f;
        }

        void Combat(Layer l, string id)
        {
            l.Strength = Bright;
            if (id == null) return;
            if (living) l.Fx = BackdropFx.For(l.El, "combat_living_" + id + (portrait ? "_portrait" : ""));
            if (l.Fx == null) Picture(l, Art.Load("CombatBackdrops", id + (portrait ? "_tall" : "")));
        }

        void Skill(Layer l, QueueEntry e)
        {
            var n = NodeOf(e);
            string id = e.SkillId, own = OwnScene(n);
            l.Strength = Bright;
            if (id == "sailing" && !portrait)
            {
                l.El.AddToClassList("bright-backdrop"); // its own veil is its strength (.backdrop-veil)
                l.Sea = new SailingBackdrop(l.El);
                l.Voyage = n;
                l.Strength = 1f;
                return;
            }
            l.Tinted = SkillPanel.ArtScenes(id) != null || id == "fishing"; // the hour's light through leaves or water (SkillPanel.LightWater)
            l.OwnLight = l.Tinted && id != "fishing";
            if (living)
            {
                string end = portrait ? "_portrait" : "";
                if (own != null && !portrait) l.Fx = BackdropFx.For(l.El, id + "_living_" + own); // the upright ones are the skill's only
                if (l.Fx == null && (own == null || portrait || SkillPanel.NodeScene(n) == null))
                {
                    if (id == "herblore") l.Fx = BackdropFx.For(l.El, "herblore_living_brew" + end);
                    if (l.Fx == null) l.Fx = BackdropFx.For(l.El, LivingKey(id) + end);
                    if (l.Fx == null) l.Looks = LivingLooks.For(l.El, id == "sailing" ? "sailing_" + SailingBackdrop.SceneOf(Voyage(n)) : id, end);
                }
                if (l.Fx != null || l.Looks != null) return;
            }
            if (portrait)
            {
                l.Strength = Still;
                Picture(l, Art.Load("BackdropsPortrait", id));
                return;
            }
            var scene = n != null ? SkillPanel.NodeScene(n) : null;
            if (scene == null || id == "fishing" && n.QuestId == null) l.Strength = Still;
            if (scene == null && id == Devotion.SkillId) scene = Art.Load("Backdrops", Devotion.BackdropId(Devotion.Patron(game.Content, game.State)));
            if (scene == null) scene = Art.Load("Backdrops", id);
            Picture(l, scene);
        }

        static void Picture(Layer l, Texture2D tex)
        {
            if (tex != null) l.El.style.backgroundImage = new StyleBackground(tex);
        }

        void Play(Layer l, float dt)
        {
            if (l == null) return;
            if (l.Sea != null)
            {
                bool chore = l.Voyage != null && Voyage(l.Voyage) == null;
                l.Sea.Tick(dt, chore ? null : l.Voyage, SailingBackdrop.VesselOf(l.Voyage), chore ? l.Voyage.Id : null);
            }
            if (l.Looks != null) l.Looks.Tick(dt);
            if (l.Tinted)
            {
                Color tint, glow;
                DayLight.Underwater(out tint, out glow);
                tint = Color.Lerp(tint, Color.white, l.OwnLight ? 0.5f : 0f);
                tint = new Color(Mathf.Round(tint.r * 64f) / 64f, Mathf.Round(tint.g * 64f) / 64f, Mathf.Round(tint.b * 64f) / 64f, 1f);
                if (l.Fx != null) l.Fx.Tint(tint);
                else SceneKit.Tint(l.El, tint);
            }
            if (l.Fx != null) l.Fx.Tick(dt);
        }

        static float Smooth(float t) { return t * t * (3f - 2f * t); }

        static void Fade(Layer l, float k)
        {
            if (l == null || k == l.Shown) return;
            l.Shown = k;
            if (l.Looks != null) { l.Looks.Strength = l.Strength * k; l.El.style.opacity = 1f; } // two looks at once: faded one by one (LivingLooks.Strength)
            else l.El.style.opacity = l.Strength * k;
        }
    }
}
