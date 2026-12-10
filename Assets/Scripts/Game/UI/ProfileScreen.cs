using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Rovlem.Save;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Title screen. Left column: the "LEMROV." wordmark, then one slot per profile save place. The selected adventurer's
    /// slot is a card (name, level, Continue, ✕ to delete with confirm); the others are rows (click to select); free
    /// places are faded "+" slots (click to open a name field). Right: the adventurer, large.
    /// Backdrop: by default the scene of what the selected adventurer was doing ("bg_&lt;skillId&gt;" with the player
    /// swinging at the node, as in <see cref="WorkScene"/>); or any Background cosmetic, picked with the arrows top right
    /// and kept in <see cref="Settings.MenuBackground"/> (device setting, so it shows before a profile loads). Without
    /// scene art (idle, combat) the scene falls back to the default cosmetic and the standing sprite.
    /// Look: "Profile screen" in Rovlem.uss; portrait puts the adventurer above the column.
    /// </summary>
    public sealed class ProfileScreen : Panel
    {
        /// <summary><see cref="Settings.MenuBackground"/> value for "the selected adventurer's activity".</summary>
        public const string SceneBackground = "activity";
        const string FallbackCosmetic = "bg_keep_wall";
        // Frames are 48 px (Tools/ArtGen/anim.py); the node is drawn 26 px into the worker's frame, as in WorkScene.
        const int Frame = 48, NodeOffset = 26;
        const float SwingFps = 10f, IdleFps = 2f, HitFps = 12f, SwingPause = 0.6f;

        readonly GameRunner runner;
        readonly Transitions transitions;
        readonly VisualElement slots;
        readonly Label error;
        readonly VisualElement menuBg;
        readonly FxPaint menuFx;
        readonly VisualElement sceneBg;
        readonly Label bgName;
        readonly List<CosmeticDef> backgrounds;
        readonly VisualElement stage, figure, heroSprite;
        readonly AnimSprite worker, target;
        string selectedId;
        string confirmDeleteId;
        bool creating;

        // The scene's swing loop: wind up and land, the node shakes, a short pause, again.
        Clip swing, stand, nodeIdle, nodeHit;
        float pause = -1f;
        int scale;

        public ProfileScreen(GameRunner runner, Transitions transitions) : base("screen", "profile-screen")
        {
            this.runner = runner;
            this.transitions = transitions;

            backgrounds = runner.Content.CosmeticsFor(CosmeticSlot.Background);
            menuBg = Ui.Div("menu-bg", "bg-swatch");
            menuBg.pickingMode = PickingMode.Ignore;
            menuFx = new FxPaint(menuBg, null);
            Root.Add(menuBg);
            sceneBg = Ui.Div("menu-scene");
            sceneBg.pickingMode = PickingMode.Ignore;
            Root.Add(sceneBg);
            var scrim = Ui.Div("menu-scrim");
            scrim.pickingMode = PickingMode.Ignore;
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
            // "LEMROV." pixel wordmark (Tools/ArtGen title_art).
            var brand = Ui.Div("brand");
            brand.Add(Ui.Div("brand-title"));
            left.Add(brand);
            left.Add(Ui.Div("hero-spacer")); // portrait: room for the adventurer under the wordmark
            var scroll = new Carousel("slots-scroll");
            slots = Ui.Div("slot-list");
            scroll.Add(slots);
            left.Add(scroll);
            error = Ui.Text("", "error-text");
            left.Add(error);
            Root.Add(left);

            var picker = Ui.Div("menu-bg-picker");
            picker.Add(Ui.Text("BACKGROUND", "menu-bg-label"));
            picker.Add(Ui.Btn("‹", () => StepBackground(-1), "btn-ghost", "btn-small", "menu-bg-arrow"));
            bgName = Ui.Text("", "menu-bg-name");
            picker.Add(bgName);
            picker.Add(Ui.Btn("›", () => StepBackground(1), "btn-ghost", "btn-small", "menu-bg-arrow"));
            Root.Add(picker);
        }

        public override void OnShow() { selectedId = null; confirmDeleteId = null; creating = false; Rebuild(); }

        /// <summary>0 = the activity scene, 1.. = backgrounds[i - 1].</summary>
        int BackgroundIndex()
        {
            int i = backgrounds.FindIndex(b => b.Id == Settings.MenuBackground);
            return i >= 0 ? i + 1 : 0;
        }

        void StepBackground(int dir)
        {
            int n = backgrounds.Count + 1;
            int i = (BackgroundIndex() + dir + n) % n;
            Settings.MenuBackground = i == 0 ? SceneBackground : backgrounds[i - 1].Id;
            ApplyBackground();
        }

        /// <summary>
        /// The activity scene (when picked and the selected profile has art for it) or one ".bg-swatch.&lt;id&gt;" class on
        /// the cosmetic layer (the Appearance preview's look) plus its moving layer.
        /// </summary>
        void ApplyBackground()
        {
            int index = BackgroundIndex();
            var p = runner.Profiles.List().Find(x => x.Id == selectedId);
            bool scene = index == 0 && SetScene(p);
            if (!scene) SetScene(null);
            Root.EnableInClassList("scene-mode", scene);
            Ui.SetText(bgName, index == 0 ? "Last activity" : backgrounds[index - 1].Name);

            CosmeticDef current = null;
            if (index > 0) current = backgrounds[index - 1];
            else if (!scene) current = backgrounds.Find(b => b.Id == FallbackCosmetic) ?? (backgrounds.Count > 0 ? backgrounds[0] : null);
            foreach (var b in backgrounds) menuBg.EnableInClassList(b.Id, b == current);
            menuFx.SetCosmetic(current != null ? current.Id : null);
        }

        /// <summary>Loads the scene for the profile's activity; false (and clears it) when there's none or no art.</summary>
        bool SetScene(ProfileSummary p)
        {
            swing = stand = nodeIdle = nodeHit = null;
            UnityEngine.Texture2D bg = null;
            var skill = p != null ? runner.Content.Skill(p.ActivitySkillId) : null;
            var node = p != null ? runner.Content.Node(p.ActivitySkillId, p.ActivityNodeId) : null;
            if (skill != null && node != null && skill.Verb != null)
            {
                bg = Art.Load("Anim", "bg_" + skill.Id);
                swing = Clip.Load("player_" + skill.Verb);
                stand = Clip.Load("player_" + skill.Verb + "_idle") ?? swing;
                nodeIdle = Clip.Load(node.Id + "_idle");
                nodeHit = Clip.Load(node.Id + "_hit") ?? nodeIdle;
            }
            bool ok = bg != null && swing != null && nodeIdle != null;
            if (!ok) swing = stand = nodeIdle = nodeHit = null;
            sceneBg.style.backgroundImage = ok ? new StyleBackground(bg) : new StyleBackground(StyleKeyword.None);
            if (ok)
            {
                target.Play(nodeIdle, IdleFps, true);
                Swing();
            }
            return ok;
        }

        void Swing()
        {
            pause = -1f;
            worker.Play(swing, SwingFps, false, () =>
            {
                target.Play(nodeHit, HitFps, false, () => target.Play(nodeIdle, IdleFps, true));
                worker.Play(stand, IdleFps, true);
                pause = SwingPause;
            });
        }

        /// <summary>The worker and node in whole-pixel scale, as large as the stage allows.</summary>
        void SizeFigure()
        {
            var r = stage.contentRect;
            int units = Frame * 2 - NodeOffset;
            int s = Math.Max(1, Math.Min((int)(r.height / Frame), (int)(r.width / units)));
            if (s == scale) return;
            scale = s;
            int px = Frame * s;
            worker.style.width = px; worker.style.height = px;
            target.style.width = px; target.style.height = px;
            target.style.marginLeft = -NodeOffset * s;
            // The standing sprite is 32 px art: the same height in whole pixels.
            int still = 32 * Math.Max(1, px / 32);
            heroSprite.style.width = still; heroSprite.style.height = still;
        }

        public override void Refresh()
        {
            if (swing == null) return;
            float dt = UnityEngine.Time.unscaledDeltaTime;
            worker.Tick(dt);
            target.Tick(dt);
            if (pause >= 0f && (pause -= dt) < 0f) Swing();
        }

        void Rebuild()
        {
            var pm = runner.Profiles;
            var profiles = pm.List();
            if (selectedId == null || !profiles.Exists(p => p.Id == selectedId))
                selectedId = profiles.Exists(p => p.Id == pm.LastProfileId) ? pm.LastProfileId : profiles.Count > 0 ? profiles[0].Id : null;

            Root.EnableInClassList("no-profiles", profiles.Count == 0);
            ApplyBackground();

            slots.Clear();
            foreach (var p in profiles) slots.Add(p.Id == selectedId ? HeroSlot(p, pm.LastProfileId) : Slot(p));
            if (!pm.CanCreate) return;
            bool open = creating || profiles.Count == 0;
            for (int i = profiles.Count; i < pm.MaxProfiles; i++)
                slots.Add(open && i == profiles.Count ? NewSlot(profiles.Count > 0) : EmptySlot());
        }

        static VisualElement Portrait(ProfileSummary p)
        {
            var portrait = Ui.Div("slot-portrait");
            portrait.Add(Art.Sprite(Art.Character("player"), 0, p.Name, "slot-sprite"));
            return portrait;
        }

        /// <summary>The selected adventurer: name, level, Continue (or the delete confirm), ✕ to delete.</summary>
        VisualElement HeroSlot(ProfileSummary p, string lastId)
        {
            var id = p.Id;
            var slot = Ui.Div("slot", "slot-hero", "selected");
            var head = Ui.Div("slot-hero-head");
            head.Add(Portrait(p));
            var info = Ui.Div("slot-info");
            info.Add(Ui.Text(p.Name, "slot-hero-name"));
            info.Add(Ui.Text("Level " + p.TotalLevel, "slot-hero-level"));
            head.Add(info);
            slot.Add(head);

            if (confirmDeleteId == id)
            {
                slot.AddToClassList("confirming");
                var confirm = Ui.Div("slot-confirm");
                confirm.Add(Ui.Text("Delete forever?", "danger-text"));
                confirm.Add(Ui.Btn("Delete", () => { runner.DeleteProfile(id); confirmDeleteId = null; Rebuild(); }, "btn-danger", "btn-small"));
                confirm.Add(Ui.Btn("Keep", () => { confirmDeleteId = null; Rebuild(); }, "btn-ghost", "btn-small"));
                slot.Add(confirm);
                return slot;
            }
            var del = Ui.Text("✕", "slot-delete");
            HoverCard.Hint(del, "Delete " + p.Name);
            del.RegisterCallback<ClickEvent>(e => { e.StopPropagation(); confirmDeleteId = id; creating = false; Rebuild(); });
            head.Add(del);
            var name = p.Name;
            slot.Add(Ui.Btn(id == lastId ? "CONTINUE" : "PLAY",
                () => transitions.EnterGame(name, false, () => Try(() => runner.LoadProfile(id))), "btn-primary", "hero-continue"));
            return slot;
        }

        /// <summary>Another adventurer: portrait, name, level. Click to select.</summary>
        VisualElement Slot(ProfileSummary p)
        {
            var id = p.Id;
            var slot = Ui.Div("slot");
            slot.RegisterCallback<ClickEvent>(e => { selectedId = id; confirmDeleteId = null; creating = false; Rebuild(); });
            slot.Add(Portrait(p));
            var info = Ui.Div("slot-info");
            info.Add(Ui.Text(p.Name, "slot-name"));
            slot.Add(info);
            slot.Add(Ui.Text("Lv " + p.TotalLevel, "slot-level"));
            return slot;
        }

        /// <summary>A free save place: a faded "+" that opens the name field.</summary>
        VisualElement EmptySlot()
        {
            var slot = Ui.Div("slot", "slot-empty");
            slot.Add(Ui.Text("+", "slot-empty-plus"));
            HoverCard.Hint(slot, "New adventurer");
            slot.RegisterCallback<ClickEvent>(e => { creating = true; confirmDeleteId = null; Rebuild(); });
            return slot;
        }

        /// <summary>The name field and Begin; with <paramref name="canClose"/> a ✕ folds it back.</summary>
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
                transitions.EnterGame(name == null ? null : name.Trim(), true, () => Try(() => runner.CreateProfile(name)));
            }, "btn-primary"));
            if (canClose)
            {
                var close = Ui.Text("✕", "slot-delete");
                HoverCard.Hint(close, "Cancel");
                close.RegisterCallback<ClickEvent>(e => { creating = false; Rebuild(); });
                slot.Add(close);
                field.schedule.Execute(() => field.Focus());
            }
            return slot;
        }

        /// <summary>Runs a load; on failure shows the message under the slots and returns false.</summary>
        bool Try(Action a)
        {
            try { a(); Ui.SetText(error, ""); return true; }
            catch (Exception e) { Ui.SetText(error, e.Message); UnityEngine.Debug.LogException(e); return false; }
        }
    }
}
