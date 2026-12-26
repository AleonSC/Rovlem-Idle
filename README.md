# Lemrov

Idle game with skills, proficiency, a shared bank, idle combat and offline progress. Unity 6 (`6000.6.7f1`).

## Open it
Open the folder in Unity Hub and press Play in any scene. `GameBootstrap` spawns the runner and the UI
(profile picker → skills, combat, bank, welcome-back report). Saves are in `Application.persistentDataPath/saves` (saves from before the rename to Lemrov are copied in once by `Game/OldNameImport`).

## Layout
| Path | What |
|---|---|
| `DESIGN.md` | The game design in plain words (no code names). |
| `Assets/Scripts/Core/` | All game rules, plain C# (no Unity), namespace `Lemrov`. Tested without Unity. |
| `Core/Game.cs` | Runtime for one profile: current action, XP, loot, events for visuals. A partial class: `Game.Queue.cs`, `Game.Bank.cs` (selling, tabs, slots), `Game.Gear.cs` (food, tea, equipment incl. totems in pockets), `Game.GearSets.cs` (per-skill gear loadouts), `Game.Shop.cs` (upgrades, cosmetics), `Game.Potions.cs` (potion belt, shop supplies). |
| `Core/GameState.cs` | Everything saved for one profile. |
| `Core/GameRules.cs` | Tuning numbers (offline cap, click power, combat timings). |
| `Core/Items/` | Item definitions and the `Bank`. `Potions.cs`: the potion belt (Herblore's potions and Arcana's philters: effects, doses). |
| `Core/Skills/` | Skills, nodes, XP curve (99 max), proficiency bonuses. `Totems.cs`: Crafting's XP boosts. |
| `Core/Actions/` | `SkillAction`: repeat a node; uses inputs from the bank (mining → smithing). |
| `Core/Combat/` | `CombatAction`: idle combat, drops, death. `Areas`: where monsters live and when each area opens. `CombatStyle`: Melee, Archery, Sorcery (the weapon picks). `Stances`: Melee and Archery attack options. `Talents`: a skill tree per style, and Hitpoints' Survival tree. `PlayerHealth`: HP, auto-eat, Steady Breath's after-kill eating, potion regen (no natural regen) (thieving uses `Skills/PlayerStature` instead). `Equipment.cs`: gear slots, bonuses, `Gear` rules. `Slayer`: the board of posters, points. `Dungeons`: runs of fights, a boss and a chest. `ArmourTiers`: the armour tier each monster suggests (a label: gear stats decide the fight). |
| `Core/Content/` | `GameContent` registry + `ContentDb` starter data (trees, rocks, bars, monsters). |
| `Core/Offline/` | Runs the saved action for the time away (24h cap) and builds the report. |
| `Core/Pets/` | `PetDef`, `PetRecord`, `PetChance`: one pet per skill, rare drop while training it, +3% XP in its skill. `PetTraining`: coins raise an owned pet's bonus (`GameRules.PetTrainingCosts`, saved on the record; rules in `Game.PetTraining.cs`). |
| Wish orbs | Seven collectables (1-7 stars, `GameContent.WishOrbList`): any skilling action or attack may turn up one you don't hold (`Game.RollWishOrb`, ~40h each, `GameRules.WishOrbAverageHours`). One of each at most (`ItemDef.Unique`). |
| `Core/Shop/` | `UpgradeDef` (tool tier, repeatable encyclopedia, extra worker) and `SkillBoosts` (a skill's shop speed, with a worn held tool). |
| `Core/Cosmetics/` | `CosmeticDef` (a look for one interface `CosmeticSlot`: Theme, Frame, Background, Cursor, Outfit, Weapon) and `CosmeticState` (owned + equipped, saved). |
| `Core/Tutorial/` | `Tutorial.cs`: the "First Day" tutorial (`TutorialDef` steps with goals counted from stats, `TutorialState` saved) and which sidebar entries show (`Tutorial.Reached`). `Tips.cs`: one-time tips. Rules in `Core/Game.Tutorial.cs`, content in `ContentDb.Tutorial.cs`. |
| `Core/Quests/` | `Quests.cs`: lore quests (`QuestDef` steps: Talk, Node, Bring, Boss, Choice), NPCs, requirements, rewards, `QuestProgress` (saved). `Dialogue.cs`: `{combat}` and `{maxhit}` in a line become your real stats (`Dialogue.Fill`, used by the quest and tutorial windows). Rules in `Core/Game.Quests.cs`. |
| `Core/Wiki/` | `Wiki`: search (any word order, plurals, typos) and pages for every item, skill, node, monster, pet, upgrade and quest, plus topic pages: Gathering, Processing, Combat (each skill type; a skill page's Type row links there) and Proficiency (rules, milestones, your highest nodes; node pages' Proficiency row links there). |
| `Core/Stats/` | `Statistics` (named lifetime counters, keys in `Stat`) and `Completion` (log derived from the stats and pets). |
| `Core/Save/` | JSON saves, versioning and migrations, file storage with backups, multi-profile manager. Save safety, in layers: atomic write + `.bak`; a damaged main file is quarantined and the `.bak` (then the newest readable snapshot) loads; **snapshots** (`snap_<id>_<ticks>_<tag>`: newest 5 at most hourly, one a day for a week, and the save before each version migration and each restore), restorable in Settings → Saves; `saveSerial` refuses a save from a stale second window (`SaveConflictException`); export as a code or a file (`Game/SaveFiles`: desktop writes to `persistentDataPath/backups`; phones use the system's own screens through `Assets/Plugins/Android/SaveFilePicker.java` and `Assets/Plugins/iOS/SaveFilePicker.mm`, which answer to `GameRunner.OnFilePicker`), import from either (also a raw save JSON; choosing a file works on phones, Windows and in the editor); `Backups.ShouldRemind` nudges on load when no export for 3 days. |
| `Assets/Scripts/Game/` | Unity layer: `GameRunner` (tick, autosave, pause/quit; a failed save is reported and retried), `Settings`, `AudioManager`. |
| `Assets/Scripts/Game/UI/` | UI Toolkit screens built in C#, namespace `Lemrov.Unity.UI`, one folder per role. `Kit/`: building blocks (`Ui` builders and change-only setters, `Banner` (the house style's parts: README "UI style"), `Book` (an open book's: the wiki's and Statistics'), `Panel`, `Window`, `Popup`, `Bar` and `ActionTimer`, `SlotButton` (a skill's slot icon top right of its scene: the censer, the compost bin; pulses with a "!" while empty and you hold something for it), `KeyedRows`, `Stamp`, `Throttle` (time-based "every N seconds"), `Motion` (arc/easing for flyers), `Typewriter` (dialogue lines that write themselves out with "talk" blips and a bubble jiggle; tutorial and quest lines), `FoldMotion` (animated folds for node groups, node cards, Needs boxes, loot tables, the foreman bar, the farm field and pens, the shrine and altar, Settings folds, the bank card's sections, Combat's drawers, and more: body slides, gold line sweeps), `Clickables` (what counts as clickable for hover/cursor/click sound), `Theme` colours, `RichColour` (part of a label coloured from the palette, not a hex in C#), `Carousel` for every scrolling list, `HoverCard`, `WikiLinks`, `Art`, `AnimSprite`). `Screens/`: `UiRoot` (document, portrait switch, timers), `ProfileScreen` (title screen; its motion: `MenuFx`: intro, wordmark glint, backdrop drift, motes, light rays, Continue shine, the switch to another adventurer (old hero steps out, old scene fades, card grows from the row, hero drops in), the step back on Continue), `Transitions` (launch splash, keep doors + offline report on entering a profile; seam dust, seal glint, the game screen settling as they open), `AwayReport` (the "Welcome back" panel), `GameScreen` (top bar; `.Nav` sidebar, tabs and menu; `.Events` toasts and popups for game events), `Toasts`, item pop-ups (`GainFeed`, docked in landscape in `GainTray`, the sidebar's Gains strip that can be minimized or unlocked and dragged anywhere). `Panels/`: one per sidebar entry (`SkillPanel`, `BankPanel` + `.Drag`/`.Motion` (how a dragged item and the tiles around it move)/`.Detail`, `ShopPanel` + `.Cabinet` (its shelves, counter and card)/`.Supplies`/`.Skills`/`.Cosmetics`/`.Sell`/`.Search`, `CombatPanel` + `.Cards` (the Gear popup, your nameplate, the rotation) + `.Bar` (the loadout bar: Rotation, Style, Food, Gear buttons; the fold headers) + `.Header` (a skill-page header for the style you fight with) + `.Dungeons` (the Areas / Dungeons tabs, the Slayer task chip, the Dungeons tab), `SlayerPanel` (the board of wanted posters), `WikiPanel` (an open book: list pages left, the entry right, a bookmark tab per kind; upright phones show one page), `SettingsPanel`, `AppearancePanel`, `DevPanel` (F1), the Pets and Completion logs sharing `LogUi`, `StatisticsPanel` (a record book; what is on its pages: `.Pages`), ...). `Windows/`: top-bar pop-ups (`LoadoutWindows` gear picker, with you wearing the shown loadout) and popups (`ProficiencyTree`, `SkillProficiencyWindow`, `StyleProficiencyWindow`, `SkillTree`, `ReaperUi`, `ChangelogPopup` (the title screen's Changelog: CHANGELOG.md, copied into Resources by the editor's `ChangelogSync`)). `Widgets/`: parts shared by panels (`GearDoll` body-layout gear slots, `StatsGraphs` (the two graph pages of the Statistics book), `FoodBox`, `StylePage` (a combat style page: `AbilitiesCard` and `SkillTreeView` tabs; Hitpoints' tree alone), `VitalsCard` (the Hitpoints page's Vitals popup), `LootTable`, `RankBar`, `ForemanBar`, `SkillAbout` (a skill's About window), `BuyCard` (buying an item by the amount: plank name, price and bank boxes on the picture's sides, ×1-×500 + Custom, Buy at the bottom; shop supplies and Trading Post goods; look in `banner.uss`), `ChooseBox` + `ChoosePicker` (an empty slot's one Choose box and its popup of what you hold, locked by level: pen slots, farm plots, the compost bin's Add junk)). `Scenes/`: the animated `CombatScene` (you: `Fighter`, layers of what you wear, also in the Gear window), `WorkScene` (hit particles from `SceneParticles`) and `FarmScene`, sharing `SceneKit` (background strip, helper looks, `PopLayer` pooled pop-ups and splats; for the animated backdrops `Fit` (cover layout), change-only `Move`/`Size`/`Opacity`/`Tint` and `FrameName`; their clock is `DayLight.LookNow` and the sun and moon `DayLight.OrbAt`). `Fx/`: cosmetics (`Skin` equipped cosmetics → USS classes, `CosmeticFx` / `FxPaint` / `FxDraw` moving cosmetics, `CursorSkin`), `PlayerLook` (your outfit and colours on every sprite of you) and `WorkGear` (what you wear for a skill, on its work clips), `AchievementFx`, `RareFindFx` (full-screen moment for pets and wish orbs), `LootFlight` (rare finds fly to the Bank or Pets entry) and `Magnifier` (a draggable box that enlarges part of the screen; taps inside it reach what it shows. Opened from the More sheet in portrait (phone or desktop), or a top-bar icon on phones in landscape. While on, the game panel renders into a texture that a second panel draws). `Settings` (PlayerPrefs), `AudioManager` and `Feedback` (posts a note, screenshot and error log to a Discord webhook read from the git-ignored `Resources/feedback_webhook.txt`; no file, no Feedback button; popup in `Windows/FeedbackWindow`) sit next to `GameRunner`. |
| `Assets/Resources/UI/` | `Styles/order.txt` names every style file in the order `UiStyles` puts them on (later rules win, so order matters; never `@import`: Unity can drop the link when a pull adds a file while the editor is open): `palette.uss` (colour variables, default theme), then one file per area (`base`, `controls`, `banner` (the house style's parts), `book` (the open books' parts), `profile`, `game-screen`, `skills`, `bank`, `combat`, `portrait`, `cosmetics`, ...). `LemrovTheme.tss`: default control theme. |
| `Assets/Scripts/Editor/` | `PixelArtImporter` (crisp import settings for `Resources/Art`), `MusicImporter`, `ChangelogSync` (copies `CHANGELOG.md` into Resources). |
| `Assets/Resources/Art/` | Generated pixel sprites, one PNG per content id. |
| `Tools/` | `CompileCheck/check.sh` and `CoreTests/run.sh` (Mono; tests in `CoreTests/Tests.<Area>.cs`, run order in `Tests.cs`); CI runs both, builds `Balance`, and runs `ArtGen/check.py` (committed sprites match the generator; CI skips it when it already passed on the same art and generator. A game file the generator reads goes in its `INPUTS`) and `ArtGen/mixcheck.py` (the game puts mixed outfits together as the generator draws them). `ArtGen/artgen.py` makes the sprites (draw code in `ArtGen/art/`: `core.py` canvas and styles, one module per kind of subject, `subjects.py` every sprite id, `sheets.py` the build), `SoundGen/soundgen.py` the sounds and music. `Balance/run.sh [hours]` prints node rates, item sinks and bot playthroughs (all-rounder, thief, woodcutter, miner-smith, fighter) from the real Core: run it before changing prices or rates. `SkillTree/run.sh` (also needs Pillow) builds `SkillTree/out/index.html`, a page showing what every skill and monster brings in, at what level, and which items several of them give or use. |

## How the systems fit
Player-facing design, in plain words: `DESIGN.md`. This section is the technical side: where each rule lives.

### Core rules
- **Skills & nodes**: each skill has nodes (tree, rock, recipe) with level req, time, XP, inputs and outputs.
  A node's `Group` puts it under a folding header in the skill panel: Smithing has one per metal (its bar and
  the gear made from it), Crafting one per kind (Bows, Staves, Totems, Bone Totems, Jewellery, Skilling Jewellery, Bark, Leather, Robes, Hunting Gear, Hunting Sets, Pottery & Glass).
  Group headers and Needs boxes start folded; each fold the player sets (groups and Needs boxes) is kept in `Settings` (PlayerPrefs).
- **Bank**: every output goes to the bank; processing nodes take their inputs from it. That's how skills chain.
- **Ranks** (`Core/Skills/Ranks.cs`, `Game.Ranks.cs`, `RankBar`): every gathering and processing skill is a career of
  three ranks: **Apprentice** (learn, levels 1-39), **Practitioner** (do: level 40 + 5,000 coins; opens nodes of level 40+),
  **Master** (direct: level 60 + 25,000 coins; hires workers and the foreman). A skill can name its ranks its own way
  (`Career(..., names)`): Thieving is Cutpurse, Thief, Gang Boss; Sailing is Deckhand, Skipper, Captain; Hunter is Trapper, Tracker, Huntmaster.
  The **Shop sells the next one** in the skill's drawer (`ShopPanel.RankLine`: first on its shelf, from level 1, locked until its level; counted NEW and on
  Ready to buy once `Ranks.Buyable`), the Practitioner's as a thing of the trade (`RankDef.Thing`/`ThingId`: a Mine Cart; its picture is in `Art/Items` and its line in
  `Descriptions`, but it is no item and never in the bank). `Game.BuyRank` gives the rank at once. A node locked by rank says what to buy (`Ranks.Lock`: "Needs Practitioner
  rank: buy a Mine Cart in the Shop for 5,000 coins"); its card shows `RankBuyStrip` ("Buy a Mine Cart: 5,000") and a click opens the Shop with it
  picked (`SkillPanel.OpenRankShop`, `ShopPanel.OpenRank`), as does the skill page's Ranks popup (`RankBar`: the ranks as a track of portraits, then a
  checklist of what the next one needs; a ladder in portrait). A skill whose rank can be bought wears the gold ◆ in the sidebar. Saved as `"ranks"` (the index,
  so renames are safe); v8 saves are seeded on load (level 20+ → Practitioner, owning a worker or foreman → Master),
  so nobody loses their crew. Ranks held before they moved to 40/60 stay. Until v33 other skills made these things ("rank items", used up to claim the rank): the
  migration (`RankThingsSold`) claims the rank for one in the bank, or keeps it free for when its level is reached (`GameState.RankThings`, saved as `"rankThings"`), and pays out the spares.
- **Proficiency**: per node. Proficiency 25/50/75: −5% action time each (−20% at 99). Gathering nodes: extra resource chance
  (+0.1% a level, +9.8% at 99, see "Extra resources"); recipes: keep inputs from proficiency 50 (+0.1% a level, 5% at 99).
  The medal icon next to a node card's proficiency level opens its proficiency tree (`ProficiencyTree.cs`, a `Popup`):
  every step from `Proficiency.Tree(node)`, reached ones lit and the next one highlighted.
  A skill's overall proficiency is a percent (`Proficiency.SkillPercent`, cached as `Game.SkillProficiency`): the
  proficiency XP earned on its nodes, each counting up to its share (`Proficiency.NodeShare`: an even split of
  `GameRules.SkillProficiencyHours`, 400 hours of work at base speed, so every skill takes the same time to 100% however
  many nodes it has; shack repairs don't count). `Game.AddProficiencyXp` bumps `StatVersion` when the percent moves, so
  the cached speed sees a new unlock at once. Steps in `Proficiency.SkillUnlocks` add skill-wide XP,
  speed (`ComputeActionSeconds`) and extra resource (`ExtraChance`: +2% / +3% / +5% at 50 / 75 / 100%; two steps can
  share a percent). The skill header shows it under the xp bar; its button
  opens `SkillProficiencyWindow` (unlocks and every node, lowest first). Questing has no nodes: its percent is the sum
  of its finished quests' `QuestDef.Proficiency` (`Quests.Percent`, worked out, not saved) and its unlocks are
  `Proficiency.QuestUnlocks` (XP only; `UnlocksFor` picks the list).
- **Burning** (`Skills/Burning.cs`, `Game.RollBurn`, `GameRules.Burn*`): Cooking dishes (`NodeDef.Burns`, every
  Cooking node but the `brew_` teas and the `butcher_` recipes) may give `burnt_food` instead, at half XP. Chance falls with Cooking levels past
  the recipe and with its proficiency, adding up. Counted as junk (`Stat.SkillJunk`). A save that can no longer burn
  anything and never had one gets one on load (`Game` constructor), so the completion log stays finishable.
- **Butchery** (`Skills/Butchery.cs`, `ContentDb.Butchery.cs`, `NodeDef.Butchers`): Cooking's `butcher_<animal>`
  recipes take a Husbandry animal from the bank (`Materials`: the animal ×1, its rare variant ×2) and give its meat
  (`Outputs[0]`), bones, and a hide or fleece from the big ones; `SkillAction` rolls double meat on top
  (`Butchery.DoubleChance`: 10% at the recipe's level, +0.5% a level, up to 30%). `cook_<dish>` cooks the meat. One row
  per animal in `ContentDb.MeatRows`; `Validate()` checks every plain animal has one.
- **Recipe pace** (`GameRules.GatherAhead`, `ContentDb.RecipePace`): balanced at base (no workers, tools, proficiency);
  speed-ups are balanced on top. A recipe that uses gathered materials takes `GatherAhead` (1.25) times the seconds the
  best base node open at its level needs to gather its inputs (cooking shrimp off the shrimp spot), so an hour of
  gathering feeds 1.25 hours of processing. XP per action scales with the time, so XP per hour stays as written (Cooking's
  dishes get theirs from `GameRules.DishXpPerHour(level)` in `KitchenPace` instead).
  Inputs that aren't gathered (bars, totems) don't count, quest nodes keep their times. Big crafts are long on purpose.
  Smithing's smelting is the exception: it keeps a written gentle curve (copper 2.9s, bronze and iron 5.8s, then steel 8.65s rising to astralite 13s, about the time to mine the bar's ore and coal), so Mining is
  the bottleneck there. Test: `RecipePace`. Smithing recipes made from bars are timed off them (`ContentDb.ForgePace`):
  `GameRules.ForgeTime` (1.5) times the slowest bar's smelt time, plus `ForgeExtraBar` (0.25) of that per extra bar (sword
  1x, platebody 2x), paying
  each bar's smelting XP; their written time and XP are placeholders. Test: `ForgePace`.
- **XP pace** (`GameRules.HoursTo99Min` / `HoursTo99Max`, 250 to 500): a skill's hours to 99 at base, from nothing, always on the
  best XP an hour its level allows, with every material gathered and made by you (combat: fighting alone; Farming and Husbandry:
  chores alone under the top, with every plot or pen full over the bottom). Test: `HoursToNinetyNine`; `LEMROV_XP_HOURS=1
  Tools/CoreTests/run.sh` prints every skill. `AmmoWork` keeps an hour of Sorcery's glyphs near the work of an hour of arrows. `LevelsLineUp` keeps recipes from
  opening long before their ingredients, and gear from being made long after it can be worn.
- **Extra resources** (`Game.ExtraChance` / `RollExtra`, `GameRules.ExtraPerProficiency` / `PreservePerProficiency` / `PreserveCap`):
  one chance of more items per action, with no cap: 130% is one more lot for sure plus a 30% chance of a second. Skill
  level gives none. On gathering nodes (no inputs, a farm plot or a pen animal) node proficiency gives +0.1% a level
  (+9.8% at 99); the skill's proficiency unlocks (+10% at 100%), Surplus, gloves, potions, devotion and thieving stealth
  add on any node. Recipes get keep-materials instead (proficiency +0.1% a level from 50, 5% at 99, plus Thrift and
  gloves), capped at 80%. So at base gathering stays ahead: an hour of it feeds 1.25 hours of processing at level 1,
  about 1.4 with every node at proficiency 99. A new source (skill proficiency, a perk) adds in `ExtraChance`, so the
  `ExtraResources` test sees it.
- **Active play**: `Game.ActiveClick()` advances the current action by 15%, e.g. clicking the tree you're chopping.
- **Offline**: on load or resume, the whole time since the last save runs through `Game.Tick` in 60s chunks (600 s while idle with no foreman working), the
  same code as live play, so offline and online give the same results (idle time too: foremen gather,
  history moves on). Dates (daily reset, achievement and pet dates) follow simulated time.
  `OfflineProgress.Claim` counts from the latest clock any save has seen (`ClockHighUtc`). If the clock is now
  behind that mark it went back: the mark moves back to now (a phone that booted in 2038 can't stop offline time for
  years) and what the jump could have earned (at most the cap) is owed (`ClockDebtSeconds`, saved as `"clockDebt"`)
  and paid from the next absences, so forward-and-back still can't be repeated. Saves stamp the time actually
  ticked (`GameRunner`), not the clock, so time that never ran (a minimised window) is owed at the next load. A frame
  longer than `GameRules.MaxLiveTickSeconds` (sleep, long hitch) is run as offline time too. `OfflineReport`
  holds what the Welcome back report shows; small news with no list of its own (overtime, temp workers, a blessing's tier, new
  abilities and rotation slots, quest steps, a Soul Ward used) is an `OfflineNote` (a kind and one line), which shows as a small tag: add new
  news there. `AwayReport.cs` draws it, on the keep doors and in the window (`modal.uss`); `node mockups/welcome-back/shot.js check` lays it out
  with the game's USS in every state and screen size and lists what doesn't fit.
- **Action queue** (`Core/Queue`, `Game.Queue.cs`, `Game.QueueGoals.cs`, `QueuePanel` + `QueuePanel.Editor.cs`): "+ Queue"
  on any node, recipe or monster adds a step. Each step has a **time cap** (default 1 h; −/+ in 15 min under an hour,
  then 1 h; Max fills the free time) and a **goal** (`QueueLimit`), and ends at whichever comes first: Time only;
  Level N (skills); Count: N actions/kills, N of an item gained (`Gained`, any item: the editor's "Any item…" picks from
  everything you have found) or N of an item used up (`Used`, processing); Until found: N of an item, or any gear
  piece (`QueueEntry.AnyGear`), optionally "only if new to me" (one-of-a-kind items always are; a step whose item you
  own is skipped). Items count only when the queue's own action gains or uses them (`Game.queueCounting`, set around
  the action's tick and clicks; `GainItem` and `TakeInputs` report to `QueueGained`/`QueueUsed`), so sales, foremen
  and plots don't. The whole queue fits in its hours (`Game.QueueCapMinutes`: 4, plus hours
  bought with coins up to 24, `GameRules.QueueHourCost`; saved as `queueHours`): what's left of the running
  step plus every waiting step's cap. Steps planned past a smaller cap keep their time. "+ Queue" shortens a step to fit, or refuses when full. A step also ends if its
  action stops (out of materials, knocked out). Then the next step starts. `Game.QueueStopSeconds` estimates a goal
  at today's speed (combat: `CombatFormulas.SecondsPerKill`; theft: each crew member's own swings, stuns and knockouts;
  a level: your own actions only; finds: the average wait, with `QueueFindOdds` /
  `QueueFindSeconds` for the chance within a time, Poisson); the timeline, row estimates, "Fit goal" / "For 90%"
  (`FitQueuedTime`) and warnings such as "Level 99 needs about 6d 2h; this step ends after 3h" use it. Steps that
  can't start are skipped with a message. Stop or starting something by hand pauses the queue. It runs offline and
  is saved (`item`, `onlyNew` on each step).

