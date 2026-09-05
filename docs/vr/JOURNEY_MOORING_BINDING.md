# Durable Hull binding and saved fixture audit

Actual fixture create5 passed immediate socket/pointer inspection and saved its
assembled six-actor scene, then failed after reload because the SCS component
instance pointer did not survive. The saved map and data remain parked at exact
hashes in `failed-create-5/manifest.json`; this change does not regenerate or save them.

`ResolveMooringSocketSource()` resolves the current registered StaticMeshComponent
owned by the Journey actor. It requires exactly one `seaplane-part:Hull` tag, exact
name `Hull`, direct PhysicsBody parent, NoCollision, no simulation and no auto-weld.
The old reflected pointer is transient/deprecated and is never read by the runtime.
Existing real socket existence, rigid transform, 0.1 cm position and 1e-4 rad
rotation checks are retained. The fixture recipe compares the native getter with
its independently enumerated current component and actual socket readback.

`journey_fixture_identity.py` separates semantic authoring identity from per-run
execution bindings. The identity covers the frozen runtime source profile, poses,
all anchors, visual layout, exact imported asset hashes, collision data, supports,
socket and the full aircraft-default snapshot used by the current recipe.
Current source, DLL and receipt bytes remain bound in `derived_profile.frozen_files`
and `execution_binding_sha256`. Changes to these execution files alone do not imply
a different authored map.

The legacy create5 tag is accepted only with the exact archived assembled map and
data bytes, the exact eight-file archive, unchanged semantic identity/defaults, and
all live scene checks. Recognition is read-only: no retagging, saving, property
repair, ignored geometry mismatch or fourth generation. Its stable identity is
`da89da2c21478caff69483bc32fd4c8c2ec32eb12ca5731e19b94d624e8f763f`.
Future authoring uses `journey-authored:<identity>`; this does not promote a client,
mooring, departure, graphics or headset gate.

Host verification: twelve identity controls passed, including modified map/data,
archive, defaults, assets, socket, anchors and collision refusals. Reproduce with
`python scripts/game/journey_fixture_identity_selftest.py --root <G>`.
Python syntax and patch whitespace checks passed. Native code has not been built here.

Integration order: apply only the focused mooring delta after B `c728c103`; do not
apply the R baseline-only commits `539b771` or `0f46af7`. Build the editor target,
then run exactly `SeaplaneVR.Journey.MooringBinding` and
`SeaplaneVR.Journey.GangwayMath`. The former uses real transient registered native
components and tests missing/duplicate identity, wrong name/parent, registration,
collision/auto-weld and replacement after destruction. It does not simulate an
SCS Blueprint save/reload. After restart, run the existing fixture recipe in AUDIT
mode against the saved create5 scene, then the actual rendered ClientBoarding test.
Only those engine results can establish persistence and playable boarding.
