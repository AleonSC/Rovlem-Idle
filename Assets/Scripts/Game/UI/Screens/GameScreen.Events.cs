using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;
using UnityEngine;

namespace Lemrov.Unity.UI
{
    // ---------------- Events -> toasts ----------------
    public sealed partial class GameScreen : Panel
    {
        /// <summary>Skills whose level-up unlocked a node the player hasn't looked at yet: their nav entry shows a dot.</summary>
        readonly HashSet<string> freshUnlocks = new HashSet<string>();

        void OnLevelUp(string skillId, int level)
        {
            if (game.IsSimulating) return;
            Panel open;
            bool looking = panels.TryGetValue(skillId, out open) && open == shown;
            if (!looking && UnlocksNode(skillId, level)) freshUnlocks.Add(skillId);
            var skill = game.Content.Skill(skillId);
            if (Settings.LevelToasts) toasts.ShowLevelUp(skill.Name, Art.Skill(skillId), Theme.Skill(skillId), level,
                (float)XpTable.ProgressToNext(game.State.Skill(skillId).Xp));
            if (Talents.HasTree(skillId) && Talents.PointsEarned(level) > Talents.PointsEarned(level - 1))
                toasts.Show("New " + skill.Name + " skill point: open " + skill.Name + " in the skill bar", "toast-info", null, Art.Skill(skillId));
        }

        /// <summary>This level opened one of the skill's nodes (its level requirement met, and no rank still in the way).</summary>
        bool UnlocksNode(string skillId, int level)
        {
            var skill = game.Content.Skill(skillId);
            if (skill == null) return false;
            foreach (var n in skill.Nodes) if (n.LevelRequired == level && !game.NodeLocked(n)) return true;
            return false;
        }

        /// <summary>A skill's gear set went on (starting an action): only worth a toast when pieces were missing.</summary>
        void OnGearSetWorn(string key, List<string> missing)
        {
            if (game.IsSimulating || missing.Count == 0) return;
            toasts.Show(GearSets.Name(game.Content, key) + " gear: " + GearWindow.MissingText(game, missing), "toast-danger", null, Art.Skill("gear"));
        }

        /// <summary>A milestone shows once: as a banner over the skill's scene when you're looking at it, else as a toast.</summary>
        void OnProficiencyLevelUp(string skillId, string nodeId, int level)
        {
            if (game.IsSimulating || !Settings.ProficiencyToasts || !Proficiency.WorthAnnouncing(level)) return;
            var page = shown as SkillPanel;
            Panel open;
            bool looking = page != null && panels.TryGetValue(skillId, out open) && open == shown;
            if (looking && System.Array.IndexOf(Proficiency.Milestones, level) >= 0 && page.ShowMilestone(nodeId, level)) return;
            var node = game.Content.Node(skillId, nodeId);
            toasts.Show((node != null ? node.Name : nodeId) + " proficiency " + level, "toast-proficiency", Theme.Skill(skillId));
        }

        /// <summary>A combat style's proficiency: a toast for each ability it unlocks and each rotation slot it opens.</summary>
        void OnStyleProficiencyLevelUp(string style, int level, System.Collections.Generic.List<AbilityDef> unlocked)
        {
            if (game.IsSimulating) return;
            var sk = game.Content.Skill(style);
            string name = sk != null ? sk.Name : style;
            foreach (var a in unlocked)
                toasts.Show("New ability: " + a.Name + ". Switch it on in your " + name + " page.", "toast-proficiency", Theme.Skill(style), Art.Ability(a.Id));
            if (Abilities.Slots(level) > Abilities.Slots(level - 1))
                toasts.Show(name + " proficiency " + level + ": a new rotation slot", "toast-proficiency", Theme.Skill(style));
        }

        void OnActionChanged(string stopReason)
        {
            if (game.IsSimulating || stopReason == null) return;
            toasts.Show(stopReason, "toast-danger");
        }

        void OnReaperCame(ReaperVisit visit)
        {
            if (game.IsSimulating) return;
            if (visit == ReaperVisit.Warded)
            {
                toasts.Show("The Reaper came, saw your Soul Ward, and took nothing.", "toast-info", null, Art.Character("reaper"), 8f);
                return;
            }
            if (visit != ReaperVisit.Mark) return; // he waits: Refresh opens his popup
            toasts.Show(ReaperUi.EmptyPocketsLine + " " + ReaperUi.MarkText(), "toast-danger", null, Art.Character("reaper"), 8f);
        }

