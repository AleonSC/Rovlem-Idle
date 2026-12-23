using System;
using System.Collections.Generic;
using System.Globalization;
using Lemrov.Util;

namespace Lemrov
{
    // Hover cards: a short version of each page.
    public sealed partial class Wiki
    {
        // Overview rows a hover card keeps as plain lines, per kind (the rest become chips, stat boxes or the notice).
        static readonly Dictionary<WikiKind, string[]> TipRows = new Dictionary<WikiKind, string[]>
        {
            { WikiKind.Item, new[] { "Totem" } },
            { WikiKind.Node, new string[0] },
            { WikiKind.Monster, new string[0] },
            { WikiKind.Pet, new string[0] },
            { WikiKind.Skill, new string[0] },
            { WikiKind.Upgrade, new string[0] },
        };

        // Rows of a list section a card never shows: the page's sums and how-tos, and uses that only repeat what the
        // item is (combat gear is worn, combat food is eaten).
        static readonly string[] TipSkip = { "Selling it all", "Per action", "Combat gear", "Combat food" };

        /// <summary>
        /// The short version of a page for hover cards. Key numbers become <see cref="WikiPage.Chips"/> (sell price,
        /// bank count, proficiency, kills, cost) and <see cref="WikiSection.Stats"/> boxes (bonuses, heals, action time,
        /// xp, monster stats, pickpocket odds); requirements, found / owned and rank become the one-line
        /// <see cref="WikiPage.Notice"/>. Lists (sources, uses, needs, gives, drops, nodes) keep at most
        /// <paramref name="perSection"/> rows as bare names (the hover card scrolls them), with a "+N more" row past
        /// that. Subtitle: category (and slot) / skill and role / "Monster" / "Pet · skill" / upgrade type + skill. No
        /// summary except upgrades, whose description is what they do. Null for an unknown entry or a kind without cards.
        /// </summary>
        public WikiPage Tip(WikiKind kind, string id, Game game, int perSection = int.MaxValue)
        {
            string[] rows;
            if (!TipRows.TryGetValue(kind, out rows)) return null;
            var e = Find(kind, id);
            if (e == null) return null;
            var st = game.State;
            var full = Page(e, game);
            var it = kind == WikiKind.Item ? c.Item(id) : null;
            var node = kind == WikiKind.Node ? FindNode(id) : null;
            var mon = kind == WikiKind.Monster ? c.Monster(id) : null;
            var pet = kind == WikiKind.Pet ? c.Pet(id) : null;
            var upgrade = kind == WikiKind.Upgrade ? c.Upgrade(id) : null;
            var skill = kind == WikiKind.Skill ? c.Skill(id) : null;
            var tip = new WikiPage
            {
                Entry = e,
                Summary = upgrade != null ? full.Summary
                    : it != null ? it.Description
                    : node != null ? node.Description
                    : mon != null ? mon.Description
                    : pet != null ? pet.Flavour
                    : null,
            };
            var top = new WikiSection(kind == WikiKind.Monster ? "Stats" : "Overview");
            tip.Sections.Add(top);
            foreach (var sec in full.Sections)
                if (sec.Title == "Overview" || sec.Title == "Stats")
                    foreach (var l in sec.Lines)
                        if (Array.IndexOf(rows, l.Label) >= 0) top.Lines.Add(Short(l));

            if (it != null) ItemTip(tip, top, it, game);
            if (node != null) NodeTip(tip, top, node, game);
            if (mon != null)
            {
                tip.Subtitle = "Monster";
                tip.Chips.Add(new WikiChip(WikiIcons.Kills, Format.Compact(st.Stats.Get(Stat.Kills(mon.Id)))));
                top.Stats.Add(new WikiStat(Format.Whole(mon.Hitpoints), "hitpoints"));
                top.Stats.Add(new WikiStat(Format.Whole(CombatFormulas.MonsterMaxHit(c, st, mon) * PlayerHealth.DamageTakenSteady(c, st)), "max hit on you", ToneBad));
                top.Stats.Add(new WikiStat(Format.Seconds(CombatFormulas.MonsterAttackSeconds(c, st, mon)), "per attack"));
                string lockedWhy = Areas.Locked(c, st, mon);
                if (lockedWhy != null) tip.Notice = new WikiLine(lockedWhy, "", null, ToneBad);
            }
            if (pet != null)
            {
                var ps = c.Skill(pet.SkillId);
                string sn = ps != null ? ps.Name : pet.SkillId;
                tip.Subtitle = "Pet · " + sn;
                PetRecord rec;
                st.Pets.TryGetValue(pet.Id, out rec);
                top.Stats.Add(new WikiStat("+" + Format.Percent(PetTraining.Bonus(pet, rec)), sn + " xp", ToneGood));
                top.Stats.Add(new WikiStat("~" + GameRules.PetAverageHours + "h", sn + " per drop"));
                tip.Notice = st.Pets.TryGetValue(pet.Id, out rec)
                    ? new WikiLine("Found " + rec.FoundUtc.ToString("d MMM yyyy", CultureInfo.InvariantCulture), "", null, ToneGood)
                    : new WikiLine("Not found yet", "", null, ToneBad);
            }
            if (skill != null)
            {
                var ss = st.Skill(skill.Id);
                tip.Subtitle = skill.Kind + " skill";
                top.Stats.Add(new WikiStat(ss.Level.ToString(), "level"));
                top.Stats.Add(ss.Level < XpTable.MaxLevel
                    ? new WikiStat(Format.Compact(XpTable.XpForLevel(ss.Level + 1) - ss.Xp), "xp to next")
                    : new WikiStat(Format.Compact(ss.Xp), "xp"));
                top.Stats.Add(new WikiStat(Format.Duration(st.Stats.Get(Stat.SkillSeconds(skill.Id))), "trained"));
                if (skill.HasRanks)
                {
                    var next = Ranks.Next(c, st, skill.Id);
                    tip.Notice = new WikiLine("Rank: " + Ranks.Current(c, st, skill.Id).Name, next != null ? "next: " + next.Name : "");
                }
            }
            if (upgrade != null) UpgradeTip(tip, upgrade, game);

            foreach (var sec in full.Sections)
            {
                if (sec.Title == "Overview" || sec.Title == "Stats" || sec.Title.StartsWith("Ranks", StringComparison.Ordinal)) continue;
                var keep = new WikiSection(sec.Title.StartsWith("Loot", StringComparison.Ordinal) ? "Loot" : sec.Title);
                if (node != null && (sec.Title == "Thieving" || sec.Title == "Picking" || sec.Title == "Burning"))
                {
                    NodeOdds(keep, node, game);
                    tip.Sections.Add(keep);
                    continue;
                }
                var lines = new List<WikiLine>();
                if (node != null && sec.Title == "Needs" && node.Seed != null)
                    lines.Add(new WikiLine("1 × " + ItemName(node.Seed), "", Find(WikiKind.Item, node.Seed),
                        st.Bank.Count(node.Seed) > 0 || game.CropsGrowing(node) > 0 ? 0 : ToneBad));
                else if (node != null && sec.Title == "Needs")
                    foreach (var i in node.Inputs)
                        lines.Add(new WikiLine(i.Count + " × " + ItemName(i.ItemId), "", Find(WikiKind.Item, i.ItemId),
                            st.Bank.Count(i.ItemId) >= i.Count ? 0 : ToneBad));
                else
                    foreach (var l in sec.Lines)
                        if (Array.IndexOf(TipSkip, l.Label) < 0) lines.Add(new WikiLine(l.Label, "", l.Link, l.Tone));
                for (int i = 0; i < lines.Count && i < perSection; i++) keep.Lines.Add(lines[i]);
                if (lines.Count > perSection) keep.Add("+" + (lines.Count - perSection) + " more", "");
                tip.Sections.Add(keep);
            }
            tip.Sections.RemoveAll(x => x.Lines.Count == 0 && x.Stats.Count == 0);
            return tip;
        }

