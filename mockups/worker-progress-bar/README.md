# Worker progress bars (A approved and built: `WorkScene.SyncBar`)

Each crew member swings on their own (`SkillAction`'s crew timers), so each gets a bar of their own under them.
Real art (`bg_thieving`, `player_steal`, `worker2/3_steal`, their `_stunned` clips, `npc_farmer_idle`).

- A: a thin pixel bar at each worker's feet (2 art px tall, the worker's width); the lanes stand 2 art px higher.
- B: the scene as it is, with a thin wooden strip under it holding one bar per worker, lined up under them.

Bar colours: gold = the swing, red = the stun running out, purple = a knockout running out.

- `bars.png`: both, with you a click ahead, a stunned worker, a worker mid-swing and a knocked-out worker.

Render: `node shot.js`.