        /// <summary>Once he waits, open his popup by itself: after the welcome-back report and the keep doors.</summary>
        void RefreshReaper()
        {
            if (!Reaper.Awaits(game.State)) { reaperOpened = false; return; }
            if (reaperOpened || runner.PendingOfflineReport != null || Transitions.Busy) return;
            reaperOpened = true;
            ReaperUi.Open(Root, game, toasts);
        }

        /// <summary>New mastery outfits (level 99 in a skill), told once: after the welcome-back report, the Reaper and any
        /// open window. Goes by the state, not the level-up event, so offline levels count too.</summary>
        void RefreshMastery()
        {
            if (!masteryDue || GuideBlocked()) return;
            masteryDue = false;
            MasteryUnlock.Open(Root, game);
        }

        void OnOvertimeEnded(string skillId)
        {
            if (game.IsSimulating) return;
            toasts.Show(game.Content.Skill(skillId).Name + " overtime is over. Book more on its panel", "toast-info", null, Art.Skill(skillId));
        }

        /// <summary>An animal got unhappy while all of them were fine (Game.UnhappyText).</summary>
        void OnAnimalsUnhappy(string text)
        {
            if (game.IsSimulating) return; // the welcome-back window has a line for it
            toasts.Show(text + ". Unhappy animals give less", "toast-info", null, Art.Skill(game.PenSkill.Id), 6f);
        }

        void OnTempWorkerEnded(string skillId)
        {
            if (game.IsSimulating) return;
            toasts.Show(game.Content.Skill(skillId).Name + " temp worker's time is up. Book more on its panel", "toast-info", null, Art.Skill(skillId));
        }

        void OnPetFound(PetDef pet)
        {
            if (game.IsSimulating) return; // the welcome-back window announces offline pets
            var tex = Art.Load("Pets", pet.Id);
            if (Settings.RareMoments)
            {
                var skill = game.Content.Skill(pet.SkillId);
                string sn = skill != null ? skill.Name : pet.SkillId;
                rareFindFx.Play(new RareFindFx.Find { Icon = tex, Heading = "NEW PET!", Name = pet.Name, Pet = true, Tone = "rare-pet",
                    Sub = sn + " pet  ·  +" + Format.Percent(pet.XpBonus) + " " + sn + " xp" });
                return;
            }
            LootFlight.Fly(tex, content, true);
            toasts.Show("New pet! " + pet.Name + " joined you", "toast-pet", null, tex, 8f);
        }

        /// <summary>The Abandoned Shack (Shack.cs): exploring it teaches Construction (the rare-find moment); each repair a toast.</summary>
        void OnShack(ActionCompletedInfo info)
        {
            if (game.IsSimulating) return; // the welcome-back window covers time away
            var icon = Art.Skill(Home.SkillId);
            if (info.PoiExplored && info.Poi != null && info.Poi.Id == Shack.PoiId)
            {
                const string sub = "The Abandoned Shack is yours  ·  open Home to fix it up";
                if (Settings.RareMoments) rareFindFx.Play(new RareFindFx.Find { Icon = icon, Heading = "NEW SKILL!", Name = "Construction", Tone = "rare-orb", Sub = sub });
                else toasts.Show("New skill: Construction! " + sub, "toast-accent", null, icon, 8f);
            }
            if (!info.Repaired) return;
            var node = game.Content.Node(Home.SkillId, info.NodeId);
            string name = node != null ? node.Name : info.NodeId;
            if (Shack.Repaired(game.State))
                toasts.Show(name + ": the shack is fixed up. It's your Hall now: furnish it from Home", "toast-accent", null, Art.Skill("home"), 8f);
            else toasts.Show(name + ": done (" + game.State.ShackRepairs + "/" + Shack.RepairCount + " repairs)", "toast-info", null, icon);
        }

        /// <summary>Charting a tile turned up a hidden node of another skill (NodeDef.HiddenTile): the rare-find moment, and that
        /// skill marked as having something new.</summary>
        void OnNodeFound(ActionCompletedInfo info)
        {
            if (info.FoundNode == null || game.IsSimulating) return; // the welcome-back window covers time away
            var node = info.FoundNode;
            freshUnlocks.Add(node.SkillId);
            string sub = "A new place for " + game.Content.Skill(node.SkillId).Name + "  ·  level " + node.LevelRequired;
            if (Settings.RareMoments) rareFindFx.Play(new RareFindFx.Find { Icon = Art.Node(node), Heading = "HIDDEN PLACE FOUND!", Name = node.Name, Tone = "rare-orb", Sub = sub });
            else toasts.Show("You found the " + node.Name + "! " + sub, "toast-accent", null, Art.Node(node), 8f);
        }