        void NodeTip(WikiPage tip, WikiSection top, NodeDef n, Game game)
        {
            var st = game.State;
            var s = c.Skill(n.SkillId);
            tip.Subtitle = (s != null ? s.Name : n.SkillId) + " · " + (n.Theft != null ? TheftDef.Noun(n.Theft.Kind) : n.Plot ? "plot" : n.Animal ? "animal" : n.Inputs.Count > 0 ? "recipe" : "gathering");
            tip.Chips.Add(new WikiChip(WikiIcons.Proficiency, st.Skill(n.SkillId).ProficiencyLevel(n.Id).ToString()));
            top.Stats.Add(new WikiStat(n.Plot ? Format.Duration(game.ActionSeconds(n)) : n.Animal ? Format.Duration(GameRules.PenHarvestSeconds) : Format.Seconds(game.CrewSeconds(n)), n.Plot ? "to grow" : n.Animal ? "per harvest" : "per action", ToneGood));
            top.Stats.Add(new WikiStat("+" + Format.Whole(game.XpPerAction(n)), n.Animal ? "xp at full happiness" : "xp", ToneGood)); // your share: workers add items, not XP
            top.Stats.Add(new WikiStat("+" + Format.Compact(n.ProficiencyXpPerAction * game.XpShare(n)), "proficiency xp", ToneGood));
            var rank = Ranks.Needed(c, n);
            tip.Notice = new WikiLine("Requires " + (s != null ? s.Name : n.SkillId) + " " + n.LevelRequired + (rank != null ? " · " + rank.Name + " rank" : ""), "", null,
                Ranks.NodeOpen(c, st, n) ? ToneGood : ToneBad);
        }

