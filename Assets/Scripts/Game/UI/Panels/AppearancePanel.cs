using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Appearance: one card with two page tabs. Character (what the page opens on): the customizer, the hero portrait
    /// beside a colour per <see cref="LookPart"/>, an <see cref="Outfit"/> shape and the look weapon; colours are free,
    /// outfits and weapons are bought in the shop and a locked one shows its price and opens it there (<see cref="PlayerLook"/> dresses and recolours the sprites). UI: the interface cosmetics, a tab per slot, a grid of
    /// small tiles (live preview, name, Equipped / Owned / price) and one detail bar with Equip for the picked tile, or
    /// "Buy in shop" (<see cref="OpenShop"/>: only the shop's Cosmetics tab sells them).
    /// The Theme slot's tab is "Colours" instead: a free colour wheel per <see cref="ThemePart"/>, presets and Default
    /// (<see cref="Game.SetThemeColor"/>; <see cref="Skin"/> puts the picks on the app, so the whole UI previews live).
    /// Portrait stacks the customizer into one column (USS only).
    /// Rules are in Game (SetLook, EquipCosmetic); the look is in Styles/cosmetics.uss ("Appearance").
    /// </summary>
    public sealed class AppearancePanel : Panel
    {
        readonly Game game;
        readonly Toasts toasts;
        /// <summary>Opens the shop's Cosmetics tab at a cosmetic's section (GameScreen sets it).</summary>
        public static System.Action<CosmeticDef> OpenShop;
        readonly VisualElement uiPage, grid, detail, detailArt, detailRibbon, detailTag, colors;
        readonly Carousel charPage, gridScroll, colorsScroll;
        readonly Button charTab, uiTab, action;
        readonly Label detailName, detailDesc;
        readonly List<CosmeticSlot> slots = new List<CosmeticSlot>();
        readonly List<Button> slotTabs = new List<Button>();
        readonly List<Label> slotCounts = new List<Label>();
        CosmeticDef detailShown;
        readonly Dictionary<CosmeticSlot, string> picked = new Dictionary<CosmeticSlot, string>();
        bool onCharacter;
        int tab;
        long builtFor;
        Throttle check;

        // Character customizer: one row per part, its swatches and the picked colour's name.
        readonly Dictionary<LookPart, List<KeyValuePair<LookOption, VisualElement>>> swatches = new Dictionary<LookPart, List<KeyValuePair<LookOption, VisualElement>>>();
        readonly Dictionary<LookPart, Label> pickedNames = new Dictionary<LookPart, Label>();
        readonly Dictionary<LookPart, VisualElement> partRows = new Dictionary<LookPart, VisualElement>();
        readonly List<LookTile> lookTiles = new List<LookTile>();
        /// <summary>An everyday outfit's tile or a weapon chip: its cosmetic, and the price over it until it's bought.</summary>
        sealed class LookTile { public CosmeticDef Def; public VisualElement Root; public Label Price; }
        Label outfitName, weaponName, heroName, heroLevel, heroOutfit, heroMastery;
        sealed class MasteryTile { public Outfit Outfit; public VisualElement Root; public Label Text; public Bar Bar; }
        readonly List<MasteryTile> masteries = new List<MasteryTile>();
        VisualElement everydayTiles, masteryTiles, toolChip;
        Button everydayBtn, masteryBtn;
        Outfit toolShown;
        static readonly System.Random dice = new System.Random();

        // Colour scheme: a wheel and a "Default / Custom" label per part (unset Borders says "Background": it follows it).
        readonly Dictionary<ThemePart, ColorWheel> wheels = new Dictionary<ThemePart, ColorWheel>();
        readonly Dictionary<ThemePart, SaturationBar> satBars = new Dictionary<ThemePart, SaturationBar>();
        readonly Dictionary<ThemePart, Label> wheelStates = new Dictionary<ThemePart, Label>();
        readonly Dictionary<ThemePart, VisualElement> wheelBoxes = new Dictionary<ThemePart, VisualElement>();
        readonly List<KeyValuePair<ThemePreset, VisualElement>> presetTiles = new List<KeyValuePair<ThemePreset, VisualElement>>();

        public AppearancePanel(Game game, Toasts toasts) : base("panel", "appearance-panel")
        {
            this.game = game;
            this.toasts = toasts;
            VisualElement headRight, headCol;
            Root.Add(Banner.Head(Art.Sprite(Art.Skill("appearance"), 0, "Appearance"), "Appearance", out headRight, out headCol));
            headCol.Add(Ui.Text("Your character and the game's look. Purely cosmetic.", "dim", "small"));

            foreach (CosmeticSlot slot in System.Enum.GetValues(typeof(CosmeticSlot)))
            {
                if (game.Content.CosmeticsFor(slot).Count == 0) continue;
                if (slot == CosmeticSlot.Cursor && Device.TouchOnly) continue; // no pointer on phones and tablets
                if (CosmeticDef.IsLook(slot)) continue; // on the Character page
                slots.Add(slot);
            }

            var main = Banner.Card("appear-main");
            var pages = Ui.Div("appear-pages");
            charTab = Ui.Btn("Character", () => SetPage(true), "tab", "appear-page-tab");
            uiTab = Ui.Btn("UI", () => SetPage(false), "tab", "appear-page-tab");
            pages.Add(charTab);
            pages.Add(uiTab);
            main.Add(pages);

            charPage = new Carousel("appear-char-page");
            charPage.Add(CharacterEditor());
            main.Add(charPage);

            uiPage = Ui.Div("appear-ui-page");
            // One line of tabs on a rule; sideways scroll when they don't fit (portrait).
            var tabRow = Ui.Div("appear-tabs");
            var tabScroll = new Carousel("appear-tab-scroll");
            tabScroll.SetHorizontal(true);
            for (int i = 0; i < slots.Count; i++)
            {
                int index = i;
                var b = Ui.Btn("", () => SetTab(index), "tab", "appear-tab");
                b.Add(Ui.Text(SlotTitle(slots[i]), "appear-tab-name"));
                var count = Banner.Tag("", "small", "appear-tab-count");
                Ui.Show(count, slots[i] != CosmeticSlot.Theme); // colours are free: nothing to count
                b.Add(count);
                slotTabs.Add(b);
                slotCounts.Add(count);
                tabScroll.Add(b);
            }
            tabRow.Add(tabScroll);
            uiPage.Add(tabRow);

            gridScroll = new Carousel("appear-grid-scroll");
            grid = Ui.Div("appear-grid");
            gridScroll.Add(grid);
            uiPage.Add(gridScroll);

            // Detail bar: the picked tile's preview, name and description, then its one main action as a ribbon
            // (Equip / Buy in shop), or an EQUIPPED tag.
            detail = Ui.Div("appear-detail");
            detailArt = Ui.Div("appear-detail-art");
            detail.Add(detailArt);
            var text = Ui.Div("appear-detail-text");
            detailName = Ui.Text("", "h2", "appear-detail-name");
            detailDesc = Ui.Text("", "dim", "small", "appear-detail-desc");
            text.Add(detailName);
            text.Add(detailDesc);
            detail.Add(text);
            detailTag = Banner.Tag("EQUIPPED", "appear-detail-tag");
            detail.Add(detailTag);
            action = Ui.Btn("Equip", Act);
            detailRibbon = Banner.Ribbon(action, "appear-ribbon");
            detail.Add(detailRibbon);
            uiPage.Add(detail);

            // Scrolls when the wheels and presets don't fit (portrait: two by two). A wheel keeps its own drags.
            colorsScroll = new Carousel("appear-colors-scroll");
            colors = ColorsCard();
            colorsScroll.Add(colors);
            uiPage.Add(colorsScroll);

            main.Add(uiPage);

            Root.Add(main);
            SetPage(true);
            SetTab(0);
        }

        /// <summary>Opens on the character editor.</summary>
        public override void OnShow() { SetPage(true); SetMastery(game.OutfitOf().IsMastery); }

        void SetPage(bool character)
        {
            charTab.EnableInClassList("selected", character);
            uiTab.EnableInClassList("selected", !character);
            onCharacter = character;
            Ui.Show(charPage, character);
            Ui.Show(uiPage, !character);
            builtFor = 0;
            check.Reset();
        }

        void SetTab(int t)
        {
            tab = t;
            for (int i = 0; i < slotTabs.Count; i++) slotTabs[i].EnableInClassList("selected", i == tab);
            bool colorTab = OnColors;
            Ui.Show(gridScroll, !colorTab);
            Ui.Show(detail, !colorTab);
            Ui.Show(colorsScroll, colorTab);
            builtFor = 0;
            check.Reset();
        }

        bool OnColors { get { return slots.Count > 0 && slots[tab] == CosmeticSlot.Theme; } }

        // ---------------- Character ----------------

        /// <summary>The hero (the front portrait in the look, outfit and weapon worn, repainted live by PlayerLook; total
        /// level on top, the profile name on a plank, Random and Reset), then a section per part: swatches, outfit tiles,
        /// weapon toggle.</summary>
        VisualElement CharacterEditor()
        {
            var page = Ui.Div("char-editor");
            var hero = Ui.Div("char-hero");
            hero.Add(Banner.Portrait(Art.Sprite(Art.Character("player"), 0, "Player"), "", out heroLevel, "char-portrait"));
            hero.Add(Banner.Plank("", true, out heroName, "char-plank"));
            heroOutfit = Ui.Text("", "h2", "char-hero-outfit");
            heroMastery = Ui.Text("", "dim", "small");
            hero.Add(heroOutfit);
            hero.Add(heroMastery);
            var buttons = Ui.Div("char-buttons");
            buttons.Add(Ui.Btn("Random", Randomize, "btn-small"));
            buttons.Add(Ui.Btn("Reset", () => { game.ResetLook(); SetMastery(false); }, "btn-ghost", "btn-small"));
            hero.Add(buttons);
            page.Add(hero);

            var parts = Ui.Div("char-parts");
            var rows = Ui.Div("char-colors");
            parts.Add(rows);
            foreach (var part in CharacterLooks.Parts)
            {
                var row = Ui.Div("char-row", "char-color-row");
                partRows[part] = row;
                Label name;
                row.Add(Banner.Section(CharacterLooks.PartName(part), out name));
                pickedNames[part] = name;
                var chips = Ui.Div("char-swatches");
                var list = new List<KeyValuePair<LookOption, VisualElement>>();
                foreach (var o in CharacterLooks.Options(part))
                {
                    var chip = Ui.Div("char-swatch");
                    chip.style.backgroundColor = PlayerLook.ColorOf(o); // the option's colour is data, not look
                    chip.Add(Banner.Diamond());
                    var p = part;
                    var opt = o;
                    Ui.OnClick(chip, e => { if (!charPage.Dragged) game.SetLook(p, opt.Id); });
                    HoverCard.Hint(chip, o.Name);
                    chips.Add(chip);
                    list.Add(new KeyValuePair<LookOption, VisualElement>(o, chip));
                }
                swatches[part] = list;
                row.Add(chips);
                rows.Add(row);
            }
            parts.Add(OutfitRow());
            parts.Add(WeaponRow());
            page.Add(parts);
            return page;
        }

        /// <summary>The outfits, with a switch: Everyday (a tile per shape, the portrait wearing it in your colours; a click on
        /// one you don't own shows it in the shop) or Mastery (one per skill, unlocked at level 99 in it: name, or your level
        /// and a bar until then). Click to wear.</summary>
        VisualElement OutfitRow()
        {
            var row = Ui.Div("char-row", "char-outfits-row");
            var head = Banner.Section("Outfit", out outfitName);
            var seg = Banner.Seg("char-outfit-seg");
            everydayBtn = Ui.Btn("Everyday", () => SetMastery(false), "seg-btn");
            masteryBtn = Ui.Btn("", () => SetMastery(true), "seg-btn");
            seg.Add(everydayBtn);
            seg.Add(masteryBtn);
            head.Add(seg);
            row.Add(head);
            everydayTiles = Ui.Div("char-outfits");
            foreach (var o in CharacterLooks.Outfits)
            {
                if (o.IsMastery) continue;
                var tile = Ui.Div("char-outfit");
                tile.Add(Art.Sprite(PlayerLook.Preview(o), 0, o.Name, "char-outfit-art"));
                tile.Add(Banner.Diamond());
                var def = game.Content.Cosmetic(CosmeticDef.OutfitPrefix + o.Id);
                Ui.OnClick(tile, e => WearLook(def));
                AddLookTile(tile, def);
                everydayTiles.Add(tile);
            }
            row.Add(everydayTiles);
            masteryTiles = Ui.Div("char-outfits", "char-mastery");
            foreach (var o in MasteryOutfits.All(game.Content))
            {
                string skill = game.Content.Skill(o.SkillId).Name;
                var tile = Ui.Div("char-outfit", "char-mastery-tile");
                tile.Add(Art.Sprite(PlayerLook.Preview(o), 0, o.Name, "char-outfit-art"));
                tile.Add(Banner.Well(Art.Sprite(Art.Skill(o.SkillId), 0, skill), "char-mastery-skill"));
                var m = new MasteryTile { Outfit = o, Root = tile, Text = Ui.Text("", "char-mastery-text"), Bar = new Bar("char-mastery-bar") };
                m.Bar.SetColor(Theme.Skill(o.SkillId));
                tile.Add(m.Text);
                tile.Add(m.Bar);
                masteries.Add(m);
                tile.Add(Banner.Diamond());
                var opt = o;
                Ui.OnClick(tile, e =>
                {
                    if (charPage.Dragged) return;
                    if (!game.SetOutfit(opt.Id)) toasts.Show(opt.Name + ": reach level " + MasteryOutfits.Level + " " + skill, "toast-danger");
                });
                HoverCard.Hint(tile, o.Name + ", for level " + MasteryOutfits.Level + " " + skill);
                masteryTiles.Add(tile);
            }
            row.Add(masteryTiles);
            return row;
        }

        void SetMastery(bool on)
        {
            Ui.Show(everydayTiles, !on);
            Ui.Show(masteryTiles, on);
            everydayBtn.EnableInClassList("selected", !on);
            masteryBtn.EnableInClassList("selected", on);
        }

        /// <summary>A .seg toggle, one icon button per look weapon (Art/Ui/look_weapon_&lt;id&gt;; None = an open hand),
        /// its name on hover and in the section title; last, the worn mastery outfit's own tool, if it has one
        /// (Art/Ui/look_tool_&lt;skill&gt;). Look only: combat still shows the real gear.</summary>
        VisualElement WeaponRow()
        {
            var row = Ui.Div("char-row");
            row.Add(Banner.Section("Weapon", out weaponName));
            var chips = Banner.Seg("char-weapons");
            foreach (var w in CharacterLooks.Weapons)
            {
                VisualElement chip;
                if (w.Id == CharacterLooks.ToolWeapon) // free with its outfit; the icon follows the outfit (RefreshCharacter)
                {
                    chip = toolChip = Ui.Btn("", () => { if (!charPage.Dragged) game.SetWeapon(CharacterLooks.ToolWeapon); }, "seg-btn", "char-weapon");
                    HoverCard.Hint(chip, "This outfit's own tool. Only changes how your character looks: combat shows the gear you wear.");
                }
                else
                {
                    var def = game.Content.Cosmetic(CosmeticDef.WeaponPrefix + w.Id);
                    chip = Ui.Btn("", () => WearLook(def), "seg-btn", "char-weapon");
                    chip.Add(Art.Sprite(Art.Load("Ui", "look_weapon_" + w.Id), 0, w.Name, "char-weapon-art"));
                    AddLookTile(chip, def);
                }
                chips.Add(chip);
            }
            row.Add(chips);
            return row;
        }

        void AddLookTile(VisualElement tile, CosmeticDef def)
        {
            HoverCard.Attach(tile, HoverExtra.Cosmetic, def.Id);
            var price = Ui.Text(def.Cost > 0 ? Format.Compact(def.Cost) + "g" : "HALL", "char-price");
            price.pickingMode = PickingMode.Ignore;
            tile.Add(price);
            lookTiles.Add(new LookTile { Def = def, Root = tile, Price = price });
        }

        /// <summary>Wear an owned outfit or weapon; one that isn't is bought in the shop (or in the Reaper's Hall, or on the Slayer page).</summary>
        void WearLook(CosmeticDef def)
        {
            if (charPage.Dragged || game.EquipCosmetic(def.Id)) return;
            if (def.Slot == CosmeticSlot.Weapon && game.SetWeapon(def.LookId)) return; // free with the mastery outfit worn
            if (def.HallOnly) toasts.Show(def.Name + ": bought with souls in the Reaper's Hall", "toast-danger");
            else if (def.SlayerOnly) toasts.Show(def.Name + ": bought with Slayer points on the Slayer page", "toast-danger");
            else if (OpenShop != null) OpenShop(def);
        }

        void Randomize()
        {
            // Among the unlocked ones: a locked pick is refused, and the defaults are always owned.
            while (!game.SetOutfit(CharacterLooks.Outfits[dice.Next(CharacterLooks.Outfits.Length)].Id)) { }
            while (!game.SetWeapon(CharacterLooks.Weapons[dice.Next(CharacterLooks.Weapons.Length)].Id)) { } // and a tool the outfit hasn't got
            SetMastery(game.OutfitOf().IsMastery);
            foreach (var part in CharacterLooks.Parts)
            {
                var options = CharacterLooks.Options(part);
                game.SetLook(part, options[dice.Next(options.Count)].Id);
            }
        }

        void RefreshCharacter()
        {
            var st = game.State;
            Ui.SetText(heroName, st.ProfileName);
            Ui.SetText(heroLevel, "LV " + st.TotalLevel(game.Content));
            foreach (var kv in swatches)
            {
                var look = game.LookOf(kv.Key);
                Ui.SetText(pickedNames[kv.Key], look.Name);
                foreach (var chip in kv.Value) chip.Value.EnableInClassList("picked", chip.Key == look);
            }
            var outfit = game.OutfitOf();
            var weapon = game.WeaponOf();
            Ui.SetText(outfitName, outfit.Name);
            Ui.SetText(weaponName, st.Look.WeaponName());
            foreach (var t in lookTiles)
            {
                bool isOutfit = t.Def.Slot == CosmeticSlot.Outfit;
                // A weapon the mastery outfit worn comes with is free with it.
                bool open = game.OwnsCosmetic(t.Def.Id) || (!isOutfit && t.Def.LookId == outfit.Holds);
                t.Root.EnableInClassList(isOutfit ? "picked" : "selected", t.Def.LookId == (isOutfit ? outfit.Id : weapon.Id));
                t.Root.EnableInClassList("look-locked", !open);
                Ui.Show(t.Price, !open);
            }
            Ui.SetText(masteryBtn, "Mastery " + MasteryOutfits.Unlocked(st) + " / " + masteries.Count);
            foreach (var m in masteries)
            {
                int level = st.Level(m.Outfit.SkillId);
                bool open = !MasteryOutfits.Locked(st, m.Outfit);
                m.Root.EnableInClassList("picked", m.Outfit == outfit);
                m.Root.EnableInClassList("locked", !open);
                Ui.SetText(m.Text, open ? m.Outfit.ShortName : "LV " + level + " / " + MasteryOutfits.Level);
                m.Bar.Set((double)level / MasteryOutfits.Level);
                Ui.Show(m.Bar, !open);
            }
            Ui.Show(heroOutfit, outfit.IsMastery);
            Ui.Show(heroMastery, outfit.IsMastery);
            if (outfit.IsMastery)
            {
                Ui.SetText(heroOutfit, outfit.Name);
                Ui.SetText(heroMastery, "Mastery outfit  ·  " + MasteryOutfits.Level + " " + game.Content.Skill(outfit.SkillId).Name);
            }
            foreach (var kv in partRows) Ui.Show(kv.Value, st.Look.Shows(kv.Key)); // a hood hides the helm; Blade only with the blade
            toolChip.EnableInClassList("selected", weapon.Id == CharacterLooks.ToolWeapon);
            Ui.Show(toolChip, outfit.ToolName != null);
            if (outfit.ToolName != null && outfit != toolShown)
            {
                toolShown = outfit;
                toolChip.Clear();
                toolChip.Add(Art.Sprite(Art.Load("Ui", "look_tool_" + outfit.SkillId), 0, outfit.ToolName, "char-weapon-art"));
            }
        }

        // ---------------- Colours ----------------

        /// <summary>A box per part (its name, a Default / Custom tag, the wheel and its saturation bar: press or drag
        /// to pick), then the
        /// presets as tiles showing their four colours, with Default to undo every pick.</summary>
        VisualElement ColorsCard()
        {
            var card = Ui.Div("appear-colors");
            card.Add(Ui.Text("Pick your own colours. Free, and the whole interface changes as you go.", "dim", "small", "appear-colors-hint"));
            var row = Ui.Div("appear-wheels");
            foreach (var part in ThemeColors.Parts)
            {
                var box = Ui.Div("wheel-box");
                var head = Ui.Div("wheel-head");
                head.Add(Ui.Text(ThemeColors.PartName(part).ToUpperInvariant(), "wheel-title"));
                var state = Banner.Tag("", "small", "wheel-state");
                head.Add(state);
                wheelStates[part] = state;
                box.Add(head);
                var wheel = new ColorWheel();
                var p = part;
                wheel.Picked = pick => game.SetThemeColor(p, pick);
                wheels[part] = wheel;
                box.Add(wheel);
                var bar = new SaturationBar();
                bar.Picked = pick => game.SetThemeColor(p, pick);
                HoverCard.Hint(bar, "Saturation: grey on the left, strongest on the right");
                satBars[part] = bar;
                box.Add(bar);
                wheelBoxes[part] = box;
                row.Add(box);
            }
            card.Add(row);

            var title = Banner.Section("Presets", "one click sets all four", "appear-presets-title");
            title.Add(Ui.Btn("Default", () => game.ResetThemeColors(), "btn-ghost", "btn-small", "appear-default"));
            card.Add(title);
            var presets = Ui.Div("appear-presets");
            foreach (var preset in ThemeColors.Presets)
            {
                var pr = preset;
                var tile = Ui.Div("preset-tile");
                tile.Add(Banner.Diamond());
                var strip = Ui.Div("preset-strip");
                foreach (var part in new[] { ThemePart.Background, ThemePart.Borders, ThemePart.Text, ThemePart.Accent })
                {
                    float r, g, b;
                    ThemeColors.MainColor(part, preset.Of(part), out r, out g, out b);
                    var cell = Ui.Div("preset-cell");
                    cell.style.backgroundColor = new Color(r, g, b); // the preset's colours are data, not look
                    strip.Add(cell);
                }
                tile.Add(strip);
                tile.Add(Ui.Text(preset.Name, "preset-name"));
                Ui.OnClick(tile, e => { if (!colorsScroll.Dragged) game.ApplyThemePreset(pr); });
                presets.Add(tile);
                presetTiles.Add(new KeyValuePair<ThemePreset, VisualElement>(preset, tile));
            }
            card.Add(presets);
            return card;
        }

        void RefreshColors()
        {
            foreach (var part in ThemeColors.Parts)
            {
                ThemePick pick;
                bool has = game.ThemeColor(part, out pick);
                wheels[part].Show(has, pick);
                satBars[part].Show(has, pick);
                ThemePick bg;
                string unset = part == ThemePart.Borders && game.ThemeColor(ThemePart.Background, out bg) ? "Background" : "Default";
                Ui.SetText(wheelStates[part], (!has ? unset : pick.Ring == 0 ? "Grey" : "Custom").ToUpperInvariant());
                wheelStates[part].EnableInClassList("off", !has);
                wheelBoxes[part].EnableInClassList("custom", has);
            }
            foreach (var kv in presetTiles)
            {
                bool on = true;
                foreach (var part in ThemeColors.Parts)
                {
                    ThemePick pick;
                    if (!game.ThemeColor(part, out pick) || !pick.Equals(kv.Key.Of(part))) { on = false; break; }
                }
                kv.Value.EnableInClassList("picked", on);
            }
        }

        // ---------------- Cosmetics ----------------

        public override void Refresh()
        {
            if (onCharacter) { RefreshCharacter(); return; }
            if (OnColors) RefreshColors();
            // Twice a second (or right after a click): tab counts and the detail bar, and the tiles only when what
            // one shows changes (owned, equipped, picked).
            if (!check.Due(0.5f)) return;
            for (int i = 0; i < slots.Count; i++)
                if (slots[i] != CosmeticSlot.Theme) Ui.SetText(slotCounts[i], OwnedCount(slots[i]));
            if (slots.Count == 0 || OnColors) return;
            var slot = slots[tab];
            var sel = Picked(slot);
            var stamp = new Stamp().Add(tab).Add(sel);
            foreach (var c in game.Content.CosmeticsFor(slot))
                stamp = stamp.Add(game.OwnsCosmetic(c.Id) ? 1L : 2L)
                    .Add(game.EquippedCosmetic(c.Slot) == c);
            if (stamp.Changed(ref builtFor)) BuildGrid(slot, sel);
            RefreshDetail(sel);
        }

        string OwnedCount(CosmeticSlot slot)
        {
            var items = game.Content.CosmeticsFor(slot);
            int owned = 0;
            foreach (var c in items) if (game.OwnsCosmetic(c.Id)) owned++;
            return owned + "/" + items.Count;
        }

        /// <summary>The tile picked in a slot's tab: the last one clicked, else what is equipped.</summary>
        CosmeticDef Picked(CosmeticSlot slot)
        {
            string id;
            var c = picked.TryGetValue(slot, out id) ? game.Content.Cosmetic(id) : null;
            return c != null && c.Slot == slot ? c : game.EquippedCosmetic(slot);
        }

        void BuildGrid(CosmeticSlot slot, CosmeticDef sel)
        {
            grid.Clear();
            foreach (var c in game.Content.CosmeticsFor(slot)) grid.Add(Tile(c, c == sel));
        }

        VisualElement Tile(CosmeticDef c, bool isPicked)
        {
            bool owned = game.OwnsCosmetic(c.Id);
            bool equipped = game.EquippedCosmetic(c.Slot) == c;
            var tile = HoverCard.Attach(Ui.Div("cosmetic-tile"), HoverExtra.Cosmetic, c.Id);
            if (c.Slot == CosmeticSlot.Cursor && !c.IsDefault)
            {
                tile.AddToClassList("cursor-try"); // hover the tile to try the cursor (CursorSkin)
                tile.userData = c.Id;
            }
            tile.EnableInClassList("equipped", equipped);
            tile.EnableInClassList("picked", isPicked);
            tile.Add(Banner.Diamond("tile-diamond"));
            tile.Add(Preview(c));
            var info = Ui.Div("tile-info");
            info.Add(Ui.Text(c.Name, "tile-name"));
            if (equipped) info.Add(Ui.Text("EQUIPPED", "tile-state", "state-equipped"));
            else if (owned) info.Add(Ui.Text("OWNED", "tile-state", "state-owned"));
            else if (c.Cost > 0) info.Add(Ui.Text(Format.Compact(c.Cost) + "g", "tile-state", "state-price"));
            else info.Add(Ui.Text(c.HallOnly ? "REAPER'S HALL" : c.SlayerOnly ? "SLAYER POINTS" : "UNLOCKED ELSEWHERE", "tile-state"));
            tile.Add(info);
            Ui.OnClick(tile, e =>
            {
                if (gridScroll.Dragged) return;
                picked[c.Slot] = c.Id;
                check.Reset();
            });
            return tile;
        }

        void RefreshDetail(CosmeticDef c)
        {
            bool owned = game.OwnsCosmetic(c.Id);
            bool equipped = game.EquippedCosmetic(c.Slot) == c;
            if (c != detailShown)
            {
                detailShown = c;
                detailArt.Clear();
                detailArt.Add(Preview(c));
            }
            Ui.SetText(detailName, c.Name);
            Ui.SetText(detailDesc, !owned && c.Cost > 0 ? c.Description + " " + Format.Compact(c.Cost) + "g in the shop." : c.Description);
            Ui.Show(detailTag, equipped);
            bool canAct = !equipped && (owned || c.Cost > 0);
            Ui.Show(detailRibbon, canAct);
            if (!canAct) return;
            Ui.SetText(action, owned ? "Equip" : "Buy in shop");
            action.EnableInClassList("btn-primary", true);
        }

        void Act()
        {
            if (slots.Count == 0 || OnColors) return;
            var c = Picked(slots[tab]);
            check.Reset();
            if (game.OwnsCosmetic(c.Id)) { game.EquipCosmetic(c.Id); return; }
            if (c.Cost > 0 && OpenShop != null) OpenShop(c);
        }

        internal static string SlotTitle(CosmeticSlot slot)
        {
            switch (slot)
            {
                case CosmeticSlot.Theme: return "Colours";
                case CosmeticSlot.Frame: return "Frames";
                case CosmeticSlot.Background: return "Backgrounds";
                case CosmeticSlot.Cursor: return "Cursors";
                case CosmeticSlot.Outfit: return "Outfits";
                case CosmeticSlot.Weapon: return "Weapons";
                default: return slot.ToString();
            }
        }

        /// <summary>Frame: a mini card styled by ".frame-swatch.&lt;id&gt;". Background: a small picture of the scene, styled by ".bg-swatch.&lt;id&gt;".
        /// Cursor: its sprite; hovering the tile shows it (CursorSkin). Outfit: your character in it. Weapon: its icon. Moving cosmetics are
        /// pinned with <see cref="CosmeticFx.Pin"/>. Sizes are in USS (".cosmetic-tile ...", ".shop-cosmetic ..." for the
        /// shop's Cosmetics tab, which shows the same previews).</summary>
        internal static VisualElement Preview(CosmeticDef c)
        {
            var frame = Ui.Div("cosmetic-preview");
            if (c.Slot == CosmeticSlot.Background)
            {
                frame.Add(Ui.Div("bg-swatch", c.Id));
                return frame;
            }
            if (c.Slot == CosmeticSlot.Cursor)
            {
                frame.AddToClassList("cosmetic-cursor");
                if (!c.IsDefault) frame.Add(Art.Sprite(Art.Load("Cursors", c.Id), 0, c.Name, "cursor-swatch"));
                else frame.Add(Ui.Text("System", "dim"));
                return frame;
            }
            if (CosmeticDef.IsLook(c.Slot))
            {
                // The outfit on your character in your colours, or the weapon's icon.
                frame.AddToClassList("cosmetic-look");
                frame.Add(c.Slot == CosmeticSlot.Outfit
                    ? Art.Sprite(PlayerLook.Preview(CharacterLooks.FindOutfit(c.LookId)), 0, c.Name, "look-swatch")
                    : Art.Sprite(Art.Load("Ui", "look_weapon_" + c.LookId), 0, c.Name, "look-swatch", "weapon"));
                return frame;
            }
            var mini = Ui.Div("frame-swatch", c.Id);
            mini.Add(Ui.Div("frame-swatch-line", "short"));
            mini.Add(Ui.Div("frame-swatch-line"));
            mini.Add(Ui.Div("frame-swatch-line"));
            CosmeticFx.Pin(mini, c.Id);
            frame.Add(mini);
            return frame;
        }
    }
}
