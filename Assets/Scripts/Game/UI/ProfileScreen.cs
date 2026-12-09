using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Rovlem.Save;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Title screen. Left: the selected adventurer, large (sprite, total level, best skills, Continue).
    /// Right: one slot per profile (click to select, ✕ to delete with confirm), a new-profile slot, then empty slots.
    /// Behind the hero: any Background cosmetic (moving ones included), picked with the arrows top right and kept in
    /// <see cref="Settings.MenuBackground"/> (device setting, so it shows before a profile loads).
    /// Look: "Profile screen" in Rovlem.uss; portrait stacks the two halves.
    /// </summary>
    public sealed class ProfileScreen : Panel
    {
        readonly GameRunner runner;
        readonly Transitions transitions;
        readonly VisualElement heroInfo;
        readonly Label slotsTitle;
        readonly VisualElement slots;
        readonly Label error;
        readonly VisualElement menuBg;
        readonly FxPaint menuFx;
        readonly Label bgName;
        readonly List<CosmeticDef> backgrounds;
        string selectedId;
        string confirmDeleteId;

        public ProfileScreen(GameRunner runner, Transitions transitions) : base("screen", "profile-screen")
        {
            this.runner = runner;
            this.transitions = transitions;

            var hero = Ui.Div("profile-hero");
            backgrounds = runner.Content.CosmeticsFor(CosmeticSlot.Background);
            menuBg = Ui.Div("menu-bg", "bg-swatch");
            menuBg.pickingMode = PickingMode.Ignore;
            menuFx = new FxPaint(menuBg, null);
            hero.Add(menuBg);
            var picker = Ui.Div("menu-bg-picker");
            picker.Add(Ui.Text("BACKGROUND", "menu-bg-label"));
            picker.Add(Ui.Btn("‹", () => StepBackground(-1), "btn-ghost", "btn-small", "menu-bg-arrow"));
            bgName = Ui.Text("", "menu-bg-name");
            picker.Add(bgName);
            picker.Add(Ui.Btn("›", () => StepBackground(1), "btn-ghost", "btn-small", "menu-bg-arrow"));
            hero.Add(picker);
            ApplyBackground();
            var brand = Ui.Div("brand");
            // "LEMROV." pixel wordmark (Tools/ArtGen title_art) between two gold rules.
            brand.Add(Ui.Div("brand-rule"));
            brand.Add(Ui.Div("brand-title"));
            brand.Add(Ui.Div("brand-rule"));
            hero.Add(brand);
            var showcase = Ui.Div("hero-showcase");
            var stage = Ui.Div("hero-stage");
            stage.Add(Ui.Div("hero-glow"));
            stage.Add(Art.Sprite(Art.Character("player"), 0, "Player", "hero-sprite"));
            showcase.Add(stage);
            heroInfo = Ui.Div("hero-info");
            showcase.Add(heroInfo);
            hero.Add(showcase);
            Root.Add(hero);

            var side = Ui.Div("profile-side");
            slotsTitle = Ui.Text("", "slots-title");
            side.Add(slotsTitle);
            var scroll = new Carousel("slots-scroll");
            slots = Ui.Div("slot-list");
            scroll.Add(slots);
            side.Add(scroll);
            error = Ui.Text("", "error-text");
            side.Add(error);
            Root.Add(side);
        }

        public override void OnShow() { selectedId = null; confirmDeleteId = null; ApplyBackground(); Rebuild(); }

        int BackgroundIndex()
        {
            int i = backgrounds.FindIndex(b => b.Id == Settings.MenuBackground);
            return i >= 0 ? i : Math.Max(0, backgrounds.FindIndex(b => b.Id == Settings.DefaultMenuBackground));
        }

        void StepBackground(int dir)
        {
            if (backgrounds.Count == 0) return;
            int i = (BackgroundIndex() + dir + backgrounds.Count) % backgrounds.Count;
            Settings.MenuBackground = backgrounds[i].Id;
            ApplyBackground();
        }

        /// <summary>One ".bg-swatch.&lt;id&gt;" class on the layer (the Appearance preview's look) plus its moving layer.</summary>
        void ApplyBackground()
        {
            if (backgrounds.Count == 0) return;
            var current = backgrounds[BackgroundIndex()];
            foreach (var b in backgrounds) menuBg.EnableInClassList(b.Id, b == current);
            menuFx.SetCosmetic(current.Id);
            Ui.SetText(bgName, current.Name);
        }

        public override void Refresh() { }

        void Rebuild()
        {
            var pm = runner.Profiles;
            var profiles = pm.List();
            if (selectedId == null || !profiles.Exists(p => p.Id == selectedId))
                selectedId = profiles.Exists(p => p.Id == pm.LastProfileId) ? pm.LastProfileId : profiles.Count > 0 ? profiles[0].Id : null;

            BuildHero(profiles.Find(p => p.Id == selectedId), pm.LastProfileId);

            Ui.SetText(slotsTitle, "ADVENTURERS  ·  " + profiles.Count + " / " + pm.MaxProfiles);
            slots.Clear();
            var now = DateTime.UtcNow;
            foreach (var p in profiles) slots.Add(Slot(p, now));
            if (pm.CanCreate) slots.Add(NewSlot());
            for (int i = profiles.Count + (pm.CanCreate ? 1 : 0); i < pm.MaxProfiles; i++)
            {
                var empty = Ui.Div("slot", "slot-empty");
                empty.Add(Ui.Div("slot-portrait"));
                empty.Add(Ui.Text("Empty slot", "slot-sub"));
                slots.Add(empty);
            }
        }

        void BuildHero(ProfileSummary p, string lastId)
        {
            heroInfo.Clear();
            Root.EnableInClassList("no-profiles", p == null);
            if (p == null)
            {
                heroInfo.Add(Ui.Text("A new adventurer awaits", "hero-name"));
                heroInfo.Add(Ui.Text("Name them on the right to begin.", "hero-stat"));
                return;
            }
            var id = p.Id;
            heroInfo.Add(Ui.Text(p.Name, "hero-name"));
            heroInfo.Add(Ui.Text("TOTAL LEVEL " + p.TotalLevel, "hero-level"));
            if (p.TopSkills.Count > 0)
            {
                var chips = Ui.Div("hero-skills");
                foreach (var k in p.TopSkills)
                {
                    var chip = Ui.Div("hero-skill");
                    chip.Add(Art.Sprite(Art.Skill(k.SkillId), 0, k.SkillId, "hero-skill-icon"));
                    chip.Add(Ui.Text(k.Level.ToString(), "hero-skill-level"));
                    chips.Add(chip);
                }
                heroInfo.Add(chips);
            }
            var name = p.Name;
            heroInfo.Add(Ui.Btn(id == lastId ? "CONTINUE" : "PLAY",
                () => transitions.EnterGame(name, false, () => Try(() => runner.LoadProfile(id))), "btn-primary", "hero-continue"));
            heroInfo.Add(Ui.Text((p.Activity ?? "Idle") + "  ·  " + Format.Duration(p.PlayTimeSeconds) + " played  ·  last played "
                + Format.Ago(p.LastSavedUtc, DateTime.UtcNow), "hero-stat"));
        }

        VisualElement Slot(ProfileSummary p, DateTime now)
        {
            var id = p.Id;
            var slot = Ui.Div("slot");
            slot.EnableInClassList("selected", id == selectedId);
            slot.RegisterCallback<ClickEvent>(e => { if (selectedId == id) return; selectedId = id; confirmDeleteId = null; Rebuild(); });

            var portrait = Ui.Div("slot-portrait");
            portrait.Add(Art.Sprite(Art.Character("player"), 0, p.Name, "slot-sprite"));
            slot.Add(portrait);

            var info = Ui.Div("slot-info");
            info.Add(Ui.Text(p.Name, "slot-name"));
            info.Add(Ui.Text("Lv " + p.TotalLevel + "  ·  " + Format.Ago(p.LastSavedUtc, now), "slot-sub"));
            slot.Add(info);

            if (confirmDeleteId == id)
            {
                slot.AddToClassList("confirming");
                var confirm = Ui.Div("slot-confirm");
                confirm.Add(Ui.Text("Delete forever?", "danger-text"));
                confirm.Add(Ui.Btn("Delete", () => { runner.DeleteProfile(id); confirmDeleteId = null; Rebuild(); }, "btn-danger", "btn-small"));
                confirm.Add(Ui.Btn("Keep", () => { confirmDeleteId = null; Rebuild(); }, "btn-ghost", "btn-small"));
                slot.Add(confirm);
            }
            else
            {
                var del = Ui.Text("✕", "slot-delete");
                HoverCard.Hint(del, "Delete " + p.Name);
                del.RegisterCallback<ClickEvent>(e => { e.StopPropagation(); confirmDeleteId = id; Rebuild(); });
                slot.Add(del);
            }
            return slot;
        }

        VisualElement NewSlot()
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