### Economy
- **Money & shop**: coins come from selling items (Shop → Sell items only: pick an item tile, then set the amount on its sell card and press Sell; the bank has no sell buttons). The coin counter is in the
  top bar only. Shop → Skills sells, per skill (combat skills: Training and their training gear), the skill's next rank, then three groups: **Upgrades**
  (tools, encyclopedia, thrift, surplus; Training for combat), **Crew** (workers, foreman) and **Gear** (outfit, gloves, training gear). Supplies holds only consumables (things used up); gear always sits with its skill:
  - **Workers**: 2nd (level 60, the Master rank, 50K), 3rd (level 70, 100K), 4th (level 80, 150K) and 5th (level 90, 200K). Each extra
    worker adds 1x progress, so 5 workers is 5x speed, but **workers add items, not XP**: only your own actions
    (`SkillAction` member 0) give XP and proficiency XP, all of it, so XP per hour is what you'd earn alone (they alone spend
    totem and potion charges too). `Game.XpShare` (1 / `SkillBoosts.WorkerPower`) is the average over the crew's actions. Each one appears in the work scene with their own target
    (tree, rock, anvil...); lanes spread evenly across the strip (`WorkScene.PlaceLanes`). In portrait a crew
    that doesn't fit shows only you (or the foreman) and the first worker, with a "+3 WORKERS" tag for the rest (`WorkScene.ShowLanes`).
  - **Tools**: bronze (level 10, 500 + 25 bronze bars), iron (level 20, 2.5K + 50 iron bars), steel (level 40, 10K +
    100 steel bars), duskite (level 60, 50K + 200 bars) and starsteel (level 80, 200K + 400 bars), bought in order,
    +10% speed each. Every tier you own stacks: all five is +50%. A new tier is a row in `ContentDb.Upgrades` plus its colour in `METALS`
    (`art/shop.py`) and `AXE_METALS` (anim.py). Cards show the bars you have / need (`UpgradeDef.Materials`). The scene's axes show the best tier.
  - **Encyclopedia**: repeatable, +5% speed per level, up to 20 levels, ×1.35 cost per level (starting at 500).
  - **Melee / Archery / Sorcery Training** (combat's only shop lines, `ContentDb.Training`, the same for every style):
    encyclopedia for that style, +5% attack speed per level (`CombatFormulas.AttackSeconds`), so 20 levels halve the swing time. Hitpoints trains at half Melee's XP.
  - **Thrift / Surplus** (processing skills only): repeatable, 10 levels, ×1.6 cost
    per level. Thrift (level 10, from 5K) +2% chance per level to keep a recipe's materials; Surplus (level 25, from
    8K) +2.5% per level to double the output. Both add to proficiency's chances (Thrift in `Game.KeepChance`, Surplus in `Game.ExtraChance`).
  - **Endless late-game lines** (no level cap: `UpgradeDef.Endless`, MaxLevel = `GameRules.EndlessMaxLevel`; prices in
    `GameRules`, capped at `MaxUpgradeCost`). Each opens once a line is finished (`Requires`, with `RequiresMaxed` for a
    repeatable): **Treatise** (`<skill>_treatise`, Efficiency kind, after Encyclopedia/Training 20) +2% speed a level,
    1M ×1.18; **Crew drills** (`<skill>_drill`, `UpgradeKind.Drill`, after the fifth worker; not Farming) each hired worker
    makes +5% a level (`SkillBoosts.HiredPower`; XP share still 1 / WorkerPower), 2M ×1.25; **Abundance**
    (`<skill>_abundance`, Surplus kind, processing only, after Surplus 10) +1% double output a level, 2M ×1.2. The shop
    and wiki show "Level N" for them, never "N / max".
  - **Overtime** (not in the shop: a small worker button in the bottom-left corner of the skill's work scene, shown once a
    worker is hired, opens a popup; `OvertimeWindow.cs`, `Game.BuyOvertime`): pay for 1 h shifts (up to 8 h booked;
    Max books as many as fit and you can pay, `Game.OvertimeMaxShifts`). While it runs the button goes gold with the time left beside it. Each hired worker works +50% faster, so 5 workers count as 7. A shift costs 3% of what
    that skill's workers cost to hire (1.5K with only the 2nd, 15K with all four). It only runs down while that
    skill is trained, offline too (`SkillAction.Tick` splits the tick where it runs out). Saved as `"overtime"`
    (additive). Tuning in `GameRules.Overtime*`.
  - **Temp worker** (`Game.TempWorker.cs`, `TempWorkerWindow.cs`): the same corner button shows from the Practitioner
    rank (level 40 in a skill without ranks) while nobody is hired, and opens the Temp Worker popup instead of
    Overtime. Booked in 1 h steps up to 8 h like overtime; an hour costs `GameRules.TempWorkerCostPerLevel` (15) ×
    skill level. `SkillBoosts.Temp` adds one worker to `WorkerPower` and a lane to the scene (`SkillBoosts.Crew`), but
    `Hired` stays 0 (farmhands, the foreman and overtime ignore it). Runs down while the skill is trained, not on
    plots or pens (`Game.CrewTimeLeft` / `SpendCrewTime`). Hiring the first worker (`Game.Buy`) ends it and refunds
    the coins its time left cost (`GameState.TempWorkersPaid`, shrunk as the time is used). Saved as `"tempWorkers"`
    (`left`, `paid`; additive).
  - **Foreman** (gathering skills with a node a foreman can work: Woodcutting, Mining, Fishing, Foraging, Hunter, Sailing (First Mate), Cartography (Head Scout); not Thieving, Farming or Husbandry; level 60 (Master),
    50K, after the 2nd worker; `Game.Foreman.cs`): buy it in the Shop, then pick a node on the foreman bar under the skill's work scene (`ForemanBar`) and the crew
    keeps gathering there whenever you're not training that skill (idle, other skills, combat, offline). Fixed 25% of
    your speed on that node (`GameRules.ForemanRate`, workers/tools/encyclopedia/overtime counted), items only: no XP,
    proficiency or pets. Overtime runs down at 25% while only the foreman uses it. Ticked from `Game.Tick` for exactly the
    time each action step ran, and `Game.Tick` stops the action at each foreman trip (`TimeToForemanEvent`) so what
    they bring is banked at the right moment; they roll on their own `Game.ForemanRng`. So big ticks match small
    ones, even when a foreman feeds your food or a recipe. Saved as `"foremen"` (additive): node + trip timer per skill. The node card shows "FOREMAN"; the offline
    report counts trips. Work scene: while the foreman works and you're elsewhere, they stand in your place with a
    clipboard (`Anim/foreman_idle`, pointing on each trip with `foreman_point`, drawn by `foreman_clips` in anim.py)
    and the hired workers swing at the foreman's pace (`Game.ForemanProgress01`). Clicking the scene takes over.
  - Speed = workers (overtime counted) × (1 + encyclopedia) × (1 + tools). This divides the action time, so it also applies offline.
    Only workers' share is items-only (see Workers). Pets and wish orbs roll on real time spent, so speed doesn't change how often they come.
- **Bank tools**: a totals strip (items, value, locked) in the header; search, sort chips ("Your order", Name, Value,
  Count, Category) and, after a thin rule in the same strip, a "Skilling" filter chip (only outfits, skill gloves, jewellery, stealth items and relics,
  `Game.IsSkillingItem`; narrows whatever tab is open, not saved) over the grid; a lock toggle and a placeholder toggle per item (padlock top-left, bookmark bottom-left on its tile; ghost tiles skip the bookmark). The
  detail card shows the count on the item's icon; "Where to get it" and "Used for" are folds on it, closed for each item you pick (`BankPanel.SectionFold`, not saved). **Tabs**: "All" plus up to `Game.MaxBankTabs` player tabs
  (`State.BankTabs`, saved as `"bankTabs"`), made with "+" (type a name, click an item in the bank for its icon) and
  dragged to reorder; "Edit tab" renames, re-icons or deletes one (its items go back to untabbed). **Slots**: each
  tab keeps its items in order, and the untabbed ones are `State.BankOrder` (`"bankOrder"`); All shows every tab's
  slots, then the untabbed ones. `Game.NormalizeBank` gives new items a slot at the end of the untabbed ones. With
  "Your order" sorting, drag a tile onto another slot (any tab), onto a tab to file it there, or onto "+" to start a
  tab with it (touch: hold the tile first). **Placeholders** (per item, off by default; `State.BankPlaceholderItems`,
  saved as `"bankPlaceholderItems"`): an item with its placeholder on keeps its slot as a ghost tile when it runs out
  and refills it when it comes back; turning it off in the item's card clears the ghost. Old saves' single
  `"bankPlaceholders"` switch becomes per-item placeholders for the ghosts they had.
  Locked items can't be sold anywhere. "Sell all unlocked" in Shop → Sell (`Game.SellAllUnlocked()`) sells
  everything else except coins, items worth nothing, one-of-a-kind finds (`ItemDef.Unique`: wish orbs, stealth gear,
  relics, tier 0 weapons), your combat food and tea, and potions on the belt
  (`Game.SellsWithAll`); it asks once (click again within 4 s) unless that's turned off in Settings. Locks are saved (`"locked"`).
- **Trading Post** (`Core/Shop/TradingPost.cs`, `Game.TradingPost.cs`, `TradingPostPanel`, `trading.uss`;
  mockups/trading-post-rework, option A): opened by exploring the Cartography point of interest `TradingPost.PoiId` (`Tutorial.Trading`
  shows its sidebar entry under Activity and its More tile). `TradingPost.Build` makes one stall per gathering/processing
  skill from the content: an item goes to the skill of the lowest-level node whose main output it is (cargo, `OneOf`,
  quest nodes, coins aside), if it's a Resource, Bar or Food with a value and not unique. Every good can be sold, at
  `TradeBuyMarkup` (2×) its value, rounded up, but only while it's in the stall's rotating pick: every
  `GameRules.TradeRotateHours` (4) hours of local time (`TradingPost.WindowOf`) each stall offers `TradingPost.Offer`, a
  seeded random third of its goods (`TradeOfferShare`, at least `TradeOfferMin` = 3), the same for everyone. Each offered
  good has a stock of what its node makes in `TradeStockMinutes` (30) at base speed, rounded to tens, reset with the
  pick and never backwards (`TradeState.Window`); bought goods go straight to the bank (no `ItemGained` stat, no
  queue counting). Selling to a stall pays `SellPrice` (the coin blessing included) +`TradeSellPractitioner` (25%) or
  +`TradeSellMaster` (50%) by your rank in its skill (`TradingPost.RankOf`: the rank you hold, or the level in a skill without
  ranks). `TradeSellAll` sells a stall everything it buys that `SellsWithAll` allows (not locked items, combat food, tea). Test `TradingPostNoProfitLoop` keeps every buy price above the best sell-back. Saved as `"trading"` (restock window and
  bought counts; additive; an old `"day"` save loads with full stock). Stats: `trade.bought`, `trade.coinsSpent`, `trade.bonusCoins`. Dev panel (F1), Progress: "Open the Trading Post"
  (`Game.DevOpenTradingPost`: charts and explores its site, no reward).
  The page: a hanging sign per stall (its tag: what it pays you over the shop) over a market stall in the skill's colour, art `Tools/ArtGen/art/stall.py`
  (`Art/Ui/stall_*`). `TradingPostPanel.Stall.cs`: goods for sale in crates (three, two or one of it as the stock falls, then SOLD OUT) and
  your items on the shelf under them, on name tags with what they pay for all of it; the shelves scroll as one list, sliding under the awning; your rank is on the counter. How many fit a
  row follows the width; big crates only when six or fewer fit one row. `TradingPostPanel.Deal.cs`: the picked good's card in the Shop's Skills card
  look, five amounts as piles (selling: 10, 100, Half, Keep 1, All) or Custom, kept from good to good. When the pick sells out the next one is picked.
  `TradingPostPanel.Booth.cs`: the merchant at his counter over that card (the counter's front), the pick beside him: a loop per look in two shapes (wide, `_slim` on 4:3
  screens; none upright), `Tools/ArtGen/art/living_booth.py`, `trading_booth_living_<look>`, played by `LivingLooks` at any
  graphics setting (Reduce motion holds it still). `trading.uss` shows it at 3 px a pixel (a core test compares the sizes). With living light backdrops on,
  the market shows behind the page (`PageScene`, see Art); nothing on it is frosted.
  Upright (`TradingPostPanel.Market.cs`, mockups/trading-post-skills) there are no signs or merchant: `LayPage` shows For sale (a small stall per skill,
  `MakeKiosk`; a tap opens the stall), Your items (`FillWall`: every stall's goods of yours, best rate first, the shop's price behind a fold, over the
  deal card) or a stall with a back button.
- **Gathering yield** (**off for now**: `GameRules.GatherYield`, `ContentDb.GatherPrices` / `GatherYields`): one
  gathering action gives one item and raw materials keep their written prices. It's a dial: raising `GatherYieldLow` /
  `GatherYieldHigh` / `GatherYieldCoal` multiplies every guaranteed Woodcutting, Mining, Fishing or Foraging drop,
  divides the raw price to match, and scales side sources to keep their shares. Content is written at ×1. Test:
  `GatherYield`.
- **Exchange** (**off**: the Trading Post replaced it, and it has no panel; its code and save fields are still there: `Core/Exchange/Exchange.cs`,
  `Game.Exchange.cs`): a simulated market for the main output of every level 1 gathering node. Price = SellValue × a
  market multiplier (0.6–1.6, a pure function of item and time, so offline and reloads agree) × your trade pressure
  (fades over time). Buying costs 15% more and never less than the bank's sell price; 500 stock per item, refilling over
  4h, with random shortages. The clock can't be set back for an old price (`GameState.MarketUtc`). Saved as
  `"exchange"`/`"exchangeTaken"` (additive). Details in the code's comments.

