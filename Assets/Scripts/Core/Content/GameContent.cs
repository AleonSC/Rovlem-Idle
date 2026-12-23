using System;
using System.Collections.Generic;

namespace Lemrov
{
    public sealed class MonsterDef
    {
        public string Id { get; set; }
        public string Name { get; set; }
        /// <summary>One short line of flavour for the hover card (<see cref="Descriptions"/>).</summary>
        public string Description { get; set; }
        public int Hitpoints { get; set; }
        public double AttackSeconds { get; set; }
        public int AttackLevel { get; set; }
        public int DefenceLevel { get; set; }
        public int MaxHit { get; set; }
        /// <summary>The combat style (a <see cref="CombatStyle.Skills"/> id) it is weak to: fighting it with that style
        /// gives <see cref="GameRules.WeaknessBonus"/> accuracy and max hit. Null: none (quest bosses may have none).</summary>
        public string Weakness { get; set; }
        public readonly List<Drop> Drops = new List<Drop>();
        /// <summary>The armour tier it suggests, a label only (<see cref="ArmourTiers"/>: 1 to <see cref="ArmourTiers.Max"/>), or
        /// <see cref="ArmourTiers.None"/>. Your gear's defence decides the fight; this says which set keeps it comfortable.</summary>
        public int ArmourTier { get; set; }
        /// <summary>Kills a Slayer task asks for, give or take <see cref="GameRules.SlayerAmountSpread"/> (about an hour at
        /// its level); 0 = never on a poster (the training dummies, quest bosses, a dungeon's monsters).</summary>
        public int TaskKills { get; set; }

        /// <summary>How tough it is, on the player's combat level scale (<see cref="CombatStyle.Level"/>): the mean of
        /// its Attack and Defence. At about your own combat level you can take it on.</summary>
        public int CombatLevel { get { return Math.Max(1, (int)Math.Round((AttackLevel + DefenceLevel) / 2.0, MidpointRounding.AwayFromZero)); } }

        public MonsterDef()
        {
            AttackSeconds = 2.4;
            AttackLevel = 1;
            DefenceLevel = 1;
            MaxHit = 1;
            Hitpoints = 10;
            ArmourTier = ArmourTiers.None;
        }
    }

    /// <summary>
    /// Every static definition (items, skills with their nodes, monsters), looked up by id.
    /// Built in code by <see cref="ContentDb"/> for now; later it can be filled from ScriptableObjects.
    /// </summary>
    public sealed partial class GameContent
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
        /// <summary>The achievements page's banners (each step is also in <see cref="AchievementList"/>).</summary>
        public readonly List<AchievementLadder> AchievementLadders = new List<AchievementLadder>();
        /// <summary>Sorcery spells, in level order (the Combat panel lists them so).</summary>
        public readonly List<SpellDef> SpellList = new List<SpellDef>();
        readonly Dictionary<string, SpellDef> spells = new Dictionary<string, SpellDef>();

        /// <summary>Arrows (items with <see cref="ItemDef.Arrow"/>), in level order; bows fire the best one you have.</summary>
        public readonly List<ItemDef> ArrowList = new List<ItemDef>();
        /// <summary>Armour whose helmet, body and legs do something together (<see cref="ArmourSet"/>).</summary>
        public readonly List<ArmourSet> ArmourSetList = new List<ArmourSet>();
        /// <summary>The seven wish orbs (1 to 7 stars): a very rare find on any action, one of each at most (<see cref="Game.RollWishOrb"/>).</summary>
        public readonly List<ItemDef> WishOrbList = new List<ItemDef>();
        /// <summary>Thieving's stealth gear (<see cref="ItemDef.Stealth"/>), in level order: at least one for every gear slot.</summary>
        public readonly List<ItemDef> StealthItemList = new List<ItemDef>();

