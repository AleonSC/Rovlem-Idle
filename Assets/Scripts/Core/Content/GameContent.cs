using System;
using System.Collections.Generic;

namespace Rovlem
{
    public sealed class MonsterDef
    {
        public string Id { get; set; }
        public string Name { get; set; }
        public int Hitpoints { get; set; }
        public double AttackSeconds { get; set; }
        public int AttackLevel { get; set; }
        public int DefenceLevel { get; set; }
        public int MaxHit { get; set; }
        public readonly List<Drop> Drops = new List<Drop>();

        public MonsterDef()
        {
            AttackSeconds = 2.4;
            AttackLevel = 1;
            DefenceLevel = 1;
            MaxHit = 1;
            Hitpoints = 10;
        }
    }

    /// <summary>
    /// Every static definition (items, skills with their nodes, monsters), looked up by id.
    /// Built in code by <see cref="ContentDb"/> for now; later it can be filled from ScriptableObjects.
    /// </summary>
    public sealed class GameContent
    {
        readonly Dictionary<string, ItemDef> items = new Dictionary<string, ItemDef>();
        readonly Dictionary<string, SkillDef> skills = new Dictionary<string, SkillDef>();
        readonly Dictionary<string, MonsterDef> monsters = new Dictionary<string, MonsterDef>();
        public readonly List<SkillDef> SkillList = new List<SkillDef>();
        public readonly List<MonsterDef> MonsterList = new List<MonsterDef>();
        public readonly List<ItemDef> ItemList = new List<ItemDef>();
        public readonly List<PetDef> PetList = new List<PetDef>();
        public readonly List<UpgradeDef> UpgradeList = new List<UpgradeDef>();
        public readonly List<AchievementDef> AchievementList = new List<AchievementDef>();
        readonly Dictionary<string, AchievementDef> achievements = new Dictionary<string, AchievementDef>();
        /// <summary>Magic spells, in level order (the Combat panel lists them so).</summary>
        public readonly List<SpellDef> SpellList = new List<SpellDef>();
        readonly Dictionary<string, SpellDef> spells = new Dictionary<string, SpellDef>();

        public SpellDef AddSpell(SpellDef s) { spells[s.Id] = s; SpellList.Add(s); return s; }
        public SpellDef Spell(string id) { SpellDef v; return id != null && spells.TryGetValue(id, out v) ? v : null; }

        public AchievementDef AddAchievement(AchievementDef a)
        {
            if (achievements.ContainsKey(a.Id)) throw new ArgumentException("Duplicate achievement " + a.Id);
            achievements[a.Id] = a;
            AchievementList.Add(a);
            return a;
        }

        public AchievementDef Achievement(string id) { AchievementDef v; return id != null && achievements.TryGetValue(id, out v) ? v : null; }
        readonly Dictionary<string, UpgradeDef> upgrades = new Dictionary<string, UpgradeDef>();
        readonly Dictionary<string, List<UpgradeDef>> upgradesBySkill = new Dictionary<string, List<UpgradeDef>>();
        static readonly List<UpgradeDef> noUpgrades = new List<UpgradeDef>();

        public UpgradeDef AddUpgrade(UpgradeDef u)
        {
            upgrades[u.Id] = u;
            UpgradeList.Add(u);
            List<UpgradeDef> list;
            if (!upgradesBySkill.TryGetValue(u.SkillId, out list)) upgradesBySkill[u.SkillId] = list = new List<UpgradeDef>();
            list.Add(u);
            return u;
        }

        HashSet<string> materials;

        /// <summary>
        /// Item something uses up: a recipe input (ores, raw food), a shop upgrade's material (bars) or an item
        /// searched from the bank (bird nests).
        /// Worked out on first call, so call it only once content is built.
        /// </summary>
        public bool IsMaterial(string itemId)
        {
            if (materials == null)
            {
                materials = new HashSet<string>();
                foreach (var s in SkillList)
                    foreach (var n in s.Nodes)
                    {
                        foreach (var i in n.Inputs) materials.Add(i.ItemId);
                        foreach (var m in n.Materials) materials.Add(m.ItemId);
                    }
                foreach (var s in SkillList) foreach (var r in s.Ranks) if (r.WorkplaceId != null) materials.Add(r.WorkplaceId);
                foreach (var u in UpgradeList) foreach (var m in u.Materials) materials.Add(m.ItemId);
                foreach (var it in ItemList) if (it.Contents != null) materials.Add(it.Id);
                foreach (var sp in SpellList) foreach (var g in sp.Glyphs) materials.Add(g.ItemId);
            }
            return itemId != null && materials.Contains(itemId);
        }

