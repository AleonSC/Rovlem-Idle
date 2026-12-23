using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The bank's detail card for the selected item, a banner card: the framed icon with a "×count" tag, the category
    /// as a kicker, the name, tags (sell price, bonuses), the description and a ◆ rule, then the rest of its simple card
    /// (as on hover; where to get it and what it's used for are folds, <see cref="SectionFold"/>) and the item's buttons.
    /// The placeholder toggle sits at the card's foot.
    /// </summary>
    public sealed partial class BankPanel
    {
        /// <summary>
        /// The selected item's count changed: update the count on the card's icon. When it ran out or came back,
        /// rebuild the detail ("Remove placeholder" appears, and running out of your food un-equips it).
        /// </summary>
        void UpdateDetailCounts()
        {
            if (selectedId == null || detailCard == null) return;
            long now = game.State.Bank.Count(selectedId);
            if (now == detailCount) return;
            if ((now > 0) != (detailCount > 0)) { detailDirty = true; return; }
            detailCount = now;
            if (detailCountLabel != null) Ui.SetText(detailCountLabel, "×" + Format.Compact(now));
        }

        void FillDetailCard()
        {
            detailCard.Clear();
            detailCountLabel = null;
            detailCount = game.State.Bank.Count(selectedId);
            var item = game.Content.Item(selectedId);
            var tip = HoverCard.Tip(WikiKind.Item, selectedId);
            if (tip == null) return;
            // The count goes on the frame's tag instead of the bank chip.
            tip.Chips.RemoveAll(ch => ch.Icon == WikiIcons.Bank);
            var head = Ui.Div("bank-detail-head");
            head.Add(Banner.Portrait(ItemIcon.Make(item, selectedId, "icon-large"), "×" + Format.Compact(detailCount), out detailCountLabel, "bank-detail-portrait"));
            Label kicker;
            head.Add(Banner.Kicker((tip.Subtitle ?? "").ToUpperInvariant(), out kicker, "bank-detail-kicker"));
            head.Add(Ui.Text(tip.Entry.Name, "bank-detail-name"));
            // Tags: the sell price, then the bonuses (the top stat boxes of the hover card).
            var tags = Ui.Div("bank-detail-tags");
            foreach (var ch in tip.Chips)
            {
                Label text;
                tags.Add(Banner.IconTag(HoverCard.ChipIcon(ch.Icon), ch.Icon, out text, "dim", "bank-detail-tag"));
                text.text = ch.Icon == WikiIcons.Coins ? "sells " + ch.Text : ch.Text;
            }
            tip.Chips.Clear();
            foreach (var sec in tip.Sections)
            {
                if (sec.Title != "Overview" && sec.Title != "Stats") continue;
                foreach (var st in sec.Stats)
                {
                    var tag = Banner.Tag(st.Value + " " + st.Label.ToUpperInvariant(), "dim", "bank-detail-tag");
                    tag.EnableInClassList("bad", st.Tone == Wiki.ToneBad);
                    tags.Add(tag);
                }
                sec.Stats.Clear();
            }
            if (tags.childCount > 0) head.Add(tags);
            if (!string.IsNullOrEmpty(tip.Summary)) head.Add(Ui.Text(tip.Summary, "bank-detail-info"));
            tip.Summary = null;
            head.Add(Banner.Rule("bank-detail-rule"));
            detailCard.Add(head);
            // The rest of the simple card (lines, notice, sources, uses), without its own head.
            var rest = Ui.Div("bank-detail-rest");
            HoverCard.Fill(rest, tip, Ui.Div(), own: SectionFold);
            if (rest.childCount > 0) rest[0].RemoveFromHierarchy();
            // The card's own rule would sit right under the head's: keep only one.
            if (rest.childCount > 0 && rest[0].ClassListContains("tooltip-rule")) rest[0].RemoveFromHierarchy();
            if (rest.childCount > 0) detailCard.Add(rest);
        }

        /// <summary>The titles of the folds open on the selected item's card. Kept while the card is rebuilt; another item starts with all closed.</summary>
        readonly HashSet<string> openFolds = new HashSet<string>();
        string foldsFor;

        /// <summary>"Where to get it" and "Used for" on the card: a centred title that opens its centred rows, closed at
        /// first. Null for the other sections, which show as on the hover card.</summary>
        VisualElement SectionFold(WikiSection s)
        {
            if (s.Title != "Where to get it" && s.Title != "Used for") return null;
            string title = s.Title;
            var box = Ui.Div("bank-fold");
            var head = Ui.Div("bank-fold-head");
            head.Add(Ui.Text(HoverCard.SectionTitle(s), "bank-fold-title"));
            head.Add(Art.Sprite(Art.Load("Ui", "chevron_right"), 0, ">", "loot-caret"));
            box.Add(head);
            var list = Ui.Div("bank-fold-list");
            HoverCard.AddLines(list, s);
            box.Add(list);
            box.EnableInClassList("open", openFolds.Contains(title));
            Ui.OnClick(head, e =>
            {
                bool open = !box.ClassListContains("open");
                if (open) openFolds.Add(title); else openFolds.Remove(title);
                FoldMotion.Set(box, list, open);
            });
            return box;
        }

        // The set and loadout the selected gear goes in (reset to the worn one when another item is selected), and
        // whether the set dropdown is open.
        string equipKey, equipFor;
        int equipPreset;
        bool setListOpen;

        /// <summary>One line of the Set dropdown: the set's icon, name and "· wearing" when it's the worn set.</summary>
        VisualElement SetLabel(string key, params string[] classes)
        {
            var c = game.Content;
            var row = Ui.Div(classes);
            row.Add(Art.Sprite(Art.Skill(key), 0, GearSets.Name(c, key), "bank-set-icon"));
            row.Add(Ui.Text(GearSets.Name(c, key), "bank-set-name"));
            if (key == game.WornGearSet) row.Add(Ui.Text("· wearing", "bank-set-note"));
            return row;
        }

        /// <summary>A centred row of the gear picker: a dim label on the left, then <paramref name="body"/>.</summary>
        static VisualElement PickRow(string label, VisualElement body)
        {
            var row = Ui.Div("bank-pick-row");
            row.Add(Ui.Text(label, "bank-pick-label"));
            row.Add(body);
            return row;
        }

        /// <summary>
        /// Gear's Equip with a set and loadout picker: a Set dropdown (the chosen set's icon and name; it opens a list of
        /// every set the item can go in: each combat style (a weapon only its own) and each skill; a skilling outfit or skill gloves only their own), then a
        /// chip per loadout. A gear button beside the dropdown opens the gear window on the chosen set. It opens on the gear's own set (a style piece its style's, an outfit its skill's), else the one you wear. On the worn loadout Equip (the ribbon)
        /// wears it now; another takes it out of the bank and holds it. Rules are in <see cref="Game.EquipTo"/>.
        /// </summary>
        void BuildEquip(ItemDef item)
        {
            var c = game.Content;
            if (equipFor != item.Id || equipKey == null)
            {
                equipFor = item.Id;
                // Style gear (a weapon, plate, leather, robes) opens on its own style's combat set; jewellery on the worn set.
                string style = CombatStyle.IsStyle(item.Equip.SkillId) ? item.Equip.SkillId : null;
                equipKey = Outfits.SkillOf(item) ?? style ?? game.WornGearSet ?? game.CombatSet;
                if (Outfits.WrongSet(c, item.Id, equipKey) != null) equipKey = game.CombatSet;
                equipPreset = game.GearSet(equipKey).Active;
                setListOpen = false;
            }
            bool shared = !GearSets.InSet(item.Equip.Slot);
            if (shared) { equipKey = game.WornGearSet ?? game.CombatSet; equipPreset = game.GearSet(equipKey).Active; }
            else
            {
                var setCol = Ui.Div("bank-set-col");
                var drop = SetLabel(equipKey, "bank-set-drop");
                drop.EnableInClassList("open", setListOpen);
                drop.Add(Art.Sprite(Art.Load("Ui", setListOpen ? "chevron_up" : "chevron_down"), 0, "", "bank-set-chevron"));
                HoverCard.Hint(drop, "The gear set it goes in: click to pick another");
                Ui.OnClick(drop, e => { setListOpen = !setListOpen; detailDirty = true; UiSound.Fold(setListOpen); });
                setCol.Add(drop);
                if (setListOpen)
                {
                    var list = Ui.Div("bank-set-list");
                    foreach (var setKey in GearSets.Keys(c))
                    {
                        if (Outfits.WrongSet(c, item.Id, setKey) != null) continue;
                        var k = setKey;
                        var opt = SetLabel(k, "bank-set-option");
                        opt.EnableInClassList("selected", k == equipKey);
                        HoverCard.Hint(opt, GearSets.Name(c, k) + " gear" + (k == game.WornGearSet ? " (wearing now)" : ""));
                        Ui.OnClick(opt, e =>
                        {
                            equipKey = k;
                            equipPreset = game.GearSet(k).Active;
                            setListOpen = false;
                            detailDirty = true;
                        });
                        list.Add(opt);
                    }
                    setCol.Add(list);
                }
                var setRow = PickRow("Set", setCol);
                if (openGear != null)
                {
                    string gearKey = equipKey;
                    setRow.Add(Ui.IconBtn(Art.Skill("gear"), () => openGear(gearKey), "Open the gear window on your " + GearSets.Name(c, gearKey) + " set", "bank-set-gear"));
                }
                detailBody.Add(setRow);
                var presets = Ui.Div("bank-loadout-chips");
                for (int i = 0; i < GearSets.PresetCount; i++)
                {
                    int index = i;
                    var chip = new Button(() => { equipPreset = index; detailDirty = true; }) { text = (i + 1).ToString() };
                    chip.AddToClassList("banner-chip");
                    chip.EnableInClassList("selected", i == equipPreset);
                    bool wearing = game.IsWornLoadout(equipKey, i);
                    chip.EnableInClassList("worn", wearing);
                    string there;
                    var held = c.Item(game.GearSet(equipKey).Presets[i].TryGetValue(item.Equip.Slot, out there) ? there : null);
                    HoverCard.Hint(chip, GearSets.PresetName(i) + (wearing ? " (wearing now)" : "")
                        + "\n" + Gear.SlotName(item.Equip.Slot) + ": " + (held != null ? held.Name : "empty"));
                    presets.Add(chip);
                }
                detailBody.Add(PickRow("Loadout", presets));
            }

            string key = equipKey;
            int preset = equipPreset;
            bool worn = game.IsWornLoadout(key, preset);
            string set = GearSets.Name(c, key) + " " + GearSets.PresetName(preset).ToLowerInvariant();
            string why = game.CanEquipTo(key, preset, item.Id);
            var equip = Ui.Btn(worn || shared ? "EQUIP" : "EQUIP TO LOADOUT " + (preset + 1), () =>
            {
                string reason;
                if (game.EquipTo(key, preset, item.Id, out reason))
                    toasts.Show("Equipped " + item.Name + " in your " + set + (worn ? "" : " (held there, out of your bank)"), "toast-info", null, Art.Item(item.Id));
                else toasts.Show(reason, "toast-danger");
                dirty = detailDirty = true;
            }, why == null ? "btn-primary" : "btn-secondary");
            equip.SetEnabled(why == null);
            HoverCard.Hint(equip, why ?? (worn ? "Wear it now (" + set + ")" : "Hold it in your " + set + ", out of your bank"));
            var ribbon = Banner.Ribbon(equip, "bank-equip-ribbon");
            ribbon.EnableInClassList("off", why != null);
            detailBody.Add(ribbon);
            if (why != null) detailBody.Add(Ui.Text(why, "bank-equip-why"));
        }

        /// <summary>
        /// A totem's two pocket slots, drawn like the gear window's (<see cref="GearDoll"/>): each shows what's worn there
        /// (a + when empty). Clicking one pockets this totem there, moves it over from the other pocket, or swaps out
        /// what was there; clicking the one holding it takes it out; the slots stay so it can be moved again. Rules are in <see cref="Game.PocketTotem"/>.
        /// </summary>
        void BuildPockets(ItemDef item)
        {
            var st = game.State;
            var c = game.Content;
            var row = Ui.Div("row", "pocket-slots");
            var held = Totems.PocketOf(st, item.Id);
            foreach (var slot in Totems.PocketSlots)
            {
                var sl = slot;
                var worn = c.Item(Gear.Worn(st, sl));
                var stack = Totems.Stack(st, sl);
                var box = Ui.Div("loadout-slot", "pocket-slot");
                box.EnableInClassList("selected", held == sl);
                box.EnableInClassList("empty", worn == null);
                if (worn != null) box.Add(ItemIcon.Plain(worn, worn.Id, "icon-large"));
                else box.Add(Ui.Text("+", "pocket-plus"));
                if (stack != null && worn != null) box.Add(Ui.Text("×" + Format.Compact(stack.Count), "small", "loadout-slot-count"));
                box.Add(Ui.Text(Totems.PocketName(sl), "small", "loadout-slot-name"));
                string why = game.CanPocketTotem(item.Id, sl);
                string what = worn == null ? Totems.PocketName(sl) + ": empty"
                    : Totems.PocketName(sl) + ": " + (stack != null ? Format.Whole(stack.Count) + " × " : "") + worn.Name
                        + (stack != null && worn.Totem != null ? "\n" + Format.Whole(stack.Charges) + " " + Totems.Unit(worn.Totem.Kind) + " left on the current one"
                            + (Totems.ActiveSlot(c, st, worn.Totem.Kind) == sl ? "" : " (waiting)") : "");
                long refund = held == sl ? Totems.Refund(c, st, sl) : 0;
                string act = held == sl ? "Click to take it out (" + (refund > 0 ? Format.Whole(refund) + " back to the bank" : "the started one is used up") + ")"
                    : why != null ? why
                    : held != null && held != sl ? "Click to move your " + item.Name + " here" + (worn != null ? " (swaps places)" : "")
                    : worn != null && worn.Id != item.Id ? "Click to pocket " + item.Name + " here (" + worn.Name + " goes back to the bank)"
                    : "Click to pocket " + item.Name + " here";
                HoverCard.Hint(box, what + "\n" + act);
                Ui.OnClick(box, e =>
                {
                    if (Totems.PocketOf(st, item.Id) == sl)
                    {
                        long before = st.Bank.Count(item.Id);
                        game.Unequip(sl);
                        long back = st.Bank.Count(item.Id) - before;
                        toasts.Show(back > 0 ? Format.Whole(back) + " × " + item.Name + " back to the bank" : "Emptied " + Totems.PocketName(sl).ToLowerInvariant() + " (the started totem was used up)",
                            "toast-info", null, Art.Item(item.Id));
                        dirty = detailDirty = true;
                        return;
                    }
                    string reason;
                    long have = st.Bank.Count(item.Id);
                    bool moving = Totems.PocketOf(st, item.Id) != null && Totems.PocketOf(st, item.Id) != sl;
                    if (game.PocketTotem(item.Id, sl, out reason))
                        toasts.Show(moving ? item.Name + " moved to " + Totems.PocketName(sl).ToLowerInvariant()
                            : Format.Whole(have) + " × " + item.Name + " in " + Totems.PocketName(sl).ToLowerInvariant() + ": " + Totems.Describe(item.Totem),
                            "toast-level", null, Art.Item(item.Id));
                    else toasts.Show(reason, "toast-danger");
                    dirty = detailDirty = true;
                });
                row.Add(box);
            }
            detailBody.Add(row);
        }

        void BuildDetail()
        {
            detailBody.Clear();
            detailFoot.Clear();
            detailCard = null;
            if (foldsFor != selectedId) { foldsFor = selectedId; openFolds.Clear(); }
            var item = game.Content.Item(selectedId);
            detail.EnableInClassList("empty", item == null);
            if (wikiBtn != null) Ui.Show(wikiBtn, item != null);
            if (item == null)
            {
                detailBody.Add(Ui.Text("Select an item", "dim", "bank-detail-empty"));
                return;
            }
            // The banner head and the rest of the simple card (as on hover), then the buttons.
            detailCard = Ui.Div("item-detail-card");
            detailBody.Add(detailCard);
            FillDetailCard();
            var actions = Ui.Div("bank-detail-actions");
            detailBody.Add(actions);
            if (item.Contents != null && game.State.Bank.Count(item.Id) > 0)
            {
                // Searching is the default use (no skill needed, worth more than selling), so it comes first.
                var search = Ui.Div("row", "sell-row", "detail-search-row");
                search.Add(Ui.Btn("Search 1", () => { toasts.Search(game, item.Id, 1); dirty = detailDirty = true; }, "btn-primary"));
                search.Add(Ui.Btn("Search all", () => { toasts.Search(game, item.Id, game.State.Bank.Count(item.Id)); dirty = detailDirty = true; }, "btn-primary"));
                Ui.MarkEnds(search);
                actions.Add(search);
            }
            if (item.Heal > 0)
            {
                bool isFood = game.State.FoodItemId == item.Id;
                actions.Add(Ui.Btn(isFood ? "Equipped as food" : "Use as combat food",
                    () => { game.SetFood(isFood ? null : item.Id); dirty = detailDirty = true; }, isFood ? "btn-ghost" : "btn-secondary"));
            }
            if (item.Stature > 0)
            {
                bool isTea = game.State.TeaItemId == item.Id;
                actions.Add(Ui.Btn(isTea ? "Drinking while thieving" : "Drink while thieving",
                    () => { game.SetTea(isTea ? null : item.Id); dirty = detailDirty = true; }, isTea ? "btn-ghost" : "btn-secondary"));
            }
            if (actions.childCount == 0) actions.RemoveFromHierarchy();
            if (item.Equip != null) BuildEquip(item);
            if (item.Totem != null) BuildPockets(item);

            // The foot: the placeholder toggle (and what a ghost slot is), just above the totals strip. Filing in a tab
            // is done by dragging the tile onto the tab.
            if (game.IsBankPlaceholder(item.Id))
                detailFoot.Add(Ui.Text("Placeholder: this slot waits for the item to come back.", "dim", "small", "detail-line"));
            bool ph = game.HasBankPlaceholder(item.Id);
            var phBtn = Ui.Btn(ph ? "Placeholder: on" : "Placeholder: off", () =>
            {
                bool ghost = game.IsBankPlaceholder(item.Id);
                game.SetBankPlaceholder(item.Id, !ph);
                if (ph && ghost) selectedId = null; // its ghost slot just went
                dirty = detailDirty = true;
            }, "btn-small");
            if (ph) phBtn.AddToClassList("btn-secondary"); // on: gold text on a gold-dark edge
            HoverCard.Hint(phBtn, "Keep an empty ghost slot when this item runs out, so it comes back in the same place.");
            detailFoot.Add(phBtn);
        }
    }
}
