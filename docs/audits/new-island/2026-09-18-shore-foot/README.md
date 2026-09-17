# Submerged shoreline: rejected native notch and corrected source

Tree replacement remains complete: 589 original bulky plants replaced and 233 improved
plants retained, for 822 plants. This AAA-04 continuation preserves their exact source
signatures. **The saved Unreal working island remains art70.** Shore-foot1 was rejected
after actual native review; shore-foot2 is a saved/exported source candidate awaiting
Unreal review. No new map, playable package or final AAA acceptance is claimed.

## Visual decision

Six actual Unreal images were inspected at identical before/after camera transforms,
1280x900. Water, lighting and surface materials were unchanged for this comparison.

| View | Saved70 | Rejected shore-foot1 | Finding |
|---|---|---|---|
| Low inner cliff | [Before](native-before-foot.png) | [After](native-after-foot.png) | New exposed triangular facets along the near-water recess. |
| Looking into shallows | [Before](native-before-inner.png) | [After](native-after-inner.png) | Facets remain visible; smooth underwater curtain is still conspicuous through inherited water. |
| Outer coast | [Before](native-before-outer.png) | [After](native-after-outer.png) | Subtle shelf/silhouette change does not outweigh the inner-shore regression. |

Shore-foot1 is not the selected island. Its five imported packages are retained unassigned
as reproducible evidence. The preview was discarded; the complete saved70 world, then
the canonical world, were restored exactly. No water update or collision/route campaign
was run on the visually rejected geometry.

The corrected shore-foot2 protects **every original triangle with any vertex at or above
-1m**, including its vertex positions, topology, UVs and explicit corner normals. Both
deformation and the bounded edge-rotation pass stop below -1.4m. A three-metre distance
fade joins the changed deeper geometry to the protected surface.

Its [inner source clay](source2-inner.png) and [outer source clay](source2-outer.png) were
inspected against the unchanged source70 clays in shore-foot-v001. The exposed shoreline
stays smooth. The deeper outer shelf is still angular and visibly faceted. This is an
open art concern, not a source-quality pass merely because it will be underwater.

## Saved source2 and export

- `artifacts/islands/island_02/shore-foot-v002/DriftwoodCove_ShoreFoot.blend`:
  329,381,255 bytes, SHA256 `52dcf230ea41d9a282dc79985481d00f112eb45181210bc54a37ed038506d726`.
- 812,560 vertices / 1,625,076 triangles, unchanged counts. 43,705 vertices move
  horizontally, at most 2.6792m. 34,042 faces retriangulated; 93,524 faces affected.
- All elevations, protected shoreline faces, upper cliffs, material roles,
  beach/seabed vertices and all 822 plant signatures exact. Outside changed band faces,
  topology and UVs remain exact. Saved source reopened and matched its readback.
- Minimum affected area ratio 0.6565, minimum affected area 0.0020886m²;
  maximum face rotation 83.238 degrees relative to the retriangulated baseline.
  No affected face reversals. This is not an exhaustive self-intersection proof.
- Explicit FLOAT_VECTOR custom normals; exported maximum face deviation 8.000003 degrees.
- FBX `SM_Island02_ShoreFoot02.fbx`, 151,825,804 bytes, SHA256
  `6dcc7adcc12673188a841385cb3ea113855d00f069d997189b7eb1021e1d8e05`.
- Native expectation arrays SHA256
  `6ffbeaa955746425517f6686cc2c5a9c9756ee51e7169a4ca607cc70bc39a44e`.

Source2 is not imported. Its `native_accepted:false` is intentional.

## Measured optical-depth mismatch

Both candidates have 1024-square source depth atlases with the inherited 48.828125cm
pixel spacing, 500m-square extent, Gaussian sigma0.75, and R8 square-root encoding.
Rasterization selects the highest source triangle at/below physical Z0; the arch roof
does not become optical seabed. No shader, wave or physics setting changed.

| Comparison | Changed R8 pixels | Nearshore pixels with depth difference >10cm |
|---|---:|---:|
| Inherited35 to saved70 | 16,357 | 3,757 |
| Inherited35 to corrected shore-foot2 | 26,535 | 12,007 |
| Saved70 to corrected shore-foot2 | 12,089 | 8,579 |