        /// <summary>A pickpocket's, a forage node's or a dish's odds as stat boxes.</summary>
        void NodeOdds(WikiSection keep, NodeDef n, Game game)
        {
            var st = game.State;
            if (n.Settles) keep.Stats.Add(new WikiStat("+" + Format.Percent(GameRules.SettleMax), "speed if you stay", ToneGood));
            if (n.Theft != null && n.Theft.Unguarded) keep.Stats.Add(new WikiStat("Never", "caught", ToneGood));
            else if (n.Theft != null)
            {
                keep.Stats.Add(new WikiStat(Format.Percent(game.TheftChanceWorn(n)), "success", ToneGood));
                keep.Stats.Add(new WikiStat(game.StealthOn(n).ToString(), "stealth (perception " + n.Theft.Perception + ")"));
                keep.Stats.Add(new WikiStat(n.Theft.MinHit + "–" + n.Theft.MaxHit, "Stature if caught", ToneBad));
                keep.Stats.Add(new WikiStat(Format.Compact(st.Stats.Get(Stat.SkillFails(n.SkillId))), "times caught"));
            }
            else if (n.Forage != null)
            {
                keep.Stats.Add(new WikiStat(Format.Percent(1 - game.ForageJunk(n)), "success", ToneGood));
                keep.Stats.Add(new WikiStat(Format.Percent(game.ForageJunk(n)), "junk chance", ToneBad));
            }
            else if (n.Burns)
                keep.Stats.Add(new WikiStat(Format.Percent(Burning.Chance(game.Content, st, n)), "burn chance", ToneBad));
        }

