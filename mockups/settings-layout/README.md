# Settings, new layout (mockup)

Six tabs, grouped by what the player is looking for. Approved and built (`SettingsPanel.cs`, `SettingsPopup.cs`).

- **General** (numbers, text size, portrait, Sell all), **Graphics** (preset, scenes, motion), **Sound**, **Alerts**
  (on-screen pop-ups and phone notifications), **Saves** (back up, restore, import), **Help** (tips, tour, changelog,
  feedback, error log, reset, version).
- Every row shows its one-line explanation, so reading about a setting never flips it.
- Living light sits under Backdrops: it does nothing with them off.
- Section notes say what is for this profile and what is for every profile; the old footer goes.
- Reset settings asks twice (Reset, then Sure?), as Restore does.
- Phones: Share opens the share sheet (Android: built as its own "save to" screen) instead of writing inside the app's own folder.
- Title screen: a gear by Changelog opens the same window. No Alerts tab there, and Saves only has Import.
- Skip tutorial (not drawn) shows in Help while First Day runs.
- Blue NEW tags mark settings that don't exist today; they are mockup labels, not part of the design. The version
  number is a placeholder.

`1-graphics.png`, `2-other-tabs.png`, `3-phone.png`, `4-title-screen.png`. Render: `node shot.js 2` (uses the kit and
art in `../dev-tools-banner`).
