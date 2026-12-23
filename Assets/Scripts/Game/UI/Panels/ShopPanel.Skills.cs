using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    // The Skills tab: a chip per skill; on the shelves its Upgrades (tools, the encyclopedia, signal flags, thrift, surplus;
    // Training for combat), Crew (workers, foreman, drills; overtime is booked from the skill panel, OvertimeWindow) and Gear
    // (a held tool such as the spyglass, outfit, gloves, training gear). A line of tiers (tools, workers, the spyglass) is one
    // thing: the next tier to buy. The cabinet's base says what the skill gets out of it all.
    public sealed partial class ShopPanel : Panel
    {
        readonly List<string> shopSkills = new List<string>();
        /// <summary>A small red ◆ on each skill chip while that skill has something new.</summary>
        readonly Dictionary<string, VisualElement> chipNew = new Dictionary<string, VisualElement>();
        VisualElement skillChips, skillFacts;
        string skillId;
        // The skill's outfit (Outfits.cs), gloves (Gloves.cs) and next held tool (HeldTools.cs).
        ItemDef outfitItem, glovesItem, heldNext;

        void BuildSkills()
        {
            skillChips = Ui.Div();
            foreach (var s in game.Content.SkillList)
            {
                if (game.Content.UpgradesForSkill(s.Id).Count == 0 && ShopGear(game.Content, s.Id).Count == 0) continue;
                var sid = s.Id;
                shopSkills.Add(sid);
                var chip = Chip(Art.Skill(sid), s.Name, true, sid, () => SelectSkill(sid));
                var dot = Deco("shop-chip-new"); // red ◆: something new for this skill
                Ui.Show(dot, false);
                chip.Add(dot);
                chipNew[sid] = dot;
                skillChips.Add(chip);
            }
            Strip(ShopView.Upgrades, skillChips);
            skillFacts = bases[(int)ShopView.Upgrades] = Ui.Div("shop-base-facts");
        }

        void SelectSkill(string id)
        {
            skillId = id;
            Ui.MarkSelected(skillChips, id);
            if (view == ShopView.Upgrades) Restock(true);
        }

        /// <summary>What the shelves are stocked from: a level or a rank reached (it can open hiring), an upgrade bought, overtime
        /// started or ended (the speed), and which spyglass, outfit and gloves are owned and worn.</summary>
        Stamp SkillSig(Stamp sig)
        {
            var st = game.State;
            sig = sig.Add(skillId).Add(st.Level(skillId)).Add(game.Rank(skillId));
            foreach (var u in game.Content.UpgradesForSkill(skillId)) sig = sig.Add(st.UpgradeLevel(u.Id));
            sig = sig.Add(st.OvertimeLeft(skillId) > 0).Add(st.TempWorkerLeft(skillId) > 0);
            foreach (var it in HeldTools.For(game.Content, skillId)) sig = sig.Add(game.OwnedCount(it.Id));
            sig = sig.Add(game.GearSetItem(skillId, HeldTools.Slot) ?? "");
            var o = Outfits.For(game.Content, skillId);
            if (o != null) sig = sig.Add(game.OutfitsOwned(o.Id)).Add(Gear.Worn(st, EquipSlot.Body) == o.Id);
            var g = Gloves.For(game.Content, skillId);
            if (g != null) sig = sig.Add(game.GlovesOwned(g.Id)).Add(Gear.Worn(st, EquipSlot.Gloves) == g.Id);
            return sig;
        }

        List<Bay> SkillBays()
        {
            var skill = game.Content.Skill(skillId);
            var ups = new Bay("UPGRADES");
            var crew = new Bay("CREW");
            var gear = new Bay("GEAR");
            if (skill.Kind != SkillKind.Combat)
            {
                TierLine(ups.Goods, skill, "tools", "Tools", "owned", UpgradeKind.Tool);
                TierLine(crew.Goods, skill, "workers", "Workers", "hired", UpgradeKind.Worker);
            }
            foreach (var kind in new[] { UpgradeKind.Efficiency, UpgradeKind.Explore, UpgradeKind.Thrift, UpgradeKind.Surplus }) UpgradeLines(ups.Goods, skill, kind, "UPGRADE");
            foreach (var kind in new[] { UpgradeKind.Foreman, UpgradeKind.Drill }) UpgradeLines(crew.Goods, skill, kind, "CREW");
            HeldLine(gear.Goods, skill);
            OutfitLine(gear.Goods, skill);
            GlovesLine(gear.Goods, skill);
            TrainingLines(gear.Goods);
            ShowSkillFacts(skill);
            return new List<Bay> { ups, crew, gear };
        }

        // ---------------- What the shelves hold ----------------

        /// <summary>One thing for a line of tiers: the next one to buy (the last, once all are owned), every tier on the card.</summary>
        void TierLine(List<Good> to, SkillDef skill, string key, string title, string verb, UpgradeKind kind)
        {
            var list = new List<UpgradeDef>();
            foreach (var u in game.Content.UpgradesForSkill(skillId)) if (u.Kind == kind) list.Add(u);
            if (!list.Exists(u => HitFor(skillId, u.Name))) return; // none, or none the search matches
            var next = list.Find(u => game.State.UpgradeLevel(u.Id) < u.MaxLevel);
            int owned = list.FindAll(u => game.State.UpgradeLevel(u.Id) >= u.MaxLevel).Count;
            var g = UpgradeGood(next ?? list[list.Count - 1]);
            g.Key = key;
            g.Name = title;
            g.Kicker = next == null ? title.ToUpperInvariant() : kind == UpgradeKind.Tool ? "NEXT TOOL" : "NEXT WORKER";
            g.Count = next != null ? owned + " / " + list.Count : null;
            if (next == null) { g.Done = "ALL " + verb.ToUpperInvariant(); g.Status = "All " + verb; }
            g.Middle = card =>
            {
                var strip = Ui.Div("shop-tiers");
                for (int i = 0; i < list.Count; i++)
                    strip.Add(TierPip(Art.Upgrade(list[i]), list[i].Name, WikiKind.Upgrade, list[i].Id, TierLabel(list[i], i),
                        game.State.UpgradeLevel(list[i].Id) >= list[i].MaxLevel, list[i] == next));
                card.Add(strip);
                if (next != null && next.Materials.Count > 0)
                {
                    card.Add(Banner.Rule("shop-card-rule", "second"));
                    card.Add(MatRows(next.Materials));
                }
                card.Add(WithIt(skill, kind, next != null, b => b.With(next)));
            };
            to.Add(g);
        }

        /// <summary>A thing for each upgrade of the kind.</summary>
        void UpgradeLines(List<Good> to, SkillDef skill, UpgradeKind kind, string kicker)
        {
            foreach (var x in game.Content.UpgradesForSkill(skillId))
            {
                var u = x;
                if (u.Kind != kind || !HitFor(skillId, u.Name)) continue;
                int lvl = game.State.UpgradeLevel(u.Id);
                var g = UpgradeGood(u);
                if (g.Name.StartsWith(skill.Name + " ", StringComparison.Ordinal)) g.Name = g.Name.Substring(skill.Name.Length + 1); // the skill is the page's
                g.Kicker = u.Repeatable && g.Done == null ? "NEXT LEVEL" : kicker;
                if (g.Lock == null && g.Done == null && u.Repeatable) g.Count = u.Endless ? (lvl > 0 ? "Lv " + lvl : null) : lvl + " / " + u.MaxLevel;
                if (kind != UpgradeKind.Foreman)
                    g.Middle = card =>
                    {
                        if (u.Repeatable) card.Add(LevelTrack(lvl, u));
                        card.Add(WithIt(skill, kind, g.Done == null, b => b.With(u)));
                    };
                to.Add(g);
            }
        }

        Good UpgradeGood(UpgradeDef u)
        {
            int lvl = game.State.UpgradeLevel(u.Id);
            bool maxed = lvl >= u.MaxLevel;
            var g = new Good
            {
                Key = u.Id, Name = u.Name, Title = u.Name, Text = u.Description, Picture = Art.Upgrade(u), Wiki = WikiKind.Upgrade, WikiId = u.Id,
                Upgrade = u, Cost = u.CostAt(lvl), Lock = maxed ? null : game.UpgradeLockReason(u.Id), Done = !maxed ? null : u.Repeatable ? "MAXED" : "OWNED", Owned = maxed,
                Can = () => game.CanBuyNow(u.Id), Why = () => game.CanBuy(u.Id), Buy = () => Buy(u),
            };
            if (g.Lock != null && game.State.Level(u.SkillId) < u.LevelRequired) g.Level = u.LevelRequired;
            g.Status = TagStatus(g);
            return g;
        }

        /// <summary>The tag's second line: "Owned", "Maxed", the level it needs, "Locked", or its price.</summary>
        static string TagStatus(Good g)
        {
            return g.Done == "MAXED" ? "Maxed" : g.Owned ? "Owned" : g.Level > 0 ? "Level " + g.Level : g.Lock != null ? "Locked" : Format.Compact(g.Cost);
        }

        /// <summary>A held tool's tiers (Cartography's spyglass) as one thing, as <see cref="TierLine"/>.</summary>
        void HeldLine(List<Good> to, SkillDef skill)
        {
            var list = HeldTools.For(game.Content, skillId);
            if (!list.Exists(it => HitFor(skillId, it.Name))) return; // none, or none the search matches
            var next = heldNext = list.Find(it => game.OwnedCount(it.Id) == 0);
            var cur = next ?? list[list.Count - 1];
            string worn = game.GearSetItem(skillId, HeldTools.Slot), kind = cur.Name.Substring(cur.Name.IndexOf(' ') + 1); // "Spyglass" for "Bronze Spyglass"
            var g = new Good
            {
                Key = "held", Name = kind, Title = cur.Name, Text = HeldTools.Describe(game.Content, cur.HeldTool), Picture = Art.Item(cur.Id),
                Wiki = WikiKind.Item, WikiId = cur.Id, Cost = cur.HeldTool.Cost, Buy = BuyHeldTool,
                Can = () => next != null && game.CanBuyHeldToolNow(next.Id), Why = () => game.CanBuyHeldTool(cur.Id),
                Kicker = next != null ? "NEXT " + kind.ToUpperInvariant() : kind.ToUpperInvariant(),
                Note = "Only the " + kind.ToLowerInvariant() + " you wear counts, so each tier holds its whole bonus. Buying one that beats what your "
                    + skill.Name + " gear set holds puts it straight in.",
            };
            if (next == null) { g.Done = "ALL BOUGHT"; g.Owned = true; }
            else if (game.State.Level(skillId) < cur.Equip.Level)
            {
                g.Level = cur.Equip.Level;
                g.Lock = "Requires " + skill.Name + " level " + g.Level;
            }
            g.Status = next == null ? "All bought" : TagStatus(g);
            if (next != null) g.Count = list.FindAll(it => game.OwnedCount(it.Id) > 0).Count + " / " + list.Count;
            g.Middle = card =>
            {
                var strip = Ui.Div("shop-tiers");
                foreach (var it in list)
                {
                    var pip = TierPip(Art.Item(it.Id), it.Name, WikiKind.Item, it.Id, MetalName(it.HeldTool.Material), game.OwnedCount(it.Id) > 0, it == next);
                    if (it.Id == worn) pip.Add(Banner.Tag("WORN", "small", "shop-tier-worn"));
                    strip.Add(pip);
                }
                card.Add(strip);
                if (next == null) return;
                card.Add(Banner.Rule("shop-card-rule", "second"));
                card.Add(MatRows(new[] { new ItemStack("bar_" + next.HeldTool.Material, next.HeldTool.Bars) }));
                card.Add(WithIt(skill, UpgradeKind.Tool, true, b => b.With(next)));
            };
            to.Add(g);
        }

        void OutfitLine(List<Good> to, SkillDef skill)
        {
            var it = outfitItem = Outfits.For(game.Content, skillId);
            if (it == null || !HitFor(skillId, it.Name)) return;
            to.Add(WornGood(it, "Outfit", it.Outfit.Cost, "+" + Format.Percent(it.Outfit.XpBonus) + " " + skill.Name + " XP while worn",
                "One item that fills your head, body and legs; taking any of them off sends the whole outfit back to the bank. "
                    + "Wear it in your " + skill.Name + " gear set and it goes on whenever you train it.",
                game.OutfitsOwned(it.Id), EquipSlot.Body, () => game.CanBuyOutfitNow(it.Id), () => game.CanBuyOutfit(it.Id), BuyOutfit));
        }

        void GlovesLine(List<Good> to, SkillDef skill)
        {
            var it = glovesItem = Gloves.For(game.Content, skillId);
            if (it == null || !HitFor(skillId, it.Name)) return;
            var g = WornGood(it, "Gloves", it.Glove.Cost, Gloves.Describe(it.Glove) + " while worn",
                "Wear them in your " + skill.Name + " gear set and they go on whenever you train it.",
                game.GlovesOwned(it.Id), EquipSlot.Gloves, () => game.CanBuyGlovesNow(it.Id), () => game.CanBuyGloves(it.Id), BuyGloves);
            if (g.Done == null && game.State.Level(skillId) < Gloves.Level)
            {
                g.Level = Gloves.Level;
                g.Lock = "Requires " + skill.Name + " level " + Gloves.Level;
                g.Status = TagStatus(g);
            }
            to.Add(g);
        }

        /// <summary>An outfit or a pair of gloves: one to buy, then OWNED (and where to put it on) or WEARING.</summary>
        Good WornGood(ItemDef it, string name, long cost, string effect, string note, long owned, EquipSlot slot, Func<bool> can, Func<string> why, Action buy)
        {
            bool worn = Gear.Worn(game.State, slot) == it.Id;
            var g = new Good
            {
                Key = it.Id, Name = name, Title = it.Name, Text = effect, Kicker = "GEAR", Picture = Art.Item(it.Id), Wiki = WikiKind.Item, WikiId = it.Id,
                Story = it.Description, Cost = cost, Can = can, Why = why, Buy = buy, Done = worn ? "WEARING" : owned > 0 ? "OWNED" : null, Owned = worn || owned > 0,
            };
            g.Status = worn ? "Wearing" : TagStatus(g);
            string says = owned > 0 && !worn ? "In your bank: equip " + (slot == EquipSlot.Gloves ? "them" : "it") + " from the bank or the Gear window." : note;
            g.Middle = card => card.Add(Ui.Text(says, "shop-card-note"));
            return g;
        }

        /// <summary>The gear the shop sells for a skill (ItemDef.ShopPrice with Equip: the combat training sets); a skill with
        /// some gets a chip here.</summary>
        static List<ItemDef> ShopGear(GameContent c, string skillId)
        {
            var list = new List<ItemDef>();
            foreach (var it in c.ItemList) if (it.ShopPrice > 0 && it.Equip != null && it.ShopSkill == skillId) list.Add(it);
            return list;
        }

        /// <summary>The combat training sets: a thing per piece, bought by the amount.</summary>
        void TrainingLines(List<Good> to)
        {
            const string set = "Training ";
            foreach (var x in ShopGear(game.Content, skillId))
            {
                var it = x;
                if (!HitFor(skillId, it.Name)) continue;
                to.Add(new Good
                {
                    Key = it.Id, Name = it.Name.StartsWith(set, StringComparison.Ordinal) ? it.Name.Substring(set.Length) : it.Name, Title = it.Name,
                    Text = Gear.Describe(game.Content, it.Equip), Kicker = "TRAINING GEAR", Story = it.Description, Lots = it, Single = true,
                    Status = Format.Compact(it.ShopPrice), Picture = Art.Item(it.Id), Wiki = WikiKind.Item, WikiId = it.Id,
                    Can = () => game.State.Coins >= it.ShopPrice, Middle = LotFacts(it),
                });
            }
        }

        // ---------------- Buying ----------------

        void Buy(UpgradeDef u)
        {
            string why;
            if (!game.Buy(u.Id, out why)) { toasts.Show(why, "toast-danger"); return; }
            news.Recount();
            var skill = game.Content.Skill(u.SkillId);
            var msg = u.Kind == UpgradeKind.Worker ? u.Name.Replace("Hire a", "Hired a") + "!" : u.Name + " bought";
            if (u.Kind == UpgradeKind.Foreman) msg = u.Name + " hired! Pick a node under the " + skill.Name + " scene";
            else msg += "  " + skill.Name + " ×" + game.Boosts(u.SkillId).SpeedMultiplier.ToString("0.##");
            toasts.Show(msg, "toast-level", null, Art.Upgrade(u));
        }

        void BuyHeldTool()
        {
            var it = heldNext;
            string why;
            if (it == null) return;
            if (!game.BuyHeldTool(it.Id, out why)) { toasts.Show(why, "toast-danger"); return; }
            var skill = game.Content.Skill(it.HeldTool.SkillId);
            bool on = game.GearSetItem(skill.Id, HeldTools.Slot) == it.Id;
            toasts.Show(it.Name + " bought" + (on ? ": it's in your " + skill.Name + " gear set" : ": it's in your bank"), "toast-level", null, Art.Item(it.Id));
        }

        void BuyOutfit()
        {
            string why;
            if (!game.BuyOutfit(outfitItem.Id, out why)) { toasts.Show(why, "toast-danger"); return; }
            toasts.Show(outfitItem.Name + " bought: it's in your bank. Equip it in your " + game.Content.Skill(outfitItem.Outfit.SkillId).Name + " gear set", "toast-level", null, Art.Item(outfitItem.Id));
        }

        void BuyGloves()
        {
            string why;
            if (!game.BuyGloves(glovesItem.Id, out why)) { toasts.Show(why, "toast-danger"); return; }
            toasts.Show(glovesItem.Name + " bought: they're in your bank. Equip them in your " + game.Content.Skill(glovesItem.Glove.SkillId).Name + " gear set", "toast-level", null, Art.Item(glovesItem.Id));
        }

        // ---------------- Parts ----------------

        /// <summary>One tier in a strip: its art in a well (a check once owned, a gold edge on the next) over a short label.</summary>
        static VisualElement TierPip(Texture2D art, string name, WikiKind kind, string id, string label, bool owned, bool next)
        {
            var pip = Ui.Div("shop-tier");
            pip.EnableInClassList("owned", owned);
            pip.EnableInClassList("next", next);
            var well = Ui.Div("shop-tier-well");
            well.Add(HoverCard.Attach(Art.Sprite(art, 0, name, "shop-tier-icon"), kind, id));
            if (owned)
            {
                var check = Deco("shop-tier-check");
                check.Add(Art.Sprite(Art.Load("Ui", "icon_success"), 0, "Owned", "shop-tier-tick"));
                well.Add(check);
            }
            pip.Add(well);
            pip.Add(Ui.Text(label, "shop-tier-label"));
            return pip;
        }

        /// <summary>Under a tier: the tool's metal ("Bronze"), or how many work the skill once hired ("3×").</summary>
        static string TierLabel(UpgradeDef u, int i)
        {
            if (u.Kind == UpgradeKind.Worker) return (i + 2) + "×";
            return string.IsNullOrEmpty(u.Material) ? "Lv " + u.LevelRequired : MetalName(u.Material);
        }

        static string MetalName(string id) { return char.ToUpperInvariant(id[0]) + id.Substring(1); }

        /// <summary>A repeatable upgrade's levels: a gold bar and "4 / 20" (an endless one: "Level 4 · no cap", no bar).</summary>
        static VisualElement LevelTrack(int level, UpgradeDef u)
        {
            var row = Ui.Div("shop-level-track");
            if (!u.Endless)
            {
                var bar = new Bar("shop-level-bar");
                bar.Set((double)level / u.MaxLevel);
                row.Add(bar);
            }
            row.Add(Ui.Text(u.Endless ? "Level " + level + "  ·  no cap" : level + " / " + u.MaxLevel, "shop-level-text"));
            return row;
        }

        /// <summary>What the skill has of a thing now, and with this one bought ("SPEED NOW ×1.9 | WITH IT ×2"); where the skill's
        /// speed comes from on hover. <paramref name="more"/> false: nothing left to buy, only the first.</summary>
        VisualElement WithIt(SkillDef skill, UpgradeKind kind, bool more, Func<SkillBoosts, SkillBoosts> with)
        {
            var b = game.Boosts(skill.Id);
            var facts = Facts();
            Ui.SetText(Fact(facts, FactName(kind) + " NOW"), FactValue(kind, b));
            if (more)
            {
                var then = Fact(facts, "WITH IT");
                then.AddToClassList("gold-text");
                Ui.SetText(then, FactValue(kind, with(b)));
            }
            return HoverCard.Hint(facts, SpeedBreakdown(skill, b));
        }

        static string FactName(UpgradeKind kind)
        {
            switch (kind)
            {
                case UpgradeKind.Worker:
                case UpgradeKind.Drill: return "CREW";
                case UpgradeKind.Thrift: return "KEPT";
                case UpgradeKind.Surplus: return "DOUBLED";
                case UpgradeKind.Explore: return "FEWER SURVEYS";
                default: return "SPEED";
            }
        }

        static string FactValue(UpgradeKind kind, SkillBoosts b)
        {
            switch (kind)
            {
                case UpgradeKind.Worker:
                case UpgradeKind.Drill: return b.WorkerPower.ToString("0.##") + "× items";
                case UpgradeKind.Thrift: return Format.Percent(b.KeepChance);
                case UpgradeKind.Surplus: return Format.Percent(b.ExtraChance);
                case UpgradeKind.Explore: return Format.Percent(b.ExploreCut);
                default: return "×" + b.OwnSpeed.ToString("0.##");
            }
        }

        /// <summary>The cabinet's base: "COOKING SPEED ×1.9 ◆ CREW 3× items ◆ MATERIALS KEPT 8% ◆ DOUBLE OUTPUT 5%", only what the
        /// skill's upgrades here can give.</summary>
        void ShowSkillFacts(SkillDef skill)
        {
            var b = game.Boosts(skill.Id);
            skillFacts.Clear();
            HoverCard.Hint(skillFacts, SpeedBreakdown(skill, b));
            BaseFact(skill.Name.ToUpperInvariant() + " SPEED", FactValue(UpgradeKind.Efficiency, b));
            if (skill.Kind == SkillKind.Combat)
            {
                BaseFact("A SWING EVERY", Format.Seconds(CombatFormulas.AttackSeconds(game.Content, game.State, skill.Id)));
                return;
            }
            var kinds = new HashSet<UpgradeKind>();
            foreach (var u in game.Content.UpgradesForSkill(skill.Id)) kinds.Add(u.Kind);
            if (kinds.Contains(UpgradeKind.Worker) || b.Crew > 1) BaseFact("CREW", FactValue(UpgradeKind.Worker, b));
            if (kinds.Contains(UpgradeKind.Thrift)) BaseFact("MATERIALS KEPT", FactValue(UpgradeKind.Thrift, b));
            if (kinds.Contains(UpgradeKind.Surplus)) BaseFact("DOUBLE OUTPUT", FactValue(UpgradeKind.Surplus, b));
            if (kinds.Contains(UpgradeKind.Explore)) BaseFact("FEWER SURVEYS", FactValue(UpgradeKind.Explore, b));
        }

        void BaseFact(string caps, string value)
        {
            if (skillFacts.childCount > 0) skillFacts.Add(Ui.Div("shop-base-gem"));
            var f = Ui.Div("shop-base-fact");
            f.Add(Ui.Text(caps, "shop-base-label"));
            f.Add(Ui.Text(value, "shop-base-value"));
            skillFacts.Add(f);
        }

        /// <summary>Where a skill's speed and items come from (combat: its training and the swing time).</summary>
        string SpeedBreakdown(SkillDef skill, SkillBoosts b)
        {
            if (skill.Kind == SkillKind.Combat)
                return "Training " + b.EfficiencyLevels + " (+" + Format.Percent(b.EfficiencyBonus) + ")  ·  a swing every "
                    + Format.Seconds(CombatFormulas.AttackSeconds(game.Content, game.State, skill.Id));
            var parts = new List<string>();
            parts.Add(b.Temp ? "You + a temp worker" : b.Workers == 1 ? "1 worker (you)" : b.Workers + " workers"
                + (b.Overtime ? " on overtime (×" + b.WorkerPower.ToString("0.##") + ")" : b.DrillBonus > 0 ? " drilled (×" + b.WorkerPower.ToString("0.##") + ")" : ""));
            parts.Add(b.HeldTool != null ? b.HeldTool.Name + " (+" + Format.Percent(b.ToolBonus) + ")"
                : b.Tools == 0 ? "Starter tool" : b.Tools + (b.Tools == 1 ? " tool" : " tools") + " (+" + Format.Percent(b.ToolBonus) + ")");
            parts.Add("Encyclopedia " + b.EfficiencyLevels + " (+" + Format.Percent(b.EfficiencyBonus) + ")");
            if (b.KeepChance > 0) parts.Add(Format.Percent(b.KeepChance) + " keep");
            if (b.ExtraChance > 0) parts.Add(Format.Percent(b.ExtraChance) + " extra");
            return string.Join("  ·  ", parts.ToArray());
        }
    }
}