        /// <summary>An item claimed for a rank (a logging camp, a skiff): see Ranks.cs.</summary>
        public bool IsRankWorkplace(string itemId)
        {
            foreach (var s in SkillList) foreach (var r in s.Ranks) if (r.WorkplaceId != null && r.WorkplaceId == itemId) return true;
            return false;
        }

        public UpgradeDef Upgrade(string id) { UpgradeDef v; return id != null && upgrades.TryGetValue(id, out v) ? v : null; }

        /// <summary>Shop upgrades for a skill, in shop order.</summary>
        public List<UpgradeDef> UpgradesForSkill(string skillId)
        {
            List<UpgradeDef> list;
            return skillId != null && upgradesBySkill.TryGetValue(skillId, out list) ? list : noUpgrades;
        }
        public readonly List<TalentDef> TalentList = new List<TalentDef>();
        readonly Dictionary<string, TalentDef> talents = new Dictionary<string, TalentDef>();
        readonly Dictionary<string, List<TalentDef>> talentsBySkill = new Dictionary<string, List<TalentDef>>();
        static readonly List<TalentDef> noTalents = new List<TalentDef>();

        public TalentDef AddTalent(TalentDef t)
        {
            talents[t.Id] = t;
            TalentList.Add(t);
            List<TalentDef> list;
            if (!talentsBySkill.TryGetValue(t.SkillId, out list)) talentsBySkill[t.SkillId] = list = new List<TalentDef>();
            list.Add(t);
            return t;
        }

        public TalentDef Talent(string id) { TalentDef v; return id != null && talents.TryGetValue(id, out v) ? v : null; }

        /// <summary>A combat style's skill tree, in content order.</summary>
        public List<TalentDef> TalentsFor(string skillId)
        {
            List<TalentDef> list;
            return skillId != null && talentsBySkill.TryGetValue(skillId, out list) ? list : noTalents;
        }

        public readonly List<CosmeticDef> CosmeticList = new List<CosmeticDef>();
        readonly Dictionary<string, CosmeticDef> cosmetics = new Dictionary<string, CosmeticDef>();

        public CosmeticDef AddCosmetic(CosmeticDef c) { cosmetics[c.Id] = c; CosmeticList.Add(c); return c; }
        public CosmeticDef Cosmetic(string id) { CosmeticDef v; return id != null && cosmetics.TryGetValue(id, out v) ? v : null; }

        /// <summary>The slot's default look (null only if content is broken; Validate catches it).</summary>
        public CosmeticDef DefaultCosmetic(CosmeticSlot slot)
        {
            foreach (var c in CosmeticList) if (c.Slot == slot && c.IsDefault) return c;
            return null;
        }

        /// <summary>Every cosmetic for a slot, in content order.</summary>
        public List<CosmeticDef> CosmeticsFor(CosmeticSlot slot)
        {
            var list = new List<CosmeticDef>();
            foreach (var c in CosmeticList) if (c.Slot == slot) list.Add(c);
            return list;
        }

        readonly Dictionary<string, PetDef> pets = new Dictionary<string, PetDef>();
        readonly Dictionary<string, PetDef> petBySkill = new Dictionary<string, PetDef>();

        public PetDef AddPet(PetDef p) { pets[p.Id] = p; petBySkill[p.SkillId] = p; PetList.Add(p); return p; }
        public PetDef Pet(string id) { PetDef v; return id != null && pets.TryGetValue(id, out v) ? v : null; }
        /// <summary>The pet a skill can drop (null if none).</summary>
        public PetDef PetForSkill(string skillId) { PetDef v; return skillId != null && petBySkill.TryGetValue(skillId, out v) ? v : null; }

        public ItemDef AddItem(ItemDef item) { items[item.Id] = item; ItemList.Add(item); return item; }
        public SkillDef AddSkill(SkillDef skill) { skills[skill.Id] = skill; SkillList.Add(skill); return skill; }
        public MonsterDef AddMonster(MonsterDef m) { monsters[m.Id] = m; MonsterList.Add(m); return m; }

