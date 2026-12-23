# Completion log rework (mockup; A approved and built 2026-12-23)

Before, it was one long dark grid of 619 "?" tiles with an empty "Select an entry" box. Three looks, in the style of the wiki book and
the quest notices:

- **A Collector's album** (`1-album.png`): the wiki's open book in green leather. Finds are mounted on the left page with paper
  corners, the picked one is on the right page, a bookmark tab per chapter, the total on a red ribbon.
- **B Pinned notices** (`2-notices.png`): the quest log's layout. A slip per chapter with its bar, the chapter on a big sheet, the
  picked entry on a note beside it.
- **C Curio cabinet** (`3-cabinet.png`): finds stand on lit shelves at twice the size, a labelled drawer per chapter, the picked
  entry on a pinned note.

`4-upright.png`: phones, A, B, C from the left. A and C show an entry not found yet: "???" and where to get it, as today.
`5-new-game.png`: A at 0%, with a contents page while nothing is picked.

In all three:
- Ten chapters instead of Items / Pets / Monsters: Materials, Food, Weapons, Armour, Skilling, Magic, Home, Curios, Pets, Monsters.
  They come from each item's own type, with a short list of odd ones (`data.py`; now `LogChapters` in Core).
- Pages that turn instead of scrolling, and a "Missing only" button (new).
- Missing entries are a faint shape instead of a black blob with a "?".
- Where to get it lists the lowest level first.

The page is HTML over the game's own art, not a game capture. The entries, counts per chapter, sources and levels are the game's;
what is found and the Sapphire's "found" and "in bank" numbers are examples. The green leather, paper corners, ribbon and cabinet are
drawn in `draw.js` here and by ArtGen (`art/book.py`) in the game.

Run: `node shot.js [folder]` (also prints any text that is cut off), then `python3 sheet.py [folder]`.

## Built

`6-built.png`: the panel as built, laid out in a browser with the game's own styles, tile sizes and art (not a game capture; the wood
and leather behind the book are left out). `built.js` reads the `.uss` files and `CompletionPanel`'s tile sizes, `built-dump.cs` prints
the entries' texts from Core.

Run: `node built-shot.js [folder] [data]`, which also prints anything that is cut, wraps or leaves its page (with the data of
`built-dump.cs all`: for every entry, found and missing), then `python3 built-sheet.py [folder]`.
