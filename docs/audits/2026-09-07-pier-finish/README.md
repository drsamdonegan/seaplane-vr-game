# Pier finish — 2026-09-07

Saved visual improvement, one preview cycle. **The whole environment remains below the AAA target.**

Blender MCP authored 138 individual planks, small bevels and recessed fasteners for the three fixed pier deck sections. Unreal MCP imported three meshes and six materials/instances; existing licensed scanned wood now has a warmer weathered finish on all 13 pier render components.

![Saved deck at standing height](final/deck-close.png)

![Saved lagoon view](final/beach.png)

## Geometry and runtime scope

The ramp, neck and hinge apron use new render meshes; their original query/physics meshes remain unchanged. All new vertices stay within the original bounds and beneath the original top plane. The ramp keeps its measured slope. Gaps are 5 mm; bevels 2.5 mm. Native LOD0 triangles are 1040/368/6584, total 7992; each LOD1 has 12. Two LODs, screen thresholds 1/0.10, no Nanite or generated collision primitives.

The moving crossarm and boarding-step mesh identities are required by `SeaplaneGangway.cpp:ReadDefinition`. Those meshes, all six gangway component bindings and all physical fields are preserved. Only their visible wood material changes. No C++ or input/flight change; no unchanged native build/test suite was rerun. This is preservation evidence, not a new boarding/Sense/runtime acceptance.

## Verification and capture correction

- Fresh editor 32392 verifies all 313 observed actors, native bounds, LOD counts/triangles, material assignments and tints. Exactly three mesh fields and thirteen material components differ from the preflight; other observed fields are identical. Color struct allocation addresses are normalized; RGBA is preserved.
- Content: 1123 packages; nine new plus the production map changed. All 1113 other packages are byte-identical. Six unrelated tracked edits remain unchanged.
- Three parent shaders compile and all assets/map save explicitly. Blender source saves/reopens; both editors close. Editor40568 completed normal close between timeout and the termination attempt, which correctly reported no remaining process.
- The first Blender export had n-gons and no exported tangents; source v2 triangulates while preserving UVs/colours before export. Factory-reset operator was rejected before mutation; the connector-recommended startup-file operation opened a new scene without resetting preferences. The first Unreal import rejected the VertexColor output name; its unnamed RGB output repairs the inspected partial material. These are author/import diagnostics; no rendered visual retuning followed.
- Earlier instant-pose captures showed holes in the far cliff even after reopen. Installed UE5.8 `EditorAppToolset.cpp:1076` changes the camera, draws once, then restores it. Holding the actual camera at the requested pose before capture removes the holes with identical saved assets. The new `scripts/game/capture_environment_views.ps1` holds each pose for two seconds and restores the previous camera. Five held-camera views are reviewed here; old instant captures remain in raw.zip. This establishes a capture-path issue for these observations, not headset rendering acceptance.

Source: `artifacts/environment/pier-finish-v2/PierFinish.blend`; profile/recipes in `scripts/game/`. Wood maps are the already acquired [Poly Haven Wood Planks Grey](https://polyhaven.com/a/wood_planks_grey), [CC0](https://polyhaven.com/license), with provenance in `artifacts/materials/polyhaven-wood-planks-grey-4k-v1`.

Current package, full flight/return, physical Sense, moving stereo, native90Hz and user visual approval remain open. Major visible work remains: broad cliff form/terraces, coherent canopy, shoreline rocks/scrub/camp, aircraft finish and lighting/water polish. Use the held-camera capture workflow for future judgments. Preserve earlier parked experiments.
