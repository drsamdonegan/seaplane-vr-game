# Read-only current scene snapshot

`scripts/game/audit_navigation_scene.py` is a fixed MCP recipe. Root registers
`audit_navigation_scene(run_id)` and calls `main(run_id)` with
`SEAPLANE_NAV_SCENE_RUN_ID` and `SEAPLANE_NAV_SCENE_EVIDENCE` (a fresh JSON under
`gates`). It accepts no map, asset, deletion or source path arguments. Loaded
project must be SeaplaneVR, loaded map must already be L_Island, PIE must be
stopped, and packages must be clean. No import, save, level load or mutation occurs.

Successful receipt is `ok: true`, `result: PASS`,
`status: OBSERVABLE_NAVIGATION_SCENE_AUDIT_COMPLETE`, `acceptance_eligible: false`.
This reports a snapshot, not navigation, visual or runtime acceptance.

The observation contains every actor from the editor list (expected300),
supplemented by the world actor query, and every ActorComponent under exact UObject
paths. It includes actor/component transforms, parent/socket, tags, primitive
render/collision fields, material consumers, imported/default material slots,
source import filenames/metadata, and the exact41 generated foliage prototypes.
Every HISM instance has its local transform plus a canonical transform-array hash.
Transform arrays are translation XYZ centimetres, quaternion XYZW, scale XYZ.
Sky/light/fog settings are optional observations with explicit errors; unexposed
registration remains unknown. Project mesh/material/Blueprint package bytes and
the map are bound, but transitive texture/shader dependency coverage is not claimed.

The proposed retirement is exactly136 actors: sector22, prop26, COLQ44, COLV3,
vegetation41. It requires unambiguous exact generated tags and preserves the two
`gen:sea` actors plus every other observed actor. It authorizes no deletion.
The two complete observations, selection/dirty state and bound file hashes must
remain identical before the receipt can pass.

Full107 geometry correspondence is the archived build7 result, manifest
`0e0d75f0b6061cf6318df0c0914973e880f3f13ad423a16233d9dc732379aac6`, aggregate
`9253c4bdf86aafa90f734e3eba1f7368399facd6178b23fce6a1a340acd2d99b`.
The recipe rebinds its889 source files,107 unchanged packages, profile and unchanged
native helper source (1001 total file bindings including archive pointers). It
does not rerun native geometry or require the current Tests DLL to equal build7.
Historical build7 DLL hash and the current logical/resolved DLL/hash are recorded
separately.

Host checks on 2026-09-05: syntax passed; all1001 real G bindings passed in0.392s;
exact136/164 retirement/protected partition passed; missing editor actor, wrong tag
count and duplicate generated tags rejected; an additional noneditable WorldSettings
actor remained protected. Actual MCP collection is still pending. Installed
SceneComponent.h explicitly exports `GetWorldTransform`; other core reads follow
the already executed water/collision/foliage audit APIs. No engine was invoked.
