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
            foreach (var id in new[] { SkillIds.Attack, SkillIds.Strength, SkillIds.Defence, SkillIds.Hitpoints })
                if (Skill(id) == null) errors.Add("missing required skill " + id);
            return errors;
        }
    }
}