        /// <summary>Fighting areas, nearest to town first (Areas.cs).</summary>
        public readonly List<AreaDef> AreaList = new List<AreaDef>();
        readonly Dictionary<string, AreaDef> areas = new Dictionary<string, AreaDef>();
        readonly Dictionary<string, AreaDef> areaByMonster = new Dictionary<string, AreaDef>();
        public AreaDef AddArea(AreaDef a)
        {
            areas[a.Id] = a;
            AreaList.Add(a);
            foreach (var m in a.MonsterIds) if (!areaByMonster.ContainsKey(m)) areaByMonster[m] = a;
            return a;
        }
        public AreaDef Area(string id) { AreaDef v; return id != null && areas.TryGetValue(id, out v) ? v : null; }
        /// <summary>The area a monster lives in (null if none).</summary>
        public AreaDef AreaOf(string monsterId) { AreaDef v; return monsterId != null && areaByMonster.TryGetValue(monsterId, out v) ? v : null; }

        public ItemDef Item(string id) { ItemDef v; return id != null && items.TryGetValue(id, out v) ? v : null; }
        public SkillDef Skill(string id) { SkillDef v; return id != null && skills.TryGetValue(id, out v) ? v : null; }
        public MonsterDef Monster(string id) { MonsterDef v; return id != null && monsters.TryGetValue(id, out v) ? v : null; }

        public NodeDef Node(string skillId, string nodeId)
        {
            var s = Skill(skillId);
            return s == null ? null : s.Node(nodeId);
        }

        public string ItemName(string id)
        {
            var it = Item(id);
            return it != null ? it.Name : id;
        }

