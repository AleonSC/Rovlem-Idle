using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Appearance: one card with two page tabs. Character (what the page opens on): the customizer, the hero portrait over
    /// what it wears per <see cref="OutfitPart"/>, beside a colour per <see cref="LookPart"/>, the <see cref="Outfit"/>s
    /// (whole, or one part of each) and the look weapon; colours are free, outfits and weapons are bought in the shop and a
    /// locked one shows its price and opens it there (<see cref="PlayerLook"/> dresses and recolours the sprites). UI: the interface cosmetics, a tab per slot, a grid of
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
        Label heroName, heroLevel, outfitTitle, outfitName, weaponName;
        /// <summary>Under the hero: a part, the outfit it comes from and that part of it. A click opens the part's tab.</summary>
        sealed class PartSlot { public OutfitPart Part; public VisualElement Root, Art; public Label Name; public Outfit Shown; }
        readonly List<PartSlot> partSlots = new List<PartSlot>();
        /// <summary>An outfit's tile: the whole outfit or the open tab's part of it, over its name (or its price, or the level so
        /// far and a bar). Def: an everyday one's cosmetic; Skill (its icon, on the whole outfit only: it would cover a wide hat) and
        /// Bar: a mastery one's.</summary>
        sealed class OutfitTile { public Outfit Outfit; public CosmeticDef Def; public VisualElement Root, Art, Skill; public Label Text; public Bar Bar; }
        readonly List<OutfitTile> outfitTiles = new List<OutfitTile>();
        /// <summary>The tabs over the tiles, each with what it picks: null = the full set.</summary>
        readonly List<KeyValuePair<OutfitPart?, Button>> viewTabs = new List<KeyValuePair<OutfitPart?, Button>>();
        OutfitPart? view;
        VisualElement everydayTiles, masteryTiles, weaponChips;
        Button everydayBtn, masteryBtn;
        int masteryCount;
        /// <summary>A weapon's chip: its cosmetic, and the price over it until it's bought.</summary>
        sealed class WeaponChip { public CosmeticDef Def; public VisualElement Root; public Label Price; }
        readonly List<WeaponChip> weapons = new List<WeaponChip>();
        /// <summary>After them, the tools of the mastery outfits with a part worn.</summary>
        readonly List<KeyValuePair<Outfit, Button>> toolChips = new List<KeyValuePair<Outfit, Button>>();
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
        public override void OnShow() { SetPage(true); SetView(null); ShowWorn(); }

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
        /// level on top, the profile name on a plank, a box per part worn, Random and Reset), then the sections: swatches,
        /// outfit tiles, weapon toggle.</summary>
        VisualElement CharacterEditor()
        {
            var page = Ui.Div("char-editor");
            var hero = Ui.Div("char-hero");
            hero.Add(Banner.Portrait(Art.Sprite(Art.Character("player"), 0, "Player"), "", out heroLevel, "char-portrait"));
            hero.Add(Banner.Plank("", true, out heroName, "char-plank"));
            var worn = Ui.Div("char-slots");
            foreach (var part in CharacterLooks.OutfitParts) worn.Add(PartBox(part));
            hero.Add(worn);
            var buttons = Ui.Div("char-buttons");
            buttons.Add(Ui.Btn("Random", Randomize, "btn-small"));
            buttons.Add(Ui.Btn("Reset", () => { game.ResetLook(); ShowWorn(); }, "btn-ghost", "btn-small"));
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

        VisualElement PartBox(OutfitPart part)
        {
            var box = new PartSlot { Part = part, Root = Ui.Div("char-slot"), Art = Ui.Div("sprite", "char-slot-art"), Name = Ui.Text("", "char-slot-name") };
            box.Art.EnableInClassList("small-part", IsSmall(part));
            box.Root.Add(box.Art);
            var text = Ui.Div("char-slot-text");
            text.Add(Ui.Text(CharacterLooks.PartName(part).ToUpperInvariant(), "char-slot-title"));
            text.Add(box.Name);
            box.Root.Add(text);
            box.Root.Add(Banner.Diamond());
            Ui.OnClick(box.Root, e => { if (charPage.Dragged) return; SetView(part); ShowWorn(); });
            partSlots.Add(box);
            return box.Root;
        }

        /// <summary>Boots and gloves are a few pixels: their boxes show them larger.</summary>
        static bool IsSmall(OutfitPart part) { return part == OutfitPart.Legs || part == OutfitPart.Hands; }

        /// <summary>The outfits: tabs for the full set or one part (the tiles then show that part alone), and a switch, Everyday
        /// (in your colours; a click on one you don't own shows it in the shop) or Mastery (one per skill, unlocked at level 99
        /// in it: name, or your level and a bar until then). Click to wear. A robe has no legs to pick.</summary>
        VisualElement OutfitRow()
        {
            var row = Ui.Div("char-row", "char-outfits-row");
            var head = Banner.Section("Outfit", out outfitTitle, out outfitName);
            var seg = Banner.Seg("char-outfit-seg");
            everydayBtn = Ui.Btn("Everyday", () => SetMastery(false), "seg-btn");
            masteryBtn = Ui.Btn("", () => SetMastery(true), "seg-btn");
            seg.Add(everydayBtn);
            seg.Add(masteryBtn);
            head.Add(seg);
            row.Add(head);
            var tabs = Ui.Div("char-view-tabs");
            tabs.Add(ViewTab("Full set", null));
            foreach (var part in CharacterLooks.OutfitParts) tabs.Add(ViewTab(CharacterLooks.PartName(part), part));
            row.Add(tabs);
            everydayTiles = Ui.Div("char-outfits");
            foreach (var o in CharacterLooks.Outfits)
            {
                if (o.IsMastery) continue;
                var t = AddOutfit(o, everydayTiles);
                t.Def = game.Content.Cosmetic(CosmeticDef.OutfitPrefix + o.Id);
                HoverCard.Attach(t.Root, HoverExtra.Cosmetic, t.Def.Id);
            }
            row.Add(everydayTiles);
            masteryTiles = Ui.Div("char-outfits");
            foreach (var o in MasteryOutfits.All(game.Content))
            {
                string skill = game.Content.Skill(o.SkillId).Name;
                var t = AddOutfit(o, masteryTiles);
                t.Skill = Banner.Well(Art.Sprite(Art.Skill(o.SkillId), 0, skill), "char-tile-skill");
                t.Root.Add(t.Skill);
                t.Bar = new Bar("char-tile-bar");
                t.Bar.SetColor(Theme.Skill(o.SkillId));
                t.Root.Add(t.Bar);
                HoverCard.Hint(t.Root, o.Name + ", for level " + MasteryOutfits.Level + " " + skill);
                masteryCount++;
            }
            row.Add(masteryTiles);
            return row;
        }

        Button ViewTab(string text, OutfitPart? part)
        {
            var b = Ui.Btn(text, () => SetView(part), "tab", "char-view-tab");
            viewTabs.Add(new KeyValuePair<OutfitPart?, Button>(part, b));
            return b;
        }

        OutfitTile AddOutfit(Outfit o, VisualElement to)
        {
            var t = new OutfitTile { Outfit = o, Root = Ui.Div("char-tile"), Art = Ui.Div("sprite", "char-tile-art"), Text = Ui.Text("", "char-tile-text") };
            t.Root.Add(t.Art);
            t.Root.Add(t.Text);
            t.Root.Add(Banner.Diamond());
            Ui.OnClick(t.Root, e => Wear(t));
            outfitTiles.Add(t);
            to.Add(t.Root);
            return t;
        }

        /// <summary>What the tiles show and pick: one part of each outfit, or (null) the full set.</summary>
        void SetView(OutfitPart? part)
        {
            view = part;
            foreach (var t in viewTabs) t.Value.EnableInClassList("selected", t.Key == part);
            foreach (var t in outfitTiles)
            {
                bool has = part != OutfitPart.Legs || !t.Outfit.Robed;
                Ui.Show(t.Root, has);
                if (!has) continue;
                ShowPart(t.Art, part, t.Outfit);
                if (t.Skill != null) Ui.Show(t.Skill, part == null);
            }
            Ui.SetText(outfitTitle, part == null ? "OUTFIT" : CharacterLooks.PartName(part.Value).ToUpperInvariant());
            check.Reset();
        }

        /// <summary>One part of an outfit alone, or (null) the character in it; without the part's art, that too.</summary>
        static void ShowPart(VisualElement art, OutfitPart? part, Outfit o)
        {
            var alone = part != null ? PlayerLook.Alone(part.Value, o) : null;
            art.EnableInClassList("part", alone != null);
            art.style.backgroundImage = new StyleBackground(alone != null ? alone : PlayerLook.Preview(o));
        }

        /// <summary>Everyday or Mastery, whichever has what's worn (the open tab's part; a mix's body).</summary>
        void ShowWorn() { SetMastery(game.OutfitOf(view ?? OutfitPart.Body).IsMastery); }

        /// <summary>Wear an outfit or the open tab's part of it. One not owned: bought in the shop, or its level said.</summary>
        void Wear(OutfitTile t)
        {
            if (charPage.Dragged) return;
            var o = t.Outfit;
            if (view == null ? game.SetOutfit(o.Id) : game.SetOutfit(view.Value, o.Id)) return;
            if (o.IsMastery) toasts.Show(o.Name + ": reach level " + MasteryOutfits.Level + " " + game.Content.Skill(o.SkillId).Name, "toast-danger");
            else ShowForSale(t.Def);
        }

        void SetMastery(bool on)
        {
            Ui.Show(everydayTiles, !on);
            Ui.Show(masteryTiles, on);
            everydayBtn.EnableInClassList("selected", !on);
            masteryBtn.EnableInClassList("selected", on);
        }

        /// <summary>A .seg toggle, one icon button per look weapon (Art/Ui/look_weapon_&lt;id&gt;; None = an open hand),
        /// its name on hover and in the section title; last, the tool of each mastery outfit with a part worn
        /// (Art/Ui/look_tool_&lt;skill&gt;, <see cref="ShowTools"/>). Look only: combat still shows the real gear.</summary>
        VisualElement WeaponRow()
        {
            var row = Ui.Div("char-row");
            row.Add(Banner.Section("Weapon", out weaponName));
            weaponChips = Banner.Seg("char-weapons");
            foreach (var w in CharacterLooks.Weapons)
            {
                if (w.Id == CharacterLooks.ToolWeapon) continue; // free with its outfit
                var def = game.Content.Cosmetic(CosmeticDef.WeaponPrefix + w.Id);
                var chip = Ui.Btn("", () => { if (!charPage.Dragged && !game.SetWeapon(def.LookId)) ShowForSale(def); }, "seg-btn", "char-weapon");
                chip.Add(Art.Sprite(Art.Load("Ui", "look_weapon_" + w.Id), 0, w.Name, "char-weapon-art"));
                HoverCard.Attach(chip, HoverExtra.Cosmetic, def.Id);
                var price = Ui.Text(PriceOf(def), "char-price");
                price.pickingMode = PickingMode.Ignore;
                chip.Add(price);
                weapons.Add(new WeaponChip { Def = def, Root = chip, Price = price });
                weaponChips.Add(chip);
            }
            row.Add(weaponChips);
            return row;
        }

        /// <summary>A chip per tool that what's worn brings (rebuilt when that changes).</summary>
        void ShowTools(List<Outfit> bringing)
        {
            int n = 0;
            bool same = true;
            foreach (var o in bringing)
            {
                if (o.ToolName == null) continue;
                same &= n < toolChips.Count && toolChips[n].Key == o;
                n++;
            }
            if (same && n == toolChips.Count) return;
            foreach (var t in toolChips) t.Value.RemoveFromHierarchy();
            toolChips.Clear();
            foreach (var o in bringing)
            {
                if (o.ToolName == null) continue;
                string id = o.Id;
                var chip = Ui.Btn("", () => { if (!charPage.Dragged) game.HoldFrom(id); }, "seg-btn", "char-weapon");
                chip.Add(Art.Sprite(Art.Load("Ui", "look_tool_" + o.SkillId), 0, o.ToolName, "char-weapon-art"));
                HoverCard.Hint(chip, o.ToolName + ", yours while you wear any part of " + o.Name + ". Only changes how your character looks: combat shows the gear you wear.");
                toolChips.Add(new KeyValuePair<Outfit, Button>(o, chip));
                weaponChips.Add(chip);
            }
        }

        static string PriceOf(CosmeticDef def) { return def.Cost > 0 ? Format.Compact(def.Cost) + "g" : def.SlayerOnly ? "SLAYER" : "HALL"; }

        /// <summary>An outfit or weapon not owned: bought in the shop (or in the Reaper's Hall, or on the Slayer page).</summary>
        void ShowForSale(CosmeticDef def)
        {
            if (def.HallOnly) toasts.Show(def.Name + ": bought with souls in the Reaper's Hall", "toast-danger");
            else if (def.SlayerOnly) toasts.Show(def.Name + ": bought with " + Slayer.PointsName + " on the Slayer page", "toast-danger");
            else if (OpenShop != null) OpenShop(def);
        }

        void Randomize()
        {
            // Among the unlocked ones: a locked pick (or a robe's legs) is refused, and the defaults are always owned.
            foreach (var part in CharacterLooks.OutfitParts)
                while (!game.SetOutfit(part, CharacterLooks.Outfits[dice.Next(CharacterLooks.Outfits.Length)].Id)) { }
            var bringing = game.State.Look.Bringing();
            bool done = false;
            while (!done)
            {
                int i = dice.Next(CharacterLooks.Weapons.Length + bringing.Count);
                done = i < bringing.Count ? game.HoldFrom(bringing[i].Id) : game.SetWeapon(CharacterLooks.Weapons[i - bringing.Count].Id);
            }
            ShowWorn();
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
            // What's worn, part by part. A robe hides the legs: they are kept for the next body.
            var whole = game.OutfitOf();
            foreach (var box in partSlots)
            {
                var o = game.OutfitOf(box.Part);
                bool hidden = st.Look.Hidden(box.Part);
                box.Root.EnableInClassList("picked", view == box.Part);
                box.Root.EnableInClassList("off", hidden);
                Ui.SetText(box.Name, hidden ? "Under the robe" : o.Name);
                if (box.Shown == o) continue;
                box.Shown = o;
                ShowPart(box.Art, box.Part, o);
            }
            var worn = view == null ? whole : game.OutfitOf(view.Value);
            Ui.SetText(outfitName, worn == null ? "Mixed" : view != null && st.Look.Hidden(view.Value) ? worn.Name + ", under the robe" : worn.Name);
            Ui.SetText(masteryBtn, "Mastery " + MasteryOutfits.Unlocked(st) + " / " + masteryCount);
            foreach (var t in outfitTiles)
            {
                bool open = game.OwnsOutfit(t.Outfit);
                t.Root.EnableInClassList("picked", t.Outfit == worn);
                t.Root.EnableInClassList("locked", !open);
                if (t.Bar == null)
                {
                    Ui.SetText(t.Text, open ? t.Outfit.Name : PriceOf(t.Def));
                    continue;
                }
                int level = st.Level(t.Outfit.SkillId);
                Ui.SetText(t.Text, open ? t.Outfit.ShortName : "LV " + level + " / " + MasteryOutfits.Level);
                t.Bar.Set((double)level / MasteryOutfits.Level);
                Ui.Show(t.Bar, !open);
            }

            var weapon = game.WeaponOf();
            var bringing = st.Look.Bringing();
            Ui.SetText(weaponName, st.Look.WeaponName());
            foreach (var w in weapons)
            {
                // One that comes with a mastery outfit is free while a part of it is worn.
                bool open = game.OwnsCosmetic(w.Def.Id);
                foreach (var o in bringing) open |= o.Holds == w.Def.LookId;
                w.Root.EnableInClassList("selected", w.Def.LookId == weapon.Id);
                w.Root.EnableInClassList("look-locked", !open);
                Ui.Show(w.Price, !open);
            }
            ShowTools(bringing);
            var held = st.Look.HeldFrom();
            foreach (var t in toolChips) t.Value.EnableInClassList("selected", t.Key == held);
            foreach (var kv in partRows) Ui.Show(kv.Value, st.Look.Shows(kv.Key)); // a hood hides the helm; Blade only with the blade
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
            else info.Add(Ui.Text(c.HallOnly ? "REAPER'S HALL" : c.SlayerOnly ? "SLAYER BOUNTY" : "UNLOCKED ELSEWHERE", "tile-state"));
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
