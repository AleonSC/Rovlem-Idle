# "New to you" tip boxes (B picked and built 2026-12-23)

Asked 2026-12-23: "mockup visual reworks for the 'new to you' tip boxes". Today's box is a small icon, a tag off to one side, small
text and an old rounded button. Shown in the owner's colours: navy, sand text, grey accent (so GOT IT is grey, not gold).

- `1-compare.png`: today and the four looks, on the knockout tip.
- **A The moment** (`2-a-every-tip.png`, `6-a-in-game.png`): the name on a plank across the top edge and a scene of what just
  happened, like the First Day windows. Today's words, the key part in bold.
- **B Pinned note** (`3-b-every-tip.png`): the quests' parchment, the scene as a brown drawing. Its colours stay the same in every theme.
- **C Three pictures** (`4-c-every-tip.png`): three steps with a few words each and one line under them. New, shorter words.
- **D Corner card** (`5-d-in-game.png`): A's scene and words, small, at the bottom right. Nothing dims and play goes on behind it.
- `7-phone.png`: all four, upright.
- `8-built.png`, `9-built-phone.png`: B as built, every tip, without the line under GOT IT. Laid out by `built.js` with the game's own
  styles, words and art (`node built-shot.js`), not a game capture.

All the art is the game's own but one sprite, you lying knocked out (`make.py`, `art/you_down.png`). The scenes are samples: the
knockout is always the Training Yard, and you wear the default outfit. B's brown drawings are a browser effect here; in
the game ArtGen draws them (`art/tips.py`). Not a game capture: `page.js` lays the boxes out with the game's own styles.

Run: `node shot.js` (also lists any text that is cut off; `ONLY=name` draws one, `OUT=dir` writes there).