### Combat and gear
- **Combat**: idle. Trains the style you fight with (accuracy and max hit) + Hitpoints. Auto-eats the chosen food.
  HP is 100 + 10 per Hitpoints level above 1 (`GameRules.StartingHp`/`HpPerHitpointsLevel`) and never regenerates on its
  own: you heal by eating, Mint Mending or lifesteal.
  - **Styles** (`CombatStyle.cs`): your weapon picks one. Sword = **Melee** (2.4 s attacks), bow = **Archery** (2.0 s,
    ×0.85 max hit, accurate), staff = **Sorcery** (3.0 s, ×1.25 max hit, hits hard); no weapon = Melee. Damage per second
    is about the same (`Tools/Balance` prints a Styles table). Monsters roll against your **combat level** and gear defence,
    whatever you hold.
  - **Weaknesses** (`MonsterDef.Weakness`, `CombatStyle.IsWeakTo`): every monster is weak to one style; fighting it with
    that style gives +15% accuracy and max hit (`GameRules.WeaknessBonus`). No resistances: other styles fight it as
    usual. The wiki lists it both ways (monster cards don't show it).
  - **Combat level** (`CombatStyle.Level`): 40% best style + 15% each other style + 30% Hitpoints (1-99). Each
    monster has one too (`MonsterDef.CombatLevel`, mean of Attack and Defence); cards colour it by
    `CombatFormulas.MatchupOf` (at or below yours / up to 10 above / beyond). Weapons and style armour need their own
    style's level; any-style pieces (jewellery) need your best style (`CombatStyle.BestLevel`).
  - **Ammo** (`Arrows.cs`: `Ammo.Problem`, `Game.AmmoProblem`): Archery and Sorcery can't attack without it, except with
    a tier 0 weapon (`EquipStats.NoAmmo`: no ammo used, no ammo bonus); Melee needs none. `StartCombat` refuses with the reason, and a fight that runs out stops with it (a toast; the queue moves on),
    live and offline alike. Ammo is used hit or miss, after the damage roll. A horn weapon (`EquipStats.FreeAmmo`) rolls each time to use none
    (`Stat.AmmoSaved`); it still counts as holding ammo, so its bonus stays.
  - **Stances** (`Stances.cs`): picked per style in the Combat panel's Style popup (the loadout bar's Style button). Melee: Faster (quicker, weaker),
    Stronger (slower, harder), Cautious (+25% defence, only attacks after each enemy attack, 15% less damage). Archery:
    Quick shot, Precision shot, Sniper shot (enemies attack 30% slower, you 15% slower). None picked = plain attacks.
  - **Spells** (`Spells.cs`, `ContentDb.MagicSpells`): what Sorcery attacks with. Pick one on the Combat panel (shown
    while a staff is worn); with none picked, starting a fight picks the best one the bank has glyphs for
    (`Spells.BestCastable`). Each attack uses its glyphs and adds a flat max hit (before ×1.25 and talents) and
    accuracy bonus. 12 spells, one per glyph: Air Bolt (1, +4/+4, 1 air) to Soul Surge (90, +56/+32); each uses one
    glyph of its element plus one supporting glyph. Saved as `combat.spell`.
  - **Arrows** (`ItemDef.Arrow`, `ContentDb.ArrowRecipes`, `GameContent.ArrowList`): what Archery shoots. A bow fires
    the best arrow in the bank your Archery level allows, or the one you picked while it lasts (`Arrows.Firing`, `Game.SetArrow`), one per shot, adding max hit and accuracy
    like a spell. 8 tiers made in **Fletching**: Wooden (1, +3/+3; Fletching 1 from a log and a feather, 5 per action) to
    Elderwood (90, +54/+30); metal tiers take a bar, a log and 2 feathers for 10. Bonuses track the spell of the same level, so
    Archery and Sorcery stay level. Barbed arrows (60, 75, 90; a Hunter's fang in place of the bar) are softer, but each hit bleeds
    `ArrowDef.Bleed` of its damage more over `GameRules.BarbSeconds` (`CombatAction`, on the same tick as Rend). The Combat panel's Gear popup shows
    the arrows (and how many) while a bow is worn; a click picks one. Saved: only the pick (`combat.arrow`).
  - **Skill trees** (`Talents.cs`): shown as a tree on the Melee, Archery and Sorcery pages' Skill tree tab (`SkillTreeView`,
    in `StylePage` with the Abilities tab; empty sockets are look only), and as a popup with the same view (`SkillTree.cs`) from the Style popup in Combat. One per style, 9 talents in three
    columns, 5 ranks each, plus **side nodes** (`TalentDef.Side`: a diamond left or right of a talent, needing 3 ranks in it): Archery's Recover Arrows
    and Sorcery's Spare Glyphs (`TalentEffect.FreeAmmo`, 14% a rank; it adds to horn weapons and the Staghorn set, `GameRules.MaxFreeAmmo` 90% in all). A style earns 1 skill point every 3 levels (33 at 99, against 45 ranks). A talent needs
    3 ranks in the one above it. Effects: accuracy, max hit, evasion, attack speed, critical hits (150% of max hit),
    lifesteal, food healing (Second Wind, Field Dressing, Meditation), double loot, XP. Only the tree of the style in use applies. Reset is free
    (`Game.ResetTalents`). Saved as `"talents"` (additive, no version bump). Works offline (same code path).
    Hitpoints has one too, the **Survival tree** (`Talents.HasTree`, `Talents.Survival`): always on, shown on the
    Hitpoints page (a `StylePage` with no Abilities tab; the `VitalsCard` popup opens from the tree head's left button). Its effects (max HP, damage taken, Last
    Stand, food healing, Light Eater, knock-out, auto-eat line, after-kill eating (Steady Breath), Undying) are rules in `PlayerHealth`, which takes
    `GameContent` for them; `CombatAction` applies damage taken and Undying (once per monster, not saved).
  - **Abilities** (`Combat/Abilities.cs`, `Game.Abilities.cs`, `ContentDb.MeleeAbilities` / `RangedAbilities` / `MagicAbilities`,
    drawn by `AbilitiesCard` + `.Drag`):
    landing hits gives the style **proficiency** (1-99 on the skill XP table, `GameRules.ProficiencyPerDamage` per point
    of damage; only styles with abilities). Proficiency unlocks 7 abilities per style (at 5, 15, 25, 30, 45, 60, 80) and
    rotation slots (2, then 20, 50, 90). The player switches
    them on (`SetAbilityOn`; unlocks are only announced, `StyleProficiencyLevelUp`) and orders them (`MoveAbility`; drag and drop uses `PlaceAbility`: swap, take the slot, or go last).
    In a fight (`CombatAction.PickAbility`) the first ready one fires on your swing, else a plain attack; Riposte fires
    after the enemy misses, Execute only under 25% HP. Kinds: Strike, Stun (skip the next enemy attack), Bleed (damage
    over time), Flurry (several hits), Riposte, Execute, BattleCry (accuracy and max hit for a while), SureHit (can't miss),
    Mark (no attack; more damage taken for a while), Haste (the next few attacks come sooner), Shield (a ward absorbs
    the next hits), Drain (heals `GameRules.DrainShare` of the damage). `AbilityDef.Ammo`: arrows or spell casts an
    ability uses (`CombatAction.UseAmmo`; Melee 0). Cooldowns, bleed, stun, mark, haste and ward aren't saved. Kill-time and food estimates add `Abilities.DamageBonus` and `SkipShare`. Saved as
    `"abilities"` (proficiency per style, rotation per style; additive). Shown on each style's page (Abilities tab, `AbilitiesCard`:
    the rotation strip over the ability chain, a sideways `Carousel` of tiles in proficiency order with the slot unlocks
    (`.Chain`); ammo chips for Archery and Sorcery; drag onto rotation slots (`.Drag`) with its animation (`.Fx`);
    proficiency bar and popup), the Combat panel (rotation) and the fight
    scene (cooldowns under your nameplate; stunned/frozen, bleeding/burning and marked tags on the enemy; ward and
    Barrage on yours).
  - **The Reaper** (`Combat/Reaper.cs`, `Game.Reaper.cs`, `ReaperUi.cs`): a combat death brings him (thieving
    knock-outs don't). Wearing gear (pockets don't count): he waits (`Reaper.Awaits`, saved offer of what you wore)
    and `StartCombat` refuses until you give him one piece (`Game.GiveToReaper`; taken off if worn, or from the bank,
    or out of the loadout holding it).
    It goes to his Keep; buy it back for `Reaper.Toll` (25% of sell value, min 10g, `Game.ReclaimFromReaper`; not
    counted as obtained). If nothing offered is left (sold), `AcceptReaperMark`. Wearing nothing: the **Reaper's
    Mark**, −50% combat XP (`AddXp`) for 600 s of fighting (only `CombatAction` time runs it down; a new Mark restarts
    it). Offline deaths are in the report ("The Reaper awaits…"); his popup opens by itself once the report and the
    keep doors are gone, and the Combat panel's Reaper card has Face the Reaper, his Keep and the Mark's time left.
    Saved as `"reaper"` (additive). Tuning in `GameRules.Reaper*`. Dev panel (F1): "Instant death" (`Game.DevDie`, the
    real death in a fight, anywhere else too) and "Instant Stature death" (`Game.DevStatureKnockOut`, a thieving
    knockout; only while pickpocketing).
  - **The Reaper's Hall** (`Combat/ReaperHall.cs` offers and rules, `Game.ReaperHall.cs`, `SaveSerializer.Hall.cs`,
    `Panels/ReaperHallPanel*.cs`, `hall.uss`): open once the quest `beyond_the_tear` is done (`ReaperHall.Open`). `CombatAction`
    calls `HallKill` (souls, `SoulsFor` = armour tier, min 1; counts the Mark down), `HallDrops` (the marked monster's
    rare drops ×`HallMarkDropFactor`) and `HallBorrowTime` (after Undying); `ReaperVisits` checks `HallWard` first
    (`ReaperVisit.Warded`). Hunger's time runs in `ReaperMarkTick`. Relics: `reapers_scythe` (item), the `gravecloth`
    outfit (locked until bought: `ReaperHall.OutfitLocked`), `frame_grave` (`Cosmetic.HallOnly`, not sold for coins),
    `pet_lantern_shade` (`Pet.AllCombat`: no skill, adds to every combat style). Saved as `"hall"` (additive). Tuning
    in `GameRules.Hall*`. Dev panel (F1): "Open the Reaper's Hall" (`Game.DevOpenHall`, finishes the quest) and
    "+10,000 souls" (`Game.DevGiveSouls`, not counted as earned).
    The page (mockups/reaper-shop) is the Shop's layout in black wood, bone and iron, art `Tools/ArtGen/art/hall_pieces.py` (`Art/Ui/hall_*`, only
    these: `artgen.py hall`). `ReaperHallPanel.Cabinet.cs`: the shelves (Boons and Protection, Relics, his Keep behind bars, on more shelves as it
    fills) and the base; `ReaperHallPanel.Counter.cs`: the picked thing on his counter, its card, and where everything goes. It follows
    his room (`living_crypt.py`) at every page size, lit or not: with living light off, a still of the counter (`hall_counter`) hangs over the card.
    Upright (`ReaperHallPanel.Lines.cs`) there is no counter: the cabinet takes the page and holds lines, and the card opens as a popup.
  - **Slayer** (`Combat/Slayer.cs` rules, `Game.Slayer.cs`, `SaveSerializer.Slayer.cs`, `Panels/SlayerPanel.cs`, `slayer.uss`;
    mockups/slayer): a combat skill with no nodes. `SlayerState` holds the poster you work on (`Current`), the `Board`, the
    `Picked` one, points and torn targets. `SlayerCheck` posts what's missing from `Slayer.Targets` (monsters with
    `MonsterDef.TaskKills` in open areas, the `SlayerPool` toughest within reach; dungeons from `SlayerDungeonLevel`).
    `CombatAction` calls `SlayerSwing` (time and the pet), `SlayerKill` (XP, `SlayerXpPerHp`), `SlayerRun` and, for a hunt started
    with `StartSlayer` (`ForSlayer`), `SlayerFollow` (on to the next poster). Its rolls use `SlayerRng`. The charm is
    `EquipStats.SlayerDamage`; the outfit `Cosmetic.SlayerOnly`. Saved as `"slayer"` (additive). Tuning in `GameRules.Slayer*`.
    Why a target is wanted: `SlayerReasons` (the lines, by target; a poster saves its line's key, `SlayerTask.Why`, so only add
    at a list's end). Players read the points as `Slayer.PointsName` ("Slayer bounty points") or, where the page says the
    rest, `PointsShort`. Events: `SlayerChanged`, `SlayerTaskDone`. Dev panel (F1): "+500 Slayer bounty points", "Almost finish the task".
  - **Dungeons** (`Combat/Dungeons.cs`, `Game.Dungeons.cs`, `ContentDb.DungeonsContent`; `CombatPanel.Dungeons.cs`, `Scenes/DungeonTrack.cs`):
    a `DungeonDef` is opened by exploring its `PoiId` (`Dungeons.IsOpen`; nothing of its own is saved). A run is one
    `CombatAction` (`StartDungeon`) whose `Monster` changes from fight to fight; after the last one `OpenChest` pays `Chest`, or
    `SmallChest` below `BossSlayerLevel`, raises `DungeonCleared` and the next run begins. Its monsters are in `MonsterList` but in
    no area (`GameContent.DungeonOf`). In the queue a step can be a dungeon (`QueueEntry.DungeonId`, counted in runs). The scene,
    backdrops and living light go by the dungeon's id, like an area's. Dev panel: "Open the dungeons".
  - **Areas** (`Combat/Areas.cs`, `ContentDb.CombatAreas` in `ContentDb.Monsters.cs`, after the monsters): you start in town and travel outward. Each area
    opens after N kills of any monsters in the area before (`AreaDef.UnlockKills`); leagues from town are flavour.
    Training Yard (Straw, Wooden and Armoured Dummy: barely hit back, low XP; 20 dummy kills open) → Town
    Outskirts (Chicken, Cow, Goblin) → Forest Road (Bandit, Wild Ox) → Old Barrow (Skeleton, Barrow Viper) → Troll Hills (Troll, Giant Spider) → Wyvern Crags
    (Wyvern, Snow Wolf, Harpy) → Deep Quarry (Stone Golem, Gem Moth) → Hollow Marsh (Wraith, Will-o'-Wisp) → Frostreach (Frost Giant) → Drake's Spire (Elder
    Drake, Phoenix) → Astral Rift (Rift Stalker, Astral Titan; combat 93/98); 25 kills each after the yard. From the Goblin on each monster suggests an armour tier (`MonsterDef.ArmourTier`, `ArmourTiers.cs`, 1-10; your tier is the average of helmet, body and legs, never gloves and boots): a label only, shown as "TIER N" on the portrait; gear stats and the eat cap decide the fight.
    The Rift (and Mining's Rift Vein at 90) gives astralite ore, rift hides (Hunter's Rift Bison too) and rift cocoons (Foraging's too), for the gear worn at 90, and drops a Riftwalker's Ring and a Titan's Heart (jewellery worn at 90).
    `Game.StartCombat` refuses a locked area (the queue warns and skips it; daily kill tasks only pick open areas).
    Open areas are saved as `"areas"` (additive); on load, any area you have a kill in or beyond opens, so old saves
    keep what they reached. Combat shows the route as one sideways row: click a stop and its
    monsters slide out from under the route in a box of their own (click it again and they go in, another stop swaps them; `CombatPanel.Route.cs`). Both are solid: never put words straight on the area's scene. Dev panel: "Open all areas". Each monster card shows a tale of the tape
  (you and it: hit chance, damage, speed) and XP per kill; its wiki page shows the time per kill too.
- **Gear** (`Core/Combat/Equipment.cs`): slots Weapon, Shield, Head, Body, Legs, Amulet, Ring, Cape, Ammo, Gloves, Boots and two Pockets (`EquipSlot`). An item is gear when it has
  `ItemDef.Equip` (`EquipStats`: slot, accuracy, strength, defence, and the level needed: weapons and style armour in
  their own style, shields and jewellery in your best style).
  - **Gear ladder** (`GearLadder` test): swords, plate, leather, robes, bows and staves come every 10
    levels (1 to 90), with the same bonus multiple as the plate worn at that level. Only the Astral Bow
    and Staff sit above it, at 95. A worn piece that a level change puts above you stays on until its loadout is next put on, then
    goes back to the bank (`WearGearSet`, toasted).
  - **Style armour**: head, body and legs are made for one style (`EquipStats.SkillId`): plate for Melee, leather for
    Archery, robes for Sorcery. Their accuracy and max hit only count while you fight with that style (`Gear.Counts`,
    `Gear.Totals(c, s, style)`); defence always counts. One tier gives every style the same accuracy and max hit;
    plate has the most defence, robes the least, so an archer in plate is safer but hits less. Shields and the rare
    drops are any style. Hovers and the wiki say which style a piece is for.
  - Accuracy and defence scale your hit and evasion ratings: `(level + 8) × (64 + bonus)`. Strength adds to your
    max hit.
  - **Gear effects** (`Core/Combat/GearEffects.cs`, `EquipStats.Effect` and `EffectValue`): Hunter's capes, boots and gloves have no stats and do one
    thing each, whatever your style: `Haste` (seconds off the wait for the next monster, `CombatFormulas.RespawnSeconds`), `Loot` (double loot), `Ambush` (your
    first hit on a monster at full HP), `Shelter` (less damage taken, with Hardy under `MaxDamageCut`), `Crit`, `Chill` (monsters attack slower; nothing in
    Cautious, where you wait for their swing), `Bleed` (as barbed arrows, added to them) and `Leech` (heals you). `GearEffects.Of` sums what you wear;
    `CombatLoadout` carries it into the fight. The forecasts (time per kill, damage taken) count all but Leech, as they leave out the lifesteal talent.
  - **Armour sets** (`Core/Combat/ArmourSets.cs`, `EquipStats.Set`, `GameContent.ArmourSetList`): a helmet, body and legs that do one gear effect together, on top of
    their stats. The bonus counts while you wear all three and fight with their style (`ArmourSet.Full`; `GearEffects.Of` adds it). Hunter's three (`HunterSets`, worn at
    60, the stats of Starsteel, Stonehide and Mothsilk): Bearhide `Shelter` 8%, Wolfpelt `Crit` 3%, Staghorn `Thrift` 15% (casts that use no glyphs, added to a horn
    staff's). Hovers and the wiki say the bonus and how many of the three you wear. Of two pieces with the same stats, "Equip best" takes the one from a set.
    (Not `GearSets`, the loadouts you save.)
  - **Armour soaks damage**: gear defence D cuts a monster's hits by D / (D + 2 × its combat level)
    (`CombatFormulas.DamageReduction`, `GameRules.ArmourSoakPerLevel`), so a set blocks less against stronger monsters.
    A hit rolls from `MonsterMinHit` (a share of the max: `GameRules.MinHitShareLow` 10% at level 1 to
    `MinHitShareHigh` 40% at 99) to `MonsterMaxHit`, shown as a range on cards and the wiki.
  - **Eat cap**: in a fight auto-eat and Steady Breath wait `GameRules.EatSeconds` (3 s) after the last bite
    (`CombatAction.EatCooldownLeft`), the Eat button only `GameRules.ManualEatSeconds` (1.5 s, `ManualEatCooldownLeft`). Any bite
    starts both waits over. The forecasts below count auto-eat only. So a monster that hurts you faster than food heals wins:
    no armour dies to every tiered monster within minutes, and each tier behind costs more food.
    `CombatFormulas.OutpacesFood` (Deadly tag) is true when food can't keep up on average, or when its hits between two
    bites take you from the eat line to 0 too often (`BurstMargin` standard deviations); `IsDangerous` still warns when
    one hit can finish you from the eat line. `AnHourAtItsTier` fights every monster for an hour to check.
  - **An armour set is five pieces** (`ContentDb.SetDef` 3, 8, 5, 2, 2: head, body, legs, gloves, boots; the `SetsHaveGlovesAndBoots` test). Gloves and boots take 1 bar, hide or
    fabric and have defence alone. They carry their set's `ArmourTier` (`ArmourTiers.HasTier`), but only head, body and legs count towards yours (`ArmourTiers.Counts`).
  - Smithing makes a sword, gauntlets, helmet, boots, shield, platelegs and platebody in copper, bronze, iron, steel, titanium,
    duskite, starsteel, starforged, aurorite and astralite (armour tiers 1-10, worn at 1, 10, 20 ... 90; Smithing from
    wear + 2, astralite 95-99 from the Astral Rift's ore). Leather and robes match the plate worn at their level. Rare monster-only pieces: Bone Helmet (Skeleton), Troll Club (Troll), Wyvern Scale Shield (Wyvern),
    Golem Helm (Stone Golem), Wraith Blade (Wraith), Frostplate Body (Frost Giant), Drakefang (Elder Drake).
  - Crafting makes **leather** (Archery: coif, gloves and boots 1 hide, chaps 2, body 3, + 1 Thread from flax) in Leather, Hard Leather,
    Snakeskin, Pigskin, Crocskin, Frostfur, Stonehide, Shadowhide, Mammoth and Rifthide (wear 1, 10 ... 90;
    Crafting 6-96). **Basic gear comes from skilling, and combat only adds to it** (the owner's rule): one animal a tier, a Hunter beast that opens around the wear level and a
    monster that drops the same hide slower (`ContentDb.LeatherTiers`; the `LeatherTiersAndHides` test). Drops only one monster has are kept for later gear with effects. And **robes** (Sorcery: hat, gloves and boots 1 fabric, bottom 2, top 3,
    + 1 Thread, no glyphs) in Linen, Cotton, Wool, Thistledown, Lotus, Sea Silk, Mothsilk, Nightbloom, Emberweave and Astral, worn at 1, 10 ... 90, made at the leather's
    Crafting level and XP of the same tier (6-96), with 60% of plate's defence at tier 1 rising to 80% from tier 5.
    One fabric a tier, all woven by Crafting from a fibre (`RobeTier.Fibre`; the `RobeTiersAndFabrics` test): Foraging's flax, cotton, thistledown, lotus stems, moth
    cocoons, nightbloom and rift cocoons, Husbandry's wool, Fishing's clam beards and Farming's ember cotton. A monster around the wear level also drops some of each fibre (the drop curve, CONTENT_RULES). Saves before v32 had Troll Hide, Wyvern, Drakehide, Shroud, Spider Silk, Harpy Feather, Wispweave and Phoenix sets: each became the new set of its tier (`SetsFromSkilling`). Before v33 Hunter's Mirecroc Boots were Crocskin Boots, now that set's own (`MirecrocBoots`).
  - Bows take two skills: Crafting carves an unstrung bow (8 logs + feathers), Fletching strings it with a bowstring.
    Staves too: Crafting carves a blank staff (8 logs + bones), Inscription writes glyphs on it. One of each per wood, a wood for every ten levels (`ContentDb.WoodWeapons`; the `WoodWeaponTiers` test):
    wear at Archery / Sorcery 1, 10 ... 90. Hickory (30), mahogany (50) and ebony (70) are for these alone: no totems, pyres, planks or arrows. Each log has a tree and a monster around that level. The
    Astral Bow and Staff (worn at 95, above every other piece) are elderwood + 3 astralite bars (Crafting 97/98, then Fletching 97 or Inscription 98 with 12 soul glyphs). Before
    those, a Crude Bow (Unstrung Crude Bow from 4 normal logs, + a bowstring) and Crude Staff (4 normal logs, Crafting only), all at
    level 1 and worn at 1, let a new player try Archery or Sorcery straight away. Goblins sometimes drop a Wooden Bow, Bandits a Wooden Staff.
    **Tier 0 weapons**: Oddly-Shaped Bow (Archery), The Stick You Found As A Kid (Sorcery) and Undeniably Legendary Heroic
    Item (Melee), each a 2% drop from the Training Yard dummies, one of each (`Unique`), never crafted, worn at 1; they
    need no ammo and get no ammo bonus (`EquipStats.NoAmmo`).
  - Worn items leave the bank, so they can't be sold. Equip from the bank's item detail. `Game.EquipBest` (no button
    since the Equipment restyle; kept for code and tests) picks the best `Gear.Score` per slot that your levels allow, armour scored for the style of your weapon;
    a worn weapon is only swapped for one of the same style, and empty hands only take a weapon whose arrows or glyphs
    the bank holds; a piece with an effect only makes way for more of the same effect, `Gear.Beats`). Click a slot to take the item off.
    A slot shows a small green ◆ when the bank has something better. Saved as `"equipment"` (additive, no version bump).
  - **Gear sets** (`Combat/GearSets.cs`, `Game.GearSets.cs`): each skill with nodes, and each combat style (Melee,
    Archery, Sorcery: keys are the style skill ids, `GearSets.IsCombat`), keeps its own gear in 3 loadouts. A style's
    weapon slot only takes that style's weapons (`Outfits.WrongSet`). The style you fight with is `GameState.CombatStyle`
    (saved as `combat.style`; `Game.CombatSet` = its set): `UseStyle` (the Combat panel's style tabs) switches it and
    puts that style's loadout on (adding the bank's best weapon if it has none); equipping another style's weapon
    switches to that style's set first. Old saves' single "combat" set is split by each loadout's weapon style at load
    (`Game.SplitLegacyCombatSet`, in `NormalizeGearSets`: it needs content, so no version bump). Starting an action puts on its skill's set in that set's active loadout
    (`Game.WearGearSet`, from `SetAction`; `StartCombat` puts on `CombatSet`): what you wear stays held by the loadout you had on, and the new one's held items are worn (no bank trip). Loadouts you don't wear hold their items out of
    the bank (so they can't be sold; `Game.HeldCount` counts them as owned for the outfit and glove shops). A set used
    for the first time starts empty. The pockets (totems) aren't in sets. The worn loadout always equals what you wear (synced
    in `Equip`/`Unequip`); a held piece you can't wear (gone from the game) goes back to the bank when its loadout goes on, and is toasted. The Gear
    window opens on the worn set and has a chip per set and per loadout; for the picked slot it shows only what's in it
    (Take off, or Remove for a loadout you don't wear, `SetLoadoutItem`). An empty slot also lists the bank's items that fit it (best first) with Equip; a taken one shows just its item. `Game.PreviewGearSet` runs read-only code as if a set were worn
    (`PreviewLoadout`: one loadout of it): the Combat panel always shows the combat set (odds, style, gear) while you're
    skilling, and its Gear popup (the loadout bar's Gear button) shows the loadout tab picked, with a slot picker from the bank (`SetLoadoutItem`; a taken slot shows only its item and Remove). The bank's Equip
    has a set and loadout picker (`Game.EquipTo`): the worn loadout wears it now, another takes it out of the bank and holds it. Saved as `"gearSets"` (worn key + sets; old saves adopt what's
    worn as the set of what they're doing, or Combat; v12 made other loadouts take their noted items out of the bank,
    dropping any the bank lacked). A skilling outfit or skill gloves in another set goes back to the bank on load.
  - **Skilling outfits** (`Items/Outfits.cs`, `ContentDb.SkillingOutfits`): one per gathering/processing skill
    (Lumberjack, Prospector, Angler, ...), 25K in that skill's shop page (`Game.BuyOutfit`, one each, into the bank only (never put on or saved in a
    loadout), counts as obtained). One item that fills head, body and legs (`EquipStats.Covers`, `Gear.SlotsOf`): equipping it empties
    those three slots, taking it out of any of them (or putting something else there) sends the whole outfit back.
    +5% XP in its skill while worn (`Outfits.Bonus` in `AddXp`, counted as `Stat.OutfitXp`). No combat stats; Equip
    best leaves it on. Made to live in its skill's gear set.
  - **Shown while you work** (`Fx/WorkGear.cs`): in a skill's scene you wear its gear set's outfit, gloves and (Thieving) stealth
    head, body, legs, cape and boots, over the default Adventurer look. With any part of another outfit picked in Appearance, that is shown instead. What the
    set holds is `GearSets.Holds`; `PlayerLook` paints it onto the player's clips. Art: `Art/WorkGear/<item>/<clip>` (`art/worn/at_work.py`,
    `python3 Tools/ArtGen/anim.py workgear`, 13 s): an outfit's is the whole clip, any other piece's only the pixels it changes
    (alpha 1 clears one).
  - **Skill gloves** (`Items/Gloves.cs`, `ContentDb.SkillGloves`): one pair per gathering/processing skill, 2M in
    that skill's shop page once it reaches level 99 (`Game.BuyGloves`, one pair, into the bank only; the card shows locked before). Gloves slot,
    only in their skill's gear set (`Outfits.WrongSet`/`SkillOf`), no combat stats. Each has its own `GlovePerk`:
    Woodcutting bird nests, Mining sapphires, Fishing catches already cooked, Foraging no junk, Thieving caught half as
    often, Sailing 15% faster, Smithing +15% keep, Cooking +15% double, Crafting double proficiency XP, Fletching clicks
    push twice as far, Inscription coins worth 25% of what it makes, Farming plots restart 25% grown, Cartography surveys 25% chance to count twice (Devotion, Herblore and Husbandry: see their skills). Rules in `SkillAction` and `Game.Shop.cs`.

### Skills
- **Resource chains**: every product feeds something. Mining, Fishing, Smithing and Cooking are described here.
  - Gathering feeds processing: ores → Smithing bars; raw fish → Cooking.
  - **Food ladder** (Fishing and Cooking at the same level): shrimp (1, heals 28), perch (10, 46), trout (20, 70),
    mackerel (30, 94), salmon (40, 120), pike (45, 140),
    sea bass (50, 150), catfish (55, 170), glimmerfin (60, 180), sturgeon (70, 220), moonray (80, 260); anglerfish
    (Cooking 90, 350; raw only from monsters); dishes Hearty Fish Stew (85, 330), Glazed Moonray (92, 380), Starfeast
    Platter (99, 460). Fishing
    files its spots by water: Coast (shrimp, mackerel, sea bass, moonray), River (trout, salmon, catfish, sturgeon), Lake (perch, pike,
    glimmerfin, Ferry Landing). Late monsters also drop raw glimmerfin, moonray and anglerfish.
  - **Metal tiers**: copper + tin → bronze (Mining/Smithing 1), iron (10), iron + coal → steel (30),
    duskite ore + coal → duskite (50), skyshard ore (Mining 70) + coal → starforged (70), aurorite ore + coal → aurorite (80), astralite ore + coal → astralite (90). Wyverns also drop
    duskite ore; Frost Giants aurorite ore and Elder Drakes aurorite bars. Aurorite is gear-only: no shop tool tier.
  - Bars buy tools: each tool costs coins **and** bars of its metal (bronze 25, iron 50, steel 100, duskite 200,
    starsteel 400 bars).
  - Bars make gear: Smithing turns them into weapons and armour, and gear makes combat faster and safer.
  - Cooked food fuels combat (auto-eat); brewed teas fuel thieving (auto-drink). Combat drops coins and materials: Chickens drop feathers
    and eggs, Goblins drop copper ore and bronze bars, higher monsters drop iron ore, coal, bars and gear.
    Raw fish comes as a small extra from Goblins (perch), Bandits (trout), Trolls (pike) and Wyverns (sea bass).
    Raw meat too: Chickens and Goblins (chicken), Cows and Wild Oxen (a little beef), Bandits (rabbit), Trolls (goat), Wyverns (mutton), Frost Giants (yak).
    Every monster outside the Training Yard also tops up Archery and Sorcery (`ContentDb.CombatSupplies`): arrows of its
    level plus logs or feathers, and glyphs for its level's spells plus bark, silverbark, cotton or cloth.
  - Thieving is the coin skill (and drops bars, food, gems); coins buy workers and encyclopedia.
- **Cartography** (gathering, `ContentDb.CartographySkill`, `Core/Skills/Cartography.cs`, `Core/Game.Cartography.cs`):
  chart the world map (`WorldMap`: a 60x45 grid of terrain letters; the first 20x15 map, Homeland, sits at
  `HomeCol`/`HomeRow` = 20,15 and content names its tiles with `WorldMap.Home(col, row)`; town in its south). Past
  Homeland a tile needs `Cartography.TileLevel` = 40 + 2 per step from its edge (`HomeDistance`), at least its node's,
  and the surveys for that level; `InReach` checks it (`TileLock` says why). Tiles next to charted sea count as in reach
  too (islands). Fog: `Cartography.Revealed` (Homeland, and 3 tiles around anything charted). **The sea**
  (`Cartography.SeaTerrain`, `W` and `I` tiles) is charted by Sailing's `sail_chart_waters` (Skipper; the one survey
  node outside Cartography) into `State.SeaCharted` (saved as "map.sea"); near waters (`WorldMap.NearWaters` = 2 of
  land) by skiff, deep sea (`DeepSea`) needs Captain and Sailing 60. Charting water beside a landmass nothing charted
  touched (`WorldMap.Landmass`) is a landfall (`ActionCompletedInfo.Landfall`, a toast in `GameScreen.Events`). **The edge of the world**
  (`Core/Skills/WorldEdge.cs`, `MapScene.Edge.cs`, mockups/edge-of-world): the ice wall rings the map (rim places are
  map columns and rows past the grid, `WorldEdge.SiteAt`), the firmament lies past it, and The Crack (east, rows
  `CrackFrom`-`CrackTo`) is open sea into the sky. Two nodes with `NodeDef.Edge`: Cartography's `survey_ice_wall`
  (worked from the map; hidden from the Map table) and Sailing's Captain voyage `sail_firmament`; `Cartography.CheckLock`
  keeps them shut until `WorldEdge.Reached` (charted border / charted sea at The Crack). `Game.EdgeTry` gives each of
  your own tries a remark (`ActionCompletedInfo.Remark`, never the same twice running) and the first try its item
  (`EdgeFirst`). The map draws `Ui/world_rim` (`worldmap.py world_rim`, `WorldEdge.Rim` = 4 tiles a side) off the
  canvas's edges, under fog that now covers the rim too, and the camera's bounds take it in; four click strips pick a
  site, the remark shows in a bubble over the pennant (`GameScreen.Events` toasts it when no map is on screen). Save v24
  moved old tile numbers into the big world (`BigWorldMap` migration). One survey node per terrain
  (`NodeDef.Survey`): Grassland (1), Farmland (5), Kingswood (10), River Valley (15), Copper Hills (20), Hollow Marsh (25),
  Troll Hills (30), Old-Growth Pines (35), Mirror Lake (40), Sunken Coast (45), Lake Isle (50), Starfall Crater (60),
  Whitepeaks (70), Tower Isle (85). Each action surveys the node's target tile (the player's pick, `Game.SetSurveyTarget`,
  else the nearest in reach); its terrain's surveys (`SurveyDef.Surveys` = `Cartography.SurveysAt(level)`: 20 × 1.06^(level−1),
  so 20 on Grassland, 34 in the Kingswood, ~190 on Mirror Lake, ~1100 on Whitepeaks, ~2600 on the Tower Isle) chart it (`State.MapCharted`, saved as "map") and
  open the tiles around it. Charting a tile stops the survey unless auto explore is on (`State.MapAutoExplore`,
  `Game.SetAutoExplore`): then the node goes on to its next tile.
  Every survey pays a few coins (more on higher land). Some tiles turn up coins or a bird nest when charted (fixed per tile, `Cartography.Find`). A node with nothing in reach
  is locked (`Ranks.NodeLock`); with everything charted it still trains (patrol). Career: Wanderer, Surveyor (40, a
  Raft: the lake and beyond), Cartographer. The Tower Isle is out at sea: Sailing's Captain rank. The
  head scout (foreman) patrols for coins but charts nothing. Pet: Compass the Tortoise; Explorer's
  Gloves (25% chance a survey counts twice). Its tool is gear, not an upgrade: **held tools** (`Items/HeldTools.cs`,
  `ItemDef.HeldTool`, `ContentDb.Spyglasses`): spyglass_<metal>, worn in the Cartography set's weapon slot
  (`Outfits.SkillOf` keeps it there), bought with `Game.BuyHeldTool` (the shop's Gear shelf, `ShopPanel.Skills.cs`; a
  better one goes straight into the set). Only the worn one counts (`SkillBoosts.HeldTool`, its speed in `ToolBonus`,
  `ToolMaterial` for the scene), and it cuts the surveys a tile needs (`Cartography.SurveysNeeded`; points of interest
  `PoiSurveysNeeded`, with Signal Flags, `UpgradeKind.Explore`). Its Drafting Table and Fixative Ink are Surplus and
  Thrift with their own art (`UpgradeDef.Art`), for the Map table only (`Game.ExtraChance` gives a gathering skill's
  Surplus to recipes alone). Saves before v23 turn owned `cartography_tool_X` into `spyglass_X`.
  **Points of interest** (`PoiDef`, `GameContent.PoiList`, 15 in `CartographySkill`; the Trading Post's opens it): a site on one tile, found when
  the tile is charted. At its level, that terrain's node explores it (`State.PoiProgress`) for a one-time
  reward and bonus XP (10 of the node's surveys); exploring takes as many surveys as charting a tile of its land; then it's in `State.PoisExplored`. The player picks it on the map
  (`SetSurveyTarget`); a node with nothing left to chart explores open sites before patrolling. Map UI: `MapScene`
  (`Game/UI/Scenes`) is the whole panel (`SkillPanel` "map-first": no node list; the Map table's recipes, and a quest
  node while its step is on, open in a popup from the header's MAP TABLE button; the all-land and points-of-interest
  chips sit in the header). A click picks a tile (and aims its node there) and opens the drawer on the right
  (`MapScene.Info.cs`, banner look: the node, the hidden node found there once it's charted, the main action as a big ribbon); a second
  click surveys it. Until the player first clicks a tile they can work, `TutorialGuide` points at one ("CLICK THIS TILE":
  `Game.MapHintTile`, `MapTileClicked`; `Tips.MapTile` in the saved `TipsSeen`, so it never returns). One row across the top
  (`.map-top`): a small plate with AUTO (Auto explore) and QUEUE, the caption (what's being surveyed; hidden with nothing to
  say; under the plate in portrait), the zoom buttons. **Tile queue** (`Game.MapQueue.cs`, `State.MapQueue`, UI
  `MapScene.Queue.cs`): QUEUE mode makes clicks line tiles up (up to 40); START (shown with tiles queued) surveys them in order, switching
  survey node when the land changes (`MapMoveOn`, after each chart or explore); once the queue is empty, Auto explore
  decides as before. A queued tile that can't be worked stops the survey with the reason. The camera, fog and minimap
  (`MapScene.View.cs`): drag, wheel or pinch; it opens fitted to Homeland; tile overlays are made as the fog lifts; the
  fog is a soft texture (8 px a tile, bilinear, cloud noise). Art: `Tools/ArtGen/art/worldland.py` paints the map from the grid at 32 px a tile (`Ui/world_map`, mipmapped) and each
  point of interest's own sprite (`Art/Sites/<id>`, shown once found; `Ui/map_poi` is the sign on an open one);
  `worldmap.py` the rest (`map_marker`, the rim and the sky). Combat's areas (`AreaDef.MapTile`, looks only) are painted into
  `world_map` by `worldareas.py`, which also writes the trail's dots (`Ui/world_trail.txt`); `MapScene.Areas.cs` draws each
  open area's leg of it and its name.
  **Links to other skills** (`ContentDb.CartographyLinks`):
  - **Hidden nodes** (`NodeDef.HiddenTile`, set with `ContentDb.Hide`, or `HideAt` past Homeland; `GameContent.HiddenNodes`): a surprise. Charting one
    exact tile turns up a richer node in another skill. Homeland tiles (column, row from 0): Copper Hills Seam (Mining 15,
    copper + tin; 6,7), Royal Oak (Woodcutting 25; 13,8), Marsh Herb Beds (Foraging 30, mint and sage; 2,8), Mirror Lake
    Deeps (Fishing 48; 9,6), Old-Growth Yew (Woodcutting 65; 4,3), Starfall Seam (Mining 75; 7,2), Wild Hive (Foraging 22;
    18,5), Smuggler's Stash (Thieving 45; 1,12). World tiles (`WorldMap.Tile`): Driftwood Cove (Woodcutting 62; 25,39), Crystal
    Geode (Mining 62; 9,23), The Dragon's Hoard (Thieving 88; 43,4). Twists: the hive's `NodeDef.Settles` (5% faster every full
    minute of one unbroken stay, up to 25%; `Settling.cs`, kept in the save as `stayed`; a foreman gets none), the stash's
    `TheftDef.Unguarded` (never caught; stealth adds nothing), the cove's and geode's random pools (`Drop.Random`). The only hint is that
    the tile takes 25% more surveys (`Cartography.HiddenSurveys`), so **nothing the player sees may name one before it's
    found**: anything that lists nodes asks `Cartography.Known(state, node)` first (skill page, wiki and its search, "where
    to get it", completion log, foreman, proficiency window). The find is `ActionCompletedInfo.FoundNode` (a big moment on
    screen, `GameScreen.OnNodeFound`) and `OfflineReport.NodesFound`. A hidden node isn't part of a skill's 100%
    proficiency; working one adds its share on top, up to 100 (`Proficiency.CountingNodes`). Saves before v29 opened these
    by charting enough of a land: the ones a save had open stay open (`State.HiddenKept`).
  - **Map table** (Cartography's recipes; with Farming's Sift Weeds, the only gathering nodes with inputs): Parchment from any
    bark (25; `ContentDb.Barks`, 2 or 4 a bark), then Treasure Maps (25, searched from the bank for coins, gems and nests), Scouting Reports
    (30) and Sea Charts (40) from parchment alone. Saves before v35 had parchment in Inscription (`inscribe_parchment`). Your own boat's voyages (Skipper and Captain) use a sea chart
    each when you have one, for a second roll of the coins and rare finds; cargo (`Drop.Cargo`) isn't rolled again
    (`NodeDef.Supply`). A kill uses a scouting report for a second drop roll (cargo again excepted: monsters' ores,
    logs, fish, feathers and gems are `Drop.AsCargo`) unless switched to Keep in the Combat panel (`State.ScoutingReportsOff`, `Game.SetScoutingReports`).
- **Crafting** (processing, `ContentDb.CraftingRecipes`): uses up what other skills leave over.
  - **Totems** (one step: 15 logs + feathers or bones + the wood's gem, one recipe pair per wood; 30s up to 10 minutes, `Totems.CraftSeconds`, kept by `RecipePace`; XP a second is `TotemXp` in the `logs` table, Crafting's best once the materials are counted): a feather totem
    boosts all skilling XP, a bone totem all combat XP, by +5% (normal logs) to +20% (elderwood) for 500 to 2,000
    successful actions or kills. Gems: none (normal), amethyst (oak, willow), sapphire (maple), emerald (yew), ruby
    (ironwood), diamond (elderwood) (`TotemDef.Gem`). The old tiers II-V (`totem_oak_3`) load as their wood's totem
    (save v22, `Totems.OldTierIds`).
    The whole stack is worn in one of the two gear **pockets** (`EquipSlot.Pocket`/`Pocket2`, `Game.Equip(id, slot)`),
    picked in the Gear window or the bank card (chips show what each pocket holds). `State.Equipment` holds the id,
    `State.TotemStacks` the count and charges. The bank keeps a placeholder slot if that item's placeholder is on. The same
    totem adds to its pocket; anything else there (gear or another stack) goes back to the bank, a started totem used
    up (`Totems.Refund`). Equip best leaves pocketed totems alone. Per kind, pocket 1's totem goes before pocket 2's.
    Charges are spent in `SkillAction`/`CombatAction`, so offline too; a spent totem starts the next in its stack.
    Saved as `"totemStacks"` (v10; v9's `"totems"` move into free pockets). The top bar shows a chip per pocketed stack
    (dim while waiting); clicking one opens the Gear window on that pocket.
  - **Bows / Staves**: see Combat styles above. Crafting carves the **unstrung bows** and spins the **Bowstring**
    (Crafting 1, from 1 Flax), both under Bows; Fletching strings them.
  - **Gems** (`ContentDb.Gems`): Amethyst, Sapphire, Emerald, Ruby, Diamond. Each has a Mining rock (20/40/55/70/85)
    that only sometimes gives its gem, and a ring.
  - **Jewellery**: amulets (1 bar + the gem of their tier: amethyst for bronze and iron, then sapphire, emerald, ruby,
    diamond for aurorite; Crafting 20-85, as soon as both can be had) for the Amulet slot, and a ring per gem (gold ring (1 gold bar, Crafting 45; also found) + 1 gem, Crafting 25-86) for the Ring slot. Every piece takes 4s.
  - **Bird nests** (from trees and some monsters) aren't a recipe: search them from the bank (`ItemDef.Contents`,
    `Game.SearchItem`), no skill or level needed. Feathers, and sometimes a sapphire or gold ring.
  - Feathers also drop from Wyverns, Skeletons, Elder Drakes, Frost Giants and Titans, so late totems don't send you back to Chickens.
- **Devotion** (processing, `ContentDb.DevotionSkill`, `Core/Devotion/Devotion.cs`, `Core/Game.Devotion.cs`).
  Career: Acolyte, Priest (an Altar), High Priest. Acolyte's Gloves: 25% chance a burn spares its offering
  (`GlovePerk.Devout`).
  - **Patron and pyres**: pick a **patron** among seven gods (`GodDef`, `GameContent.GodList`; Solenne 1, Aurel 1,
    Meridane 10, Varkhul 25, Pellwick 40, Korrath 55, Morvaine 70; one at a time, free to switch, `Game.Worship`).
    **Pyres** (`NodeDef.Pyre`, one per log, Kindling 1 to Elderwood 90) burn a log plus one of the patron's
    **offerings** (`GodDef.Offerings`: crops for Solenne, copper to gold ores and bars for Aurel, raw fish for
    Meridane, ores and bars for Varkhul, gems for Pellwick, swords for Korrath, ash, Burnt Food, bones and hides for Morvaine): the
    player's pick (`Game.SetOffering`) or the best held. `Game.Inputs`/`HasInputs`/`TakeInputs` add the offering. Each
    burn leaves Ash and wins **favor** = offering × the pyre's `Scale` (0..`Devotion.MaxFavor` 10,000 per god,
    `State.Favor`). Favor fades 1% of a full bar an hour for every god, offline too (`Game.TickFavor` in `Tick`).
  - **Blessings**: tiers at 25/50/100% favor give ¼, ½ and the whole of the patron's blessing (`Devotion.Bonus`, only the
    patron's counts): Solenne +10% double Farming/Foraging output (`DoubleChance`), Aurel +8% Woodcutting/Mining output
    and, as a **second blessing** (`GodDef.Secondary`, same tiers and relic, never per skill), +10% coins when selling
    (`BlessingKind.Coins`, `Game.SellPrice`: every shop sale and Sell-all value), Meridane +8% Fishing/Cooking speed,
    Varkhul +8% Mining/Smithing speed (`ComputeActionSeconds`), Pellwick 20% less chance of getting caught Thieving,
    Korrath +6% max hit, Morvaine +10% double loot. **Relics** (one Unique item per god): a find while burning for that
    god (once per ~20h of burning, `Devotion.RelicAverageHours`); held, that god's favor fades half as fast and their
    blessing is 25% stronger. Saved as "devotion" (patron, favor, offerings). UI: `Widgets/ShrineBar.cs` above the
    pyres (patron card, gods strip, a god's popup with Worship, tiers and the offering pick); pyre cards show the
    offering line.
  - **Incense** (`Core/Devotion/Incense.cs`, `Core/Game.Incense.cs`, `ContentDb.IncenseRecipes`): Devotion's "Incense"
    recipes roll herbs and Ash into sticks (`ItemDef.Incense`: Actions plus Favor, Spare, Speed, Relic and Share
    fractions). One stick burns in the **censer** at a time (`State.Censer`,
    `Game.LightIncense`/`PutOutIncense`/`SetIncenseAuto`) and loses a charge per Devotion action, all but incense making (`Incense.UsesCharge`; `SpendIncense` at the end of
    `SkillAction.Complete`); with Auto-light on the next one of the same incense is lit from the bank (`RefillIncense`
    before each such action). Ash Cone 5 (+10% favor), Sage 25 (20% spare the offering, with the gloves), Thyme 40 (pyres 10% faster),
    Lavender 50 (+25% favor), Moonleaf 60 (relics twice as often), Glowcap 80 (10% of each burn's favor to every other
    open god), Starbloom 95 (+40% favor, 20% spare). Only Devotion: skilling potions still work alongside. Saved as
    "devotion"/"censer" (additive). UI: `Widgets/CenserBar.cs`, an icon top right of the work scene (actions bar and
    count while lit) that opens the Censer window (the incense slot, actions bar, Auto/Off, Put out); a click on the
    slot opens a `ChoosePicker` of the incense in your bank, like the food and potion pickers.
  - **Altar** (`Core/Game.Altar.cs`, `ContentDb.AltarDedications`, Devotion level `Devotion.AltarLevel` 20): dedicate a
    Husbandry animal from the bank (`ItemDef.Dedication`: favor, Rite hours; Hen 250/15m to Bison 7,500/8h; a bred
    rare variant twice its plain kind, within a full bar and 12h) to the patron (`Game.Dedicate`): its favor at once
    (past a full bar is lost), favor × 0.15 Devotion XP, and a **Rite** (`State.RiteGod`, `RiteSeconds`;
    `Devotion.BlessingTier`): the god's blessing works at Tier III while it runs, only while they are patron. More
    dedications add time up to `RiteMaxSeconds` (12h); one for another god replaces it. `TickRite` runs it down,
    offline too. Saved as "devotion"/"rite" (additive). UI: `Widgets/AltarBar.cs` (Rite banner, animal cards, Dedicate
    popup).
- **Farming** (gathering, `ContentDb.Farming`, `Core/Game.Farm.cs`): a career in three ranks, each with its own **tier
  of 5 plots** (`GameRules.FarmPlotTier`, `FarmTiers`/`FarmPlotsPerTier`; `State.FarmPlots`, 15 in all, each with an
  `Open` flag, saved as "farm"). **Farmhand** (1-39): **chores** on other people's farms, plain timed nodes in the "Farm
  chores" group (Pulling Weeds 1: weeds; Sift Weeds 3: see below; Tilling Soil 5 (also bones), Gathering Water 12, Planting Seeds 20, Mending Fences 30: a coin
  wage; each with a ~5% seed; Picking Vegetables 35: one random vegetable) and **vegetable beds** (tier 0). **Farmer** (40, a Wheelbarrow): **herb planters**
  (tier 1). **Farm Owner** (60): **fruit trees** (tier 2) and hired farmhands (`Game.PlotRankLock`). The first
  bed is open; the rest unlock in order within their tier for a Farming level and coins (`Game.UnlockPlot`;
  `GameRules.FarmPlotLevels`/`FarmPlotCosts`; the first plot of the herb and tree tiers is free). The skill's plot nodes
  are **crops** (`NodeDef.Plot`), each growing only in its tier's plots (`NodeDef.PlotTier`; its Rank is at least the
  tier; groups Vegetables / Herbs / Fruit trees, `ContentDb.FarmTierGroups`): you choose which seed to plant in an empty
  plot (`Game.Plant(plot, crop)`), which needs the crop's Farming level (and rank) and uses one of its seed
  (`NodeDef.Seed`). **Seeds are loot**: monster drops, pickpocket targets, bird nests, chores and Sift Weeds; tree **saplings** are
  rare drops from Wyvern up. A planted plot grows on its own, whatever you're doing and offline, over the crop's grow
  time (`ActionSeconds`: proficiency, tools and encyclopedia shorten it, workers don't). A ripe plot waits until you harvest it
  (`Game.Harvest(plot)`, instant: the crop, XP and proficiency of one action, and the pet/wish-orb rolls for the whole grow
  time), then is left empty; it remembers its crop for **Plant all** (`Game.PlantAll`) and a quick click
  (`Game.SuggestedCrop`). A **tree** (`NodeDef.Perennial`) grows again after each harvest with no new sapling, until
  uprooted (`Game.Uproot`). **Compost** (`Skills/Composting.cs`, `CompostBar`: an icon top right of the farm scene that opens the bin's window): the bin
  turns junk into compost at once (5 Weeds or 3 Burnt Food = 1, `Game.MakeCompost`/`CompostAll`, no XP); with
  `State.AutoCompost` on (saved as "farm.autoCompost", default on) each planting, a farmhand's replant and a tree's
  new crop takes one (`FarmPlot.Composted`, saved per plot as "compost"), and that harvest gives
  `GameRules.CompostBonus` (+25%) more of its crop, the fraction rolled (`Game.CompostBonus`). **Sift Weeds**
  (`NodeDef.SiftsSeeds`, `Skills/Sifting.cs`): a Farm chores recipe (Farming 3; 5 Weeds, the one Farming node with inputs) whose
  drops are `Sifting.Loot(game)`: `GameRules.SiftSeedChance` (25%) shared over the seeds of crops you can plant now
  (`Game.CropOpen`), weight 1/(i+3) lowest first; its `Outputs` list every non-tree seed so sources and the log see it.
  Vegetables: Potato (1), Onion (8), Cabbage (15), Wheat (25), Pumpkin (33), Moonmelon (50,
  eaten raw), Emberpepper (65), Starwheat (85) and Ember Cotton (80, for Emberweave robes): the food feeds Cooking (`FarmDishes`). Herbs: Mint (40), Sage (44), Thyme
  (48), Lavender (52), Moonleaf (56): Cooking brews them into teas (`ContentDb.Teas`). Fruit trees: Apple (60), Pear
  (66), Plum (72), Cherry (80), Starfruit (90): fruit is eaten raw. UI: `FarmField` (folds; a tab per tier over one sideways row of its plot
  cards, each with a seed picker for its tier, Harvest, Uproot, Unlock) above the chore and crop cards (vegetables have no
  card: they are planted from the beds) (proficiency, seeds, "+ Plant"
  into the first empty plot of its tier). The skill's workers are **farmhands**: the first works the last open plot,
  the next the one before; they replant its crop when a seed turns up and harvest it as soon as it ripens. No foreman,
  overtime or dailies. Outfit and Farmer's Gloves (a plot, or a tree fruiting again, starts 25% grown) count from Farming's gear set
  even while you wear another. Pet: Clover the Rabbit; tools: hoes; career: the Wheelbarrow. Saves before v14
  (one plot per crop) fill the field with what was growing; a v14 save that had worked its field starts at Farmer
  (v15); v15 saves keep their open beds, and the old picking jobs (Pick Potatoes …) move to the chores (v16).
  - **Junk** (`ForageDef`, `Core/Skills/Forage.cs`): on a new plant a pick may turn up **Weeds** (junk, sells for 1g)
    instead of the plant, so every pick still gives an item. The junk chance at proficiency 1 goes from 30% (Flax Patch)
    to 60% (Silverbark Thicket, Rift Cocoons, Starbloom Glade) and shrinks evenly with that plant's proficiency to 0 at proficiency 50
    (`GameRules.ForageCleanProficiency`). XP and proficiency either way. The node card's Loot list and the wiki show the
    chances at your proficiency (`ForageDef.Loot`): e.g. Flax 70% / Weeds 30% at proficiency 1, Flax 100% / Weeds 0% at 50.
    Forager's Gloves (`GlovePerk.NoJunk`) remove junk entirely. Counted as `skill.junk.*` (Statistics → Work).
- **Fletching** (processing, `ContentDb.ArrowRecipes`; bows in `CraftingRecipes`): strings Crafting's unstrung bows
  (Bows) and makes the arrows Archery shoots (Arrows, see Combat styles), Wooden (Lv 1) to Elderwood (90). Its practitioners buy a Fletcher's Bench. Saves before v11
  had bows and arrows in Crafting (`craft_bow_*`, `craft_crude_bow`, `craft_arrow_*`); the migration moves actions,
  queue steps, daily tasks, proficiency and node statistics to `fletch_*`.
- **Foraging** (gathering, `ContentDb` after Fishing): pick plants by hand. Flax Patch (1, flax), Berry Bush (10,
  Wild Berries: food, heals 38), Cotton Bush (15, 1-2 Cotton: woven into Cloth for the Cotton robes and furniture), the robes' fibres one a pick
  (Thistle Patch 28, Lotus Pond 44, Moth Cocoons 64, Nightbloom Dell 72, Rift Cocoons 90), Nesting Hedge (20, 3-6 feathers + 1% bird nest), Mushroom Ring (35, Forest Mushroom:
  food, heals 98), Flax Field (50, 3-5 flax), Sunfruit Bush (60, Sunfruit: heals 150), Cliffside Nests (70, a bird
  nest + 4-8 feathers), Glowcap Hollow (80, Glowcap: heals 230), Silverbark Thicket (90, 1-2 Silverbark for
  Inscription), Starbloom Glade (99, Starbloom: heals 310, the best raw food, + 3% sapphire). Flax → Bowstring
  (Crafting) → every bow, and Flax → Thread → leather armour. The foods need no cooking but heal a little less than fish of the same level. Pet: Bramble the Hedgehog; tools: sickles.
- **Herblore** (processing, `ContentDb.Herblore.cs`, `Core/Items/Potions.cs`, `Core/Game.Potions.cs`): brew herbs,
  fruit, bark, ash and bones with an **Empty Vial** into 14 potions (`PotionRows`, levels 1-95; recipes `brew_<id>`,
  groups Combat Potions and Skilling Potions). Vials are a **shop supply** (`ItemDef.ShopPrice`/`ShopSkill`: 5g each,
  bought by the amount on the shop's Supplies tab, `Game.BuySupply`). A potion (`ItemDef.Potion`: kind, effect,
  value, doses) goes on the **potion belt**: one combat and one skilling slot (`State.Potions`, `Game.UsePotion`,
  `ClearPotion`, `SetPotionAuto`). Combat potions (accuracy, max hit, defence, regen (Mint Mending: the only HP regen, 1% of max HP a second), all three) lose a dose per attack,
  skilling potions (XP, speed, keep materials, extra output; gathering and processing skills only) one per action of
  yours (`SpendPotion` in `CombatAction`/`SkillAction`, so offline too). An untouched potion that's replaced or cleared
  goes back to the bank; a started one is used up. With Auto-drink on, the next one of the same potion is drunk from
  the bank when one runs out (or as soon as one is back, `RefillPotion`); the choice is per slot and holds while the slot is empty. Sell all keeps belt potions (`Game.OnBelt`).
  Herbalist's Gloves: 25% chance a brew gives back its vial (`GlovePerk.Spare`). Career: Apprentice, Practitioner (an
  Apothecary Table), Master. Saved as "potions" (additive). UI: `Windows/PotionWindow.cs` (top-bar flask; a
  More tile in portrait; each slot's Choose opens an icon picker of that kind's potions, philters in a row of their own), the effect line on brew cards, the shop's Supplies tab.
- **Arcana** (processing, `ContentDb.Arcana.cs`, `Core/Skills/Wells.cs`, `Core/Game.Wells.cs`, UI `Widgets/WellSlot.cs`,
  art `art/arcana.py`): utility magic paid in glyphs. **Wells** (`NodeDef.Well`: store id, the skill it serves, what it
  helps, bonus, per cast, cap): a cast fills `State.Wells[store]` (`FillWell`, stops when full); speed wells add to
  `ComputeActionSeconds` and lose 1 per action (`DrinkWells`); plot wells water growing plots in `TickPlots`
  (`WaterPlots`, 1 per plot a minute) and add to harvests (`WellHarvestBonus`). Saved as "wells" (additive). Each served
  skill's scene shows a `WellSlot` button with the store. **Alchemy**: plain recipes (group Alchemy).
  **Philters** (`PhilterRows`, recipes `distill_<id>`, 57-92): a finished Herblore potion + glyphs, an `ItemDef.Potion` whose effect (`Carry` on in
  `PotionEffect`) bends a rule: Storm (`CombatAction.Spill`, saved with the action as "spill"), Mist (`MonsterHitChance`), Void (`Potions.FellAt`,
  `CombatAction.Fell`), Mirror (`Potions.ReflectionDue`, counted from the open bottle's doses; `SkillAction.Reflect`, `ActionCompletedInfo.Mirrored`),
  Midas (`SkillAction.PayMidas`) and Star (`SkillAction.Star`: longer `RollFinds`, `Gloves.Likelier` for drops under 5%). Gloves:
  `GlovePerk.Wellspring`. The Practitioner's thing: Arcane Lectern.
- **Husbandry** (gathering, `ContentDb.Husbandry`, `Core/Game.Pens.cs`, UI `Widgets/PenField.cs`): three **pens**
  (small / medium / large; one per rank: Stablehand, Herder at 40, Rancher at 60), each with **4 slots**
  (`GameRules.PenTier`, `PenSlotLevels`/`PenSlotCosts`; `State.Pens`, saved as "pens"). The first small slot is open; the
  rest unlock in order for a level and coins (`Game.UnlockPenSlot`). **Animals** are nodes with `NodeDef.Animal` (their
  `PenTier`, `Stock` item bought in the Shop, `Feed` crop): `Game.PlaceAnimal(slot, id)` takes one from the bank,
  `RemoveAnimal` puts it back, its needs waiting as they were in `State.Stocked` (saved as "stocked" in "pens") for the next
  one of its kind put in a pen. Each animal has three needs (Fed, Fun, Clean, 0-100; they fall to empty in 12/18/24 h,
  `GameRules.NeedEmptyHours`, so tending twice a day keeps about two thirds of the produce; slower with the Herdsman's Gloves, `GlovePerk.Calm`), raised by **tending**
  (`Game.StartTending(slot, Feed|Play|Groom)`: a `SkillAction` on the animal, `PenSlot` set; each action adds
  `GameRules.TendAmount` (2) to one need, or `FeedAmount` (6) for one of its crop, and gives a little XP: five plots at most
  feed a pen of four, tested in `PensFitADay`). A need tended to 100 is **maxed**: it stops
  falling and adds `MaxedBonus` (+10%) produce until the next harvest, and tending moves on to the next need (stops when all are). A **round** (`Game.StartRound`,
  `SkillAction.Round`, saved as "round" on the action) tends every animal in every pen, the unhappiest first, each until it is maxed or
  only its crop is missing, then stops; `StartSkill` takes it as the node `Game.PenRoundId`, and the queue as `QueueEntry.PenRound`.
  The pens' head has it as the TEND ALL ribbon and + QUEUE (`PenField.RefreshTendAll`: "5 TO GO" on one is `Game.RoundLeft`, "ALL HAPPY" `EveryAnimalMaxed`), with a red tag for the unhappy ones.
  An animal under `GameRules.UnhappyBelow` (50) is news once (`Game.AnimalsUnhappy`, a toast; `UnhappyText` in the Welcome back
  report; `NotifyKind.AnimalsCare`). Its **happiness** is their average; a
  pen's happiness is the average of its animals (empty slots don't count). Every 10 minutes (`PenHarvestSeconds`,
  `TickPens`, so offline too) each animal gives produce × its pen's happiness in whole items (the part of one left over waits in
  `PenSlot.Grown` for the next harvest, saved as "grown"; a `Drop.Grown` output, the Golden Fleece, takes 18 harvests at full happiness), XP and
  proficiency the same way, straight to the bank. The Stablehand also does plain timed **barn chores**. No foreman.
  The **breeding pen** (`GameRules.BreedTier`, the last `BreedSlots` = 2 slots, level 30 and coins, any rank) holds a pair
  of any one kind (an animal and its rare count as one). It gives no produce; instead each harvest brings the pair
  nearer a baby (`State.BreedProgress`, saved as "breed" in "pens"; `GameRules.BreedHours` = 12 hours when neglected, faster
  by `BreedHappySpeed` with happiness and `MaxedBonus` per maxed need, 4 at best; taking a parent out starts over), free, to
  the bank as stock. A baby is
  sometimes its kind's **rare variant** (`NodeDef.RareOf`/`Rare`, `Game.RareBirthChance`: 15% from a plain pair, 25% with
  one rare parent, always with two): bred only, never sold, twice the produce, in the plain kind's pen.
- **Inscription** (processing, `ContentDb.InscriptionRecipes`): glyphs in three tiers, each a recipe header.
  - **Basic**: Air (1), Water (5), Earth (10), Fire (15), 1 bark each. The player picks Birch Bark (5 glyphs) or
    Inscription Bark (10) on the card (`ContentDb.Barks`: yield 1 or 2, times the 5 the recipe makes; `NodeDef.Makes`).
  - **Combination**: 1 Silverbark + 2 each of two basic glyphs make 10: Dust (30, air+earth), Mud (35, water+earth),
    Storm (40, air+water), Smoke (45, air+fire), Steam (50, water+fire), Magma (60, earth+fire).
  - **Top**: the same with two combinations: Void (75, smoke+dust), Soul (90, storm+magma).
  - **Staves** (`ContentDb.StaffInscriptions`): Inscription finishes the blank staves Crafting carves, with one glyph
    per wood, at the level the blank is carved (2 above the wood's): Wooden (7, 10 Air), Oak (17, 10 Earth), Willow (26, 10 Fire), Hickory (36, 10 Mud), Maple (47, 10 Storm),
    Mahogany (54, 10 Smoke), Yew (62, 10 Magma), Ebony (72, 14 Magma), Ironwood (77, 8 Void), Elderwood (92, 8 Soul), Astral (98, 12 Soul). Each glyph unlocks before its staff. Saves before v13 had
    `craft_staff_*`; the migration renames it to `craft_blank_staff_*` (actions, queue, foremen, dailies, proficiency, stats).
  - XP is per action. Glyphs feed Sorcery spells. Save v8 turned the retired Frost glyph, recipe and spell into Storm.
  - The pick is a general recipe feature: `NodeDef.Materials` lists the options and their `Yield`, `Inputs[0]` is the
    slot. `Game.Material/SetMaterial/Input(s)/HasInputs/Yield` resolve it, so actions, offline, the queue, dailies and
    the wiki all use the picked material. Saved per node as `"materials"` (additive; no entry = first option).
- **Sailing** (gathering, `ContentDb.Sailing`): **Deckhand**: dock chores on the quay first (group `ContentDb.DockChores`:
  Scrubbing the Deck 1, Coiling Rope 2, Topping Off the Kegs 4, Loading the Ship 6, Tarring the Hull 8: coins; the
  backdrop keeps `SailingBackdrop.ChoreVessel` moored with the busy quay and a deckhand looping the chore, Art/Voyage
  `quay` and `chore_<node>_<f>` from `art/dock_quay.py`; the bar shows the chore like a farm chore), then crew other people's ships for a wage (Harbour
  Ferry 10, Fishing Boat 15, Merchant Ship 25: coins, a little cargo). **Skipper** (Sailing 40, a Skiff): Coastal Run 40, Island Hop 45, River Trade 50 bring cargo (fish, cotton, feathers, sunfruit,
  maple, coal, silver ore). **Captain** (Sailing 60, a Ship):
  Trade Route 60, Far Isles 70, Edge of the Map 85 (salmon, gold ore, duskite, glimmerfin, starsteel, moonray, gems), and
  hires sailors and a First Mate (its foreman). Cargo rule: each material comes in at 50-75% (aimed at ~62%) of the
  rate of its own skill's best node at the voyage's level, so a sailor gets what they need without training it, but
  slower; Thieving's materials, gems included, keep to the same 50-75% (its coins carry the rest of a mark's value;
  `SideSourceRates` test). Bones, feathers and hides have no such rule. Seeds (mint, sage, thyme,
  lavender) are rare finds on voyages. Pet: Gully the Seagull; tools: compasses.