        void UpgradeTip(WikiPage tip, UpgradeDef u, Game game)
        {
            var st = game.State;
            var s = c.Skill(u.SkillId);
            int lvl = st.UpgradeLevel(u.Id);
            tip.Subtitle = UpgradeDef.KindName(u.Kind) + (s != null ? " · " + s.Name : "");
            if (lvl >= u.MaxLevel)
            {
                tip.Notice = new WikiLine(u.MaxLevel == 1 ? "Owned" : "Maxed", "", null, ToneGood);
                return;
            }
            long cost = u.CostAt(lvl);
            tip.Chips.Add(new WikiChip(WikiIcons.Coins, Format.Compact(cost) + "g", st.Coins >= cost ? 0 : ToneBad));
            var need = new List<string>();
            bool met = true;
            if (s != null) { need.Add(s.Name + " " + u.LevelRequired); met &= st.Level(s.Id) >= u.LevelRequired; }
            var master = Ranks.Top(s);
            if (master != null && (u.Kind == UpgradeKind.Worker || u.Kind == UpgradeKind.Foreman))
            {
                need.Add(master.Name + " rank");
                met &= Ranks.Of(st, s.Id) >= master.Index;
            }
            var req = u.Requires != null ? c.Upgrade(u.Requires) : null;
            if (req != null)
            {
                need.Add(req.Name + (u.RequiresMaxed ? " " + req.MaxLevel : ""));
                met &= st.UpgradeLevel(req.Id) >= (u.RequiresMaxed ? req.MaxLevel : 1);
            }
            tip.Notice = new WikiLine("Requires " + string.Join(" · ", need.ToArray()), u.Endless ? "owned " + lvl : u.MaxLevel > 1 ? "owned " + lvl + " / " + u.MaxLevel : "", null, met ? ToneGood : ToneBad);
            if (u.Materials.Count > 0)
            {
                var also = new WikiSection("Also costs");
                foreach (var m in u.Materials)
                    also.Add(Format.Whole(m.Count) + " × " + ItemName(m.ItemId), "", Find(WikiKind.Item, m.ItemId), st.Bank.Count(m.ItemId) >= m.Count ? 0 : ToneBad);
                tip.Sections.Add(also);
            }
        }

        /// <summary>
        /// Hover card for an achievement (achievements aren't wiki entries): the category as subtitle, the
        /// description as summary (it says what to do), the reward as a coin chip, then a progress bar, or the
        /// unlock date as the notice. Null for an unknown id.
        /// </summary>
        public WikiPage AchievementTip(string id, Game game)
        {
            var a = c.Achievement(id);
            if (a == null) return null;
            var st = game.State;
            var tip = new WikiPage { Entry = new WikiEntry { Id = a.Id, Name = a.Name, SkillId = a.SkillId }, Subtitle = a.Category + " achievement", Summary = a.Description };
            if (a.RewardCoins > 0) tip.Chips.Add(new WikiChip(WikiIcons.Coins, Format.Compact(a.RewardCoins) + "g"));
            DateTime when;
            if (st.Achievements.TryGetValue(a.Id, out when))
                tip.Notice = new WikiLine("Unlocked " + when.ToString("d MMM yyyy", CultureInfo.InvariantCulture), "", null, ToneGood);
            else
                tip.Progress = new WikiProgress("Progress", Math.Min(a.Value(st), a.Target), a.Target);
            return tip;
        }

        /// <summary>
        /// Hover card for a cosmetic (cosmetics aren't wiki entries): the slot as subtitle, the description as
        /// summary, then whether you have it (equipped / owned) as the notice, or its price as a coin chip (red while
        /// you can't afford it). Null for an unknown id.
        /// </summary>
        public WikiPage CosmeticTip(string id, Game game)
        {
            var cos = c.Cosmetic(id);
            if (cos == null) return null;
            var tip = new WikiPage { Entry = new WikiEntry { Id = cos.Id, Name = cos.Name }, Subtitle = cos.Slot.ToString(), Summary = cos.Description };
            if (game.EquippedCosmetic(cos.Slot) == cos) tip.Notice = new WikiLine("Equipped", "", null, ToneGood);
            else if (game.OwnsCosmetic(cos.Id)) tip.Notice = new WikiLine("Owned", "", null, ToneGood);
            else if (cos.Cost > 0)
            {
                bool afford = game.State.Coins >= cos.Cost;
                tip.Chips.Add(new WikiChip(WikiIcons.Coins, Format.Compact(cos.Cost) + "g", afford ? 0 : ToneBad));
                if (!afford) tip.Notice = new WikiLine("You can't afford it yet", "", null, ToneBad);
            }
            else tip.Notice = new WikiLine("Unlocked elsewhere", "");
            return tip;
        }

