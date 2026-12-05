using System;
using Rovlem.Save;
using UnityEngine;

namespace Rovlem.Unity
{
    /// <summary>
    /// Old IMGUI debug front end, no longer spawned (UiRoot is the real UI). Add it to a GameObject
    /// by hand for quick debugging.
    /// Placeholder IMGUI front end so every system is playable before the real UI exists:
    /// profile picker, skills and nodes, combat, bank, offline report. Replace screen by screen.
    /// </summary>
    public sealed class DebugHud : MonoBehaviour
    {
        string newProfileName = "Player";
        string selectedSkill = "woodcutting";
        string confirmDeleteId;
        string message;
        Vector2 leftScroll, bankScroll;

        GameRunner Runner { get { return GameRunner.Instance; } }

        void OnGUI()
        {
            if (Runner == null) return;
            GUILayout.BeginArea(new Rect(10, 10, Screen.width - 20, Screen.height - 20));
            if (Runner.Game == null) DrawProfiles();
            else if (Runner.PendingOfflineReport != null) DrawOfflineReport(Runner.PendingOfflineReport);
            else DrawGame(Runner.Game);
            GUILayout.EndArea();
        }

        // ---------------- Profile picker ----------------

        void DrawProfiles()
        {
            var pm = Runner.Profiles;
            GUILayout.Label("ROVLEM IDLE: choose a profile (" + pm.List().Count + "/" + pm.MaxProfiles + ")");
            foreach (var p in pm.List())
            {
                GUILayout.BeginHorizontal("box");
                GUILayout.Label(p.Name + "   Total level " + p.TotalLevel + "   " + FormatTime(p.PlayTimeSeconds) + " played\n"
                    + (p.Activity ?? "Idle") + "   last played " + p.LastSavedUtc.ToLocalTime().ToString("g"));
                if (GUILayout.Button(p.Id == pm.LastProfileId ? "Continue" : "Play", GUILayout.Width(90))) Try(() => Runner.LoadProfile(p.Id));
                if (confirmDeleteId == p.Id)
                {
                    if (GUILayout.Button("Really delete", GUILayout.Width(100))) { Runner.DeleteProfile(p.Id); confirmDeleteId = null; }
                    if (GUILayout.Button("Cancel", GUILayout.Width(70))) confirmDeleteId = null;
                }
                else if (GUILayout.Button("Delete", GUILayout.Width(70))) confirmDeleteId = p.Id;
                GUILayout.EndHorizontal();
            }
            if (pm.CanCreate)
            {
                GUILayout.BeginHorizontal();
                newProfileName = GUILayout.TextField(newProfileName, 24, GUILayout.Width(200));
                if (GUILayout.Button("New profile", GUILayout.Width(110))) Try(() => Runner.CreateProfile(newProfileName));
                GUILayout.EndHorizontal();
            }
            DrawMessage();
        }

        // ---------------- Offline report ----------------

        void DrawOfflineReport(OfflineReport r)
        {
            var c = Runner.Content;
            GUILayout.Label("While you were away (" + FormatTime(r.SecondsAway) + (r.Capped ? ", capped at " + GameRules.OfflineCapHours + "h" : "") + ")");
            if (r.ActionDescription != null) GUILayout.Label(r.ActionDescription);
            if (r.StopReason != null) GUILayout.Label("Stopped: " + r.StopReason);
            if (r.Kills > 0) GUILayout.Label("Kills: " + r.Kills);
            foreach (var kv in r.Xp)
            {
                int[] lv;
                string levels = r.Levels.TryGetValue(kv.Key, out lv) ? "   level " + lv[0] + " -> " + lv[1] : "";
                GUILayout.Label(c.Skill(kv.Key).Name + ": +" + kv.Value.ToString("N0") + " xp" + levels);
            }
            foreach (var kv in r.Items)
                GUILayout.Label((kv.Value > 0 ? "+" : "") + kv.Value.ToString("N0") + " " + c.ItemName(kv.Key));
            if (GUILayout.Button("OK", GUILayout.Width(80))) Runner.PendingOfflineReport = null;
        }

        // ---------------- In game ----------------