        /// <summary>Broken references and duplicate ids; empty when the content is consistent.</summary>
        /// <summary>
        /// Content rules: every definition must plug into every system (see README "Adding content").
        /// Returns one line per problem; the core tests require none. File checks (art, sounds) are in the tests.
        /// </summary>
        public List<string> Validate()
        {
            var errors = new List<string>();
            Action<bool, string> need = (ok, msg) => { if (!ok) errors.Add(msg); };
            var ids = new HashSet<string>();
            Action<string, string> unique = (kind, id) =>
            {
                need(!string.IsNullOrEmpty(id), kind + " with no id");
                need(id == null || ids.Add(kind + ":" + id), kind + " id used twice: " + id);
                need(id == null || IsSnakeCase(id), kind + " id must be lower_snake_case: " + id);
            };

            // ---- Items ----
            foreach (var it in ItemList)
            {
                unique("item", it.Id);
                need(!string.IsNullOrEmpty(it.Name), it.Id + ": item needs a name");
                need(it.Category == ItemCategory.Currency || it.SellValue > 0, it.Id + ": needs a SellValue > 0 (shop, bank value, wiki)");
                need((it.Category == ItemCategory.Food) == (it.Heal > 0), it.Id + ": Food items need Heal > 0, and only Food heals");
                need((it.Category == ItemCategory.Equipment) == (it.Equip != null), it.Id + ": Equipment items need Equip stats (ContentDb.Wear), and only Equipment has them");
                if (it.Equip != null)
                {
                    need(Gear.Score(it.Equip) > 0, it.Id + ": gear needs at least one bonus (accuracy, strength or defence)");
                    var e = it.Equip;
                    if (e.Slot == EquipSlot.Weapon)
                        need(CombatStyle.IsStyle(e.SkillId) && (e.Accuracy > 0 || e.Strength > 0), it.Id + ": weapons need a combat style SkillId (Melee, Ranged or Magic) and an accuracy or strength bonus");
                    else
                    {
                        bool jewellery = e.Slot == EquipSlot.Amulet || e.Slot == EquipSlot.Ring;
                        if (jewellery) need(e.SkillId == null, it.Id + ": jewellery has no SkillId (it helps every combat style)");
                        else
                        {
                            need(e.Defence > 0, it.Id + ": armour needs a defence bonus");
                            need(e.SkillId == null || CombatStyle.IsStyle(e.SkillId), it.Id + ": armour's SkillId is the combat style it is made for (Melee, Ranged or Magic), or null for any style");
                        }
                    }
                    need(it.Equip.Level >= 1 && it.Equip.Level <= XpTable.MaxLevel, it.Id + ": gear needs a level 1.." + XpTable.MaxLevel);
                }
                if (it.Totem != null)
                    need(it.Totem.XpBonus > 0 && it.Totem.Charges > 0 && it.Category == ItemCategory.Misc && it.Equip == null && it.Heal == 0,
                        it.Id + ": totems need an XpBonus and Charges > 0, and are Misc items (not food or gear)");
                if (it.Contents != null)
                {
                    need(it.Contents.Count > 0 && it.Category == ItemCategory.Misc && it.Equip == null && it.Heal == 0 && it.Totem == null,
                        it.Id + ": searchable items (Contents) hold at least one drop and are Misc items (not food, gear or totems)");
                    foreach (var d in it.Contents)
                    {
                        CheckDrop(need, it.Id, d);
                        need(d.ItemId != it.Id, it.Id + ": can't contain itself");
                    }
                }
                need(Completion.Sources(this, it.Id).Count > 0, it.Id + ": nothing gives this item (node output, monster drop or searched item), so the completion log can't be finished");
            }

            // ---- Skills and nodes ----
            var nodeIds = new HashSet<string>();
            foreach (var s in SkillList)
            {
                unique("skill", s.Id);
                need(!string.IsNullOrEmpty(s.Name), s.Id + ": skill needs a name");
                need(IsHexColor(s.Color), s.Id + ": skill needs Color \"#rrggbb\"");
                need(!string.IsNullOrEmpty(s.About), s.Id + ": skill needs About text (what it does and is for)");
                need(PetForSkill(s.Id) != null, s.Id + ": skill needs a pet (ContentDb.Pet)");
                need(HasAchievement("lvl_" + s.Id + "_99"), s.Id + ": no level achievements (add skills before Achievements.AddDefaults)");
                if (s.Kind == SkillKind.Combat)
                {
                    need(s.Nodes.Count == 0, s.Id + ": combat skills have no nodes");
                    foreach (var u in UpgradesForSkill(s.Id))
                        need(u.Kind == UpgradeKind.Efficiency, u.Id + ": combat skills only take repeatable speed upgrades (ContentDb.Training)");
                    if (s.Id == SkillIds.Melee) need(UpgradesForSkill(s.Id).Count > 0, "melee needs its Training upgrade (ContentDb.Training)");
                    continue;
                }
                need(s.Nodes.Count > 0, s.Id + ": skill has no nodes");
                need(!string.IsNullOrEmpty(s.Verb) && !string.IsNullOrEmpty(s.Phrase), s.Id + ": skill needs a scene Verb and Phrase");
                need(!string.IsNullOrEmpty(s.Sound), s.Id + ": skill needs a Sound");
                need(HasAchievement("act_" + s.Id + "_100"), s.Id + ": no action achievements");
                bool hasTool = false, hasKnowhow = false, hasWorker = false, hasThrift = false, hasSurplus = false;
                int foremen = 0;
                foreach (var u in UpgradesForSkill(s.Id))
                {
                    if (u.Kind == UpgradeKind.Tool) { hasTool = true; need(!string.IsNullOrEmpty(u.Material), u.Id + ": tool needs a Material (scene art)"); }
                    if (u.Kind == UpgradeKind.Efficiency) hasKnowhow = true;
                    if (u.Kind == UpgradeKind.Worker) hasWorker = true;
                    if (u.Kind == UpgradeKind.Thrift) hasThrift = true;
                    if (u.Kind == UpgradeKind.Surplus) hasSurplus = true;
                    if (u.Kind == UpgradeKind.Foreman)
                    {
                        foremen++;
                        var req = u.Requires == null ? null : Upgrade(u.Requires);
                        need(req != null && req.Kind == UpgradeKind.Worker, u.Id + ": a foreman needs a hired worker first (Requires a worker upgrade)");
                    }
                }
                need(foremen == (Game.ForemanSkill(s) ? 1 : 0), s.Id + (Game.ForemanSkill(s)
                    ? ": gathering skill needs one Foreman upgrade (ContentDb.Upgrades)"
                    : ": only gathering skills with a node a foreman can work (no inputs, no theft) sell a Foreman"));
                need(hasTool && hasKnowhow && hasWorker, s.Id + ": skill needs shop upgrades: tools, know-how and workers (ContentDb.Upgrades)");
                bool processing = s.Kind == SkillKind.Processing;
                need(hasThrift == processing && hasSurplus == processing, s.Id + (processing
                    ? ": processing skill needs Thrift and Surplus upgrades (ContentDb.Upgrades)"
                    : ": only processing skills have Thrift and Surplus"));
                bool startable = false;
                foreach (var n in s.Nodes)
                {
                    need(nodeIds.Add(n.Id), n.Id + ": node id used twice (node ids are global: wiki, queue, stats)");
                    need(n.Id != null && IsSnakeCase(n.Id), n.Id + ": node id must be lower_snake_case (it names sprites and stats)");
                    need(n.SkillId == s.Id, n.Id + ": add nodes with SkillDef.AddNode");
                    need(!string.IsNullOrEmpty(n.Name), n.Id + ": node needs a name");
                    need(n.Group != "" && (n.Group == null) == (s.Nodes[0].Group == null), n.Id + ": give every node of a skill a Group (its skill panel header), or none of them");
                    need(n.ActionSeconds > 0, n.Id + ": ActionSeconds must be > 0");
                    need(n.Xp > 0, n.Id + ": Xp must be > 0");
                    need(n.LevelRequired >= 1 && n.LevelRequired <= XpTable.MaxLevel, n.Id + ": LevelRequired must be 1.." + XpTable.MaxLevel);
                    need(n.Outputs.Count > 0, n.Id + ": node gives nothing");
                    if (n.LevelRequired == 1) startable = true;
                    if (s.Kind == SkillKind.Processing) need(n.Inputs.Count > 0, n.Id + ": processing node has no inputs");
                    else need(n.Inputs.Count == 0, n.Id + ": only processing nodes take inputs");
                    if (n.Forage != null)
                        need(s.Kind == SkillKind.Gathering && n.Theft == null && Item(n.Forage.JunkItemId) != null && n.Forage.JunkChance > 0 && n.Forage.JunkChance < 1,
                            n.Id + ": a foraging plant (ForageDef) is a gathering node with a real junk item and a junk chance between 0 and 100%");
                    if (n.Theft != null) need(n.Theft.MinHit > 0 && n.Theft.MaxHit >= n.Theft.MinHit && n.Theft.StunSeconds > 0, n.Id + ": theft needs 0 < MinHit <= MaxHit and StunSeconds > 0");
                    foreach (var i in n.Inputs) need(Item(i.ItemId) != null && i.Count > 0, n.Id + ": bad input " + i.ItemId);
                    if (n.Materials.Count > 0)
                    {
                        need(n.Inputs.Count > 0 && n.Inputs[0].ItemId == n.Materials[0].ItemId, n.Id + ": Inputs[0] must be the first material option");
                        var seen = new HashSet<string>();
                        foreach (var m in n.Materials)
                            need(Item(m.ItemId) != null && m.Yield >= 1 && seen.Add(m.ItemId), n.Id + ": bad material option " + m.ItemId);
                    }
                    foreach (var o in n.Outputs) CheckDrop(need, n.Id, o);
                }
                need(startable, s.Id + ": no level 1 node, so the skill can't be started");
                ValidateRanks(s, need);
            }

            // ---- Monsters ----
            foreach (var m in MonsterList)
            {
                unique("monster", m.Id);
                need(!string.IsNullOrEmpty(m.Name), m.Id + ": monster needs a name");
                need(m.Hitpoints > 0 && m.MaxHit > 0 && m.AttackSeconds > 0, m.Id + ": Hitpoints, MaxHit and AttackSeconds must be > 0");
                need(m.Drops.Count > 0, m.Id + ": monster drops nothing");
                need(HasAchievement("kill_" + m.Id + "_100"), m.Id + ": no kill achievement");
                foreach (var d in m.Drops) CheckDrop(need, m.Id, d);
                need(AreaOf(m.Id) != null, m.Id + ": monster is in no area (add it to an area in ContentDb)");
            }

            // ---- Areas: every monster in one, in the monster list's order; each opens on the last foe of the one before ----
            int next = 0;
            var placed = new HashSet<string>();
            for (int i = 0; i < AreaList.Count; i++)
            {
                var a = AreaList[i];
                unique("area", a.Id);
                need(!string.IsNullOrEmpty(a.Name) && !string.IsNullOrEmpty(a.Flavour), a.Id + ": area needs a name and flavour text");
                need(a.MonsterIds.Count > 0, a.Id + ": area has no monsters");
                need(i == 0 || a.Leagues > AreaList[i - 1].Leagues, a.Id + ": areas go further from town (Leagues) in order");
                foreach (var id in a.MonsterIds)
                {
                    need(Monster(id) != null, a.Id + ": unknown monster " + id);
                    need(placed.Add(id), id + ": monster is in more than one area");
                    need(next < MonsterList.Count && MonsterList[next].Id == id, a.Id + ": list monsters in the same order as MonsterList (" + id + ")");
                    next++;
                }
                if (i == 0) need(a.UnlockMonsterId == null, a.Id + ": the first area is always open");
                else
                {
                    var prev = AreaList[i - 1];
                    need(a.UnlockKills > 0 && prev.MonsterIds.Count > 0 && a.UnlockMonsterId == prev.MonsterIds[prev.MonsterIds.Count - 1],
                        a.Id + ": opens on UnlockKills > 0 of the last monster of " + prev.Id);
                }
            }

            // ---- Pets ----
            var petSkills = new HashSet<string>();
            foreach (var p in PetList)
            {
                unique("pet", p.Id);
                need(p.Id != null && p.Id.StartsWith("pet_", StringComparison.Ordinal), p.Id + ": pet ids start with pet_");
                need(!string.IsNullOrEmpty(p.Name) && !string.IsNullOrEmpty(p.Flavour), p.Id + ": pet needs a name and flavour text");
                need(Skill(p.SkillId) != null, p.Id + ": unknown skill " + p.SkillId);
                need(petSkills.Add(p.SkillId), p.Id + ": skill " + p.SkillId + " already has a pet");
                need(p.XpBonus > 0, p.Id + ": XpBonus must be > 0");
            }

            // ---- Shop ----
            foreach (var u in UpgradeList)
            {
                unique("upgrade", u.Id);
                need(!string.IsNullOrEmpty(u.Name) && !string.IsNullOrEmpty(u.Description), u.Id + ": upgrade needs a name and description");
                need(Skill(u.SkillId) != null, u.Id + ": unknown skill " + u.SkillId);
                need(u.Requires == null || Upgrade(u.Requires) != null, u.Id + ": requires unknown " + u.Requires);
                need(u.BaseCost > 0 && u.MaxLevel >= 1, u.Id + ": needs a cost and MaxLevel >= 1");
                if (u.Kind == UpgradeKind.Tool) need(u.Value > 0 && u.Value <= 1, u.Id + ": tool speed must be in (0, 1]");
                if (u.Kind == UpgradeKind.Thrift || u.Kind == UpgradeKind.Surplus)
                    need(u.Value > 0 && u.Value * u.MaxLevel <= 0.5, u.Id + ": chance per level must be > 0 and at most 50% when maxed");
                var req = u.Requires == null ? null : Upgrade(u.Requires);
                need(req == null || req.SkillId == u.SkillId, u.Id + ": requires " + u.Requires + " from another skill");
                // Walk the chain: a loop makes every upgrade in it impossible to buy.
                var seen = new HashSet<string> { u.Id };
                for (var r = req; r != null; r = r.Requires == null ? null : Upgrade(r.Requires))
                    if (!seen.Add(r.Id)) { errors.Add(u.Id + ": Requires chain loops back on itself"); break; }
            }

            // ---- Skill trees ----
            foreach (var t in TalentList)
            {
                unique("talent", t.Id);
                need(!string.IsNullOrEmpty(t.Name), t.Id + ": talent needs a name");
                need(CombatStyle.IsStyle(t.SkillId) && Skill(t.SkillId) != null, t.Id + ": talents belong to a combat style skill (Melee, Ranged or Magic)");
                need(t.Value > 0 && t.MaxRank >= 1, t.Id + ": talent needs a Value > 0 and MaxRank >= 1");
                var req = t.Requires == null ? null : Talent(t.Requires);
                need(t.Requires == null || req != null, t.Id + ": requires unknown talent " + t.Requires);
                if (req != null)
                {
                    need(req.SkillId == t.SkillId, t.Id + ": requires " + t.Requires + " from another tree");
                    need(t.RequiresRank >= 1 && t.RequiresRank <= req.MaxRank, t.Id + ": RequiresRank must be 1.." + req.MaxRank);
                    need(req.Row < t.Row, t.Id + ": must sit in a row below " + t.Requires);
                }
                var seen = new HashSet<string> { t.Id };
                for (var r = req; r != null; r = r.Requires == null ? null : Talent(r.Requires))
                    if (!seen.Add(r.Id)) { errors.Add(t.Id + ": Requires chain loops back on itself"); break; }
                foreach (var o in TalentsFor(t.SkillId))
                    need(o == t || o.Row != t.Row || o.Col != t.Col, t.Id + ": shares its tree box (row " + t.Row + ", col " + t.Col + ") with " + o.Id);
            }
            foreach (var id in CombatStyle.Skills)
            {
                need(TalentsFor(id).Count > 0, id + ": combat style needs a skill tree (ContentDb.SkillTrees)");
                double speed = 0, crit = 0, loot = 0;
                int ranks = 0;
                bool weapon = false;
                foreach (var t in TalentsFor(id))
                {
                    ranks += t.MaxRank;
                    if (t.Effect == TalentEffect.Speed) speed += t.Value * t.MaxRank;
                    if (t.Effect == TalentEffect.Crit) crit += t.Value * t.MaxRank;
                    if (t.Effect == TalentEffect.Loot) loot += t.Value * t.MaxRank;
                }
                need(speed <= GameRules.MaxTalentSpeed && crit <= 0.5 && loot <= 0.5, id + ": a maxed tree gives at most 50% attack speed, crits and double loot");
                need(ranks >= Talents.PointsEarned(XpTable.MaxLevel), id + ": the tree has fewer ranks than a level " + XpTable.MaxLevel + " player has points");
                foreach (var it in ItemList)
                    if (it.Equip != null && it.Equip.Slot == EquipSlot.Weapon && it.Equip.SkillId == id && it.Equip.Level == 1) weapon = true;
                need(weapon, id + ": combat style needs a level 1 weapon, or it can't be started");
            }

            // ---- Achievements ----
            foreach (var a in AchievementList)
            {
                unique("achievement", a.Id);
                need(a.Target > 0 && a.Value != null, a.Id + ": achievement needs a Target > 0 and a Value");
                need(a.SkillId == null || Skill(a.SkillId) != null, a.Id + ": unknown skill " + a.SkillId);
            }

            // ---- Cosmetics ----
            foreach (var c in CosmeticList)
            {
                unique("cosmetic", c.Id);
                need(!string.IsNullOrEmpty(c.Name), c.Id + ": cosmetic needs a name");
                string prefix = CosmeticPrefix(c.Slot);
                need(c.Id != null && c.Id.StartsWith(prefix, StringComparison.Ordinal), c.Id + ": " + c.Slot + " ids start with " + prefix + " (it's the USS class)");
                if (c.IsDefault && c.Cost != 0) errors.Add(c.Id + ": a default cosmetic is free");
                if (c.Cost < 0) errors.Add(c.Id + ": negative cost");
            }
            foreach (CosmeticSlot slot in System.Enum.GetValues(typeof(CosmeticSlot)))
            {
                int defaults = 0;
                foreach (var c in CosmeticList) if (c.Slot == slot && c.IsDefault) defaults++;
                if (defaults != 1) errors.Add("cosmetic slot " + slot + " needs exactly one default (has " + defaults + ")");
            }

            // ---- Spells ----
            int prevSpell = 0;
            foreach (var sp in SpellList)
            {
                unique("spell", sp.Id);
                need(sp.Id != null && IsSnakeCase(sp.Id), sp.Id + ": spell id must be lower_snake_case");
                need(!string.IsNullOrEmpty(sp.Name), sp.Id + ": spell needs a name");
                need(sp.Level >= 1 && sp.Level <= XpTable.MaxLevel && sp.Level >= prevSpell, sp.Id + ": Level must be 1.." + XpTable.MaxLevel + ", in order");
                need(sp.MaxHit > 0 && sp.Accuracy >= 0, sp.Id + ": MaxHit must be > 0 and Accuracy >= 0");
                need(sp.Glyphs.Count > 0, sp.Id + ": a spell must cost glyphs");
                foreach (var g in sp.Glyphs) need(Item(g.ItemId) != null && g.Count > 0, sp.Id + ": bad glyph " + g.ItemId);
                prevSpell = sp.Level;
            }

            foreach (var id in new[] { SkillIds.Melee, SkillIds.Ranged, SkillIds.Magic, SkillIds.Hitpoints })
                need(Skill(id) != null && Skill(id).Kind == SkillKind.Combat, "missing required skill " + id);
            need(Item(ItemIds.Coins) != null, "missing required item " + ItemIds.Coins);
            return errors;
        }

