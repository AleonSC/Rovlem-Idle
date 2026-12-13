using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// The character customizer (a colour per <see cref="LookPart"/>, free; <see cref="PlayerLook"/> recolours the
    /// sprites), then cosmetics: one section per slot, a card per cosmetic with a live preview and Buy / Equip.
    /// Rules are in Game (SetLook, BuyCosmetic, EquipCosmetic); the look is in Rovlem.uss ("Cosmetics").
    /// </summary>
    public sealed class AppearancePanel : Panel
    {
        readonly Game game;
        readonly Toasts toasts;
        readonly VisualElement list;
        readonly Carousel scroll;
        long builtFor;
        float nextCheck;
        // Character customizer: one row per part, its swatches and the picked colour's name.
        readonly AnimSprite sidePreview;
        readonly Dictionary<LookPart, List<KeyValuePair<LookOption, VisualElement>>> swatches = new Dictionary<LookPart, List<KeyValuePair<LookOption, VisualElement>>>();
        readonly Dictionary<LookPart, Label> pickedNames = new Dictionary<LookPart, Label>();
        static readonly System.Random dice = new System.Random();

        public AppearancePanel(Game game, Toasts toasts) : base("panel", "appearance-panel")
        {
            this.game = game;
            this.toasts = toasts;
            Root.Add(Ui.Header(Art.Badge(Art.Skill("appearance"), "Appearance", "tone-gold"), "Appearance",
                "Change how the game looks. Purely cosmetic."));
            scroll = new Carousel("panel-scroll");
            sidePreview = new AnimSprite(96, "char-side");
            scroll.Add(Ui.Text("CHARACTER", "section-title"));
            scroll.Add(CharacterCard());
            list = Ui.Div();
            scroll.Add(list);
            Root.Add(scroll);
        }

        public override void OnShow()
        {
            builtFor = 0;
            nextCheck = 0;
            var idle = Clip.Load("player_fight_melee_idle");
            if (idle != null) sidePreview.Play(idle, 2f, true);
        }

        /// <summary>Front and side previews (recoloured live by PlayerLook), a swatch row per part, Random and Reset.</summary>
        VisualElement CharacterCard()
        {
            var card = Ui.Div("card", "char-card");
            var stage = Ui.Div("char-stage");
            stage.Add(Art.Sprite(Art.Character("player"), 96, "Player", "char-front"));
            stage.Add(sidePreview);
            card.Add(stage);

            var parts = Ui.Div("char-parts");
            foreach (var part in CharacterLooks.Parts)
            {
                var row = Ui.Div("char-row");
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
                    chip.RegisterCallback<ClickEvent>(e => { if (!scroll.Dragged) game.SetLook(p, opt.Id); });
                    HoverCard.Hint(chip, o.Name);
                    chips.Add(chip);
                    list.Add(new KeyValuePair<LookOption, VisualElement>(o, chip));
                }
                swatches[part] = list;
                row.Add(chips);
                parts.Add(row);
            }
            var buttons = Ui.Div("row", "char-buttons");
            buttons.Add(Ui.Btn("Random", Randomize, "btn-small"));
            buttons.Add(Ui.Btn("Reset", () => game.ResetLook(), "btn-small"));
            parts.Add(buttons);
            card.Add(parts);
            return card;
        }

        void Randomize()
        {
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
                var picked = game.LookOf(kv.Key);
                Ui.SetText(pickedNames[kv.Key], picked.Name);
                foreach (var chip in kv.Value) chip.Value.EnableInClassList("picked", chip.Key == picked);
            }
        }

        public override void Refresh()
        {
            RefreshCharacter();
            // Twice a second (or right after a click), rebuild only when what a card shows changes:
            // owned, equipped or affordable.
            if (Time.unscaledTime < nextCheck) return;
            nextCheck = Time.unscaledTime + 0.5f;
            var stamp = new Stamp();
            foreach (var c in game.Content.CosmeticList)
                stamp = stamp.Add(game.OwnsCosmetic(c.Id) ? 1L : game.CanBuyCosmetic(c.Id) == null ? 2L : 3L)
                    .Add(game.EquippedCosmetic(c.Slot) == c);
            if (!stamp.Changed(ref builtFor)) return;
            Build();
        }

        void Build()
        {
            list.Clear();
            foreach (CosmeticSlot slot in System.Enum.GetValues(typeof(CosmeticSlot)))
            {
                var items = game.Content.CosmeticsFor(slot);
                if (items.Count == 0) continue;
                if (slot == CosmeticSlot.Cursor && Device.TouchOnly) continue; // no pointer on phones and tablets
                list.Add(Ui.Text(SlotTitle(slot), "section-title"));
                var grid = Ui.Div("card-grid");
                foreach (var c in items) grid.Add(Card(c));
                list.Add(grid);
            }
        }

        static string SlotTitle(CosmeticSlot slot)
        {
            switch (slot)
            {
                case CosmeticSlot.Theme: return "THEMES";
                case CosmeticSlot.Frame: return "FRAMES";
                case CosmeticSlot.Background: return "BACKGROUNDS";
                case CosmeticSlot.Button: return "BUTTONS";
                case CosmeticSlot.Cursor: return "CURSORS";
                default: return slot.ToString().ToUpperInvariant();
            }
        }

        VisualElement Card(CosmeticDef c)
        {
            bool owned = game.OwnsCosmetic(c.Id);
            bool equipped = game.EquippedCosmetic(c.Slot) == c;
            var card = HoverCard.Attach(Ui.Div("card", "cosmetic-card"), HoverExtra.Cosmetic, c.Id);
            if (c.Slot == CosmeticSlot.Cursor && !c.IsDefault)
            {
                card.AddToClassList("cursor-try"); // hover the card to try the cursor (CursorSkin)
                card.userData = c.Id;
            }
            card.EnableInClassList("equipped", equipped);
            card.Add(Preview(c));

            var body = Ui.Div("node-body");
            body.Add(Ui.Text(c.Name, "node-title"));
            body.Add(Ui.Text(c.Description, "dim", "small"));
            if (equipped) body.Add(Ui.Text("Equipped", "cosmetic-tag"));
            else if (owned) body.Add(Ui.Btn("Equip", () => { game.EquipCosmetic(c.Id); nextCheck = 0; }, "btn-small"));
            else if (c.Cost > 0)
            {
                var why = game.CanBuyCosmetic(c.Id);
                var buy = Ui.Btn("Buy " + Format.Compact(c.Cost) + "g", () => Buy(c), "btn-small", "btn-primary");
                buy.SetEnabled(why == null);
                var wrap = Ui.Div("buy-wrap"); // holds the hint: a disabled button gets no pointer events
                wrap.Add(buy);
                HoverCard.Hint(wrap, why);
                body.Add(wrap);
            }
            else body.Add(Ui.Text("Unlocked elsewhere", "dim", "small"));
            card.Add(body);
            return card;
        }

        /// <summary>Theme: swatches inside an element carrying the theme class, so they read its variables.
        /// Frame: a mini card styled by ".frame-swatch.&lt;id&gt;". Background: a tile styled by ".bg-swatch.&lt;id&gt;".
        /// Button: a main and a plain button styled by ".btn-swatch.&lt;id&gt;" (not .btn, so the equipped look
        /// doesn't reach them). Cursor: its sprite; hovering the card shows it (CursorSkin). Moving cosmetics are
        /// pinned with <see cref="CosmeticFx.Pin"/>.</summary>
        static VisualElement Preview(CosmeticDef c)
        {
            if (c.Slot == CosmeticSlot.Theme)
            {
                var p = Ui.Div("cosmetic-preview", c.Id);
                foreach (var s in new[] { "swatch-panel", "swatch-text", "swatch-gold", "swatch-good" })
                    p.Add(Ui.Div("theme-swatch", s));
                return p;
            }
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
                if (!c.IsDefault) frame.Add(Art.Sprite(Art.Load("Cursors", c.Id), 64, c.Name, "cursor-swatch"));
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

        void Buy(CosmeticDef c)
        {
            string why;
            nextCheck = 0;
            if (!game.BuyCosmetic(c.Id, out why)) { toasts.Show(why, "toast-danger"); return; }
            game.EquipCosmetic(c.Id);
            toasts.Show("Unlocked " + c.Name, "toast-level", null, Art.Skill("appearance"));
        }
    }
}
