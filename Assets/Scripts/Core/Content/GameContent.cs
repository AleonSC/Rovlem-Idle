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

        public UpgradeDef Upgrade(string id) { UpgradeDef v; return id != null && upgrades.TryGetValue(id, out v) ? v : null; }

        /// <summary>Shop upgrades for a skill, in shop order.</summary>
        public List<UpgradeDef> UpgradesForSkill(string skillId)
        {
            List<UpgradeDef> list;
            return skillId != null && upgradesBySkill.TryGetValue(skillId, out list) ? list : noUpgrades;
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
        public List<string> Validate()
        {
            var errors = new List<string>();
            foreach (var s in SkillList)
            {
                var seen = new HashSet<string>();
                if (s.Kind == SkillKind.Combat && s.Nodes.Count > 0) errors.Add(s.Id + ": combat skills have no nodes");
                foreach (var n in s.Nodes)
                {
                    if (!seen.Add(n.Id)) errors.Add(s.Id + ": duplicate node " + n.Id);
                    if (n.ActionSeconds <= 0) errors.Add(n.Id + ": ActionSeconds must be > 0");
                    if (s.Kind == SkillKind.Processing && n.Inputs.Count == 0) errors.Add(n.Id + ": processing node has no inputs");
                    foreach (var i in n.Inputs) if (Item(i.ItemId) == null) errors.Add(n.Id + ": unknown input " + i.ItemId);
                    foreach (var o in n.Outputs) if (Item(o.ItemId) == null) errors.Add(n.Id + ": unknown output " + o.ItemId);
                }
            }
            foreach (var m in MonsterList)
            {
                if (m.Hitpoints <= 0) errors.Add(m.Id + ": Hitpoints must be > 0");
                foreach (var d in m.Drops) if (Item(d.ItemId) == null) errors.Add(m.Id + ": unknown drop " + d.ItemId);
            }
            var petSkills = new HashSet<string>();
            foreach (var p in PetList)
            {
                if (Skill(p.SkillId) == null) errors.Add(p.Id + ": unknown skill " + p.SkillId);
                if (!petSkills.Add(p.SkillId)) errors.Add(p.Id + ": skill " + p.SkillId + " already has a pet");
            }
            foreach (var u in UpgradeList)
            {
                if (Skill(u.SkillId) == null) errors.Add(u.Id + ": unknown skill " + u.SkillId);
                if (u.Requires != null && Upgrade(u.Requires) == null) errors.Add(u.Id + ": requires unknown " + u.Requires);
                if (u.BaseCost <= 0 || u.MaxLevel < 1) errors.Add(u.Id + ": needs a cost and MaxLevel >= 1");
                if (u.Kind == UpgradeKind.Tool && (u.Value <= 0 || u.Value >= 0.9)) errors.Add(u.Id + ": tool cut must be in (0, 0.9)");
            }
            var cosmeticIds = new HashSet<string>();
            foreach (var c in CosmeticList)
            {
                if (!cosmeticIds.Add(c.Id)) errors.Add(c.Id + ": duplicate cosmetic");
                if (c.IsDefault && c.Cost != 0) errors.Add(c.Id + ": a default cosmetic is free");
                if (c.Cost < 0) errors.Add(c.Id + ": negative cost");
            }
            foreach (CosmeticSlot slot in System.Enum.GetValues(typeof(CosmeticSlot)))
            {
                int defaults = 0;
                foreach (var c in CosmeticList) if (c.Slot == slot && c.IsDefault) defaults++;
                if (defaults != 1) errors.Add("cosmetic slot " + slot + " needs exactly one default (has " + defaults + ")");
            }
            foreach (var id in new[] { SkillIds.Attack, SkillIds.Strength, SkillIds.Defence, SkillIds.Hitpoints })
                if (Skill(id) == null) errors.Add("missing required skill " + id);
            return errors;
        }
    }
}
