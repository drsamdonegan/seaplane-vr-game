# AAA42 — completed rejected controls, 20 September

User resumed after combat release. Official editor 17836 ran six material controls,
restored the original water/map and closed cleanly. No retained production water change.
All six parent/instance pairs remain saved but unassigned. Read visual-review.json and
docs/audits/new-island/2026-09-20-water-radiance/README.md for the 11 actual reviewed images.
The subsequent AAA43 BeachTufts02 checkpoint is current; read GAME-STATE before continuing.
Do not repeat these controls or hide the legitimate sky-aperture reflection.
The following preparation/blocked checkpoints are historical, superseded by this resume.

# AAA-42 water radiance investigation

Parent5baa6111; previous AAA41 is retained art PROGRESS. NI-AAA BLOCKED as of continuation3.
Current production remains BeachContactAO01. This stage has no retained art yet.

References: later compact photos5/6 actually inspected; AAA41 beach-to-water viewed.
Read AAA13/AAA27/AAA35 rejected reflection/depth/ripple/fog history before work.
New hypothesis: isolate the baked reflection radiance from transmission and air fog
with a truly unlit opaque diagnostic; distinguish a reflection-shaped bright region
from the horizontal surface discontinuity. No prior black-lit control isolated this.
Use fixed42-second material time for comparisons; original shader and all scene
objects stay protected, candidate material assignment only. No broad renderer fix.

AAA42 owner: NOT LAUNCHED. Initial conflict was combat editor18380; it has since
closed cleanly at09:08:29. Combat task01a0bbe0-c163-7303-a9e5-5366389fe04c remains
active on this checkout, fixing disk space before building. Do not wait on the dead
PID, borrow another editor, launch during its shared build or overwrite its edits.
Native host route ART_ROCK_PATCH_WATER_RADIANCE1_*.
Full source, trees, accepted cliffs, beach and home remain the AAA41 revisions.

## Ready work and exact next action

prepare-stage.py completed205 protected-file hashes, the current map/BuiltData,
full source and18tree derivatives. It registered only the host dispatcher route.
The native-assets namespace is an EMPTY D: junction. No material was made or changed.
The four proposed controls are FrozenOriginal, ManualOnly (unlit, opacity1,
refraction1, surface fog disabled, Custom27-Custom24 only), OpaqueFull (fixed-time
full shader with opacity1/refraction1) and NoSurfaceFog (fixed-time full shader,
only material surface fog disabled). They are unexecuted diagnostic designs,
not an art correction or proven explanation. No package selection changed.

The isolated manual term must be distinguished from built-in specular and
transmitted background. The full fixed-time control must establish the same
camera/settings before judging differences. NoSurfaceFog separates surface fog
from the prior global fog test that also changed the opaque background. Reject
controls that only hide legitimate reflected geometry or damage clear shallows.

Wait until the combat task has released the project/editor/build. Re-read its
current changes and GAME-STATE; never restore an old map over combat changes.
Then launch via gates/mcp/aaa42-water-radiance-native-1/launch.ps1, which checks
owners/listeners and refuses duplicate launch. Inspect through the official
serial MCP with a fresh run ID aaa42-inspect-2. The helper requires its own
editor-process receipt/PID. Inspect the actual fog-property names before PREPARE.
Do not rerun prepare-stage.py: it is the already-completed initialization receipt.
Rebase baseline assertions deliberately if the combat task changes the map/HEAD.

## Attempt history / limits

The initial read-only MCP INSPECT was attempted while preparation was still
hashing, before the new host route was registered. It returned UserRaisedError;
the old fallback rejects this mode in its first assertion, before scene operations.
Only afterward was the newly opened combat owner's provenance established.
No further MCP calls were made. The subsequent launch guard refused the existing
owner before Start-Process; this stage has no editor-process.json or scene receipt.
The owned preparation process had already finished before a targeted stop check;
no process was stopped. Session58820 exited1 from the launch ownership guard.

This is a prepared diagnostic checkpoint awaiting an external editor release,
not retained visual progress. First consecutive goal turn encountering that owner
condition; NI-AAA remains ACTIVE. No fresh render, save/reopen, cook, performance,
gameplay or headset result is claimed. The previously delivered AAA41 build remains.

Continuation2 revalidated this same project-ownership dependency. No GPU process or
8000/9876 listener now exists, but the bounded45-second task wait advances revision1->3
and reports active/inProgress with a new completed tool marker. Current C: free53.7MB.
See dependency-check-2.json. Previous turn is NO PROGRESS toward rendered art; these
unexecuted controls are not visual progress. Second consecutive dependency turn,
goal ACTIVE; the strict three-turn blocked threshold has not yet been reached.

Continuation3: the same task is still active/inProgress, handle revision4, with
new completed marker exec-c82fe961-5913-45a5-81ac-7b4c968baeb5. Current worktree adds
an external init_unreal.py edit alongside combat C++/config changes. No GPU/build
process was observed at this instant; this is active shared-checkout contention,
not a claim that dead editor18380 still runs. C: free53,473,280bytes. Previous goal
turn classified NO PROGRESS. Third consecutive recurrence meets the strict blocked
audit; update_goal(status='blocked') succeeded. No controls executed, art unchanged.
Resume only after the external task releases the shared workflow, then reconcile
its HEAD/map/source changes. The full NI-AAA objective remains unmet and unchanged.
