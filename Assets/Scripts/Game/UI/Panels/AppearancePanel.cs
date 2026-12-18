using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Appearance, compact: the character customizer (a colour per <see cref="LookPart"/> and an <see cref="Outfit"/>
    /// shape, free; <see cref="PlayerLook"/> dresses and recolours the sprites) in a side column, and the interface cosmetics on the right: a tab per slot, a grid of
    /// small tiles (live preview, name, Equipped / Owned / price) and one detail bar with Buy / Equip for the picked tile.
    /// The Theme slot's tab is "Colours" instead: a free colour wheel per <see cref="ThemePart"/>, presets and Default
    /// (<see cref="Game.SetThemeColor"/>; <see cref="Skin"/> puts the picks on the app, so the whole UI previews live).
    /// Portrait has no room for the column: the customizer becomes the first tab.
    /// Rules are in Game (SetLook, BuyCosmetic, EquipCosmetic); the look is in Styles/cosmetics.uss ("Appearance").
    /// </summary>
    public sealed class AppearancePanel : Panel
    {
        /// <summary>The tab index of the customizer (portrait only); slot tabs are 0..n-1.</summary>
        const int CharacterTab = -1;

        readonly Game game;
        readonly Toasts toasts;
        readonly VisualElement body, main, tabRow, grid, detail, detailArt, detailRibbon, detailTag, colors;
        readonly Carousel side, gridScroll, tabScroll, colorsScroll;
        readonly Button charTab, action;
        readonly Label detailName, detailDesc;
        readonly List<CosmeticSlot> slots = new List<CosmeticSlot>();
        readonly List<Button> slotTabs = new List<Button>();
        readonly List<Label> slotCounts = new List<Label>();
        CosmeticDef detailShown;
        readonly Dictionary<CosmeticSlot, string> picked = new Dictionary<CosmeticSlot, string>();
        bool portrait;
        int tab;
        long builtFor;
        Throttle check;

        // Character customizer: one row per part, its swatches and the picked colour's name.
        readonly AnimSprite sidePreview;
        readonly Dictionary<LookPart, List<KeyValuePair<LookOption, VisualElement>>> swatches = new Dictionary<LookPart, List<KeyValuePair<LookOption, VisualElement>>>();
        readonly Dictionary<LookPart, Label> pickedNames = new Dictionary<LookPart, Label>();
        readonly Dictionary<LookPart, VisualElement> partRows = new Dictionary<LookPart, VisualElement>();
        readonly List<KeyValuePair<Outfit, VisualElement>> outfitTiles = new List<KeyValuePair<Outfit, VisualElement>>();
        readonly List<KeyValuePair<LookWeapon, VisualElement>> weaponChips = new List<KeyValuePair<LookWeapon, VisualElement>>();
        Label outfitName, weaponName, heroName, heroLevel;
        VisualElement charCard;
        LookWeapon previewWeapon;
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
                slots.Add(slot);
            }

            body = Ui.Div("appear-body");
            side = new Carousel("appear-side");
            // Landscape: the character card is at least as tall as the column, so it lines up with the cosmetics card
            // (the carousel's list is absolute and can't stretch). It still scrolls when taller.
            side.RegisterCallback<GeometryChangedEvent>(e => MatchHeights());
            sidePreview = new AnimSprite(96, "char-preview");
            side.Add(CharacterCard());
            body.Add(side);

            main = Banner.Card("appear-main");
            // One line of tabs on a gold rule; sideways scroll when they don't fit (portrait).
            tabRow = Ui.Div("appear-tabs");
            tabScroll = new Carousel("appear-tab-scroll");
            tabScroll.SetHorizontal(true);
            charTab = Ui.Btn("Character", () => SetTab(CharacterTab), "tab", "appear-tab");
            tabScroll.Add(charTab);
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
            main.Add(tabRow);

            gridScroll = new Carousel("appear-grid-scroll");
            grid = Ui.Div("appear-grid");
            gridScroll.Add(grid);
            main.Add(gridScroll);

            // Detail bar: the picked tile's preview, name and description, then its one main action as a ribbon
            // (Buy / Equip), or an EQUIPPED tag.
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
            main.Add(detail);

            // Scrolls when the wheels and presets don't fit (portrait: two by two). A wheel keeps its own drags.
            colorsScroll = new Carousel("appear-colors-scroll");
            colors = ColorsCard();
            colorsScroll.Add(colors);
            main.Add(colorsScroll);

            body.Add(main);
            Root.Add(body);
            SetPortrait(false);
        }

        public override void OnShow()
        {
            builtFor = 0;
            check.Reset();
            PlayPreview();
        }

        /// <summary>Landscape: the customizer is a column left of the cosmetics. Portrait: it is the first tab.</summary>
        public override void SetPortrait(bool portrait)
        {
            this.portrait = portrait;
            side.RemoveFromHierarchy();
            if (portrait) main.Insert(main.IndexOf(tabRow) + 1, side);
            else body.Insert(0, side);
            MatchHeights();
            Ui.Show(charTab, portrait);
            if (!portrait && tab == CharacterTab) tab = 0;
            SetTab(tab);
        }

        void MatchHeights()
        {
            if (charCard == null) return;
            // Less the card's top margin: the room the hero portrait juts into.
            float h = portrait ? 0 : side.layout.height - charCard.resolvedStyle.marginTop;
            charCard.style.minHeight = h > 0 && !float.IsNaN(h) ? new StyleLength(h) : new StyleLength(StyleKeyword.Null);
        }

        void SetTab(int t)
        {
            if (t == CharacterTab && !portrait) t = 0;
            if (t >= slots.Count) t = 0;
            tab = t;
            bool character = tab == CharacterTab;
            charTab.EnableInClassList("selected", character);
            for (int i = 0; i < slotTabs.Count; i++) slotTabs[i].EnableInClassList("selected", i == tab);
            bool colorTab = !character && slots.Count > 0 && slots[tab] == CosmeticSlot.Theme;
            Ui.Show(side, !portrait || character);
            Ui.Show(gridScroll, !character && !colorTab);
            Ui.Show(detail, !character && !colorTab);
            Ui.Show(colorsScroll, colorTab);
            builtFor = 0;
            check.Reset();
        }

        // ---------------- Character ----------------

        /// <summary>A banner card: the hero portrait (the look, animated with its weapon, recoloured live by
        /// PlayerLook; total level on top) jutting above the card with the profile name on a plank, a ◆ rule, then a
        /// section per part (swatches, outfit tiles, weapon toggle), Random and Reset.</summary>
        VisualElement CharacterCard()
        {
            var card = charCard = Banner.Card("char-card");
            var hero = Ui.Div("char-hero");
            hero.Add(Banner.Portrait(sidePreview, "", out heroLevel, "char-portrait"));
            hero.Add(Banner.Plank("", true, out heroName, "char-plank"));
            card.Add(hero);
            card.Add(Banner.Rule("char-rule"));

            var parts = Ui.Div("char-parts");
            foreach (var part in CharacterLooks.Parts)
            {
                var row = Ui.Div("char-row");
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
                    Ui.OnClick(chip, e => { if (!side.Dragged) game.SetLook(p, opt.Id); });
                    HoverCard.Hint(chip, o.Name);
                    chips.Add(chip);
                    list.Add(new KeyValuePair<LookOption, VisualElement>(o, chip));
                }
                swatches[part] = list;
                row.Add(chips);
                parts.Add(row);
            }
            parts.Add(OutfitRow());
            parts.Add(WeaponRow());
            var buttons = Ui.Div("char-buttons");
            buttons.Add(Ui.Btn("Random", Randomize, "btn-small"));
            buttons.Add(Ui.Btn("Reset", () => game.ResetLook(), "btn-ghost", "btn-small"));
            parts.Add(buttons);
            card.Add(parts);
            return card;
        }

        /// <summary>One tile per outfit shape: the portrait wearing it in your colours. Click to wear.</summary>
        VisualElement OutfitRow()
        {
            var row = Ui.Div("char-row", "char-outfits-row");
            row.Add(Banner.Section("Outfit", out outfitName));
            var tiles = Ui.Div("char-outfits");
            foreach (var o in CharacterLooks.Outfits)
            {
                var tile = Ui.Div("char-outfit");
                tile.Add(Art.Sprite(PlayerLook.Preview(o), Art.Px2, o.Name, "char-outfit-art"));
                tile.Add(Banner.Diamond());
                var opt = o;
                Ui.OnClick(tile, e =>
                {
                    if (side.Dragged) return;
                    if (!game.SetOutfit(opt.Id)) toasts.Show(opt.Name + ": bought with souls in the Reaper's Hall", "toast-danger");
                });
                HoverCard.Hint(tile, o.Id == ReaperHall.HoodOutfit ? o.Name + " (the Gravecloth Hood, from the Reaper's Hall)" : o.Name);
                tiles.Add(tile);
                outfitTiles.Add(new KeyValuePair<Outfit, VisualElement>(o, tile));
            }
            row.Add(tiles);
            return row;
        }

        /// <summary>A .seg toggle, one icon button per look weapon (Art/Ui/look_weapon_&lt;id&gt;; None = an open hand),
        /// its name on hover and in the section title. Look only: combat still shows the real gear.</summary>
        VisualElement WeaponRow()
        {
            var row = Ui.Div("char-row");
            row.Add(Banner.Section("Weapon", out weaponName));
            var chips = Banner.Seg("char-weapons");
            foreach (var w in CharacterLooks.Weapons)
            {
                var opt = w;
                var chip = Ui.Btn("", () => { if (!side.Dragged) game.SetWeapon(opt.Id); }, "seg-btn", "char-weapon");
                chip.Add(Art.Sprite(Art.Load("Ui", "look_weapon_" + w.Id), Art.Px1, w.Name, "char-weapon-art"));
                HoverCard.Hint(chip, w.Name + ". Only changes how your character looks: combat shows the gear you wear.");
                chips.Add(chip);
                weaponChips.Add(new KeyValuePair<LookWeapon, VisualElement>(w, chip));
            }
            row.Add(chips);
            return row;
        }

        /// <summary>The side preview holds the look weapon (Anim/player_look_&lt;weapon&gt;).</summary>
        void PlayPreview()
        {
            previewWeapon = game.WeaponOf();
            var idle = Clip.Load("player_look_" + previewWeapon.Id);
            if (idle != null) sidePreview.Play(idle, 2f, true);
        }

        void Randomize()
        {
            game.SetWeapon(CharacterLooks.Weapons[dice.Next(CharacterLooks.Weapons.Length)].Id);
            while (!game.SetOutfit(CharacterLooks.Outfits[dice.Next(CharacterLooks.Outfits.Length)].Id)) { } // skips a locked one
            foreach (var part in CharacterLooks.Parts)
            {
                var options = CharacterLooks.Options(part);
                game.SetLook(part, options[dice.Next(options.Count)].Id);
            }
        }

        void RefreshCharacter()
        {
            sidePreview.Tick(Time.unscaledDeltaTime);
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
            Ui.SetText(outfitName, outfit.Name);
            foreach (var t in outfitTiles)
            {
                t.Value.EnableInClassList("picked", t.Key == outfit);
                t.Value.EnableInClassList("locked", ReaperHall.OutfitLocked(game.State, t.Key.Id)); // Gravecloth, until bought
            }
            foreach (var kv in partRows) Ui.Show(kv.Value, st.Look.Shows(kv.Key)); // a hood hides the helm; Blade only with the blade
            var weapon = game.WeaponOf();
            Ui.SetText(weaponName, weapon.Name);
            foreach (var c in weaponChips) c.Value.EnableInClassList("selected", c.Key == weapon);
            if (weapon != previewWeapon) PlayPreview();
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
            RefreshCharacter();
            if (tab != CharacterTab && slots.Count > 0 && slots[tab] == CosmeticSlot.Theme) RefreshColors();
            // Twice a second (or right after a click): tab counts and the detail bar, and the tiles only when what
            // one shows changes (owned, equipped, affordable, picked).
            if (!check.Due(0.5f)) return;
            for (int i = 0; i < slots.Count; i++)
                if (slots[i] != CosmeticSlot.Theme) Ui.SetText(slotCounts[i], OwnedCount(slots[i]));
            if (tab == CharacterTab || slots.Count == 0 || slots[tab] == CosmeticSlot.Theme) return;
            var slot = slots[tab];
            var sel = Picked(slot);
            var stamp = new Stamp().Add(tab).Add(sel);
            foreach (var c in game.Content.CosmeticsFor(slot))
                stamp = stamp.Add(game.OwnsCosmetic(c.Id) ? 1L : game.CanBuyCosmeticNow(c.Id) ? 2L : 3L)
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
            else info.Add(Ui.Text(c.HallOnly ? "REAPER'S HALL" : "UNLOCKED ELSEWHERE", "tile-state"));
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
            string why = owned ? null : game.CanBuyCosmetic(c.Id);
            if (c != detailShown)
            {
                detailShown = c;
                detailArt.Clear();
                detailArt.Add(Preview(c));
            }
            Ui.SetText(detailName, c.Name);
            Ui.SetText(detailDesc, !owned && c.Cost > 0 && why != null ? c.Description + " " + why + "." : c.Description);
            Ui.Show(detailTag, equipped);
            bool canAct = !equipped && (owned || c.Cost > 0);
            Ui.Show(detailRibbon, canAct);
            if (!canAct) return;
            detailRibbon.EnableInClassList("off", !owned && why != null);
            Ui.SetText(action, owned ? "Equip" : "Buy " + Format.Compact(c.Cost) + "g");
            action.EnableInClassList("btn-primary", owned || why == null);
            action.EnableInClassList("btn-secondary", !owned && why != null);
            action.SetEnabled(owned || why == null);
        }

        void Act()
        {
            if (tab == CharacterTab || slots.Count == 0 || slots[tab] == CosmeticSlot.Theme) return;
            var c = Picked(slots[tab]);
            check.Reset();
            if (game.OwnsCosmetic(c.Id)) { game.EquipCosmetic(c.Id); return; }
            string why;
            if (!game.BuyCosmetic(c.Id, out why)) { toasts.Show(why, "toast-danger"); return; }
            game.EquipCosmetic(c.Id);
            toasts.Show("Unlocked " + c.Name, "toast-level", null, Art.Skill("appearance"));
        }

        static string SlotTitle(CosmeticSlot slot)
        {
            switch (slot)
            {
                case CosmeticSlot.Theme: return "Colours";
                case CosmeticSlot.Frame: return "Frames";
                case CosmeticSlot.Background: return "Backgrounds";
                case CosmeticSlot.Button: return "Buttons";
                case CosmeticSlot.Cursor: return "Cursors";
                default: return slot.ToString();
            }
        }

        /// <summary>Frame: a mini card styled by ".frame-swatch.&lt;id&gt;". Background: a tile styled by ".bg-swatch.&lt;id&gt;".
        /// Button: a main and a plain button styled by ".btn-swatch.&lt;id&gt;" (not .btn, so the equipped look
        /// doesn't reach them). Cursor: its sprite; hovering the tile shows it (CursorSkin). Moving cosmetics are
        /// pinned with <see cref="CosmeticFx.Pin"/>. Sizes are in USS (".cosmetic-tile ...").</summary>
        static VisualElement Preview(CosmeticDef c)
        {
            var frame = Ui.Div("cosmetic-preview");
            if (c.Slot == CosmeticSlot.Background)
            {
                var tile = Ui.Div("bg-swatch", c.Id);
                CosmeticFx.Pin(tile, c.Id);
                frame.Add(tile);
                return frame;
            }
            if (c.Slot == CosmeticSlot.Cursor)
            {
                frame.AddToClassList("cosmetic-cursor");
                if (!c.IsDefault) frame.Add(Art.Sprite(Art.Load("Cursors", c.Id), 0, c.Name, "cursor-swatch"));
                else frame.Add(Ui.Text("System", "dim"));
                return frame;
            }
            if (c.Slot == CosmeticSlot.Button)
            {
                frame.AddToClassList("cosmetic-buttons");
                foreach (var b in new[] { Ui.Text("Chop", "btn-swatch", "primary", c.Id), Ui.Text("Sell", "btn-swatch", c.Id) })
                {
                    b.pickingMode = PickingMode.Ignore;
                    CosmeticFx.Pin(b, c.Id);
                    frame.Add(b);
                }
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