        void DrawGame(Game g)
        {
            var c = Runner.Content;
            var st = g.State;

            GUILayout.BeginHorizontal();
            GUILayout.Label(st.ProfileName + "   Total level " + st.TotalLevel(c));
            if (GUILayout.Button("Save", GUILayout.Width(60))) Runner.Save();
            if (GUILayout.Button("Profiles", GUILayout.Width(70))) Runner.UnloadProfile();
            GUILayout.EndHorizontal();

            // Current action + active-play click.
            GUILayout.BeginHorizontal("box");
            if (g.IsIdle) GUILayout.Label("Idle");
            else
            {
                var combat = g.CurrentAction as CombatAction;
                string extra = combat != null
                    ? "   You " + (int)st.PlayerHp + "/" + (int)combat.MaxHp + " HP   " + combat.Monster.Name + " " + (int)combat.MonsterHp + "/" + combat.Monster.Hitpoints
                    : "";
                GUILayout.Label(g.CurrentAction.Describe + "   " + Bar(g.CurrentAction.Progress01) + extra);
                if (GUILayout.Button("CLICK!", GUILayout.Width(80))) g.ActiveClick();
                if (GUILayout.Button("Stop", GUILayout.Width(60))) g.StopAction();
            }
            GUILayout.EndHorizontal();

            GUILayout.BeginHorizontal();
            // Left: skills list.
            GUILayout.BeginVertical(GUILayout.Width(220));
            leftScroll = GUILayout.BeginScrollView(leftScroll);
            foreach (var s in c.SkillList)
            {
                var ss = st.Skill(s.Id);
                if (GUILayout.Button(s.Name + "  " + ss.Level + "  (" + (int)(XpTable.ProgressToNext(ss.Xp) * 100) + "%)"))
                    selectedSkill = s.Id;
            }
            if (GUILayout.Button("Combat")) selectedSkill = "";
            GUILayout.EndScrollView();
            GUILayout.EndVertical();

            // Middle: nodes of the selected skill, or monsters.
            GUILayout.BeginVertical(GUILayout.Width(380));
            var skill = c.Skill(selectedSkill);
            if (skill != null && skill.Kind != SkillKind.Combat) DrawNodes(g, skill);
            else DrawCombat(g);
            DrawMessage();
            GUILayout.EndVertical();

            // Right: bank.
            GUILayout.BeginVertical("box");
            GUILayout.Label("Bank");
            bankScroll = GUILayout.BeginScrollView(bankScroll);
            foreach (var it in st.Bank.Items) GUILayout.Label(it.Count.ToString("N0") + "  " + c.ItemName(it.ItemId));
            GUILayout.EndScrollView();
            GUILayout.EndVertical();
            GUILayout.EndHorizontal();
        }

        void DrawNodes(Game g, SkillDef skill)
        {
            var ss = g.State.Skill(skill.Id);
            GUILayout.Label(skill.Name + " level " + ss.Level + "  (" + ss.Xp.ToString("N0") + " xp)");
            foreach (var n in skill.Nodes)
            {
                int mastery = ss.MasteryLevel(n.Id);
                string inputs = "";
                foreach (var i in n.Inputs) inputs += (inputs.Length > 0 ? ", " : "  needs ") + i.Count + " " + Runner.Content.ItemName(i.ItemId);
                string label = n.Name + "  (lv " + n.LevelRequired + ", " + n.ActionSeconds + "s, " + n.Xp + " xp)  mastery " + mastery + inputs;
                GUI.enabled = ss.Level >= n.LevelRequired;
                if (GUILayout.Button(label))
                {
                    string reason;
                    message = g.StartSkill(skill.Id, n.Id, out reason) ? null : reason;
                }
                GUI.enabled = true;
            }
        }

        void DrawCombat(Game g)
        {
            var st = g.State;
            GUILayout.Label("Combat   Attack " + st.Level(SkillIds.Attack) + "  Strength " + st.Level(SkillIds.Strength)
                + "  Defence " + st.Level(SkillIds.Defence) + "  Hitpoints " + st.Level(SkillIds.Hitpoints));
            GUILayout.BeginHorizontal();
            GUILayout.Label("Style:", GUILayout.Width(40));
            foreach (CombatStyle style in Enum.GetValues(typeof(CombatStyle)))
                if (GUILayout.Toggle(st.CombatStyle == style, style.ToString(), "button")) st.CombatStyle = style;
            GUILayout.EndHorizontal();
            GUILayout.BeginHorizontal();
            GUILayout.Label("Food:", GUILayout.Width(40));
            if (GUILayout.Toggle(st.FoodItemId == null, "None", "button")) st.FoodItemId = null;
            foreach (var it in Runner.Content.ItemList)
                if (it.Heal > 0 && GUILayout.Toggle(st.FoodItemId == it.Id, it.Name + " (" + st.Bank.Count(it.Id) + ")", "button"))
                    st.FoodItemId = it.Id;
            GUILayout.EndHorizontal();
            foreach (var m in Runner.Content.MonsterList)
            {
                if (GUILayout.Button("Fight " + m.Name + "  (" + m.Hitpoints + " HP, max hit " + m.MaxHit + ")"))
                {
                    string reason;
                    message = g.StartCombat(m.Id, out reason) ? null : reason;
                }
            }
        }

        // ---------------- Helpers ----------------

        void DrawMessage()
        {
            if (!string.IsNullOrEmpty(message)) GUILayout.Label(message);
        }

        void Try(Action a)
        {
            try { a(); message = null; }
            catch (Exception e) { message = e.Message; Debug.LogException(e); }
        }

        static string Bar(double p)
        {
            int n = (int)Math.Round(Math.Max(0, Math.Min(1, p)) * 20);
            return "[" + new string('#', n) + new string('.', 20 - n) + "]";
        }

        static string FormatTime(double seconds)
        {
            var t = TimeSpan.FromSeconds(seconds);
            if (t.TotalHours >= 1) return (int)t.TotalHours + "h " + t.Minutes + "m";
            if (t.TotalMinutes >= 1) return t.Minutes + "m " + t.Seconds + "s";
            return t.Seconds + "s";
        }
    }
}
