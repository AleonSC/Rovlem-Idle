using System.Collections.Generic;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    public sealed partial class ShopPanel : Panel
    {
        // ---------------- Landscape: one box per upgrade line ----------------
        // Three columns (Upgrades, Crew, Gear), each a stack of full boxes. A line of tiers (tools, workers) is one box
        // showing the tier to buy next, with a strip of every tier under it that checks them off as they are bought.

        /// <summary>The landscape Skills tab: Upgrades (tools, the encyclopedia, signal flags, thrift, surplus; Training
        /// for combat), Crew (workers, foreman) and Gear (a held tool such as the spyglass, outfit, gloves, shop gear).</summary>
        void BuildBoxes(SkillDef skill)
        {
            Group("Upgrades", null);
            if (skill.Kind != SkillKind.Combat) TierBox("Tools", "owned", UpgradeKind.Tool);
            Boxes(UpgradeKind.Efficiency);
            if (skill.Kind != SkillKind.Combat)
            {
                Boxes(UpgradeKind.Explore);
                Boxes(UpgradeKind.Thrift);
                Boxes(UpgradeKind.Surplus);
                Group("Crew", null);
                TierBox("Workers", "hired", UpgradeKind.Worker);
                Boxes(UpgradeKind.Foreman);
                Boxes(UpgradeKind.Drill);
            }
            Group("Gear", null);
            BuildHeldTool();
            BuildOutfit();
            BuildGloves();
            BuildShopGear();
        }

        /// <summary>The last <see cref="MakeTile"/>'s text column and level track (null when it has none).</summary>
        VisualElement lastText, lastTrack;

        List<UpgradeDef> OfKind(UpgradeKind kind)
        {
            var list = new List<UpgradeDef>();
            foreach (var u in game.Content.UpgradesForSkill(skillId)) if (u.Kind == kind) list.Add(u);
            return list;
        }

        /// <summary>A box for each upgrade of the kind, added to the current column.</summary>
        void Boxes(UpgradeKind kind)
        {
            foreach (var u in OfKind(kind))
            {
                if (!HitFor(skillId, u.Name)) continue;
                var root = MakeTile(u);
                // The encyclopedia's hover shows where the skill's speed comes from.
                if (kind == UpgradeKind.Efficiency)
                {
                    var b = game.Boosts(skillId);
                    if (lastTrack != null) HoverCard.Hint(lastTrack, game.Content.Skill(skillId).Name + " speed ×"
                        + b.SpeedMultiplier.ToString("0.##") + "\n" + BoostBreakdown(b));
                }
                AddBox(root);
            }
        }

        /// <summary>One box for a line of tiers: a head (title, "2 / 5 owned"), the tier to buy next (or the last,
        /// once all are owned) as a full box, then a strip of every tier: a check on the owned ones, the next in gold.</summary>
        void TierBox(string title, string verb, UpgradeKind kind)
        {
            var list = OfKind(kind);
            if (!list.Exists(u => HitFor(skillId, u.Name))) return; // none, or none the search matches
            int owned = 0;
            UpgradeDef current = null;
            foreach (var u in list)
            {
                if (game.State.UpgradeLevel(u.Id) >= u.MaxLevel) owned++;
                else if (current == null) current = u;
            }
            bool all = current == null;
            if (all) current = list[list.Count - 1];
            var root = MakeTile(current);
            root.AddToClassList("shop-tier-box");
            var head = Ui.Div("shop-tier-head");
            head.Add(Ui.Text(title, "shop-tier-title"));
            head.Add(Ui.Text(owned + " / " + list.Count + " " + verb, "shop-tier-count"));
            root.Insert(0, head);
            var text = lastText;
            if (text != null) text.Insert(0, Ui.Text(all ? "ALL " + verb.ToUpperInvariant() : "NEXT", "shop-tier-kicker"));

            var strip = Ui.Div("shop-tier-strip");
            for (int i = 0; i < list.Count; i++)
            {
                var u = list[i];
                if (i > 0) strip.Add(Ui.Div("shop-tier-line"));
                bool has = game.State.UpgradeLevel(u.Id) >= u.MaxLevel;
                var pip = Ui.Div("shop-tier-pip");
                pip.EnableInClassList("owned", has);
                pip.EnableInClassList("next", !all && u == current);
                pip.EnableInClassList("locked", !has && u != current);
                var well = Ui.Div("shop-well", "shop-tier-well");
                well.Add(HoverCard.Attach(Art.Sprite(Art.Upgrade(u), 0, u.Name, "shop-tier-icon"), WikiKind.Upgrade, u.Id));
                if (has) well.Add(Art.Sprite(Art.Load("Ui", "icon_success"), 0, "Owned", "shop-tier-check"));
                pip.Add(well);
                pip.Add(Ui.Text(TierLabel(u, i), "shop-tier-label"));
                strip.Add(pip);
            }
            root.Add(strip);
            AddBox(root);
        }

        /// <summary>Under a tier: the tool's metal ("Bronze"), or how many work the skill once hired ("3×").</summary>
        static string TierLabel(UpgradeDef u, int i)
        {
            if (u.Kind == UpgradeKind.Worker) return (i + 2) + "×";
            var m = u.Material;
            if (string.IsNullOrEmpty(m)) return "Lv " + u.LevelRequired;
            return char.ToUpperInvariant(m[0]) + m.Substring(1);
        }

        /// <summary>A repeatable upgrade's levels in a box: a gold bar and "4 / 20" (an endless one: "Level 4", no bar).</summary>
        static VisualElement LevelTrack(int level, int max)
        {
            var row = Ui.Div("shop-level-track");
            if (max >= GameRules.EndlessMaxLevel)
            {
                row.Add(Ui.Text("Level " + level + "  ·  no cap", "shop-level-text"));
                return row;
            }
            var bar = new Bar("shop-level-bar");
            bar.Set(max <= 0 ? 0 : (double)level / max);
            row.Add(bar);
            row.Add(Ui.Text(level + " / " + max, "shop-level-text"));
            return row;
        }

        /// <summary>Adds a box to the current column and counts its NEW tag in the column head.</summary>
        void AddBox(VisualElement root)
        {
            groupBody.Add(root);
            if (currentGroup == null) return;
            var sec = new Section { Root = root };
            sec.Tiles.Add(tiles[tiles.Count - 1]);
            currentGroup.Sections.Add(sec);
        }
    }
}
