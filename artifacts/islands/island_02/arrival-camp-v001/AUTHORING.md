# Arrival camp and jetty surfaces — working AAA-06 revision

Parent is the verified GroundDressing01 checkpoint at `049a5bbd2e26db8be487371e46fea9c5ad578e19`.
Read the latest top block in GAME-STATE before doing further work. This pass is PROGRESS,
not whole-goal acceptance. Public launchers have not changed.

## Saved result

- Native map: `/Game/SeaplaneVR/Islands/Island02/ArrivalCamp_V1Trial/L_Island02ArrivalCamp01`.
  `study-manifest.json` pins all 17 packages and the saved source; `study-world.json.gz`
  records all 583 actors after reopening.
- Full Blender source: `DriftwoodCove_ArrivalCamp.blend`, 6,108 scene objects. All 6,105
  inherited mesh geometries and transforms match the parent. The three additions are
  the original canvas tent, small slatted crate and strapped olive bedroll.
- Camp anchor is island-local `[14,234,1.5694351196289062]` metres (use the exact value
  in placements.json). Tent body is 3.12 m wide, 3.72 m long and about 2.12 m high above
  the local sand. Hem, floor and pegs follow actual terrain; supplies are rigidly tilted
  to its normal and buried 2 cm at the base. Central `|X| <= 7 m` access stays clear.
- Native geometry has 18,732 nondegenerate triangles total, full source vertex coverage
  and zero measured vertex discrepancy. Unreal drops exactly 24 zero-area gable apex
  triangles. Read-only binary FBX/native analysis explains the first count-check failure;
  no meaningful surface was omitted. Fan/import triangulation area differs by at most
  0.00065%. Camp collision uses static ComplexAsSimple geometry.
- Existing jetty meshes, transforms, collision and motion settings remain exact.
  Only its seven component material bindings change (six deck slots, one shore link).
  Original/shared assets remain unchanged. The new local materials use existing dock PBR
  textures with warmer board variation, painted barrel wear, rope and rubber variation.
  Component-local projection follows the moving jetty. No WPO or physics changes.

## Reproduction and continuation

Use the official Blender MCP and serial Unreal MCP only. Keep one editor/GPU owner.
The completed controls are `gates/mcp/aaa06-arrival-camp-source-1` and `...-native-1`.
Their requests, receipts and helper snapshots are archived in the linked audit ZIP.

For a new source revision, `source.py` provides `inspect`, `author`, `seat_supplies`
and `close`. Authoring is deterministic; inspected parent/hash checks and cached unique
mesh signatures preserve the inherited full scene. Materials in Blender are approximate
previews; `materials.py` is the authoritative native shader construction/refinement.
All new geometry is original procedural work. Existing project dock maps retain their
existing Poly Haven provenance; no reference-image pixels become distributed textures.

Native modes route through `ART_ROCK_PATCH_ARRIVAL_CAMP1_` in the normal NewIslandTools
`operate` tool. OPEN loads the **parent GroundDressing01**, not the saved ArrivalCamp01.
Do not run the builder again on the saved arrival map. To continue, create the next
versioned helper with this manifest/world as its parent, as this helper does for its parent.

From an empty destination, the flow is OPEN, INSPECT, matched VIEWs, MATERIALS, IMPORT,
APPLY, REFINE, review, SAVE, saved VIEWs/motion, RESTORE, CLOSE and normal editor CLOSE.
`import-geometry-analysis.json` pins the nondegenerate FBX counts; `verify-import.py`
can regenerate this read-only analysis against native section data. INSPECT_PENDING and
SAVE_PENDING exist solely for the recorded first partial import recovery. Preserve that
receipt; do not repeat it blindly. Material changes compile with no errors.

SAVE explicitly writes the map, reloads it and compares the full world with the unsaved
state. All parent actors compare exactly after restoring only the two inspected jetty
component material-array fields. Jetty physical properties, endpoint alignment and all
16 contact traces also compare exactly. New camp actors have no editor billboard exception.

## Evidence and next work

[Review and actual frames](../../../../docs/audits/new-island/2026-09-19-arrival-camp/README.md).
Five saved stills and 42 actual moving-editor frames accompany this revision. Motion is
about 3 fps and monoscopic; it is not a played flight, jetty physics video or headset proof.
The bounded editor A/B comparison adds 0.02845 ms median GPU time at the arrival camera
(9.53035 to 9.5588 ms, 1,006/1,003 measured frames), with 585 to 613 draw calls.
These are local observations, not full-scene/VR performance acceptance.

Continue AAA-07 from the saved arrival map: compare the whole wooded rim, shaded lagoon
and beach together against the references. The aerial canopy/soil coverage, dark cool
arrival shadow and abrupt shore/ground transitions matter more than further tiny prop
iterations. Existing barrel facets are still visible nearby. Preserve approved cliff
geometry/materials and flight/taxi/shore clearances. Then integrate a current playable
package and review its actual arrival; the old public build is not this art revision.
