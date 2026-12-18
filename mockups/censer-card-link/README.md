# Censer card link mockup (Devotion)

Not approved yet. Each incense card in Devotion's Incense list ends in a censer line, so players find the censer from
the thing they just made.
- `link-1-ready.png`: nothing burning, incense in the bank. Cards you hold show "N in bank" and a gold **Light** (lights
  that stick from the card); a card with none in the bank shows a greyed Light. The censer icon (top right of the
  scene) is "ready": gold glow and a "!" tag (already built in `CenserBar.cs`).
- `link-2-lit.png`: Sage Incense lit. Its card shows burns left and **Open** (opens the censer window); Light on
  another card swaps sticks (an untouched one goes back to the bank).

Built on the `incense` mockup's screens (`devotion.js`, `incense.js`), new parts in `link.js`. Render: `node shot.js 2`.
