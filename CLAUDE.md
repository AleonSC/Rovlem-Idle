# Rovlem Idle

Unity 6 (`6000.6.7f1`) idle game. Read `README.md` first (layout, how systems fit, how to add things).

## Rules
- Game rules go in `Assets/Scripts/Core/` (plain C#, namespace `Rovlem`, **no UnityEngine**). The Unity layer
  (`Assets/Scripts/Game/`) only displays state and forwards input.
- Time only moves through `Game.Tick(dt)`, so offline progress uses the same code path. Never put game rules in `Update`.
- Visual code must ignore `Game` events while `Game.IsSimulating` is true (offline catch-up).
- Save format changes: update `SaveSerializer`. If old saves need converting, bump `CurrentVersion` and add a migration.
- Code must compile with `mcs`, which supports C# 7 at most: no records, switch expressions or pattern variables.
- Before committing, run `Tools/CompileCheck/check.sh` and `Tools/CoreTests/run.sh`. Add tests for new Core behaviour
  in `Tools/CoreTests/Tests.cs`.
- If Mono is missing: `apt-get update && apt-get install -y mono-mcs mono-runtime`.
- If Game code uses a Unity API the stubs lack, add it to `Tools/CompileCheck/UnityStubs.cs`.
- UI: UI Toolkit built in C# (`Game/UI/`), styles in `Assets/Resources/UI/Rovlem.uss`. Set text with `Ui.SetText`
  (change-only), state with `EnableInClassList`, and put the look in USS, not C#. Portrait rules go under `.portrait`.
