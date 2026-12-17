# Foraging animation rework (approved and built: `Tools/ArtGen/art/forage_pose.py`, `WorkScene.SyncBasket`)

Before: the worker stands and pokes a sickle at the plant, which shakes a pixel; the plant hides the hand.
After:
- The forager **kneels** at the plant with a **wicker basket on their back**.
- Each action: the hand reaches in among the stems, hooks them with the sickle (the tool tier colours it), **cuts with a
  yank**, then **flips the pick over the shoulder into the basket**. The basket fills up as the session goes on.
- The plant **squashes on the cut, springs up and settles**, throwing more leaves and bits than before.
- The worker is drawn in front of the plant (so the hand and sickle show on it).
- Idle: kneeling, hand on the knee, the basket on the back.

The same 7 action frames and 2 idle frames as every other skill, so the scene code barely changes: "forage" joins
`WorkScene.WorkerInFront`. The basket filling up would be new (a few basket states).

- `forage-before-after.gif`: berry bush, the current animation over the rework.
- `forage-other-plants.gif`: flax, cotton, mushrooms and sunfruit with the new hit.
- `forage-idle.gif`: idle.
- `forage-frames.png`: the 7 action frames and 2 idle frames at 4x, then the plant's new hit.

Render (from the repo root, needs Pillow): `python3 mockups/forage-rework/forage.py`.
