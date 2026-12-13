# Chessmaster — rigged 3D character

The Chessmaster is Arnoldata Chess's teacher: the master who sits
across the board, plays a game with the student, evaluates it, and
builds the personal lesson. This folder holds his rigged 3D model so
he can be animated anywhere — the chess app, Surviving Adamsville,
or anything else that needs him — always the same man, because it is
always the same model.

## Who he is

- A stylized 3D-animation character (built procedurally in Blender;
  he is a solid, sturdy man with broad shoulders — his build follows
  Joshua's own).
- Black man, warm brown skin, short dark hair greying at the temples.
- **The beard rule (Joshua's correction, do not break it): TWO-TONE —
  dark moustache and dark beard along the cheeks and jaw sides,
  silver-white ONLY in the chin / goatee patch.**
- Round gold-rimmed glasses.
- Navy blazer with gold trim, a gold chess-knight emblem on the left
  chest pocket, and a purple-and-cream pocket square.
- Bright blue polo with white collar trim, navy trousers, dark belt
  with a gold buckle, polished dark brown dress shoes.

Reference pictures live beside the model in the repo:
`chessmaster-model-preview.webp` (turnaround),
`chessmaster-model-fullbody.webp` (full-body look),
`chessmaster-model-default-pose.webp` (default pose study), and the
original character sheet is in the chessmaster project assets.

## Files

| File | What it is |
|---|---|
| `chessmaster.blend` | The model + rig. Built from Blender's full factory startup, resources packed, saved uncompressed (Blender 4.0.2). Opens on the DefaultPose. |
| `chessmaster.glb` | glTF export of the same model, skin and all four pose actions as animation clips — for engines and other tools. |
| `build_chessmaster.py` | The procedural build script. Re-run it (`blender -b --python build_chessmaster.py`) to regenerate both files from scratch. |
| `front.png` | Render of the shipped file in the default pose. |
| `pose-thinking.png` | Render of the Thinking action. |
| `pose-move.png` | Render of the Move action. |
| `pose-goodmove.png` | Render of the GoodMove action. |

## The rig

One armature, `ChessmasterArmature`, 20 bones. Every mesh is skinned
to it (per-part vertex groups, parts overlap at the joints), and the
rig is verified by rendering the shipped file in each stored pose.

Bones:

- `root` → `hips` → `spine` → `chest` → `neck` → `head`
- Per arm: `shoulder.L/R` → `upper_arm.L/R` → `forearm.L/R` → `hand.L/R`
- Per leg: `thigh.L/R` → `shin.L/R` → `foot.L/R`

## Poses stored as actions

- **DefaultPose** — his standing default, taken from Joshua's own
  stance in Joshua's photo: standing straight, hands clasped together
  in front at the waist, weight leaning back slightly on the LEFT
  foot, RIGHT foot stepped forward. **This pose gets a refinement
  pass with Joshua later** — he reviewed the pose studies and said
  the stance needs work after the build; the stored pose is the
  bones' reasonable approximation, not the final word.
- **Thinking** — right hand up at the chin, head bowed a little.
- **Move** — right arm reached forward and down, as if moving a piece.
- **GoodMove** — right thumb up, pleased lean back.

## Honest notes

He is a procedural build — primitives and shaped parts, not a sculpt.
The face, glasses, two-tone beard, emblem and colours are all present
and recognisable in the renders, but he is a first solid model to
animate and refine, not a film-final sculpt. The build script is the
source: adjust proportions, colours or pose angles at the top of the
script and re-run it.
