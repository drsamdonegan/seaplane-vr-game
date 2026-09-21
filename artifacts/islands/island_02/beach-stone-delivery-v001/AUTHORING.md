# AAA101 scanned beach delivery

Source/art work is in beach-limestone-v001 (AAA100). This stage integrates its reviewed
candidate02 and matching contact MI into the existing map. No new artistic variation.
scope-verification.json compares the complete625actor observations against exactly four
HISM mesh references and two terrain material slots. All1855 instance poses stay exact;
the stones remain non-colliding. The terrain geometry and collision are untouched.

Native mutations use serial Unreal MCP. native-pilot.py explicitly saves a map rollback,
saves the changed level, reloads it, compares the world, and verifies seven asset hashes.
Fresh editor rechecks imported render positions/topology/normals and the material graph.
Its render-buffer proofs are written here; the prior AAA100 checkpoint remains unchanged.

Build archive: D:/SeaplaneVR-Builds/new-island-scanned-beach-1/archive/Windows.
Owned wrapper receipts: gates/journey-package/build-new-island-scanned-beach-1.
Runtime static and motion receipts: runtime-scanned-beach-review-1 and
runtime-beach-stones-motion-1. The initial old static/build name was already occupied by
historicalAAA40 work; its preparation refused before mutation. Unique scanned-beach names
were adopted and historical folders preserved. No failed build or capture was restarted.
An early UTF8 state-read and startup connection retry made no scene mutations.

verify-cook.py includes saved scene references, all seven stone/contact packages, their
contact material texture graph, prior water/cliff/leaf graphs and combat startup assets.
reverify-package.py checks the complete source/cook/archive after runtime. No new C++ or
Blueprint was changed, so no new code-specific test campaign is claimed. Native startup
and full observed scene/collision invariants are the scoped regressions for this art change.

Only images named in visual-review.json were inspected.600fixed-camera frames per view
and1200moving diagnostic frames have position/direction telemetry. No flown route, player
input, stereo, VR90Hz or full temporal acceptance is inferred. Raw timing tails remain.
Read-only protected-file hashing overlapped the static capture; static timings are not an
isolated benchmark. Motion timing includes screenshot/deferred-command overhead and retains
the183.1423ms frame peak. The public selectors change only after visual, archive, startup, motion and preservation
receipts pass. Previous archive and map rollback remain. Final whole-goal acceptance open.
