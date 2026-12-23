using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Save;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Title screen. Left column: the "LEMROV." wordmark, then one slot per profile save place. The selected adventurer's
    /// slot is a card (a strip of their place, portrait, level tag, name plank, what they're doing, Continue ribbon, a trash diamond that turns it
    /// into a hold-to-delete bar); the others are rows over their own place (<see cref="PlaceStrip"/>; click to select); free places are "NEW ADVENTURER" slots (click to open a name field). Right: the adventurer, large.
    /// Backdrop: always the scene of what the selected adventurer was doing, as the skill panel's <see cref="WorkScene"/>
    /// shows it, tall enough to fill the screen (<see cref="MenuScene"/>). Without scene art (idle, combat) it falls back to a
    /// brick wall and the standing sprite.
    /// Every adventurer is drawn in their own profile's outfit, weapon and colours (<see cref="PlayerLook"/>).
    /// Look: Styles/profile.uss; portrait puts the adventurer above the column.
    /// Motion (intro, glint, drift, motes, rays, shine, the switch to another adventurer, the step back on Continue): <see cref="MenuFx"/>.
    /// </summary>
    public sealed class ProfileScreen : Panel
    {
        /// <summary>Seconds the hold-to-delete bar must be held: long enough that a stray tap can't delete a save.</summary>
        const float HoldToDelete = 1.5f;

        readonly GameRunner runner;
        readonly Transitions transitions;
        readonly VisualElement slots;
        readonly Label error;
        readonly VisualElement menuBg;
        readonly MenuScene scene = new MenuScene();
        readonly VisualElement stage, heroSprite;
        readonly MenuFx fx;
        // Each profile's place, kept while the slots are rebuilt.
        readonly Dictionary<string, PlaceStrip> places = new Dictionary<string, PlaceStrip>();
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

        public ProfileScreen(GameRunner runner, Transitions transitions) : base("screen", "profile-screen")
        {
            this.runner = runner;
            this.transitions = transitions;

            menuBg = Ui.Div("menu-bg");
            menuBg.pickingMode = PickingMode.Ignore;
            UiRoot.Bleed(menuBg); // backdrop layers reach the screen edges, past the safe-area insets
            Root.Add(menuBg);
            // The scene box sets where the scene ends (the whole screen; the top 56% in portrait). Its layers fill it
            // and bleed past the insets, so the box (not the layers) carries the USS height.
            var sceneBox = Ui.Div("menu-scene-box");
            sceneBox.pickingMode = PickingMode.Ignore;
            Root.Add(sceneBox);
            foreach (var layer in scene.Layers)
            {
                UiRoot.Bleed(layer, false, true);
                sceneBox.Add(layer);
            }
            var rays = Ui.Div("menu-rays-slot"); // MenuFx's rays go here: over the backdrop, under the adventurer
            rays.pickingMode = PickingMode.Ignore;
            UiRoot.Bleed(rays, false, true);
            sceneBox.Add(rays);

            // The adventurer: the activity's worker + node (MenuScene sizes them and stands them on the ground), else the standing sprite.
            stage = Ui.Div("hero-stage");
            stage.pickingMode = PickingMode.Ignore;
            stage.Add(Ui.Div("hero-glow"));
            stage.Add(scene.Figure);
            heroSprite = Art.Sprite(Art.Character("player"), 0, "Player", "hero-sprite");
            stage.Add(heroSprite);
            stage.RegisterCallback<GeometryChangedEvent>(e => SizeHero());
            sceneBox.Add(stage);
            // Closer to the camera than they are: grass, and the picture's dark corners.
            UiRoot.Bleed(scene.Grass, false, true);
            UiRoot.Bleed(scene.Corners, false, true);
            sceneBox.Add(scene.Grass);
            sceneBox.Add(scene.Corners);

            var veil = Ui.Div("menu-veil"); // portrait: dark behind the wordmark
            veil.pickingMode = PickingMode.Ignore;
            UiRoot.Bleed(veil, true);
            Root.Add(veil);
            var scrim = Ui.Div("menu-scrim"); // dark behind the column: two fades over each other, so it stays dark for longer
            scrim.pickingMode = PickingMode.Ignore;
            scrim.Add(Ui.Div("menu-scrim-fade"));
            scrim.Add(Ui.Div("menu-scrim-fade"));
            UiRoot.Bleed(scrim, true);
            Root.Add(scrim);

            var left = Ui.Div("profile-left");
            var brand = Ui.Div("brand");
            brand.Add(Ui.Div("brand-halo"));
            var word = new Wordmark("brand-title"); // MenuFx drops its letters in and glints them
            brand.Add(word.Root);
            brand.Add(Banner.Crest("brand-crest"));
            left.Add(brand);
            left.Add(Ui.Div("hero-spacer")); // portrait: room for the adventurer under the wordmark
            var scroll = new Carousel("slots-scroll");
            slots = Ui.Div("slot-list");
            scroll.Add(slots);
            left.Add(scroll);
            error = Ui.Text("", "error-text");
            left.Add(error);

            fx = new MenuFx(left, stage, new[] { menuBg, scene.Layers[0], scene.Layers[1], scene.Grass }, word, slots, () => transitions.SplashCovering);
            rays.Add(fx.Rays);
            sceneBox.Insert(sceneBox.IndexOf(scene.Grass), fx.Motes); // over the adventurer, under the grass
            Root.Add(left);

            // Top right: settings (sound above all, before a profile is open) and what changed in the game.
            var corner = Ui.Div("title-corner");
            corner.pickingMode = PickingMode.Ignore;
            corner.Add(Ui.IconBtn(Art.Skill("settings"), () => SettingsPopup.Open(Root, runner, OnImported), "Settings", "title-settings"));
            var log = Ui.Btn("", () => ChangelogPopup.Open(Root), "btn-small", "title-log");
            log.Add(Banner.Gem("title-log-gem"));
            // The word as a child label: a Button with children is sized by them, so its own text would overflow.
            var logLabel = Ui.Text("Changelog", "title-log-label");
            logLabel.pickingMode = PickingMode.Ignore;
            log.Add(logLabel);
            corner.Add(log);
            Root.Add(corner);
        }

        /// <summary>A save imported from Settings: its slot is picked, ready to continue.</summary>
        void OnImported(string id)
        {
            selectedId = id;
            confirmDeleteId = null;
            creating = false;
            Rebuild();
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
        /// The selected profile's activity scene, or (without one) the brick wall.
        /// </summary>
        void ApplyBackground()
        {
            var p = runner.Profiles.List().Find(x => x.Id == selectedId);
            bool shown = scene.Set(runner.Content, p);
            Root.EnableInClassList("scene-mode", shown);
            Root.EnableInClassList("scene-living", scene.Living);
            fx.Living = scene.Living;
            SizeHero();

            menuBg.EnableInClassList("wall", !shown);
        }

        /// <summary>The adventurer as large as the stage allows, at work or standing.</summary>
        void SizeHero()
        {
            scene.Size();
            int still = scene.StandingSize;
            heroSprite.style.width = still;
            heroSprite.style.height = still;
        }

        public override void Refresh()
        {
            float dt = UnityEngine.Time.unscaledDeltaTime;
            TickHold(dt);
            fx.Tick(dt);
            scene.Tick(dt, fx.OldFading);
            fx.MoteLook = scene.Living ? scene.Motes : "specks";
            foreach (var place in places.Values) if (place.Root.panel != null) place.Tick(dt);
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
            foreach (var id in new List<string>(places.Keys)) if (!profiles.Exists(p => p.Id == id)) places.Remove(id);
            // Named so a switch can find where each slot was (MenuFx slides them from there).
            foreach (var p in profiles) Named(p.Id == selectedId ? HeroSlot(p, pm.LastProfileId) : Slot(p), p.Id);
            fx.Bind(heroBind, continueBtn, heroCard, heroTag);
            if (!pm.CanCreate) return;
            bool open = creating || profiles.Count == 0;
            for (int i = profiles.Count; i < pm.MaxProfiles; i++)
                Named(open && i == profiles.Count ? NewSlot(profiles.Count > 0) : EmptySlot(), "free-" + i);
        }

        void Named(VisualElement slot, string key)
        {
            slot.name = "slot-" + key;
            slot.EnableInClassList("slot-top", slots.childCount == 0);
            slots.Add(slot);
        }

        /// <summary>The place a profile's adventurer works at, for their card or row.</summary>
        VisualElement Place(ProfileSummary p)
        {
            PlaceStrip place;
            if (!places.TryGetValue(p.Id, out place)) places[p.Id] = place = new PlaceStrip();
            place.Show(runner.Content, p);
            return place.Root;
        }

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
        /// The selected adventurer: a band of their place, a large portrait with a level tag, the name on a wooden plank, what they're
        /// doing, Continue as a gold ribbon and a diamond trash button. The trash button turns the card red with a bar to hold for
        /// <see cref="HoldToDelete"/> seconds (fills while held, empties if let go early) and Keep.
        /// </summary>
        VisualElement HeroSlot(ProfileSummary p, string lastId)
        {
            var id = p.Id;
            bool confirming = confirmDeleteId == id;
            var slot = Banner.Card("slot", "slot-hero", "selected");
            slot.EnableInClassList("confirming", confirming);
            var band = Ui.Div("hero-band");
            band.pickingMode = PickingMode.Ignore;
            band.Add(Place(p));
            foreach (var part in new[] { "place-dim", "place-side left", "place-side right" }) band.Add(Ui.Div(part.Split(' ')));
            slot.Insert(0, band); // under the card's inner line
            Banner.Corners(slot);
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
            if (p.Activity != null) slot.Add(Doing(p));
            slot.EnableInClassList("resting", p.Activity == null);
            var name = p.Name;
            continueBtn = Ui.Btn(id == lastId ? "CONTINUE" : "PLAY", () => Enter(name, false, () => runner.LoadProfile(id)), "btn-primary", "hero-continue");
            continueBtn.Add(Ui.Div("hero-continue-gem", "left"));
            continueBtn.Add(Ui.Div("hero-continue-gem", "right"));
            slot.Add(Banner.Ribbon(continueBtn, "hero-ribbon"));
            var del = Ui.Div("hero-delete");
            del.Add(Art.Sprite(Art.Load("Ui", "icon_trash"), 0, "Delete", "hero-delete-icon"));
            HoverCard.Hint(del, "Delete " + p.Name);
            Ui.OnClick(del, e => { e.StopPropagation(); confirmDeleteId = id; creating = false; Rebuild(); });
            slot.Add(del);
            return slot;
        }

        /// <summary>"── WOODCUTTING ◆ ROYAL OAK ──", from "Woodcutting: Royal Oak".</summary>
        static VisualElement Doing(ProfileSummary p)
        {
            var line = Ui.Div("hero-doing");
            int cut = p.Activity.IndexOf(": ", StringComparison.Ordinal);
            string skill = cut < 0 ? p.Activity : p.Activity.Substring(0, cut), node = cut < 0 ? null : p.Activity.Substring(cut + 2);
            line.Add(Ui.Div("kicker-line"));
            line.Add(Art.Sprite(SkillArt(p), 0, skill, "hero-doing-icon"));
            line.Add(Ui.Text(skill.ToUpperInvariant(), "hero-doing-skill"));
            if (node != null)
            {
                line.Add(Banner.Gem("hero-doing-gem"));
                line.Add(Ui.Text(node.ToUpperInvariant(), "hero-doing-node"));
            }
            line.Add(Ui.Div("kicker-line", "right"));
            return line;
        }

        /// <summary>The icon of the skill at work, or combat's.</summary>
        static UnityEngine.Texture2D SkillArt(ProfileSummary p) { return Art.Skill(p.ActivitySkillId ?? "combat"); }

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

        /// <summary>Another adventurer, over their own place: framed portrait, the name on a small plank, their skill's icon and a level tag. Click to
        /// select.</summary>
        VisualElement Slot(ProfileSummary p)
        {
            var id = p.Id;
            var slot = Ui.Div("slot", "slot-row");
            Ui.OnClick(slot, e => Select(id));
            var back = Ui.Div("row-place");
            back.pickingMode = PickingMode.Ignore;
            back.Add(Place(p));
            foreach (var part in new[] { "place-dim", "place-side left" }) back.Add(Ui.Div(part.Split(' ')));
            slot.Add(back);
            slot.Add(Portrait(p));
            var info = Ui.Div("slot-info");
            info.Add(Banner.Plank(p.Name, true));
            slot.Add(info);
            if (p.Activity != null) slot.Add(Art.Sprite(SkillArt(p), 0, p.Activity, "slot-skill"));
            slot.Add(Banner.Tag("LV " + p.TotalLevel));
            return slot;
        }

        /// <summary>Picks another adventurer: rebuilds the slots, then plays the switch (the old hero steps out, the old scene fades, the card grows from the row, the new hero steps in).</summary>
        void Select(string id)
        {
            var before = new Dictionary<string, UnityEngine.Rect>();
            foreach (var c in slots.Children()) if (!string.IsNullOrEmpty(c.name)) before[c.name] = c.layout;
            selectedId = id;
            confirmDeleteId = null;
            creating = false;
            Rebuild(false);
            fx.Switch(SwapHero, before, "slot-" + id);
        }

        /// <summary>Puts the picked adventurer and their scene up; the old scene's layer, or null if there was none.</summary>
        VisualElement SwapHero()
        {
            var old = scene.Showing ? scene.KeepOld() : null;
            ApplyHero();
            return old;
        }

        /// <summary>A free save place: "+" in a diamond and "NEW ADVENTURER"; opens the name field.</summary>
        VisualElement EmptySlot()
        {
            var slot = Ui.Div("slot", "slot-empty");
            slot.Add(Ui.Div("empty-tick", "tl"));
            slot.Add(Ui.Div("empty-tick", "br"));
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