These are filtered source-data differences, not a rendered-water quality measurement.
The unchanged saved70 atlas calculation was reused by hash for source2. Source2 image
SHA256 `82d21fbcee12bb3b23e2fdf80f334f346732c9d70c1b0beba534bf689a0ead57`.
The prepared source2 atlas is **unassigned**. The inherited native water remains exact.

## Native and source checks, with limits

The rejected source1 import passed all-triangle render correspondence: all1,625,076
triangle positions/material roles exact, all4,875,228 UV corners exact after V inversion,
maximum normal error0.386294 degrees and zero invalid normals. This does not qualify
source2. Native source1 APPLY changed only the existing terrain component's mesh binding;
every other observed actor/component remained exact.

Source2 has32 prepared first-contact rays:29 hits on affected shelves and3 clear arch
controls, calculated against the entire exported mesh with conservative AABB pruning.
These are **source expectations, not native physics passes**. Source1's40 prepared rays
were not run after its rejection. No new native route, played flight, root-contact,
performance or headset result is claimed. The previous art70 measurements remain the
baseline; this turn did not repeat them.

## Attempts and recovery

1. Source1's initial deformation produced54 reversed faces. Increasing the material
   fade3→6m did not help. One bounded underwater edge-rotation pass removed those folds
   with unchanged vertex/triangle counts. An initial stale BMesh face-reference adapter
   failed read-only and was corrected to map created faces into vacated source indices.
2. Interchange imported `Island02_ShoreFoot01`, using the Blender mesh datablock name
   instead of expected object name `SM_Island02_ShoreFoot01`. Import stopped before any
   scene assignment. A read-only inventory verified one mesh, four importer materials,
   source path/hash and exact preservation of every prior package. FINALIZE_IMPORTED
   configured/saved that existing mesh without reimport. Its actual path is retained in
   `shore-foot-v001/native-import-inspection.json`. Source2 exports matching object and
   mesh datablock names to avoid this mismatch.
3. Source1 native views revealed exposed triangular facets; reject/restore as above.
4. Source2's first hard protection boundary reversed one face1612167, with vertex heights
   -1.2400/-2.8591/-2.4057m and one movable vertex only0.5401m from protected geometry.
   A read-only controlled3m distance fade removed that fold. The final authored/reopened
   source independently passed the unchanged no-reversal check. Failed recipe/code and
   result remain under source2/attempt1; do not repeat it unchanged.
5. Unreal CLOSE produced a transport ReadError during server shutdown, but its terminal
   `CLEAN_EDITOR_CLOSE_REQUESTED` receipt and clean process exit were confirmed. Blender
   restored canonical C26 clean before closing. Final owners and8000/9876 listeners empty.

## Next action after compaction

1. Read GAME-STATE and the two versioned source manifests. Start one fresh Unreal owner,
   use official list_toolsets/describe_toolset and serial calls.
2. Adapt the owned shore-foot-v001 helper to source2 and a new destination. Its package
   baseline must include saved70's six retained packages **and source1's five unassigned
   packages**. Inspect before import. Do not weaken preservation checks, reimport source1,
   or call the old art70 runtime helper with its pre-source1 package inventory.
3. Import/read back source2; its verifier expects `aaa04-shore2-dump-1`. Apply only after
   full correspondence passes. Reuse the three recorded saved70 before views and inspect
   matched actual after views. Resolve remaining shelf faceting if visible at play distance.
4. If geometry is worth retaining, run its32 native first-contact comparisons and affected
   depth/taxi/arch/turning checks. Then version the copied water graph with only the new
   atlas sample changed. The source1 `water-native.py` is an **unexecuted preparation
   template** and must be adapted to source2, inspected and verified before use.
5. Judge matched updated-water views; explicitly save a separate working art map and
   reopen/compare its whole scene only after the geometry/material decision. Continue
   local root bases, beach/barreljetty/camp, lighting and measured optimization afterwards.

Canonical map, accepted source70/native70, all seven unrelated tracked edits and public
selectors are preserved. Public launchers still select lagoon-ripples1-1. The full AAA
goal is active. `raw.zip` retains this turn's official tool receipts, executed helpers,
native arrays and failures; `manifest.json` inventories hashes and scope.
