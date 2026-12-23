# Menu sounds (mockup)

Approved: B Parchment for everything, with C's hover sound (built: `Core/Audio/UiSounds.cs`, `Game/UI/Kit/UiSound.cs`).

Three sets of eleven navigation sounds. Open `index.html`: pick a set, click round a small copy of the menus, or play every
sound side by side. "Today" is what played before, for comparison (`wav/t_*.wav`).

- **A Timber**: wooden knocks and small iron latches (the planks, the keep doors).
- **B Parchment**: pages, scrolls and a soft pat on the desk (the quest notices, the books).
- **C Chime**: small gold bells on D, G, A and C, which fit all three music tracks. Tabs climb in pitch left to right.

Silent before: the sidebar, the bottom tabs, section and card folds, and turning a book's page. They are `Ui.OnClick`
elements, and `UiRoot` only clicked for Buttons, chips, switches and settings rows (`Clickables.IsControl`).

How it plays in the game:
- One sound per press: a navigation sound replaces the click, it never adds to it.
- Ordinary buttons keep the click. The hover tick changes with the set (the owner said it can), about 8 dB under the
  click like today's, and very short: it plays on every row the mouse crosses.
- A locked skill gets its own dull sound instead of the page sound.
- A and B get a touch of random pitch, as the click has; C gets none, or it would go out of tune.

The sounds are matched for loudness by measurement (A-weighted, against today's click). Nobody has judged them by ear yet.
Rebuild: `python3 sounds.py` (writes `wav/` and `assets.js`). The recipes use only `soundgen.py`'s parts, so a picked set
moves straight in there. The menus are HTML over the game's own art, not a game capture; prices and counts are examples.