- **Thieving**: four kinds of job (`TheftKind`), each under its own header in the skill panel (`TheftDef.Group`):
  **Pickpockets** (`npc_*`), **Chests** (`chest_*`: each attempt uses up one lockpick, caught or not; item-heavy loot),
  **Break-ins** (`breakin_*`: 8-12 s, the hidden stash aside; harder hits, materials and gems) and **Heists** (`heist_*`: 30-60 s, the biggest
  hits and payout). Ranks: **Cutpurse** (1-39: Farmer, Fisherman, Guard, Merchant; Farmhouse Chest, Tackle Box,
  Guardhouse Chest), **Thief** (level 40, a Crowbar: Townhouse, Warehouse, Jeweller's Shop; Courier, Noble,
  Banker; Merchant's Strongbox, Noble's Coffer), **Gang Boss** (level 60, `Rank = Master`: Bank Vault,
  Archmage's Tower, Royal Treasury; Knight, Archmage, Royal Treasurer; Barracks Armoury, Noble Estate; Knight's
  Footlocker, Royal Strongbox; hires pickpockets). Lockpicks (`ContentDb.Lockpicks`) are smithed five from a bar, one tier
  per metal (bronze keeps the old id `lockpicks`). Tuned so that at 100% success each mark earns about twice the best gathering
  node of its level (`Tools/Balance`), with XP per hour in line with other skills. Success is
  **Stealth vs Perception** (`Core/Skills/Stealth.cs`): `min(1, (100 + stealth) / (100 + perception))`. A mark's
  perception is fixed (`TheftDef.Perception`, `Stealth.PerceptionFor`): what mastering it takes, i.e. the Thieving
  level you'll have 10 levels past it (99 at most) + proficiency 99 + the gear stealth it needs (`Stealth.GearNeeded` =
  1 + 44 × (level / 95)^2.2: +1 at the Farmer, +12 at the Noble, +31 at the Archmage, +45 at the Royal Treasury of the
  49 the best gear gives; constants in `GameRules`). Your stealth on it is your Thieving level + your proficiency of
  that mark + your **stealth gear**. A new mark is about 48-71%; mastering it takes you to **100%** (then it never
  fails, so it can idle safely). Only ever doing the Farmer with no gear reaches 100% around level 55. Level 99 +
  proficiency 99 with no gear is 100% on every job up to level ~65; the ones above need gear (the tests check all of
  this, and that each job's gear can be found by its level). Stealth above perception adds up to +20% double loot
  (`Stealth.DoubleBonus`, in `Game.ExtraChance`). **Stealth gear** (`ContentDb.StealthItems`,
  `GameContent.StealthItemList`, `ItemDef.Stealth`): Unique `Equipment` with no combat bonus. Each pickpocket mark and
  four jobs (Farmhouse Chest, Guardhouse Chest, Townhouse, Warehouse) rarely drop their own piece, Burlap Hood (Farmer,
  head, +1) to Shadow Key (Royal Treasurer, pocket, +8), 14 pieces with at least one per gear slot (`Validate` checks);
  the best per slot add up to 49 (`Stealth.MaxFromItems`). It counts only while worn: in the Thieving gear set
  (`Outfits.SkillOf` returns `thieving`, so `WrongSet` keeps it out of other sets and the bank's Equip opens on it), or a
  pocket item in either pocket (shared by every set). `Stealth.InThievingGear` reads the Thieving set's active loadout
  while you wear another, so the odds shown are the ones you'll get. Wearing a piece needs the Thieving level of its job
  (`EquipStats.SkillId` = thieving). Equip best leaves it alone; Sell all keeps it; `Game.GainItem` counts worn and
  held copies (`Game.OwnedCount`). More stealth makes it likelier (`Stealth.ItemFactor`). It's never in a fight, so it
  has no fight look. Nothing is saved: stealth is worked out from levels, proficiency and what you wear. Shown on node cards (hover the odds), hover cards and the wiki. Success gives
  XP, coins and rolls on the NPC's loot table. Each NPC card in the skill panel lists its loot with amount and chance;
  the wiki shows the same plus rarity (Common/Uncommon/Rare/Very rare, from `Rarity.Of`), your current success chance (gloves and blessing included) and stealth vs perception. When caught you get no loot and 25% XP (`GameRules.TheftFailXp`),
  lose min..max-hit **Stature** (e.g. Farmer 2–10) and are stunned 3–6 s (only whoever was caught: you or one worker). Each worker has their own hidden Stature (`GameState.WorkerStature`,
  `PlayerStature.HurtWorker`): same max and regen as yours, no tea; a caught worker loses theirs, not yours, and at 0 is
  knocked out alone (their bar refills; no toast, and their loss isn't shown). The hit leans high on a new NPC and
  low once mastered (`TheftDef.RollHit`: roll^3 at proficiency 99, roll^(1/3) at proficiency 1; average ~75% → ~25% up the range).
  **Stature** (`Core/Skills/PlayerStature.cs`) is thieving's own bar, separate from HP: max 90 + 10 per Thieving
  level, regen 0.2%/s, and you auto-drink your chosen **tea** below 40% (`GameState.TeaItemId`, picked on the
  Thieving page's Tea card or in the bank). At 0 Stature you're **knocked out**: a 60 s stun
  (`GameRules.KnockoutStunSeconds`), Stature refills and thieving carries on (no items lost). Built so combat can hit
  Stature later. Teas (Cooking, from foraged plants and farm herbs): Nettle Tea (1, 2 weeds, +30), Berry Tea (10, +60), Mint Tea (30,
  +100), Mushroom Brew (35, +140), Sage Tea (40, +190), Sunfruit Tea (50, +250), Thyme Tea (60, +320), Lavender Tea (70,
  +500), Glowcap Brew (82, +600), Moonleaf Tonic (92, +800), Starbloom Tonic (99, +1000). Works offline, has a pet (Slink the Ferret) and shop upgrades (gloves, encyclopedia,
  pickpockets).
- **Hunter** (`ContentDb.Hunter.cs`): 20 beasts (`beast_*`), filed by the land they live in (`NodeDef.Group`: Meadow, Woods, Marsh, Highlands,
  Frostwild, Riftlands). Slow catches that each give something good: a hide for every leather tier at 2 to 4x its monster's rate, horn, fur, fangs, musk.
  **Bait** (`Skills/Bait.cs`, `Game.Bait.cs`): a beast likes one item (`NodeDef.Bait`). The player ticks it per beast (`Game.SetBait`,
  `GameState.BaitOn`, off by default; the card's `BaitLine` and the scene's `BaitSlot` are the same switch). Ticked, one bait goes in the
  trap when a hunt starts, after your own catches and when the box is ticked (`Game.SetOutBait`), never by the clock, so one long tick and many short ones agree.
  It makes your own next `GameRules.BaitCatches` (5) catches `BaitCut` (20%) quicker (`GameState.BaitLeft`); hired trappers don't use it.
  `Game.CrewSeconds(node)` is the crew's time per catch with your bait counted: use it, not `ActionSeconds`, wherever the player reads a
  time. Bait doesn't change XP per action. Sell all keeps a ticked beast's bait (`IsBaitInUse`). Saved as `"bait"` (`on`, `left`; additive).
  Horn makes bows and staves (`HornWeapons`, worn at 30, 50, 70), fangs barbed arrows, fur cloth (a `NodeDef.Materials` option), and musk stands in
  for sage, thyme or lavender (`MuskFor`). Six beasts have a **rare find** (`NodeDef.RareFind`, the last of their `Outputs`: one about every 3 to 5 hours
  at base speed; keen gloves help), a gold line on the card (`LootTable`). `HunterGear` makes a catch into nine capes, boots and gloves with an effect each
  (Gear effects, above), and `HunterSets` three sets of armour (Armour sets, above); only a set's body takes a rare find.
- **Woodcutting** trees: Normal (1), Birch (5), Oak (15), Willow (24), Hickory (34), Silverbark (35), Maple (45), Mahogany (52),
  Yew (60), Ebony (70), Ironwood (75), Elderwood (90). Birch gives only Birch Bark and Silverbark only Silverbark; every log tree has the
  same 5% chance (`ContentDb.BasicBarkChance`) to drop Basic Bark, which Crafting (Lv 1) turns into Inscription Bark
  for Crafting XP. The Straw Dummy drops it too.

- **Construction and the Home** (`Core/Home/Home.cs`, `Game.Home.cs`, `ContentDb.Construction.cs`,
  `SaveSerializer.Home.cs`, `HomePanel*.cs`, `home.uss`): Construction makes furniture items (`ItemDef.Furniture`).
  `HomeState` keeps each room's placed pieces (item, column, row, facing, ribbons on its pegs); placing takes the item out of the
  bank and taking it down puts it back (`OwnedCount` counts placed pieces). Rooms open through door pieces
  (`Home.OpenRooms`); `Home.PlaceProblem` says why a spot doesn't fit. A room is 17 columns by 6 wall
  rows and 7 floor rows (`Home.Cells`, `RowRange`; a piece's row is its top on the wall and for rugs, its foot on the
  floor); a save from before rows gets each piece's `UsualRow`. Ribbons
  (`ItemDef.RibbonOf`) drop once per monster on their own RNG and add `Home.RibbonBonus` to the player's max hit
  against that monster. `Home.Normalize` cleans a loaded house. The player's
  character walks the open room (`HomePanel.Hero.cs`, display only: `Anim/player_walk` and `player_look_none`, mirrored
  to face left; it watches the pointer and dodges the held piece's cells). The panel opens from the sidebar's Activity section (`#home`, shown once `Shack.Learned`).
  Its stage (`HomePanel.Stage.cs`) is one picture, `Art/Home/outside` (`Tools/ArtGen/art/house.py`, whose sizes match the
  constants there), dragged and zoomed like the map: elements are kept in art pixels with `Put` and laid out again when
  the zoom changes. The side window (`HomePanel.Drawer.cs`) reuses the map's drawer; holding, placing and dragging are
  in `HomePanel.Hold.cs`. Building there starts the real Construction action.
  Decor (`Core/Home/Decor.cs`, `Game.HomeDecor.cs`, `HomePanel.Drawer.cs`): wallpapers and floors bought once with
  coins (`Decor.All`), then set per room (`DecorState`, saved as `homeDecor`); drawn as two layers over the room art
  (`Art/Home/decor_<id>`, from `construction.py`'s `DECOR`).
  The Abandoned Shack (`Core/Home/Shack.cs`, `HomePanel.Shack.cs`): Construction is learned by exploring its point of
  interest (`Shack.PoiId`; `Shack.Learned`). `Shack.CheckLock` (called from `Ranks.CheckNode`) locks every Construction
  recipe before that, the repairs out of order or once done, and furniture until `Shack.Repaired`. Repairs are nodes
  with `NodeDef.Repair` 1..4 and no outputs; `SkillAction` calls `Game.RepairShack`, which moves `GameState.ShackRepairs`
  (saved as `shackRepairs`) and stops the action. The Hall shows `Art/Home/room_shack_<repairs>` until repaired.

### Goals and collection
- **Pets**: each skill drops its own pet. Each action rolls `actionSeconds / (30h)` with the real time it took
  (boosted speed, less what clicks skipped), so it averages one per 30 hours of training whatever the node or
  speed-ups, and can only drop once. Combat attacks roll for the style skill's pet and the
  Hitpoints pet. Pets also drop offline. An owned pet gives +3% XP in its skill, +1% more per training level
  bought with coins (`PetTraining`, up to 3). In a skill's work scene the
  owned pet sits beside the player and hops on each of their hits (see Work scene).
- **Achievements** (`Core/Achievements`, `AchievementsPanel`): built from the content, so new skills, monsters and
  pets get theirs automatically.
  - Skill levels 10/25/50/75/99, and 100/1K/10K actions per skill.
  - Total level and proficiency milestones.
  - Kills (total and per monster), pets found, completion %, coins earned and spent, and workers hired.
  - Each pays coins once. They're checked once a second of game time (offline too), saved with the date, and
    announced once, by the plaque (`AchievementFx`) or the welcome-back window.
  - The page is a hall of banners (`AchievementsPanel*.cs`, `achievements.uss`). `AchievementBoard.Page` says what hangs on each tab: every
    achievement is a step of a banner (`AchievementLadder`: a skill's levels and action counts, Kills, Pets, ...), a monster's
    trophy (`MonsterId`) or a feat (the rest), in exactly one place (core test). A banner's cloth has one length, down to
    `AchievementLadder.Next` (the first step not unlocked), and the roll is a child of the cloth's end, so it is always right behind that
    step's mark. Cloths are grey art tinted in the skill's colour (`.cloth-<id>` for the others). Marks sit closer together when
    the Skills tab then just fits; else the wall scrolls. `AchievementBoard.NextUp` lists the closest unfinished ones.
- **Daily tasks** (`Core/Daily/Dailies.cs`, sidebar → Activity → `DailyPanel`; the entry reads "2 ready" and, in portrait, the More tab carries the count): three tasks each local day (gather or
  make N items, train a skill for 15-30 min, earn coins from selling, defeat N monsters), sized to your levels and
  lasting speed (not overtime, which runs out), about 15-30 minutes each, one per skill. A recipe that takes `GameRules.DailyMaxInput` (40) or more of one material is never a "Make" task. A "Make" task shows in red which materials you are out of. Progress is a statistic's growth since the task was rolled, so
  offline time, workers and the queue count. Claim each for coins (150 + 20 × total level), then claim a bonus
  (2× that) for all three; there is no login streak. What is finished but unclaimed at midnight is paid then (`Dailies.PayFinished`, from `Roll`; the coins
  come with `Game.DailyRolled` and `OfflineReport.DailyCoins`). The time until new tasks is under the page's title. The page is a cork notice board (character-facing): the tasks are parchments pinned to it, the bonus a plank under them (`cosmetics.uss` "Daily tasks", art `Tools/ArtGen/art/notices.py`).
  The board is drawn in pieces round whatever hangs on it (`DailyPanel.PlaceBoard`: tiled cork, a sliced frame), the papers side by side when they fit, else stacked; `mockups/daily-board/shot.js` draws the page as built. With living light backdrops (and skill backdrops) on, `DailyPanel` instead plays the guild hall behind the page through `LivingLooks` (`Tools/ArtGen/art/living_daily.py`, `daily_living_<look>` and `..._portrait`): placed and faded at the edges like a skill's backdrop (a cropped top fades too: the spec's `fadetop`, `AnimSprite.FadeTop`) but at full strength, with no still version, and the papers hang on its board (`.daily-living`; `DailyPanel.PlaceNotes` keeps them inside the cork). The icon shows a badge with how many are ready.
  The Bank and the Shop have a room each the same way (`Scenes/RoomBackdrop.cs`, looks in `rooms.uss` under `.bank-living` / `.shop-living`, art `Tools/ArtGen/art/living_rooms.py`, the store in `living_store.py`: `bank_living_<look>`, `shop_living_<look>` and `..._portrait`): it plays the room behind the page; the Bank pads the page's foot so the scene's gold stays in view, the Shop asks where the counter is (`RoomBackdrop.At`, wide screens only). The shop's cabinet and price tags are UI art (`store_pieces.py`: `Ui/shop_*`), so they show without the room too. A new page's room: a scene in `living_rooms.py` `SCENES`, a `RoomBackdrop` ticked from the panel's `Refresh`, its `.<id>-living` rules, and its loops in `DimmedLoop`.
  Days only move forward: setting the clock back keeps today's tasks, so clock changes can't be
  repeated for fresh tasks (but a clock that was wrongly far ahead doesn't freeze them: see Offline).
- **Quests** (`Core/Quests/`, `Game.Quests.cs`, sidebar → Quests → `QuestsPanel`: the list (its title folds it) as pinned slips beside the picked quest on a parchment sheet (`Banner.Parchment`), none until you click one; in portrait a click opens the sheet as a popup): story quests with requirements
  (skill levels, combat level, an open area, another quest). Steps run in order: talk to an NPC, idle a quest node
  (a node in a normal skill, stored in `SkillDef.QuestNodes`, shown at the top of that skill's page only while you're
  on its step), hand in items, beat a quest boss (`GameContent.AddQuestBoss`, fightable only on its step) or pick a
  choice. Node and boss steps count a stat's growth since the step began, so they finish offline too and stop the
  action. Each step gives Questing XP (a skill with no nodes or upgrades), and a finished quest its share of Questing proficiency. The page has a skill page's header (`QuestsPanel.Header.cs`). Rewards: coins, items, a permanent speed
  bonus, or a node that only opens once the quest is done (`NodeDef.RequiresQuest`). Quest nodes give their skill XP
  and a little loot (`QuestNode(..., loot)`), but no proficiency, and ignore the shop (speed, Thrift and Surplus). Saved under `"quests"`.
  Quests: The Hen Thief (Lemrov Outskirts, level 1-5), The Lantern in the Reeds (Hollow Marsh, opens the Ferry Landing)
  and The Hollow Star (Astral Rift, endgame: Cartography 70, Mining 85, Inscription 80, Smithing 90, combat 90; chart
  the rift, mine starstone, inscribe soul glyphs, forge the Star Anchor from 10 astralite + 10 aurorite bars, beat the
  Hollow Star; seal the rift for +5% Smithing speed or claim the Starward Aegis; either way +5% Mining speed). No basic gear waits on it: Mining 90 opens the Rift Vein.
- **Statistics log**: every action, item, XP, second trained, click, sale, kill, hit, death and meal is counted in
  `GameState.Stats`. New stats are just new keys, with no save change.
- **Completion log**: an item counts once it has been obtained, a monster once it has been killed, a pet once it
  has been found. Shown as one overall % plus a count per chapter (`LogChapters`: ten, sorted by what an item is; the odd ones
  are named in `LogChapters.Placed`). It is calculated from the stats, so nothing extra is saved. Where to get an entry, easiest
  first, and its numbers: `Wiki.LogWays`, `Wiki.LogFacts`.
- **Stats graphs** (`Core/Stats/History.cs`, the Graphs chapter of Statistics → `StatsGraphs`): a sample every 10 min of game time
  (offline included), the last 7 days kept (saved as only the skills whose XP moved since the sample before, ~55 KB with a
  full week; `SaveSerializer.AddIfChanged`), plus the offline stretches (`History.Offline`, shaded on
  the chart). XP per skill (stacked areas, in `SkillDef.Ink` colours), coins and total level show together, with one range
  for all three (1h / 6h / 24h / 7d); facts give totals, rates and the change against the range before (`History.Previous`);
  hover a chart (`LineChart`) for values at a time. The skills are listed under the XP (total, share; click to hide).
- **Record book numbers** (`Core/Stats/RecordBook.cs`): what Statistics works out from the counters: the monster fought most,
  the skills by time, and what coins were paid for (the kinds counted by name, then the rest). Hitpoints is left out of the
  shares of your time: it trains along with the style you fight with, so it would count fighting twice.

### Guidance
- **Tutorial** (`Core/Tutorial/`, `Game.Tutorial.cs`, `ContentDb.Tutorial.cs`; UI: `TutorialWindow`, `TutorialOffer`, `TutorialTracker`,
  `GameScreen.Tutorial.cs`): a new profile (`ProfileManager.Create` → `Tutorial.Begin`) gets "First Day": Foreman Hale's
  9 steps (chop logs, mine copper, smelt copper bars, catch and cook shrimp, smith a sword, beat straw dummies, sell something, buy
  a hen and tend it, a farewell about offline progress). A goal counts a stat's growth since its step began (like quest steps), so it
  counts offline too. Once a goal step's goals are met it waits for the player to talk to Hale (the tracker turns gold,
  a toast says so; the dialog becomes the hand-in: your line, the goals done, the hand-in button); Talk steps finish on
  the dialog's button. Its lines show one at a time (Next). The dialogs play in scenes
  (`Scenes/TutorialScene.cs`, mockups/first-day-living): `TutorialStep.Scene` names a `firstday_<scene>` loop at a fixed hour (`Tools/ArtGen/art/first_day.py`:
  cut from the strips, the yard and the shop, Hale's camp drawn there; stills and his poses in `Art/FirstDay`), `Place` is its tag, `Icon` its picture on
  the trail (`Widgets/TutorialTrail.cs`); the tracker shows the still. Each step pays coins (`Stat.CoinsFromTutorial`) and opens sidebar entries. The dialog opens by
  itself when a step begins (after the welcome-back report), the sidebar tracker reopens it, and the card a goal
  wants gets a gold edge; during a monster step the combat list shows only that step's monsters (`Tutorial.ShowsMonster`). The guide (`TutorialGuide`, picked in `GameScreen.Tutorial.cs`) glows the one thing to click
  next with a "◆ OPEN MINING" pointer: the next open goal's (`Tutorial.NextGoal`, `GoalPlace`) sidebar entry or portrait
  tab, then its card on that panel (`Tutorial.Guides`; cards add `tutorial-guide`; a folded group's header first), the Shop's Sell tab for the sale,
  the hen's Supplies tab, the hen on its shelf and the card's Buy button (a goal's `Place` sends it to the Shop; `Tutorial.GuidedBuy`), the pen's hen
  chip, Tend and Play (`Tutorial.GuidesCare`; panels mark targets with `TutorialGuide.Mark`, which also sets the
  pointer's words), and the tracker once it's time to talk to Hale; the tracker lists a step's goals as a checklist. Skip (in the dialog, twice, or Settings → Help) ends it with no rewards. While it runs
  only what it opened shows (sidebar, portrait tabs and tiles, Gear/Potions buttons, and in a skill only
  the nodes you can do: locked cards are hidden); after it, all, except
  Pets (a pet found) and Achievements (one unlocked); Quests always show. Saved under `"tutorial"`; a save
  without it is from before the tutorial and loads finished. Dev panel (F1): Restart tutorial, Tutorial: next step.
- **UI tour** (`Core/Tutorial/UiTour.cs`, `UiTourOffer`, `UiTourOverlay`, `GameScreen.Tour.cs`): ending First Day
  (finishing, skipping or declining it) puts `UiTour.Pending` in the tutorial's saved tip set; once nothing else is up, Hale offers the tour
  and the key is removed. The tour opens a skill page (the one being trained, else Woodcutting) and walks `UiTour.Steps`:
  each lights its targets (`scene-card`, the node cards as one block (`SkillPanel.TourOpenNodes` unfolds the worked or first group, unsaved; `TourCards` keeps it scrolled into view), then the scene, the active `node-card` and the action
  box) through holes in a veil painted in code, with Hale's callout beside them. Settings → Help → UI tour replays it.
- **Tips** (`Core/Tutorial/Tips.cs`, `TipPopup`): a popup the first time you start a skill action (click to speed it up), or
  proficiency (a node at 5), a pet, a wish orb, a knockout or a startable quest turns up; the proficiency and knockout
  tips have a "Read more" wiki link. Each is a pinned sheet of parchment (`mockups/tip-boxes`, look B) with an ink drawing of the
  moment (`Art/Tips/<id>`, ArtGen `tips.py`) and the key words, `<b>` in its text, in red ink. Each shows once (saved with the tutorial); none during the tutorial but the
  knockout and click-speed tips; never during offline catch-up. Settings → Help → Tips turns them off.

### App
- **Notifications** (`Core/Notify/Notifications.cs`, `Game/Notifier.cs`, `NotifyPopup`): local phone notifications
  through Unity's Mobile Notifications package (`com.unity.mobile.notifications`; the Game asmdef's version define
  sets `LEMROV_NOTIFY`, and the code only runs on Android and iOS builds). Per profile: `NotifyPrefs` (`State.Notify`,
  saved as `"notify"`, additive: an old save hasn't been asked) holds whether the first-launch question was answered
  and which `NotifyKind`s are on ("kinds" lists those the save knew: one from before the animals' kind copies its crops choice). `GameRunner` calls `Notifier.Schedule` after saving on pause, quit and leaving for
  the profile picker, and `CancelAll` on load and resume. `NotifyPlanner.Plan` runs a copy of the saved state
  (save JSON round trip) through `Game.Tick` in the offline path's 60 s chunks, up to the offline cap, and notes the
  first queue end (`QueueActive` goes null), Reaper visit, ripe own plot (not a farmhand's, not ripe at the start) and animal turning unhappy (not if one already was);
  the offline limit is the cap plus `ClockDebtSeconds`. It stops once nothing more can happen or after a time budget
  (1.5 s; a 24 h fight takes ~0.3 s on a desktop). `GameScreen` opens `NotifyPopup` once per visit while unanswered
  (after the tutorial offer and Hale's dialog, before tips); Settings → Alerts sets each kind. A new kind: add it
  to `NotifyKind`, `NotifyPrefs.All`/`Id`/`Label`/`Hint`, detect it in `NotifyPlanner`, and test it in `Tests.Notify.cs`.
- **Settings** (`Settings.cs`, PlayerPrefs, shared by every profile): full numbers instead of 12.3M, level-up and queue
  toasts, mute plus master/music/effects volume, the "Sell all" confirmation, and reset. **Save code**: "Copy save
  code" puts the profile on the clipboard as `LEMROV2:` + base64 gzipped JSON (old `ROVLEM2:`/`ROVLEM1:` codes still import); "Import" adds a pasted code as a new profile
  (new id, name + "(imported)") and opens it. Bad codes and full slots show a message instead.
- **Sound** (`AudioManager.cs`, spawned with the runner): every completed action plays its skill's sound (chop, pickaxe,
  fish, smith, cook, pickpocket; "caught" on a failed theft), plus coins, level-ups, pets, purchases, achievements,
  hits/misses, eating, drinking tea ("drink"), the menus' sounds (below) and dialogue blips ("talk", `AudioManager.Talk`: pitched per speaker while a line types). Effects are generated by `python3 Tools/SoundGen/soundgen.py` into
  `Resources/Audio/Sfx` (each sound its own fixed seed, so a rebuild changes nothing else; never hand-edit the WAVs); `levelup`, `death`, `chop`, `pickaxe` (mining) and `coin` are the owner's own mp3s (`pickaxe` takes turns between `pickaxe` and `pickaxe2`, `AudioManager.Alternates`) (`levelup` and `death` dip the music, `AudioManager.Ducks`, and play once per Welcome back reveal) (per-clip volume and pitch: `AudioManager.Trim`, `AudioManager.Pitch`), and soundgen skips any effect or music slot that has a non-wav file. Silent during offline catch-up; each effect plays at
  most every 0.06 s.
- **Menu sounds** (`Core/Audio/UiSounds.cs`: names, volumes, ranks; `Game/UI/Kit/UiSound.cs` plays them; the owner's pick from
  mockups/ui-nav-sounds: parchment, with a small bell on hover). One press makes one sound: `UiRoot` reports each click
  (`UiSound.Press`: tabs and chips tick, other controls click, the rest are silent), handlers say what happened, and at the end
  of the frame the highest rank plays (a page's at once). Pages (`GameScreen.Select`), windows and popups, `Ui.Fold`/`FoldMotion.Bind`, book
  pages and Settings switches already do. A fold with its own click handler calls `UiSound.Fold(open)`; a new kind of pick-one
  control goes in `Clickables.Tabs`. Use `UiSound.Play` for what may also happen without a press, `OnPress` for what
  should be silent then.
- **Music** (`Core/Audio/MusicTracks.cs` picks the slot, `AudioManager` plays it, cross-fading 1.5 s on change).
  Slots: `menu` (profile picker), `gameplay` (idle, default), `combat`, and `skill_<id>` (e.g. `skill_mining`).
  A slot with no track falls back to `gameplay`. To set your own tracks, either:
  - drop a clip (wav/ogg/mp3) named after the slot into `Assets/Resources/Audio/Music/` (e.g. `menu.ogg`,
    `skill_woodcutting.mp3`), or
  - create Assets → Create → Lemrov → Music Library, save it as `Assets/Resources/Audio/MusicLibrary.asset` and
    drag clips into its slots (wins over files).
  The shipped `menu`/`gameplay`/`combat` tracks are the owner's mp3s. `soundgen.py` still has generated `gameplay`/`combat`
  fallbacks but skips any slot that already has a non-wav track. Music clips import as Streaming (`Editor/MusicImporter.cs`).
- **Profiles**: up to 5. Each one is its own file plus a `.bak` of the last good save, swapped in atomically. If a
  save is corrupt, the game loads the backup, moves the bad file to `.corrupt-<ticks>` and tells the player. A save
  from a newer game version is refused, never replaced by its backup. The index file is rebuilt if it's missing.

## UI
- UI Toolkit, built in code (no UXML). Each screen is a `Panel`: built once, `Refresh()` every frame updates text, bars and state classes only.
  Panels that subscribe to `Game` events unsubscribe in `Unbind()` (called when the profile closes).
- Per-frame text: build a string only when the values behind it change (`Stamp`, `Kit/Stamp.cs`), then `Ui.SetText`.
  Cheap stamp inputs: `Game.StatVersion` (gear, upgrades, levels, proficiency, quests, ...: also guards the cached
  `ActionSeconds`; call `InvalidateStats()` after editing `State` by hand), `Bank.Version`, `Statistics.KeysVersion`.
  For checks run every frame use the bool queries (`CanBuyNow`, `CanPlantNow`, `NodeLocked`, ...), not the ones that
  return a reason string. Move animated elements with `style.translate`, not `left`/`top`.
  Show/hide with `Ui.Show` (the USS `hidden` class). Panel headers use `Banner.Head`, rising popups `Ui.FloatUp`.
- Action cards (default style): time and xp sit in an `ActionTimer` (`Kit/Bar.cs`), a bar that fills with the
  action's progress (hourglass + the action's time, star + "+N xp" right; Thieving's odds and Stature loss sit in their own
  `theft-stats` box under it). The level
  requirement is a `Ui.LevelBadge` in the top-left of the art; a `.locked` card turns it red. Icons are
  `Art/Ui/icon_time` and `icon_xp` (ArtGen `ui_assets`).
  Monster cards don't: they show XP per kill as a stat chip and no time estimate (the owner's call).
- UI style (the house style, "banner"): every new or restyled screen, window and popup follows it, so the game
  converges on one look. The profile screen and the "Welcome back" report are the reference. Parts, all in
  `Kit/Banner.cs` (look in `Styles/banner.uss`; screens add sizes and placement only, never their own copy):
  - `Banner.Card`: square corners, 1 px gold edge, an inner line 4 px in. Main cards, popups, modals.
    `Banner.DimCard`: the same with a `--gold-dark` edge, for secondary boxes (the sidebar's Gains tray).
    `dim` (class) gives it a `--gold-dark` edge: cards inside a card, hover cards. Every `Window` and `Popup` is one, with the panels'
    `Banner.Head` (framed icon, TITLE plank, close box in the right slot, dim subtitle under it).
  - `Banner.Parchment`: a pinned sheet of paper for what is written down (the quests; `slip` = a list row, `slip worn` = darker,
    locked), `.parchment` in `banner.uss`, art in `Tools/ArtGen/art/parchment.py`. Text, wells, rules, sections, tags and buttons
    inside turn to ink by themselves, in fixed colours (`--book-*`, `--note-*`): give new text there an ink colour, never `--text` or `--gold`.
  - The wiki, the completion log and Statistics are open books (`Kit/Book.cs`, `Styles/book.uss`, art in `Tools/ArtGen/art/book.py`):
    dark ink from the `--book-*` colours, bookmark tabs (`Book.Tab`), their own small inked buttons (`Book.InkBtn`), ruled headings
    (`Book.Heading`), fact tables (`Book.Fact`), a pick-one control (`Book.Seg`), and a plank over the cover instead of `Banner.Head`.
    Pages turn (Back, Next, mouse wheel): in the wiki and the log the left one (`PageTurner`) while the right one scrolls, in
    Statistics the whole spread. Phones held upright show one page at a time. The wiki (`WikiPanel`, `wiki.uss`) is brown leather, the
    log (`CompletionPanel`, `album.uss`) and Statistics (`StatisticsPanel`, `statistics.uss`) green.
  - `Banner.Head`: every panel's head except the open books, and skill pages and Combat, which use the skill header (badge portrait + name tag) (the shop's look): its art in a `Banner.Frame` and optional extras (the shop's
    coins), a gold ◆ rule to the TITLE on a wooden plank in the middle, the rule again and a right slot (a
    `Banner.Tag`, buttons); a square bar and the subtitle centred under it.
  - `Banner.Frame`: a sprite in a square 2 px gold frame (window, panel and plaque head icons). `Banner.Well`: a sprite
    in a square box with a thin `--gold-dark` edge (row and card icons). `gold-tag dim`: a gold-dark tag for facts.
  - `Banner.Corners`: a card with a dark outline and a gold diamond on each corner, for the one main thing on a screen (the title
    screen's adventurer). `Banner.Crest`: three diamonds between fading gold lines, under a title.
  - `Banner.Portrait`: a square gold frame around a sprite with a `Banner.Tag` centred on its top edge (the level).
    It keeps a 14 px top margin (`.framed-portrait-tagged`) so clipping containers never cut the tag; a screen that
    juts the portrait over its card sets its own `margin-top` and leaves the room in the card.
    A card's hero portrait juts above the card's top edge (negative top margin).
  - `Banner.Plank`: a name on the hewn oak plank (9-sliced, `small` for list rows; planks and ribbons are drawn by
    ArtGen `signs.py`). One sprite per height: `Art/Ui/plank_wood` 52 px, `plank_wood_mid` 36-48, `plank_wood_small` 22-26; USS that
    sets another height sets the sprite too.
  - `Banner.Ribbon`: the ONE main action of a card (Continue, Collect) as a gold banner whose ends curl into rolls
    (`Art/Ui/ribbon_roll`, tinted); the button is the cloth between them (`ribbon_face`: light and shade over its own
    colour). Other buttons stay plain.
  - `Banner.Tag` / `IconTag`: square gold tags for levels ("LV 217") and short facts ("8m 46s away"); never pills.
  - `Banner.Kicker`: "── WELCOME BACK ──" small gold caps over a title. `Banner.Rule`: gold line with a ◆, between
    a card's header and body. `Banner.Section`: section titles inside a card (gold caps, fading line).
  - Boxes inside a card (stats, rows, tiles, wells): square corners, `--border` edges on `--panel-2`; important ones
    get a `--gold-dark` edge. `Banner.Diamond`: the gold ◆ on the top edge of the picked/equipped tile or swatch.
    `Banner.Card("dim", ...)` / `Banner.DimCard`: the same card with a `--gold-dark` edge, for the many cards of a
    list, secondary strips (Gains tray, foreman, node-group headers) and foldable section cards. `Banner.Seg`: a square
    `.seg` toggle (Settings). A page of two halves: `.page-toggle` with `.page-half`s (the Shop's Skills tab, the Trading Post upright), `.back-btn` out of what one opened. `Banner.Gem`: an inline ◆ (the font has none), as in "◆ JOURNEYMAN ◆". `Banner.GemTag`: a gold tag between two
    gems ("◆ WHILE YOU'RE AWAY ◆" on the notifications question).
    `gold-tag small` (and `off`) for counts on tabs and states on tiles; `gold-tag soft`/`dim` (a `--gold-dark` edge,
    gold text) for quieter facts. `Banner.Ribbon(btn, "small")`: a tile's or row's own main action (Buy, Claim); `off`
    turns the rolls brown while it can't be done.
    `.banner-chip`: a square pick-one-of-N chip on a plain Button (no `.btn`, so skins leave it alone), gold when
    `selected`. Dots and bullets are small rotated squares (◆), not circles. Destructive actions
    are small red diamonds.
  - `dim` on a `Banner.Card` (a `--gold-dark` edge: a screen's secondary cards) or a tag (gold text, dark edge);
    `banner-well`: a deep square box with a `--gold-dark` edge holding a sprite (food, a monster, a route stop).
  - Node cards' art: a small pixel scene behind the sprite (`Art/Ui/node_scene`, sky and hills tinted with the
    skill's colour in `SkillPanel.NodeCard`, over the untinted `node_soil` strip; drawn by artgen's `node_scene`).
  - `SlotButton`: a skill's slot (the censer, the compost bin) as a square icon top right of its scene that opens the
    slot's window; grey when empty, gold while filled (bar and count), a gold pulse and "!" while empty and you hold
    something for it. Hunter's bait is one that switches on and off instead (`BaitSlot`). A new skill slot uses it, not a strip in the list.
  - Page switches (`GameScreen.SwapPage`): the old page stays on screen while the new one loads its art and is laid out
    over it, unseen, then takes its place a frame later. So a page's `Refresh` runs once before its first layout pass:
    anything placed from an element's size must cope with having none yet, and may be placed on the next `Refresh`.
  New parts that the style needs go into the kit (with a line here), not into one screen. Mock a new look up first
  (HTML screenshots or a canvas) before building it.
- Player-facing and character-facing UI: every box is one or the other. Ask "could my character see or touch this?"
  - **No: player-facing.** Only the person playing sees it. The look is Combat's "Route from town" box: a solid
    `Banner.DimCard` (`--panel`, a thin `--gold-dark` edge, the inner line), "── ◆ TITLE ◆ ──" centred in small gold caps
    (`Ui.FancyHeader`), `Banner.Well` for icons, plain text and thin
    bars. No wood, paper, cloth or props, and nothing see-through (skill pages' node cards keep their frosted art).
    Examples: the sidebar and top bar, the route, the queue, Settings, Appearance, hover cards, toasts, the Gains tray, popups of numbers and unlocks.
  - **Yes: character-facing.** It is a thing in the world, so it is drawn as that thing (wood, parchment, shelves, tags), in the
    place it stands when the page has one. It has to look like the thing with Living light off too (off is the default).
    Examples: the daily task board, quest notices, the Shop's cabinet, the Trading Post's stall, the Reaper's counter, the
    Slayer board, the achievements' banners, the house in Home.
  - Sort by box, not by page: on the Slayer page the board of posters is character-facing, the points and tally cards beside
    it player-facing.
  - Looks the owner approved before this rule stay until a new mockup is approved: the wooden title planks and ribbons on
    player-facing pages, the parchment tips, the open books (wiki, completion log, Statistics). The Welcome back report's name is
    already plain text, on the owner's word ("this is player facing"); its Collect ribbon stays.
- Palette: modern medieval fantasy. Dark stone panels, parchment text, gold accents. The palette lives
  only in USS (variables in `Styles/palette.uss`); use the `tone-gold/danger/good/steel/pet` classes on badges,
  bars and toasts, and `Theme.Category` (a `tone-cat-*` class) for item tiles. Skill colours come from content
  (`SkillDef.Color`, via `Theme.Skill`). A core test rejects hard-coded colours in the USS.
- Layout: PC landscape uses a sidebar and a content panel. The top bar: wordmark, Gear/Potions, the coin counter (click = Shop), the
  action box (fills the space), totem chips, Appearance/Settings, then the wiki search (as wide as the bank's item
  panel). The sidebar opens with the profile (name, total level; click for Save and Profiles) and a chevron that
  collapses it to a thin rail (saved), then the Queue button (`BuildQueueButton`: while it runs, time left and step
  "2h 14m · 3/5" (`Game.QueueStep`/`QueueSteps`) and a fill (`QueueRunProgress`, from `State.QueueRunDone`/
  `QueueRunSeconds`: this run's finished steps, saved; reset when the queue starts from a stop); else steps waiting;
  the icon alone when collapsed). Sections: Activity (Bank, Shop, Daily tasks, Trading Post, Home, Reaper's Hall; fold key
  `nav.town`), Combat (the Combat panel, then the combat skills), Exploration, Gathering, Processing, Collection. The side it sits
  on is a setting (`Settings.SkillBar`: left, right or bottom, landscape only; players see it called the "skill bar"): `GameScreen.Bar.cs` moves
  the same sidebar with classes on the screen (`nav-at-right`, `nav-at-bottom`, `nav-shut`, `nav-cards`, `nav-two`; USS
  "Skill bar on another side"). At the bottom each section is a tab and only the picked one's entries show, as cards; `Core/Util/SkillBarFit.cs`
  gives them one line, or two once the fullest section doesn't fit (then sideways scrolling), so new entries need no layout work. Code that points
  or flies to an entry uses `NavSpot` or `NavTarget`, which give the section's tab while the entry isn't on show. On a portrait screen the root gets the `.portrait` class
  and cards go full width. The top bar is one row (action, totem icons, Statistics, wiki search, ☰); the ☰ menu
  holds Appearance, Settings / Achievements, Pets, Completion and the profile buttons (`GameScreen.SetPortrait` moves those elements). The sidebar becomes
  five bottom tabs (Skills, Combat, Bank, Shop, More); Skills and More open a sheet of tiles. A new sidebar entry
  needs a tile in `BuildSidebar` too. Skill panels fold the foreman bar to one line,
  and the foreman and tea box scroll with the node list (`SkillPanel.SetPortrait`); ranks are a popup from the header's Ranks icon. The
  top bar's coin counter is compact (12.3K) in portrait. Layout USS can't do inside a panel goes in `Panel.SetPortrait`, which `GameScreen` calls on every
  panel. Bank in portrait: tabs and sort chips scroll sideways on one line each, the item detail is a closable sheet
  over the bottom of the grid, and the tab editor is one line.
  Phones: the Android back button (Escape) closes the top popup, then a top-bar window, menu or sheet; those menus and sheets
  also close when the app goes to the background (`GameScreen.CloseMenusNow`). Any window or popup still open when the in-game Welcome
  back report comes up is hidden until it's collected (`.away-open` on the app, set by `UiRoot`). Touch hover
  cards open on a long press and stay after the finger lifts (that release is dropped, so reading a hint never acts); the next
  tap anywhere only closes the card, and holding the card opens its wiki page (`HoverCard`). Phones play in landscape; Settings → General → "Portrait mode"
  lets them also turn upright with the phone (`Device.cs`; tablets rotate freely); cursor cosmetics are hidden on phones and tablets.
- Collection screens (`PetsPanel`, `CompletionPanel`): Pets (found pets with details, missing ones as silhouettes showing training
  time so far), Completion log (an album: a tab per chapter, finds mounted and missing ones a faint shape, the picked entry with its numbers and
  where to get it on the right page, the contents behind the ribbon).
- Statistics (`StatisticsPanel`, `Styles/statistics.uss`): a record book, seven chapters on bookmark tabs. Overview (you, completion,
  time, records, where your time went), Graphs (`StatsGraphs`), Skills (most trained first), Combat (with the monster you
  fought most), Monsters (a shadow until the first kill), Work (coins in and out, hired help, bonus XP, what each trade
  counts), Items. A chapter is one spread, or runs on over more pages (`Flow` measures what fits, from the row heights in
  `StatisticsPanel.Pages.cs`: change them there and in the USS together). Only the open pages are built.
- Settings (`SettingsPanel.cs`; `SettingsPanel.Saves.cs`: the Saves page and the error log): tabs General, Graphics,
  Sound, Alerts, Saves, Help. A page is banner cards (`Group`), a row per setting (`Switch`, `Choice`, `Row`) with what
  it does always written under its name; a card's note says when it is for this profile only; `Sub` indents a row that
  belongs to the one above; anything that can't be undone uses `Sure`. One column, capped at 820 px in landscape and
  centred under the header like the tabs. The search box (`SettingsPanel.Search.cs`, right of the header) shows every
  tab's matching rows at once: `Row` and `Choice` give a row its words (name, note, choices), `Also` and `Page` add ones it
  doesn't show ("font" finds Text size), and a row built by hand sets its own `userData`. The title screen's gear shows
  the same page without what needs an open profile (`SettingsPopup`).
- Settings that overrule others: scenes ask `Settings.LivingBackdrops` and `Settings.ScreenShake`, which already count
  Backdrops and Reduce motion; only the settings page reads the raw switches (`LivingChoice`, `ShakeChoice`). New
  motion that slides, shakes or zooms checks `Settings.ReduceMotion`.
- Text size: `Core/Util/UiScale.cs` picks the logical canvas (900 px tall in landscape, 480 px wide in portrait, less
  for Large, more for Small) and `UiRoot` applies it, so everything grows together and font sizes stay in the USS.
- Wiki (`WikiPanel.cs`, sidebar → Wiki, or type in the top-bar search): results update as you type, as a grid of tiles
  (three to a row, four with no page open; one column in portrait); chips under the search narrow them to one kind
  (`Wiki.Search(q, max, kind)`). The page is a slim card on the right, only as tall as its content (scrolls past the
  screen); plain facts show as tiles (label, value, "base" under), linked rows as rows. A page shows
  everything about the entry. For items: category, sell price, owned, total obtained, where to get it (node, level,
  quantity, chance, time; monster drops), what uses it (recipes, food, selling). For nodes: level, base and your
  action time, XP and XP/h, proficiency, double/keep chances, needs and gives, gold/h. Skills, monsters, pets,
  upgrades, quests and topics (Gathering, Processing, Combat, Proficiency) have their own pages. Linked rows open that page; Back goes back. Item names across the game (bank, shop, node cards,
  combat drops, completion log, statistics, the welcome-back window) are links to their page (`WikiLinks.cs`). New content shows up automatically.
- Appearance layout (`AppearancePanel.cs`): one `Banner.Card` with two page tabs, Character (always what the page opens
  on) and UI. Character: the hero (the front portrait, `Characters/player`, which `PlayerLook` keeps in the worn look;
  total level, name on a plank, a box per part worn that opens its tab, Random / Reset) beside the colour rows (two across), the outfit tiles (tabs Full set, Head, Body, Legs, Hands; a switch Everyday or Mastery;
  a part's tiles show it alone, `PlayerLook.Alone`) and a `.seg` of weapon icons; it fits a 16:9 screen without scrolling. UI: a tab per `CosmeticSlot` (with owned/total, one sideways-scrolling
  line), a grid of small tiles (preview, name, Equipped / Owned / price; click to pick) and one detail bar with the picked
  tile's description and Equip / Buy in shop (a ribbon). Colours: a box per wheel, presets as tiles of their four colours, in a
  `Carousel`. Portrait is USS only: the character page stacks and scrolls, wheels and presets go two by two (wheels big
  enough to drag with a thumb) and the detail bar's ribbon goes full width under the text.
- Character customizer (`AppearancePanel.CharacterEditor`): a free colour per `LookPart` (Skin,
  Tunic, Helm, Trousers, Glow, Blade) from `CharacterLooks` (`Core/Cosmetics/CharacterLook.cs`; option 0 = the colours the art is drawn
  in). `Game.SetLook` / `LookOf` / `ResetLook`; saved as `"look"` (part → option id, additive). `PlayerLook` (`Fx/`)
  recolours every player sprite (`Anim/player_*`, `Characters/player`) at runtime: `Art.Load` hands out a copy, and each
  exact default colour and its `shade()` (f 0.50-1.00) maps to the same shade of the picked colour; a change repaints
  the copies in place, so scenes update at once. Those PNGs are imported readable (`PixelArtImporter`). Add an option:
  append it to its list (never rename an id). Recolouring a new part needs its own default colour in the player art.
- Outfits (same page, under the swatches): each `Outfit` is a cosmetic bought in the shop (`outfit_<id>`; a locked tile shows its price and opens the shop) (Adventurer = the art as drawn, Hooded, Robe, Wizard, Knight, Pirate, Ranger,
  Bandit, Circuit Suit, Grid Sentinel; `CharacterLooks.Outfits`, `Game.OwnsOutfit`). It is four parts, `OutfitPart` Head, Body, Legs (with the boots), Hands, and
  the player mixes them: `Game.SetOutfit(id)` puts on the full set, `SetOutfit(part, id)` one part, `OutfitOf(part)` says where a part comes from and
  `OutfitOf()` which whole outfit is worn (**null in a mix**). Saved as `"outfit"` and `"outfitMix"` (the parts that differ from it), additive; Reset clears both.
  A robe (`Outfit.Robed`) covers the legs and keeps its own boots: it has no legs to give, and the ones picked are kept under it (`CharacterLook.Hidden`).
  `Outfit.Uses(part, colour)` says which colours each part shows: a colour's row shows while a visible part has it (a core test compares it with the art).
  Art: ArtGen `art/outfit_art.py` holds each outfit as pixel rows, front and side (letters = shades of the part colours, plus fixed
  trims). `art/mix_parts.py` cuts them into parts (`CUTS`: the portrait's neck and hem rows) and `anim.build_parts` writes `Art/Parts`:
  `Outfits/<id>` (its parts), `Anim/<clip>` and `Look/<weapon>` (every player clip and portrait without an outfit, over a map of
  where each part goes; the maps are read off the poses by drawing them with test patterns, so a new pose needs nothing extra) and `parts.txt` (cuts, and each clip's frames).
  `LookPainter` (Core) puts a mix together over a clip, and `PlayerLook` paints its copies with it (the default outfit is the art as drawn). `Tools/ArtGen/mixcheck.py [mixes]` compares it with ArtGen
  drawing the same mixes, every full set included (CI runs it). Add an outfit: append it to `wardrobe.IDS` and `Outfits` (same id, same order), draw
  its rows in `outfit_art.py` (`FRONT`, `SIDE`; legs `wardrobe.side_legs`), add its cut to `CUTS`, rebuild. In fights only what your armour leaves showing is drawn (`anim.fight_body`): a robe ends at the hips over worn legs (`LookParts.Frame.Cut`).
- Mastery outfits (same page, the Everyday / Mastery switch): one per skill, free at level 99 in it
  (`Core/Cosmetics/MasteryOutfits.cs`: `Locked`, `Unseen`; `CharacterLooks.Outfits` with a `SkillId`, ids `mastery_<skill>`).
  Colours are fixed except the skin. Each `Holds` a weapon: `"tool"` is its own golden one (`ToolName`, icon
  `Ui/look_tool_<skill>`), offered while any part of it shows (`CharacterLook.Bringing`, `Game.HoldFrom`); what an outfit holds is free with it, bought or not (`Game.EquippedCosmetic` is then null). A full set is put on with it; picking another one you own sets `CharacterLook.OwnWeapon` (saved as `"ownWeapon"`).
  A single part leaves the weapon as it is; `CharacterLook.Held` (saved as `"lookHeld"`) is the outfit whose tool a mix shows;
  the everyday weapon is kept for when the outfit comes off. `MasteryUnlock` (Windows/) pops up once per outfit
  (`GameState.MasterySeen`, saved as `"masterySeen"`), from the state, so offline levels and older profiles count too.
  Art: `Tools/ArtGen/art/mastery_art.py`, a palette and pixel rows (front, side) per outfit, and the tools.
- Hands: nobody has arms, only big floating hands (the player's gloved by outfit; workers', the foreman's and the First
  Mate's bare). Every pose calls `art/arms.py` (`arm` with the shoulder and where the hand is, `hand` to close over a
  tool), never a bare skin line; `arms.nearer` steps the body in where the hands would float far off. `arms.glove` holds each outfit's glove and rim colours (a new outfit
  that differs needs a row); an outfit whose hands and face are covered leaves the skin (`S`) out of its `Outfits` line.
- Thieving's marks (`npc_*`, and the loading screen's gate guards) are drawn like the portrait: `art/townsfolk.py` `FOLK`, a palette,
  gloves, pixel rows and what they hold per person. Eyes use `EYE`, which `thief_poses.py` turns to the thief when they look round.
- Glowing looks: the Circuit Suit and Grid Sentinel outfits draw their seams in `wardrobe.GLOW` and the Blade weapon its
  beam in `wardrobe.BLADE`, the defaults of `LookPart.Glow` / `LookPart.Blade`, so they recolour like any part.
  `core.render` runs `wardrobe.bloom` on every pixel sprite: each GLOW / BLADE pixel gets a soft 2 px halo of its colour
  (falling alpha, over see-through pixels only: the outline stays dark), so the halo recolours too. Keep those
  two colours out of other art. In game the halo breathes: `PlayerLook` notes each copy's halo pixels (see-through
  pixels of those two colours) when it paints it, and `PlayerLook.Pulse` (called from `UiRoot.Update`, ~15 times a
  second, unscaled time) scales their alpha 0.55-1.35x over a 1.8 s sine. `CharacterLook.Shows(part)` decides which colour rows show (Glow with those outfits,
  Blade while the Blade is held).
- Look weapon (same page): Sword & shield (default), Axe, Spear, Staff, Bow, Blade or None (`CharacterLooks.Weapons`,
  `Game.SetWeapon` / `WeaponOf`, saved as `"lookWeapon"`, additive; cosmetics too, `weapon_<id>`, None is free), picked from icons (`Ui/look_weapon_<id>`,
  `look_weapons.ICONS`). ArtGen `art/look_weapons.py` holds each as pixel rows, used by all three. Look only: the portrait
  (`Parts/Look/<weapon>`, drawn by `look_weapons.front`), which the Appearance page shows; combat still
  shows the real gear.
- Title screen looks: `ProfileSummary.Look` (copied on save, stored in the profile index as `"look"`; an older index
  reads it from the profile once) draws each slot's portrait in its own profile's look (`PlayerLook.Portrait(id, look)`,
  a copy per profile that `Apply` leaves alone). The large adventurer and its scene follow the selected profile
  (`PlayerLook.Menu`, used by `Apply` while no game is open).
- Title screen (`ProfileScreen`, moved by `MenuFx`, look in `profile.uss`): the selected adventurer at work in their activity's place
  (`Scenes/MenuScene.cs`). A living place shows 108 of its rows (116 upright), more than the 72 the strips are drawn with, so everything in it shares one
  pixel size: `FarmStripSky` and `MineStrip` take a `View` (how much shows, how high the sun climbs, rays, birds), the sky is `FarmStrip/skytall_<look>`
  and what rises past a strip's top edge (crowns, rafters, a cave roof) is `BackdropFx/top_<place>_<look>` ("top"/"roof" lines in its spec). Dark
  grass (`menu_grass`) grows in front, except indoors, at sea and in `MenuScene.Bare`: add a new land with a paved or wet front there.
  Idle, fighting or surveying: the keep's hall (`Scenes/KeepHall.cs`, `Tools/ArtGen/art/menu_hall.py`: a wide and an upright set per look). Each window's light is
  the same wall drawn lit, with the light's shape as its alpha, so fading a layer lights the stones; `_haze` is the part in front of the adventurer. The game
  blends in linear light, so `menu_hall.alpha` picks alphas that look even there. `KeepHall.cs`'s numbers and `SIZES` / `WINDOWS` go together.
  Each slot shows its own adventurer's place, or a piece of the hall (`PlaceStrip`, one kept per profile). Art: `Tools/ArtGen/art/menu_scene.py`.
- Launch screen (`Transitions`): `Scenes/CityGate.cs`, the city's gate at the hour over the game's own sky, with braziers and guards; wide and upright
  sets (`Tools/ArtGen/art/city_gate.py`, `citygate_living_<look>` and `..._portrait`; `PLACES` there and the numbers in `CityGate.cs` go together). Dropped after the
  fade, so its sheets leave memory. The wordmark on both screens is `Kit/Wordmark.cs`.
- Colour scheme (Appearance → Colours tab, `Core/Cosmetics/ThemeColors.cs`): free. A colour wheel (`ColorWheel.cs`) per
  `ThemePart` (Background, Borders (unset = follows Background), Text, Accent), plus presets (Emberforge, Frostvale, Elder Grove, Duskveil) and Default.
  UI Toolkit can't set USS variables at runtime, so the wheel is a grid (24 hues × 4 rings + grey) and each cell is a
  generated class in `Styles/theme-colors.uss` (`Tools/CoreTests/run.sh --update-theme`; a test checks it's current)
  that `Skin` puts on `.app`. Each variable keeps the default theme's luminance whatever the hue (contrast is tested).
  Saved as `"themeColors"` (part → `h05r3`; none = the default `theme_stone` palette). The paid themes were removed
  in v17: owned ones refunded, the worn one became its preset.
- Cosmetics (top bar → Appearance; ☰ menu in portrait; `AppearancePanel.cs`): per profile, purely visual. Each `CosmeticSlot` has one
  default (always owned) plus unlocks bought with coins (`Game.BuyCosmetic`; only in Shop → Cosmetics; Appearance equips and links there) or granted from anywhere
  (`Game.UnlockCosmetic`, for future achievements/events). `Skin` puts each equipped cosmetic's id on `.app` as a
  USS class, so the look lives in USS (frames in `base.uss`, the rest in `Styles/cosmetics.uss`): a
  **frame** restyles `.card`, a **background** is a drawn 640x420 scene (`Art/Backgrounds`, `background_scenes.py`) that `Fx/BackgroundScene.cs` puts behind `.content`, with a loop over it if it moves
  (`Art/BackdropFx/cosmetic_<id>`). While one is worn (not Plain stone), `PageBackdrops.On` is false and no page shows its own backdrop (skills, Combat, Daily tasks, Quests, the Bank, Shop, Trading Post and Reaper's Hall); the work scenes and fights at the top of a page stay.
  A page with a backdrop asks `PageBackdrops`, never `Settings.SkillBackdrops` alone (tested).
  **Outfits** and **weapons** dress the character instead: `Game.EquipCosmetic` puts them in the look (`CosmeticDef.IsLook`), so they have no USS class. Button looks were removed in v27 (owned ones refunded). Invalid or unowned equips fall back to the default.
  Moving frames (neon trails, glows, ripples...) get a `FxPaint`
  (`CosmeticFx.cs`): Painter2D drawing from each card's own `generateVisualContent`
  (never a child element: that would break text sizing and clipping), following the equipped id, with colours from
  `.fx-<id>` in USS. The Appearance previews pin one to their cosmetic.
  A **cursor** is a 32x32 sprite (`Art/Cursors`) set as the hardware cursor by `CursorSkin`, with animation frames,
  a hover sprite over buttons, and a trail or click effect drawn in a top overlay; hover a cursor's Appearance card to try it. Every palette colour follows the theme
  (USS variables and tone classes; graph lines read their legend swatch). Skill colours (content), sprites and the
  work-scene art stay the same in every theme.
- Dev tools (`DevPanel.cs`, press **F1** in game; look at the end of `Styles/portrait.uss`): a banner card with the Window's plank
  head. Always shown under it: Fast forward (+1m to +1d, the offline catch-up path) and **Infinite resources** Off/On
  (`Bank.Infinite`, not saved): `Has`/`TryRemove` pass without spending, so skills, upgrades, food and totems are free.
  Moves and sales use `Bank.Take`, which is real. Three tabs. **Items**: search, Add/Remove, an amount (1 to 1M) and a
  filter (Logs, Bark, Ores = what Mining's nodes give, Bars, Orbs, Food, Gear; Pets lists pets and gives or takes
  one, `Game.DevSetPet`, not counted as found), then click tiles (a well with the bank count on its corner). Spawned items don't count in the
  completion log or statistics (`Game.DevGive`). **Skills**: a −/+ stepper, Max and Reset per skill, Max all / Reset
  all (`Game.DevSetLevel`; refunds skill points over the new level, no level-up events). **Quests**: each quest's status and step, Next step
  (`Game.DevQuestStep`, skips its cost), Finish (`Game.DevFinishQuest`, rewards paid) and Reset (`Game.DevResetQuest`),
  Finish all / Reset all. **Shortcuts**: cards of
  one-click cheats (Economy, Progress, Tutorial, a red Danger card for the deaths) and the live sidebar-carousel numbers.
- Scrolling lists (sidebar and every panel) use `Carousel.cs`, never `ScrollView`: no scrollbar, stops at both
  ends, eased wheel, drag with fling, and a gold chevron + fade at each end that only shows while there is more
  that way. Add children to the carousel as normal. Fades are
  tinted to the background in USS (`.card .carousel-fade` etc.); text boxes and `no-drag` elements keep their drags.
- The top-bar action box's icon square opens the current skill (or Combat); the rest of the box is an active click.
- Active play: click the top-bar action, the active node card, the tended pen animal or the fight scene to work faster.
- Shop (`ShopPanel.cs`, banner style; styles in `shop.uss`; mockup and built pictures in `mockups/shop-rework`): a header with
  "◆ SHOP ◆" on a wooden plank (the icon at its left, a search box at its right; in portrait a magnifier that opens the box
  under it), four big square tabs (Supplies, Skills, Cosmetics, Sell items; the selected one a banner card), and one layout for
  all four (`ShopPanel.Cabinet.cs`): a wooden cabinet with the tab's chips under its crown, goods on shelves (a `Good` each, in
  labelled `Bay`s) with a price tag under each, and a line on its base; the picked thing's card at the right with its Buy or
  Sell. Tags: a price, a gold edge on an upgrade or gear you can buy now, grey with a lock and the level it needs, a green tick when it's yours.
  With living light on, the page stands in the store (`RoomBackdrop`): the picked thing lies on the counter by the shopkeeper and
  its card is the counter's front (`PlaceByCounter`; the counter's place is `living_store.py`'s, a core test compares them). In
  portrait there is no shopkeeper or counter: a short card (no tier strip or story) stands under the cabinet.
  Things stand on the boards by what their icon draws, not by its edge (`Art.Standing`, the Trading Post's and the Reaper's shelves too: icons leave 0 to 8 blank rows under the drawing; a new folder of such icons must be readable in `PixelArtImporter`).
  `FitShelves` picks how many shelves and goods fit; more scroll. The search (`ShopPanel.Search.cs`) filters every tab by name, dims
  tabs with no match and says where matches are; it clears when the shop opens.
  Supplies (`ShopPanel.Supplies.cs`, consumables only): everything on two shelves (Food, Craft and training, Animals), chips narrow
  it to one skill (the pens' Buy in shop opens Husbandry's); the card says what it is for (`Supplies.Describe`, Core) and has
  `BuyCard`'s amounts (×1 to ×500 or Custom; ×10 picked at first, animals ×1). Skills (`ShopPanel.Pages.cs`, mockups/shop-phone): Ready to buy (every upgrade `ShopNews` counts, the trained skill's
  first, then the cheapest) and All skills (a drawer per skill), a drawer opening on `DrawerBays`: unlocked, then locked. In portrait they are lines
  (`MakeLine`: a price tag that buys), locked ones behind a fold, and a line's card is a `Popup` (`OpenDetail`). The goods (`ShopPanel.Skills.cs`):
  tools, encyclopedia, thrift, surplus, workers, foreman, drills and
  gear (spyglass, outfit, gloves, training gear), one thing per line of tiers; the card has the next tier with a strip checking off
  the owned ones, or the level bar, the bars it needs, and what you have now beside what you'd have (`SkillBoosts.With`); the base sums up the
  skill (speed, crew, materials kept, double output). It opens on the first thing you can buy. Cosmetics (`ShopPanel.Cosmetics.cs`): every cosmetic with a
  coin price, a chip per slot, frames and backgrounds as paintings; the card has Appearance's live preview and Buy (buys and
  equips), Equip or EQUIPPED. Sell (`ShopPanel.Sell.cs`): sort chips over the bank's things (count, name, worth, padlock if locked);
  the card: have / each / all worth, amount field with −/+, a slider, quick picks (1, 10, 100, Half, Keep 1, All), one red SELL
  with the coins you get, and Lock/Unlock; the base has the unlocked worth and the red "Sell all unlocked".
  `node mockups/shop-rework/built-shot.js check` lays the page out with the game's USS over every skill, tab and screen size and lists what doesn't fit.
- Work scene (`WorkScene.cs`): animated banner at the top of every skill panel. Hired workers get their own
  smaller lane, each following their own swing (`SkillAction`'s crew timers: you, then each hired worker and a temp
  worker, each at their own speed; together one action per `Duration`, the same output as before). Each worker stands over a thin bar
  of their own swing (`WorkScene.SyncBar`: gold; red while a stun runs out, purple for a knockout; none for the
  foreman). A lane's tool winds up with its member's swing and lands when it completes (`ActionCompletedInfo.Member`); the target reacts and
  the loot pops up. Click the scene to push your own swing (the workers keep their pace), or to start. A caught
  worker is stunned alone (`SkillAction.MemberStunLeft`); the crew timers are saved (`ActionSave.CrewTimers`).
  - Woodcutting: `WorkScene`'s strip mode (as Farming's chores, below), each tree in its own forest (`art/wood_strip.py`, "farmstrip_<tree>"),
    seen close up (`.close-scene`): the place and you at 3x, you in the middle until workers join at 2x, a little further back.
    The tree fits under the bar's top edge even at your 3x (`wood_strip.py` `TREE_H`), in 96px frames, its trunk where the axe lands (`WorkScene.TrunkAt`): `<tree>_tall` (a frame per cut, 0-4),
    `_shake<cuts>`, every 5th log `_fell`, `_stump`, `_grow`; `_burst` is the chips and leaves. The title screen shows all of it large (`MenuScene`).
    Mining: pickaxe in a lantern-lit tunnel;
    every 5th ore the rock crumbles and reforms.
    Quest steps: one with a place behind the node list has it over the list too, in its skill's own clips and only while you work it (`WorkScene`'s `usual` node comes back after).
    `art/quest_strip.py` draws the places ("farmstrip_<step>", or for Mining `MineStrip/<step>` and "minestrip_<step>", under the open sky: `MineStrip.Open`), `art/quest_work.py` what's
    worked: plants to pick (the reeds, where you wade: `<who>_quest_wade_reeds_strip`; the burrow), marks to rob (a Lightkeeper in a 96px frame, so its light reaches you: `WorkScene.TheftAt`;
    Grubb) and a starstone as big as a tree. All but the feather trail are always at night (`FarmStripSky.Nights`, `WorkScene.Nights`). A step without a row in both shows the skill's last node.
    Fishing: strip mode too, as close up, each spot its own water (`art/fish_strip.py`, "farmstrip_<spot>"; it mirrors its shore and sky). The angler
    (`art/fish_poses.py`: verb `fish_strip`, or the spot's own `<spot>_strip`: the shrimp spot's pot) and the line and float (`<spot>_work`) share
    their frames: the wait and the bite over the progress, impact, recovery, then the cast by the clock (`WorkScene.Pose`). `<spot>_find` is the
    catch flying into the creel (`<spot>_creel`, 0-5 fish), `_burst` a splash. The title screen shows the same clips (`MenuScene`); the small `_idle`, `_hit`, `_rest` and `player_fish` are only a fallback.
    Smithing: strip mode too, as close up, every recipe in one forge (`art/forge_strip.py`, "farmstrip_smithy", opaque; `FarmStripSky.ForgeTints`), run as Crafting's
    bench is (`WorkScene.IsCraft`). `art/forge_bench.py`: `player_smelt_strip` and `player_smith_strip`, 64 px frames (room to swing; sparks, flames and the pour are in them),
    a 12-frame loop of the hands for each of 5 parts of the progress. Per recipe, from the item's own sprite: `_work` (the furnace, 12 frames a part, or the
    anvil, one a part), `_rest` (nobody at work: a cold bar), `_find` (it hops onto the pile), `_creel` (the pallet or crate, 0-5). What follows is the fallback:
    Smithing's old scene (`art/forge.py`): smelting holds a crucible in a furnace on tongs and pours the bar into a mould (verb
    "smelt"); gear is hammered white-hot on the anvil, flashes, throws streak
    sparks and cools to its colours. The forge behind (`forge.background`, also each `bg_smelt_*`): no hearth, shelves
    and wall candles kept above the hired workers' heads, nothing on the floor but a lava vent. Cooking (`art/pantry.py`): pan over a cast-iron range, the plate flares and steams.
    Thieving: strip mode too, as close up, its 25 jobs at ten places (`art/thief_strip.py` `PLACES`; "farmstrip_<job>" plays its place's sheets,
    which jobs share: `living_thieving.JOBS`). `art/thief_poses.py`: a motion per `TheftKind` (`creep_strip`, `pick_strip`, `pry_strip`,
    `wheel_strip`; `WorkScene.TheftVerb`), and per job `<job>_work` (the mark, chest or front, frame for frame with the thief), `_rest`,
    `_caught` ("!", while the thief is stunned), `_find` (the loot flying to the sack) and `_creel` (the cover and the sack, 0-5 hauls), all bigger than 48 px (of yours only the lowest 42 show).
    A pocket's wind-up follows the progress; the other kinds take up to a minute, so theirs loops by the clock (`WorkScene.RoundPose`).
    The title screen shows the same clips (`MenuScene`); `_idle`, `_hit`, `_alert` and `player_steal` are the fallback.
    Hunter: strip mode too, as close up, a place per land (`art/hunt_strip.py` `PLACES`, "farmstrip_hunt_<land>", on Woodcutting's strip kit). `art/hunt_poses.py`: you
    behind a bush with the trap's rope (`player_hunt_strip`), and `<beast>_job` as the barn chores' (rope, trap, beast and the pack, five catches to a job); the beasts
    themselves in `art/wild_beasts.py`, drawn big and used for their cards too. A lane is 134 units wide, so a phone shows only you (`WorkScene.PlaceHunt`)
    and a full crew stands a little closer than that. `BaitSlot` puts the beast's name and its bait over the scene.
    Crafting: strip mode too, as close up, every recipe in one workshop (`art/craft_strip.py`, "farmstrip_workshop", opaque: it draws its own window view;
    `FarmStripSky.IndoorTints`). `art/craft_bench.py`: six kinds of bench work (`NodeDef.SceneVerb` from `ContentDb.CraftVerb`: `craft_wood`, `craft_jewel`,
    `craft_leather`, `craft_cloth`, `craft_clay`, `craft_glass`; the first three have tool tiers), 12-frame loops by the clock, as an action can take minutes.
    Per recipe, all made from the item's own sprite: `<recipe>_work` (the piece on the bench in 5 parts of the progress), `_find` (it hops into the crate) and
    `_creel` (the crate, 0-5 pieces). The title screen shows the same (`MenuScene`); `_idle`, `_hit` and `player_craft` are the fallback.
    Fletching: strip mode too, as close up, every recipe in one workshop (`art/fletch_strip.py`, "farmstrip_fletchery", lit as Crafting's). `art/fletch_bench.py`:
    two motions (`NodeDef.SceneVerb` from `ContentDb.FletchScenes`: `fletch_bow`, and `fletch_arrow`, whose knife has tool tiers) in 64 px frames, 24 over the
    progress, then impact and recovery (`WorkScene.Pose`). Per recipe, coloured by its wood, head and feathers: `<recipe>_work` (the piece and what the hands hold,
    frame for frame), `_creel` (the rack or barrel, 0-5) and `_find0` to `_find4` (the piece going to its place). The title screen shows the same; `_idle`, `_hit` and `player_fletch` are the fallback.
    Cooking: the same bench work (`WorkScene.IsCook`) in one kitchen (`art/cook_strip.py`, "farmstrip_kitchen", lit by `craft_strip.back` as another `Indoors` room).
    `art/cook_station.py`: five stations (`NodeDef.SceneVerb` from `ContentDb.CookVerb`: `cook_pan`, `cook_pot`, `cook_oven`, `cook_tea`, `cook_block`), all made from the items' sprites,
    drawn afresh small (`anim.item_drawn`; `FOOD` px on a station, `SERVED` on the table, less for what's in `SMALL`), and a tossed one stays under `VIEW`, where the strip cuts yours off.
    `<recipe>_work` is 36 frames: the food in 5 steps of the action, then the station empty just after a dish came off (`CookPart`), 6 frames of movement each. `_find`: the dish hopping onto
    the serving table (`_creel`, 0-5); a burnt one plays `cook_burnt` instead and isn't served. `_idle`, `_hit` and `player_cook` are the fallback.
    Construction: Smithing's way (`WorkScene.IsBuild`, in `IsCraft`), every recipe in one open-air yard (`art/build_strip.py` on `thief_strip.py`'s kit, a land per stage of the
    house behind it: "farmstrip_yard<k>", `Home.BuildStage`; the stages share all pictures but the house's own columns, `NEAR`). `art/build_bench.py`: six kinds of work
    (`NodeDef.SceneVerb` from `ContentDb.BuildVerb`: `build_saw`, `build_join`, `build_lay`, with tool tiers, and `build_mould`, `build_glass`, `build_paint`), 64 px frames, a 12-frame
    loop of the hands for each of 5 parts. Per recipe, from the item's own sprite: `_work` (one frame a part; clay, glass and paint 12), `_rest`, and `_find` and `_creel` (the pile, rack or
    hand cart, 0-5; left out for everyone when the lanes don't all fit with one, `BuildRoom`), or for a shack repair only `_burst`. `_idle`, `_hit` and `player_build` are the fallback.
    Inscription: Crafting's way (`WorkScene.IsCraft`), every recipe in one library (`art/scribe_strip.py`, "farmstrip_library", opaque; `FarmStripSky.LibraryTints`).
    `art/scribe_altar.py`: two kinds of work (`ContentDb.ScribeVerb`: `scribe_glyph`, `scribe_staff`; open hands, no tool tiers). Per recipe, from the
    item's own sprite: `<recipe>_work` (magic circle, altar and piece, 5 parts of 12 frames), `_spell` (the same frames over the scribe: quill, sparks, the glyphs used up),
    `_find` (it floats into the case) and `_creel` (the case, 0-5 pieces). All but the case and the scribe are untinted by the hour. `_idle`, `_hit`, `player_inscribe` and `bg_inscription` are the fallback.
    Devotion: strip mode too, as close up, at the patron god's shrine whatever is burned (`art/shrine_strip.py` on `thief_strip.py`'s kit, "farmstrip_shrine_<god>",
    "none" before there is one; `WorkScene.SyncShrine` follows a change). `art/rite_poses.py`: the worker (`player_pyre`, the censer in the tool's metal; `player_incense`),
    `<node>_job` (26 hand frames of 90 x 48 px, a row per go done, 0-5), and what `RiteFx.cs` lays over it for each worker: `<node>_fire` (by the clock, never tinted by
    the hour), `answer_<god>` (the flare in their colour, and the sign on the fifth), `offer_<item>` (the offering burned next, `Devotion.Offering`: held, then thrown) and
    `rite_light` (the fire's light, stronger after dark: `FarmStripSky.FireGlow`). A finished rite stands `RiteFx.Linger` seconds. `MenuScene` shows the same from
    `ProfileSummary.ActivityGod` and `ActivityOffering`. `player_pray` and the small clips are the fallback.
    Foraging: strip mode too, as close up, each plant its own place (`art/forage_strip.py`, "farmstrip_<plant>"). The plant (`art/forage_plants.py`) is a tall
    target like a tree: `<plant>_tall` (0-4 picked), `_sway<n>` at rest, `_shake<n>`, every 5th pick `_fell` (bare), `_stump`, `_grow`. `_find` is the pick
    flying from the fist into the basket on the worker's back (`_creel`, 0-5 of the real item, drawn behind them), `_weed` a weed thrown past it,
    `_burst` only leaves; these frames start 24 units left of the worker's (`WorkScene.TossAt`). The title screen shows the same (`MenuScene.Plant`); `_idle` and `_hit` are only a fallback.
    Farming's chores: `WorkScene`'s strip mode, the plot strip's look at the chore's own place (`art/farm_chores.py`, `FarmStripSky.ShowLand`
    "farmstrip_<node>"), close up (you at 3x, workers at 2x) each hired worker's swing on a plate (you have none). Each has its own motion (`art/chore_poses.py`; the node's `SceneVerb`: weed,
    sift, haul, sow, pluck, build; tilling keeps the hoe): clips done by hand have 24 wind-up frames spread over the progress, then impact and
    recovery (`WorkScene.Pose`); `<node>_work` is what they work, frame for frame, and `<node>_burst` what flies off (`_find`: a sift with a seed).
    Farming: while you do a chore, that; otherwise `FarmScene.cs` takes its place: the five plots of one tier (the one you last harvested in, else your best) at five fixed spots, growing through their
    `_grow` frames and swaying ripe in a glow with sparkles; an empty plot is its `_untilled` clip (dry, weedy soil), an unopened one
    staked-out long grass. A plate under each says PLANT, the time left, HARVEST, or the level or coins that open it. A harvest walks you
    over to swing the hoe, and farmhands stand at their own plots (on phones, behind them). You and the plots are at 3x, farmhands at 2x (phones: plots at 2x so five fit). The farm behind is `FarmStripSky.cs`
    (art `art/farm_strip.py`): sky, stars, sun, moon and drifting clouds from `Art/FarmStrip` on the day/night clock, the lit land
    cross-faded by `LivingLooks` ("farmstrip"; shown whatever the Living light backdrops setting is).
    Husbandry's barn chores: strip mode too, each its own place (`art/barn_strip.py`, "farmstrip_<chore>"). `art/barn_poses.py`: the worker's motion with what they
    hold (`player_<chore>_strip`, 64 px frames so a tool has room to swing) and `<chore>_job`, a job of five goes on one sheet (`WorkScene.JobFrame`: 40 frames a go,
    the first 24 with the hands, the rest by the clock with the go done), 90 x 48 px from 8 units into the worker's frame. `_burst` is a click's puff. The title screen
    shows the same (`MenuScene.job`); `_idle`, `_hit` and `player_tend` are the fallback.
    Arcana: strip mode, a place per well and a laboratory the alchemy recipes and philters share (`art/arcana_strip.py`, "farmstrip_<spell>"). `art/arcana_poses.py`: one casting motion
    for every spell (`player_cast_strip`, 48 px, the wand's tip in the tool's metal) and `<spell>_job`, a job of five casts in the barn chores' frames, 104 x 48 px from 2 units
    left of the worker's frame (`WorkScene.JobAt`, `JobWide`), the glyph and the light it gives drawn in. The hour's tint only half reaches it (`TargetTint`). A philter's (`distil`): the potion on the plinth, its glyphs circling. A well makes no
    item, so a worker's plate shows its glyph. `_idle`, `_hit` and `player_cast` are the fallback.
    Herblore: strip mode too, six places shared by the potions (`art/brew_strip.py` `BREWED`). `art/brew_poses.py`: `player_brew_strip` (one
    motion for all, 64 px frames), and per potion `_work` (cauldron and herbs), `_glow` and `_simmer` (brew, fire and what rises: never tinted by the
    hour), `_creel` (0-5 potions on `brew_rack`) and `_find0-4` (the new one flies to its place, `WorkScene.Shelve`). Hired workers have a rack only
    when every lane fits with one. `_idle`, `_hit` and `player_brew` are the fallback.
    Husbandry: while you do a barn chore, that; otherwise `PenScene.cs` takes its place: the pen whose tab is open
    (`PenField.Shown`), a paddock per slot on Farming's strip (`FarmStripSky.ShowLand` "farmstrip_pen_<pen>", `art/pen_strip.py`).
    An animal plays its own strip of moves (`Art/PenStrip/<animal>`, stand, walk, eat, sleep, sad: `MOVES` there and `ActFrom` here
    must match; `<animal>_dirt` is the mud on it, frame for frame). The title screen shows the one you tend in its pen (`MenuScene`). Tending shows you beside it with a Feed (grain from a pail),
    Play (feather wand) or Groom (brush) clip (`player_feed` / `_play` / `_groom`, anim.py `CARE_VERBS`). A click on a paddock tends
    its lowest need, speeds up the one you're tending or opens an empty slot's Choose popup.
    Sailing: strip mode too, each job its own place (`art/sail_strip.py` `SEAS`: a corner of the quay per dock chore, three decks, eight seas).
    What slides past under way (shore, its reflection, things afloat) is drawn as tiles that repeat every 640 px: whatever `far()` and `on()` place with
    `X(..., k=)` moves at k of the boat's speed ("slide" lines in the BackdropFx spec; `FarmStripSky.Sail`, `WorkScene.SailPast`; faster on a gust).
    `art/sail_poses.py` has the people and boats. A dock chore or crew job is a job of five goes (`<node>_job`, as the barn chores'), its worker's
    clip `<who>_<node>_sailor` in rows of 20 (`SceneKit.WorkerClip`; scrubbing, coiling and tarring have a set of hands per go, `WorkScene.PerGo`).
    A voyage has a boat (`Boat.cs`, sizes must match `sail_poses.py`): she rocks, her sails fill over the trip (`<node>_skiff`, `_ship`, 8 steps), a
    landed trip is a gust, a wave on the bow and `<node>_cargo` flying onto the load (`_hold`, 0-5). People are cut off at the rail and drawn over her.
    Skipper (`SceneVerb` "steer"): everyone in their own skiff (`steer_strip`). Captain ("ship"): one ship, you at the wheel (`ship_strip`), the hired
    sailors in order at `WorkScene.Stations` (hauling, stowing, swabbing, lookout), each landing their own trips; phones and the title screen get
    a shorter ship (`_shipsmall`). The First Mate takes your place (`foreman_steer_strip`, `foreman_ship_strip`). The small `_idle`, `_hit`,
    `bg_<node>`, `player_steer` and `player_sail` are the profile's and a fallback.
    Mining: `MineStrip.cs` is behind the crew, and on the title screen (`MenuScene`) (`Tools/ArtGen/art/mine_strip.py`, 960x72, close up as Woodcutting's in the work scene, the same at every hour): a still
    per rock (`MineStrip/<rockId>`, `_glow` breathing over it for ores that shine), the lanterns' flicker (`lamp`), what moves in
    every mine (`BackdropFx/minestrip`: lanterns, tunnels, drips, dust, the ore cart) and glints on the ore
    (`minestrip_<rockId>`; "roof": its ceiling on the title screen). You're at 3x, hired workers at 2x, a plate under each hired worker (you have none) with the ore, their swing and the seconds left (`SkillAction.MemberSecondsLeft`; a crowded phone: just the ore).
    Elsewhere (profile, title screen) each rock has its own wall `bg_<rockId>` showing its ore in the stone as it really sits (copper veins gone
    green, tin crystal clumps, rust-stained iron, coal beds, rough gem clumps; `Tools/ArtGen/art/mine_walls.py`, the rock
    sprites match in `art/rocks.py`). The fallen star's glows: `bgglow_rock_fallen_star` is its bright state, faded in
    and out over the dim backdrop (`WorkScene.PulseGlow`; any node can have a `bgglow_`).
    Woodcutting: each tree has its own strip `bg_<treeId>` for the profile (`Tools/ArtGen/art/tree_scenes.py`), and its own
    place behind the node list too (`TreeBackdrops/<treeId>` and its loop, `Tools/ArtGen/art/living_trees.py`), cross-faded in while you
    chop it like Fishing's water, at 45% with the cards' blurs still at 20% (`SkillPanel.PlaceOpacity`). The skill's own living forest
    (`living_forest.py`, on the same kit, `living_trees_kit.py`), Foraging's living tent (`living_tent.py`, on that kit
    too, its props in `living_tent_props.py`), Mining's living cavern (`living_cavern.py`, the same kit), Construction's house
    (`living_construction.py`), Crafting's workshop (`living_crafting.py`), Farming's farm (`living_farm.py`), Husbandry's barn (`living_barn.py`), Cooking's pantry (`living_pantry.py`), Inscription's library (`living_inscription.py`), Fletching's workshop (`living_workshop.py`), Herblore's cellar (`living_herblore.py`), Thieving's alley (`living_alley.py`) and Devotion's temple (`living_devotion.py`) show as strong (`SkillPanel.LivingStrength`), as do the places of Thieving's jobs and, in living light, Fishing's waters (`living_spots.py`; `SkillPanel.BrightPlaces`; the skills
    whose loops follow the hour take it as `LivingLooks.Strength`, so two looks cross-fading never show stronger than one).
    Arcana's sanctum (`living_arcana.py`, on the trees' kit, always night) shows as strong too.
    Foraging: each plant has its own place behind the node list the same way, at the same 45% (`ForageBackdrops/<nodeId>` and its
    loop, `Tools/ArtGen/art/living_forage.py`, on the trees' kit): fields, lanes and a farmyard early on (`living_forage_fields.py`),
    old woods, a sea cliff, a marsh and night glades later (`living_forage_deep.py`), the robes' fibres (`living_forage_fibres.py`; their strips and plants `forage_fibres.py`), what grows in them in `living_forage_kit.py`.
    Hunter: each land the same way (`HuntBackdrops/<land>`, `SkillPanel.SceneFile`), borrowing places the game has: a field, a cliff and a marsh of Foraging's, the forest
    road and Frostreach of Combat's (`Tools/ArtGen/art/hunt_backdrops.py`); its loops play those places' own sheets.
    Foraging's small bar (`bg_<nodeId>`, `forage_bars.py`, day and night from `DayLight.Plants`) is the profile's; the work scene has its own.
    Quest steps: one that happens somewhere of its own has a place too, in any skill, at the same 45% (`QuestBackdrops/<nodeId>`, with living
    light off, and its loop `<skill>_living_<nodeId>`; `Tools/ArtGen/art/living_quests.py`, scenes in `living_quest_marsh.py`, `living_quest_hen.py`
    and `living_quest_star.py`; `SkillPanel.QuestScenes`). One without a row there keeps the skill's room. Mining's page fades to
    places only for these, so its still scene's cart and twinkles are in a box that hides with it (`SkillPanel.StillFxOn`).
  - Day and night (`DayNight.cs`, looks and clock in `DayLight.cs`; woodcutting, foraging, fishing and sailing; not mining, which is underground): the backdrop's drawn
    colours are swapped per time of day and split into sky and land layers, with the sun, moon and stars between them,
    the sun's or moon's path on water, and fireflies in front; the sprites on stage take its tint. Clock from
    `Settings.DayNight` (device clock, a 24-minute game day, or off). Needs readable `Anim/bg_*` (PixelArtImporter).
    Another skill needs a `DayLight.Spec`: its sky band colours, then its land colours with four looks each, or its
    water colours (graded). A node's own backdrop can have one too (each tree: `DayLight.Trees`, sky bands and moon, the
    land graded, `DayLift` brightening a dark-drawn one by day); `WorkScene` keeps one `DayNight` per backdrop shown.
    Sailing's bars (`DayLight.Seas`: the harbour and each voyage's `bg_<node>`) are drawn in daylight colours, so they
    grade by `LandGrade`/`WaterGrade` (as drawn by day) instead; `anim.py` `check_sea_daylight` fails the build if a
    bar's sky drifts from its spec.
  - Window light (`WindowLight.cs`; Inscription, Cooking, Husbandry, Crafting): an indoor scene where only the windows follow the time of day (their
    sky, the sun or moon arcing across them, and the light rays they cast, swinging with it; `Tools/ArtGen/art/library.py`; Cooking's pantry has one round window and one ray, `art/pantry.py`).
    Husbandry's barn (`art/barn.py`) and Crafting's workshop change all over (the barn: the yard through the door, the
    shafts, the lanterns, the barn's light; the workshop darkens at night), so they are in `LIGHT_ONLY`
    (`art/backdrops.py`): the still keeps only what never changes and the barn's both leave out the pens' loops, so no
    pixel is drawn twice under the backdrop's opacity.
    Crafting's workshop (`art/workshop.py`) has one shaft per pane, fading out as the sun or moon sinks behind the
    sill, and lamps that glow brighter at night; its backdrop only, no bar.
    A new one: add its scene to `WINDOW_LIGHT` (`art/backdrops.py`) and its bar to `BAR_LIGHT` (anim.py).
    Drawn whole every half hour: `Anim/bglight_<skill>_<00..47>` (`WorkScene.TickWindowLight` puts the hour's frame on
    the tiles and fades the next in on the glow tiles) and `Art/BackdropLight/<skill>_<00..47>` (the skill backdrop's
    frames cut down to the pixels that change, two layers over it: `SkillPanel.LightWindows`; the card blurs keep the
    noon look). Off: noon.
    The node list's scene for Fishing (underwater) and Woodcutting (the tree's forest) is tinted and lit from above
    too (`SkillPanel.LightWater`); a tree's own place has its own light, so it takes half; a water takes all of it (`SkillPanel.PlaceTintShare`).
  - Foraging (`art/forage_pose.py`): the forager kneels in front of the plant (`WorkerInFront`) with a basket on their
    back, reaches in, cuts and tosses over the shoulder. The fist and the basket are drawn empty: what's picked is in the
    plant's own clips (above).
  - Pet and proficiency (`WorkScene.SyncPet` / `ShowMilestone`): once the skill's pet is found it sits left of the player
    (its `Pets/` sprite at 2x, flipped to face the work, `.scene-pet`), hops when the player lands an action or clicks,
    and now and then on its own; hover it for its card. Reaching a proficiency milestone
    shows a banner across the top of the scene (`.scene-banner`, banner kit: framed icon, "◆ HEADING ◆", the name on a
    small plank, a proficiency step's gain under it; mockups/scene-banner). Not during offline catch-up. When
    the scene isn't on screen the milestone is a toast instead (`GameScreen.OnProficiencyLevelUp`), never both. Pets and
    achievements don't: `RareFindFx` (or a toast) and `AchievementFx`'s plaque already announce them.
  - Tool heads show the best tool tier bought (Cartography: the worn spyglass, `SkillBoosts.ToolMaterial`). Clips: `<who>_<verb>[_<metal>]`, `<who>_<verb>_idle`,
    `<node>_idle/hit` (+ `deplete/empty/respawn` for trees and rocks, `alert` for NPCs), `bg_<skill>`.
- Combat scene (`CombatScene.cs`): the fight at the top of the Combat panel, styled like a work scene. The area's
  backdrop (`Anim/bg_area_<area>`, anim.py `AREA_BACKGROUNDS`) with you on the left and the monster on the right,
  both at 2x, so big monsters have room; with Living light backdrops on, `CombatLight.cs` plays the area's 576x72 loop at 2x in its place
  (`BackdropFx/combat_bar_<area>`) and tints both fighters by the light where they stand (the spec's `light` lines). Behind
  the page's list, `CombatBackdrop.cs` shows the area picked on the route, cross-fading (`BackdropFx/combat_living_<area>`,
  `_portrait`, `living_areas.py`, at 45%; setting off: the stills in `Art/CombatBackdrops`, which the Gear window, the wiki and Statistics show too). The enemy's nameplate (top right) carries its HP and swing bars and state tags; yours
  (top left, `CombatPanel.BuildYouPlate`) has your HP with the eat line, swing, then your food and an Eat button. Under the scene, the loadout bar's cells open the rotation, style,
  food and gear popups. The pack button at the scene's bottom left slides the bar in and out (`CombatPanel.Drawer`: a box that comes out
  from under the one above it, moved by `FoldMotion`; the monsters' box is one too). A hidden bar is out again after a reload, like a list hidden by the eye. Each side winds up with its swing bar, and on each
  `Game.CombatHit` you lunge with a sword swing (Melee), loose an arrow (Archery) or cast a spell orb from your staff
  (Sorcery); the monster lunges and strikes on its own swing. The splat, the target's hit clip and knockback land when
  the blow arrives. A kill plays the death clip and pops the drops; the monster fades back in as it respawns. Click
  the scene to attack sooner.
  - You wear your real gear: `Fighter` (Scenes/, also the Gear window) stacks layers in one frame (`Tools/ArtGen/art/worn/looks.py`,
    anim.py `fighter_layers`): the cape, `player_fight_body[_<covered>]` (the outfit left out where a worn helmet, body or legs
    hides it: `h`, `b`, `l`, in that order, anim.py `COVERS`), the worn legs, boots, body, head, shield and weapon
    (`gear_<item>`), and your hands on top: `glove_<item>` of the worn gloves, else of the worn body, else
    `player_fight_<style>_arm`. A set's body has bare hands and its legs plain shoes; its own gloves and boots cover them (`BOOTS` and `GLOVES` in each style's module; robes' boots
    go under the hem, `tucked`). A skilling outfit is one layer. Two frame layouts: body (5: idle 0-1, hurt 2-4; attacking shows 0)
    and arm (12: attack 0-6, same meaning as the work verbs; idle 7-8; hurt 9-11; a `glove_` strip has it once per style). Body and
    arm are player art (recoloured and dressed in your outfit's parts by `PlayerLook`); gear keeps its own colours but for the skin showing in
    it. Jewellery, ammo and pocket items aren't drawn. The art is a module per kind in `art/worn/` (pixel rows on a 48 px frame),
    and its item icons are drawn apart (`art/item_icons/`), each with the shape the piece has on you.
    `python3 Tools/ArtGen/anim.py fights` builds only these strips (4 s; then `anim.py parts`, 25 s, if your own body or hands changed); `anim.py gear` writes a sheet of sample kits.
  - Monsters (`Beast`, Scenes/; `Tools/ArtGen/art/beasts/`): each is a drawing posed by its joints (solid parts lit per pixel, `clay.py`), so
    its clips are real moves: `<id>_idle` (8 frames), `_attack` (7), `_hit` (3), `_death` (7). Each clip is cut to its own size;
    `Anim/monsters.txt` says where it sits from the point between the feet. Big ones stand clear of the nameplate, and a blow that reaches
    further (the drake's fire, the Hollow Star's beam) is struck from further off (`CombatScene.MonsterX`, `itsReach`). The icon `Monsters/<id>`
    is a portrait of the same drawing; `Beast.Standing` gives its whole body (Statistics). `python3 Tools/ArtGen/anim.py combat` writes a
    sheet of them all.
- Hover cards (`HoverCard.cs`): hover any item, node, monster or pet for a card with its icon, name, a summary and
  the short wiki page (`Wiki.Tip`). One-line hints ("Coins: click to open the shop", why a Buy button is off) use
  the same card through `HoverCard.Hint`; Unity's own `tooltip` only shows in the editor, so it isn't used.
  Holding the mouse still on anything with a hover card (0.6 s), or a finger on a pinned touch card, opens its wiki page; a small bar fills while
  held and the release is swallowed at the root so the press doesn't also act. Drags (moving 8 px, bank tile lift) cancel it.
  - Items (icons and names everywhere): sell price, healing, owned, locked/food, top 3 sources and uses.
  - Nodes (skill cards, work-scene targets, queue, top-bar action icon): skill, level needed, your action time, XP, proficiency, needs and
    gives; thieving NPCs add success chance and what happens when caught.
  - Monsters (combat list, the fight, queue, completion log): stats, your kills, top drops.
  - Pets (pets panel, completion log, welcome-back): skill, bonus, drop rate, when found. Unfound pets and
    unkilled monsters in the completion log show no card (no spoilers).
  - Wiki links get one too. It appears after 0.25 s, follows the pointer, flips to stay on screen, hides on click
    and comes back 0.75 s after you stop clicking.
- Art: 32x32 pixel sprites shown at 32/64/96 px (`Art.cs`). Node sprites wobble on every action and click;
  fighters shake when hit. Anything without a sprite falls back to coloured initials.

## Art
- All sprites are drawn by `Tools/ArtGen/artgen.py` (draw functions in `art/`, one module per kind of subject) from shapes (no hand-made files), so they can be edited and remade.
  The slow scenes are drawn side by side on every core (`art/jobs.py`): list a new whole-scene loop in `backdrops.py` `_loops()`.
  `python3 Tools/ArtGen/artgen.py build` (Pillow and numpy) writes every `SUBJECTS` sprite to `Assets/Resources/Art/<folder>/<id>.png` (Items, Nodes, Monsters, Characters, Skills, Pets, Upgrades, Gods, Talents, Abilities, Quests, Ui)
  and a contact sheet to `Tools/ArtGen/out/`. It also writes the Background cosmetics (`art/backgrounds.py`: `Art/Backgrounds/<id>.png`, its preview in `Thumbs/`,
  its loop in `Art/BackdropFx/cosmetic_<id>`; scenes in `background_scenes.py`) and `out/backgrounds_sheet.png`, and the cursor sprites (`Art/Cursors`, `out/cursors_sheet.png`).
  The achievements page's banners and trophy shields are `art/achievement_hall.py` (`Ui/banner_*`, `Ui/trophy_*`, shown at 2x; cloths grey, tinted in USS or C#).
  Skill backdrops (`Art/Backdrops/<skill id>.png`, `BACKDROPS` in `art/backdrops.py`; scenes in `backdrop_gathering.py`,
  `backdrop_workshops.py`, `living_backdrops.py` (Settings → Graphics → Living light: Woodcutting's forest (`living_forest.py`), Foraging's tent (`living_tent.py`, `living_tent_props.py`), Fishing's open water and each spot's water (`living_spots.py`, drawn in `living_fishing_waters.py` and `living_fishing_deep.py` with `living_fishing_kit.py`, on the trees' kit; the spots' are played on the scene layer in place of their stills by `SkillPanel.LivingSpots`, as each tree's forest is, `living_trees.py`, and each Foraging plant's place, `living_forage.py`), Mining's cavern (`living_cavern.py`), Fletching's workshop (`living_workshop.py`, on the trees' kit), Arcana's sanctum (`living_arcana.py`), Sailing's harbour and seas (`living_sailing.py`, a loop per scene and look, `sailing_living_<scene>_<look>`, played by `SailingBackdrop` under its vessel and pier; portrait `sailing_<scene>_living_<look>_portrait` via `LivingLooks`), Devotion's temple (`living_devotion.py` on Crafting's canvas, its stone and cloth in `living_devotion_kit.py`, the gods' skies, statues, things and props in `living_devotion_skies.py`, `_statues.py`, `_things.py` and `_props.py`; a loop per patron, `devotion_living_<god>` or `_none`, swapped when you change patron), Construction's building site (`living_construction.py` on the trees' kit, its house in `living_construction_house.py`, a loop per stage of the build, `construction_living_s<k>`, picked by level (`Home.BuildStage`) and rebuilt when you reach the next one, `SkillPanel.LivingVariantNow`), the combat areas (the fight's backdrop, `combat_bar_<area>`: `living_combat.py`, places in `living_combat_scenes.py`; the scene behind the Combat page, `combat_living_<area>`: `living_areas.py`, places in `living_areas_lands.py`, `living_areas_wilds.py` and `living_areas_realms.py` with `living_areas_kit.py`, on Thieving's kit), Smithing's lava works (`living_smithing.py`, 864 wide like the still, cut into two 432 px loops; `AlignLavaShaft` slides it too), Herblore's cellar (`living_herblore.py` on the trees' kit, with a brewing loop, `herblore_living_brew`, that `SkillPanel.Living` fades in over the idle one while you brew) Questing's guild hall (`living_questing.py`, its furniture in `living_questing_props.py`, on Crafting's canvas; `questing_living`, played behind the quest list by `QuestsPanel.Living` at 45%, `.quest-backdrop`; the page has no still scene), the Reaper's Hall and the Trading Post (`living_crypt.py`, `reaperhall_living`, on the pantry's kit: his shop, the page's room at full strength, put where the page wants it by `PageScene.Hang`; and `living_market.py`, `trading_living_<look>`, on the kit `living_pages.py`, behind its page at 60%, with its merchant's booth in `living_booth.py`; no still scene for either) and Thieving's alley (`living_alley.py`, on the trees' kit; `living_thieving.py` has a place per job, drawn in `living_thieving_streets.py` and `living_thieving_halls.py` with `living_thieving_kit.py` and played like the spots' water; Thieving has no still job scenes, `SkillPanel.LivingNodeScenes`) as
  whole-scene 48-frame loops, `<skill id>_living.txt` and `_living_portrait.txt`, blurs in `Art/LivingBackdrops`;
  `SkillPanel.Living.cs` builds them the first time a page shows with the setting on (off, the default, loads none of
  their textures) and plays them on their own layer over the per-node scenes, clears the still while it's on and
  tints them by the hour with `BackdropFx.Tint`; a skill without node scenes (Fletching) hides its still and the still's fx instead; Mining's living spec carries the cart, after the loop so it rolls in front), `living_looks.py` (the same setting for Farming (`living_farm.py`, wide and tall, on the trees' kit, its pieces in `living_farm_parts.py`), Husbandry (`living_barn.py`, wide and tall, on the trees' kit, its animals in `living_barn_animals.py`), Cooking (`living_pantry.py`, wide and tall; what's on the shelves in `living_pantry_goods.py`, its canvas and light in `living_pantry_kit.py`), Crafting (`living_crafting.py`, wide and tall; its props in `living_crafting_props.py`, on a canvas, `living_crafting_kit.py`, whose pixels know which way they face and how far they stand out, so lamps throw moving shadows; `CraftingCat`'s layer is over the loop) and Inscription (`living_inscription.py`, library.py's library on Crafting's canvas, wide and tall; its pieces in `living_inscription_props.py`, the valley outside its windows in `living_inscription_view.py`): the scene redrawn from its own art, unlit, and lit
  per pixel at each look, `<skill id>_living_<night|dawn|day|dusk>`, cross-faded by the hour by `Scenes/LivingLooks.cs` on
  one clock; Husbandry's swallow in `husbandry_living_extra`, its cat a `RoomCat` (below); the still scene, its fx and the farm's layers hide; portrait
  has its own upright set, `living_tall.py`, `<skill id>_living_<look>_portrait`, played by a second `LivingLooks` on the tall backdrop),
  `backdrop_styles.py` (Melee, Ranged, Magic and Hitpoints: abstract loops, not places, drawn with only basic arithmetic so the art check matches on any CPU: the
  whole scene is one 48-frame `loop` over an empty still, so no pixel is drawn twice; portrait has its own tall loop,
  `<skill id>_portrait.txt`, that SkillPanel plays on the tall backdrop; needs numpy), `backdrop_lava.py` (Smithing: the lava works under the forge, its bucket lift
  rising off the top edge; twice as wide, `SkillPanel.AlignLavaShaft` slides it (and the cards' blurs) so the shaft sits
  under the first lane's furnace from `WorkScene.TargetWorldX`; its living loop, `living_smithing.py` on the trees' kit, shows at 45%), one per gathering, processing and combat-style skill, and Hitpoints) are the
  scene SkillPanel shows behind the node list; its cards go see-through (`.themed` in `skills.uss`). A scene can have
  ambient animations (`BackdropFx`: the mine's twinkling ore and passing cart, the library's flying books;
  Smithing's rising embers (`embers`: sparks BackdropFx moves itself), flowing river, pouring lava falls, turning wheel
  and climbing buckets; Husbandry's animals, one loop per pen, with walkers (`walker`/`step`: a sprite BackdropFx moves
  round a path, the barn cat and a swallow) and a `daytint` that tints loops and walkers by the hour: `loop` grids (`Clip.LoadGrid`, kept
  within Unity's 2048 px import size; loaded when they first play and unloaded once hidden a while by `Scenes/LoopSheets.cs`, since they are 5-14 MB each: play a big sheet through it (`ILoopPlayer`), never straight from `Clip.LoadGrid`) cut from the scene drawn frame by frame, all on one clock. Each loop holds only
  the pixels that move (where boxes overlap, the one drawn last) and the still has those pixels cut out: the backdrop's
  opacity applies to every layer, so a pixel drawn twice would show a ghost,
  placed with the shaft's slide): strips and `<skill id>.txt` (where they
  play, in scene pixels) in `Art/BackdropFx`, from `art/backdrop_fx.py` with the sites the scene's draw function records
  in `FX`. Fishing's backdrop is empty water while you aren't fishing (`Art/Underwater/empty`), and swaps while you fish a spot: the water under it (`Art/Underwater/<node id>` or
  `<its Group, lower case>`, blurred copy in `Art/UnderwaterBlur`, from `art/underwater.py` `SCENES`) with the spot's
  raw fish swimming about in it (`Scenes/UnderwaterFish`); a change of water cross-fades (`SkillPanel.RefreshUnderwater`).
  A tap on the water (not a card) lets out bubbles (`Scenes/TapBubbles`, wired in `SkillPanel.Bubbles`; `Art/Bubbles` from
  `art/underwater.py`), on their own layer between the scene and the node list.
  Sailing's backdrop is built from layers (`Scenes/SailingBackdrop`, inside the backdrop element; `Art/Voyage` from
  `art/voyage.py`): the harbour and each voyage's own place (`art/sail_places.py`, drawn unlit; `art/sail_light.py` lights them
  per pixel over water that mirrors them; `art/living_sailing.py` makes the loops), as a loop per look or, with living light
  off, its still (`sea_<scene>_<look>`, under the scrolled `crests`), the sky left see-through so the game's sky, drifting
  clouds (`cloud_<n>`, `cloud_rim_<n>` its lit top, `cloud_storm_<n>`; `clouds.txt`: colours, places, speeds) and DayNight's
  sun and moon move on behind the land, their `glitter_<f>` path on the water. The dome at The Firmament is solid.
  Over it: the vessel (`art/sail_vessels.py`; `vessel_<kind>_<look>`, a sheet lit per look, a row per sail state), her
  reflection (`mirror_`), `wake_<kind>` and lantern glow (`lights_<kind>`), the pier (`pier_<look>`, its `pier_lamp`s
  flickering, the `cat_<n>`), the lighthouse's `beam` after dark and `gull_<n>` by day. The storm and the dome have their own
  light (`SailingBackdrop.OwnLight`): no sun or moon, the ship drawn in it, lamps always lit.
  Each look's light comes from where `DayLight.OrbAt` has the sun or moon then (`LOOKS` in `sail_light.py`).
  Starting a voyage plays the departure (cast off, unfurl, pull away), then the harbour slides out as the sea slides in;
  another voyage or stopping fades the vessel out and in at its new place. Each node's vessel and scene:
  `SailingBackdrop.Voyages`. The cards' blurs follow it (`BackdropBlur/sailing`, `sailing_<scene>`, scenery only, tinted).
  Portrait: `SkillPanel.ShowSailingTall` fades in the voyage's upright loop, vessel and all (at `LivingLooks.Strength`, by `Mix`, so
  the cover stays even).
  Farming's backdrop is a living farm built from layers the same way (`Scenes/FarmBackdrop`; `Art/Farm` from
  `art/farm_backdrop.py`, `farm.txt` saying where each sits and the clouds' and smoke's colours per look): the sky at
  the four looks blended for the hour, the land tinted, DayNight's sun and moon behind drifting clouds (`cloud_<n>_hi/body/shade`).
  Looping frames: the windmill's `sail_<nn>`, `wheat_<nn>` (gusts), `scarecrow_<nn>`, `vane_<n>`. By day hens, a flock
  (`birds_<n>`), now and then a crow that lands on the scarecrow's shoulder (`crow_*`) and a cow that walks in, grazes by the
  fence and leaves (`cow_*`); chimney smoke (`puff`); dawn mist (`mist_<n>`); after dark `windows`, the flickering `lantern`,
  the `owl`, `firefly` sprites and a falling star (`shooting`). The cards' blur (`BackdropBlur/farming`) is the farm by day
  without the hens, tinted for the hour. Both layered scenes (Sailing, Farming) set their backdrop to full opacity and end
  with a `.backdrop-veil` (80% of `--bg`): UI Toolkit fades each child by its parent's opacity on its own, so layers at
  the backdrop's 0.2 would show through each other and wash the scene out. Farming's shows brighter (`.farm-backdrop`
  on the node area: a lighter veil and stronger card blurs, which `SkillPanel.TintBlurs` tints by the hour over the living farm too).
  Crafting's backdrop is a workshop with window light (above) and a cat (`Scenes/CraftingCat`, a `RoomCat`; the room from
  `art/workshop.py`, its props traced from the approved mockup into `art/workshop_props.py`). The cat's clips are one grid,
  `Art/Workshop/cat` with its list `cat.txt`, from a small rig in `art/workshop_cat.py` (hip, chest, head, paws, tail:
  poses blend, so every move has in-betweens); `craft_strip.py` bakes the same cat into the work scene. `Scenes/RoomCat` plays
  any backdrop's cat on its own layer over the backdrop and the living loop: its shape in the page's colour (`cat_solid`) under
  the cat at 30% (55% over the brighter living workshop, `RoomCat.Bright`), so the room doesn't show through it. Each cat class is its round, a list of steps: `CraftingCat`'s (nap by the
  barrel with z's, stretch, sniff the bench leg and the rug, the bench, the window sill to look out and nap, and back) and
  `BarnCat`'s in Husbandry's living barn (doze on the loft, over the door's shelf to its bowl, and back; `Art/Barn`, drawn on the
  same rig by `art/living_barn_cat.py`, at 50%), tinted for the hour.
  Devotion's backdrop is one temple (`art/backdrop_devotion.py`): bare with a blank statue when you have no patron
  (`Backdrops/devotion`), dressed for your patron god otherwise (`Backdrops/devotion_<god id>`, `Devotion.BackdropId`);
  `SkillPanel.RefreshPatronBackdrop` cross-fades the scene and the card blurs to the new god's when the patron changes
  (the same two-layer fade as Fishing's water: `FadeTo`, `StepFade`). Over each layer the patron's statue, lit up on its
  own (`Art/BackdropGlow/devotion_<god id>`, `statue_glow` in `backdrop_devotion.py`), breathes in and out
  (`SkillPanel.PulseStatue`); the bare temple's blank statue doesn't glow.
  Portrait: the wide scenes would crop to a narrow zoomed sliver, so each skill also has a simple tall scene
  (`Art/BackdropsPortrait/<skill id>` + `Art/BackdropPortraitBlur`, 144x256, `art/backdrop_portrait.py`). `SkillPanel`
  adds it as `.node-backdrop-tall` (and a `.node-blur-tall` per card); in portrait the USS hides the wide layers
  (kept laid out, so blurs keep their rectangle) with their fx, fish, glows and node scenes, and shows the tall ones.
  Only the shown side animates (`SkillPanel.WideShown` / `TallShown`): in portrait the wide fx, farm, sailing, crafting
  cat, fish, window light and wide living loop stop; in landscape the tall loops do.
- File name = content id. Gathering nodes have their own sprite; recipes use their output item's sprite.
- `Tools/ArtGen/anim.py` makes the animation strips (`Art/Anim/<clip>.png`, square frames side by side, played by
  `AnimSprite`). `python3 Tools/ArtGen/anim.py preview` writes `chop_preview.gif` from the same frames;
  `anim.py scenes` writes `scenes_preview.png` (every skill's scene, wind-up and impact).
- `Assets/Scripts/Editor/PixelArtImporter.cs` imports `Resources/Art` with point filter and no compression. One exception:
  on Android and iOS the dimmed whole-scene loops (`BackdropFx/living_*` and `style_*`, shown at 20-45%) are ASTC 4x4, a quarter
  of the memory. Loops shown brighter (`living_combat_bar_*`, `living_daily_*`, `living_bank_*`, `living_shop_*` and `living_reaperhall_*` at full strength, `living_trading_*` at 60%) stay exact: add any new one to `DimmedLoop`.
- The core tests fail if any content is missing a sprite, scene clip or sound (`CONTENT_RULES.md`).

- Construction's art is `Tools/ArtGen/art/construction.py`: furniture as it stands in the house (`Art/Home/piece_<item>.png`: side-on, sized by
  width; a rug from above), apart from its icons (`item_icons/furniture.py`; ribbons: `item_icons/ribbons.py`), the Home rooms `Art/Home/room_<id>.png` (272x208, made by `rooms()`; the shack's stages
  `room_shack_0..3` by `room_shack`), the house and its hill (`house.py`), the repair sprites (`REPAIRS`, `Art/Nodes`) and `Skills/home`.

## Adding things
**New content must follow [`CONTENT_RULES.md`](CONTENT_RULES.md)**: the checklist for each kind (item, skill,
node, monster, pet, upgrade, achievement) so it works in every system. The core tests enforce it.
- **Item / node / monster**: add it in `ContentDb`.
- **Dungeon**: `ContentDb.DungeonsContent` (a place on the map, fights, a boss, two chests); art rules in `CONTENT_RULES.md` "Dungeon".
- **New skill**: `ContentDb.Skill(...)` with its colour, scene verb, caption phrase and sound, plus nodes, a pet and
  shop upgrades. Gathering and processing skills need no new code.
- **Shop upgrade**: add an `UpgradeDef` in `ContentDb.Upgrades` (a 6th worker is one more row in the worker list).
  Their icons are all in `Tools/ArtGen/art/shop_goods.py`: a tool's are `Upgrades/<upgradeId>`; worker icons are `Upgrades/worker<N>`; the rest share
  one icon per line (`UpgradeDef.SharedArt`: thrift, surplus, treatise, drill, abundance, foreman, knowhow). Scene workers are `LOOKS` in `anim.py` and `SceneKit.HelperLooks`.
- **New pet**: `ContentDb.Pet(...)` (one per skill) plus a sprite in `Tools/ArtGen/art/pets.py` (`Pets/pet_<skill>`).
- **Cosmetic**: `ContentDb.Cosmetic(...)` (cost 0 + not default = unlock-only), then its rules in
  USS: a frame needs `.frame_x .card, .frame-swatch.frame_x` (`base.uss`); backgrounds and moving `.fx-<id>` colours go in `cosmetics.uss`. (Colour themes aren't cosmetics any more: see Colour scheme.)
  See [`CONTENT_RULES.md`](CONTENT_RULES.md).
- **Cosmetic slot** (e.g. fonts, cursor): add to `CosmeticSlot`, give it one default in `ContentDb`
  (validation requires it), style its classes, and add a preview case in `AppearancePanel.Preview` (and a preview
  selector in the `UssColours` test). If it can move, scan its elements in `CosmeticFx.Tick`.
- **New stat**: add a key builder to `Stat` and call `State.Stats.Add` where it happens. Show it in `StatisticsPanel.Pages.cs`: one `Row` on the page it belongs to.
- **Save field**: add it to `GameState` and `SaveSerializer`. If old saves need converting, bump `CurrentVersion`
  and add a migration.
- **Art for new content**: add a subject to `SUBJECTS` in `Tools/ArtGen/art/subjects.py` (id → folder + draw function) and run `build`. Item and gear icons have one look (`CONTENT_RULES.md` "Item and gear icons"), drawn with `art/plain.py`: a module per kind of item in `art/item_icons/`.

## Check changes
```bash
Tools/CompileCheck/check.sh   # size check (Tools/SizeCheck), then compile Core + Game + Editor (Unity stubs), warnings = errors
Tools/CoreTests/run.sh        # core tests, one PASS/FAIL line
```
