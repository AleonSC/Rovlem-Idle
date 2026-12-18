# Tutorial intro mockups

Approved with the item rewards and built (`Windows/TutorialOffer.cs`; see DECISIONS.md).

A brand-new profile is offered "First Day" before it can do anything else.
- The veil goes up on the very first frame of the game screen: nothing behind it is clickable until the player picks.
- `intro-1-offer.png`: Hale offers the quest: his pitch, the 8 steps in one line, the rewards, **Accept quest**
  (ribbon) or **Decline tutorial** (ghost). No close button: the player must pick one.
- `entrance.gif` / `entrance-keyframes.png`: the entrance (~1.5 s): veil fades in, the card rises and settles, the
  plank unrolls, Hale slides in, the rewards pop in one by one, then a shine runs across Accept.
- `intro-2-decline.png`: Decline asks again (red edge): what you miss (struck through), that every skill opens at once,
  and that First Day can't be taken later. **Take the quest** (ribbon, the safe choice) or **Decline anyway** (danger).
- `intro-3-accepted.png`: Accept stamps "QUEST ACCEPTED", then step 1's dialog (unchanged) opens.

Rewards: 850 coins is today's total over the 8 steps. The 10 Shrimp and the Hen are PROPOSED item rewards: the
tutorial pays coins only today. Render: `node shot.js 2 && python3 gif.py`.