        /// <summary>A dungeon's place explored on the map: it opens under Combat.</summary>
        void OnDungeonFound(ActionCompletedInfo info)
        {
            var d = info.PoiExplored && info.Poi != null && !game.IsSimulating ? game.Content.DungeonAt(info.Poi.Id) : null;
            if (d != null) toasts.Show("New dungeon: the " + d.Name + " is open under Combat, Dungeons", "toast-accent", null, Art.Skill("dungeon"), 8f);
        }

        /// <summary>Sailing charted water that reaches land across the sea: the fog lifts off it (Cartography.Landfall).</summary>
        void OnLandfall(ActionCompletedInfo info)
        {
            if (info.Landfall == Cartography.NoTile || game.IsSimulating) return;
            var node = Cartography.NodeFor(game.Content, WorldMap.At(info.Landfall));
            string dir = Direction(info.SurveyedTile, info.Landfall);
            toasts.Show("Landfall! Land sighted to the " + dir + (node != null ? ": " + node.Name : "") + ". Cartography can survey it now",
                "toast-accent", null, Art.Skill(Cartography.SeaSkillId), 8f);
        }

        /// <summary>A try at the ice wall or the firmament (WorldEdge): the first one's item, and what you said, unless
        /// the map is on screen to show it in its bubble (MapScene.Edge.cs).</summary>
        void OnEdgeTry(ActionCompletedInfo info)
        {
            if (game.IsSimulating || !(info.EdgeFirst || info.Remark != null)) return;
            var node = game.Content.Node(info.SkillId, info.NodeId);
            if (info.EdgeFirst && node != null)
            {
                string id = WorldEdge.FirstItem(node.Edge);
                toasts.Show("You found a " + game.Content.ItemName(id) + "!", "toast-accent", null, Art.Item(id), 8f);
            }
            if (info.Remark != null && !MapScene.ShowingRemarks) toasts.Show("\"" + info.Remark + "\"", "toast-info", null, node != null ? Art.Node(node) : null, 6f);
        }

        static string Direction(int from, int to)
        {
            int dc = WorldMap.Col(to) - WorldMap.Col(from), dr = WorldMap.Row(to) - WorldMap.Row(from);
            return dr < 0 ? "north" : dr > 0 ? "south" : dc < 0 ? "west" : "east";
        }

        /// <summary>Husbandry's breeding pen had a baby: a toast, or the rare-find moment for a rare variant.</summary>
        void OnAnimalBorn(ActionCompletedInfo info)
        {
            OnNodeFound(info);
            OnLandfall(info);
            OnEdgeTry(info);
            if (!info.Bred || game.IsSimulating) return; // the welcome-back window lists offline babies with the loot
            var item = game.Content.Item(info.NodeId);
            string name = item != null ? item.Name : info.NodeId;
            var tex = Art.Item(info.NodeId);
            if (info.RareBirth && Settings.RareMoments)
            {
                rareFindFx.Play(new RareFindFx.Find { Icon = tex, Heading = "RARE BIRTH!", Name = name, Tone = "rare-orb",
                    Sub = "Born in your breeding pen  ·  twice the produce" });
                return;
            }
            if (info.RareBirth) LootFlight.Fly(tex, content);
            toasts.Show(info.RareBirth ? "Rare birth! A " + name + " was born in your breeding pen" : "A " + name + " was born in your breeding pen",
                info.RareBirth ? "toast-pet" : "toast-info", null, tex, info.RareBirth ? 8f : 4f);
        }

        void OnWishOrbFound(ItemDef orb)
        {
            if (game.IsSimulating) return; // the welcome-back window lists it with the other loot
            int held = 0;
            foreach (var o in game.Content.WishOrbList) if (game.State.Bank.Count(o.Id) > 0) held++;
            if (Settings.RareMoments)
            {
                rareFindFx.Play(new RareFindFx.Find { Icon = Art.Item(orb.Id), Heading = "WISH ORB!", Name = orb.Name, Tone = "rare-orb",
                    Sub = "Very rare  ·  " + held + " of 7 wish orbs collected" });
                return;
            }
            LootFlight.Fly(Art.Item(orb.Id), content);
            toasts.Show("Wish orb! " + orb.Name + " (" + held + "/7)", "toast-pet", null, Art.Item(orb.Id), 8f);
        }

