using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The fight at the top of the Combat panel, drawn like a skill's <see cref="WorkScene"/>: the area's backdrop
    /// ("bg_area_&lt;areaId&gt;") tiled at 3x (or its living light loop, <see cref="CombatLight"/>), you on the left and the monster on the right, both 48px clips at 3x
    /// (Tools/ArtGen/anim.py <c>build_combat</c>). The enemy's nameplate (a small banner card, top right) carries its HP
    /// and swing bars (yours are in the Combat panel's bar under the scene), the kill streak is a gold tag at the top centre; damage splats float over each fighter.
    ///
    /// You are drawn in layers that share one frame (Tools/ArtGen art/fight_gear.py): "player_fight_body[_&lt;covered&gt;]"
    /// (the outfit drawn plain where gear hides it: "h" head, "b" body, "l" legs, in that order), the worn
    /// legs, body and head ("gear_&lt;id&gt;", body layout: idle 0-1 (0 also while attacking), hurt 2-4), the
    /// worn shield and weapon ("gear_&lt;id&gt;", held: they follow the swing) and "player_fight_&lt;style&gt;_arm" on top (arm layout: attack 0-6 = ready, raise,
    /// raise, high, swing, impact, recover; idle 7-8; hurt 9-11). Per monster: "&lt;id&gt;_idle", "_attack" (the same 7
    /// attack frames), "_hit" and "_death".
    ///
    /// Timing follows the rules, never leads them: each side winds up with its swing bar (frames 0-4), and on
    /// <see cref="Game.CombatHit"/> lunges in (Melee and monsters) or looses an arrow / spell orb (Archery, Sorcery).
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
        readonly AnimSprite playerSprite, monsterSprite, armSprite;
        /// <summary>The worn gear's layers between the body and the arm, in <see cref="GearOrder"/>.</summary>
        readonly AnimSprite[] gearSprites = new AnimSprite[GearOrder.Length];
        readonly Clip[] gearClips = new Clip[GearOrder.Length];
        readonly string[] gearWorn = new string[GearOrder.Length];
        static readonly EquipSlot[] GearOrder = { EquipSlot.Legs, EquipSlot.Body, EquipSlot.Head, EquipSlot.Shield, EquipSlot.Weapon };
        readonly Bar monsterHp, monsterSwing;
        readonly Label monsterName, monsterHpText, caption, streak;
        /// <summary>Kill counts where the streak badge steps up a tier (bigger, warmer): "streak-1" from the first, and so on.</summary>
        static readonly int[] StreakTiers = { 2, 10, 25, 50, 100 };
        int shownStreak = -1;
        readonly List<ItemStack> gained = new List<ItemStack>();
        readonly System.Random rand = new System.Random();

        /// <summary>The area to show when not fighting (the route map's selection).</summary>
        public AreaDef IdleArea;

        AreaDef shownArea;
        bool shownBg, shownLiving;
        /// <summary>The area in living light, in place of the still strip while the setting is on; it lights the fighters.</summary>
        readonly CombatLight light = new CombatLight();
        readonly VisualElement still;
        Color youLit = Color.white, monsterLit = Color.white;
        long monsterStamp, captionStamp;
        string monsterId;
        Clip mIdle, mAttack, mHit, mDeath;
        MonsterState mState;
        // Seconds since each motion started; large = not playing. pTravel: how long your last blow took to arrive.
        float pAtk = 99f, mAtk = 99f, pKnock = 99f, mKnock = 99f, pHurt = 99f, shotT = 99f;
        float pTravel = DashSeconds;
        float freeze, shakeT = 99f, shownShake;
        bool pDashes, shotMagic;
        Action fall;
        // The body and the style's arm (looked up again when the style changes); the idle bob's clock.
        string armStyle;
        int bodyCovered = -1;
        /// <summary>Body clip suffix by covered parts (bit 1 head, 2 body, 4 legs); anim.py COVERS.</summary>
        static readonly string[] CoveredSuffix = { "", "_h", "_b", "_hb", "_l", "_hl", "_bl", "_hbl" };
        Clip bodyClip, armClip;
        float idleT;

        /// <summary>The enemy's nameplate (top right). CombatPanel moves it into its plates strip beside yours.</summary>
        public VisualElement MonsterPlate { get; private set; }

        public CombatScene(Game game) : base("work-scene", "combat-scene")
        {
            this.game = game;
            still = SceneKit.BgStrip(tiles);
            Root.Add(still);
            Root.Add(light.El);

            stage = Ui.Div("scene-stage", "combat-stage");
            Root.Add(stage);

            player = Motion.Dynamic(Ui.Div("combat-fighter"));
            playerSprite = new AnimSprite(FramePx, "combat-sprite", "combat-layer");
            player.Add(playerSprite);
            for (int i = 0; i < gearSprites.Length; i++)
            {
                gearSprites[i] = new AnimSprite(FramePx, "combat-sprite", "combat-layer");
                Ui.Show(gearSprites[i], false);
                player.Add(gearSprites[i]);
            }
            armSprite = new AnimSprite(FramePx, "combat-sprite", "combat-layer");
            player.Add(armSprite);
            playerSplats = Ui.Div("splats");
            playerSplatPops = new PopLayer(playerSplats, game, true);
            player.Add(playerSplats);
            stage.Add(player);

            monster = Motion.Dynamic(Ui.Div("combat-fighter", "combat-monster"));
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

            shot = Motion.Dynamic(Ui.Div("combat-shot"));
            shot.pickingMode = PickingMode.Ignore;
            stage.Add(shot);
            popups = Ui.Div("scene-popups");
            popups.pickingMode = PickingMode.Ignore;
            lootPops = new PopLayer(popups, game);
            stage.Add(popups);

            var monsterPlate = Plate("combat-plate-right", out monsterName, out monsterHpText, out monsterHp, out monsterSwing);
            stunTag = Banner.Tag("STUNNED  ·  SKIPS 1 ATTACK", "combat-stun-tag");
            Ui.Show(stunTag, false);
            monsterPlate.Add(stunTag);
            Root.Add(monsterPlate);
            MonsterPlate = monsterPlate;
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

        // The enemy plate's state tag; the ability's name over the foe.
        Label stunTag, abilityPop;
        float abilityPopT = 99f;
        const float AbilityPopSeconds = 1.1f;

        /// <summary>The enemy's state tag (stunned or frozen, bleeding or burning, marked) and the ability pop's fade.</summary>
        void RefreshCooldowns(CombatAction ca, float dt)
        {
            abilityPopT += dt;
            if (abilityPopT > AbilityPopSeconds && abilityPop.ClassListContains("hidden") == false) Ui.Show(abilityPop, false);
            string enemy = null;
            if (ca != null && ca.MonsterAlive)
            {
                bool magic = CombatStyle.Of(game.Content, game.State) == SkillIds.Magic;
                if (ca.EnemyStunned) enemy = magic ? "FROZEN  ·  SKIPS 1 ATTACK" : "STUNNED  ·  SKIPS 1 ATTACK";
                else if (ca.EnemyBleeding) enemy = magic ? "BURNING" : "BLEEDING";
                if (ca.EnemyMarked) enemy = enemy != null ? enemy + "  ·  MARKED" : "MARKED  ·  +DAMAGE";
            }
            if (enemy != null) Ui.SetText(stunTag, enemy);
            Ui.Show(stunTag, enemy != null);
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
            bool living = Settings.LivingBackdrops;
            if (area == shownArea && shownBg && living == shownLiving) return;
            shownArea = area;
            shownBg = true;
            shownLiving = living;
            bool lit = light.Show(living && area != null ? area.Id : null);
            Ui.Show(still, !lit);
            if (lit) return;
            var tex = (area != null ? Art.Load("Anim", "bg_area_" + area.Id) : null) ?? Art.Load("Anim", "bg_woodcutting");
            SceneKit.SetTiles(tiles, tex);
        }

        /// <summary>The scene's light on you and the monster (living light; white otherwise). Restyled only when it changes.</summary>
        void LightFighters()
        {
            if (light.You != youLit)
            {
                youLit = light.You;
                playerSprite.style.unityBackgroundImageTintColor = youLit;
                armSprite.style.unityBackgroundImageTintColor = youLit;
                foreach (var g in gearSprites) g.style.unityBackgroundImageTintColor = youLit;
            }
            if (light.Monster != monsterLit)
            {
                monsterLit = light.Monster;
                monsterSprite.style.unityBackgroundImageTintColor = monsterLit;
            }
        }

        /// <summary>Look the layers up again when the worn gear (or the style) changes. Gear with no fight look shows nothing.</summary>
        void SyncFightClips()
        {
            for (int i = 0; i < GearOrder.Length; i++)
            {
                var id = Gear.Worn(game.State, GearOrder[i]);
                if ((object)id == (object)gearWorn[i]) continue;
                gearWorn[i] = id;
                gearClips[i] = id != null ? Clip.Load("gear_" + id) : null;
                Ui.Show(gearSprites[i], gearClips[i] != null);
            }
            string style = CombatStyle.Of(game.Content, game.State);
            // The outfit hides under a worn helmet, body or legs (only gear with a fight look covers it).
            int covered = (gearClips[2] != null ? 1 : 0) | (gearClips[1] != null ? 2 : 0) | (gearClips[0] != null ? 4 : 0);
            if (covered != bodyCovered || bodyClip == null)
            {
                bodyCovered = covered;
                bodyClip = Clip.Load("player_fight_body" + CoveredSuffix[covered]) ?? Clip.Load("player_fight_body");
            }
            if (style != armStyle) { armStyle = style; armClip = Clip.Load("player_fight_" + style + "_arm"); }
        }

        /// <summary>Every layer at one moment: <paramref name="arm"/> in the arm layout, the rest follow (body layout).</summary>
        void ShowPlayer(int arm)
        {
            int body = arm < 7 ? 0 : arm - 7;
            playerSprite.Show(bodyClip, body);
            armSprite.Show(armClip, arm);
            for (int i = 0; i < GearOrder.Length; i++)
                if (gearClips[i] != null) gearSprites[i].Show(gearClips[i], GearOrder[i] == EquipSlot.Weapon || GearOrder[i] == EquipSlot.Shield ? arm : body);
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
            var ca = game.CurrentAction as CombatAction;
            ShowArea(ca != null ? c.AreaOf(ca.Monster.Id) ?? IdleArea : IdleArea);
            light.Tick(Time.unscaledDeltaTime); // runs on through a crit's freeze
            LightFighters();
            Root.EnableInClassList("idle", ca == null);
            bool alive = ca != null && ca.MonsterAlive;

            float px = PlayerX(), mx = MonsterX();
            float reach = Math.Max(0, (mx + MonsterBody) - (px + PlayerBody) - 80f);
            SyncFightClips();

            // You: wind up with the swing bar, dash in on a melee blow, flinch when hit; bob at 2 frames a second between fights.
            idleT = (idleT + dt) % 1f;
            if (pHurt < HurtSeconds) ShowPlayer(9 + Math.Min(2, (int)(pHurt / HurtSeconds * 3)));
            else if (ca == null) ShowPlayer(7 + (int)(idleT * 2f) % 2);
            else ShowPlayer(AttackFrame(pAtk, pTravel, alive ? ca.PlayerSwing01 : 0));
            float pOff = (pDashes ? Lunge(pAtk, reach) : 0) - Knock(pKnock, 10f);
            Motion.Move(player, px + pOff, 0); // by translate (USS left 0): no layout pass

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
            Motion.Move(monster, mx + mOff, 0);
            monster.style.opacity = ca == null ? 0.35f
                : mState == MonsterState.Gone && !alive ? Smooth(((float)ca.Respawn01 - 0.6f) / 0.4f) * 0.6f : 1f;

            // Projectile: from the bow or staff to the monster.
            bool flying = shotT < ShotSeconds;
            Ui.Show(shot, flying);
            if (flying)
            {
                shot.EnableInClassList("combat-shot-magic", shotMagic);
                float from = px + PlayerBody + 50f, to = mx + MonsterBody - 20f;
                Motion.Move(shot, from + (to - from) * (shotT / ShotSeconds), 0);
            }

            // The enemy's nameplate (yours is the Combat panel's bar).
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
