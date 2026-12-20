# UI tour (mockup)

A short, skippable tour Foreman Hale offers right after First Day ends. Settings → General → "UI tour" replays it.
Three steps, each a spotlight (the rest dimmed) with a small Hale callout: step pips, Skip, Next / Got it.
Text is the owner's placeholder wording.

- `tour-1-offer.png`: the offer, "Want a tour? I'll make it quick, I promise." No thanks / Sure.
- `tour-2-animation-bar.png`: spotlight on the work scene: "This animation bar. Character do thing here."
- `tour-3-nodes.png`: spotlight on the node cards: "These are nodes. Player click to do thing."
- `tour-4-click-to-speed-up.png`: every click-to-speed-up spot lit at once (action bar, the whole animation bar,
  the node card being worked): "Player click to speed up node tasks."
- `tour-5-settings-replay.png`: the new "UI tour" row in Settings → General (a link row, like "Skip tutorial").

Render: `node shot.js 2` (HTML in `index.html` + `tour.js`, kit from the overtime mockup).
