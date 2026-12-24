# Lemrov

Unity 6 (`6000.6.7f1`) idle game. Read `README.md` first (layout, how systems fit, how to add things).
`DESIGN.md` is the game design in plain words: when a change alters what the player sees or the numbers it lists,
update it in the same commit.

## Rules
- Game rules go in `Assets/Scripts/Core/` (plain C#, namespace `Lemrov`, **no UnityEngine**). The Unity layer
  (`Assets/Scripts/Game/`) only displays state and forwards input.
- Time only moves through `Game.Tick(dt)`, so offline progress uses the same code path. Never put game rules in `Update`.
- Visual code must ignore `Game` events while `Game.IsSimulating` is true (offline catch-up).
- Save format changes: update `SaveSerializer`. If old saves need converting, bump `CurrentVersion` and add a migration
  (`SaveSerializer.Migrations.cs`).
- Code must compile with `mcs`, which supports C# 7 at most: no records, switch expressions or pattern variables.
- Size: a file over 3000 lines or a method over 300 fails `check.sh` (`Tools/SizeCheck`). Split one that is within 100
  lines of its limit (the check warns) before adding a feature to it, not after. Never add to `allow.txt`.
- Player-typed text (profile and bank tab names) goes through `Format.PlayerText` wherever it is stored or loaded, so
  labels never read it as rich-text tags.
- Every commit that changes the game adds a line to `CHANGELOG.md` under today's date (newest first; plain words,
  what the player or owner would notice). Mockup-only commits don't.
- When the owner makes a decision (picks an option, approves/rejects a mockup, sets a rule or direction), add an entry
  to `DECISIONS.md` with the decision and their reasoning, in the same commit as the work it affects.
- Before committing, run `Tools/CompileCheck/check.sh` and `Tools/CoreTests/run.sh`. Add tests for new Core behaviour
  in the matching `Tools/CoreTests/Tests.<Area>.cs` and register them in `Main` (`Tests.cs`).
- If Mono is missing: `apt-get update && apt-get install -y mono-mcs mono-runtime`.
- If Game code uses a Unity API the stubs lack, add it to `Tools/CompileCheck/UnityStubs.cs`.
- UI look: the "banner" house style (README "UI style"; reference: the profile screen and the Welcome back report).
  Build cards, portraits, names, tags, the main action, kickers, rules and section titles with `Kit/Banner.cs`
  (square corners, gold edges, wooden planks, gold ribbons, ◆ diamonds), not one-off styles. When you touch a screen
  that still has the old rounded look, move it to the kit. Mock a new look up and show the owner screenshots first.
- Two kinds of UI (README "Player-facing and character-facing UI"). Decide which each box is before styling it: **player-facing**
  (only the person playing sees it: menus, settings, numbers, routes) is a solid dark card like Combat's "Route from town";
  **character-facing** (your character could see or touch it: the daily task board, a shop's shelves, a quest's paper) is
  drawn as that object. Never dress a menu up as an object, or show an object as a plain card.
- UI: UI Toolkit built in C# (`Game/UI/`), styles in `Assets/Resources/UI/Styles/*.uss` (a new file goes in
  `Styles/order.txt`; never `@import`). Set text with `Ui.SetText` (change-only), state with `EnableInClassList`, and put the look in USS,
  not C#. Portrait rules go under `.portrait`.
  Scrolling lists use `Carousel`, not `ScrollView` (no scrollbars).
  Close/cancel buttons use `Ui.CloseBtn`; other icon-only buttons `Ui.IconBtn` (art from `Art/Ui`), icon + text
  `Ui.IconTextBtn`: the default font has no ✕ (or other symbol glyphs, ▲ › ...), so draw icons as art.
  Button variants: `btn-primary` = the ready main action (swap to `btn-secondary` + disabled when it can't be done
  yet, never a faded gold); `btn-danger` = sells or destroys; `btn-ghost` = helpers (Max, Reset, Cancel, steppers);
  plain = everything else. `btn-small` on cards and rows. The same label gets the same variant everywhere.
  Pick-one-of-N: `.tab` (views), `.seg` (compact toggle), `.chip` (filters); all share one selected look via the
  `selected` class. Dialogs: `Window` or `Popup` (same head as panels, `Banner.Head`: "◆ TITLE ◆" plank + close at the right; no "Close" text button).
  Headings: `h1` (panel/dialog), `h2` (row/card title), `Ui.FancyHeader` (card section), `.section-title` (list section).
  Radii: 2/4/6/8/10/12 or a pill (half the height). Font sizes: 9-16, 18, 20, 22, 26, then display sizes.
  Click handlers on non-Button elements go through `Ui.OnClick` (marks them `clickable` for the hover sound).
  Menu sounds go through `UiSound` (one per press; README "Menu sounds"), never `AudioManager.Sfx("open")` and the like.
  Hover text uses `HoverCard.Hint(element, text)`, never `element.tooltip` (Unity only shows that in the editor).
  Cards for timed actions show time/xp with `ActionTimer` (fills with progress) and the level requirement with
  `Ui.LevelBadge` in the art: don't write a plain "1.9s · 7 xp · Lv 1" line.
- New content (item, skill, node, monster, pet, upgrade, achievement): follow every rule in `CONTENT_RULES.md`. If
  you add a system that content must plug into, add its rule there and a check in `GameContent.Validate()` or the
  `ContentWiredIn` test.
- Art: 32x32 pixel sprites generated by `Tools/ArtGen/artgen.py build` (needs Pillow and numpy). Don't hand-edit the PNGs: change
  the draw function and rebuild. New content needs a sprite (a core test checks). Send the contact sheet to the owner.
- **Item and gear icons have one look** (the owner's standard): shaded but read at a glance, drawn with `art/plain.py`, rules in
  `CONTENT_RULES.md` "Item and gear icons". Every new icon follows it, and so does any old one you redraw. Models: `art/shop_goods.py`, `art/item_icons/`.