        // ---- Lookups derived from the content, built on first use (rebuilt if the list they read grows) ----
        /// <summary>Gloves.CookedOf: raw item -> cooked item, for Cooking's node count <see cref="CookedByRawFor"/>.</summary>
        internal Dictionary<string, string> CookedByRaw;
        internal int CookedByRawFor = -1;
        /// <summary>Completion.ChoiceRewardItems for the quest count <see cref="ChoiceItemsFor"/>, and the quests with an answer that gives an item.</summary>
        internal HashSet<string> ChoiceItems;
        internal List<QuestDef> ChoiceGiverQuests;
        internal int ChoiceItemsFor = -1;
        /// <summary>LogChapters.Items: the items of each completion-log chapter, for the item count <see cref="LogChapterItemsFor"/>.</summary>
        internal List<ItemDef>[] LogChapterItems;
        internal int LogChapterItemsFor = -1;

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
        /// Item something uses up: a recipe input (ores, raw food), a shop upgrade's material (bars), a plot's seed or
        /// an item searched from the bank (bird nests).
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
                foreach (var a in ArrowList) materials.Add(a.Id);
                foreach (var o in WishOrbList) materials.Add(o.Id); // collectables: Sell all keeps them
                foreach (var o in StealthItemList) materials.Add(o.Id); // stealth gear: rare, one of each
                foreach (var it in ItemList) if (it.Equip != null && it.Equip.NoAmmo) materials.Add(it.Id); // tier 0 weapons: one of each
                foreach (var g in GodList) if (g.RelicId != null) materials.Add(g.RelicId); // relics help while you hold them
                foreach (var s in SkillList) foreach (var n in s.Nodes) if (n.Seed != null) materials.Add(n.Seed); // planted (Game.Farm.cs)
                foreach (var s in SkillList) foreach (var n in s.Nodes) if (n.Bait != null) materials.Add(n.Bait); // Hunter (Bait.cs)
            }
            return itemId != null && materials.Contains(itemId);
        }

        /// <summary>Skills whose goods this skill uses (the reverse of <see cref="SkillDef.Feeds"/>), in skill order,
        /// each with what it sends: the About window's "Uses".</summary>
        public List<SkillLink> SkillsFeeding(string skillId)
        {
            var list = new List<SkillLink>();
            foreach (var s in SkillList)
                foreach (var f in s.Feeds)
                    if (f.SkillId == skillId) list.Add(new SkillLink(s.Id, f.What));
            return list;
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

        public readonly List<AbilityDef> AbilityList = new List<AbilityDef>();
        readonly Dictionary<string, AbilityDef> abilities = new Dictionary<string, AbilityDef>();
        static readonly List<AbilityDef> noAbilities = new List<AbilityDef>();

        public AbilityDef AddAbility(AbilityDef a)
        {
            abilities[a.Id] = a;
            AbilityList.Add(a);
            return a;
        }

        public AbilityDef Ability(string id) { AbilityDef v; return id != null && abilities.TryGetValue(id, out v) ? v : null; }

        /// <summary>A combat style's abilities, in unlock order.</summary>
        public List<AbilityDef> AbilitiesFor(string style)
        {
            var list = new List<AbilityDef>();
            foreach (var a in AbilityList) if (a.Style == style) list.Add(a);
            return list.Count > 0 ? list : noAbilities;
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

        public PetDef AddPet(PetDef p) { pets[p.Id] = p; if (p.SkillId != null) petBySkill[p.SkillId] = p; PetList.Add(p); return p; }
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

        /// <summary>Dungeons (Dungeons.cs), easiest first. Their monsters are in <see cref="MonsterList"/> but in no area.</summary>
        public readonly List<DungeonDef> DungeonList = new List<DungeonDef>();
        readonly Dictionary<string, DungeonDef> dungeons = new Dictionary<string, DungeonDef>();
        readonly Dictionary<string, DungeonDef> dungeonByMonster = new Dictionary<string, DungeonDef>();
        public DungeonDef AddDungeon(DungeonDef d)
        {
            dungeons[d.Id] = d;
            DungeonList.Add(d);
            foreach (var m in d.MonsterIds) if (!dungeonByMonster.ContainsKey(m)) dungeonByMonster[m] = d;
            return d;
        }
        public DungeonDef Dungeon(string id) { DungeonDef v; return id != null && dungeons.TryGetValue(id, out v) ? v : null; }
        /// <summary>The dungeon a monster lives in (null if none).</summary>
        public DungeonDef DungeonOf(string monsterId) { DungeonDef v; return monsterId != null && dungeonByMonster.TryGetValue(monsterId, out v) ? v : null; }
        /// <summary>The dungeon a point of interest opens (null if none).</summary>
        public DungeonDef DungeonAt(string poiId) { return DungeonList.Find(d => d.PoiId == poiId); }

        /// <summary>The tutorial a new profile starts with (Tutorial.cs), or null for none.</summary>
        public TutorialDef Tutorial;

        /// <summary>Story quests, in the order the journal lists them (Quests.cs).</summary>
        public readonly List<QuestDef> QuestList = new List<QuestDef>();
        readonly Dictionary<string, QuestDef> quests = new Dictionary<string, QuestDef>();
        public QuestDef AddQuest(QuestDef q) { quests[q.Id] = q; QuestList.Add(q); return q; }
        public QuestDef Quest(string id) { QuestDef v; return id != null && quests.TryGetValue(id, out v) ? v : null; }

        /// <summary>People who speak in quests.</summary>
        /// <summary>Cartography points of interest (PoiDef), one per tile at most.</summary>
        public readonly List<PoiDef> PoiList = new List<PoiDef>();
        public PoiDef Poi(string id) { foreach (var p in PoiList) if (p.Id == id) return p; return null; }
        public PoiDef PoiAt(int tile) { foreach (var p in PoiList) if (p.Tile == tile) return p; return null; }
        /// <summary>The hidden nodes (NodeDef.HiddenTile), filled as content is made (ContentDb.Hide).</summary>
        public readonly List<NodeDef> HiddenNodes = new List<NodeDef>();
        /// <summary>The hidden node charting this tile turns up, or null.</summary>
        public NodeDef HiddenAt(int tile) { foreach (var n in HiddenNodes) if (n.HiddenTile == tile) return n; return null; }

        public readonly List<NpcDef> NpcList = new List<NpcDef>();
        readonly Dictionary<string, NpcDef> npcs = new Dictionary<string, NpcDef>();
        public NpcDef AddNpc(NpcDef n) { npcs[n.Id] = n; NpcList.Add(n); return n; }
        public NpcDef Npc(string id) { NpcDef v; return id != null && npcs.TryGetValue(id, out v) ? v : null; }

        /// <summary>
        /// One-off quest foes. <see cref="Monster"/> finds them and the fight scene uses their area, but they stay out of
        /// <see cref="MonsterList"/>: no kill achievements, completion log entry, dailies or route map stop.
        /// </summary>
        public readonly List<MonsterDef> QuestBossList = new List<MonsterDef>();
        public MonsterDef AddQuestBoss(MonsterDef m, string areaId)
        {
            monsters[m.Id] = m;
            QuestBossList.Add(m);
            if (areaId != null) areaByMonster[m.Id] = Area(areaId);
            return m;
        }
        public bool IsQuestBoss(MonsterDef m) { return m != null && QuestBossList.Contains(m); }

        /// <summary>Devotion's gods, in unlock order (Devotion.cs).</summary>
        public readonly List<GodDef> GodList = new List<GodDef>();
        readonly Dictionary<string, GodDef> gods = new Dictionary<string, GodDef>();
        public GodDef AddGod(GodDef g) { gods[g.Id] = g; GodList.Add(g); return g; }
        public GodDef God(string id) { GodDef v; return id != null && gods.TryGetValue(id, out v) ? v : null; }
        /// <summary>The god whose relic this item is, or null.</summary>
        public GodDef GodOfRelic(string itemId)
        {
            foreach (var g in GodList) if (g.RelicId != null && g.RelicId == itemId) return g;
            return null;
        }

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

            ValidateItems(need, unique);
            ValidateSkills(need, unique);
            ValidateCartography(need);
            ValidateMonsters(need, unique);
            ValidateQuests(need, unique);
            Lemrov.Tutorial.Validate(this, need, unique);
            ValidateAreas(need, unique);
            ValidateDungeons(need, unique);
            ValidateProgression(need, unique);
            ValidateCombatGear(need, unique);

            // ---- Descriptions: one short line for every item, node and monster (Descriptions.cs) ----
            Action<string, string> line = (id, d) =>
                need(!string.IsNullOrEmpty(d) && d.Length <= Descriptions.MaxLength, id + ": needs a description of at most " + Descriptions.MaxLength + " characters (Descriptions.cs)");
            foreach (var it in ItemList) line(it.Id, it.Description);
            foreach (var m in MonsterList) line(m.Id, m.Description);
            foreach (var s in SkillList) foreach (var n in s.Nodes) line(n.Id, n.Description);
            foreach (var p in PetList) line(p.Id, p.Flavour);
            return errors;
        }

        /// <summary>Items: names, values, categories and where each comes from.</summary>
        void ValidateItems(Action<bool, string> need, Action<string, string> unique)
        {
            // ---- Items ----
            foreach (var it in ItemList)
            {
                unique("item", it.Id);
                need(!string.IsNullOrEmpty(it.Name), it.Id + ": item needs a name");
                need(it.Category == ItemCategory.Currency || it.SellValue > 0, it.Id + ": needs a SellValue > 0 (shop, bank value, wiki)");
                need((it.Category == ItemCategory.Food) == (it.Heal > 0 || it.Stature > 0), it.Id + ": Food items need Heal > 0 (food) or Stature > 0 (tea), and only Food heals or restores");
                need(it.Heal == 0 || it.Stature == 0, it.Id + ": an item heals HP (food) or restores Stature (tea), not both");
                need((it.Category == ItemCategory.Equipment) == (it.Equip != null), it.Id + ": Equipment items need Equip stats (ContentDb.Wear), and only Equipment has them");
                if (it.Outfit != null)
                {
                    var sk = Skill(it.Outfit.SkillId);
                    need(sk != null && (sk.Kind == SkillKind.Gathering || sk.Kind == SkillKind.Processing), it.Id + ": an outfit is for a gathering or processing skill");
                    need(it.Outfit.XpBonus > 0 && it.Outfit.Cost > 0 && it.SellValue < it.Outfit.Cost, it.Id + ": an outfit needs an XpBonus, a Cost, and sells for less than it costs");
                    need(it.Equip != null && it.Equip.Covers != null && Gear.Score(it.Equip) == 0 && Array.IndexOf(it.Equip.Covers, it.Equip.Slot) >= 0,
                        it.Id + ": an outfit is gear with no combat bonus whose Covers include its Slot (ContentDb.SkillingOutfits)");
                    need(Outfits.For(this, it.Outfit.SkillId) == it, it.Id + ": one outfit per skill");
                }
                else if (it.Glove != null)
                {
                    var sk = Skill(it.Glove.SkillId);
                    need(sk != null && (sk.Kind == SkillKind.Gathering || sk.Kind == SkillKind.Processing), it.Id + ": skill gloves are for a gathering or processing skill");
                    need(it.Glove.Cost > 0 && it.SellValue < it.Glove.Cost, it.Id + ": skill gloves need a Cost and sell for less than they cost");
                    need(it.Glove.Value > 0 || it.Glove.Perk == GlovePerk.NoJunk, it.Id + ": skill gloves need a perk Value > 0");
                    need(it.Equip != null && it.Equip.Slot == EquipSlot.Gloves && it.Equip.Covers == null && Gear.Score(it.Equip) == 0,
                        it.Id + ": skill gloves are gear in the gloves slot with no combat bonus (ContentDb.SkillGloves)");
                    need(Gloves.For(this, it.Glove.SkillId) == it, it.Id + ": one pair of gloves per skill");
                    foreach (var o in ItemList)
                        need(o == it || o.Glove == null || o.Glove.Perk != it.Glove.Perk, it.Id + ": every pair of skill gloves has its own perk (" + it.Glove.Perk + " is also on " + o.Id + ")");
                }
                else if (it.Jewel != null)
                {
                    var j = it.Jewel;
                    need(j.Skills != null && j.Skills.Length > 0, it.Id + ": skilling jewellery needs at least one skill");
                    if (j.Skills != null)
                        foreach (var id in j.Skills)
                        {
                            var sk = Skill(id);
                            need(sk != null && (sk.Kind == SkillKind.Gathering || sk.Kind == SkillKind.Processing), it.Id + ": skilling jewellery helps gathering or processing skills (" + id + ")");
                        }
                    need(j.Value > 0 && j.Value <= 0.25, it.Id + ": skilling jewellery needs a Value in (0, 25%]");
                    need(it.Equip != null && it.Equip.Slot == Jewellery.SlotOf(j.Kind) && it.Equip.Covers == null && Gear.Score(it.Equip) == 0,
                        it.Id + ": skilling jewellery is gear with no combat bonus, bands in the ring slot and pendants in the amulet slot (ContentDb.JewelGems)");
                }
                else if (it.Stealth > 0) { } // stealth gear: ValidateStealth
                else if (it.HeldTool != null)
                    need(it.Category == ItemCategory.Equipment && it.Equip != null && Gear.Score(it.Equip) == 0 && it.HeldTool.Cost > 0 && it.HeldTool.Bars > 0,
                        it.Id + ": a held tool is Equipment with no combat bonus, a cost and bars (ContentDb.Spyglasses); the rest: per skill below");
                else if (it.Equip != null && it.Equip.SlayerDamage > 0)
                    need(it.Equip.Slot == EquipSlot.Pocket && it.Equip.SkillId == null && Gear.Score(it.Equip) == 0 && it.Equip.SlayerDamage <= 0.25 && it.Equip.Level >= 1,
                        it.Id + ": a Slayer charm is a pocket item with no other combat bonus, for any style, at most +25%");
                else if (it.Equip != null && it.Equip.Effect != GearEffect.None)
                    need(it.Category == ItemCategory.Equipment && (it.Equip.Slot == EquipSlot.Cape || it.Equip.Slot == EquipSlot.Boots || it.Equip.Slot == EquipSlot.Gloves)
                        && it.Equip.Covers == null && it.Equip.SkillId == null && Gear.Score(it.Equip) == 0 && it.Equip.FreeAmmo == 0 && it.Equip.Level >= 1 && it.Equip.Level <= XpTable.MaxLevel
                        && it.Equip.EffectValue > 0 && it.Equip.EffectValue <= GearEffects.Cap(it.Equip.Effect) && it.Equip.Effect != GearEffect.Thrift,
                        it.Id + ": gear with an effect is a cape, boots or gloves with no stats, for any style, its value within GearEffects.Cap");
                else if (it.Equip != null)
                {
                    need(Gear.Score(it.Equip) > 0, it.Id + ": gear needs at least one bonus (accuracy, strength or defence)");
                    var e = it.Equip;
                    need(e.FreeAmmo == 0 || (e.Slot == EquipSlot.Weapon && !e.NoAmmo && e.SkillId != SkillIds.Melee && e.FreeAmmo > 0 && e.FreeAmmo <= 0.5),
                        it.Id + ": FreeAmmo is a bow's or staff's chance (0 to 50%) that an attack uses no ammo");
                    need(e.Slot != EquipSlot.Pocket2, it.Id + ": pocket items use EquipSlot.Pocket (Pocket2 is only the second place to wear one)");
                    if (e.Slot == EquipSlot.Weapon)
                        need(CombatStyle.IsStyle(e.SkillId) && (e.Accuracy > 0 || e.Strength > 0), it.Id + ": weapons need a combat style SkillId (Melee, Archery or Sorcery) and an accuracy or strength bonus");
                    else
                    {
                        bool jewellery = e.Slot == EquipSlot.Amulet || e.Slot == EquipSlot.Ring;
                        if (jewellery) need(e.SkillId == null, it.Id + ": jewellery has no SkillId (it helps every combat style)");
                        else
                        {
                            need(e.Defence > 0, it.Id + ": armour needs a defence bonus");
                            need(e.SkillId == null || CombatStyle.IsStyle(e.SkillId), it.Id + ": armour's SkillId is the combat style it is made for (Melee, Archery or Sorcery), or null for any style");
                        }
                    }
                    need(it.Equip.Level >= 1 && it.Equip.Level <= XpTable.MaxLevel, it.Id + ": gear needs a level 1.." + XpTable.MaxLevel);
                }
                if (it.Equip != null)
                {
                    // Armour tiers: every helmet, body and legs piece with defence has one; nothing else does.
                    bool armour = ArmourTiers.Counts(it.Equip.Slot) && it.Equip.Defence > 0 && it.Equip.Covers == null;
                    // Training armour (shop-only, level 1) sits below tier 1: it has no tier.
                    bool training = armour && it.ShopPrice > 0 && it.Equip.Level == 1 && it.Equip.ArmourTier == ArmourTiers.None;
                    need(armour ? training || it.Equip.ArmourTier >= 1 && it.Equip.ArmourTier <= ArmourTiers.Max : it.Equip.ArmourTier == ArmourTiers.None,
                        it.Id + (armour ? ": a helmet, body or legs piece with defence needs an ArmourTier 1.." + ArmourTiers.Max + " (or none: shop-only level 1 training armour)" : ": only helmet, body and legs armour has an ArmourTier"));
                }
                if (it.Totem != null)
                    need(it.Totem.XpBonus > 0 && it.Totem.Charges > 0 && it.Category == ItemCategory.Misc && it.Equip == null && it.Heal == 0,
                        it.Id + ": totems need an XpBonus and Charges > 0, and are Misc items (not food or gear)");
                if (it.Potion != null)
                    need(it.Potion.Value > 0 && it.Potion.Doses > 0 && it.Category == ItemCategory.Misc && it.Equip == null && it.Heal == 0 && it.Totem == null
                        && Potions.IsCombat(it.Potion.Effect) == (it.Potion.Kind == PotionKind.Combat),
                        it.Id + ": potions need a Value and Doses > 0, an effect of their kind, and are Misc items (not food, gear or totems)");
                if (it.Potion != null && it.Potion.Philter)
                {
                    var made = Node(Wells.SkillId, "distill_" + it.Id);
                    var from = made != null && made.Inputs.Count > 0 ? Item(made.Inputs[0].ItemId) : null;
                    need(it.Potion.Value <= 1 && from != null && from.Potion != null && !from.Potion.Philter && from.Potion.Kind == it.Potion.Kind && from.Potion.Doses == it.Potion.Doses,
                        it.Id + ": a philter is made in Arcana (distill_<id>) from a finished potion of its kind first, and lasts as long; its Value is a share, at most 1");
                    if (it.Potion.Effect == PotionEffect.Mirror) need(Potions.OneIn(it.Potion.Value) >= 2, it.Id + ": a reflection does at most every 2nd action");
                }
                if (it.ShopPrice > 0)
                    need(it.ShopSkill != null && Skill(it.ShopSkill) != null && it.ShopPrice > it.SellValue,
                        it.Id + ": a shop supply needs a ShopSkill (the shop page selling it) and a price above its sell value");
                if (Supplies.Is(it) && it.ShopSkill != null)
                    need(Supplies.Describe(this, it).Length > 0, it.Id + ": the shop's card says what a supply is for (Supplies.Describe)");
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
        }

        /// <summary>Skills and their nodes.</summary>
        void ValidateSkills(Action<bool, string> need, Action<string, string> unique)
        {
            // ---- Skills and nodes ----
            var nodeIds = new HashSet<string>();
            foreach (var s in SkillList)
            {
                unique("skill", s.Id);
                need(!string.IsNullOrEmpty(s.Name), s.Id + ": skill needs a name");
                need(IsHexColor(s.Color), s.Id + ": skill needs Color \"#rrggbb\"");
                need(IsHexColor(s.Ink), s.Id + ": skill needs Ink \"#rrggbb\" (its colour on paper)");
                need(!string.IsNullOrEmpty(s.About), s.Id + ": skill needs About text (what it does and is for)");
                need(!string.IsNullOrEmpty(s.Flavor), s.Id + ": skill needs Flavor (a line under About)");
                need(!string.IsNullOrEmpty(s.HowTo), s.Id + ": skill needs HowTo (its rules in detail, for the wiki)");
                foreach (var f in s.Feeds) need(Skill(f.SkillId) != null && f.SkillId != s.Id && !string.IsNullOrEmpty(f.What), s.Id + ": Feeds names an unknown skill or no goods: " + f.SkillId);
                need(PetForSkill(s.Id) != null, s.Id + ": skill needs a pet (ContentDb.Pet)");
                need(MasteryOutfits.For(s.Id) != null, s.Id + ": skill needs a mastery outfit (CharacterLooks.Outfits)");
                need(HasAchievement("lvl_" + s.Id + "_99"), s.Id + ": no level achievements (add skills before Achievements.AddDefaults)");
                if (s.Kind == SkillKind.Quest)
                {
                    need(s.Nodes.Count == 0 && UpgradesForSkill(s.Id).Count == 0, s.Id + ": the Questing skill has no nodes or shop upgrades: quests train it");
                    continue;
                }
                if (s.Kind == SkillKind.Combat)
                {
                    need(s.Nodes.Count == 0, s.Id + ": combat skills have no nodes");
                    foreach (var u in UpgradesForSkill(s.Id))
                        need(u.Kind == UpgradeKind.Efficiency, u.Id + ": combat skills only take repeatable speed upgrades (ContentDb.Training)");
                    if (CombatStyle.IsStyle(s.Id)) need(UpgradesForSkill(s.Id).Count > 0, s.Id + " needs its Training upgrade (ContentDb.Training)");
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
                var held = HeldTools.For(this, s.Id);
                need(!(hasTool && held.Count > 0), s.Id + ": a skill has tool upgrades or held tools (its spyglass), not both");
                need((hasTool || held.Count > 0) && hasKnowhow && hasWorker, s.Id + ": skill needs shop upgrades: tools (or held tools), encyclopedia and workers (ContentDb.Upgrades)");
                double lastSpeed = 0;
                foreach (var h in held)
                {
                    need(h.Equip != null && h.Equip.Slot == HeldTools.Slot && h.Equip.SkillId == s.Id, h.Id + ": a held tool is worn in its skill's weapon slot (EquipStats SkillId = the skill)");
                    need(!string.IsNullOrEmpty(h.HeldTool.Material) && Item("bar_" + h.HeldTool.Material) != null, h.Id + ": a held tool needs a Material with a bar (cost and scene art)");
                    need(h.HeldTool.Speed > lastSpeed && h.HeldTool.Speed <= 1, h.Id + ": each held tool tier is faster than the one before, at most +100%");
                    lastSpeed = h.HeldTool.Speed;
                }
                bool processing = s.Kind == SkillKind.Processing, recipes = false;
                foreach (var n in s.Nodes) if (n.Inputs.Count > 0 && n.QuestId == null) recipes = true;
                need(hasThrift == hasSurplus && (processing ? hasThrift : !hasThrift || recipes), s.Id + (processing
                    ? ": processing skill needs Thrift and Surplus upgrades (ContentDb.Upgrades)"
                    : ": only processing skills, and gathering skills with recipes (Cartography's Map table), have Thrift and Surplus, both or neither"));
                bool startable = false;
                foreach (var n in s.Nodes)
                {
                    need(nodeIds.Add(n.Id), n.Id + ": node id used twice (node ids are global: wiki, queue, stats)");
                    need(n.Id != null && IsSnakeCase(n.Id), n.Id + ": node id must be lower_snake_case (it names sprites and stats)");
                    need(n.SkillId == s.Id, n.Id + ": add nodes with SkillDef.AddNode");
                    need(!string.IsNullOrEmpty(n.Name), n.Id + ": node needs a name");
                    need(!string.IsNullOrEmpty(n.Group), n.Id + ": give the node a Group (its skill panel header; ContentDb.NodeGroups for skills that group by list)");
                    need(n.ActionSeconds > 0, n.Id + ": ActionSeconds must be > 0");
                    need(n.Xp > 0, n.Id + ": Xp must be > 0");
                    need(n.LevelRequired >= 1 && n.LevelRequired <= XpTable.MaxLevel, n.Id + ": LevelRequired must be 1.." + XpTable.MaxLevel);
                    need(n.Outputs.Count > 0 || n.Repair > 0 || n.Well != null || n.Omen != null, n.Id + ": node gives nothing (only the shack's repairs, Arcana's wells and Divination's omens may: Shack.cs, Wells.cs, Omens.cs)");
                    // Divination: a wisp gives one energy, an omen takes energy (Omens.cs).
                    if (n.Omen != null)
                    {
                        var o = n.Omen;
                        need(s.Id == Omens.SkillId && n.Outputs.Count == 0 && n.Inputs.Count > 0 && n.Group == Omens.Group, n.Id + ": an omen is a Divination node in the Omens group that takes energy and gives no items");
                        foreach (var i in n.Inputs) need(Surge.IsEnergy(i.ItemId), n.Id + ": an omen is read with energy only");
                        need(o.Readings > 0 && o.Uses > 0 && o.Health >= 1 && (o.Kind == OmenKind.Unseen ? o.Uses > 1 : o.Power > 1), n.Id + ": an omen needs Readings and Uses above 0, and a Power above 1");
                        need(!string.IsNullOrEmpty(o.Does) && !string.IsNullOrEmpty(o.Waits) && (o.Uses == 1) == (o.UsesWord == null), n.Id + ": an omen says what it Does and what it Waits for, and one with several uses what they are (UsesWord)");
                        foreach (var m in s.Nodes) if (m != n && m.Omen != null) need(m.Omen.Kind != o.Kind, n.Id + ": two omens of the kind " + o.Kind);
                    }
                    else if (s.Id == Omens.SkillId)
                        need(n.Inputs.Count == 0 && n.Outputs.Count == 1 && Surge.IsEnergy(n.Outputs[0].ItemId) && n.Outputs[0].Chance >= 1, n.Id + ": a wisp gives one energy, for sure");
                    if (n.Well != null)
                    {
                        var w = n.Well;
                        need(n.Outputs.Count == 0 && n.Inputs.Count > 0, n.Id + ": a well takes inputs and gives no items (its store fills instead)");
                        need(w.PerCast > 0 && w.Cap >= w.PerCast * 50, n.Id + ": a well needs PerCast > 0 and a Cap of at least 50 casts");
                        need(w.Bonus > 0 && w.Bonus <= 0.5 && w.Harvest >= 0 && w.Harvest <= 0.5, n.Id + ": a well's Bonus is in (0, 50%], its Harvest in [0, 50%]");
                        need(!string.IsNullOrEmpty(w.Store) && !string.IsNullOrEmpty(w.StoreName), n.Id + ": a well needs a store id and name");
                        need(Skill(w.SkillId) != null && w.SkillId != s.Id, n.Id + ": a well serves another, real skill");
                        need((w.Helps != WellHelp.Plots && w.Helps != WellHelp.Trees) || (Skill(w.SkillId) != null && Skill(w.SkillId).HasPlots), n.Id + ": a plot well serves the farm");
                        need(w.Helps != WellHelp.Surveys || w.SkillId == Cartography.SkillId, n.Id + ": a survey well serves Cartography");
                        foreach (var o in SkillList) foreach (var m in o.Nodes)
                            if (m != n && m.Well != null) need(m.Well.Store != w.Store, n.Id + ": two wells share the store " + w.Store);
                    }
                    if (n.LevelRequired == 1) startable = true;
                    bool chest = n.Theft != null && n.Theft.Kind == TheftKind.Chest;
                    if (s.Kind == SkillKind.Processing) need(n.Inputs.Count > 0, n.Id + ": processing node has no inputs");
                    else if (chest) need(n.Inputs.Count == 1 && n.Inputs[0].Count == 1, n.Id + ": a chest takes one lockpick per attempt (one input of 1)");
                    // Cartography's Map table draws maps from parchment, and Farming sifts weeds for seeds: the gathering
                    // skills' recipes.
                    else if (n.SiftsSeeds)
                        need(s.HasPlots && n.Inputs.Count == 1 && n.Outputs.Count > 0, n.Id + ": a sift is a Farming recipe with one input and its seeds as outputs");
                    else if ((s.Id != Cartography.SkillId || n.Survey != null) && n.Omen == null)
                        need(n.Inputs.Count == 0, n.Id + ": only processing nodes, chests, Cartography's Map table, Sift Weeds and omens take inputs");
                    // Thieving nodes sit under their kind's header (Pickpockets, Chests, Break-ins, Heists).
                    if (n.Theft != null) need(n.Group == TheftDef.Group(n.Theft.Kind), n.Id + ": a theft node's Group is its kind's (TheftDef.Group: " + TheftDef.Group(n.Theft.Kind) + ")");
                    if (n.Forage != null)
                        need(s.Kind == SkillKind.Gathering && n.Theft == null && Item(n.Forage.JunkItemId) != null && n.Forage.JunkChance > 0 && n.Forage.JunkChance < 1,
                            n.Id + ": a foraging plant (ForageDef) is a gathering node with a real junk item and a junk chance between 0 and 100%");
                    if (n.Theft != null && n.Theft.Unguarded)
                        need(n.Theft.Perception == 0 && n.Theft.MinHit == 0 && n.Theft.MaxHit == 0 && n.Theft.StunSeconds == 0 && Stealth.ItemOf(this, n) == null,
                            n.Id + ": an unguarded theft has no perception, hits or stun, and drops no stealth gear");
                    else if (n.Theft != null) need(n.Theft.MinHit > 0 && n.Theft.MaxHit >= n.Theft.MinHit && n.Theft.StunSeconds > 0, n.Id + ": theft needs 0 < MinHit <= MaxHit and StunSeconds > 0");
                    if (n.Settles) need(s.Kind == SkillKind.Gathering && n.Inputs.Count == 0 && n.Theft == null && !n.Plot && !n.Animal && n.Survey == null,
                        n.Id + ": a node that settles (Settling.cs) is a plain gathering node with no inputs");
                    // Hunter: every beast likes one bait (Bait.cs), an item something gives.
                    if (s.Id == Bait.SkillId) need(Item(n.Bait) != null && Completion.Sources(this, n.Bait).Count > 0 && n.Inputs.Count == 0 && n.Forage == null && n.SceneVerb == null,
                        n.Id + ": a beast needs the one Bait it likes (an item something gives), and no inputs, junk or scene verb");
                    else need(n.Bait == null && n.RareFind == null, n.Id + ": only Hunter's beasts have a Bait or a RareFind");
                    if (n.RareFind != null)
                    {
                        var last = n.Outputs[n.Outputs.Count - 1];
                        need(n.Outputs.Count > 1 && last.ItemId == n.RareFind && last.Chance > 0 && Rarity.Of(last) == DropRarity.VeryRare, n.Id + ": a RareFind is the beast's last output, under 1% a catch");
                    }
                    // Farming plots (Game.Farm.cs) grow on their own: plain gathering nodes (a farmhand picks the plain ones beside them).
                    if (n.Plot) need(s.Kind == SkillKind.Gathering && n.Theft == null && n.Forage == null && n.SceneVerb == null,
                        n.Id + ": a plot is a plain gathering node (no theft, forage or scene verb)");
                    // A plot is planted with its seed (Game.Farm.cs), and seeds are loot: something must drop it.
                    if (n.Plot) need(Item(n.Seed) != null && Completion.Sources(this, n.Seed).Count > 0,
                        n.Id + ": a plot needs a Seed item that something drops (a monster, a pickpocket target, a bird nest)");
                    else need(n.Seed == null, n.Id + ": only plots have a Seed");
                    // Each rank has its tier of plots (GameRules.FarmPlotTier): a crop grows in one tier and needs its rank.
                    if (n.Plot) need(n.PlotTier >= 0 && n.PlotTier < GameRules.FarmTiers && n.Rank >= n.PlotTier,
                        n.Id + ": a plot's PlotTier is 0.." + (GameRules.FarmTiers - 1) + " and it needs at least that rank");
                    else need(n.PlotTier == 0 && !n.Perennial, n.Id + ": only plots have a PlotTier or are Perennial");
                    // Husbandry animals (Game.Pens.cs): a plain gathering node bought as its Stock item (a shop supply),
                    // fed a crop, living in one pen (its PenTier, at least that rank), giving sure produce at each harvest.
                    if (n.Animal)
                    {
                        need(s.Kind == SkillKind.Gathering && !n.Plot && n.Theft == null && n.Forage == null && n.SceneVerb == null && n.Inputs.Count == 0,
                            n.Id + ": an animal is a plain gathering node (no plot, theft, forage, scene verb or inputs)");
                        var stock = Item(n.Stock);
                        var plain = n.RareOf != null ? s.Node(n.RareOf) : null;
                        if (n.RareOf != null)
                            need(plain != null && plain.Animal && plain.RareOf == null && plain.Rare == n.Id && n.PenTier == plain.PenTier && stock != null && stock.ShopPrice == 0,
                                n.Id + ": a rare animal names its plain animal (which names it back), shares its pen and isn't sold");
                        else need(stock != null && stock.ShopPrice > 0 && stock.ShopSkill == s.Id, n.Id + ": an animal needs a Stock item the skill's shop page sells");
                        need(Item(n.Feed) != null && Completion.Sources(this, n.Feed).Count > 0, n.Id + ": an animal needs a Feed item something gives");
                        need(n.PenTier >= 0 && n.PenTier < GameRules.PenTiers && n.Rank >= n.PenTier,
                            n.Id + ": an animal's PenTier is 0.." + (GameRules.PenTiers - 1) + " and it needs at least that rank");
                        foreach (var d in n.Outputs)
                            need(d.Chance >= 1 && d.OneOf == null && d.Min == d.Max && d.Min > 0, n.Id + ": an animal's produce is a sure amount (Min = Max)");
                    }
                    else need(n.Stock == null && n.Feed == null && n.PenTier == 0 && n.RareOf == null && n.Rare == null, n.Id + ": only animals have a Stock, Feed, PenTier or rare");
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
            foreach (var s in SkillList)
                foreach (var n in s.QuestNodes)
                {
                    need(nodeIds.Add(n.Id), n.Id + ": node id used twice (node ids are global: wiki, queue, stats)");
                    need(n.Id != null && IsSnakeCase(n.Id) && n.Id.StartsWith("quest_", StringComparison.Ordinal), n.Id + ": quest node ids are lower_snake_case and start with quest_");
                    need(!string.IsNullOrEmpty(n.Name) && n.ActionSeconds > 0 && n.Xp > 0, n.Id + ": quest node needs a name, ActionSeconds and Xp > 0");
                    var owner = Quest(n.QuestId);
                    bool used = false;
                    if (owner != null) foreach (var st in owner.Steps) if (st.Node == n) used = true;
                    need(used, n.Id + ": a quest node needs QuestId set to the quest whose Node step uses it (SkillDef.AddQuestNode)");
                    need(s.Kind == SkillKind.Gathering || s.Kind == SkillKind.Processing, n.Id + ": quest nodes go in a gathering or processing skill");
                    foreach (var i in n.Inputs) need(Item(i.ItemId) != null && i.Count > 0, n.Id + ": bad input " + i.ItemId);
                    need(n.Outputs.Count > 0, n.Id + ": a quest node gives a little loot (QuestNode's loot)");
                    foreach (var o in n.Outputs) CheckDrop(need, n.Id, o);
                    if (n.Theft != null) need(n.Theft.MinHit > 0 && n.Theft.MaxHit >= n.Theft.MinHit && n.Theft.StunSeconds > 0, n.Id + ": theft needs 0 < MinHit <= MaxHit and StunSeconds > 0");
                }
        }

        /// <summary>Cartography: one survey node per terrain on the world map, points of interest, and nodes gated by charting or a quest.</summary>
        void ValidateCartography(Action<bool, string> need)
        {
            // Cartography: one survey node per terrain on the world map, and nothing else surveys (Cartography.cs).
            var terrains = new HashSet<char>();
            foreach (var s in SkillList)
                foreach (var n in s.Nodes)
                {
                    if (n.Survey == null) continue;
                    bool sea = n.Survey.Terrain == Cartography.SeaTerrain;
                    need((sea ? s.Id == Cartography.SeaSkillId && n.Id == Cartography.SeaNodeId : s.Id == Cartography.SkillId)
                        && s.Kind == SkillKind.Gathering && n.Theft == null && n.Forage == null && !n.Plot,
                        n.Id + ": survey nodes are plain gathering nodes of the " + Cartography.SkillId + " skill (the sea: " + Cartography.SeaNodeId + " in " + Cartography.SeaSkillId + ")");
                    need(terrains.Add(n.Survey.Terrain) && Cartography.TilesFor(n.Survey).Count > 0,
                        n.Id + ": a survey node needs its own terrain letter that is on WorldMap");
                    var sv = n.Survey;
                    var reach = sv.NeedsSkill == null ? null : Skill(sv.NeedsSkill);
                    need(sv.NeedsSkill == null || reach != null && sv.NeedsRank > 0 && sv.NeedsRank < reach.Ranks.Count && !string.IsNullOrEmpty(sv.NeedsWhat),
                        n.Id + ": NeedsSkill must name a skill with that rank, and NeedsWhat what it takes");
                    bool byFoot = false;
                    foreach (int t in WorldMap.TilesOf(sv.Terrain)) if (WorldMap.Distance[t] != WorldMap.Unreachable) byFoot = true;
                    need(sea || byFoot || sv.NeedsSkill != null, n.Id + ": land you can't walk to needs NeedsSkill (how you get there)");
                }
            var poiIds = new HashSet<string>();
            var poiTiles = new HashSet<int>();
            foreach (var p in PoiList)
            {
                var node = WorldMap.InRange(p.Tile) && WorldMap.Chartable(p.Tile) ? Cartography.NodeFor(this, WorldMap.At(p.Tile)) : null;
                need(!string.IsNullOrEmpty(p.Id) && poiIds.Add(p.Id) && poiTiles.Add(p.Tile), "point of interest " + p.Id + ": needs a unique id and tile");
                need(node != null, p.Id + ": a point of interest sits on chartable land");
                need(node == null || p.Level >= node.LevelRequired && p.Level <= 99, p.Id + ": Level must be at least its terrain node's");
                need(!string.IsNullOrEmpty(p.Name) && !string.IsNullOrEmpty(p.Verb) && !string.IsNullOrEmpty(p.Description) && p.Xp > 0 && p.Reward.Count > 0,
                    p.Id + ": needs Name, Verb, Description, Xp and a reward");
                foreach (var d in p.Reward) CheckDrop(need, p.Id, d);
            }
            if (Skill(Cartography.SkillId) != null)
                for (int i = 0; i < WorldMap.Tiles; i++)
                    need(!WorldMap.Chartable(i) || terrains.Contains(WorldMap.At(i)), "WorldMap terrain '" + WorldMap.At(i) + "' has no survey node");
            foreach (var s in SkillList)
                foreach (var n in s.Nodes)
                {
                    if (n.Hidden)
                        need(WorldMap.InRange(n.HiddenTile) && WorldMap.Chartable(n.HiddenTile) && HiddenAt(n.HiddenTile) == n && PoiAt(n.HiddenTile) == null
                            && s.Id != Cartography.SkillId && !n.Plot && !n.Animal && n.RequiresQuest == null,
                            n.Id + ": a hidden node (ContentDb.Hide) needs a chartable tile with no other hidden node or point of interest, in another skill than Cartography; not a crop, an animal or a quest's node");
                    if (n.Supply != null) need(Item(n.Supply) != null && n.Inputs.Count == 0, n.Id + ": Supply must be an item, on a node with no inputs");
                }
            foreach (var s in SkillList)
                foreach (var n in s.Nodes)
                    if (n.RequiresQuest != null)
                    {
                        var q = Quest(n.RequiresQuest);
                        need(q != null && q.Reward.NodeId == n.Id && q.Reward.NodeSkillId == s.Id,
                            n.Id + ": a node behind a quest (RequiresQuest) must be that quest's Reward.NodeId, so players learn of it");
                    }
        }

        /// <summary>Monsters.</summary>
        void ValidateMonsters(Action<bool, string> need, Action<string, string> unique)
        {
            // ---- Monsters ----
            foreach (var m in MonsterList)
            {
                unique("monster", m.Id);
                need(!string.IsNullOrEmpty(m.Name), m.Id + ": monster needs a name");
                need(m.Hitpoints > 0 && m.MaxHit > 0 && m.AttackSeconds > 0, m.Id + ": Hitpoints, MaxHit and AttackSeconds must be > 0");
                need(m.Drops.Count > 0, m.Id + ": monster drops nothing");
                need(m.ArmourTier >= ArmourTiers.None && m.ArmourTier <= ArmourTiers.Max, m.Id + ": ArmourTier is 0 (none) to " + ArmourTiers.Max);
                need(HasAchievement("kill_" + m.Id + "_100"), m.Id + ": no kill achievement");
                foreach (var d in m.Drops) CheckDrop(need, m.Id, d);
                need((AreaOf(m.Id) != null) != (DungeonOf(m.Id) != null), m.Id + ": monster is in one area or one dungeon (add it in ContentDb)");
                need(m.TaskKills == 0 || (AreaOf(m.Id) != null && m.TaskKills >= 10), m.Id + ": TaskKills is 10 or more, only for monsters in an area (dungeons have TaskRuns)");
                need(m.TaskKills > 0 || AreaOf(m.Id) == null || m.ArmourTier == ArmourTiers.None, m.Id + ": monster needs TaskKills (its Slayer task: about an hour of kills at its level)");
                need(CombatStyle.IsStyle(m.Weakness), m.Id + ": monster needs a Weakness (Melee, Archery or Sorcery)");
            }
        }

        /// <summary>Areas: every monster in one, in the monster list's order; each opens on kills in the one before.</summary>
        void ValidateAreas(Action<bool, string> need, Action<string, string> unique)
        {
            // ---- Areas: every monster in one, in the monster list's order; each opens on kills in the one before ----
            int next = 0;
            var placed = new HashSet<string>();
            for (int i = 0; i < AreaList.Count; i++)
            {
                var a = AreaList[i];
                unique("area", a.Id);
                need(!string.IsNullOrEmpty(a.Name) && !string.IsNullOrEmpty(a.Flavour), a.Id + ": area needs a name and flavour text");
                need(a.MonsterIds.Count > 0, a.Id + ": area has no monsters");
                need(i == 0 || a.Leagues > AreaList[i - 1].Leagues, a.Id + ": areas go further from town (Leagues) in order");
                need(WorldMap.InRange(a.MapTile) && WorldMap.Chartable(a.MapTile) && PoiAt(a.MapTile) == null, a.Id + ": area needs a land tile of its own on the world map (MapTile)");
                for (int j = 0; j < i; j++) need(AreaList[j].MapTile != a.MapTile, a.Id + ": shares its map tile with " + AreaList[j].Id);
                foreach (var id in a.MonsterIds)
                {
                    need(Monster(id) != null, a.Id + ": unknown monster " + id);
                    need(placed.Add(id), id + ": monster is in more than one area");
                    while (next < MonsterList.Count && DungeonOf(MonsterList[next].Id) != null) next++;
                    need(next < MonsterList.Count && MonsterList[next].Id == id, a.Id + ": list monsters in the same order as MonsterList (" + id + ")");
                    next++;
                }
                if (i == 0) need(a.UnlockArea == null, a.Id + ": the first area is always open");
                else
                {
                    var prev = AreaList[i - 1];
                    need(a.UnlockKills > 0 && a.UnlockArea == prev,
                        a.Id + ": opens on UnlockKills > 0 kills in " + prev.Id);
                }
            }
        }

        /// <summary>Dungeons: a place on the map opens each, its fights and boss are real monsters found nowhere else, both
        /// chests hold something and the tasks and Slayer's shop have what they need.</summary>
        void ValidateDungeons(Action<bool, string> need, Action<string, string> unique)
        {
            var pois = new HashSet<string>();
            var placed = new HashSet<string>();
            foreach (var d in DungeonList)
            {
                unique("dungeon", d.Id);
                need(Monster(d.Id) == null, d.Id + ": a dungeon can't share a monster's id (Slayer posters go by either)");
                need(!string.IsNullOrEmpty(d.Name) && !string.IsNullOrEmpty(d.Flavour), d.Id + ": dungeon needs a name and flavour text");
                need(Poi(d.PoiId) != null && pois.Add(d.PoiId), d.Id + ": dungeon needs a point of interest of its own to open it (PoiId)");
                need(d.ArmourTier >= 1 && d.ArmourTier <= ArmourTiers.Max, d.Id + ": dungeon ArmourTier is 1 to " + ArmourTiers.Max);
                need(d.Fights.Count > 0 && !d.Fights.Contains(d.BossId) && Monster(d.BossId) != null, d.Id + ": dungeon needs fights, and a boss that isn't one of them");
                need(d.BossSlayerLevel >= 1 && d.BossSlayerLevel <= XpTable.MaxLevel, d.Id + ": BossSlayerLevel is 1.." + XpTable.MaxLevel);
                need(d.TaskRuns > 0, d.Id + ": dungeon needs TaskRuns (its Slayer task: about an hour of runs)");
                foreach (var id in d.MonsterIds)
                {
                    need(Monster(id) != null, d.Id + ": unknown monster " + id);
                    need(AreaOf(id) == null && placed.Add(id), id + ": a dungeon's monster lives in that dungeon only");
                }
                need(d.Chest.Count > 0 && d.SmallChest.Count > 0, d.Id + ": both chests need drops (Chest, SmallChest)");
                foreach (var x in d.Chest) CheckDrop(need, d.Id + " chest", x);
                foreach (var x in d.SmallChest) CheckDrop(need, d.Id + " small chest", x);
            }
            foreach (var m in MonsterList) if (m.TaskKills > 0) need(SlayerReasons.Of(m.Id) != null, m.Id + ": needs reasons to be wanted (SlayerReasons)");
            foreach (var d in DungeonList) need(SlayerReasons.Of(d.Id) != null, d.Id + ": needs reasons to be wanted (SlayerReasons)");
            foreach (var x in SlayerReasons.All)
            {
                need(x.Key == SlayerReasons.Any || (Monster(x.Key) != null && Monster(x.Key).TaskKills > 0) || Dungeon(x.Key) != null, x.Key + ": has reasons to be wanted but no Slayer task");
                need(x.Value.Length >= 3, x.Key + ": needs 3 reasons to be wanted or more");
                foreach (var line in x.Value) need(line.Length > 0 && line.Length <= SlayerReasons.MaxLength, x.Key + ": a reason to be wanted is 1 to " + SlayerReasons.MaxLength + " letters (\"" + line + "\")");
            }
            var charm = Item(Slayer.Charm);
            need(charm != null && charm.Equip != null && charm.Equip.SlayerDamage > 0, "Slayer needs its charm (" + Slayer.Charm + ")");
            var outfit = Cosmetic(CosmeticDef.OutfitPrefix + Slayer.HunterOutfit);
            need(outfit != null && outfit.SlayerOnly && outfit.Cost == 0, "Slayer needs its outfit cosmetic, SlayerOnly and with no coin price (" + Slayer.HunterOutfit + ")");
            foreach (var c in CosmeticList) need(!c.SlayerOnly || c == outfit, c.Id + ": a SlayerOnly cosmetic needs an offer on the Slayer page (Game.Slayer.cs)");
        }

        /// <summary>Pets, shop upgrades, skill trees and achievements.</summary>
        void ValidateProgression(Action<bool, string> need, Action<string, string> unique)
        {
            // ---- Pets ----
            var petSkills = new HashSet<string>();
            foreach (var p in PetList)
            {
                unique("pet", p.Id);
                need(p.Id != null && p.Id.StartsWith("pet_", StringComparison.Ordinal), p.Id + ": pet ids start with pet_");
                need(!string.IsNullOrEmpty(p.Name) && !string.IsNullOrEmpty(p.Flavour), p.Id + ": pet needs a name and flavour text");
                need(p.AllCombat ? p.SkillId == null && ReaperHall.Offer(p.Id) != null : Skill(p.SkillId) != null, p.Id + (p.AllCombat ? ": an every-style pet comes from the Reaper's Hall and has no skill" : ": unknown skill " + p.SkillId));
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
                foreach (var m in u.Materials)
                    need(Item(m.ItemId) != null && m.Count > 0, u.Id + ": material " + m.ItemId + " must be a real item with a count > 0");
                if (u.Kind == UpgradeKind.Tool) need(u.Value > 0 && u.Value <= 1, u.Id + ": tool speed must be in (0, 1]");
                // Speed divides action and attack times: zero or less would make them zero or negative.
                if (u.Kind == UpgradeKind.Efficiency || u.Kind == UpgradeKind.Worker)
                    need(u.Value > 0, u.Id + ": " + u.Kind + " value per level must be > 0");
                if (u.Kind == UpgradeKind.Thrift) need(!u.Endless, u.Id + ": Thrift can't be endless (keep chance has a cap: GameRules.PreserveCap)");
                if ((u.Kind == UpgradeKind.Thrift || u.Kind == UpgradeKind.Surplus) && !u.Endless)
                    need(u.Value > 0 && u.Value * u.MaxLevel <= 0.5, u.Id + ": chance per level must be > 0 and at most 50% when maxed");
                if (u.Endless || u.Kind == UpgradeKind.Drill)
                {
                    need(u.Value > 0 && u.CostGrowth > 1, u.Id + ": an endless upgrade needs a value per level > 0 and a cost that grows");
                    var r0 = u.Requires == null ? null : Upgrade(u.Requires);
                    need(r0 != null && (u.RequiresMaxed || r0.MaxLevel == 1), u.Id + ": an endless upgrade opens after a line is finished (Requires a maxed upgrade)");
                }
                need(!u.RequiresMaxed || (u.Requires != null && !Upgrade(u.Requires).Endless), u.Id + ": RequiresMaxed needs a Requires with a cap");
                var req = u.Requires == null ? null : Upgrade(u.Requires);
                need(req == null || req.SkillId == u.SkillId, u.Id + ": requires " + u.Requires + " from another skill");
                // Walk the chain: a loop makes every upgrade in it impossible to buy.
                var seen = new HashSet<string> { u.Id };
                for (var r = req; r != null; r = r.Requires == null ? null : Upgrade(r.Requires))
                    if (!seen.Add(r.Id)) { need(false, u.Id + ": Requires chain loops back on itself"); break; }
            }

            // ---- Skill trees ----
            foreach (var t in TalentList)
            {
                unique("talent", t.Id);
                need(!string.IsNullOrEmpty(t.Name), t.Id + ": talent needs a name");
                need(Talents.HasTree(t.SkillId) && Skill(t.SkillId) != null, t.Id + ": talents belong to a combat style skill (Melee, Archery or Sorcery) or Hitpoints");
                need(t.Value > 0 && t.MaxRank >= 1, t.Id + ": talent needs a Value > 0 and MaxRank >= 1");
                var req = t.Requires == null ? null : Talent(t.Requires);
                need(t.Requires == null || req != null, t.Id + ": requires unknown talent " + t.Requires);
                // Three boxes per column, top to bottom: the top one is free, each below needs the one right above it.
                need(t.Row >= 0 && t.Row <= 2 && t.Col >= 0, t.Id + ": tree box must be in rows 0-2 and a column >= 0");
                need((t.Row == 0) == (t.Requires == null), t.Id + (t.Row == 0 ? ": a top-row talent requires nothing" : ": a talent below the top row requires the one above it"));
                if (req != null) need(req.Col == t.Col && req.Row == t.Row - 1, t.Id + ": must require the talent directly above it (row " + (t.Row - 1) + ", col " + t.Col + ")");
                if (req != null)
                {
                    need(req.SkillId == t.SkillId, t.Id + ": requires " + t.Requires + " from another tree");
                    need(t.RequiresRank >= 1 && t.RequiresRank <= req.MaxRank, t.Id + ": RequiresRank must be 1.." + req.MaxRank);
                    need(req.Row < t.Row, t.Id + ": must sit in a row below " + t.Requires);
                }
                var seen = new HashSet<string> { t.Id };
                for (var r = req; r != null; r = r.Requires == null ? null : Talent(r.Requires))
                    if (!seen.Add(r.Id)) { need(false, t.Id + ": Requires chain loops back on itself"); break; }
                foreach (var o in TalentsFor(t.SkillId))
                    need(o == t || o.Row != t.Row || o.Col != t.Col, t.Id + ": shares its tree box (row " + t.Row + ", col " + t.Col + ") with " + o.Id);
            }
            need(TalentsFor(SkillIds.Hitpoints).Count > 0, "hitpoints: needs its Survival tree (ContentDb.SkillTrees)");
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

            // ---- Abilities ----
            foreach (var ab in AbilityList)
            {
                unique("ability", ab.Id);
                need(!string.IsNullOrEmpty(ab.Name) && !string.IsNullOrEmpty(ab.Description), ab.Id + ": ability needs a name and a description");
                need(CombatStyle.IsStyle(ab.Style) && ab.Id.StartsWith(ab.Style + "_"), ab.Id + ": abilities belong to a combat style and take its prefix (melee_...)");
                need(ab.Proficiency >= 1 && ab.Proficiency <= XpTable.MaxLevel, ab.Id + ": unlock proficiency must be 1-" + XpTable.MaxLevel);
                need(ab.Cooldown > 0 && ab.Power > 0 && ab.Hits >= 1, ab.Id + ": ability needs a Cooldown > 0, Power > 0 and Hits >= 1");
                need((ab.Kind != AbilityKind.Bleed && ab.Kind != AbilityKind.BattleCry && ab.Kind != AbilityKind.Mark) || ab.Duration > 0,
                    ab.Id + ": bleed, battle cry and mark need a Duration > 0");
                need(ab.Kind != AbilityKind.Haste || ab.Power < 1, ab.Id + ": haste's Power is the share of the wait cut (under 1)");
                need(ab.Ammo >= 0 && (ab.Style != SkillIds.Melee || ab.Ammo == 0), ab.Id + ": Ammo can't be negative, and Melee uses none");
            }

            // ---- Achievements ----
            foreach (var a in AchievementList)
            {
                unique("achievement", a.Id);
                need(a.Target > 0 && a.Value != null, a.Id + ": achievement needs a Target > 0 and a Value");
                need(a.SkillId == null || Skill(a.SkillId) != null, a.Id + ": unknown skill " + a.SkillId);
                need(Array.IndexOf(AchievementBoard.Categories, a.Category) >= 0, a.Id + ": no tab for achievement category " + a.Category);
                need(a.Ladder == null || !string.IsNullOrEmpty(a.Mark) && a.Ladder.Category == a.Category, a.Id + ": a banner's step needs a Mark and the banner's category");
            }
            foreach (var l in AchievementLadders)
            {
                need(l.Steps.Count > 0, l.Id + ": banner without steps");
                for (int i = 1; i < l.Steps.Count; i++)
                    need(l.Steps[i].Target > l.Steps[i - 1].Target, l.Steps[i].Id + ": a banner's steps go from easiest to hardest");
            }
        }

        /// <summary>Cosmetics, spells, arrows, wish orbs, stealth, devotion and the combat skills and items every game needs.</summary>
        void ValidateCombatGear(Action<bool, string> need, Action<string, string> unique)
        {
            // ---- Cosmetics ----
            foreach (var c in CosmeticList)
            {
                unique("cosmetic", c.Id);
                need(!string.IsNullOrEmpty(c.Name), c.Id + ": cosmetic needs a name");
                string prefix = CosmeticPrefix(c.Slot);
                need(c.Id != null && c.Id.StartsWith(prefix, StringComparison.Ordinal), c.Id + ": " + c.Slot + " ids start with " + prefix + " (it's the USS class)");
                if (c.IsDefault && c.Cost != 0) need(false, c.Id + ": a default cosmetic is free");
                if (c.Cost < 0) need(false, c.Id + ": negative cost");
            }
            foreach (CosmeticSlot slot in System.Enum.GetValues(typeof(CosmeticSlot)))
            {
                int defaults = 0;
                foreach (var c in CosmeticList) if (c.Slot == slot && c.IsDefault) defaults++;
                if (defaults != 1) need(false, "cosmetic slot " + slot + " needs exactly one default (has " + defaults + ")");
            }

            // An outfit or weapon is worn only through its cosmetic, so each needs one, and the first is the default. Not the
            // mastery outfits and their tools: level 99 unlocks those (MasteryOutfits).
            foreach (var o in CharacterLooks.Outfits)
            {
                if (o.IsMastery) continue;
                var c = Cosmetic(CosmeticDef.OutfitPrefix + o.Id);
                need(c != null && c.Slot == CosmeticSlot.Outfit && c.IsDefault == (o == CharacterLooks.Outfits[0]), "outfit " + o.Id + " needs its cosmetic (ContentDb.Shop.cs)");
            }
            need(!CharacterLooks.Outfits[0].Robed, "the first outfit's trousers go under every robe, so it can't be one");
            foreach (var w in CharacterLooks.Weapons)
            {
                if (w.Id == CharacterLooks.ToolWeapon) continue;
                var c = Cosmetic(CosmeticDef.WeaponPrefix + w.Id);
                need(c != null && c.Slot == CosmeticSlot.Weapon && c.IsDefault == (w == CharacterLooks.Weapons[0]), "look weapon " + w.Id + " needs its cosmetic (ContentDb.Shop.cs)");
            }
            foreach (var c in CosmeticList)
                need(!CosmeticDef.IsLook(c.Slot) || (c.Slot == CosmeticSlot.Outfit ? CharacterLooks.FindOutfit(c.LookId) != null : CharacterLooks.FindWeapon(c.LookId) != null),
                    c.Id + ": no such outfit or weapon in CharacterLooks");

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

            // ---- Arrows ----
            int prevArrow = 0;
            foreach (var it in ItemList)
                need(it.Arrow == null || ArrowList.Contains(it), it.Id + ": an arrow must be in ArrowList");
            foreach (var it in ArrowList)
            {
                var a = it.Arrow;
                need(a != null && Item(it.Id) == it, it.Id + ": ArrowList holds an item without Arrow stats");
                if (a == null) continue;
                need(it.Equip == null && it.Heal == 0 && it.Totem == null, it.Id + ": an arrow is ammo, not gear, food or a totem");
                need(a.Level >= 1 && a.Level <= XpTable.MaxLevel && a.Level >= prevArrow, it.Id + ": arrow Level must be 1.." + XpTable.MaxLevel + ", in order");
                need(a.MaxHit > 0 && a.Accuracy >= 0, it.Id + ": arrow MaxHit must be > 0 and Accuracy >= 0");
                need(a.Bleed >= 0 && a.Bleed <= 0.25, it.Id + ": arrow Bleed must be 0 to 25%");
                prevArrow = a.Level;
            }
            need(WishOrbList.Count == 7, "there are seven wish orbs");
            foreach (var o in WishOrbList)
                need(o.Unique && o.Category == ItemCategory.Misc && o.Equip == null && o.Heal == 0 && o.Contents == null && Item(o.Id) == o,
                    o.Id + ": a wish orb is a Unique Misc item (not food, gear or searchable)");
            foreach (var it in ItemList)
            {
                bool tier0 = it.Equip != null && it.Equip.NoAmmo;
                need(!it.Unique || WishOrbList.Contains(it) || StealthItemList.Contains(it) || GodOfRelic(it.Id) != null || tier0 || it.RibbonOf != null, it.Id + ": only wish orbs, stealth items, relics, ribbons and tier 0 weapons are Unique (Game.GainItem caps them at one)");
                if (tier0) need(it.Unique && it.Equip.Slot == EquipSlot.Weapon && it.Equip.Level == 1, it.Id + ": a NoAmmo weapon is a tier 0 starter: a Unique level 1 weapon (a monster drop, not crafted)");
                need(it.Stealth == 0 || StealthItemList.Contains(it), it.Id + ": an item with Stealth goes in StealthItemList");
            }
            ValidateStealth(need);
            ValidateArmourSets(need);
            ValidateDevotion(need);
            ValidateHome(need);
            need(ArrowList.Count > 0 && ArrowList[0].Arrow != null && ArrowList[0].Arrow.Level == 1, "Archery needs a level 1 arrow");
            need(SpellList.Count > 0 && SpellList[0].Level == 1, "Sorcery needs a level 1 spell");

            foreach (var id in new[] { SkillIds.Melee, SkillIds.Ranged, SkillIds.Magic, SkillIds.Hitpoints, SkillIds.Slayer })
                need(Skill(id) != null && Skill(id).Kind == SkillKind.Combat, "missing required skill " + id);
            need(Item(ItemIds.Coins) != null, "missing required item " + ItemIds.Coins);
        }

        void ValidateQuests(Action<bool, string> need, Action<string, string> unique)
        {
            var questing = Skill(SkillIds.Questing);
            need(questing != null && questing.Kind == SkillKind.Quest, "missing required skill " + SkillIds.Questing + " (SkillKind.Quest)");
            foreach (var n in NpcList)
            {
                unique("npc", n.Id);
                need(!string.IsNullOrEmpty(n.Name), n.Id + ": NPC needs a name");
                need(n.Id != DialogueLine.Player, n.Id + ": \"" + DialogueLine.Player + "\" is the player, not an NPC id");
            }
            foreach (var m in QuestBossList)
            {
                unique("monster", m.Id);
                need(!MonsterList.Contains(m), m.Id + ": a quest boss is added with AddQuestBoss only");
                need(!string.IsNullOrEmpty(m.Name) && m.Hitpoints > 0 && m.MaxHit > 0 && m.AttackSeconds > 0, m.Id + ": boss needs a name, Hitpoints, MaxHit and AttackSeconds > 0");
                foreach (var d in m.Drops) CheckDrop(need, m.Id, d);
                need(AreaOf(m.Id) != null, m.Id + ": a quest boss needs an area (its fight scene backdrop)");
                int uses = 0;
                foreach (var q in QuestList) foreach (var st in q.Steps) if (st.Boss == m) uses++;
                need(uses == 1, m.Id + ": a quest boss belongs to exactly one quest Boss step");
            }
            var seenQuests = new HashSet<string>();
            int questProficiency = 0;
            foreach (var q in QuestList)
            {
                unique("quest", q.Id);
                need(!string.IsNullOrEmpty(q.Name) && !string.IsNullOrEmpty(q.Summary), q.Id + ": quest needs a name and a summary");
                need(Npc(q.Giver) != null, q.Id + ": quest giver must be an NPC (ContentDb.Npc)");
                need(Area(q.AreaId) != null, q.Id + ": quest needs an area (where it happens)");
                need(q.Steps.Count > 0, q.Id + ": quest has no steps");
                need(q.Xp > 0, q.Id + ": quest needs Questing XP for finishing");
                need(q.Proficiency > 0, q.Id + ": quest needs Proficiency (percent of Questing it gives, by its length and requirements)");
                questProficiency += q.Proficiency;
                need(questProficiency <= 100, q.Id + ": the quests' Proficiency adds up to more than 100%");
                foreach (var r in q.Requires)
                {
                    if (r.Kind == RequirementKind.Skill) need(Skill(r.Id) != null && r.Level >= 1 && r.Level <= XpTable.MaxLevel, q.Id + ": bad skill requirement " + r.Id);
                    if (r.Kind == RequirementKind.CombatLevel) need(r.Level >= 1 && r.Level <= XpTable.MaxLevel, q.Id + ": bad combat level requirement");
                    if (r.Kind == RequirementKind.Area) need(Area(r.Id) != null, q.Id + ": unknown area " + r.Id);
                    // Only quests listed before it: no loops, and the journal reads in order.
                    if (r.Kind == RequirementKind.Quest) need(seenQuests.Contains(r.Id), q.Id + ": requires quest " + r.Id + ", which must be listed before it");
                }
                seenQuests.Add(q.Id);
                CheckReward(need, q.Id, q.Reward);
                var stepIds = new HashSet<string>();
                int choices = 0;
                foreach (var st in q.Steps)
                {
                    string at = q.Id + "/" + st.Id;
                    need(!string.IsNullOrEmpty(st.Id) && stepIds.Add(st.Id), at + ": step ids are unique within a quest");
                    need(!string.IsNullOrEmpty(st.Objective), at + ": step needs an Objective");
                    need(st.Xp > 0, at + ": step needs Questing XP");
                    foreach (var l in st.Lines)
                        need(l.Speaker == DialogueLine.Player || Npc(l.Speaker) != null, at + ": unknown speaker " + l.Speaker);
                    foreach (var l in st.Lines) need(l.IfChoice == null || Quests.Choice(q, l.IfChoice) != null, at + ": line for unknown choice " + l.IfChoice);
                    need((st.Node != null) == (st.Kind == QuestStepKind.Node), at + ": only Node steps have a Node");
                    need((st.Boss != null) == (st.Kind == QuestStepKind.Boss), at + ": only Boss steps have a Boss");
                    need((st.Items.Count > 0) == (st.Kind == QuestStepKind.Bring), at + ": only Bring steps (and every one) list Items");
                    need((st.Choices.Count > 0) == (st.Kind == QuestStepKind.Choice), at + ": only Choice steps have Choices");
                    switch (st.Kind)
                    {
                        case QuestStepKind.Talk:
                            need(st.Lines.Count > 0 && !string.IsNullOrEmpty(st.Button), at + ": a Talk step needs lines and a Button");
                            break;
                        case QuestStepKind.Node:
                            need(st.Count > 0, at + ": a Node step needs a Count > 0");
                            var sk = st.Node == null ? null : Skill(st.Node.SkillId);
                            need(sk != null && sk.QuestNodes.Contains(st.Node) && st.Node.QuestId == q.Id,
                                at + ": the node must be added with SkillDef.AddQuestNode and have QuestId = " + q.Id);
                            break;
                        case QuestStepKind.Bring:
                            foreach (var i in st.Items) need(Item(i.ItemId) != null && i.Count > 0, at + ": bad item " + i.ItemId);
                            break;
                        case QuestStepKind.Boss:
                            need(st.Boss != null && IsQuestBoss(st.Boss), at + ": the boss must be added with AddQuestBoss");
                            break;
                        case QuestStepKind.Choice:
                            choices++;
                            need(st.Choices.Count >= 2, at + ": a choice needs at least two answers");
                            var ids = new HashSet<string>();
                            foreach (var ch in st.Choices)
                            {
                                need(!string.IsNullOrEmpty(ch.Id) && ids.Add(ch.Id) && !string.IsNullOrEmpty(ch.Label) && !string.IsNullOrEmpty(ch.Journal),
                                    at + ": each answer needs a unique Id, a Label and a Journal line");
                                CheckReward(need, at + "/" + ch.Id, ch.Reward);
                            }
                            break;
                    }
                }
                need(choices <= 1, q.Id + ": one Choice step per quest (QuestProgress keeps one choice)");
                need(HasAchievement("quest_" + q.Id), q.Id + ": no quest achievement (add quests before Achievements.AddDefaults)");
            }
        }

        void CheckReward(Action<bool, string> need, string owner, QuestReward r)
        {
            need(r.Coins >= 0, owner + ": negative coins");
            foreach (var i in r.Items) need(Item(i.ItemId) != null && i.Count > 0, owner + ": bad reward item " + i.ItemId);
            if (r.SpeedSkillId != null) need(Skill(r.SpeedSkillId) != null && r.Speed > 0 && r.Speed <= 0.25, owner + ": speed reward needs a skill and 0 < Speed <= 25%");
            if (r.NodeId != null)
            {
                var n = Node(r.NodeSkillId, r.NodeId);
                need(n != null && n.QuestId == null && n.RequiresQuest != null, owner + ": reward node must be a normal node with RequiresQuest set");
            }
        }

        void CheckDrop(Action<bool, string> need, string owner, Drop d)
        {
            need(Item(d.ItemId) != null, owner + ": unknown item " + d.ItemId);
            if (d.OneOf != null)
            {
                need(d.OneOf.Length > 0 && d.OneOf[0] == d.ItemId, owner + ": a OneOf drop's ItemId is its first item (use Drop.Random)");
                foreach (var id in d.OneOf) need(Item(id) != null, owner + ": unknown item " + id);
            }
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
            need(s.Ranks.Count == Ranks.Names.Length, s.Id + ": every gathering and processing skill has a career of three ranks (ContentDb.Career)");
            for (int i = 0; i < s.Ranks.Count; i++)
            {
                var r = s.Ranks[i];
                need(!string.IsNullOrEmpty(r.Name), s.Id + " rank " + i + ": needs a Name");
                for (int j = 0; j < i; j++) need(s.Ranks[j].Name != r.Name, s.Id + " rank " + i + ": rank names must differ (" + r.Name + ")");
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
                case CosmeticSlot.Outfit: return CosmeticDef.OutfitPrefix;
                case CosmeticSlot.Weapon: return CosmeticDef.WeaponPrefix;
                default: return "cursor_";
            }
        }

        static bool IsHexColor(string c)
        {
            if (c == null || c.Length != 7 || c[0] != '#') return false;
            for (int i = 1; i < 7; i++) if (Uri.IsHexDigit(c[i]) == false) return false;
            return true;
        }

        /// <summary>Thieving (Stealth.cs): stealth gear is unique Equipment dropped by a Thieving job, worn in the Thieving
        /// gear set (a pocket item in a pocket), with at least one piece for every gear slot; every mark has a perception,
        /// and at Thieving 99 with proficiency 99 and the best stealth gear it never fails.</summary>
        /// <summary>A set of armour: a helmet, body and legs that match, and a bonus for wearing all three.</summary>
        void ValidateArmourSets(Action<bool, string> need)
        {
            foreach (var set in ArmourSetList)
            {
                need(!string.IsNullOrEmpty(set.Id) && !string.IsNullOrEmpty(set.Name) && set.Pieces != null && set.Pieces.Length == ArmourTiers.Slots.Length, "armour set " + set.Id + ": a name and a helmet, body and legs");
                need(set.Effect != GearEffect.None && set.EffectValue > 0 && set.EffectValue <= GearEffects.Cap(set.Effect), "armour set " + set.Id + ": a bonus within GearEffects.Cap");
                if (set.Pieces == null || set.Pieces.Length != ArmourTiers.Slots.Length) continue;
                var head = Item(set.Pieces[0]);
                for (int i = 0; i < set.Pieces.Length; i++)
                {
                    var it = Item(set.Pieces[i]);
                    need(it != null && it.Equip != null && it.Equip.Set == set && it.Equip.Slot == ArmourTiers.Slots[i] && it.Equip.Covers == null, "armour set " + set.Id + ": " + set.Pieces[i] + " is its " + ArmourTiers.Slots[i] + " piece");
                    need(it != null && it.Equip != null && head != null && head.Equip != null && CombatStyle.IsStyle(it.Equip.SkillId) && it.Equip.SkillId == head.Equip.SkillId
                        && it.Equip.Level == head.Equip.Level && it.Equip.ArmourTier == head.Equip.ArmourTier, "armour set " + set.Id + ": one style, level and tier for all three");
                }
                need(set.Effect != GearEffect.Thrift || head != null && head.Equip != null && head.Equip.SkillId == SkillIds.Magic, "armour set " + set.Id + ": only Sorcery's casts use glyphs");
            }
            foreach (var it in ItemList)
                need(it.Equip == null || it.Equip.Set == null || ArmourSetList.Contains(it.Equip.Set) && Array.IndexOf(it.Equip.Set.Pieces, it.Id) >= 0, it.Id + ": its armour set is in ArmourSetList and lists it");
        }

        void ValidateStealth(Action<bool, string> need)
        {
            int all = Stealth.MaxFromItems(this);
            var slots = new HashSet<EquipSlot>();
            foreach (var it in StealthItemList)
            {
                var e = it.Equip;
                need(it.Stealth > 0 && it.Unique && it.Category == ItemCategory.Equipment && e != null && Gear.Score(e) == 0 && e.Covers == null
                    && e.Slot != EquipSlot.Pocket2 && e.SkillId == Stealth.SkillId && e.Level >= 1 && e.Level <= XpTable.MaxLevel
                    && it.Heal == 0 && it.Stature == 0 && it.Contents == null && it.Outfit == null && it.Glove == null && it.Jewel == null && Item(it.Id) == it,
                    it.Id + ": stealth gear is Unique Equipment with Stealth > 0, no combat bonus, one slot (pockets: Pocket) and a Thieving level");
                if (e != null) slots.Add(e.Slot);
                bool dropped = false;
                foreach (var s in SkillList) foreach (var n in s.Nodes) if (n.Theft != null) foreach (var d in n.Outputs) if (d.ItemId == it.Id) dropped = true;
                need(dropped, it.Id + ": stealth gear must be dropped by a Thieving job");
            }
            foreach (var sl in Gear.Slots)
                need(sl == EquipSlot.Pocket2 || slots.Contains(sl), "stealth gear: every gear slot needs at least one piece (none for " + sl + ")");
            foreach (var s in SkillList)
                foreach (var n in s.Nodes)
                {
                    if (n.Theft == null || n.Theft.Unguarded) continue;
                    need(n.Theft.Perception > 0, n.Id + ": a Thieving mark needs a Perception (Stealth.PerceptionFor)");
                    need(XpTable.MaxLevel + XpTable.MaxLevel + all >= n.Theft.Perception,
                        n.Id + ": perception " + n.Theft.Perception + " is out of reach (level 99 + proficiency 99 + every stealth item = " + (2 * XpTable.MaxLevel + all) + ")");
                }
        }

        /// <summary>Devotion (Devotion.cs): gods in level order, each with a blessing, offerings that have a source and
        /// a Unique relic; pyres in the Devotion skill only, burning a log.</summary>
        void ValidateDevotion(Action<bool, string> need)
        {
            int prev = 0;
            var relics = new HashSet<string>();
            foreach (var g in GodList)
            {
                need(!string.IsNullOrEmpty(g.Name) && !string.IsNullOrEmpty(g.Title) && !string.IsNullOrEmpty(g.Domain), g.Id + ": a god needs a name, title and domain");
                need(g.Level >= 1 && g.Level <= XpTable.MaxLevel && g.Level >= prev, g.Id + ": god Level must be 1.." + XpTable.MaxLevel + ", in order");
                prev = g.Level;
                need(g.Value > 0 && g.Value <= 0.5, g.Id + ": blessing Value must be in (0, 50%]");
                bool perSkill = g.Blessing == BlessingKind.Yield || g.Blessing == BlessingKind.Speed;
                need(perSkill == (g.Skills.Count > 0), g.Id + ": Yield and Speed blessings name their skills; the others name none");
                if (g.SecondaryKind != null)
                {
                    var k = g.SecondaryKind.Value;
                    need(k != g.Blessing && k != BlessingKind.Yield && k != BlessingKind.Speed,
                        g.Id + ": a second blessing differs from the first and isn't per skill (not Yield or Speed)");
                    need(g.SecondaryValue > 0 && g.SecondaryValue <= 0.5, g.Id + ": SecondaryValue must be in (0, 50%]");
                }
                foreach (var id in g.Skills) need(Skill(id) != null, g.Id + ": unknown skill " + id);
                need(g.Offerings.Count > 0, g.Id + ": a god needs at least one offering");
                double prevFavor = 0;
                foreach (var o in g.Offerings)
                {
                    need(Item(o.ItemId) != null, g.Id + ": unknown offering " + o.ItemId);
                    need(o.Favor > 0 && o.Favor >= prevFavor, g.Id + ": offering " + o.ItemId + " needs Favor > 0, worst first");
                    need(Item(o.ItemId) == null || Completion.Sources(this, o.ItemId).Count > 0, g.Id + ": nothing gives offering " + o.ItemId);
                    prevFavor = o.Favor;
                }
                var relic = Item(g.RelicId);
                need(relic != null && relic.Unique && relic.Category == ItemCategory.Misc && relic.Equip == null && relic.Heal == 0 && relic.Contents == null,
                    g.Id + ": the relic must be a Unique Misc item (not food, gear or searchable)");
                need(relics.Add(g.RelicId ?? ""), g.Id + ": every god has their own relic");
            }
            foreach (var s in SkillList)
                foreach (var n in s.Nodes)
                {
                    if (n.Pyre == null) continue;
                    need(s.Id == Devotion.SkillId, n.Id + ": pyres belong to Devotion");
                    need(n.Pyre.Scale > 0, n.Id + ": a pyre's favor Scale must be > 0");
                    need(n.Inputs.Count == 1 && n.Materials.Count == 0, n.Id + ": a pyre burns one log (the offering is added by Game.Inputs)");
                }
            var dev = Skill(Devotion.SkillId);
            if (dev != null)
                foreach (var n in dev.Nodes)
                {
                    var made = n.Outputs.Count > 0 ? Item(n.Outputs[0].ItemId) : null;
                    need(n.Pyre != null || n.QuestId != null || (made != null && made.Incense != null && n.Group == "Incense"),
                        n.Id + ": Devotion nodes are pyres or Incense recipes");
                }
            // The Altar: every Husbandry animal can be dedicated, and only animals.
            var stock = new HashSet<string>();
            foreach (var s in SkillList) foreach (var n in s.Nodes) if (n.Animal && n.Stock != null) stock.Add(n.Stock);
            foreach (var it in ItemList)
            {
                if (stock.Contains(it.Id)) need(it.Dedication != null, it.Id + ": a Husbandry animal needs a Dedication (ContentDb.AltarDedications)");
                if (it.Dedication == null) continue;
                need(stock.Contains(it.Id), it.Id + ": only Husbandry animals can be dedicated");
                need(it.Dedication.Favor > 0 && it.Dedication.Favor <= Devotion.MaxFavor && it.Dedication.RiteHours > 0
                    && it.Dedication.RiteHours * 3600 <= Devotion.RiteMaxSeconds, it.Id + ": dedication favor and Rite hours out of range");
            }
            // Cooking's Butchery: every plain animal has one butcher recipe (Butchery.cs), and only Cooking butchers.
            var butchered = new Dictionary<string, NodeDef>();
            foreach (var s in SkillList)
                foreach (var n in s.Nodes)
                {
                    if (n.Butchers == null) continue;
                    need(s.Id == "cooking" && n.Group == "Butchery", n.Id + ": butchering is a Cooking recipe in the Butchery group");
                    need(!butchered.ContainsKey(n.Butchers), n.Id + ": a second butcher recipe for " + n.Butchers);
                    butchered[n.Butchers] = n;
                    var animal = Node("husbandry", n.Butchers);
                    need(animal != null && animal.Animal && animal.RareOf == null, n.Id + ": Butchers must name a plain Husbandry animal");
                    if (animal == null) continue;
                    need(n.Materials.Count == (animal.Rare != null ? 2 : 1) && n.Materials[0].ItemId == animal.Stock && n.Materials[0].Yield == 1
                        && (animal.Rare == null || (n.Materials[1].ItemId == animal.Rare && n.Materials[1].Yield == 2)),
                        n.Id + ": its materials are the animal (x1) and its rare variant (x2)");
                    need(!n.Burns && Item(n.Outputs[0].ItemId) != null && Item(n.Outputs[0].ItemId).Heal == 0, n.Id + ": butchering gives raw meat first and never burns");
                }
            foreach (var s in SkillList)
                foreach (var n in s.Nodes)
                    if (n.Animal && n.RareOf == null) need(butchered.ContainsKey(n.Id), n.Id + ": a Husbandry animal needs a butcher recipe (ContentDb.MeatRows)");
            foreach (var it in ItemList)
            {
                if (it.Incense == null) continue;
                var d = it.Incense;
                need(it.Category == ItemCategory.Misc && it.Equip == null && it.Heal == 0 && it.Potion == null, it.Id + ": incense is a plain Misc item");
                need(d.Actions > 0, it.Id + ": incense needs Actions > 0");
                need(d.Favor >= 0 && d.Spare >= 0 && d.Spare < 1 && d.Speed >= 0 && d.Relic >= 0 && d.Share >= 0 && d.Share <= 0.5, it.Id + ": incense effects out of range");
                need(d.Favor + d.Spare + d.Speed + d.Relic + d.Share > 0, it.Id + ": incense needs at least one effect");
                bool byDevotion = false;
                if (dev != null) foreach (var n in dev.Nodes) foreach (var o in n.Outputs) if (o.ItemId == it.Id) byDevotion = true;
                need(byDevotion, it.Id + ": incense is made by a Devotion recipe");
            }
        }
    }
}
