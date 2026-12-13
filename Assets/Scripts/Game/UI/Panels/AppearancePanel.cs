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
        readonly VisualElement body, main, tabRow, grid, detail, colors;
        readonly Carousel side, gridScroll;
        readonly Button charTab, action;
        readonly Label detailName, detailDesc, detailTag;
        readonly List<CosmeticSlot> slots = new List<CosmeticSlot>();
        readonly List<Button> slotTabs = new List<Button>();
        readonly Dictionary<CosmeticSlot, string> picked = new Dictionary<CosmeticSlot, string>();
        bool portrait;
        int tab;
        long builtFor;
        float nextCheck;

        // Character customizer: one row per part, its swatches and the picked colour's name.
        readonly AnimSprite sidePreview;
        readonly Dictionary<LookPart, List<KeyValuePair<LookOption, VisualElement>>> swatches = new Dictionary<LookPart, List<KeyValuePair<LookOption, VisualElement>>>();
        readonly Dictionary<LookPart, Label> pickedNames = new Dictionary<LookPart, Label>();
        readonly Dictionary<LookPart, VisualElement> partRows = new Dictionary<LookPart, VisualElement>();
        readonly List<KeyValuePair<Outfit, VisualElement>> outfitTiles = new List<KeyValuePair<Outfit, VisualElement>>();
        readonly List<KeyValuePair<LookWeapon, VisualElement>> weaponChips = new List<KeyValuePair<LookWeapon, VisualElement>>();
        Label outfitName, weaponName;
        VisualElement charCard;
        LookWeapon previewWeapon;
        static readonly System.Random dice = new System.Random();

        // Colour scheme: a wheel and a "Default / Custom" label per part (unset Borders says "Background": it follows it).
        readonly Dictionary<ThemePart, ColorWheel> wheels = new Dictionary<ThemePart, ColorWheel>();
        readonly Dictionary<ThemePart, Label> wheelStates = new Dictionary<ThemePart, Label>();

        public AppearancePanel(Game game, Toasts toasts) : base("panel", "appearance-panel")
        {
            this.game = game;
            this.toasts = toasts;
            Root.Add(Ui.Header(Art.Badge(Art.Skill("appearance"), "Appearance", "tone-gold"), "Appearance",
                "Your character and the game's look. Purely cosmetic."));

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
            sidePreview = new AnimSprite(96, "char-side");
            side.Add(CharacterCard());
            body.Add(side);

            main = Ui.Div("card", "appear-main");
            tabRow = Ui.Div("appear-tabs");
            charTab = Ui.Btn("Character", () => SetTab(CharacterTab), "tab", "appear-tab");
            tabRow.Add(charTab);
            for (int i = 0; i < slots.Count; i++)
            {
                int index = i;
                var b = Ui.Btn(SlotTitle(slots[i]), () => SetTab(index), "tab", "appear-tab");
                slotTabs.Add(b);
                tabRow.Add(b);
            }
            main.Add(tabRow);

            gridScroll = new Carousel("appear-grid-scroll");
            grid = Ui.Div("appear-grid");
            gridScroll.Add(grid);
            main.Add(gridScroll);

            detail = Ui.Div("appear-detail");
            var text = Ui.Div("appear-detail-text");
            detailName = Ui.Text("", "appear-detail-name");
            detailDesc = Ui.Text("", "dim", "small", "appear-detail-desc");
            text.Add(detailName);
            text.Add(detailDesc);
            detail.Add(text);
            detailTag = Ui.Text("Equipped", "cosmetic-tag");
            detail.Add(detailTag);
            action = Ui.Btn("Equip", Act, "btn-small");
            detail.Add(action);
            main.Add(detail);

            colors = ColorsCard();
            main.Add(colors);

            body.Add(main);
            Root.Add(body);
            SetPortrait(false);
        }

        public override void OnShow()
        {
            builtFor = 0;
            nextCheck = 0;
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
            float h = portrait ? 0 : side.layout.height;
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
            Ui.Show(colors, colorTab);
            builtFor = 0;
            nextCheck = 0;
        }

        // ---------------- Character ----------------

        /// <summary>Front and side previews (recoloured live by PlayerLook), a swatch row per part, Random and Reset.</summary>
        VisualElement CharacterCard()
        {
            var card = charCard = Ui.Div("card", "char-card");
            var stage = Ui.Div("char-stage");
            stage.Add(Art.Sprite(Art.Character("player"), 96, "Player", "char-front"));
            stage.Add(sidePreview);
            card.Add(stage);

            var parts = Ui.Div("char-parts");
            foreach (var part in CharacterLooks.Parts)
            {
                var row = Ui.Div("char-row");
                partRows[part] = row;
                var label = Ui.Div("char-label");
                label.Add(Ui.Text(CharacterLooks.PartName(part).ToUpperInvariant(), "char-part"));
                var name = Ui.Text("", "char-picked");
                label.Add(name);
                pickedNames[part] = name;
                row.Add(label);
                var chips = Ui.Div("char-swatches");
                var list = new List<KeyValuePair<LookOption, VisualElement>>();
                foreach (var o in CharacterLooks.Options(part))
                {
                    var chip = Ui.Div("char-swatch");
                    chip.style.backgroundColor = PlayerLook.ColorOf(o); // the option's colour is data, not look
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
            var buttons = Ui.Div("row", "char-buttons");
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
            var label = Ui.Div("char-label");
            label.Add(Ui.Text("OUTFIT", "char-part"));
            outfitName = Ui.Text("", "char-picked");
            label.Add(outfitName);
            row.Add(label);
            var tiles = Ui.Div("char-outfits");
            foreach (var o in CharacterLooks.Outfits)
            {
                var tile = Ui.Div("char-outfit");
                tile.Add(Art.Sprite(PlayerLook.Preview(o), Art.Px2, o.Name, "char-outfit-art"));
                var opt = o;
                Ui.OnClick(tile, e => { if (!side.Dragged) game.SetOutfit(opt.Id); });
                HoverCard.Hint(tile, o.Name);
                tiles.Add(tile);
                outfitTiles.Add(new KeyValuePair<Outfit, VisualElement>(o, tile));
            }
            row.Add(tiles);
            return row;
        }

        /// <summary>A chip per look weapon (None = empty-handed). Look only: combat still shows the real gear.</summary>
        VisualElement WeaponRow()
        {
            var row = Ui.Div("char-row");
            var label = Ui.Div("char-label");
            label.Add(Ui.Text("WEAPON", "char-part"));
            weaponName = Ui.Text("", "char-picked");
            label.Add(weaponName);
            row.Add(label);
            var chips = Ui.Div("char-weapons");
            foreach (var w in CharacterLooks.Weapons)
            {
                var opt = w;
                var chip = Ui.Btn(w.Name, () => { if (!side.Dragged) game.SetWeapon(opt.Id); }, "btn-small", "char-weapon");
                chips.Add(chip);
                weaponChips.Add(new KeyValuePair<LookWeapon, VisualElement>(w, chip));
            }
            row.Add(chips);
            HoverCard.Hint(chips, "Only changes how your character looks here. Combat shows the gear you wear.");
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
            game.SetOutfit(CharacterLooks.Outfits[dice.Next(CharacterLooks.Outfits.Length)].Id);
            foreach (var part in CharacterLooks.Parts)
            {
                var options = CharacterLooks.Options(part);
                game.SetLook(part, options[dice.Next(options.Count)].Id);
            }
        }

        void RefreshCharacter()
        {
            sidePreview.Tick(Time.unscaledDeltaTime);
            foreach (var kv in swatches)
            {
                var look = game.LookOf(kv.Key);
                Ui.SetText(pickedNames[kv.Key], look.Name);
                foreach (var chip in kv.Value) chip.Value.EnableInClassList("picked", chip.Key == look);
            }
            var outfit = game.OutfitOf();
            Ui.SetText(outfitName, outfit.Name);
            foreach (var t in outfitTiles) t.Value.EnableInClassList("picked", t.Key == outfit);
            foreach (var kv in partRows) Ui.Show(kv.Value, outfit.Uses(kv.Key)); // a hood hides the helm
            var weapon = game.WeaponOf();
            Ui.SetText(weaponName, weapon.Name);
            foreach (var c in weaponChips) c.Value.EnableInClassList("picked", c.Key == weapon);
            if (weapon != previewWeapon) PlayPreview();
        }

        // ---------------- Colours ----------------

        /// <summary>A wheel per part (press or drag to pick), then the presets and Default.</summary>
        VisualElement ColorsCard()
        {
            var card = Ui.Div("appear-colors");
            card.Add(Ui.Text("Pick your own colours. Free, and the whole interface changes as you go.", "dim", "small", "appear-colors-hint"));
            var row = Ui.Div("appear-wheels");
            foreach (var part in ThemeColors.Parts)
            {
                var box = Ui.Div("wheel-box");
                var label = Ui.Div("char-label");
                label.Add(Ui.Text(ThemeColors.PartName(part).ToUpperInvariant(), "char-part"));
                var state = Ui.Text("", "char-picked");
                label.Add(state);
                wheelStates[part] = state;
                box.Add(label);
                var wheel = new ColorWheel();
                var p = part;
                wheel.Picked = pick => game.SetThemeColor(p, pick);
                wheels[part] = wheel;
                box.Add(wheel);
                row.Add(box);
            }
            card.Add(row);
            var presets = Ui.Div("row", "appear-presets");
            presets.Add(Ui.Btn("Default", () => game.ResetThemeColors(), "btn-small"));
            foreach (var preset in ThemeColors.Presets)
            {
                var pr = preset;
                presets.Add(Ui.Btn(preset.Name, () => game.ApplyThemePreset(pr), "btn-small"));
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
                ThemePick bg;
                string unset = part == ThemePart.Borders && game.ThemeColor(ThemePart.Background, out bg) ? "Background" : "Default";
                Ui.SetText(wheelStates[part], !has ? unset : pick.Ring == 0 ? "Grey" : "Custom");
            }
        }

        // ---------------- Cosmetics ----------------

        public override void Refresh()
        {
            RefreshCharacter();
            if (tab != CharacterTab && slots.Count > 0 && slots[tab] == CosmeticSlot.Theme) RefreshColors();
            // Twice a second (or right after a click): tab counts and the detail bar, and the tiles only when what
            // one shows changes (owned, equipped, affordable, picked).
            if (Time.unscaledTime < nextCheck) return;
            nextCheck = Time.unscaledTime + 0.5f;
            for (int i = 0; i < slots.Count; i++)
                Ui.SetText(slotTabs[i], slots[i] == CosmeticSlot.Theme ? SlotTitle(slots[i]) : SlotTitle(slots[i]) + "  " + OwnedCount(slots[i]));
            if (tab == CharacterTab || slots.Count == 0 || slots[tab] == CosmeticSlot.Theme) return;
            var slot = slots[tab];
            var sel = Picked(slot);
            var stamp = new Stamp().Add(tab).Add(sel);
            foreach (var c in game.Content.CosmeticsFor(slot))
                stamp = stamp.Add(game.OwnsCosmetic(c.Id) ? 1L : game.CanBuyCosmetic(c.Id) == null ? 2L : 3L)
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
            tile.Add(Preview(c));
            var info = Ui.Div("tile-info");
            info.Add(Ui.Text(c.Name, "tile-name"));
            if (equipped) info.Add(Ui.Text("Equipped", "tile-state", "state-equipped"));
            else if (owned) info.Add(Ui.Text("Owned", "tile-state", "state-owned"));
            else if (c.Cost > 0) info.Add(Ui.Text(Format.Compact(c.Cost) + "g", "tile-state", "state-price"));
            else info.Add(Ui.Text("Unlocked elsewhere", "tile-state"));
            tile.Add(info);
            Ui.OnClick(tile, e =>
            {
                if (gridScroll.Dragged) return;
                picked[c.Slot] = c.Id;
                nextCheck = 0;
            });
            return tile;
        }

        void RefreshDetail(CosmeticDef c)
        {
            bool owned = game.OwnsCosmetic(c.Id);
            bool equipped = game.EquippedCosmetic(c.Slot) == c;
            string why = owned ? null : game.CanBuyCosmetic(c.Id);
            Ui.SetText(detailName, c.Name);
            Ui.SetText(detailDesc, !owned && c.Cost > 0 && why != null ? c.Description + " " + why + "." : c.Description);
            Ui.Show(detailTag, equipped);
            bool canAct = !equipped && (owned || c.Cost > 0);
            Ui.Show(action, canAct);
            if (!canAct) return;
            Ui.SetText(action, owned ? "Equip" : "Buy " + Format.Compact(c.Cost) + "g");
            action.EnableInClassList("btn-primary", owned || why == null);
            action.EnableInClassList("btn-secondary", !owned && why != null);
            action.SetEnabled(owned || why == null);
        }

        void Act()
        {
            if (tab == CharacterTab || slots.Count == 0 || slots[tab] == CosmeticSlot.Theme) return;
            var c = Picked(slots[tab]);
            nextCheck = 0;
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
