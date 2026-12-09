using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// The fight at the top of the Combat panel, drawn like a skill's <see cref="WorkScene"/>: the area's backdrop
    /// ("bg_area_&lt;areaId&gt;", Tools/ArtGen/anim.py) tiled at 3x, you on the left and the monster on the right.
    /// Nameplates in the corners carry HP and swing bars; damage splats float over each fighter.
    ///
    /// Timing follows the rules, never leads them: you lean back as your swing bar fills, and on
    /// <see cref="Game.CombatHit"/> you lunge (Melee) or loose an arrow or a spell orb (Ranged, Magic). The splat and
    /// the target's flash and knockback land when the blow or projectile arrives. The monster lunges at you the same
    /// way on its own swing. A kill tips the monster over and pops its drops; it fades back in as it respawns.
    /// Click the scene to attack sooner. Events during offline catch-up (<see cref="Game.IsSimulating"/>) are ignored.
    /// </summary>
    public sealed class CombatScene : Panel
    {
        const int Scale = 3, SpritePx = 32 * Scale;
        const float DashSeconds = 0.09f, HoldSeconds = 0.06f, BackSeconds = 0.22f;
        const float ShotSeconds = 0.16f, KnockSeconds = 0.16f, FlashSeconds = 0.12f, FallSeconds = 0.35f;
        static readonly Color Flash = new Color(1f, 0.45f, 0.45f, 1f), NoTint = new Color(1f, 1f, 1f, 1f);

        readonly Game game;
        readonly List<VisualElement> tiles = new List<VisualElement>();
        readonly VisualElement stage, player, monster, playerSprite, monsterSprite, playerSplats, monsterSplats, popups, shot;
        readonly Bar playerHp, playerSwing, monsterHp, monsterSwing;
        readonly Label playerHpText, monsterName, monsterHpText, caption;
        readonly List<ItemStack> gained = new List<ItemStack>();
        readonly System.Random rand = new System.Random();

        /// <summary>The area to show when not fighting (the route map's selection).</summary>
        public AreaDef IdleArea;

        AreaDef shownArea;
        bool shownBg;
        long hpStamp, monsterStamp, captionStamp;
        // Seconds since each motion started; large = not playing.
        float pDash = 99f, mDash = 99f, pKnock = 99f, mKnock = 99f, pFlash = 99f, mFlash = 99f, shotT = 99f, fall = 99f, clock;
        bool shotMagic;

        public CombatScene(Game game) : base("work-scene", "combat-scene")
        {
            this.game = game;
            var bgRow = Ui.Div("scene-bg");
            for (int i = 0; i < 6; i++)
            {
                var t = Ui.Div("scene-bg-tile");
                tiles.Add(t);
                bgRow.Add(t);
            }
            Root.Add(bgRow);

            stage = Ui.Div("scene-stage", "combat-stage");
            Root.Add(stage);

            player = Ui.Div("combat-fighter");
            playerSprite = Art.Sprite(Art.Character("player"), SpritePx, "You", "combat-sprite");
            player.Add(playerSprite);
            playerSplats = Ui.Div("splats");
            player.Add(playerSplats);
            stage.Add(player);

            monster = Ui.Div("combat-fighter", "combat-monster");
            monsterSprite = Art.Slot(SpritePx, "combat-sprite");
            HoverCard.Attach(monsterSprite, () =>
            {
                var fight = game.CurrentAction as CombatAction;
                return fight != null ? new HoverRef(WikiKind.Monster, fight.Monster.Id) : new HoverRef();
            });
            monster.Add(monsterSprite);
            monsterSplats = Ui.Div("splats");
            monster.Add(monsterSplats);
            stage.Add(monster);

            shot = Ui.Div("combat-shot");
            shot.pickingMode = PickingMode.Ignore;
            stage.Add(shot);
            popups = Ui.Div("scene-popups");
            popups.pickingMode = PickingMode.Ignore;
            stage.Add(popups);

            Label youName;
            Root.Add(Plate("combat-plate-left", out youName, out playerHpText, out playerHp, out playerSwing, "tone-good", "tone-gold"));
            youName.text = "You";
            Root.Add(Plate("combat-plate-right", out monsterName, out monsterHpText, out monsterHp, out monsterSwing, "tone-danger", "tone-danger"));

            caption = Ui.Text("", "combat-caption");
            caption.pickingMode = PickingMode.Ignore;
            Root.Add(caption);

            Root.RegisterCallback<ClickEvent>(e => ClickScene());
            game.CombatHit += OnHit;
            game.MonsterKilled += OnKilled;
            game.State.Bank.Changed += OnBank;
        }

        public override void Unbind()
        {
            game.CombatHit -= OnHit;
            game.MonsterKilled -= OnKilled;
            game.State.Bank.Changed -= OnBank;
        }

        static VisualElement Plate(string side, out Label name, out Label hpText, out Bar hp, out Bar swing, string hpTone, string swingTone)
        {
            var plate = Ui.Div("combat-plate", side);
            plate.pickingMode = PickingMode.Ignore;
            var row = Ui.Div("row", "combat-plate-row");
            name = Ui.Text("", "combat-plate-name");
            row.Add(name);
            hpText = Ui.Text("", "combat-plate-hp");
            row.Add(hpText);
            plate.Add(row);
            hp = new Bar("combat-plate-bar", hpTone);
            plate.Add(hp);
            swing = new Bar("bar-thin", "combat-plate-swing", swingTone);
            plate.Add(swing);
            return plate;
        }

        // ---------------- Events ----------------

        void OnHit(CombatHitInfo h)
        {
            if (game.IsSimulating || Root.panel == null) return;
            float travel;
            if (h.ByPlayer)
            {
                bool melee = h.StyleId == SkillIds.Melee;
                if (melee) { pDash = 0; travel = DashSeconds; }
                else { shotT = 0; shotMagic = h.StyleId == SkillIds.Magic; pKnock = 0; travel = ShotSeconds; }
            }
            else { mDash = 0; travel = DashSeconds; }
            // The splat, flash and knockback land when the blow arrives.
            UiRoot.After(travel, () =>
            {
                if (Root.panel == null) return;
                if (h.Hit) { if (h.ByPlayer) { mFlash = 0; mKnock = 0; } else { pFlash = 0; pKnock = 0; } }
                var layer = h.ByPlayer ? monsterSplats : playerSplats;
                var splat = Ui.Text(h.Hit ? h.Damage + (h.Crit ? "!" : "") : "miss", "splat", h.Hit ? (h.ByPlayer ? "splat-dealt" : "splat-taken") : "splat-miss");
                splat.EnableInClassList("splat-crit", h.Crit);
                splat.style.left = Length.Percent(15 + (float)rand.NextDouble() * 40);
                Ui.FloatUp(layer, splat, "splat-rise", 0.9f);
            });
        }

        // Drops land in the bank just before MonsterKilled: collect this frame's gains and pop them on the kill.
        void OnBank(string itemId, long delta)
        {
            if (game.IsSimulating || delta <= 0 || !(game.CurrentAction is CombatAction)) return;
            if (gained.Count < 8) gained.Add(new ItemStack(itemId, delta));
        }

        void OnKilled(string monsterId)
        {
            if (game.IsSimulating || Root.panel == null) { gained.Clear(); return; }
            fall = 0;
            for (int i = 0; i < gained.Count && i < 3; i++)
            {
                var g = gained[i];
                var p = Ui.Div("scene-popup", "combat-loot");
                p.Add(ItemIcon.Make(game.Content.Item(g.ItemId), g.ItemId, "icon-small"));
                p.Add(Ui.Text("+" + Format.Compact(g.Count), "scene-popup-text"));
                p.style.left = MonsterX() - 10 + i * 34;
                p.style.top = 30 + i * 6;
                Ui.FloatUp(popups, p, "scene-popup-rise", 1.2f);
            }
            gained.Clear();
        }

        void ClickScene()
        {
            if (!(game.CurrentAction is CombatAction)) return;
            game.ActiveClick();
            Ui.Pulse(monster, "pulse");
        }

        // ---------------- Layout ----------------

        float Width()
        {
            float w = stage.resolvedStyle.width;
            return float.IsNaN(w) || w <= 0 ? 600 : w;
        }

        float PlayerX() { return Width() * 0.2f - SpritePx / 2f; }
        float MonsterX() { return Width() * 0.8f - SpritePx / 2f; }

        void ShowArea(AreaDef area)
        {
            if (area == shownArea && shownBg) return;
            shownArea = area;
            shownBg = true;
            var tex = (area != null ? Art.Load("Anim", "bg_area_" + area.Id) : null) ?? Art.Load("Anim", "bg_woodcutting");
            foreach (var t in tiles) t.style.backgroundImage = tex != null ? new StyleBackground(tex) : new StyleBackground(StyleKeyword.None);
        }

        // ---------------- Per frame ----------------

        public override void Refresh()
        {
            float dt = Time.unscaledDeltaTime;
            clock += dt;
            pDash += dt; mDash += dt; pKnock += dt; mKnock += dt; pFlash += dt; mFlash += dt; shotT += dt; fall += dt;
            if (gained.Count > 0 && fall > 1f) gained.Clear(); // gains that weren't a kill's drops

            var c = game.Content;
            var st = game.State;
            var ca = game.CurrentAction as CombatAction;
            ShowArea(ca != null ? c.AreaOf(ca.Monster.Id) ?? IdleArea : IdleArea);
            Root.EnableInClassList("idle", ca == null);

            float px = PlayerX(), mx = MonsterX();
            float reach = Math.Max(0, mx - px - SpritePx * 0.55f);
            bool melee = CombatStyle.Of(c, st) == SkillIds.Melee;

            // You: lean back as the swing bar fills, dash in on the blow (Melee) or recoil from the shot.
            float swing = ca != null && ca.MonsterAlive ? (float)ca.PlayerSwing01 : 0f;
            float pOff = Lunge(pDash, reach);
            if (pDash > DashSeconds + HoldSeconds + BackSeconds) pOff = -(melee ? 10f : 4f) * Smooth((swing - 0.7f) / 0.3f);
            pOff -= Knock(pKnock, melee ? 12f : 6f);
            player.style.left = px;
            player.style.translate = new Translate(pOff, 0);
            playerSprite.style.unityBackgroundImageTintColor = pFlash < FlashSeconds ? Flash : NoTint;

            // Monster: idle bob, lunge on its swing, flash and knockback when hit, tip over on a kill.
            bool alive = ca != null && ca.MonsterAlive;
            float bob = alive ? (float)Math.Sin(clock * 5.2) * 2f : 0f;
            float mOff = -Lunge(mDash, reach) + Knock(mKnock, 14f);
            monster.style.left = mx;
            monster.style.translate = new Translate(mOff, bob);
            monsterSprite.style.unityBackgroundImageTintColor = mFlash < FlashSeconds ? Flash : NoTint;
            float fallT = Mathf.Clamp01(fall / FallSeconds);
            float opacity = ca == null ? 0.35f : alive ? 1f : fall < FallSeconds ? 1f - fallT : Smooth(((float)ca.Respawn01 - 0.6f) / 0.4f) * 0.6f;
            monster.style.opacity = opacity;
            monster.style.rotate = new Rotate(Angle.Degrees(!alive && ca != null && fall < FallSeconds * 2 ? 70f * fallT : 0f));

            // Projectile: from your hand to the monster.
            bool flying = shotT < ShotSeconds;
            Ui.Show(shot, flying);
            if (flying)
            {
                shot.EnableInClassList("combat-shot-magic", shotMagic);
                float t = shotT / ShotSeconds;
                shot.style.left = px + SpritePx * 0.75f + (mx - px - SpritePx * 0.5f) * t;
            }

            // Nameplates.
            double maxHp = PlayerHealth.Max(st);
            playerHp.Set(PlayerHealth.Current(st) / maxHp);
            playerHp.EnableInClassList("low", PlayerHealth.IsLow(st));
            if (new Stamp().Add(PlayerHealth.Shown(st)).Add(maxHp).Changed(ref hpStamp)) Ui.SetText(playerHpText, Ui.HpText(st));
            playerSwing.Set(ca != null ? ca.PlayerSwing01 : 0);
            if (ca != null)
            {
                var m = ca.Monster;
                Art.Set(monsterSprite, Art.Monster(m.Id));
                monsterHp.Set(alive ? ca.MonsterHp / m.Hitpoints : 0);
                monsterSwing.Set(ca.MonsterSwing01);
                if (new Stamp().Add(alive).Add((long)ca.MonsterHp).Add(m).Changed(ref monsterStamp))
                {
                    Ui.SetText(monsterName, m.Name);
                    Ui.SetText(monsterHpText, alive ? (int)ca.MonsterHp + " / " + m.Hitpoints : "respawning");
                }
            }
            else
            {
                var first = IdleArea != null && IdleArea.MonsterIds.Count > 0 ? IdleArea.MonsterIds[0] : null;
                Art.Set(monsterSprite, first != null ? Art.Monster(first) : null);
                monsterHp.Set(0);
                monsterSwing.Set(0);
                Ui.SetText(monsterName, "No enemy");
                Ui.SetText(monsterHpText, "");
                monsterStamp = 0;
            }

            if (new Stamp().Add(ca != null).Add(ca != null ? ca.Kills : 0).Add(ca != null ? ca.Monster : null).Changed(ref captionStamp))
                Ui.SetText(caption, ca == null ? "Pick a foe on the route below"
                    : (ca.Kills > 0 ? ca.Kills + " kill" + (ca.Kills == 1 ? "" : "s") + "  ·  " : "") + "click to attack sooner");
        }

        /// <summary>Out to <paramref name="reach"/>, a short hold, then back.</summary>
        static float Lunge(float t, float reach)
        {
            if (t < DashSeconds) return reach * Smooth(t / DashSeconds);
            if (t < DashSeconds + HoldSeconds) return reach;
            if (t < DashSeconds + HoldSeconds + BackSeconds) return reach * (1 - Smooth((t - DashSeconds - HoldSeconds) / BackSeconds));
            return 0;
        }

        static float Knock(float t, float dist) { return t < KnockSeconds ? dist * (1 - t / KnockSeconds) : 0; }

        static float Smooth(float x)
        {
            x = Mathf.Clamp01(x);
            return x * x * (3 - 2 * x);
        }
    }
}