        void CheckDrop(Action<bool, string> need, string owner, Drop d)
        {
            need(Item(d.ItemId) != null, owner + ": unknown item " + d.ItemId);
            need(d.Chance > 0 && d.Chance <= 1 && d.Min >= 1 && d.Max >= d.Min, owner + ": drop " + d.ItemId + " needs 0 < Chance <= 1 and 1 <= Min <= Max");
        }

        bool HasAchievement(string id)
        {
            foreach (var a in AchievementList) if (a.Id == id) return true;
            return false;
        }

        /// <summary>Careers (Ranks.cs, CONTENT_RULES "Ranks"): Apprentice, Practitioner, Master in every non-combat skill.</summary>
        void ValidateRanks(SkillDef s, Action<bool, string> need)
        {
            foreach (var n in s.Nodes)
                need(n.Rank >= 0 && n.Rank < Math.Max(1, s.Ranks.Count), n.Id + ": Rank must be an index into " + s.Id + "'s ranks (0 without ranks)");
            need(s.Ranks.Count == Ranks.Names.Length, s.Id + ": every gathering and processing skill has a career: Apprentice, Practitioner and Master (ContentDb.Career)");
            for (int i = 0; i < s.Ranks.Count; i++)
            {
                var r = s.Ranks[i];
                need(i < Ranks.Names.Length && r.Name == Ranks.Names[i], s.Id + " rank " + i + ": ranks are named " + string.Join(", ", Ranks.Names) + " in every skill");
                need(!string.IsNullOrEmpty(r.About), s.Id + " rank " + r.Name + ": needs About text");
                if (i == 0)
                {
                    need(r.Level == 1 && r.WorkplaceId == null && r.Fee == 0, s.Id + ": the first rank is where everyone starts (level 1, no workplace or fee)");
                    need(Ranks.NodesAt(s, 0).Count > 0, s.Id + ": an apprentice needs nodes to learn on");
                    continue;
                }
                need(r.Level > s.Ranks[i - 1].Level && r.Level <= XpTable.MaxLevel, s.Id + " rank " + r.Name + ": Level must be above the rank before");
                need(r.WorkplaceId != null || r.Fee > 0, s.Id + " rank " + r.Name + ": needs a WorkplaceId item or a Fee to claim");
                if (i == Ranks.Practitioner) need(r.WorkplaceId != null && Ranks.NodesAt(s, i).Count > 0, s.Id + " rank " + r.Name + ": a practitioner claims a workplace and opens nodes");
                foreach (var n in Ranks.NodesAt(s, i))
                    need(n.LevelRequired >= r.Level, n.Id + ": a node of rank " + r.Name + " can't need a lower level than the rank (" + r.Level + ")");
                if (r.WorkplaceId == null) continue;
                var item = Item(r.WorkplaceId);
                need(item != null, s.Id + " rank " + r.Name + ": unknown workplace " + r.WorkplaceId);
                if (item == null) continue;
                // The workplace comes from another skill's recipe: that's what makes a career lean on other trades.
                bool otherSkill = false;
                foreach (var o in SkillList)
                    if (o.Id != s.Id)
                        foreach (var n in o.Nodes) foreach (var d in n.Outputs) if (d.ItemId == item.Id && n.Inputs.Count > 0) otherSkill = true;
                need(otherSkill, s.Id + " rank " + r.Name + ": its workplace " + item.Id + " must be made by another skill's recipe");
            }
        }

        static bool IsSnakeCase(string id)
        {
            if (id.Length == 0 || id[0] == '_' || id[id.Length - 1] == '_' || id.Contains("__")) return false;
            foreach (char ch in id) if (!(ch >= 'a' && ch <= 'z' || ch >= '0' && ch <= '9' || ch == '_')) return false;
            return true;
        }

        public static string CosmeticPrefix(CosmeticSlot slot)
        {
            switch (slot)
            {
                case CosmeticSlot.Theme: return "theme_";
                case CosmeticSlot.Frame: return "frame_";
                case CosmeticSlot.Background: return "bg_";
                case CosmeticSlot.Button: return "button_";
                default: return "cursor_";
            }
        }

        static bool IsHexColor(string c)
        {
            if (c == null || c.Length != 7 || c[0] != '#') return false;
            for (int i = 1; i < 7; i++) if (Uri.IsHexDigit(c[i]) == false) return false;
            return true;
        }
    }
}