        void OnAreaOpened(AreaDef area)
        {
            if (game.IsSimulating || !Settings.AreaToasts) return; // the route map shows it when you look
            var first = area.MonsterIds.Count > 0 ? Art.Monster(area.MonsterIds[0]) : null;
            toasts.Show("New area: " + area.Name + ", " + area.Leagues + " league" + (area.Leagues == 1 ? "" : "s") + " from town", "toast-info", null, first, 6f);
        }

        void OnRankGained(string skillId, RankDef rank)
        {
            if (game.IsSimulating) return;
            var skill = game.Content.Skill(skillId);
            var tex = rank.ThingId != null ? Art.Item(rank.ThingId) : Art.Skill(skillId);
            toasts.Show("You are now " + Format.Article(Ranks.FullName(skill, rank)) + ". " + Ranks.Opens(game.Content, game.State, skill, rank), "toast-level", null, tex, 6f);
        }

        void OnAchievement(AchievementDef a)
        {
            if (game.IsSimulating) return; // the welcome-back window lists offline ones
            achievementFx.Play(a);
        }

        /// <summary>The sidebar's Achievements item, for the unlock animation (null on the profile picker).</summary>
        VisualElement AchievementsNavItem()
        {
            if (portrait) return menuButton; // the sidebar is hidden: fly to the ☰ menu, which has Achievements
            return NavSpot(AchievementsKey);
        }

        /// <summary>Where a rare find lands (<see cref="LootFlight"/>): the Bank or Pets entry; portrait, the Bank tab or the ☰ menu.</summary>
        VisualElement LootNavItem(bool pet)
        {
            if (portrait) return pet ? menuButton : tabs[BankKey];
            return NavSpot(pet ? PetsKey : BankKey);
        }

        void OnDailyRolled(long paid)
        {
            if (game.IsSimulating || !Settings.DailyToasts) return; // the badge shows it
            toasts.Show(paid > 0 ? "New daily tasks! Yesterday's finished ones paid " + Format.Whole(paid) + " coins" : "New daily tasks!", "toast-level", null, Art.Skill("daily"), 5f);
        }

        void OnDailyTaskDone(DailyTask t)
        {
            if (game.IsSimulating) return; // the badge shows it
            if (Settings.DailyToasts) toasts.Show("Daily task done: " + t.Describe(game.Content) + ". Claim it!", "toast-level", null, Art.Skill("daily"), 5f);
            var daily = NavSpot(DailyKey);
            if (daily != null) Ui.Pulse(daily, "pulse", 0.3f);
        }

        /// <summary>A poster finished: what it paid and what's next (the hunt goes on by itself if it began on the Slayer page).</summary>
        void OnSlayerTaskDone(SlayerTask t, int points)
        {
            if (game.IsSimulating) return; // the welcome-back window counts them
            var next = game.State.Slayer.Current;
            toasts.Show("Slayer task done: +" + points + " " + Slayer.PointsName + (next != null ? ". Next: " + Slayer.Describe(game.Content, next) : ""), "toast-level", null, Art.Skill(SkillIds.Slayer), 6f);
        }

        void OnQuestStepDone(QuestDef q, QuestStep step)
        {
            // Offline: the welcome-back window says why the action stopped. Talk, hand-in and choice steps are the
            // player's own clicks, so only idle steps (node, boss) toast; the last step's toast is the completion one.
            if (game.IsSimulating || Quests.IsDone(game.State, q.Id)) return;
            if (step.Kind != QuestStepKind.Node && step.Kind != QuestStepKind.Boss) return;
            QuestToasts.Show(q.Name + ": " + step.Objective + " done. Open Quests to go on", "toast-level", null, Art.Skill(SkillIds.Questing), 6f);
        }

        void OnQuestCompleted(QuestDef q)
        {
            if (game.IsSimulating) return;
            QuestToasts.Show("Quest complete: " + q.Name + "!", "toast-pet", null, Art.Load("Quests", q.Id), 8f);
        }

        void OnQueueMessage(string msg)
        {
            if (game.IsSimulating || !Settings.QueueToasts) return;
            toasts.Show(msg, "toast-info", null, Art.Skill("queue"), 2.5f);
        }
    }
}
