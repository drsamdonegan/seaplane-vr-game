# AAA59: exit-water diagnosis

Parent38c18a43960cf99d32a7e222206c802fbaaf0a24. Delivered Exterior04Live is the
baseline called Original throughout this study. No production map change and no new
playable package. AAA54 half-length rickety jetty and all accepted geometry remain exact.
Previous turn PROGRESS (AAA58 delivery). This pass records diagnostic exclusions;
NI-V57-EXIT-01 is unresolved, with no visually acceptable replacement. NI-AAA ACTIVE.

## Tests and findings

Ten isolated diagnostic copies,20explicitly saved packages, zero art candidates.
Each copy changes exactly one Custom expression; full graph/settings/outputs and texture
pointers are compared to the original. Every compile returned an empty error list.
All copies are unassigned after review. controls.json retains graph signatures and scope;
controls-verified.json pins actual saved packages and native graph/parent verification.

| Control | Changed expression | Observed near-exit result |
|---|---|---|
| InteriorOff |27return E |Rectangle persists darker; removing interior cube alone is insufficient. |
| Unprojected |27sample raw reflected direction |Internal reflected shape changes; straight boundary persists. |
| ColumnOptics |19cap ray by bathymetry/cosine |Lighter patch; hard boundary persists. |
| EngineOff |29return0 |Open ocean darkens; patch persists. |
| RefractionOff |10return1 |Patch persists. |
| OpaqueOptics |7return1 |Shallows lose transmission; patch persists. |
| DepthConstant |19return(700,2500) |Colour changes; patch persists. |
| ExteriorOff |30return E |Dark wedge outside opening changes; rectangle persists. |
| RawDepthConstant |3return(700,2500) |Shore/depth appearance changes; rectangle persists. |
| EmissionFlat |30constant(.02,.2,.2) |All custom emission/reflection content removed; brighter teal rectangle persists. |

These individual controls do not prove one cause. In particular, do not claim that
depth, transparency, cube projection or engine specular has been identified as the root
cause. Do not ship these controls or repeat them without a new discriminating hypothesis.
EmissionFlat is not a fully flat unlit opaque material: other outputs remain active.

22native static captures at local[0,104,2.6]and[0,145,2.6],aim[0,-180,10].
14actually inspected scene stills; initial Original near frame has less-resolved cliff
texture than later warmed frames, so judge the gross water outline rather than texture
sharpness.71baseline exit-motion frames; samples0,8,15,27,55actually inspected.
The patch grows across the view as the camera approaches the opening; later open-water
samples do not show it. This is editor camera movement, not played seaplane passage.
Actual engine cube thumbnail also inspected. Total20viewed images including thumbnail.
Renderer inspection: per-pixel fog True, screen-space reflections False, lit translucent
surface-per-pixel lighting, pixel-normal-offset refraction. apply_fogging and
enable_cloud_fogging are unavailable property names in this UE build; no changes attempted.

## Ownership and reproduction

All native work through serial official Unreal MCP NewIslandTools.operate,
ART_ROCK_PATCH_WATER_EXIT1_ dispatcher. Owner15736 gateaaa59-water-exit-native-1.
RESTORE reloaded the unchanged AAA58 disk map; all593actor records exact. VERIFY_CONTROLS
checked all10graphs and instance parents,20saved package hashes. CLOSE restored viewport
and game view, required no dirty map/assets and quit editor. ownership-released.json is
the subsequent host observation; no remaining editor/game/Blender/build owner/listener.
Data and native trial directories are D-backed junctions created before authoring.

baseline.json/protected-before.json pin290protected files,31external files,2launchers.
Run verify-preservation.py before committing/resuming. Do not rerun setup.py: one-shot
AAA58 baseline and owner recipe. A new owner requires an explicitly inspected launch
gate and fresh run IDs; do not reuse completed output folders or reset candidate history.
capture-pairs.py retains individual result folders; retain-evidence.py reconstructs
the complete22capture index, because each capture-client invocation writes its own rows.

The initial capture client rejected an underscore in exit_far run ID; the corrected
client uses hyphens and reused the already completed Original near receipt. No uncertain
MCP mutation was retried. A direct base64 shell save exceeded Windows argument limits;
capture-cube.py correctly retained the native thumbnail through a serial MCP client.
A shell quoting attempt to alter native-pilot.py failed; file inspection confirmed no
change and apply_patch was used. Client teardown202 messages were nonfatal after receipts.

## Exact next step

Continue NI-V57-EXIT-01 with a minimal combined unlit/constant-emission/full-opacity
diagnostic on a new copy, plus a paired view where the arch is still visible. This
distinguishes residual material-output interaction from renderer/fog/compositing effects.
Inspect actual supported fog/lighting properties before any change; do not guess names.
Only after identifying the cause author one bounded local fix, preserve the exterior
entrance benefit, and review exit/approach motion and home/inner views. Follow normal
save/reopen/performance/package delivery gates only for an actual retained candidate.
Then NI-V56-CANOPY-01 and NI-V56-BED-01. No final visual,90Hz,headset or played approval.
