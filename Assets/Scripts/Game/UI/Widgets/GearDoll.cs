using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The gear slots laid out like a body (head, cape/amulet/ammo, weapon/body/shield, pocket/legs/pocket,
    /// gloves/boots/ring) as square slots joined by gold-dark lines: a slight top-to-bottom gradient, gold corner
    /// brackets, a framed well for the item (a faded silhouette of the slot's kind while empty, Art/Ui/slot_*), a green
    /// ◆ top-right when the bank has better, and a gold edge with a halo on the picked one. Used by the Gear window and
    /// the Combat panel's Gear popup.
    /// </summary>
    public sealed class GearDoll
    {
        public readonly VisualElement Root;
        readonly Dictionary<EquipSlot, VisualElement> cells = new Dictionary<EquipSlot, VisualElement>();

        /// <summary>Where each slot sits on the 3-wide body grid (null = gap).</summary>
        static readonly EquipSlot?[][] Layout =
        {
            new EquipSlot?[] { null, EquipSlot.Head, null },
            new EquipSlot?[] { EquipSlot.Cape, EquipSlot.Amulet, EquipSlot.Ammo },
            new EquipSlot?[] { EquipSlot.Weapon, EquipSlot.Body, EquipSlot.Shield },
            new EquipSlot?[] { EquipSlot.Pocket, EquipSlot.Legs, EquipSlot.Pocket2 },
            new EquipSlot?[] { EquipSlot.Gloves, EquipSlot.Boots, EquipSlot.Ring },
        };

        /// <summary>Connector lines: HLinks[row][i] joins cells i and i+1; VLinks[row][col] joins that row to the next.</summary>
        static readonly bool[][] HLinks =
        {
            new[] { false, false }, new[] { true, true }, new[] { true, true }, new[] { false, false }, new[] { false, false },
        };
        static readonly bool[][] VLinks =
        {
            new[] { false, true, false }, new[] { false, true, false }, new[] { true, true, true }, new[] { true, true, true },
        };

        public GearDoll(Action<EquipSlot> click)
        {
            Root = Ui.Div("loadout-doll");
            for (int r = 0; r < Layout.Length; r++)
            {
                if (r > 0)
                {
                    var links = Ui.Div("row", "loadout-link-row");
                    for (int c = 0; c < 3; c++)
                    {
                        var v = Ui.Div("loadout-link-v");
                        var bar = Ui.Div("loadout-link-line");
                        bar.EnableInClassList("on", VLinks[r - 1][c]);
                        v.Add(bar);
                        links.Add(v);
                    }
                    Ui.MarkEnds(links);
                    Root.Add(links);
                }
                var row = Ui.Div("row", "loadout-doll-row");
                for (int c = 0; c < Layout[r].Length; c++)
                {
                    var cell = Layout[r][c];
                    if (c > 0)
                    {
                        var h = Ui.Div("loadout-link-h");
                        h.EnableInClassList("on", HLinks[r][c - 1]);
                        row.Add(h);
                    }
                    var box = Ui.Div(cell == null ? "loadout-slot-gap" : "loadout-slot");
                    if (cell != null)
                    {
                        var pick = cell.Value;
                        Ui.OnClick(box, e => click(pick));
                        cells[pick] = box;
                    }
                    row.Add(box);
                }
                Root.Add(row);
            }
        }

        static readonly string[] Corners = { "tl", "tr", "bl", "br" };

        /// <summary>The slot's silhouette art (Art/Ui/slot_&lt;key&gt;, drawn by artgen's gear_slots): both pockets share one.</summary>
        static string ArtKey(EquipSlot sl)
        {
            return sl == EquipSlot.Pocket2 ? "pocket" : sl.ToString().ToLowerInvariant();
        }

        /// <summary>Redraw every slot; <paramref name="selected"/> gets the bright edge, <paramref name="clickHint"/> ends
        /// each hover text. True when the bank has something better for any slot.</summary>
        public bool Fill(Game game, EquipSlot? selected, string clickHint)
        {
            var c = game.Content;
            var st = game.State;
            bool better = false;
            foreach (var kv in cells)
            {
                var sl = kv.Key;
                var tab = kv.Value;
                tab.Clear();
                var worn = c.Item(Gear.Worn(st, sl));
                var best = game.BestFor(sl);
                bool up = best != null && (worn == null || best.Id != worn.Id);
                better |= up;
                tab.EnableInClassList("selected", selected.HasValue && sl == selected.Value);
                tab.EnableInClassList("upgrade", up);
                tab.EnableInClassList("empty", worn == null);
                var stack = Totems.Stack(st, sl);
                // The picked slot's gold halo (Art/Ui/glow_ring, shown by USS while .selected), behind everything.
                var glow = Ui.Div("loadout-slot-glow");
                glow.pickingMode = PickingMode.Ignore;
                tab.Add(glow);
                foreach (var corner in Corners)
                {
                    var bracket = Ui.Div("loadout-slot-corner", corner);
                    bracket.pickingMode = PickingMode.Ignore;
                    tab.Add(bracket);
                }
                var well = Ui.Div("loadout-slot-well");
                well.pickingMode = PickingMode.Ignore;
                if (worn != null) well.Add(ItemIcon.Plain(worn, worn.Id, "icon-large"));
                else well.Add(Art.Sprite(Art.Load("Ui", "slot_" + ArtKey(sl)), Art.Px1, Gear.SlotName(sl), "loadout-slot-silhouette"));
                tab.Add(well);
                if (stack != null && worn != null) tab.Add(Ui.Text("×" + Format.Compact(stack.Count), "small", "loadout-slot-count"));
                tab.Add(Ui.Text(Gear.SlotName(sl).ToUpperInvariant(), "small", "loadout-slot-name"));
                // "The bank has better": a small green ◆ top-right (shown by USS while .upgrade).
                var upMark = Ui.Div("loadout-slot-up");
                upMark.pickingMode = PickingMode.Ignore;
                tab.Add(upMark);
                string stats = worn == null ? null : worn.Outfit != null ? "\n" + Outfits.Describe(c, worn.Outfit) : worn.Glove != null ? "\n" + Gloves.Describe(worn.Glove) : worn.HeldTool != null ? "\n" + HeldTools.Describe(c, worn.HeldTool) : worn.Jewel != null ? "\n" + Jewellery.Describe(c, worn.Jewel) : worn.Stealth > 0 ? "\n" + Stealth.Describe(worn) : worn.Equip != null ? "\n" + Gear.Describe(c, worn.Equip, st) : null;
                HoverCard.Hint(tab, (worn != null ? (stack != null ? Format.Whole(stack.Count) + " × " : "") + worn.Name : Gear.SlotName(sl) + ": empty")
                    + (stats ?? "")
                    + (stack != null && worn != null ? "\n" + Format.Whole(stack.Charges) + " " + Totems.Unit(worn.Totem.Kind) + " left on the current one" : "")
                    + (up ? "\nYou have a " + best.Name + " for this slot" : "")
                    + (clickHint != null ? "\n" + clickHint : ""));
            }
            return better;
        }
    }
}
