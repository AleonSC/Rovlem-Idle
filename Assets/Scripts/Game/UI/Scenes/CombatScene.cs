using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The fight at the top of the Combat panel, drawn like a skill's <see cref="WorkScene"/>: the area's backdrop
    /// ("bg_area_&lt;areaId&gt;") tiled at 3x, you on the left and the monster on the right, both 48px clips at 3x
    /// (Tools/ArtGen/anim.py <c>build_combat</c>). Nameplates in the corners (small banner cards) carry HP and swing
    /// bars, the kill streak is a gold tag at the top centre; damage splats float over each fighter.
    ///
    /// Clips: "player_fight_&lt;style&gt;[_&lt;metal&gt;]" (7 frames: ready, raise, raise, high, swing, impact, recover;
    /// melee shows the worn sword's metal) and its "_idle", "player_hurt", and per monster "&lt;id&gt;_idle", "_attack"
    /// (same 7 frames), "_hit" and "_death".
    ///
    /// Timing follows the rules, never leads them: each side winds up with its swing bar (frames 0-4), and on
    /// <see cref="Game.CombatHit"/> lunges in (Melee and monsters) or looses an arrow / spell orb (Ranged, Magic).
    /// The impact frame, splat, the target's hit clip and knockback land when the blow arrives. A kill plays the
    /// death clip and pops the drops; the monster fades back in as it respawns. Click the scene to attack sooner.
    /// Events during offline catch-up (<see cref="Game.IsSimulating"/>) are ignored.
    /// </summary>
    public sealed class CombatScene : Panel
    {
        const int FramePx = 48 * 3;
        /// <summary>Where each body's centre sits in its frame (anim.py: player at x 0.31, monster sprite centred).</summary>
        const float PlayerBody = 45f, MonsterBody = 72f;
        const float DashSeconds = 0.09f, HoldSeconds = 0.06f, BackSeconds = 0.22f;
        const float ShotSeconds = 0.16f, KnockSeconds = 0.16f, ImpactSeconds = 0.12f, RecoverSeconds = 0.14f, HurtSeconds = 0.26f;
        /// <summary>The monster starts its wind-up frames once its swing bar is this full.</summary>
        const double WindUpFrom = 0.55;
        /// <summary>A critical hit freezes the fight this long, then shakes the stage (<see cref="Settings.ScreenShake"/>).</summary>
        const float CritFreezeSeconds = 0.07f, ShakeSeconds = 0.25f, ShakePixels = 5f;

        enum MonsterState { Idle, Attack, Hit, Death, Gone }

        readonly Game game;
        readonly List<VisualElement> tiles = new List<VisualElement>();
        readonly VisualElement stage, player, monster, playerSplats, monsterSplats, popups, shot;
        readonly PopLayer playerSplatPops, monsterSplatPops, lootPops;
        readonly AnimSprite playerSprite, monsterSprite;
        readonly Bar playerHp, playerSwing, monsterHp, monsterSwing;
        readonly Label playerHpText, monsterName, monsterHpText, caption, streak;
        /// <summary>Kill counts where the streak badge steps up a tier (bigger, warmer): "streak-1" from the first, and so on.</summary>
        static readonly int[] StreakTiers = { 2, 10, 25, 50, 100 };
        int shownStreak = -1;
        readonly List<ItemStack> gained = new List<ItemStack>();
        readonly System.Random rand = new System.Random();

        /// <summary>The area to show when not fighting (the route map's selection).</summary>
        public AreaDef IdleArea;

        AreaDef shownArea;
        bool shownBg;
        long hpStamp, monsterStamp, captionStamp;
        string monsterId;
        Clip mIdle, mAttack, mHit, mDeath;
        MonsterState mState;
        // Seconds since each motion started; large = not playing. pTravel: how long your last blow took to arrive.
        float pAtk = 99f, mAtk = 99f, pKnock = 99f, mKnock = 99f, pHurt = 99f, shotT = 99f;
        float pTravel = DashSeconds;
        float freeze, shakeT = 99f, shownShake;
        bool pDashes, shotMagic;
        Action fall;
        // The fight clips for the worn weapon (its style, a sword's metal), looked up again only when it changes.
        bool fightClipsSet;
        string fightWeapon;
        Clip fightIdle, fightAttack, hurt;

        public CombatScene(Game game) : base("work-scene", "combat-scene")
        {
            this.game = game;
            Root.Add(SceneKit.BgStrip(tiles));

            stage = Ui.Div("scene-stage", "combat-stage");
            Root.Add(stage);

            player = Ui.Div("combat-fighter");
            playerSprite = new AnimSprite(FramePx, "combat-sprite");
            player.Add(playerSprite);
            playerSplats = Ui.Div("splats");
            playerSplatPops = new PopLayer(playerSplats, game, true);
            player.Add(playerSplats);
            stage.Add(player);

            monster = Ui.Div("combat-fighter", "combat-monster");
            monsterSprite = new AnimSprite(FramePx, "combat-sprite");
            monsterSprite.pickingMode = PickingMode.Position; // for its hover card
            HoverCard.Attach(monsterSprite, () =>
            {
                var fight = game.CurrentAction as CombatAction;
                return fight != null ? new HoverRef(WikiKind.Monster, fight.Monster.Id) : new HoverRef();
            });
            monster.Add(monsterSprite);
            monsterSplats = Ui.Div("splats");
            monsterSplatPops = new PopLayer(monsterSplats, game, true);
            monster.Add(monsterSplats);
            stage.Add(monster);

            shot = Ui.Div("combat-shot");
            shot.pickingMode = PickingMode.Ignore;
            stage.Add(shot);
            popups = Ui.Div("scene-popups");
            popups.pickingMode = PickingMode.Ignore;
            lootPops = new PopLayer(popups, game);
            stage.Add(popups);

            Label youName;
            var youPlate = Plate("combat-plate-left", out youName, out playerHpText, out playerHp, out playerSwing);
            youName.text = "You";
            // Under your plate: the rotation's cooldowns (Core Abilities) and which one fires next.
            cooldownRow = Ui.Div("row", "combat-plate-abilities");
            for (int i = 0; i < cooldownCells.Length; i++)
            {
                var cell = Ui.Div("combat-cd");
                cooldownIcons[i] = Art.Slot(0, "combat-cd-icon");
                cell.Add(cooldownIcons[i]);
                cooldownTexts[i] = Ui.Text("", "combat-cd-text");
                cell.Add(cooldownTexts[i]);
                cooldownCells[i] = cell;
                cooldownRow.Add(cell);
            }
            nextText = Ui.Text("", "combat-cd-next");
            cooldownRow.Add(nextText);
            youPlate.Add(cooldownRow);
            wardTag = Banner.Tag("", "combat-stun-tag", "combat-ward-tag");
            Ui.Show(wardTag, false);
            youPlate.Add(wardTag);
            Root.Add(youPlate);
            var monsterPlate = Plate("combat-plate-right", out monsterName, out monsterHpText, out monsterHp, out monsterSwing);
            stunTag = Banner.Tag("STUNNED  ·  SKIPS 1 ATTACK", "combat-stun-tag");
            Ui.Show(stunTag, false);
            monsterPlate.Add(stunTag);
            Root.Add(monsterPlate);
            abilityPop = Banner.Tag("", "combat-ability-pop");
            abilityPop.pickingMode = PickingMode.Ignore;
            Ui.Show(abilityPop, false);
            Root.Add(abilityPop);

            caption = Ui.Text("", "combat-caption");
            caption.pickingMode = PickingMode.Ignore;
            Root.Add(caption);

            streak = Banner.Tag("", "combat-streak");
            streak.pickingMode = PickingMode.Ignore;
            Ui.Show(streak, false);
            Root.Add(streak);

            Root.RegisterCallback<ClickEvent>(e => ClickScene());
            game.CombatHit += OnHit;
            game.MonsterKilled += OnKilled;
            game.ActiveClicked += OnActiveClicked;
        }

        public override void Unbind()
        {
            game.CombatHit -= OnHit;
            game.MonsterKilled -= OnKilled;
            game.ActiveClicked -= OnActiveClicked;
        }

        // Your plate's cooldown row: one cell per rotation slot; the enemy plate's stun tag; the ability's name over the foe.
        readonly VisualElement[] cooldownCells = new VisualElement[5], cooldownIcons = new VisualElement[5];
        readonly Label[] cooldownTexts = new Label[5];
        VisualElement cooldownRow;
        Label nextText, stunTag, wardTag, abilityPop;
        float abilityPopT = 99f;
        long cooldownStamp;
        readonly List<AbilityDef> rotation = new List<AbilityDef>();
        const float AbilityPopSeconds = 1.1f;

        /// <summary>The rotation under your plate: each ability's icon with its cooldown left ("5s", gold when ready), and
        /// "Rend next". Hidden when the style you fight with has none switched on.</summary>
        void RefreshCooldowns(CombatAction ca, float dt)
        {
            abilityPopT += dt;
            if (abilityPopT > AbilityPopSeconds && abilityPop.ClassListContains("hidden") == false) Ui.Show(abilityPop, false);
            // The enemy's state (stunned, bleeding or burning, marked) and yours (ward, Barrage).
            string enemy = null, you = null;
            if (ca != null && ca.MonsterAlive)
            {
                bool magic = CombatStyle.Of(game.Content, game.State) == SkillIds.Magic;
                if (ca.EnemyStunned) enemy = magic ? "FROZEN  ·  SKIPS 1 ATTACK" : "STUNNED  ·  SKIPS 1 ATTACK";
                else if (ca.EnemyBleeding) enemy = magic ? "BURNING" : "BLEEDING";
                if (ca.EnemyMarked) enemy = enemy != null ? enemy + "  ·  MARKED" : "MARKED  ·  +DAMAGE";
                if (ca.WardHits > 0) you = "WARD  ·  " + ca.WardHits + (ca.WardHits == 1 ? " HIT" : " HITS");
                if (ca.HasteShots > 0) you = (you != null ? you + "  ·  " : "") + "BARRAGE  ·  " + ca.HasteShots + " LEFT";
            }
            if (enemy != null) Ui.SetText(stunTag, enemy);
            Ui.Show(stunTag, enemy != null);
            if (you != null) Ui.SetText(wardTag, you);
            Ui.Show(wardTag, you != null);
            string style = ca != null ? CombatStyle.Of(game.Content, game.State) : null;
            if (style == null) rotation.Clear();
            else Abilities.Rotation(game.Content, game.State, style, rotation);
            var next = ca != null ? ca.NextAbility : null;
            var stamp = new Stamp().Add((long)rotation.Count).Add(next);
            for (int i = 0; i < rotation.Count; i++) stamp = stamp.Add(rotation[i]).Add((long)Math.Ceiling(ca.CooldownLeft(rotation[i].Id)));
            if (!stamp.Changed(ref cooldownStamp)) return;
            Ui.Show(cooldownRow, rotation.Count > 0);
            for (int i = 0; i < cooldownCells.Length; i++)
            {
                bool has = i < rotation.Count;
                Ui.Show(cooldownCells[i], has);
                if (!has) continue;
                var ab = rotation[i];
                Art.Set(cooldownIcons[i], Art.Ability(ab.Id));
                double left = ca.CooldownLeft(ab.Id);
                Ui.SetText(cooldownTexts[i], left > 0 ? Math.Ceiling(left) + "s" : "");
                cooldownCells[i].EnableInClassList("ready", left <= 0);
                cooldownCells[i].EnableInClassList("next", ab == next);
            }
            Ui.SetText(nextText, next != null ? next.Name + " next" : "");
        }

        /// <summary>A nameplate: a small banner card with the name and HP numbers, a square red HP bar and a thin gold swing bar.</summary>
        static VisualElement Plate(string side, out Label name, out Label hpText, out Bar hp, out Bar swing)
        {
            var plate = Banner.Card("combat-plate", side);
            plate.pickingMode = PickingMode.Ignore;
            var row = Ui.Div("row", "combat-plate-row");
            name = Ui.Text("", "combat-plate-name");
            row.Add(name);
            hpText = Ui.Text("", "combat-plate-hp");
            row.Add(hpText);
            plate.Add(row);
            hp = new Bar("combat-plate-bar", "tone-danger").Ease(true);
            plate.Add(hp);
            swing = new Bar("bar-thin", "combat-plate-swing", "tone-gold");
            plate.Add(swing);
            return plate;
        }

        // ---------------- Events ----------------

        void OnHit(CombatHitInfo h)
        {
            if (game.IsSimulating || Root.panel == null) return;
            // A bleed tick or a stunned turn: only a splat, no swing.
            if (h.Bleed) { monsterSplatPops.Splat(h.Damage.ToString(), h.StyleId == SkillIds.Magic ? "splat-burn" : "splat-bleed", false, 30 + (float)rand.NextDouble() * 30, 0.9f); return; }
            if (h.Stunned) { monsterSplatPops.Splat("stunned", "splat-miss", false, 40, 0.9f); return; }
            if (h.Warded) { playerSplatPops.Splat("warded", "splat-miss", false, 40, 0.9f); return; }
            if (h.Marked)
            {
                var mk = game.Content.Ability(h.AbilityId);
                if (mk != null) { Ui.SetText(abilityPop, mk.Name.ToUpperInvariant()); Ui.Show(abilityPop, true); abilityPopT = 0; Ui.Pulse(abilityPop, "streak-pop", 0.15f); }
                return;
            }
            if (h.ByPlayer && h.AbilityId != null)
            {
                var ab = game.Content.Ability(h.AbilityId);
                if (ab != null) { Ui.SetText(abilityPop, ab.Name.ToUpperInvariant()); Ui.Show(abilityPop, true); abilityPopT = 0; Ui.Pulse(abilityPop, "streak-pop", 0.15f); }
            }
            float travel;
            if (h.ByPlayer)
            {
                pDashes = h.StyleId == SkillIds.Melee;
                travel = pDashes ? DashSeconds : ShotSeconds;
                pTravel = travel;
                pAtk = 0;
                if (!pDashes) { shotT = 0; shotMagic = h.StyleId == SkillIds.Magic; }
            }
            else
            {
                travel = DashSeconds;
                mAtk = 0;
                if (mState == MonsterState.Idle || mState == MonsterState.Hit) SetMonster(MonsterState.Attack);
            }
            // The splat, the target's reaction and knockback land when the blow arrives. Only the event's fields are
            // kept (copied now), never the event object itself.
            bool byPlayer = h.ByPlayer, hit = h.Hit, crit = h.Crit;
            int damage = h.Damage;
            UiRoot.After(travel, () => Land(byPlayer, hit, crit, damage));
        }

        void Land(bool byPlayer, bool hit, bool crit, int damage)
        {
            if (Root.panel == null) return;
            if (hit && crit && byPlayer && Settings.ScreenShake) { freeze = CritFreezeSeconds; shakeT = 0; }
            if (hit)
            {
                if (byPlayer) { mKnock = 0; if (mState == MonsterState.Idle || mState == MonsterState.Attack) SetMonster(MonsterState.Hit); }
                else { pKnock = 0; pHurt = 0; }
            }
            var layer = byPlayer ? monsterSplatPops : playerSplatPops;
            layer.Splat(hit ? damage + (crit ? "!" : "") : "miss", hit ? (byPlayer ? "splat-dealt" : "splat-taken") : "splat-miss", crit,
                byPlayer ? 30 + (float)rand.NextDouble() * 30 : 10 + (float)rand.NextDouble() * 30, 0.9f);
        }

        void OnKilled(string killed)
        {
            if (game.IsSimulating || Root.panel == null) return;
            // Only the kill's own drops pop (not coins from a sale or a nest search during the fight).
            gained.Clear();
            var ca = game.CurrentAction as CombatAction;
            if (ca != null) gained.AddRange(ca.LastLoot);
            // The killing blow is still travelling: fall once it lands.
            if (fall == null) fall = () => { if (Root.panel != null) SetMonster(MonsterState.Death); };
            UiRoot.After(pTravel, fall);
            if (ca != null) ShowStreak(ca.Kills, true);
            // Rare drops fly to the Bank.
            if (ca != null)
                foreach (var g in gained)
                    if (Rarity.IsRare(Rarity.OfItem(ca.Monster.Drops, g.ItemId))) LootFlight.Fly(Art.Item(g.ItemId), monster);
            for (int i = 0; i < gained.Count && i < 3; i++)
                lootPops.Loot(gained[i], MonsterX() + MonsterBody - 40 + i * 34, 1.2f, false, "combat-loot", 30 + i * 6);
            gained.Clear();
        }

        /// <summary>"×12" kills this fight, top centre: from the 2nd kill, a tier bigger and warmer at each of
        /// <see cref="StreakTiers"/>; it pops on every kill.</summary>
        void ShowStreak(int kills, bool pop)
        {
            if (kills == shownStreak) return;
            shownStreak = kills;
            bool show = kills >= StreakTiers[0];
            Ui.Show(streak, show);
            if (!show) return;
            Ui.SetText(streak, "×" + kills);
            int tier = 0;
            for (int i = 0; i < StreakTiers.Length; i++) if (kills >= StreakTiers[i]) tier = i + 1;
            for (int i = 1; i <= StreakTiers.Length; i++) streak.EnableInClassList("streak-" + i, i == tier);
            if (pop) Ui.Pulse(streak, "streak-pop", 0.15f);
        }

        void ClickScene()
        {
            if (!(game.CurrentAction is CombatAction)) return;
            game.ActiveClick();
        }

        /// <summary>Pulse on every active click, wherever it came from (scene, action bar).</summary>
        void OnActiveClicked()
        {
            if (game.IsSimulating || Root.panel == null || !(game.CurrentAction is CombatAction)) return;
            Ui.Pulse(monster, "pulse");
        }

        // ---------------- Monster clips ----------------

        void LoadMonster(string id)
        {
            if (id == monsterId) return;
            monsterId = id;
            mIdle = id != null ? Clip.Load(id + "_idle") : null;
            mAttack = id != null ? Clip.Load(id + "_attack") : null;
            mHit = id != null ? Clip.Load(id + "_hit") : null;
            mDeath = id != null ? Clip.Load(id + "_death") : null;
            if (mIdle == null) monsterSprite.style.backgroundImage = new StyleBackground(StyleKeyword.None);
            SetMonster(MonsterState.Idle);
        }

        void SetMonster(MonsterState s)
        {
            mState = s;
            switch (s)
            {
                case MonsterState.Idle: monsterSprite.Play(mIdle, 3f, true); break;
                case MonsterState.Hit: monsterSprite.Play(mHit ?? mIdle, 16f, false, () => SetMonster(MonsterState.Idle)); break;
                case MonsterState.Death: monsterSprite.Play(mDeath ?? mIdle, 11f, false, () => mState = MonsterState.Gone); break;
                default: break; // Attack: frames follow the swing (Refresh). Gone: the death clip's last (empty) frame.
            }
        }

        // ---------------- Layout ----------------

        float Width()
        {
            float w = stage.resolvedStyle.width;
            return float.IsNaN(w) || w <= 0 ? 600 : w;
        }

        float PlayerX() { return Width() * 0.2f - PlayerBody; }
        float MonsterX() { return Width() * 0.8f - MonsterBody; }

        void ShowArea(AreaDef area)
        {
            if (area == shownArea && shownBg) return;
            shownArea = area;
            shownBg = true;
            var tex = (area != null ? Art.Load("Anim", "bg_area_" + area.Id) : null) ?? Art.Load("Anim", "bg_woodcutting");
            SceneKit.SetTiles(tiles, tex);
        }

        /// <summary>Look the fight clips up again when the worn weapon (and so the style) changes.</summary>
        void SyncFightClips()
        {
            var weapon = Gear.Worn(game.State, EquipSlot.Weapon);
            if (fightClipsSet && (object)weapon == (object)fightWeapon) return;
            fightClipsSet = true;
            fightWeapon = weapon;
            string style = CombatStyle.Of(game.Content, game.State);
            fightIdle = FightClip(style, true, weapon);
            fightAttack = FightClip(style, false, weapon);
        }

        /// <summary>The style's clip, with the worn sword's metal for Melee ("iron_sword" → "_iron").</summary>
        static Clip FightClip(string style, bool idle, string weapon)
        {
            string name = "player_fight_" + style + (idle ? "_idle" : "");
            if (style == SkillIds.Melee)
            {
                if (weapon != null && weapon.EndsWith("_sword"))
                {
                    var metal = Clip.Load(name + "_" + weapon.Substring(0, weapon.Length - "_sword".Length));
                    if (metal != null) return metal;
                }
            }
            return Clip.Load(name);
        }

        /// <summary>Attack frames: wind up with the swing (0-4), impact when the blow lands, then recover.</summary>
        static int AttackFrame(float sinceAttack, float travel, double swing)
        {
            if (sinceAttack < travel) return 4;
            if (sinceAttack < travel + ImpactSeconds) return 5;
            if (sinceAttack < travel + ImpactSeconds + RecoverSeconds) return 6;
            if (swing < 0.20) return 0;
            if (swing < 0.40) return 1;
            if (swing < 0.60) return 2;
            if (swing < 0.88) return 3;
            return 4;
        }

        // ---------------- Per frame ----------------

        public override void Refresh()
        {
            float dt = Time.unscaledDeltaTime;
            // Hit-stop: a crit holds every motion still for a moment (the rules run on; only the drawing waits).
            if (freeze > 0) { freeze -= dt; dt = 0; }
            else shakeT += dt;
            float shake = shakeT < ShakeSeconds ? Mathf.Sin(shakeT * 90f) * ShakePixels * (1f - shakeT / ShakeSeconds) : 0f;
            if (shake != shownShake) { shownShake = shake; stage.style.translate = new Translate(shake, shake * 0.4f); }
            pAtk += dt; mAtk += dt; pKnock += dt; mKnock += dt; pHurt += dt; shotT += dt;

            var c = game.Content;
            var st = game.State;
            var ca = game.CurrentAction as CombatAction;
            ShowArea(ca != null ? c.AreaOf(ca.Monster.Id) ?? IdleArea : IdleArea);
            Root.EnableInClassList("idle", ca == null);
            bool alive = ca != null && ca.MonsterAlive;

            float px = PlayerX(), mx = MonsterX();
            float reach = Math.Max(0, (mx + MonsterBody) - (px + PlayerBody) - 80f);
            SyncFightClips();

            // You: wind up with the swing bar, dash in on a melee blow, flinch when hit.
            if (hurt == null) hurt = Clip.Load("player_hurt");
            if (pHurt < HurtSeconds && hurt != null) playerSprite.Show(hurt, (int)(pHurt / HurtSeconds * hurt.Count));
            else if (ca == null)
            {
                if (playerSprite.Current != fightIdle) playerSprite.Play(fightIdle, 2f, true);
            }
            else playerSprite.Show(fightAttack, AttackFrame(pAtk, pTravel, alive ? ca.PlayerSwing01 : 0));
            playerSprite.Tick(dt);
            float pOff = (pDashes ? Lunge(pAtk, reach) : 0) - Knock(pKnock, 10f);
            player.style.left = px;
            player.style.translate = new Translate(pOff, 0);

            // Monster: idle, wind up with its swing and lunge, hit, death, then fade back in on respawn.
            LoadMonster(ca != null ? ca.Monster.Id : IdleArea != null && IdleArea.MonsterIds.Count > 0 ? IdleArea.MonsterIds[0] : null);
            if (alive && (mState == MonsterState.Gone || mState == MonsterState.Death && monsterSprite.Current != mDeath)) SetMonster(MonsterState.Idle);
            if (mState == MonsterState.Idle && alive && ca.MonsterSwing01 > WindUpFrom && mAttack != null) SetMonster(MonsterState.Attack);
            if (mState == MonsterState.Attack)
            {
                // Back to idle once the blow has landed and the next swing hasn't built up yet.
                if (!alive || mAttack == null || mAtk > DashSeconds + ImpactSeconds + RecoverSeconds && ca.MonsterSwing01 < WindUpFrom)
                    SetMonster(MonsterState.Idle);
                else monsterSprite.Show(mAttack, AttackFrame(mAtk, DashSeconds, ca.MonsterSwing01));
            }
            if (mState == MonsterState.Gone && alive == false && ca != null && ca.Respawn01 > 0.6 && monsterSprite.Current != mIdle)
                monsterSprite.Play(mIdle, 3f, true);
            monsterSprite.Tick(dt);
            float mOff = -Lunge(mAtk, reach) + Knock(mKnock, 12f);
            monster.style.left = mx;
            monster.style.translate = new Translate(mOff, 0);
            monster.style.opacity = ca == null ? 0.35f
                : mState == MonsterState.Gone && !alive ? Smooth(((float)ca.Respawn01 - 0.6f) / 0.4f) * 0.6f : 1f;

            // Projectile: from the bow or staff to the monster.
            bool flying = shotT < ShotSeconds;
            Ui.Show(shot, flying);
            if (flying)
            {
                shot.EnableInClassList("combat-shot-magic", shotMagic);
                float from = px + PlayerBody + 50f, to = mx + MonsterBody - 20f;
                shot.style.left = from + (to - from) * (shotT / ShotSeconds);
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
                monsterHp.Set(0);
                monsterSwing.Set(0);
                Ui.SetText(monsterName, "No enemy");
                Ui.SetText(monsterHpText, "");
                monsterStamp = 0;
            }

            RefreshCooldowns(ca, dt);
            ShowStreak(ca != null ? ca.Kills : 0, false); // a new fight (or none) resets it without a pop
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
