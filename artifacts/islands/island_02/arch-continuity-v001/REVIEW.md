# AAA168: continuous material at the submerged arch foot

The large serrated strip visible in H167 is absent in the matched H168 views. The replacement blends the rock and seabed continuously across the wet study region, while keeping the previous geometry, dry appearance and flowing caustic lighting. The separate rectangular reflection artifact remains visible in both controls and is still open.

## Source and native fidelity

Source 9d67657d / FBX f0270d68. UV1.y carries a screened surface scalar over 16,645 wet faces (8,602 vertices), with a 1.2m smoothing length. All 551 outer edges preserve their original section values. Two inherited contradictory boundary vertex fans retain discontinuous corner values; this is not a universal continuity proof. UV1.x, UV0, positions, normals, colours, material assignments and the other 8,508 source objects are unchanged against H167. The original production Blender master remains unchanged.

The new shader graph (8b80f887) replaces only the discontinuous Original selector with the shared field. Native FBX flips V, so a OneMinus restores the source field. All other shader inputs and sediment logic remain as before. Three materials compile with zero errors. Native triangle positions, orientation, UV0 and UV1.x pass exactly; UV1.y maximum source-compatible error is 2.98e-8, normals .3891 degrees, red colour packing .0039188. The boundary test is per-render-vertex compatibility, not full triangle-corner correspondence.

Three native LODs are saved: 3,049,728 / 1,524,864 / 762,432 triangles, screens 2 / 1.5 / .85. Production build settings and complex collision at LOD0 are retained. The final mesh hash is 997982fc (supersedes the initial one-LOD hash 73d67778 in native-import.json). LOD generation took about fourteen minutes; the HTTP client timed out while native generation continued. The authoritative native terminal receipt reports successful save. Exhaustive LOD0 positions, indices, normals and UV0 stayed byte-exact after reduction. A fresh editor process (24216) reopened and verified all eleven saved packages, graph, import metadata and LOD settings.

## Reviewed images and movement

All six initial 2038x788 matched finals were opened: Previous versus Blend at frame20, inside and down. Both variants use the same new geometry, isolating the material selector change. Water/caustic phases are not locked. The close and overhead views lose the obvious teeth but retain a softer underwater transition. The interior view still contains a rectangular reflection anomaly; do not claim cropped diagnostic geometry is its sole cause.

The pre-LOD moving run contains 42 native images and 398 recorded camera poses over a complete 40m path. The eight-sample contact sheet and full-resolution frame20 were opened. The seam stays smooth in those reviewed samples. The GIF uses all 42 captures at their measured intervals; it is sampled editor footage, not continuous video or played taxi.

All six forced-LOD finals were opened at LOD0, LOD1 and LOD2. The close transition remains smooth and the broader cove remains coherent. The view called whole_island only frames an aerial portion of the cove; it does not prove the entire island silhouette or automatic transition behaviour.

## Collision and limits

All 64 normal rays on the reconstructed cliff foot hit the intended patch, maximum positional error .0002181cm. All 648 static aircraft-envelope sweeps through the central arch were clear across tested pitch/roll/heave combinations. This is terrain-only static qualification; actual arrival, taxi, berthing, escape, waves and stereo play remain outstanding.

The user-requested flowing cliff caustics remain in the current H160 playable build. H168 is saved as unassigned candidate assets; no map promotion or cook has happened. Full NI-AAA remains active. Next inspect the added material cost and simplify redundant shader work while retaining these images as the visual baseline, before versioned source/native delivery. Then isolate the remaining reflection and beach issues. Preserve the current package and selectors until a replacement has passed its delivery checks.

## Retained failures

An initial CustomInput attribute access failed before graph edits. Inspection of the same partial asset established the correct get_editor_property access; the resumed preparation compiled and saved successfully. The long LOD HTTP timeout was an observation failure, not a native build failure. The first fresh-reopen connection attempt preceded MCP readiness and performed no editor operation; the later serial call succeeded after the listener came up.

## Completed performance and post-LOD motion

The complete production terrain versus candidate was measured ABAB, 600 frames per phase, using the same camera and all other world groups unchanged. GPU medians were 33.7684 / 34.6660 / 33.7106 / 34.6399ms. Candidate increments were +.8976 / +.9293ms. Base-pass increments were +.8131 / +.8141ms. Shadows already cost approximately 26.6–26.8ms. All rows, including start hitches, were retained: the final candidate phase includes a 955.4859ms GPU outlier and the first baseline frame time reaches 1393.1418ms. These are editor measurements, not headset performance; neither production nor candidate satisfies a 90Hz frame budget in this view. The localized blend has a consistent cost requiring optimization before final acceptance.

After fresh reopen and LOD generation, a second automatic-LOD camera pass recorded 41 frames and 415 poses over the same 40m route. All frame hashes/poses and restoration pass; maximum capture gap .446759s. The eight-frame contact sheet and full-resolution frame20 were opened and preserve the smooth transition. Actual selected LOD indices were not recorded, so this does not establish that every transition threshold was crossed or eliminate every possible pop. The forced-LOD stills provide the independent coverage of all three levels.

The first CLOSE after this pass was correctly rejected because the candidate was still selected. Explicit RESTORE reloaded the canonical map, followed by successful CLOSE. Both editor processes and Blender have exited normally; no listeners remain on 8000 or 9876. No files were force-saved to bypass the restoration guard.
