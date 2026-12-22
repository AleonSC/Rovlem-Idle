using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Save;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Title screen. Left column: the "LEMROV." wordmark, then one slot per profile save place. The selected adventurer's
    /// slot is a card (portrait, level tag, name plank, Continue ribbon, a trash diamond that turns it into a hold-to-delete bar); the others
    /// are rows (click to select); free places are "NEW ADVENTURER" slots (click to open a name field). Right: the adventurer, large.
    /// Backdrop: always the scene of what the selected adventurer was doing, as the skill panel's <see cref="WorkScene"/>
    /// shows it (the node's or skill's backdrop, the player swinging at the node with the same verb, tool and pace). Without scene art (idle, combat) it falls back to the
    /// keep-wall cosmetic and the standing sprite.
    /// Every adventurer is drawn in their own profile's outfit, weapon and colours (<see cref="PlayerLook"/>).
    /// Look: "Profile screen" in Lemrov.uss; portrait puts the adventurer above the column.
    /// Motion (intro, glint, drift, motes, rays, shine, the switch to another adventurer, the step back on Continue): <see cref="MenuFx"/>.
    /// </summary>
    public sealed class ProfileScreen : Panel
    {
        const string FallbackCosmetic = "bg_keep_wall";
        // Frames are 48 px (Tools/ArtGen/anim.py); the node is drawn 26 px into the worker's frame, as in WorkScene.
        const int Frame = 48, NodeOffset = 26;
        /// <summary>The swing takes the node's base action time, kept between these so it neither blurs nor drags.</summary>
        const float MinSwing = 1.2f, MaxSwing = 4f;
        /// <summary>Seconds the hold-to-delete bar must be held: long enough that a stray tap can't delete a save.</summary>
        const float HoldToDelete = 1.5f;

        readonly GameRunner runner;
        readonly Transitions transitions;
        readonly VisualElement slots;
        readonly Label error;
        readonly VisualElement menuBg;
        readonly FxPaint menuFx;
        readonly VisualElement sceneBg, sceneOld;
        readonly List<CosmeticDef> backgrounds;
        readonly VisualElement stage, figure, heroSprite;
        readonly AnimSprite worker, target;
        readonly MenuFx fx;
        string selectedId;
        string confirmDeleteId;
        bool creating;
        // The hold-to-delete bar while confirming: how long it has been held (-1 = not held).
        Bar holdBar;
        // The hero card's sprite and Continue button, for MenuFx (set while the slots are rebuilt).
        VisualElement heroBind, heroCard;
        Label heroTag;
        Button continueBtn;
        float held = -1f;

        // The scene's swing loop, posed as in WorkScene (WorkScene.Pose): wind up over the action time, land, the node
        // shakes, again.
        Clip swing, nodeIdle, nodeHit, nodeWork;
        float cycle = 2f, progress, sinceImpact = 99f;
        // The worker is drawn over the node for verbs whose tool lands on top of it (WorkScene.WorkerInFront: mining, woodcutting, smithing).
        bool workerInFront;
        int scale;
        // The worker clip's frame size and where the node stands in from its left (units): a Captain's ship is bigger,
        // its bow spray at the right end, as in WorkScene's lanes.
        int units = Frame, targetAt = Frame - NodeOffset;

        public ProfileScreen(GameRunner runner, Transitions transitions) : base("screen", "profile-screen")
        {
            this.runner = runner;
            this.transitions = transitions;

            backgrounds = runner.Content.CosmeticsFor(CosmeticSlot.Background);
            menuBg = Ui.Div("menu-bg", "bg-swatch");
            menuBg.pickingMode = PickingMode.Ignore;
            menuFx = new FxPaint(menuBg, null);
            UiRoot.Bleed(menuBg); // backdrop layers reach the screen edges, past the safe-area insets
            Root.Add(menuBg);
            // The scene box sets where the scene ends (the whole screen; the top 46% in portrait). Its layers fill it
            // and bleed past the insets, so the box (not the layers) carries the USS height.
            var sceneBox = Ui.Div("menu-scene-box");
            sceneBox.pickingMode = PickingMode.Ignore;
            Root.Add(sceneBox);
            sceneBg = Ui.Div("menu-scene");
            sceneBg.pickingMode = PickingMode.Ignore;
            UiRoot.Bleed(sceneBg, false, true);
            sceneBox.Add(sceneBg);
            sceneOld = Ui.Div("menu-scene", "menu-scene-old"); // the previous adventurer's scene, fading out on a switch
            sceneOld.pickingMode = PickingMode.Ignore;
            UiRoot.Bleed(sceneOld, false, true);
            sceneBox.Add(sceneOld);
            var rays = Ui.Div("menu-rays-slot"); // MenuFx's rays go here: over the backdrop, under the adventurer
            rays.pickingMode = PickingMode.Ignore;
            UiRoot.Bleed(rays, false, true);
            sceneBox.Add(rays);
            var scrim = Ui.Div("menu-scrim");
            scrim.pickingMode = PickingMode.Ignore;
            UiRoot.Bleed(scrim, true);
            Root.Add(scrim);

            // The adventurer: the activity's worker + node (sized to the stage in whole pixels), else the standing sprite.
            stage = Ui.Div("hero-stage");
            stage.pickingMode = PickingMode.Ignore;
            stage.Add(Ui.Div("hero-glow"));
            figure = Ui.Div("hero-figure");
            worker = new AnimSprite(Frame, "hero-worker");
            target = new AnimSprite(Frame, "hero-target");
            figure.Add(worker);
            figure.Add(target);
            stage.Add(figure);
            heroSprite = Art.Sprite(Art.Character("player"), 0, "Player", "hero-sprite");
            stage.Add(heroSprite);
            stage.RegisterCallback<GeometryChangedEvent>(e => SizeFigure());
            Root.Add(stage);

            var left = Ui.Div("profile-left");
            // "LEMROV." pixel wordmark: one element per glyph (Art/Ui/title_glyph_<i>), so MenuFx can drop them in and glint them.
            var brand = Ui.Div("brand");
            var brandTitle = Ui.Div("brand-title");
            brand.Add(brandTitle);
            left.Add(brand);
            left.Add(Ui.Div("hero-spacer")); // portrait: room for the adventurer under the wordmark
            var scroll = new Carousel("slots-scroll");
            slots = Ui.Div("slot-list");
            scroll.Add(slots);
            left.Add(scroll);
            error = Ui.Text("", "error-text");
            left.Add(error);

            fx = new MenuFx(left, stage, new[] { menuBg, sceneBg, sceneOld }, brandTitle, slots, () => transitions.SplashCovering);
            rays.Add(fx.Rays);
            fx.SetSwitchLayers(sceneOld);
            Root.Insert(Root.IndexOf(scrim), fx.Motes); // over the backdrop, under the scrim, the adventurer and the column
            Root.Add(left);

            // Top right: what changed in the game.
            Root.Add(Ui.Btn("Changelog", () => ChangelogPopup.Open(Root), "btn-small", "changelog-btn"));
        }

        public override void OnShow() { selectedId = null; confirmDeleteId = null; creating = false; fx.Show(); Rebuild(); }

        /// <summary>Advances the hold-to-delete bar; deletes once it's full.</summary>
        void TickHold(float dt)
        {
            if (holdBar == null || held < 0f) return;
            held += dt;
            holdBar.Set(held / HoldToDelete);
            if (held < HoldToDelete) return;
            var id = confirmDeleteId;
            held = -1f;
            confirmDeleteId = null;
            Try(() => runner.DeleteProfile(id));
            Rebuild();
        }

        /// <summary>
        /// The selected profile's activity scene, or (without one) the fallback cosmetic's ".bg-swatch.&lt;id&gt;" class on
        /// the cosmetic layer plus its moving layer.
        /// </summary>
        void ApplyBackground()
        {
            var p = runner.Profiles.List().Find(x => x.Id == selectedId);
            bool scene = SetScene(p);
            Root.EnableInClassList("scene-mode", scene);

            CosmeticDef current = scene ? null : backgrounds.Find(b => b.Id == FallbackCosmetic) ?? (backgrounds.Count > 0 ? backgrounds[0] : null);
            foreach (var b in backgrounds) menuBg.EnableInClassList(b.Id, b == current);
            menuFx.SetCosmetic(current != null ? current.Id : null);
        }

        /// <summary>Loads the scene for the profile's activity, picked as the skill panel's <see cref="WorkScene"/> picks
        /// it: the node's own backdrop, the care kind's or node's verb, the tool's metal, a Captain's ship. False (and
        /// clears it) when there's none or no art.</summary>
        bool SetScene(ProfileSummary p)
        {
            swing = nodeIdle = nodeHit = nodeWork = null;
            workerInFront = false;
            UnityEngine.Texture2D bg = null;
            var skill = p != null ? runner.Content.Skill(p.ActivitySkillId) : null;
            var node = p != null ? runner.Content.Node(p.ActivitySkillId, p.ActivityNodeId) : null;
            if (skill != null && node != null && skill.Verb != null)
            {
                bg = Art.Load("Anim", "bg_" + node.Id);
                if (bg == null) bg = Art.Load("Anim", "bg_" + skill.Id); // not ??: Unity's null check
                var cares = WorkScene.CareVerbs;
                string care = p.ActivityCare >= 0 && p.ActivityCare < cares.Length ? cares[p.ActivityCare] : null;
                string verb = WorkScene.VerbFor(skill.Verb, node, care);
                string ship = WorkScene.ShipClipFor(node, "_ship", p.ActivityCrew - 1);
                swing = ship != null ? Clip.Load(ship) : SceneKit.WorkerClip("player", verb, p.ActivityTool);
                nodeIdle = Clip.Load(node.Id + "_idle");
                nodeHit = Clip.Load(node.Id + "_hit") ?? nodeIdle;
                nodeWork = Clip.Load(node.Id + "_work"); // a farm chore: what's worked moves with the hands
                workerInFront = ship == null && (nodeWork != null || WorkScene.WorkerInFront.Contains(verb));
                cycle = Math.Max(MinSwing, Math.Min(MaxSwing, (float)node.ActionSeconds));
            }
            bool ok = bg != null && swing != null && nodeIdle != null;
            if (!ok) swing = nodeIdle = nodeHit = nodeWork = null;
            sceneBg.style.backgroundImage = ok ? new StyleBackground(bg) : new StyleBackground(StyleKeyword.None);
            if (ok)
            {
                units = swing.Size;
                targetAt = units > Frame ? units - Frame : Frame - NodeOffset;
                scale = 0; // sized again for this clip
                SizeFigure();
                target.Play(nodeIdle, WorkScene.TargetIdleFps, true);
                progress = 0f;
                sinceImpact = 99f;
                worker.Show(swing, 0);
            }
            return ok;
        }

        /// <summary>One frame of the swing: the pose follows the progress; at the end the tool lands and the node shakes.</summary>
        void TickSwing(float dt)
        {
            sinceImpact += dt;
            progress += dt / cycle;
            if (progress >= 1f)
            {
                progress = 0f;
                sinceImpact = 0f;
                target.Play(nodeHit, WorkScene.TargetHitFps, false, () => target.Play(nodeIdle, WorkScene.TargetIdleFps, true));
            }
            worker.Show(swing, Math.Min(swing.Count - 1, WorkScene.Pose(swing, sinceImpact, progress)));
            if (nodeWork != null && sinceImpact * WorkScene.TargetHitFps >= nodeHit.Count)
                target.Show(nodeWork, WorkScene.Pose(nodeWork, sinceImpact, progress));
        }

        /// <summary>The worker and node in whole-pixel scale, as large as the stage allows.</summary>
        void SizeFigure()
        {
            var r = stage.contentRect;
            if (float.IsNaN(r.width) || r.width <= 0) return;
            int wide = Math.Max(units, targetAt + Frame);
            int s = Math.Max(1, Math.Min((int)(r.height / units), (int)(r.width / wide)));
            if (s == scale) return;
            scale = s;
            int px = units * s, node = Frame * s;
            worker.style.width = px; worker.style.height = px;
            target.style.width = node; target.style.height = node;
            LayerFigure();
            // The standing sprite is 32 px art: as tall as a 48 px worker, in whole pixels.
            int still = 32 * Math.Max(1, node / 32);
            heroSprite.style.width = still; heroSprite.style.height = still;
        }

        /// <summary>Worker then node (the node targetAt units into the worker's frame), or the node first with the worker
        /// pulled back over it: the same spot either way (WorkScene.SyncLanes).</summary>
        void LayerFigure()
        {
            int s = Math.Max(1, scale), px = units * s, at = targetAt * s;
            if (workerInFront) target.PlaceBehind(worker); else worker.PlaceBehind(target);
            target.style.marginLeft = workerInFront ? at : at - px;
            worker.style.marginLeft = workerInFront ? -(at + px) : 0;
        }

        public override void Refresh()
        {
            float dt = UnityEngine.Time.unscaledDeltaTime;
            TickHold(dt);
            fx.Tick(dt);
            if (swing == null) return;
            target.Tick(dt);
            TickSwing(dt);
        }

        /// <param name="hero">False on a switch: the old adventurer stays up while they step out (<see cref="ApplyHero"/> follows).</param>
        void Rebuild(bool hero = true)
        {
            var pm = runner.Profiles;
            var profiles = pm.List();
            if (selectedId == null || !profiles.Exists(p => p.Id == selectedId))
                selectedId = profiles.Exists(p => p.Id == pm.LastProfileId) ? pm.LastProfileId : profiles.Count > 0 ? profiles[0].Id : null;
            if (hero) ApplyHero();

            slots.Clear();
            heroBind = heroCard = null;
            heroTag = null;
            continueBtn = null;
            holdBar = null;
            held = -1f;
            // Named so a switch can find where each slot was (MenuFx slides them from there).
            foreach (var p in profiles) Named(p.Id == selectedId ? HeroSlot(p, pm.LastProfileId) : Slot(p), p.Id);
            fx.Bind(heroBind, continueBtn, heroCard, heroTag);
            if (!pm.CanCreate) return;
            bool open = creating || profiles.Count == 0;
            for (int i = profiles.Count; i < pm.MaxProfiles; i++)
                Named(open && i == profiles.Count ? NewSlot(profiles.Count > 0) : EmptySlot(), "free-" + i);
        }

        void Named(VisualElement slot, string key) { slot.name = "slot-" + key; slots.Add(slot); }

        /// <summary>The large adventurer and their scene, in the selected profile's outfit, weapon and colours.</summary>
        void ApplyHero()
        {
            var profiles = runner.Profiles.List();
            var selected = profiles.Find(p => p.Id == selectedId);
            PlayerLook.Menu = selected != null ? selected.Look : null;
            PlayerLook.Apply((Game)null);
            Root.EnableInClassList("no-profiles", profiles.Count == 0);
            ApplyBackground();
        }

        static VisualElement Portrait(ProfileSummary p)
        {
            var portrait = Ui.Div("slot-portrait");
            portrait.Add(Art.Sprite(PlayerLook.Portrait(p.Id, p.Look), 0, p.Name, "slot-sprite")); // in that profile's look
            return portrait;
        }

        /// <summary>
        /// The selected adventurer: a large portrait with a level tag, the name on a wooden plank, Continue as a gold
        /// ribbon and a diamond trash button. The trash button turns the card red with a bar to hold for
        /// <see cref="HoldToDelete"/> seconds (fills while held, empties if let go early) and Keep.
        /// </summary>
        VisualElement HeroSlot(ProfileSummary p, string lastId)
        {
            var id = p.Id;
            bool confirming = confirmDeleteId == id;
            var slot = Banner.Card("slot", "slot-hero", "selected");
            slot.EnableInClassList("confirming", confirming);
            // In that profile's look.
            var heroArt = Art.Sprite(PlayerLook.Portrait(p.Id, p.Look), 0, p.Name);
            slot.Add(Banner.Portrait(heroArt, "LV " + p.TotalLevel, out heroTag, "hero-portrait"));
            heroBind = heroArt;
            heroCard = slot;
            slot.Add(Banner.Plank(p.Name, false, "hero-plank"));

            if (confirming)
            {
                slot.Add(Ui.Text("Hold to delete forever", "hero-warning"));
                slot.Add(HoldBar());
                slot.Add(Ui.Btn("Keep", () => { confirmDeleteId = null; Rebuild(); }, "btn-ghost", "btn-small", "hold-keep"));
                return slot;
            }
            var name = p.Name;
            continueBtn = Ui.Btn(id == lastId ? "CONTINUE" : "PLAY", () => Enter(name, false, () => runner.LoadProfile(id)), "btn-primary", "hero-continue");
            slot.Add(Banner.Ribbon(continueBtn, "hero-ribbon"));
            var del = Ui.Div("hero-delete");
            del.Add(Art.Sprite(Art.Load("Ui", "icon_trash"), 0, "Delete", "hero-delete-icon"));
            HoverCard.Hint(del, "Delete " + p.Name);
            Ui.OnClick(del, e => { e.StopPropagation(); confirmDeleteId = id; creating = false; Rebuild(); });
            slot.Add(del);
            return slot;
        }

        /// <summary>"HOLD TO DELETE": fills while pressed (<see cref="TickHold"/>), resets when let go or left.</summary>
        VisualElement HoldBar()
        {
            var bar = new Bar("hold-delete");
            var label = Ui.Text("HOLD TO DELETE", "hold-delete-label");
            label.pickingMode = PickingMode.Ignore;
            bar.Add(label);
            bar.RegisterCallback<PointerDownEvent>(e => { held = 0f; bar.CapturePointer(e.pointerId); });
            bar.RegisterCallback<PointerUpEvent>(e => { bar.ReleasePointer(e.pointerId); StopHold(); });
            bar.RegisterCallback<PointerCaptureOutEvent>(e => StopHold());
            bar.RegisterCallback<PointerLeaveEvent>(e => StopHold());
            holdBar = bar;
            return bar;
        }

        void StopHold()
        {
            held = -1f;
            if (holdBar != null) holdBar.Set(0);
        }

        /// <summary>Another adventurer: framed portrait, the name on a small plank, a level tag. Click to select.</summary>
        VisualElement Slot(ProfileSummary p)
        {
            var id = p.Id;
            var slot = Ui.Div("slot", "slot-row");
            Ui.OnClick(slot, e => Select(id));
            slot.Add(Portrait(p));
            var info = Ui.Div("slot-info");
            info.Add(Banner.Plank(p.Name, true));
            slot.Add(info);
            slot.Add(Banner.Tag("LV " + p.TotalLevel));
            return slot;
        }

        /// <summary>Picks another adventurer: rebuilds the slots, then plays the switch (the old hero steps out, the old scene fades, the card grows from the row, the new hero steps in).</summary>
        void Select(string id)
        {
            bool hadScene = Root.ClassListContains("scene-mode");
            var before = new Dictionary<string, UnityEngine.Rect>();
            foreach (var c in slots.Children()) if (!string.IsNullOrEmpty(c.name)) before[c.name] = c.layout;
            var oldScene = sceneBg.style.backgroundImage;
            selectedId = id;
            confirmDeleteId = null;
            creating = false;
            Rebuild(false);
            fx.Switch(hadScene ? oldScene : new StyleBackground(StyleKeyword.None), hadScene, ApplyHero, before, "slot-" + id);
        }

        /// <summary>A free save place: "+" in a diamond and "NEW ADVENTURER"; opens the name field.</summary>
        VisualElement EmptySlot()
        {
            var slot = Ui.Div("slot", "slot-empty");
            slot.Add(Ui.Div("empty-line"));
            var diamond = Ui.Div("empty-diamond");
            diamond.Add(Ui.Text("+", "slot-empty-plus"));
            slot.Add(diamond);
            fx.AddDiamond(diamond);
            slot.Add(Ui.Text("NEW ADVENTURER", "empty-label"));
            slot.Add(Ui.Div("empty-line", "right"));
            Ui.OnClick(slot, e => { creating = true; confirmDeleteId = null; Rebuild(); });
            return slot;
        }

        /// <summary>The name field and Begin; with <paramref name="canClose"/> an "x" folds it back.</summary>
        VisualElement NewSlot(bool canClose)
        {
            var slot = Ui.Div("slot", "slot-new");
            slot.Add(Ui.Text("+", "slot-portrait", "slot-plus"));
            var field = new TextField { maxLength = 24, value = "" };
            field.AddToClassList("name-field");
            field.textEdition.placeholder = "Name your adventurer…";
            field.textEdition.hidePlaceholderOnFocus = true;
            slot.Add(field);
            slot.Add(Ui.Btn("BEGIN", () =>
            {
                var name = field.value;
                Enter(name == null ? null : name.Trim(), true, () => runner.CreateProfile(name));
            }, "btn-primary"));
            if (canClose)
            {
                slot.Add(Ui.CloseBtn(() => { creating = false; Rebuild(); }, "Cancel", "slot-cancel"));
                field.schedule.Execute(() => field.Focus());
            }
            return slot;
        }

        /// <summary>Continue / Begin: the menu steps back while the keep doors close, then the load runs behind them.</summary>
        void Enter(string name, bool isNew, Action load)
        {
            if (Transitions.Busy) return;
            fx.Leave();
            transitions.EnterGame(name, isNew, () =>
            {
                bool ok = Try(load);
                if (!ok) fx.Return(); // the doors open on this screen again
                return ok;
            });
        }

        /// <summary>Runs a load; on failure shows the message under the slots and returns false.</summary>
        bool Try(Action a)
        {
            try { a(); Ui.SetText(error, ""); return true; }
            catch (Exception e) { Ui.SetText(error, e.Message); UnityEngine.Debug.LogException(e); return false; }
        }
    }
}