        void ItemTip(WikiPage tip, WikiSection top, ItemDef it, Game game)
        {
            var st = game.State;
            tip.Subtitle = it.Category.ToString();
            if (it.Category != ItemCategory.Currency) tip.Chips.Add(new WikiChip(WikiIcons.Coins, Format.Compact(it.SellValue) + "g"));
            tip.Chips.Add(new WikiChip(WikiIcons.Bank, Format.Compact(st.Bank.Count(it.Id))));
            var eq = it.Outfit == null && it.Glove == null && it.Jewel == null ? it.Equip : null;
            if (eq != null)
            {
                tip.Subtitle += " · " + Gear.SlotName(eq.Slot);
                if (eq.Accuracy != 0) top.Stats.Add(new WikiStat("+" + eq.Accuracy, "accuracy", ToneGood));
                if (eq.Strength != 0) top.Stats.Add(new WikiStat("+" + eq.Strength, "max hit", ToneGood));
                if (eq.Defence != 0) top.Stats.Add(new WikiStat("+" + eq.Defence, "defence", ToneGood));
                string perk = Gear.Perk(eq);
                if (perk != null) top.Add(perk, "", null, ToneGood);
                if (eq.Set != null) top.Add(eq.Set.Describe(st), "", null, eq.Set.Worn(st) == eq.Set.Pieces.Length ? ToneGood : 0);
                tip.Notice = new WikiLine("Requires " + Gear.Requirement(c, eq), "", null, Gear.CanWear(c, st, it.Id) == null ? ToneGood : ToneBad);
                if (it.Stealth > 0 ? Stealth.Wearing(st, it.Id) : Gear.Worn(st, eq.Slot) == it.Id) top.Add("Wearing it", "", null, ToneGood);
            }
            if (it.Jewel != null)
            {
                tip.Subtitle += " · " + Gear.SlotName(it.Equip.Slot);
                top.Stats.Add(new WikiStat((it.Jewel.Kind == JewelKind.Burn ? "-" : "+") + Format.Percent(it.Jewel.Value),
                    it.Jewel.Kind == JewelKind.Speed ? "speed" : it.Jewel.Kind == JewelKind.Burn ? "burn chance" : "XP", ToneGood));
                top.Add(Jewellery.Describe(c, it.Jewel), "", null, Gear.Worn(st, it.Equip.Slot) == it.Id ? ToneGood : 0);
            }
            if (it.Heal > 0) top.Stats.Add(new WikiStat("+" + Format.Whole(PlayerHealth.FoodHeal(c, st, it)), "HP healed when eaten", ToneGood));
            if (it.Stature > 0) top.Stats.Add(new WikiStat("+" + Format.Whole(it.Stature), "Stature when drunk", ToneGood));
            if (it.Stealth > 0) top.Stats.Add(new WikiStat("+" + it.Stealth, "stealth when worn", ToneGood));
            if (st.LockedItems.Contains(it.Id)) top.Add("Locked", "won't be sold", null, ToneGood);
            if (st.FoodItemId == it.Id) top.Add("Combat food", "equipped", null, ToneGood);
            if (st.TeaItemId == it.Id) top.Add("Thieving tea", "equipped", null, ToneGood);
        }

        /// <summary>Hover card for an item (see <see cref="Tip"/>).</summary>
        public WikiPage ItemTip(string itemId, Game game, int perSection = int.MaxValue) { return Tip(WikiKind.Item, itemId, game, perSection); }

        const int TipValueMax = 44;

        static WikiLine Short(WikiLine l)
        {
            if (l.Value == null || l.Value.Length <= TipValueMax) return l;
            int cut = l.Value.IndexOf(" (", StringComparison.Ordinal);
            if (cut <= 0) return l;
            return new WikiLine(l.Label, l.Value.Substring(0, cut).TrimEnd(), l.Link, l.Tone);
        }
    }
}
