using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Combat panel's loadout bar under the scene: four buttons (Rotation, Style, Food, Gear), each an icon, a gold
    /// kicker over what's set, value chips on the right and a chevron. Each opens its popup: the ability rotation, the
    /// style / stance / spell picker with the skill tree, the food picker, the style's loadouts. Also the centred fold
    /// headers ("◆ ROUTE FROM TOWN ◆", the area's name), each on a solid card, that hide the route or the monster cards.
    /// </summary>
    public sealed partial class CombatPanel
    {
        /// <summary>One bar button's live parts.</summary>
        sealed class BarButton
        {
            public VisualElement Root, Icon, Chips;
            public Label Title;
            public readonly List<Label> ChipLabels = new List<Label>();
        }

        BarButton barRotation, barStyle, barFood, barGear;
        VisualElement rotationBody, styleBody;
        VisualElement barPopup; // the Rotation or Style popup while open (Edit closes it)
        long barStamp;

        /// <summary>The bar: Rotation, Style, Food, Gear.</summary>
        VisualElement BuildLoadoutBar()
        {
            var bar = Banner.Card("row", "combat-loadout-bar");
            rotationBody = Ui.Div("combat-rotation-body");
            BuildRotation(rotationBody);
            styleBody = BuildStyleBar();
            barRotation = BarBtn(bar, "ROTATION", "Your abilities: which fire, in what order", () =>
                barPopup = Popup.Open(barRotation.Root, Art.Skill(StyleShown), "Rotation", null, rotationBody, "combat-rotation-popup"));
            barStyle = BarBtn(bar, "STYLE", "Fight with Melee, Archery or Sorcery; the stance or spell; the skill tree", () =>
                barPopup = Popup.Open(barStyle.Root, Art.Skill(StyleShown), "Style", null, styleBody, "combat-style-popup"));
            barFood = BarBtn(bar, "FOOD", "The food you eat in combat", () => foodBox.OpenPicker(barFood.Root));
            barGear = BarBtn(bar, "GEAR", "Your combat gear: the style's " + GearSets.PresetCount + " loadouts", () => OpenGear(barGear.Root));
            barGear.Chips.AddToClassList("wrap");
            barGear.Root.AddToClassList("gear"); // a little wider: three chips
            barStyle.Root.AddToClassList("second"); // portrait: two buttons per row
            Ui.MarkEnds(bar);
            return bar;
        }

        string StyleShown { get { return setStyle ?? CombatStyle.Of(game.Content, game.State); } }

        BarButton BarBtn(VisualElement bar, string kicker, string hint, Action open)
        {
            var b = new BarButton { Root = Ui.Div("row", "combat-bar-btn") };
            b.Icon = Art.Slot(0, "combat-bar-icon");
            b.Root.Add(b.Icon);
            var col = Ui.Div("combat-bar-col");
            col.Add(Ui.Text(kicker, "combat-bar-kicker"));
            b.Title = Ui.Text("", "combat-bar-title");
            col.Add(b.Title);
            b.Root.Add(col);
            b.Chips = Ui.Div("combat-bar-chips");
            b.Root.Add(b.Chips);
            b.Root.Add(Art.Sprite(Art.Load("Ui", "chevron_right"), 0, ">", "combat-bar-chevron"));
            Ui.OnClick(b.Root, e => open());
            HoverCard.Hint(b.Root, hint);
            bar.Add(b.Root);
            return b;
        }

        /// <summary>Sets a button's chips: (text, tone class) pairs; tone null = plain text colour.</summary>
        static void SetChips(BarButton b, List<KeyValuePair<string, string>> chips)
        {
            while (b.ChipLabels.Count < chips.Count)
            {
                var l = Ui.Text("", "combat-bar-chip");
                b.Chips.Add(l);
                b.ChipLabels.Add(l);
            }
            for (int i = 0; i < b.ChipLabels.Count; i++)
            {
                var l = b.ChipLabels[i];
                bool on = i < chips.Count;
                Ui.Show(l, on);
                if (!on) continue;
                Ui.SetText(l, chips[i].Key);
                foreach (var t in new[] { "up", "down", "warn", "gold" }) l.EnableInClassList(t, chips[i].Value == t);
            }
        }

        static List<KeyValuePair<string, string>> Chips(params string[] pairs)
        {
            var list = new List<KeyValuePair<string, string>>();
            for (int i = 0; i + 1 < pairs.Length; i += 2) list.Add(new KeyValuePair<string, string>(pairs[i], pairs[i + 1]));
            return list;
        }

        /// <summary>The four buttons' icons, titles and chips (the combat set, read in RefreshCombatSet's preview).</summary>
        void RefreshLoadoutBar()
        {
            var c = game.Content;
            var st = game.State;
            string style = StyleShown;
            var set = game.GearSet(CombatKey);
            string food = st.FoodItemId;
            var s = new Stamp().Add(style).Add((long)rotation.Count).Add((long)Abilities.Level(st, style)).Add((long)st.Stances.Count)
                .Add(Stances.Picked(st, style)).Add(Spells.Picked(c, st)).Add(Ammo.Free(c, st) ? 1L : 0L).Add(food).Add(st.Bank.Count(food))
                .Add((long)set.Active).Add(Weapon(set, set.Active)).Add((long)gearBarMaxHit).Add((long)gearBarDefence).Add(gearBarSpeed).Add((long)gearVersion);
            foreach (var a in rotation) s = s.Add(a);
            if (!s.Changed(ref barStamp)) return;

            // Rotation: the first ability on (or the style's first) and "1 / 2 slots".
            var all = c.AbilitiesFor(style);
            var first = rotation.Count > 0 ? rotation[0] : all.Count > 0 ? all[0] : null;
            Art.Set(barRotation.Icon, first != null ? Art.Ability(first.Id) : Art.Skill(style));
            int slots = Abilities.Slots(Abilities.Level(st, style));
            Ui.SetText(barRotation.Title, all.Count == 0 ? "No abilities" : rotation.Count == 0 ? "No abilities on"
                : rotation.Count == 1 ? rotation[0].Name : rotation[0].Name + " +" + (rotation.Count - 1));
            SetChips(barRotation, all.Count == 0 ? Chips() : Chips(rotation.Count + " / " + slots + " slots", null));

            // Style: "Melee · Cautious" and the stance's trades (Sorcery: the spell and its casts left).
            Art.Set(barStyle.Icon, Art.Skill(style));
            string styleName = c.Skill(style) != null ? c.Skill(style).Name : style;
            bool free = style == CombatStyle.Of(c, st) && Ammo.Free(c, st);
            if (style == SkillIds.Magic && free)
            {
                Ui.SetText(barStyle.Title, styleName + "  ·  No glyphs needed");
                SetChips(barStyle, Chips());
            }
            else if (style == SkillIds.Magic)
            {
                var spell = Spells.Picked(c, st);
                Ui.SetText(barStyle.Title, styleName + "  ·  " + (spell != null ? spell.Name : "No spell"));
                SetChips(barStyle, spell != null ? Chips(Format.Compact(Spells.CastsLeft(st, spell)) + " casts", Spells.CastsLeft(st, spell) > 0 ? null : "warn") : Chips());
            }
            else
            {
                var stance = Stances.Picked(st, style);
                Ui.SetText(barStyle.Title, styleName + "  ·  " + (stance != null ? stance.Name : "Plain"));
                var chips = new List<KeyValuePair<string, string>>();
                if (stance != null) foreach (var t in StanceTags(stance)) chips.Add(new KeyValuePair<string, string>(t.Key, t.Value ? "up" : "down"));
                SetChips(barStyle, chips);
            }

            // Food: "Shrimp ×8", "Heals 60", "Eats < 40%" (red when there's none).
            var item = c.Item(food);
            long have = item != null ? st.Bank.Count(item.Id) : 0;
            Art.Set(barFood.Icon, item != null ? Art.Item(item.Id) : Art.Skill("food"));
            Ui.SetText(barFood.Title, item != null ? item.Name + " ×" + Format.Compact(have) : "No food");
            int eat = (int)Math.Round(PlayerHealth.AutoEatAt(c, st) * 100);
            SetChips(barFood, item == null ? Chips("Not eating", "warn") : have == 0 ? Chips("None left", "warn")
                : Chips("Heals " + Format.Whole(PlayerHealth.FoodHeal(c, st, item)), "up", "Eats < " + eat + "%", "gold"));

            // Gear: the weapon, "Loadout 1", max hit, speed and defence (from RefreshGear).
            var weapon = c.Item(Weapon(set, set.Active));
            Art.Set(barGear.Icon, weapon != null ? Art.Item(weapon.Id) : Art.Skill("gear"));
            Ui.SetText(barGear.Title, GearSets.PresetName(set.Active));
            SetChips(barGear, Chips(gearBarMaxHit + " max hit", null, gearBarSpeed, null, "+" + gearBarDefence + " def", null));
        }

        // The bar's gear chips, set by RefreshGear for the loadout you fight in.
        int gearBarMaxHit, gearBarDefence;
        string gearBarSpeed = "";

        /// <summary>"── ◆ TITLE ◆ ──" across the panel with a chevron box at the far right; clicking it hides or shows
        /// <paramref name="body"/> (saved under <paramref name="key"/>). Put it on a card: its words don't read
        /// straight on the area's scene. <paramref name="sub"/>, if not null, is a dim line
        /// under the title (set it with Ui.SetText). <paramref name="title"/> is the label to set.</summary>
        VisualElement FoldHeader(string text, string key, VisualElement body, out Label title, out Label sub, bool withSub, params string[] classes)
        {
            var head = Ui.Div(classes);
            head.AddToClassList("fold-head");
            head.Add(Ui.Div("fold-head-spacer"));
            head.Add(Ui.Div("fold-head-line"));
            head.Add(Ui.Div("fold-head-diamond"));
            var col = Ui.Div("fold-head-col");
            title = Ui.Text(text, "fold-head-title");
            col.Add(title);
            sub = null;
            if (withSub) { sub = Ui.Text("", "fold-head-sub"); col.Add(sub); }
            head.Add(col);
            head.Add(Ui.Div("fold-head-diamond"));
            head.Add(Ui.Div("fold-head-line"));
            var chev = Ui.Div("fold-head-chevron");
            chev.Add(Art.Sprite(Art.Load("Ui", "chevron_up"), 0, "^", "fold-head-chevron-icon"));
            head.Add(chev);
            Action<bool> apply = open =>
            {
                head.EnableInClassList("folded", !open);
                Ui.Show(body, open);
            };
            Ui.OnClick(head, e =>
            {
                bool open = head.ClassListContains("folded");
                apply(open);
                Settings.SetOpen(key, open);
                UiSound.Fold(open);
            });
            HoverCard.Hint(head, "Fold or unfold");
            apply(Settings.IsOpen(key, true));
            return head;
        }
    }
}
