# Construction unlock: the Abandoned Shack (mockup)

Construction starts locked. You learn it by finding and exploring the **Abandoned Shack**, a Cartography point of
interest in the forest east of camp (level 10, tile 12,10; Hale mentions it, like the Trading Post). Claiming the shack makes it your
Home, and your first Construction builds repair it.

- `unlock-1-locked.png`: Construction shows LOCKED in the skill list ("Found on the map") and the Home button is locked.
  The skill page says how to learn it (three steps) and what it opens, with an OPEN THE MAP button.
- `unlock-2-map.png`: the shack on the map. Its reward chips: Learn Construction, A home, 300 coins, 20 Planks.
- `unlock-3-claim.png`: exploring it shows a NEW SKILL popup. The Home button unlocks and opens the ruined shack.
- `unlock-4-repairs.png`: the first four Construction recipes are one-time repairs (floor Lv 1, walls 3, roof 6,
  door 9), each visible on the shack when it finishes. After the fourth repair the shack becomes the Hall and Edit
  room opens.

Open questions: the shack's level (10, the forest's) and tile; whether repairs are one-time recipes or a short quest; what existing
saves with Construction levels get (the shack already claimed and repaired).

The shack room art and map icon are from `sprites.py` (built on `Tools/ArtGen/art/construction.py`'s Hall). Render:
`python3 sprites.py && node shot.js 2`.
