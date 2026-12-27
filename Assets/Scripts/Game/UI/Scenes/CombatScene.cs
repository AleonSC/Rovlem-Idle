using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The fight at the top of the Combat panel, drawn like a skill's <see cref="WorkScene"/>: the area's backdrop
    /// ("bg_area_&lt;areaId&gt;", a dungeon's id for its cave) tiled at 3x (or its living light loop, <see cref="CombatLight"/>), you on the left and the monster on the right, both at
    /// 2x, the living loop's pixel size, so the big monsters have room. The enemy's nameplate (a small banner card, top right) carries its HP
    /// and swing bars (yours are in the Combat panel's bar under the scene), the kill streak is a gold tag at the top centre (in a dungeon the run's <see cref="DungeonTrack"/>); damage splats float over each fighter.
    ///
    /// You are a <see cref="Fighter"/>: layers of what you wear. The monster is a <see cref="Beast"/>: idle, attack, hit and
    /// death clips, each its own size, placed by the ground between its feet. It walks up to you to strike, but only as near
    /// as its blow needs (the drake's fire and the Hollow Star's beam reach you from where they stand).
    ///
    /// Timing follows the rules, never leads them: each side winds up with its swing bar (frames 0-4), and on
    /// <see cref="Game.CombatHit"/> lunges in (Melee and monsters) or looses an arrow / spell orb (Archery, Sorcery).
    /// The impact frame, splat, the target's hit clip and knockback land when the blow arrives. A kill plays the
    /// death clip and pops the drops; the monster fades back in as it respawns. Click the scene to attack sooner.
    /// Events during offline catch-up (<see cref="Game.IsSimulating"/>) are ignored.
    /// </summary>
    public sealed class CombatScene : Panel
    {
        const int FramePx = 48 * Beast.Scale;
        /// <summary>Where each one's feet are in its box: yours in the 48px frame (column 15), the monster's in the middle
        /// (combat.uss .combat-monster). The boxes stand so that both pairs are on the same row.</summary>
        const float PlayerBody = 15f * Beast.Scale, MonsterBody = 72f;
        /// <summary>The enemy's nameplate and its gap to the scene's right edge (combat.uss): big monsters stand clear of it.</summary>
        const float PlateRoom = 220f + 13f;
        /// <summary>From your centre to your sword's far end, less a little so it bites; and where a shot leaves your hands.</summary>
        const float SwordReach = 34f, HandReach = 34f;
        /// <summary>How high arrows and spells leave your hands, above the ground (combat.uss .combat-shot).</summary>
        const float ArrowHeight = 35f, SpellHeight = 50f;
        const float DashSeconds = 0.09f, HoldSeconds = 0.06f, BackSeconds = 0.22f;
        const float ShotSeconds = 0.16f, KnockSeconds = 0.16f, ImpactSeconds = 0.12f, RecoverSeconds = 0.14f, HurtSeconds = 0.26f;
        const float IdleFps = 8f;
        /// <summary>The monster starts its wind-up frames once its swing bar is this full.</summary>
        const double WindUpFrom = 0.55;
        /// <summary>From the last fall of a dungeon run to its chest.</summary>
        const float ChestSeconds = 0.5f;
        /// <summary>A critical hit freezes the fight this long, then shakes the stage (<see cref="Settings.ScreenShake"/>).</summary>
        const float CritFreezeSeconds = 0.07f, ShakeSeconds = 0.25f, ShakePixels = 5f;

        enum MonsterState { Idle, Attack, Hit, Death, Gone }

        readonly Game game;
        readonly List<VisualElement> tiles = new List<VisualElement>();
        readonly VisualElement stage, player, monster, playerSplats, monsterSplats, popups, shot;
        readonly PopLayer playerSplatPops, monsterSplatPops, lootPops;
        readonly Fighter you;
        readonly Beast beast;
        readonly Bar monsterHp, monsterSwing;
        readonly DungeonTrack track;
        readonly Label monsterName, monsterHpText, caption, streak;
        /// <summary>Kill counts where the streak badge steps up a tier (bigger, warmer): "streak-1" from the first, and so on.</summary>
        static readonly int[] StreakTiers = { 2, 10, 25, 50, 100 };
        int shownStreak = -1;
        readonly List<ItemStack> gained = new List<ItemStack>();
        readonly System.Random rand = new System.Random();

        /// <summary>What to show when not fighting: the picked area or dungeon and its first monster (ids).</summary>
        public string IdlePlace, IdleMonster;

        /// <summary>The Queue page's strip (QueueStrip): it only ever shows <see cref="IdlePlace"/> and its foe, whatever else you fight.</summary>
        internal bool Pinned;
        /// <summary>You're not on stage (walking between two scenes): the foe waits, and you aren't drawn.</summary>
        internal bool Away;
        bool awayShown;

        /// <summary>The fight this scene shows: the current one, unless it's somewhere else than a pinned scene's or you're away.</summary>
        CombatAction Fight()
        {
            var ca = game.CurrentAction as CombatAction;
            if (ca == null || Away) return null;
            if (Pinned && (ca.Dungeon != null ? ca.Dungeon.Id != IdlePlace : ca.Monster.Id != IdleMonster)) return null;
            return ca;
        }

        /// <summary>What happens in the fight isn't in this scene.</summary>
        bool Elsewhere { get { return Away || Pinned && Fight() == null; } }

        /// <summary>The scene's light on you.</summary>
        internal Color Light { get { return youLit; } }

        /// <summary>Where you stand, as <see cref="WorkScene.FindYou"/>.</summary>
        internal bool FindYou(out Vector2 foot, out float size)
        {
            size = FramePx;
            foot = new Vector2(PlayerX() - PlayerBody, Root.resolvedStyle.height - 2f); // combat.uss .combat-fighter-you
            return stage.resolvedStyle.width > 0;
        }

        string shownPlace;
        bool shownBg, shownLiving;
        /// <summary>The area in living light, in place of the still strip while the setting is on; it lights the fighters.</summary>
        readonly CombatLight light = new CombatLight();
        readonly VisualElement still;
        Color youLit = Color.white, monsterLit = Color.white;
        long monsterStamp, captionStamp;
        MonsterState mState;
        // Seconds since each motion started; large = not playing. pTravel: how long your last blow took to arrive.
        float pAtk = 99f, mAtk = 99f, pKnock = 99f, mKnock = 99f, pHurt = 99f, shotT = 99f;
        float pTravel = DashSeconds;
        float freeze, shakeT = 99f, shownShake;
        bool pDashes, shotMagic, portrait;
        Action fall;
        /// <summary>The idle bob's clock.</summary>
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

            player = Motion.Dynamic(Ui.Div("combat-fighter", "combat-fighter-you"));
            you = new Fighter(FramePx);
            player.Add(you);
            playerSplats = Ui.Div("splats");
            playerSplatPops = new PopLayer(playerSplats, game, true);
            player.Add(playerSplats);
            stage.Add(player);

            monster = Motion.Dynamic(Ui.Div("combat-fighter", "combat-monster"));
            beast = new Beast();
            beast.Sprite.pickingMode = PickingMode.Position; // for its hover card
            HoverCard.Attach(beast.Sprite, () =>
            {
                var fight = game.CurrentAction as CombatAction;
                return fight != null ? new HoverRef(WikiKind.Monster, fight.Monster.Id) : new HoverRef();
            });
            monster.Add(beast);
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

            track = new DungeonTrack(game);
            Root.Add(track.Root);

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
            if (game.IsSimulating || Root.panel == null || Elsewhere) return;
            // A bleed tick or a stunned turn: only a splat, no swing.
            if (h.Bleed) { monsterSplatPops.Splat(h.Damage.ToString(), h.StyleId == SkillIds.Magic ? "splat-burn" : "splat-bleed", false, 30 + (float)rand.NextDouble() * 30, 0.9f); return; }
            // A philter's: the last kill's leftover (Storm) on the monster that just came; what fell away (Void) as the blow lands.
            if (h.Spill) { mKnock = 0; monsterSplatPops.Splat(h.Damage.ToString(), "splat-storm", false, 30 + (float)rand.NextDouble() * 30, 0.9f); return; }
            if (h.Fell)
            {
                int fell = h.Damage;
                UiRoot.After(pTravel, () => { if (Root.panel != null) monsterSplatPops.Splat(fell.ToString(), "splat-void", false, 52 + (float)rand.NextDouble() * 20, 0.9f); });
                return;
            }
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
            if (game.IsSimulating || Root.panel == null || Elsewhere) return;
            // Only the kill's own drops pop (not coins from a sale or a nest search during the fight).
            gained.Clear();
            var ca = game.CurrentAction as CombatAction;
            if (ca != null) gained.AddRange(ca.LastLoot);
            // The killing blow is still travelling: fall once it lands.
            if (fall == null) fall = () => { if (Root.panel != null) SetMonster(MonsterState.Death); };
            UiRoot.After(pTravel, fall);
            if (ca != null && ca.Dungeon == null) ShowStreak(ca.Kills, true);
            // Rare drops fly to the Bank.
            if (ca != null)
                foreach (var g in gained)
                    if (Rarity.IsRare(Rarity.OfItem(ca.Monster.Drops, g.ItemId))) LootFlight.Fly(Art.Item(g.ItemId), monster);
            // The last fight of a dungeon run: the chest's loot after it.
            if (ca != null && ca.OpenedChest != null)
            {
                var chest = ca.OpenedChest;
                UiRoot.After(pTravel + ChestSeconds, () => { if (Root.panel != null) PopChest(chest); });
            }
            for (int i = 0; i < gained.Count && i < 3; i++)
                lootPops.Loot(gained[i], MonsterX() - 40 + i * 34, 1.2f, false, "combat-loot", 30 + i * 6);
            gained.Clear();
        }

        /// <summary>The chest at a run's end: its loot pops up between the fighters, and anything rare flies to the Bank.</summary>
        void PopChest(DungeonRun run)
        {
            track.OpenChest();
            var drops = run.Boss ? run.Dungeon.Chest : run.Dungeon.SmallChest;
            for (int i = 0; i < run.Loot.Count; i++)
            {
                lootPops.Loot(run.Loot[i], Width() * 0.5f - 60 + i * 34, 1.6f, false, "combat-loot", 30 + i * 6);
                if (Rarity.IsRare(Rarity.OfItem(drops, run.Loot[i].ItemId))) LootFlight.Fly(Art.Item(run.Loot[i].ItemId), track.Root);
            }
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
            if (Fight() == null) return;
            game.ActiveClick();
        }

        /// <summary>Pulse on every active click, wherever it came from (scene, action bar).</summary>
        void OnActiveClicked()
        {
            if (game.IsSimulating || Root.panel == null || Fight() == null) return;
            Ui.Pulse(monster, "pulse");
        }

        // ---------------- Monster clips ----------------

        void SetMonster(MonsterState s)
        {
            mState = s;
            switch (s)
            {
                case MonsterState.Idle: beast.Play(Beast.Part.Idle, IdleFps, true); break;
                case MonsterState.Hit: beast.Play(Beast.Part.Hit, 16f, false, () => SetMonster(MonsterState.Idle)); break;
                case MonsterState.Death: beast.Play(Beast.Part.Death, 11f, false, () => mState = MonsterState.Gone); break;
                default: break; // Attack: frames follow the swing (Refresh). Gone: the death clip's last (empty) frame.
            }
        }

        // ---------------- Layout ----------------

        float Width()
        {
            float w = stage.resolvedStyle.width;
            return float.IsNaN(w) || w <= 0 ? 600 : w;
        }

        /// <summary>The nameplates are under the scene then, not over it (portrait.uss).</summary>
        public override void SetPortrait(bool on) { portrait = on; }

        /// <summary>Where each of you stands (the feet's middle). A big monster stands further in: clear of its nameplate, or
        /// on a phone so that no more than about half of a long tail or wing is cut off; but never on top of you.</summary>
        float PlayerX() { return Width() * 0.2f; }
        float MonsterX()
        {
            float w = Width(), right = beast.Right;
            float x = Math.Min(w * 0.8f, portrait ? w - right * 0.55f : w - PlateRoom - right);
            return Math.Max(x, PlayerX() + beast.Half + SwordReach);
        }

        /// <summary>Shows an area's or a dungeon's backdrop, by its id.</summary>
        void ShowPlace(string place)
        {
            bool living = Settings.LivingBackdrops;
            if (place == shownPlace && shownBg && living == shownLiving) return;
            shownPlace = place;
            shownBg = true;
            shownLiving = living;
            bool lit = light.Show(living ? place : null);
            Ui.Show(still, !lit);
            if (lit) return;
            var tex = (place != null ? Art.Load("Anim", "bg_area_" + place) : null) ?? Art.Load("Anim", "bg_woodcutting");
            SceneKit.SetTiles(tiles, tex);
        }

        /// <summary>The scene's light on you and the monster (living light; white otherwise). Restyled only when it changes.</summary>
        void LightFighters()
        {
            if (light.You != youLit)
            {
                youLit = light.You;
                you.Light(youLit);
            }
            if (light.Monster != monsterLit)
            {
                monsterLit = light.Monster;
                beast.Light(monsterLit);
            }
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
            var ca = Fight();
            if (Away != awayShown)
            {
                awayShown = Away;
                player.style.visibility = Away ? Visibility.Hidden : Visibility.Visible;
            }
            if (Pinned)
            {
                Ui.Show(caption, ca != null);
                Ui.Show(MonsterPlate, ca != null && !portrait); // a phone's strip has no room for it over the foe
            }
            var area = ca != null && ca.Dungeon == null ? c.AreaOf(ca.Monster.Id) : null;
            ShowPlace(ca != null && ca.Dungeon != null ? ca.Dungeon.Id : area != null ? area.Id : IdlePlace);
            light.Tick(Time.unscaledDeltaTime); // runs on through a crit's freeze
            LightFighters();
            Root.EnableInClassList("idle", ca == null);
            bool alive = ca != null && ca.MonsterAlive;

            if (beast.Load(ca != null ? ca.Monster.Id : IdleMonster))
                SetMonster(MonsterState.Idle);
            float px = PlayerX(), mx = MonsterX();
            // How far each goes to strike: you until your sword bites, it until its blow lands on you.
            float reach = Math.Max(0, mx - px - beast.Half - SwordReach);
            float itsReach = Math.Max(0, mx - px - Math.Max(40f, beast.StrikeReach * 0.85f));
            you.Sync(game);

            // You: wind up with the swing bar, dash in on a melee blow, flinch when hit; bob at 2 frames a second between fights.
            idleT = (idleT + dt) % 1f;
            if (pHurt < HurtSeconds) you.Show(Fighter.Hurt + Math.Min(2, (int)(pHurt / HurtSeconds * 3)));
            else if (ca == null) you.Show(Fighter.Idle + (int)(idleT * 2f) % 2);
            else you.Show(AttackFrame(pAtk, pTravel, alive ? ca.PlayerSwing01 : 0));
            float pOff = (pDashes ? Lunge(pAtk, reach) : 0) - Knock(pKnock, 10f);
            Motion.Move(player, px - PlayerBody + pOff, 0); // by translate (USS left 0): no layout pass

            // Monster: idle, wind up with its swing and lunge, hit, death, then fade back in on respawn.
            if (alive && (mState == MonsterState.Gone || mState == MonsterState.Death && !beast.Shows(Beast.Part.Death))) SetMonster(MonsterState.Idle);
            if (mState == MonsterState.Idle && alive && ca.MonsterSwing01 > WindUpFrom && beast.Has(Beast.Part.Attack)) SetMonster(MonsterState.Attack);
            if (mState == MonsterState.Attack)
            {
                // Back to idle once the blow has landed and the next swing hasn't built up yet.
                if (!alive || !beast.Has(Beast.Part.Attack) || mAtk > DashSeconds + ImpactSeconds + RecoverSeconds && ca.MonsterSwing01 < WindUpFrom)
                    SetMonster(MonsterState.Idle);
                else beast.Show(Beast.Part.Attack, AttackFrame(mAtk, DashSeconds, ca.MonsterSwing01));
            }
            if (mState == MonsterState.Gone && alive == false && ca != null && ca.Respawn01 > 0.6 && !beast.Shows(Beast.Part.Idle))
                beast.Play(Beast.Part.Idle, IdleFps, true);
            beast.Sprite.Tick(dt);
            float mOff = -Lunge(mAtk, itsReach) + Knock(mKnock, 12f);
            Motion.Move(monster, mx - MonsterBody + mOff, 0);
            monster.style.opacity = ca == null ? (Pinned ? 1f : 0.35f)
                : mState == MonsterState.Gone && !alive ? Smooth(((float)ca.Respawn01 - 0.6f) / 0.4f) * 0.6f : 1f;

            // Projectile: from the bow or staff to the monster's body (down to the small ones, up to the tall ones).
            bool flying = shotT < ShotSeconds;
            Ui.Show(shot, flying);
            if (flying)
            {
                shot.EnableInClassList("combat-shot-magic", shotMagic);
                float from = px + HandReach, to = mx - beast.Half * 0.6f - 10f, along = shotT / ShotSeconds;
                float high = shotMagic ? SpellHeight : ArrowHeight;
                float aim = Mathf.Clamp(high, beast.Height * 0.3f, beast.Height * 0.7f);
                Motion.Move(shot, from + (to - from) * along, (high - aim) * along);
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
            track.Refresh(ca);
            ShowStreak(ca != null && ca.Dungeon == null ? ca.Kills : 0, false); // a new fight (or none) resets it without a pop; a run has its track there
            if (new Stamp().Add(ca != null).Add(ca != null ? ca.Kills : 0).Add(ca != null ? ca.Monster : null).Add(IdlePlace).Changed(ref captionStamp))
                Ui.SetText(caption, ca == null ? (c.Dungeon(IdlePlace) != null ? "Enter the dungeon below" : "Pick a foe on the route below")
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
