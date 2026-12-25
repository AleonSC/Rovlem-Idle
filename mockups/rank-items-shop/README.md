# Rank items in the Shop (waiting for the owner's go-ahead)

Rank items are bought, not made: each skill's drawer in Shop → Skills holds its next rank (Mining: a Mine Cart, 5,000 coins
from level 40; then Master at 60). It shows locked from level 1, so browsing the shop teaches that ranks exist. Buying it
gives the rank at once: nothing goes to the bank. Replaces `../rank-items-clear`.

- `1-beginner.png`: Mining 12, the locked Mine Cart picked. `2-ready.png`: Mining 42, ready to buy. `3-phone.png`: the phone list.

Drawn by the shop page's own script (`../shop-rework/built.js`) with the rank added; levels and progress are made up.
Render: `node shot.js`; `node shot.js check` lists what doesn't fit in any skill's drawer.
