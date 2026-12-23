# The Reaper's Hall with solid cards (mockup)

The owner (2026-12-23): "the blurry boxes are starting to not fit the ui design well in many areas but theyre necessary for the node
design". So: the skill pages' node cards stay blurred, and this is his Hall without the blur. Neither was picked: the owner asked for a sinister
shop instead (`../reaper-shop`, which loads this folder's `kit.js` and `page.js`).

- `0-side-by-side`: today, A and B. `1-today`, `2-option-a`, `3-option-b`: each one large. `4-phone`: all three on an upright phone.
- **A, the same page, solid.** The Shop's solid fill, small gold ribbons to buy, square Sell buttons. The Reaper's card ends where its text
  does, so more of the hall shows. Still one click to buy, still a long scroll on phones. In code: drop the `scene.Frost` calls, plus USS.
- **B, laid out like the Shop's Skills tab.** His wares are tiles on shelves, and the picked one has the Shop's card (the look the owner asked
  for on the Trading Post's deal card). The Reaper gets a strip under them. Two clicks to buy, but a phone shows it all without scrolling.
  A bigger job: a new layout for `ReaperHallPanel`.

On phones today's soul counter and title run into each other (in this drawing; worth a look in the game). A and B put the souls under the
title and drop the line that was there.

`node shot.js` draws the pictures and lists anything cut off in seven screen sizes (16:9, 16:10, 4:3, 21:9, Large text, phone, phone with Large
text), with a usual, a crowded and an empty Hall, and in B with every item picked: nothing in A or B. "scrolls" lines are lists longer than the
screen: A on phones, and both when his Keep holds four things. `OUT=dir node shot.js` also draws 4:3, Large text, ultrawide and the crowded Hall.

HTML with the game's own styles and art, not a game capture (set up as `mockups/trading-post-rework`, on `claude/dreamy-thompson-eiqqp2`; `kit.js` is
cut down from it). Offers, prices, tolls and souls per kill are the game's; what you hold is made up. The hall behind is its loop's first frame.
