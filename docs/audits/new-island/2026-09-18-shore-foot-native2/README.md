# Shore2 native review and matching optical depth

Continues `cf6d39d2575f01b9b4cec9d08d710b3b1bfeec29`. NI-AAA remains active.
Tree replacement is complete: 589 original bulky plants replaced, 233 improved plants
retained, 822 total. This pass preserves those plants and addresses AAA-04 shoreline depth.

## Native geometry and collision

Source `artifacts/islands/island_02/shore-foot-v002/DriftwoodCove_ShoreFoot.blend`,
SHA256 `52dcf230ea41d9a282dc79985481d00f112eb45181210bc54a37ed038506d726`, is unchanged.
It protects every original face touching the upper metre and keeps deformation below
-1.4 m. Source1's exposed triangular artifacts were rejected; its five native assets
remain unassigned and unchanged. The earlier audit retains that failure and its cause.

Official Unreal MCP, one editor PID24964, imported source2 to the new D-backed
`ShoreFoot_V2Trial` destination. The expected mesh name resolved without source1's import
recovery. Four importer material instances are saved but unused; the mesh reuses the
existing limestone, sediment and ridge materials.

- All 1,625,076 triangles match source positions and material roles.
- All 4,875,228 corner UVs match after the native V inversion.
- Maximum normal error is 0.386294 degrees; no invalid normals.
- 32 fixed affected contacts pass: 29 hits and 3 clear arch controls, maximum positional
  error 0.000475 cm. This is sampled complex collision, not a global intersection proof.
- 19 depth controls and 7 route sweeps pass. These are static controls, not played flight.

Applying the geometry changes only the declared terrain component's mesh. All other
observed actors/components, transforms, materials and properties match saved art70.

## Water graph

The old atlas predated the recent cliff geometry. A copied parent and material instance
now use the source2 atlas: 1024 square, 500 m coverage, 48.828125 cm texel spacing, inherited
square-root depth encoding/filter. PNG SHA256:
`82d21fbcee12bb3b23e2fdf80f334f346732c9d70c1b0beba534bf689a0ead57`.

The graph comparison permits exactly one changed texture reference; shader code,
connections, scalar/vector/wave texture parameters, texture settings and forward
reflection settings are unchanged. All three new assets saved. Explicit material
recompile returned no errors. WATER_APPLY changes only the declared sea material slot.
The original water packages remain byte-identical.

The editor also reported an engine debug-view shader failure in
`/Engine/BufferVisualization/CustomDepthWorldUnits` on D3D11/SM5 (X8000 invalid bytecode).
This is recorded separately from the successful project water-material compile. Beauty
captures completed; no claim is made that this unrelated debug shader compiled.

## Actual visual findings

The three geometry-only views were inspected against the previous saved70 captures.
Exposed source1 triangular patches are gone. The corrected shelf remains submerged.
Close foot and inner views still show a smooth underwater strip, repeated long limestone
beds and coarse lips. The outer face remains relatively plain. These defects are not
resolved merely because the new shelf is less conspicuous through water.

Matching geometry-only and updated-water views show a subtle optical difference, not
a major art improvement. The overhead lagoon retains its compact enclosed composition,
with turquoise shallows, dark cliff shadow and an unfinished pale beach/jetty. Continue
physical and material detail before claiming reference quality.

All six updated-water views (foot, inner, outer, overhead, arch and home) were actually
inspected. The arch was also compared with the matching retained art70 camera. The same
strong shadow and caustic streaks remain. Home water retains its colour, shore and wave
character; there is no evident local-atlas spill. Those two home images are not pixel
identical: aircraft and nearby branch material detail differ, consistent with resource
readiness. Package/world preservation is verified separately, rather than inferred from
image identity.

Decision: **retain as a working revision**, with the defects above still open. This
establishes source/native/optical coherence and avoids source1's exposed artifacts. It
does not establish a large visual improvement or final reference fidelity.

## Save and reopen

Saved separate map:
`/Game/SeaplaneVR/Islands/Island02/ShoreFoot_V2Trial/L_Island02ShoreFoot02`.
SHA256 `ff27d7520c46444222496d16022a5f5d06906717db1a7af620aa7f1ab6b8dcda`.
Save As and immediate reload passed the whole-world comparison after normalizing map
paths. Exactly one new map was added, for nine retained native packages total. Saved70
was restored exactly after the save. The preview scope closed to canonical; a new review
scope then opened the saved map and again matched its entire recorded world. Actual
reopened overhead and foot images were inspected: the retained appearance persists.
This was a new review scope in the same editor, not a cold process restart. Terminal
close and owner inventory are recorded in the final receipt inventory.

STUDY_CLOSE restored the exact canonical world. Main CLOSE wrote
`CLEAN_EDITOR_CLOSE_REQUESTED`; the client received `httpx.ReadError` as the editor shut
down. The editor's terminal exit log and empty process/listener inventory confirm closure,
so this shutdown transport error was not retried. Unreal, Blender, game and ports8000/9876
are all absent at the final inventory.

## Next action

Resume from source2 and saved ShoreFoot02, not from a fresh import or atlas preparation.
Author a small shoreline-detail pilot that breaks the smooth underwater strip with
believable limestone feet and stone/sand transitions. Judge the fixed inner and outer
cameras against original photo1 and compact photo6 before extending it. Preserve the
upper-metre faces, 822 plants, real arch, aircraft envelopes and depth/turning room.
Do not repeat the rejected wholesale exposed notch or hide angular rock with opacity.
Then continue local root contacts, beach/barrel jetty/camp, lighting and measured
optimization. The broader N70-V1..V5 findings remain open.

## Evidence and scope

`raw.zip` retains official MCP requests/responses, exact executed helpers, native
arrays, world observations, collision results, compiler logs and process receipts.
`manifest.json` inventories hashes and the exact retained packages. Full-size PNGs beside
this file are actual Unreal captures. The previous audit supplies the saved70 baseline.

No C++ or Blueprint changes were made. No package, gameplay or headset result is inferred
from this editor review. Canonical production, saved70, rejected shore1 assets, public
package selectors and the seven unrelated tracked edits are protected.
